# barehand

**一个 207 词的智能体运行器（agent harness）：一个 bash 工具、模型自选超时、可编辑历史、逐轮计费。零第三方依赖，纯 Python 标准库，`pip install` 都不用。**

大多数 agent 框架在解决"模型不够聪明"的问题：加工具、加提示词、加编排层、加记忆库。
`barehand` 反过来做一件事——把 harness 本身当成**可测量的对象**：每一处"我们替模型做的决定"都是一个可开关的旋钮，
每个旋钮都写清代价、都能被消融实验单独关掉、都能被复现。

```
工具选择税     每多一个工具 ≈ -0.012 能力      （10 个工具 = -0.12）
提示词稀释     每超 300 词 100 词 ≈ -0.015     （950 词 = -0.14）
固定超时       一个超时管所有步骤 = -0.05
有损压缩       阈值压缩丢掉证据 = -0.10
```

这不是口号，是 `barehand/harness/penalty.py` 里的一张小表，`python -m barehand variants` 直接打出来。

---

## 三分钟跑起来

```bash
git clone https://github.com/huzjie/barehand && cd barehand

python -m barehand doctor          # 14 项自检：提示词预算、沙箱、历史、计费、端到端
python -m barehand prompt          # 打印运行时提示词 + 自动审计（词数/契约/评分）
python -m barehand run "统计 logs/app.log 里 ERROR 最多的组件" --workspace .
python -m barehand eval --variants minimal,preset --suite full --seeds 1,2,3,4,5
python -m barehand replay plan.json      # 用记录下来的命令序列重放，比对 digest
python -m barehand history runs/<run_id>/history --markdown   # 把一轮历史读成 markdown
python -m barehand serve --port 8787      # HTTP 控制面 + 单文件看板
```

不需要 API key：默认 `mock` provider 是确定性的，同样的 seed 永远得到同样的命令序列。
接真模型时改一行 `provider: openai` + `configs/openai.yaml`，接口是 OpenAI 兼容的。

---

## 实测：六个变体，六任务，五 seed（30 次/变体，配对采样）

| variant | solve | mean cost | tokens | 说明 |
|---|---|---|---|---|
| `no_editable_history` | 0.90 | $0.00460 | 1212 | 关掉可编辑历史，改阈值压缩 |
| `minimal` | 0.90 | $0.00462 | 1222 | **发布版** |
| `fixed_timeout` | 0.90 | $0.00467 | 1238 | 全局 30s 超时 |
| `menu10` | 0.90 | $0.00475 | 1261 | 工具菜单从 1 个扩到 10 个 |
| `no_meter` | 0.90 | $0.00511 | 1371 | 关掉逐轮计费表 |
| `preset` | 0.83 | $0.00669 | 1910 | 全套"最佳实践"预设 |

三个能直接拿去用的结论：

1. **预设更贵也更差。** 全套预设（950 词提示词 + 10 工具 + 固定超时 + 阈值压缩）比裸手多花 **44.7%**，
   解出率反而掉 **4.2 个百分点**。能力惩罚 0.36 与实测吻合。
2. **计费表不改对错，只改浪费。** 拿掉逐轮价格信号后解出率一分不差，成本 **+10.4%**——
   模型第一步就把整个文件 `cat` 进上下文，因为没人给它标价。
3. **可编辑历史 vs 阈值压缩，五 seed 分不出来（-0.6%）。** 差异小于噪声，文档里就写"分不出来"，
   不编一个好看的数。

诚实声明写在前面：模型是 mock，它的成功率是 harness 属性的**建模函数**，所以这组数字证明的是*机制*，
不是任何真实模型的排名。token 数是真实装配出来的上下文，价格是牌价——这两列是测量，不是估算。

---

## 技术拆解：五个契约，一个工具

运行时提示词只有 207 词（`python -m barehand prompt` 会连同审计一起打出来：词数、五个契约是否齐全、评分、结论）。
它不描述任务，只描述**五件模型必须知道的事**：

