# 把一个 agent harness 拆到只剩 207 个词：5 个契约、4 个坑，和一套能证伪自己的评测

今天聊的技术对象是「agent harness」——包在模型外面那一层：给什么工具、写什么系统提示词、超时怎么定、
上下文怎么攒、什么时候停。这一层常年靠感觉调，`barehand` 这个项目想做的事只有一件：
**把这一层变成可以被单独关掉、单独测量、单独复现的实验对象。**

它有 289 个文件、零第三方依赖、115 个测试、14 个可运行示例，跑起来是这样：

```bash
python -m barehand doctor   # 14 项自检
python -m barehand prompt   # 打印运行时提示词 + 审计
python -m barehand eval --variants minimal,preset,no_meter --seeds 1,2,3,4,5
```

下面全是可复用的思路和代码，不含"行业迎来新范式"这类话。

---

## 一、工具要不要多？先给"多"标个价

一个反直觉的结论：**工具数量是可测量的成本，不是免费的灵活性。**

每多一个工具，模型就多一次"这次该用哪个"的判断。这个判断的失败率随菜单长度上升，所以
`barehand/harness/penalty.py` 里把它写成一条带系数的假说：

```python
TERMS = {
    "tool_ambiguity":  {"per_tool": 0.012, "cap": 0.14},   # 每个工具 -1.2%，封顶 -14%
    "prompt_dilution": {"per_100_words_over_300": 0.015, "cap": 0.14},
    "fixed_timeout":   {"flat": 0.05},
    "compaction_loss": {"flat": 0.10},
}
```

三条设计上的讲究：

1. **每项都有封顶。** 十个工具不是 -12%、一百个也不是 -120%；超过阈值就是"这个设计不该用"，不是线性衰减。
2. **系数写在数据里，不写在注释里。** 可以直接 `python -m barehand variants` 打出来，也可以被实验推翻。
3. **假说必须可被证伪。** 实测里 10 个工具的变体（`menu10`）解出率没掉、成本 +2.6%——
   说明在这批任务上"工具税"先体现为**钱**，而不是**错**。这是实验告诉我们的事，不是我们预设的事。

```bash
python -m barehand variants
# | minimal | 1  | 204 | model | True  | none      | True  | 0.00 |
# | menu10  | 10 | 204 | model | True  | none      | True  | 0.11 |
# | preset  | 10 | 950 | fixed | False | threshold | True  | 0.36 |
```

---

## 二、干货块 ①：207 词的运行时提示词，可以直接抄

提示词只写五件事——**工具、超时、历史、计费、完成**——不写任务、不写角色、不写"你是一位资深工程师"。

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

**怎么验证这段提示词没写坏？** 写个审计器，而不是靠肉眼。`barehand prompt` 的输出里带四个硬指标：

```json
{"words": 207, "budget": 260, "within_budget": true,
 "contracts": {"tool": true, "timeout": true, "history": true, "meter": true, "done": true},
 "score": 100, "verdict": "runtime"}
```

审计规则很朴素但很有效：**提示词里出现"你应该先思考再行动"这类没有可执行宾语的话，就是噪声**；
五个契约缺一个，score 直接掉，`verdict` 从 `runtime` 变成 `draft`。CI 里跑一个 `scripts/check_prompt.py`，
谁改提示词把预算改爆了，PR 直接红。

复用清单（拿去改自己的 agent 系统提示词）：

- [ ] 工具数量 ≤ 3，且每个工具的存在都有一句"什么时候用它"的说明
- [ ] 超时是不是**每条命令一个**，而不是全局一个常数
- [ ] 上下文超限时，是摘要（不可逆）还是剪辑（原文还在磁盘）
- [ ] 有没有把"当前花了多少钱"作为每轮的可见信号
- [ ] 停止条件是不是**证据**（命令输出），而不是模型的自我感觉

---

## 三、干货块 ②：超时要杀进程组，不然杀了等于没杀

这是踩得最实的一个坑。`subprocess.run(cmd, timeout=2)` 在 `bash -lc "sleep 4"` 上的实际耗时是 **4.5 秒**：
超时触发后，Python 只杀掉了 `bash`，孙进程 `sleep` 继续活着，管道没关，`communicate()` 还在等。

```python
# 错：只杀直接子进程
subprocess.run([shell, "-lc", cmd], timeout=t)

# 对：让子进程自成进程组，超时杀整组
proc = subprocess.Popen([shell, "-lc", cmd], cwd=ws, env=env,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                        start_new_session=True)          # POSIX: setsid()
try:
    out, err = proc.communicate(timeout=t)
except subprocess.TimeoutExpired:
    os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    out, err = proc.communicate()
```

配套的两个判断：

* **超时是策略，不是常数。** 探路要 5 秒，构建要 300 秒。给全局 30 秒，等于同时"杀长构建"和"等卡死命令"。
  变体的实测代价是 +1.0% 成本 / 解出率不变——在这批任务上不算灾难，但这是**任务集的性质**，不是普遍结论。
* **超时后不要重试同一条命令。** 提示词里明说："这是让你缩小步骤的信号，不是重试的信号。"

---

## 四、干货块 ③：确定性评测的两个坑，一个比一个隐蔽

要做到"同样 seed 跑出同样结果"，看起来只是别用 `random`。实际踩了两个：

**坑一：哈希低位不做混合。** 直接用 FNV-1a 的低位当 `[0,1)` 随机数时，
`roll01(seed, key, "step", 0)` 和 `"step", 1` 落在 0.801 和 0.797——每一步抽到几乎同一个值，
整批实验变成双峰分布：要么全对，要么全错。修法是过一遍 splitmix 终混：

