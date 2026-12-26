'use strict'
// Step-through visualizer for lessons. A visual is {title, code, frames}; each frame has a note, a code line to
// highlight, vars for the trace table, and panels (array, stack, queue, map, grid, tree, graph, text).
// The frames come from real traced code in lc_src/topics/*.py, built by tools/lc_build.py.

;(() => {
  const { esc } = LC
  const show = (v) => (v === null || v === undefined ? 'None' : typeof v === 'boolean' ? (v ? 'True' : 'False')
    : typeof v === 'string' ? v : Array.isArray(v) || typeof v === 'object' ? JSON.stringify(v).replace(/null/g, 'None').replace(/true/g, 'True').replace(/false/g, 'False') : String(v))

  function arrayPanel(p) {
    const vals = p.values || []
    const ptrAt = {}
    for (const [name, idx] of Object.entries(p.pointers || {})) {
      if (idx === null || idx === undefined) continue
      ;(ptrAt[idx] = ptrAt[idx] || []).push(name)
    }
    const win = p.window
    const cells = vals.map((v, i) => {
      const cls = ['vz-cell']
      if ((p.highlight || []).includes(i)) cls.push('hl')
      if ((p.done || []).includes(i)) cls.push('done')
      if (win && i >= win[0] && i <= win[1]) cls.push('win')
      return `<div class="vz-col"><div class="vz-idx">${i}</div><div class="${cls.join(' ')}">${esc(show(v))}</div><div class="vz-ptr">${(ptrAt[i] || []).map((n) => `<span>&uarr; ${esc(n)}</span>`).join('')}</div></div>`
    })
    // Pointers past the end (like right = len) still show
    const extra = Object.keys(ptrAt).map(Number).filter((i) => i >= vals.length || i < 0)
    for (const i of extra) cells.push(`<div class="vz-col out"><div class="vz-idx">${i}</div><div class="vz-cell ghost"></div><div class="vz-ptr">${ptrAt[i].map((n) => `<span>&uarr; ${esc(n)}</span>`).join('')}</div></div>`)
    return `<div class="vz-array">${cells.join('') || '<div class="vz-empty">empty</div>'}</div>`
  }

  const stackPanel = (p) => `<div class="vz-stack">${(p.values || []).map((v, i, a) => `<div class="vz-cell${i === a.length - 1 ? ' hl' : ''}">${esc(show(v))}</div>`).reverse().join('') || '<div class="vz-empty">empty</div>'}<div class="vz-base">bottom</div></div>`
  const queuePanel = (p) => `<div class="vz-queue"><span class="vz-end">front</span>${(p.values || []).map((v, i) => `<div class="vz-cell${i === 0 ? ' hl' : ''}">${esc(show(v))}</div>`).join('') || '<div class="vz-empty">empty</div>'}<span class="vz-end">back</span></div>`
  const mapPanel = (p) => `<div class="vz-map">${(p.entries || []).map(([k, v]) => `<div class="vz-kv${(p.highlight || []).some((h) => show(h) === show(k)) ? ' hl' : ''}"><b>${esc(show(k))}</b>${v === null || v === undefined ? '' : `<span>${esc(show(v))}</span>`}</div>`).join('') || '<div class="vz-empty">empty</div>'}</div>`
  const textPanel = (p) => `<pre class="vz-text">${esc(p.value)}</pre>`

  function gridPanel(p) {
    const rows = p.rows || []
    const hl = new Set((p.highlight || []).map((x) => x.join(',')))
    const cur = p.current ? p.current.join(',') : null
    const head = p.colLabels ? `<tr><th></th>${p.colLabels.map((c) => `<th>${esc(show(c))}</th>`).join('')}</tr>` : ''
    const body = rows.map((r, i) => `<tr>${p.rowLabels ? `<th>${esc(show(p.rowLabels[i]))}</th>` : ''}${r.map((v, j) => {
      const k = `${i},${j}`
      return `<td class="${k === cur ? 'cur' : hl.has(k) ? 'hl' : ''}">${v === null || v === undefined ? '' : esc(show(v))}</td>`
    }).join('')}</tr>`).join('')
    return `<div class="vz-grid"><table>${head}${body}</table></div>`
  }

  function nodeClass(p, label) {
    const s = show(label)
    if (p.current !== null && p.current !== undefined && show(p.current) === s) return 'cur'
    if ((p.highlight || []).some((h) => show(h) === s)) return 'hl'
    if ((p.visited || []).some((h) => show(h) === s)) return 'vis'
    return ''
  }

  function treePanel(p) {
    const vals = p.values || []
    if (!vals.length || vals[0] === null) return '<div class="vz-empty">empty tree</div>'
    // Rebuild the tree from level order, then lay it out with in-order x and depth y
    const nodes = [{ v: vals[0], l: null, r: null, d: 0 }]
    const queue = [nodes[0]]
    let i = 1
    while (queue.length && i < vals.length) {
      const n = queue.shift()
      for (const side of ['l', 'r']) {
        if (i < vals.length && vals[i] !== null) { const c = { v: vals[i], l: null, r: null, d: n.d + 1 }; n[side] = c; nodes.push(c); queue.push(c) }
        i++
      }
    }
    let x = 0
    const walk = (n) => { if (!n) return; walk(n.l); n.x = x++; walk(n.r) }
    walk(nodes[0])
    const depth = Math.max(...nodes.map((n) => n.d))
    const W = Math.max(x * 44, 120)
    const H = (depth + 1) * 56
    const px = (n) => 22 + n.x * 44
    const py = (n) => 24 + n.d * 56
    let edges = ''
    let circles = ''
    for (const n of nodes) {
      for (const c of [n.l, n.r]) if (c) edges += `<line x1="${px(n)}" y1="${py(n)}" x2="${px(c)}" y2="${py(c)}"/>`
      circles += `<g class="vz-node ${nodeClass(p, n.v)}"><circle cx="${px(n)}" cy="${py(n)}" r="17"/><text x="${px(n)}" y="${py(n) + 5}">${esc(show(n.v))}</text></g>`
    }
    return `<svg class="vz-svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}">${edges}${circles}</svg>`
  }

  function graphPanel(p) {
    const nodes = p.nodes || []
    const n = nodes.length
    const R = Math.max(70, n * 16)
    const W = R * 2 + 60
    const pos = {}
    nodes.forEach((v, i) => {
      const a = (2 * Math.PI * i) / Math.max(n, 1) - Math.PI / 2
      pos[show(v)] = [W / 2 + R * Math.cos(a), W / 2 + R * Math.sin(a)]
    })
    let edges = ''
    for (const [a, b] of p.edges || []) {
      const A = pos[show(a)]
      const B = pos[show(b)]
      if (!A || !B) continue
      const dx = B[0] - A[0]
      const dy = B[1] - A[1]
      const len = Math.hypot(dx, dy) || 1
      const ex = B[0] - (dx / len) * 19
      const ey = B[1] - (dy / len) * 19
      edges += `<line x1="${A[0]}" y1="${A[1]}" x2="${ex}" y2="${ey}"${p.directed ? ' marker-end="url(#vz-arrow)"' : ''}/>`
    }
    const circles = nodes.map((v) => {
      const [cx, cy] = pos[show(v)]
      return `<g class="vz-node ${nodeClass(p, v)}"><circle cx="${cx}" cy="${cy}" r="17"/><text x="${cx}" y="${cy + 5}">${esc(show(v))}</text></g>`
    }).join('')
    return `<svg class="vz-svg" viewBox="0 0 ${W} ${W}" width="${W}" height="${W}"><defs><marker id="vz-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z"/></marker></defs>${edges}${circles}</svg>`
  }

  const PANELS = { array: arrayPanel, stack: stackPanel, queue: queuePanel, map: mapPanel, grid: gridPanel, tree: treePanel, graph: graphPanel, text: textPanel }

  function panelHtml(p) {
    const f = PANELS[p.kind]
    return `<div class="vz-panel vz-${p.kind}-wrap">${p.label ? `<div class="vz-label">${esc(p.label)}</div>` : ''}${f ? f(p) : ''}</div>`
  }

  function traceTable(frames, at) {
    const keys = []
    for (const f of frames) for (const k of Object.keys(f.vars || {})) if (!keys.includes(k)) keys.push(k)
    if (!keys.length) return ''
    return `<details class="vz-trace" open><summary>Trace table (one row per step)</summary><div class="md-table"><table><thead><tr><th>step</th>${keys.map((k) => `<th>${esc(k)}</th>`).join('')}</tr></thead><tbody>${
      frames.map((f, i) => `<tr class="${i === at ? 'on' : ''}${i > at ? ' later' : ''}" data-step="${i}"><td>${i + 1}</td>${keys.map((k) => `<td>${k in (f.vars || {}) ? esc(show(f.vars[k])) : ''}</td>`).join('')}</tr>`).join('')}</tbody></table></div></details>`
  }

  // Fixed inputs (like k = 3) stay on screen for every step
  const givenHtml = (g) => (g && Object.keys(g).length ? `<div class="vz-given"><span class="vz-tag">Input</span>${Object.entries(g).map(([k, v]) => `<code>${esc(k)} = ${esc(show(v))}</code>`).join('')}</div>` : '')
  // The current value of every variable, with the ones that just changed highlighted
  function varsHtml(f, prev) {
    const v = f.vars || {}, keys = Object.keys(v)
    if (!keys.length) return ''
    const pv = (prev && prev.vars) || {}
    return `<div class="vz-vars"><span class="vz-tag">Variables</span>${keys.map((k) => `<code class="${prev && k in pv && show(pv[k]) !== show(v[k]) ? 'chg' : ''}">${esc(k)} = ${esc(show(v[k]))}</code>`).join('')}</div>`
  }

  // Renders a visualizer into el and wires up Prev / Next / Play and the arrow keys when focused
  LC.mountVisual = (el, visual) => {
    let at = 0
    let timer = null
    const frames = visual.frames || []
    const draw = () => {
      const f = frames[at] || { note: '', panels: [] }
      el.innerHTML = `<div class="vz" tabindex="0">
        <div class="vz-head"><b>${esc(visual.title)}</b><span class="vz-count">Step ${at + 1} of ${frames.length}</span></div>
        <div class="vz-body">
          ${visual.code ? `<div class="vz-code">${LC.codeBlock(visual.code, 'python', { line: f.line, numbers: true, wrap: true })}</div>` : ''}
          <div class="vz-stage">${givenHtml(visual.given)}<div class="vz-panels">${(f.panels || []).map(panelHtml).join('')}</div>
            ${varsHtml(f, frames[at - 1])}
            <div class="vz-note">${LC.inline(f.note)}</div></div>
        </div>
        <div class="vz-controls">
          <button class="btn" data-vz="first" ${at === 0 ? 'disabled' : ''}>&laquo; Start</button>
          <button class="btn" data-vz="prev" ${at === 0 ? 'disabled' : ''}>&lsaquo; Prev</button>
          <button class="btn btn-primary" data-vz="next" ${at >= frames.length - 1 ? 'disabled' : ''}>Next &rsaquo;</button>
          <button class="btn" data-vz="play">${timer ? 'Pause' : 'Play'}</button>
          <input type="range" min="0" max="${Math.max(frames.length - 1, 0)}" value="${at}" data-vz="seek" aria-label="Step">
        </div>
        ${traceTable(frames, at)}
      </div>`
      const trace = el.querySelector('.vz-trace tr.on')
      const box = el.querySelector('.vz-trace .md-table')
      if (trace && box) box.scrollTop = Math.max(0, trace.offsetTop - box.clientHeight / 2)
    }
    const go = (n) => { at = Math.max(0, Math.min(frames.length - 1, n)); draw() }
    const stop = () => { clearInterval(timer); timer = null }
    el.addEventListener('click', (e) => {
      const b = e.target.closest('[data-vz]')
      const row = e.target.closest('tr[data-step]')
      if (row) { stop(); go(+row.dataset.step); return }
      if (!b) return
      const what = b.dataset.vz
      if (what === 'next') { stop(); go(at + 1) }
      else if (what === 'prev') { stop(); go(at - 1) }
      else if (what === 'first') { stop(); go(0) }
      else if (what === 'play') {
        if (timer) { stop(); draw() } else {
          if (at >= frames.length - 1) at = 0
          timer = setInterval(() => { if (at >= frames.length - 1) { stop(); draw() } else go(at + 1) }, 1400)
          draw()
        }
      }
    })
    el.addEventListener('input', (e) => { if (e.target.dataset.vz === 'seek') { stop(); go(+e.target.value) } })
    el.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowRight') { e.preventDefault(); stop(); go(at + 1) }
      if (e.key === 'ArrowLeft') { e.preventDefault(); stop(); go(at - 1) }
    })
    draw()
  }
})()