| 契约 | 一句话 | 为什么必须显式 |
|---|---|---|
| tool | 你只有一个工具 `bash`，读写文件也是 shell | 避免模型幻想 `read_file`、`edit` 这类不存在的工具 |
| timeout | 每条命令自带超时，你自己选 | 超时是策略，不是常数；全局超时常数会同时杀掉长构建和放过卡死 |
| history | 历史是磁盘上的文件，可读可写可删 | 压缩是**模型的决策**，不是运行时的黑箱 |
| meter | 每轮打印 token / 成本 / 余额，读它 | 没有价格信号就没有节省动机（见上表 +10.4%） |
| done | 任务完成时打印 `<<DONE>>` + 一句证据 | 停止条件是证据，不是"模型觉得差不多了" |

提示词全文（可直接抄去用）：

```text
You are operating a shell.
Workspace: {ws} History: {hist}.
You have exactly one tool: `bash`. Every action is a shell command, including
reading and editing files. Bash is already a composition language; use pipes,
globs and loops instead of expecting bespoke tools.
Every command carries its own timeout in seconds. Choose it: short for probes,
long for builds. A command that exceeds its timeout is killed and you are told
so - that is a signal to narrow the step, not to retry the same thing.
Your history lives in {hist} as files you can read and rewrite: turns.jsonl
(append-only transcript), memory.md (durable notes), notes/. Nothing is
auto-summarised. Use grep to recall, edit memory.md to keep what matters,
delete what does not. Compaction is your decision.
After each turn the runtime prints a meter: context tokens, tokens in and out,
per-turn and cumulative cost, elapsed time, budget left. Read it. If cost per
step is high, change strategy: locate with grep before reading, read slices
instead of whole files.
When the task is finished, print <<DONE>> on its own line followed by one
sentence of evidence (the command output that proves it).
Work under {ws}. Scratch files go in .barehand/ and never leave it.
```

**一个工具就够的理由**：shell 本身就是组合语言。`grep`、`sed`、`find -printf`、管道、
`python -c` 已经覆盖了读、写、搜、算。每多一个专用工具，就多一次"选哪个"的判断，
而模型选错的概率随菜单长度线性上升——`menu10` 变体的 +2.6% 成本就是这笔税的账单。

---

## 超时：杀掉进程组，而不是杀掉 bash

`subprocess.run(timeout=...)` 只杀得掉直接子进程。`bash -lc "sleep 4"` 被杀掉之后，
孙进程 `sleep` 还在跑，于是"2 秒超时"实际等了 4.5 秒（这个 bug 我们在 `examples/02_timeout_regimes.py` 里踩过）。
正确做法是让子进程自成一个进程组，超时时杀组：

```python
proc = subprocess.Popen([shell, "-lc", command], cwd=ws, env=env,
                        stdout=PIPE, stderr=PIPE,
                        start_new_session=True)          # POSIX: setsid
try:
    out, err = proc.communicate(timeout=t)
except subprocess.TimeoutExpired:
    os.killpg(os.getpgid(proc.pid), signal.SIGKILL)      # 杀整组
    out, err = proc.communicate()
```

Windows 没有进程组这套语义，`docs/04-timeouts.md` 里明确写了这个缺口，不假装跨平台等价。

---

## 历史：剪辑（clipping）不是压缩（compaction）

上下文溢出时，两种做法后果完全不同：

* **compaction**：摘要旧轮次 → 不可逆，证据永久消失（消融里 -0.10 能力，保留率实测 5%）
* **clipping**：超过 `view_turns` 的轮次在原位被截断，原文**仍在磁盘上**，模型 `grep` 一下就能捞回来

`barehand` 默认 clipping。`turns.jsonl` 只追加，`memory.md` 是模型的笔记本，
`drop_turn()` / `replace_last()` 让模型自己决定丢什么。压缩的损失是可测量的
（`doctor` 里有一项 `compaction is measurably lossy`，保留率 0.05 才通过），
所以它必须是一个选项，而不是默认行为。

