"""Single-file dashboard.  Vanilla JS, served by the stdlib server."""

INDEX_HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>barehand - one shell, one meter</title>
<style>
  :root {
    --bg: #fbfbfa; --panel: #ffffff; --ink: #1b1b1a; --dim: #6b6b68;
    --line: #e4e4e0; --accent: #c0392b; --ok: #1e7f4f; --mono: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--bg); color: var(--ink);
         font: 14px/1.55 -apple-system, "Segoe UI", "Microsoft YaHei", sans-serif; }
  header { padding: 26px 32px 18px; border-bottom: 1px solid var(--line); }
  h1 { margin: 0 0 6px; font-size: 22px; letter-spacing: -0.01em; }
  h1 span { color: var(--accent); }
  .sub { color: var(--dim); font-size: 13px; }
  main { padding: 22px 32px 60px; display: grid; gap: 18px; grid-template-columns: 320px 1fr; }
  @media (max-width: 900px) { main { grid-template-columns: 1fr; } }
  .panel { background: var(--panel); border: 1px solid var(--line); border-radius: 3px; padding: 16px 18px; }
  .panel h2 { margin: 0 0 12px; font-size: 13px; text-transform: uppercase; letter-spacing: .08em; color: var(--dim); }
  label { display: block; font-size: 12px; color: var(--dim); margin: 10px 0 4px; }
  select, input, button { width: 100%; padding: 8px 10px; border: 1px solid var(--line);
    border-radius: 2px; background: #fff; font: inherit; color: inherit; }
  button { margin-top: 14px; background: var(--ink); color: #fff; border-color: var(--ink); cursor: pointer; }
  button:hover { opacity: .88; }
  table { width: 100%; border-collapse: collapse; font-family: var(--mono); font-size: 12.5px; }
  th, td { text-align: left; padding: 7px 8px; border-bottom: 1px solid var(--line); }
  th { color: var(--dim); font-weight: 500; }
  .num { text-align: right; font-variant-numeric: tabular-nums; }
  .ok { color: var(--ok); } .bad { color: var(--accent); }
  pre { background: #f6f6f4; border: 1px solid var(--line); padding: 12px; overflow: auto;
        font-family: var(--mono); font-size: 12.5px; line-height: 1.5; max-height: 420px; }
  .score { font-size: 40px; font-family: var(--mono); letter-spacing: -0.02em; }
  .hint { color: var(--dim); font-size: 12px; margin-top: 8px; }
</style>
</head>
<body>
<header>
  <h1><span>barehand</span> &mdash; one shell, your own timeouts, your own history</h1>
  <div class="sub">Run a task under any harness variant and watch the cost meter move.</div>
</header>
<main>
  <section class="panel">
    <h2>Run</h2>
    <label for="task">task</label>
    <select id="task"></select>
    <label for="variant">harness variant</label>
    <select id="variant"></select>
    <label for="seed">seed (paired sampling)</label>
    <input id="seed" type="number" value="1" min="1" max="99">
    <button id="go">Run task</button>
    <div class="hint" id="hint">The mock provider is deterministic: same seed, same decisions.</div>
  </section>
  <section class="panel">
    <h2>Result</h2>
    <div class="score" id="score">&mdash;</div>
    <table id="checks"><thead><tr><th>check</th><th class="num">ok</th></tr></thead><tbody></tbody></table>
    <pre id="detail">waiting for a run...</pre>
  </section>
  <section class="panel" style="grid-column: 1 / -1;">
    <h2>Harness spec</h2>
    <table id="variants"><thead><tr>
      <th>variant</th><th class="num">tools</th><th class="num">prompt words</th>
      <th>timeout</th><th>history</th><th>meter</th><th class="num">penalty</th>
    </tr></thead><tbody></tbody></table>
    <div class="hint" id="prompt"></div>
  </section>
</main>
<script>
const $ = (id) => document.getElementById(id);
async function spec() {
  const data = await (await fetch('/v1/spec')).json();
  $('task').innerHTML = data.tasks.map(t => `<option>${t}</option>`).join('');
  $('variant').innerHTML = data.variants.map(v => `<option>${v.variant}</option>`).join('');
  $('variants').querySelector('tbody').innerHTML = data.variants.map(v => `
    <tr><td>${v.variant}</td><td class="num">${v.tools}</td><td class="num">${v.prompt_words}</td>
    <td>${v.timeout}</td><td>${v.editable ? 'editable' : v.compaction}</td>
    <td>${v.meter ? 'on' : 'off'}</td><td class="num">${v.penalty.toFixed(2)}</td></tr>`).join('');
  $('prompt').textContent = `runtime prompt: ${data.prompt.words} words, verdict=${data.prompt.audit.verdict}`;
}
async function run() {
  const body = { task: $('task').value, variant: $('variant').value, seed: Number($('seed').value) };
  $('detail').textContent = 'running...';
  const res = await fetch('/v1/run', { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body) });
  const data = await res.json();
  if (!data.ok) { $('detail').textContent = data.error; return; }
  const row = data.row;
  $('score').textContent = row.score.toFixed(2);
  $('score').className = 'score ' + (row.score >= 1 ? 'ok' : 'bad');
  $('checks').querySelector('tbody').innerHTML = row.checks.map(c =>
    `<tr><td>${c.name}</td><td class="num ${c.ok ? 'ok' : 'bad'}">${c.ok ? 'pass' : 'fail'}</td></tr>`).join('');
  $('detail').textContent = [
    `variant   ${row.variant}`,
    `turns     ${row.turns}`,
    `cost      $${row.cost.toFixed(6)}`,
    `tokens    ${row.tokens} (prompt ${row.prompt_tokens} / out ${row.completion_tokens})`,
    `ctx peak  ${row.context_peak}`,
    `stop      ${row.stop}`,
    `digest    ${row.digest}`,
    '',
    `evidence  ${row.evidence}`
  ].join('\\n');
}
$('go').addEventListener('click', run);
spec();
</script>
</body>
</html>
"""
