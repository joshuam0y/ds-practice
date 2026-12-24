'use strict'
// Interactive labs for the data science lessons. Each lab is a small experiment with sliders or buttons:
// change an input, watch the result, then answer the question underneath. Mounted with LC.mountLab(el, name).

;(() => {
  const { esc } = LC
  const fmt = (x, d = 2) => (Number.isFinite(x) ? x.toFixed(d) : '-')
  const pct = (x, d = 1) => (Number.isFinite(x) ? `${(100 * x).toFixed(d)}%` : '-')
  // Small seeded random generator so experiments are repeatable when you press Reset
  const rng = (seed) => () => { seed |= 0; seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
  const normal = (r) => { let u = 0; while (!u) u = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * r()) }
  const mean = (a) => a.reduce((s, x) => s + x, 0) / a.length
  const sd = (a) => { const m = mean(a); return Math.sqrt(a.reduce((s, x) => s + (x - m) ** 2, 0) / a.length) }
  // Normal CDF (Abramowitz-Stegun), good to about 1e-7
  const Phi = (z) => { const t = 1 / (1 + 0.2316419 * Math.abs(z)); const d = 0.3989423 * Math.exp(-z * z / 2); const p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274)))); return z > 0 ? 1 - p : p }
  const zq = (p) => { let lo = -8, hi = 8; for (let i = 0; i < 80; i++) { const m = (lo + hi) / 2; if (Phi(m) < p) lo = m; else hi = m } return (lo + hi) / 2 }
  const slider = (id, label, min, max, step, val, unit = '') => `<label class="lab-sl"><span>${label}: <b id="${id}-v">${val}${unit}</b></span><input type="range" id="${id}" min="${min}" max="${max}" step="${step}" value="${val}"></label>`
  const bars = (counts, mark) => {
    const top = Math.max(1, ...counts.map((c) => c.n))
    return `<div class="lab-hist">${counts.map((c) => `<div class="lab-bar ${mark && mark(c) ? 'hot' : ''}" title="${esc(c.label)}: ${c.n}"><i style="height:${(100 * c.n) / top}%"></i><small>${esc(c.label)}</small></div>`).join('')}</div>`
  }

  const LABS = {}

  // Statistics: what adding or multiplying does to the mean and SD
  LABS.transform = (el) => {
    const base = [2, 4, 4, 4, 5, 5, 7, 9]
    el.innerHTML = `<div class="lab-title">Lab: change every value, watch the mean and SD</div>
      <p class="muted small">Data: ${base.join(', ')}. Predict first: what happens to the SD if you add 10 to every value?</p>
      ${slider('tf-add', 'Add to every value', -10, 10, 1, 0)}${slider('tf-mul', 'Multiply every value by', 0.5, 3, 0.5, 1)}
      <div class="lab-out" id="tf-out"></div>`
    const draw = () => {
      const a = +el.querySelector('#tf-add').value, m = +el.querySelector('#tf-mul').value
      el.querySelector('#tf-add-v').textContent = a; el.querySelector('#tf-mul-v').textContent = m
      const v = base.map((x) => x * m + a)
      el.querySelector('#tf-out').innerHTML = `<div>Values: <code>${v.join(', ')}</code></div>
        <div class="lab-stats"><span>Mean <b>${fmt(mean(v))}</b></span><span>SD <b>${fmt(sd(v))}</b></span><span>Variance <b>${fmt(sd(v) ** 2)}</b></span></div>
        <p class="muted small">Original mean 5, SD 2. Adding moves the mean only. Multiplying scales both the mean and the SD (variance by the square).</p>`
    }
    el.querySelectorAll('input').forEach((i) => i.addEventListener('input', draw)); draw()
  }

  // Statistics: a p-value by simulation (coin flips)
  LABS.pvalue = (el) => {
    el.innerHTML = `<div class="lab-title">Lab: build a p-value by simulation</div>
      <p class="muted small">A coin is flipped 100 times and lands heads <b>k</b> times. Is it fair? Assume it IS fair (the null), simulate 5,000 experiments, and count how often a fair coin does at least this well.</p>
      ${slider('pv-k', 'Heads observed (k)', 50, 70, 1, 58)}
      <button class="btn btn-sm" id="pv-run">Run 5,000 fair experiments</button><div class="lab-out" id="pv-out"></div>`
    let seed = 7
    const run = () => {
      const k = +el.querySelector('#pv-k').value; el.querySelector('#pv-k-v').textContent = k
      const r = rng(seed), hist = new Map(); let extreme = 0
      for (let e = 0; e < 5000; e++) { let h = 0; for (let i = 0; i < 100; i++) h += r() < 0.5; hist.set(h, (hist.get(h) || 0) + 1); if (h >= k) extreme++ }
      const counts = []; for (let h = 35; h <= 65; h++) counts.push({ label: String(h), n: hist.get(h) || 0, h })
      const p = extreme / 5000
      el.querySelector('#pv-out').innerHTML = bars(counts, (c) => c.h >= k) + `<p>Fair-coin experiments with at least ${k} heads: <b>${extreme}</b> of 5,000, so the one-sided p-value is about <b>${fmt(p, 3)}</b>. ${p < 0.05 ? 'Below 0.05: reject "the coin is fair".' : 'Not below 0.05: this could easily be a fair coin.'}</p>
        <p class="muted small">Try k = 60 (about 0.03) and k = 55 (about 0.18). The p-value is "how surprising would this be if nothing were going on", not "the chance the coin is fair".</p>`
    }
    el.querySelector('#pv-k').addEventListener('input', run)
    el.querySelector('#pv-run').addEventListener('click', () => { seed++; run() }); run()
  }

  // Statistics: the central limit theorem with a skewed population
  LABS.clt = (el) => {
    el.innerHTML = `<div class="lab-title">Lab: sample means become normal (CLT)</div>
      <p class="muted small">The population is transaction sizes: very skewed (most small, a few huge). Draw many samples of size n and plot the sample MEANS.</p>
      ${slider('clt-n', 'Sample size n', 1, 100, 1, 2)}<div class="lab-out" id="clt-out"></div>`
    const draw = () => {
      const n = +el.querySelector('#clt-n').value; el.querySelector('#clt-n-v').textContent = n
      const r = rng(11), means = []
      for (let s = 0; s < 3000; s++) { let t = 0; for (let i = 0; i < n; i++) t += -Math.log(1 - r()) * 50; means.push(t / n) }
      const counts = []; for (let b = 0; b < 30; b++) counts.push({ label: b % 5 ? '' : String(b * 5), n: 0 })
      for (const m of means) { const b = Math.min(29, Math.floor(m / 5)); counts[b].n++ }
      el.querySelector('#clt-out').innerHTML = bars(counts) + `<div class="lab-stats"><span>Mean of the means <b>${fmt(mean(means), 1)}</b></span><span>SD of the means (standard error) <b>${fmt(sd(means), 1)}</b></span><span>Theory: 50 / sqrt(n) = <b>${fmt(50 / Math.sqrt(n), 1)}</b></span></div>
        <p class="muted small">At n = 1 you see the skewed population. By n = 30 the means look like a bell curve centered at 50, and the spread shrinks like 1 / sqrt(n). This is why t-tests and z-tests work on skewed data with big samples.</p>`
    }
    el.querySelector('#clt-n').addEventListener('input', draw); draw()
  }

  // Probability: Bayes with 10,000 people
  LABS.bayes = (el) => {
    el.innerHTML = `<div class="lab-title">Lab: why most fraud flags are false alarms</div>
      ${slider('by-base', 'Fraud rate (base rate)', 0.1, 20, 0.1, 1, '%')}${slider('by-sens', 'Model catches this share of fraud (recall)', 50, 100, 1, 90, '%')}${slider('by-fpr', 'Model flags this share of normal transactions (false positive rate)', 0, 20, 0.5, 5, '%')}
      <div class="lab-out" id="by-out"></div>`
    const draw = () => {
      const b = +el.querySelector('#by-base').value / 100, s = +el.querySelector('#by-sens').value / 100, f = +el.querySelector('#by-fpr').value / 100
      el.querySelector('#by-base-v').textContent = `${(b * 100).toFixed(1)}%`; el.querySelector('#by-sens-v').textContent = `${Math.round(s * 100)}%`; el.querySelector('#by-fpr-v').textContent = `${(f * 100).toFixed(1)}%`
      const N = 10000, fraud = N * b, tp = fraud * s, fp = (N - fraud) * f, post = tp / (tp + fp)
      el.querySelector('#by-out').innerHTML = `<table class="lab-tab"><tr><th></th><th>Flagged</th><th>Not flagged</th><th>Total</th></tr>
        <tr><td>Fraud</td><td class="ok"><b>${Math.round(tp)}</b></td><td>${Math.round(fraud - tp)}</td><td>${Math.round(fraud)}</td></tr>
        <tr><td>Normal</td><td class="bad"><b>${Math.round(fp)}</b></td><td>${Math.round(N - fraud - fp)}</td><td>${Math.round(N - fraud)}</td></tr></table>
        <p>Out of 10,000 transactions, <b>${Math.round(tp + fp)}</b> get flagged and <b>${Math.round(tp)}</b> of those are real fraud. P(fraud | flagged) = ${Math.round(tp)} / ${Math.round(tp + fp)} = <b>${pct(post)}</b>.</p>
        <p class="muted small">Experiment: drop the false positive rate to 1%. Then raise the fraud rate to 10%. Which one changes the answer more?</p>`
    }
    el.querySelectorAll('input').forEach((i) => i.addEventListener('input', draw)); draw()
  }

  // A/B testing: sample size calculator
  LABS.power = (el) => {
    el.innerHTML = `<div class="lab-title">Lab: how many users does a test need?</div>
      ${slider('pw-base', 'Baseline conversion', 1, 50, 1, 10, '%')}${slider('pw-mde', 'Smallest lift worth detecting (relative)', 1, 30, 1, 10, '%')}${slider('pw-pow', 'Power', 50, 95, 5, 80, '%')}
      <div class="lab-out" id="pw-out"></div>`
    const draw = () => {
      const p1 = +el.querySelector('#pw-base').value / 100, rel = +el.querySelector('#pw-mde').value / 100, pw = +el.querySelector('#pw-pow').value / 100
      el.querySelector('#pw-base-v').textContent = `${Math.round(p1 * 100)}%`; el.querySelector('#pw-mde-v').textContent = `${Math.round(rel * 100)}%`; el.querySelector('#pw-pow-v').textContent = `${Math.round(pw * 100)}%`
      const p2 = p1 * (1 + rel), za = zq(0.975), zb = zq(pw)
      const n = Math.ceil(((za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2))) / (p2 - p1) ** 2)
      el.querySelector('#pw-out').innerHTML = `<p>To detect ${pct(p1, 0)} going to ${pct(p2, 1)} with alpha 0.05 (two-sided) and ${pct(pw, 0)} power you need about <b>${n.toLocaleString()} users per group</b> (${(2 * n).toLocaleString()} total).</p>
        <p class="muted small">Experiment: halve the lift from 10% to 5%. The sample size roughly quadruples. Raise the baseline: fewer users needed.</p>`
    }
    el.querySelectorAll('input').forEach((i) => i.addEventListener('input', draw)); draw()
  }

  // A/B testing: peeking inflates false positives (A/A tests, no real difference)
  LABS.peeking = (el) => {
    el.innerHTML = `<div class="lab-title">Lab: what peeking does to false positives</div>
      <p class="muted small">Run 300 A/A tests: both groups get the SAME page (10% conversion), so every "significant" result is a false positive. Each test runs 20 days with 200 new users per group per day. Compare checking only on day 20 with checking every day and stopping at the first p &lt; 0.05.</p>
      <button class="btn btn-sm" id="pk-run">Run 300 A/A tests</button><div class="lab-out" id="pk-out"></div>`
    let seed = 3
    const run = () => {
      const r = rng(seed); let fixed = 0, peek = 0
      for (let t = 0; t < 300; t++) {
        let ca = 0, cb = 0, n = 0, stopped = false
        for (let d = 1; d <= 20; d++) {
          for (let i = 0; i < 200; i++) { ca += r() < 0.1; cb += r() < 0.1 }
          n += 200
          const pa = ca / n, pb = cb / n, pp = (ca + cb) / (2 * n), se = Math.sqrt(pp * (1 - pp) * 2 / n)
          const p = se ? 2 * (1 - Phi(Math.abs(pa - pb) / se)) : 1
          if (!stopped && p < 0.05) { peek++; stopped = true }
          if (d === 20 && p < 0.05) fixed++
        }
      }
      el.querySelector('#pk-out').innerHTML = `<div class="lab-stats"><span>Check once at the end: <b>${pct(fixed / 300)}</b> false positives</span><span>Peek every day: <b class="bad">${pct(peek / 300)}</b> false positives</span></div>
        <p class="muted small">Alpha 0.05 promises about 5% false positives, but only if you look once. Peeking daily gives the noise 20 chances to cross the line. Run it again: the gap stays.</p>`
    }
    el.querySelector('#pk-run').addEventListener('click', () => { seed++; run() }); run()
  }

  // ML: classification threshold vs precision and recall
  LABS.threshold = (el) => {
    const r = rng(5), pts = []
    for (let i = 0; i < 2000; i++) { const fraud = r() < 0.05; const z = fraud ? 1.2 + normal(r) : -0.8 + normal(r); pts.push({ fraud, s: 1 / (1 + Math.exp(-z)) }) }
    el.innerHTML = `<div class="lab-title">Lab: move the threshold, watch precision and recall trade off</div>
      <p class="muted small">2,000 transactions, 5% fraud. A model gives each a fraud score from 0 to 1. Anything above the threshold gets flagged.</p>
      ${slider('th-t', 'Threshold', 0.05, 0.95, 0.05, 0.5)}<div class="lab-out" id="th-out"></div>`
    const draw = () => {
      const t = +el.querySelector('#th-t').value; el.querySelector('#th-t-v').textContent = t.toFixed(2)
      let tp = 0, fp = 0, fn = 0, tn = 0
      for (const p of pts) { const flag = p.s >= t; if (flag && p.fraud) tp++; else if (flag) fp++; else if (p.fraud) fn++; else tn++ }
      const prec = tp / (tp + fp), rec = tp / (tp + fn), acc = (tp + tn) / pts.length, f1 = (2 * prec * rec) / (prec + rec)
      el.querySelector('#th-out').innerHTML = `<table class="lab-tab"><tr><th></th><th>Flagged</th><th>Not flagged</th></tr><tr><td>Fraud</td><td class="ok">TP ${tp}</td><td class="bad">FN ${fn}</td></tr><tr><td>Normal</td><td class="bad">FP ${fp}</td><td>TN ${tn}</td></tr></table>
        <div class="lab-stats"><span>Precision <b>${pct(prec)}</b></span><span>Recall <b>${pct(rec)}</b></span><span>F1 <b>${fmt(f1)}</b></span><span>Accuracy <b>${pct(acc)}</b></span></div>
        <p class="muted small">Slide to 0.95: accuracy stays high even though you catch almost no fraud. That's why accuracy is the wrong metric for rare events. Slide low: recall goes up, but most flags become false alarms.</p>`
    }
    el.querySelector('#th-t').addEventListener('input', draw); draw()
  }

  // ML: overfitting with polynomial degree (train vs test error)
  LABS.overfit = (el) => {
    const r = rng(9), f = (x) => Math.sin(2.5 * x)
    const mk = (n) => [...Array(n)].map(() => { const x = r() * 2 - 1; return { x, y: f(x) + 0.25 * normal(r) } })
    const train = mk(15), test = mk(200)
    el.innerHTML = `<div class="lab-title">Lab: overfitting, live</div>
      <p class="muted small">15 noisy training points (orange). Fit a polynomial of degree d and compare error on the training points vs 200 new test points.</p>
      ${slider('of-d', 'Degree d (model complexity)', 1, 12, 1, 1)}<canvas id="of-c" width="560" height="240" class="lab-canvas"></canvas><div class="lab-out" id="of-out"></div>`
    const fit = (d) => {
      // least squares via normal equations with a tiny ridge term for stability
      const A = [...Array(d + 1)].map(() => Array(d + 2).fill(0))
      for (const p of train) { const pw = [...Array(d + 1)].map((_, k) => p.x ** k); for (let i = 0; i <= d; i++) { for (let j = 0; j <= d; j++) A[i][j] += pw[i] * pw[j]; A[i][d + 1] += pw[i] * p.y } }
      for (let i = 0; i <= d; i++) A[i][i] += 1e-9
      for (let i = 0; i <= d; i++) { let m = i; for (let k = i + 1; k <= d; k++) if (Math.abs(A[k][i]) > Math.abs(A[m][i])) m = k; [A[i], A[m]] = [A[m], A[i]]; for (let k = 0; k <= d; k++) if (k !== i) { const c = A[k][i] / A[i][i]; for (let j = i; j <= d + 1; j++) A[k][j] -= c * A[i][j] } }
      const w = A.map((row, i) => row[d + 1] / row[i]); return (x) => w.reduce((s, wk, k) => s + wk * x ** k, 0)
    }
    const draw = () => {
      const d = +el.querySelector('#of-d').value; el.querySelector('#of-d-v').textContent = d
      const g = fit(d), mse = (pts) => mean(pts.map((p) => (g(p.x) - p.y) ** 2))
      const c = el.querySelector('#of-c'), ctx = c.getContext('2d'), W = c.width, H = c.height
      const css = getComputedStyle(document.documentElement), X = (x) => ((x + 1) / 2) * W, Y = (y) => H / 2 - y * (H / 4)
      ctx.clearRect(0, 0, W, H)
      ctx.fillStyle = css.getPropertyValue('--muted'); for (const p of test) ctx.fillRect(X(p.x) - 1, Y(p.y) - 1, 2, 2)
      ctx.strokeStyle = css.getPropertyValue('--link'); ctx.lineWidth = 2; ctx.beginPath()
      for (let i = 0; i <= 200; i++) { const x = -1 + (2 * i) / 200, y = Math.max(-3, Math.min(3, g(x))); i ? ctx.lineTo(X(x), Y(y)) : ctx.moveTo(X(x), Y(y)) } ctx.stroke()
      ctx.fillStyle = css.getPropertyValue('--accent'); for (const p of train) { ctx.beginPath(); ctx.arc(X(p.x), Y(p.y), 4, 0, 7); ctx.fill() }
      const tr = mse(train), te = mse(test)
      el.querySelector('#of-out').innerHTML = `<div class="lab-stats"><span>Train error <b>${fmt(tr, 3)}</b></span><span>Test error <b class="${te > 2 * tr + 0.05 ? 'bad' : ''}">${te > 100 ? 'over 100 (exploded)' : fmt(te, 3)}</b></span></div>
        <p class="muted small">d = 1 underfits (both errors high). Around d = 3 to 5 both are low. At d = 12 train error is near 0 but test error explodes: the curve chases noise. That gap IS overfitting.</p>`
    }
    el.querySelector('#of-d').addEventListener('input', draw); draw()
  }


  // SQL playground: write real queries against the lesson's tiny bank database; Runner checks them
  const sqlTable = (cols, rows, max = 50) => `<div class="sq-wrap"><table class="lab-tab sq-tab"><tr>${cols.map((c) => `<th>${esc(c)}</th>`).join('')}</tr>${rows.slice(0, max).map((r) => `<tr>${r.map((v) => `<td>${v === null ? '<i class="muted">NULL</i>' : esc(typeof v === 'number' ? String(Math.round(v * 1000) / 1000) : v)}</td>`).join('')}</tr>`).join('')}</table>${rows.length > max ? `<p class="muted small">${rows.length - max} more rows</p>` : ''}</div>`
  function sqlLab(el, setName, items) {
    const DB = window.LC_SQL_LAB.tables
    const doneKey = 'lc.sqllab.done', codeKey = (i) => `lc.sqllab.${setName}.${i}`
    const getDone = () => { try { return JSON.parse(localStorage.getItem(doneKey)) || {} } catch { return {} } }
    let cur = 0, shownTable = null
    el.innerHTML = `<div class="lab-title">SQL playground: write it, run it, get checked</div>
      <div class="sq-tables muted small">Tables (click to see the rows): ${DB.map((t) => `<button class="btn btn-sm sq-t" data-t="${t.name}">${t.name}</button>`).join(' ')}</div>
      <div class="sq-data"></div>
      <div class="sq-tabs">${items.map((_, i) => `<button class="sq-tabbtn" data-i="${i}">Task ${i + 1}</button>`).join('')}</div>
      <p class="sq-q"></p>
      <textarea class="sq-ed" spellcheck="false" autocapitalize="off" autocomplete="off" rows="7" placeholder="SELECT ..."></textarea>
      <div class="sq-row"><button class="btn btn-primary btn-sm sq-run">Run and check</button><button class="btn btn-sm sq-hint">Hint</button><button class="btn btn-sm sq-sol">Show solution</button><span class="muted small">Cmd/Ctrl + Enter runs</span></div>
      <div class="sq-msg"></div><div class="sq-out"></div>`
    const $ = (s) => el.querySelector(s)
    const ed = $('.sq-ed')
    const tabs = () => { const d = getDone(); el.querySelectorAll('.sq-tabbtn').forEach((b) => { const i = +b.dataset.i; b.classList.toggle('on', i === cur); b.classList.toggle('done', !!d[`${setName}.${i}`]); b.textContent = `${d[`${setName}.${i}`] ? '\u2713 ' : ''}Task ${i + 1}` }) }
    const show = (i) => {
      cur = i; tabs()
      $('.sq-q').innerHTML = `<b>Task ${i + 1}.</b> ${esc(items[i].q)}`
      ed.value = localStorage.getItem(codeKey(i)) || ''
      $('.sq-msg').innerHTML = ''; $('.sq-out').innerHTML = ''
    }
    el.querySelectorAll('.sq-t').forEach((b) => b.addEventListener('click', () => {
      const t = DB.find((x) => x.name === b.dataset.t)
      shownTable = shownTable === t.name ? null : t.name
      el.querySelectorAll('.sq-t').forEach((x) => x.classList.toggle('on', x.dataset.t === shownTable))
      $('.sq-data').innerHTML = shownTable ? `<div class="muted small">${t.name}</div>` + sqlTable(t.columns.map((c) => c[0]), t.rows) : ''
    }))
    el.querySelectorAll('.sq-tabbtn').forEach((b) => b.addEventListener('click', () => show(+b.dataset.i)))
    ed.addEventListener('input', () => localStorage.setItem(codeKey(cur), ed.value))
    const run = async () => {
      $('.sq-msg').innerHTML = '<span class="muted">Running...</span>'
      if (typeof Runner === 'undefined') { $('.sq-msg').textContent = 'The SQL engine did not load. Refresh the page.'; return }
      let r
      try { r = await Runner.runSql({ tables: DB, solution: items[cur].solution }, ed.value) } catch (e) { $('.sq-msg').textContent = 'Could not load the SQL engine: ' + e.message; return }
      if (r.pass) { const d = getDone(); d[`${setName}.${cur}`] = 1; localStorage.setItem(doneKey, JSON.stringify(d)); tabs() }
      $('.sq-msg').innerHTML = `<div class="sq-verdict ${r.pass ? 'ok' : 'bad'}">${r.pass ? 'Correct.' : 'Not yet.'} ${esc(r.error ? r.error : r.reason || '')}</div>`
      $('.sq-out').innerHTML = (r.got ? `<div class="muted small">Your output (${r.got.rows.length} rows)</div>` + sqlTable(r.got.columns, r.got.rows) : '')
        + (r.expected && !r.pass ? `<details class="sq-exp"><summary>Show the expected output</summary>${sqlTable(r.expected.columns, r.expected.rows)}</details>` : '')
        + (r.pass && cur < items.length - 1 ? `<button class="btn btn-sm sq-next">Next task</button>` : '')
      const nx = $('.sq-next'); if (nx) nx.addEventListener('click', () => show(cur + 1))
    }
    $('.sq-run').addEventListener('click', run)
    ed.addEventListener('keydown', (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') { e.preventDefault(); run() }
      if (e.key === 'Tab') { e.preventDefault(); const p = ed.selectionStart; ed.setRangeText('  ', p, ed.selectionEnd, 'end') }
    })
    $('.sq-hint').addEventListener('click', () => { $('.sq-msg').innerHTML = `<div class="sq-verdict">Hint: ${esc(items[cur].hint)}</div>` })
    $('.sq-sol').addEventListener('click', () => { $('.sq-msg').innerHTML = `<div class="muted small">One correct answer (yours can differ and still pass):</div><pre class="sq-solpre"><code>${esc(items[cur].solution)}</code></pre><button class="btn btn-sm sq-use">Copy into the editor</button>`; $('.sq-use').addEventListener('click', () => { ed.value = items[cur].solution; localStorage.setItem(codeKey(cur), ed.value); ed.focus() }) })
    show(0)
  }
  if (window.LC_SQL_LAB) for (const name of Object.keys(window.LC_SQL_LAB.sets)) LABS['sql-' + name] = (el) => sqlLab(el, name, window.LC_SQL_LAB.sets[name])

  // pandas playground: the same bank as DataFrames. Runs in the browser's Python (Pyodide) and grades `result`.
  const pyLit = (v) => (v === null ? 'None' : typeof v === 'number' ? String(v) : JSON.stringify(v))
  function pdPrelude() {
    const DB = window.LC_SQL_LAB.tables
    const frames = DB.map((t) => `pd.DataFrame([${t.rows.map((r) => `[${r.map(pyLit).join(', ')}]`).join(', ')}], columns=${JSON.stringify(t.columns.map((c) => c[0]))})`)
    return `import pandas as pd, numpy as np, json, numbers
def _data():
    return (${frames.join(',\n            ')})
${DB.map((t) => t.name).join(', ')} = _data()
def _norm(x):
    if isinstance(x, pd.Series):
        x = x.to_frame(x.name if x.name is not None else 'value')
    if not isinstance(x, pd.DataFrame):
        raise TypeError('result should be a DataFrame, but it is a ' + type(x).__name__)
    if isinstance(x.index, pd.MultiIndex) or x.index.name is not None:
        x = x.reset_index()
    else:
        x = x.reset_index(drop=True)
    def v(a):
        if a is None or (isinstance(a, float) and a != a): return None
        if isinstance(a, (bool, np.bool_)): return bool(a)
        if isinstance(a, numbers.Number): return round(float(a), 2)
        return str(a)
    return {'columns': [str(c) for c in x.columns], 'rows': [[v(a) for a in r] for r in x.itertuples(index=False, name=None)]}
def _check(ref):
    g = globals()
    if 'result' not in g:
        return json.dumps({'pass': False, 'reason': 'There is no variable named result. End your code with result = ...'})
    try:
        got = _norm(g['result'])
    except Exception as e:
        return json.dumps({'pass': False, 'reason': str(e)})
    env = {'pd': pd, 'np': np}
    ${DB.map((t) => `env['${t.name}']`).join(', ')} = _data()
    exec(ref, env)
    want = _norm(env['result'])
    gr, wr = got['rows'], want['rows']
    if got['columns'] != want['columns']:
        reason = 'Columns should be ' + str(want['columns']) + ', yours are ' + str(got['columns']) + '.'
        if 'index' in got['columns']:
            reason += " The extra 'index' column comes from reset_index(): use reset_index(drop=True)."
    elif len(gr) != len(wr):
        reason = 'Wrong row count: expected ' + str(len(wr)) + ', got ' + str(len(gr)) + '.'
    elif gr == wr:
        reason = None
    elif sorted(map(repr, gr)) == sorted(map(repr, wr)):
        reason = 'Right rows, wrong order. Check sort_values and its tie-break (ascending=[...] per column).'
    else:
        i = next(k for k in range(len(wr)) if gr[k] != wr[k])
        reason = 'Wrong values in row ' + str(i + 1) + ': expected ' + str(wr[i]) + ', got ' + str(gr[i]) + '.'
    return json.dumps({'pass': reason is None, 'reason': reason or 'Output matches.', 'got': got, 'expected': want})
`
  }
  LABS['pd-play'] = (el) => {
    const items = window.LC_PD_LAB || [], DB = window.LC_SQL_LAB.tables
    const doneKey = 'lc.pdlab.done', codeKey = (i) => `lc.pdlab.${i}`
    const getDone = () => { try { return JSON.parse(localStorage.getItem(doneKey)) || {} } catch { return {} } }
    let cur = 0, shownTable = null, prelude = null
    el.innerHTML = `<div class="lab-title">pandas playground: same bank, now as DataFrames</div>
      <div class="sq-tables muted small">DataFrames (click to see them): ${DB.map((t) => `<button class="btn btn-sm sq-t" data-t="${t.name}">${t.name}</button>`).join(' ')}</div>
      <div class="sq-data"></div>
      <div class="sq-tabs">${items.map((_, i) => `<button class="sq-tabbtn" data-i="${i}">Task ${i + 1}</button>`).join('')}</div>
      <p class="sq-q"></p>
      <textarea class="sq-ed" spellcheck="false" autocapitalize="off" autocomplete="off" rows="7" placeholder="result = ..."></textarea>
      <div class="sq-row"><button class="btn btn-primary btn-sm sq-run">Run and check</button><button class="btn btn-sm sq-hint">Hint</button><button class="btn btn-sm sq-sol">Show solution</button><span class="muted small">Cmd/Ctrl + Enter runs. First run loads pandas (10 to 30 s).</span></div>
      <div class="sq-msg"></div><div class="sq-out"></div>`
    const $ = (q) => el.querySelector(q)
    const ed = $('.sq-ed')
    const tabs = () => { const d = getDone(); el.querySelectorAll('.sq-tabbtn').forEach((b) => { const i = +b.dataset.i; b.classList.toggle('on', i === cur); b.classList.toggle('done', !!d[i]); b.textContent = `${d[i] ? '\u2713 ' : ''}Task ${i + 1}` }) }
    const show = (i) => { cur = i; tabs(); $('.sq-q').innerHTML = `<b>Task ${i + 1}.</b> ${esc(items[i].q)}`; ed.value = localStorage.getItem(codeKey(i)) || ''; $('.sq-msg').innerHTML = ''; $('.sq-out').innerHTML = '' }
    el.querySelectorAll('.sq-t').forEach((b) => b.addEventListener('click', () => {
      const t = DB.find((x) => x.name === b.dataset.t)
      shownTable = shownTable === t.name ? null : t.name
      el.querySelectorAll('.sq-t').forEach((x) => x.classList.toggle('on', x.dataset.t === shownTable))
      $('.sq-data').innerHTML = shownTable ? `<div class="muted small">${t.name} (None shows as NaN in number columns)</div>` + sqlTable(t.columns.map((c) => c[0]), t.rows) : ''
    }))
    el.querySelectorAll('.sq-tabbtn').forEach((b) => b.addEventListener('click', () => show(+b.dataset.i)))
    ed.addEventListener('input', () => localStorage.setItem(codeKey(cur), ed.value))
    let busy = false
    const run = async () => {
      if (busy) return
      if (typeof Runner === 'undefined') { $('.sq-msg').textContent = 'The Python engine did not load. Refresh the page.'; return }
      busy = true
      $('.sq-msg').innerHTML = `<span class="muted">${Runner.pythonState() === 'idle' ? 'Loading Python and pandas (first time only, 10 to 30 s)...' : 'Running...'}</span>`
      prelude ??= pdPrelude()
      const snippet = `exec(compile(${JSON.stringify(ed.value)}, 'your code', 'exec'), globals())\nprint('@@CHECK@@' + _check(${JSON.stringify(items[cur].solution)}))`
      let rep
      try { rep = await Runner.runCustom({ packages: ['pandas'] }, prelude, snippet) } catch (e) { busy = false; $('.sq-msg').innerHTML = `<div class="sq-verdict bad">${esc(e.message)}</div>`; return }
      busy = false
      const [printed, json] = (rep.stdout || '').split('@@CHECK@@')
      let r = null
      try { r = json ? JSON.parse(json) : null } catch { r = null }
      if (!r) { $('.sq-msg').innerHTML = `<div class="sq-verdict bad">Your code has an error: ${esc(rep.error || 'unknown error')}</div>`; $('.sq-out').innerHTML = printed ? `<pre class="sq-solpre">${esc(printed)}</pre>` : ''; return }
      if (r.pass) { const d = getDone(); d[cur] = 1; localStorage.setItem(doneKey, JSON.stringify(d)); tabs() }
      $('.sq-msg').innerHTML = `<div class="sq-verdict ${r.pass ? 'ok' : 'bad'}">${r.pass ? 'Correct.' : 'Not yet.'} ${esc(r.reason)}</div>`
      $('.sq-out').innerHTML = (printed ? `<div class="muted small">Printed</div><pre class="sq-solpre">${esc(printed)}</pre>` : '')
        + (r.got ? `<div class="muted small">Your result (${r.got.rows.length} rows)</div>` + sqlTable(r.got.columns, r.got.rows) : '')
        + (r.expected && !r.pass ? `<details class="sq-exp"><summary>Show the expected output</summary>${sqlTable(r.expected.columns, r.expected.rows)}</details>` : '')
        + (r.pass && cur < items.length - 1 ? `<button class="btn btn-sm sq-next">Next task</button>` : '')
      const nx = $('.sq-next'); if (nx) nx.addEventListener('click', () => show(cur + 1))
    }
    $('.sq-run').addEventListener('click', run)
    ed.addEventListener('keydown', (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') { e.preventDefault(); run() }
      if (e.key === 'Tab') { e.preventDefault(); ed.setRangeText('    ', ed.selectionStart, ed.selectionEnd, 'end') }
    })
    $('.sq-hint').addEventListener('click', () => { $('.sq-msg').innerHTML = `<div class="sq-verdict">Hint: ${esc(items[cur].hint)}</div>` })
    $('.sq-sol').addEventListener('click', () => { $('.sq-msg').innerHTML = `<div class="muted small">One correct answer (yours can differ and still pass):</div><pre class="sq-solpre"><code>${esc(items[cur].solution)}</code></pre><button class="btn btn-sm sq-use">Copy into the editor</button>`; $('.sq-use').addEventListener('click', () => { ed.value = items[cur].solution; localStorage.setItem(codeKey(cur), ed.value); ed.focus() }) })
    show(0)
  }

  // NumPy: axis and broadcasting on a 3 x 4 array, with shapes
  LABS.npaxis = (el) => {
    const A = [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11]]
    const OPS = {
      'a.sum(axis=0)': () => ({ out: [A[0].map((_, j) => A.reduce((s, r) => s + r[j], 0))], shape: '(4,)', hl: 'cols', note: 'axis=0 runs DOWN the rows: one answer per column. The rows dimension (3) disappears.' }),
      'a.sum(axis=1)': () => ({ out: A.map((r) => [r.reduce((s, x) => s + x, 0)]), shape: '(3,)', hl: 'rows', note: 'axis=1 runs ACROSS the columns: one answer per row. The columns dimension (4) disappears.' }),
      'a.sum()': () => ({ out: [[66]], shape: '()  (a single number)', hl: 'all', note: 'No axis: everything collapses to one number.' }),
      'a + np.array([10, 20, 30, 40])': () => ({ out: A.map((r) => r.map((x, j) => x + [10, 20, 30, 40][j])), shape: '(3, 4)', hl: 'none', note: 'Shapes (3, 4) and (4,): line up from the RIGHT, 4 matches 4, and the missing dimension is stretched. The row is added to every row.' }),
      'a + np.array([[100], [200], [300]])': () => ({ out: A.map((r, i) => r.map((x) => x + [100, 200, 300][i])), shape: '(3, 4)', hl: 'none', note: 'Shapes (3, 4) and (3, 1): 4 vs 1 stretches, 3 matches 3. The column is added to every column. This is what keepdims=True or [:, None] give you.' }),
      'a + np.array([100, 200, 300])': () => ({ err: 'ValueError: operands could not be broadcast together with shapes (3,4) (3,)', note: 'From the right: 4 vs 3, neither is 1, so it fails. Reshape to (3, 1) with [:, None] to add per row.' }),
      'a - a.mean(axis=1, keepdims=True)': () => ({ out: A.map((r) => r.map((x) => x - (r[0] + r[3]) / 2)), shape: '(3, 4)', hl: 'none', note: 'Row means have shape (3, 1) thanks to keepdims, so they broadcast across each row: every row is now centered at 0.' }),
    }
    el.innerHTML = `<div class="lab-title">Lab: axis and broadcasting, with shapes</div>
      <p class="muted small"><code>a = np.arange(12).reshape(3, 4)</code>, shape (3, 4). Pick an operation and <b>predict the output shape before you look</b>.</p>
      <div class="sq-tabs">${Object.keys(OPS).map((k, i) => `<button class="sq-tabbtn" data-op="${i}"><code>${esc(k)}</code></button>`).join('')}</div>
      <div class="lab-out np-out"></div>`
    const grid = (M, cls = '') => `<table class="lab-tab ${cls}">${M.map((r) => `<tr>${r.map((x) => `<td>${x}</td>`).join('')}</tr>`).join('')}</table>`
    const draw = (i) => {
      const [k, f] = Object.entries(OPS)[i]; const r = f()
      el.querySelectorAll('[data-op]').forEach((b) => b.classList.toggle('on', +b.dataset.op === i))
      el.querySelector('.np-out').innerHTML = `<div class="np-row"><div><div class="muted small">a, shape (3, 4)</div>${grid(A, 'np-' + (r.hl || 'none'))}</div><div class="np-arrow">&rarr;</div>
        <div><div class="muted small"><code>${esc(k)}</code></div>${r.err ? `<div class="sq-verdict bad">${esc(r.err)}</div>` : grid(r.out) + `<div class="small">shape <b>${esc(r.shape)}</b></div>`}</div></div>
        <p class="small">${esc(r.note)}</p>`
    }
    el.querySelectorAll('[data-op]').forEach((b) => b.addEventListener('click', () => draw(+b.dataset.op))); draw(0)
  }

  // Data engineering: why loads must be idempotent
  LABS.idempotent = (el) => {
    const source = [{ d: 'Dec 22', n: 120, amt: 5400 }, { d: 'Dec 23', n: 95, amt: 4100 }]
    let table = []
    el.innerHTML = `<div class="lab-title">Lab: run the same daily load twice</div>
      <p class="muted small">The source has 120 orders ($5,400) on Dec 22 and 95 orders ($4,100) on Dec 23. A scheduler retries jobs when they time out, so the same day can load twice. Click the buttons, then compare the warehouse with the source.</p>
      <div class="sq-row"><button class="btn btn-sm" data-a="append">Append load: Dec 23</button><button class="btn btn-sm" data-a="overwrite">Overwrite partition: Dec 23</button><button class="btn btn-sm" data-a="base">Load Dec 22</button><button class="btn btn-sm" data-a="reset">Reset</button></div>
      <div class="lab-out idem-out"></div>`
    const draw = (msg) => {
      const by = {}; table.forEach((r) => { by[r.d] = by[r.d] || { n: 0, amt: 0, loads: 0 }; by[r.d].n += r.n; by[r.d].amt += r.amt; by[r.d].loads++ })
      const rows = source.map((s) => { const w = by[s.d]; const bad = w && (w.n !== s.n); return `<tr><td>${s.d}</td><td>${s.n} / $${s.amt.toLocaleString()}</td><td class="${bad ? 'bad' : ''}">${w ? `${w.n} / $${w.amt.toLocaleString()}` : '-'}</td><td>${w ? w.loads : 0}</td></tr>` }).join('')
      el.querySelector('.idem-out').innerHTML = `<table class="lab-tab"><tr><th>Day</th><th>Source (orders / revenue)</th><th>Warehouse</th><th>Loads</th></tr>${rows}</table>${msg ? `<p class="small">${msg}</p>` : ''}`
    }
    el.querySelectorAll('[data-a]').forEach((b) => b.addEventListener('click', () => {
      const a = b.dataset.a
      if (a === 'reset') { table = []; return draw('') }
      if (a === 'base') { table = table.filter((r) => r.d !== 'Dec 22'); table.push({ ...source[0] }); return draw('Dec 22 loaded with overwrite.') }
      if (a === 'append') { table.push({ ...source[1] }); const n = table.filter((r) => r.d === 'Dec 23').length; return draw(n > 1 ? '<b>Double counted.</b> INSERT appended the same rows again, so revenue for Dec 23 is now wrong in every dashboard. This is not idempotent.' : 'Loaded once. Now click Append again to simulate a retry.') }
      if (a === 'overwrite') { table = table.filter((r) => r.d !== 'Dec 23'); table.push({ ...source[1] }); return draw('<b>Idempotent:</b> delete the Dec 23 partition, then insert it (or MERGE on the order id). Run it 1 time or 10 times, the result is the same.') }
    }))
    draw('')
  }
  LC.mountLab = (el, name) => { if (LABS[name]) LABS[name](el); else el.innerHTML = `<p class="muted">Unknown lab ${esc(name)}</p>` }
})()