---

## 复现：确定性回放要解决的两个坑

`replay` 能用同一个 seed 重演出逐字节相同的决策序列和 digest。做这件事时踩了两个真坑：

**坑一：哈希低位相关。** FNV-1a 直接取低位当随机数，`roll01(seed,key,"step",0)` 和
`"step",1` 会落在几乎同一个值（0.801 vs 0.797），于是每一步做同样的决定，整批实验变成双峰分布。
修法是过一遍 splitmix 终混：

```python
def mix(h):
    h ^= h >> 16; h = (h * 0x7FEB352D) & MASK
    h ^= h >> 15; h = (h * 0x846CA68B) & MASK
    h ^= h >> 16
    return h
```

**坑二：不配对采样。** 变体 A 用 `run_id:provider` 当 key，变体 B 用别的，两边抽到的随机数不同，
比较的就不是 harness 而是运气。改成 `pair_key = "task:seed"`，同一任务同一 seed 下所有变体抽到同一串数——
这才叫 A/B。

---

## 目录

```
barehand/
  core/       类型、错误、确定性哈希、时钟、文本、路径     (9)
  config/     150 行 YAML 子集解析 + 校验 + 插值          (5)
  prompt/     提示词片段、装配、审计、预算                 (7)
  tools/      bash 工具、超时、参数解析、守卫               (9)
  sandbox/    拒绝表、路径守卫、密钥擦除、审计             (7)
  history/    追加式存储、可编辑视图、搜索、快照           (8)
  meter/      价目表、token 估算、预算、投影               (7)
  providers/  mock / scripted / openai 兼容 / 路由         (8)
  agent/      循环、状态、停止条件、钩子、会话             (9)
  harness/    变体、消融、矩阵、惩罚模型                   (5)
  eval/       任务、fixture、校验器、评分、报告            (9)
  replay/     digest、录制、回放、diff                     (4)
  server/     HTTP 控制面、SSE、静态看板                   (4)
  tui/ web/   终端渲染、单文件看板                         (7)
  doctor.py cli.py
docs/          19 篇 + 5 篇 ADR
examples/      14 个可运行示例
tests/         115 个 unittest（零 pytest）
deploy/        Dockerfile、compose、k8s 8 件、helm chart
prompts/ recipes/ configs/ benchmarks/ scripts/
```

289 个文件，零依赖，`python -m unittest` 全绿，`doctor` 14/14。

---

## 部署

```bash
docker build -f deploy/Dockerfile -t barehand:1.0.0 .
docker compose -f deploy/docker-compose.yml up
kubectl apply -f deploy/k8s/
helm install barehand deploy/helm
```

三种跑法共用一个配置格式（`configs/*.yaml`），控制面 `/health` `/v1/run` `/v1/runs` 都带 SSE 进度流。

---

## 文档

- [为什么是最小](docs/00-why-minimal.md) · [架构](docs/01-architecture.md) · [运行时提示词](docs/02-runtime-prompt.md)
- [一个工具](docs/03-one-tool.md) · [超时](docs/04-timeouts.md) · [历史](docs/05-history.md) · [计费](docs/06-meter.md)
- [沙箱](docs/07-sandbox.md) · [循环](docs/08-loop.md) · [provider](docs/09-providers.md)
- [评测怎么读](docs/10-benchmark.md) · [回放](docs/11-replay.md) · [成本模型](docs/12-cost-model.md)
- [失败模式](docs/13-failure-modes.md) · [上生产](docs/14-production.md) · [FAQ](docs/15-faq.md)

ADR：[0001 一个工具](docs/adr/0001-single-tool.md) ·
[0002 超时归模型](docs/adr/0002-model-chosen-timeouts.md) ·
[0003 可编辑历史](docs/adr/0003-editable-history.md) ·
[0004 计费进上下文](docs/adr/0004-meter-in-context.md) ·
[0005 零依赖](docs/adr/0005-zero-dependency.md)

MIT。