```python
def mix(h):
    h ^= h >> 16
    h = (h * 0x7FEB352D) & 0xFFFFFFFF
    h ^= h >> 15
    h = (h * 0x846CA68B) & 0xFFFFFFFF
    h ^= h >> 16
    return h
```

**坑二：两边不在同一串随机数上。** 变体 A 的 key 是 `run_id:provider`，变体 B 是别的，
那么 A/B 比的不是 harness，是运气。改成**配对采样**：

```python
def paired_key(self):
    return "%s:%d" % (self.task_name, self.seed)   # 同任务同 seed → 同随机流
```

配对之后，同一个 seed 下 `minimal` 和 `preset` 面对的是**同一串决策点**，差异才归因于 harness。
代价是方差变小、结论更"干"，但也更容易被一次误判带偏——所以至少要 5 个 seed，并且文档里写清
"delta < 2% 视为噪声"。

---

## 五、干货块 ④：怎么让"计费表"这个变量真的可测（这里最容易自欺）

我们想验证一句话：**每轮把花费打在模型眼前，它会变省。**

第一次实验的结果是：关掉计费表的变体成本**更低**（-6.9%）。查下去发现两个实验设计错误，
每个都值得写进踩坑清单：

**错误一：把浪费的命令重定向到了 `/dev/null`。**
"浪费但正确"的命令写成了 `cat sales.csv > /dev/null; python -c ...`——
输出扔掉，token 一个没多花，于是"浪费"根本没发生。改成让输出**真的进上下文**：

```diff
- "bad": "cat sales.csv > /dev/null; python -c ..."
+ "bad": "cat sales.csv; python -c ..."
```

**错误二：fixture 小到读全量也不花钱。**
180 行日志、10 行 CSV，`cat` 一遍只多几百 token，噪声级别。改成 2400 行日志、900 行 CSV、
240 行配置、`pkg/` 六个文件——现在一次"顺手读全量"要多付约 3000 token，
而且**这些 token 会留在历史里，后面每一轮都要重付**。这才是计费表真正影响的行为：
不是让模型更聪明，是让它**别把整个文件塞进上下文**。

改完之后结论翻转，也和机制对上了：

| 变体 | 解出率 | 平均成本 | token | 相对 `minimal` |
|---|---|---|---|---|
| `minimal`（发布版） | 0.90 | $0.00462 | 1222 | — |
| `no_meter`（拿掉计费表） | 0.90 | $0.00511 | 1371 | **成本 +10.4%，解出率不变** |
| `preset`（全套最佳实践） | 0.83 | $0.00669 | 1910 | **成本 +44.7%，解出率 −4.2pt** |

一句话读法：**计费表不改对错，只改浪费；预设不是免费的，它同时让你更贵和更差。**

诚实边界也写在这里：模型是确定性的 mock，它的成功率是 harness 属性的建模函数。
所以这张表证明的是*机制*（谁通过什么路径影响成本），不是任何真实模型的排名。
token 是真实装配出来的上下文，价格是牌价——这两列是测量。想验证真实模型，换 `provider: openai` 重跑。

---

## 六、把历史交给模型：剪辑，而不是压缩

上下文快满时，主流做法是"摘要一下旧对话"。问题在于这是**不可逆**的：证据被摘要吃掉，模型再也拿不回来。
`barehand` 的做法是把历史做成磁盘上的文件，让模型自己管：

```
.barehand/history/
  turns.jsonl    # 只追加的完整转录
  memory.md      # 模型的笔记本，可写可改
  notes/         # 任意笔记
```

超长轮次在原位被**剪辑**（head+tail 截断），原文仍在 `turns.jsonl` 里，`grep` 一下就能捞回来。
`doctor` 里有一项专门量"压缩到底丢了什么"：阈值压缩的保留率实测 0.05，也就是说 95% 的证据没了——
所以它必须是一个**选项**，不能是默认行为。

```bash
python -m barehand history runs/<run_id>/history --markdown   # 把一轮历史读成人能看的
```

---

## 七、这套东西怎么用到你自己的项目上

四步，按顺序：

1. **先固定一个可测的任务集。** 六个任务、每个两步、每步三条命令（`good` / `bad` 同产物更贵 / `wrong` 便宜但错）。
   没有这个，"我的 harness 更好"永远是一句话。
2. **给每个"替模型做的决定"建一个开关。** 工具数、提示词长度、超时制度、历史策略、计费表，
   一次只动一个。
3. **配对采样 + 至少 5 个 seed。** 否则你测的是运气。
4. **把诚实声明写在结果旁边。** mock 就写 mock，5 个 seed 就写"不是分布"，delta < 2% 就写"噪声"。

仓库里这些都有现成的：`barehand/eval/`（任务/校验/报告）、`barehand/harness/`（变体/消融/惩罚）、
`barehand/replay/`（digest 回放）、`docs/adr/`（五篇决策记录，含"为什么零依赖"）、
`recipes/`（8 个可直接套的操作流程）。

---

## 八、跑起来

```bash
git clone https://github.com/huzjie/barehand && cd barehand
python -m barehand doctor            # 14/14
python -m barehand prompt            # 207 词 + 审计
python -m barehand run "统计 logs/app.log 里 ERROR 最多的组件" --workspace .
python -m barehand eval --variants minimal,preset,no_meter,no_editable_history,fixed_timeout,menu10 \
    --suite full --seeds 1,2,3,4,5 --out benchmarks/harness_report.md
docker compose -f deploy/docker-compose.yml up     # 或者 k8s / helm
```

零依赖、纯标准库、115 个 unittest、MIT。想接真模型：`configs/openai.yaml` 改一行。
想看它是怎么被证明的：`docs/10-benchmark.md` 和 `benchmarks/harness_report.md`。
