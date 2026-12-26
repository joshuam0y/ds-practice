'use strict'
// AI tutor: an "Ask AI" panel that answers questions about the page you are on, using Google Gemini.
// It sees the problem, your code, the selected lines and the last Run/Submit result.
// The Gemini API key is pasted by you and saved only in this browser's localStorage. It is sent only to Google.
// The tutor is off during a timed mock.

;(() => {
  const { esc, md, load, save } = LC
  const KEY = 'dsp.gemini.key'
  const MODEL = 'dsp.gemini.model'
  const API = 'https://generativelanguage.googleapis.com/v1beta'
  const FALLBACK_MODEL = 'gemini-2.5-flash'
  const MAX_TURNS = 20

  const SYSTEM = `You are a coding tutor inside Josh's practice site. Josh is a Data Science student preparing for
internship coding assessments (LeetCode, CodeSignal, HackerRank) in Python 3, SQL and pandas.

How to help:
- Be direct and plain. Short paragraphs, no filler, no praise padding. Never use em dashes.
- When his code is wrong: give a plain diagnosis of the bug, then show only the fixed lines (not the whole solution),
  and flag any other line with the same bug. Then give one short "how to remember it" rule.
  End with one line on what he got right.
- Explain Python syntax clearly when it comes up (what each part does, with a tiny example).
- Teach, don't hand over answers. If he asks for a hint, give the smallest useful nudge. Give a full solution only if
  he clearly asks for the full solution.
- Use the reference solution only to check your own reasoning. Do not paste it unless he asks for the solution.
- If the question is about the lesson or page, answer from that page's content.
- Problem numbers like "71" or "#71" refer to problems on this site. Their full text is included when he mentions them,
  so compare them directly. Never ask him to paste a problem from this site.
- Use Markdown: \`inline code\` and fenced code blocks with a language.`

  const state = { open: false, busy: false, ctrl: null, models: null }

  const histKey = () => {
    const h = location.hash || '#/'
    const m = h.match(/^#\/p\/([^?]+)/) || h.match(/^#\/learn\/([^?]+)/)
    return `dsp.tutor.${m ? m[1] : 'general'}`
  }
  const history = () => load(histKey(), [])
  const setHistory = (h) => save(histKey(), h.slice(-MAX_TURNS * 2))

  // ---------- UI ----------

  const root = document.createElement('div')
  root.id = 'tutor'
  document.body.appendChild(root)

  function draw() {
    const ctx = LC.app?.context?.() || {}
    const key = localStorage.getItem(KEY)
    if (!state.open) { root.innerHTML = ''; return }
    const head = `<div class="tutor-head"><b>AI tutor</b><span class="muted small">${ctx.problem ? esc(ctx.problem.title) : 'this page'}</span>
      <span class="grow"></span>
      ${key ? '<button class="icon-btn small" id="tutor-clear" title="Clear this conversation">Clear</button><button class="icon-btn small" id="tutor-settings" title="Settings">&#9881;</button>' : ''}
      <button class="icon-btn" id="tutor-close" title="Close">&times;</button></div>`
    let body
    if (!key || state.settings) body = settingsHtml(key)
    else if (ctx.inMock) body = '<div class="tutor-msgs"><p class="muted">The tutor is off during a timed mock. It comes back when the timer ends.</p></div>'
    else body = chatHtml(ctx)
    root.innerHTML = `<div class="tutor-panel">${head}${body}</div>`
    root.querySelector('#tutor-close').onclick = () => { state.open = false; state.settings = false; draw() }
    root.querySelector('#tutor-settings')?.addEventListener('click', () => { state.settings = !state.settings; draw() })
    root.querySelector('#tutor-clear')?.addEventListener('click', () => { if (!state.busy) { localStorage.removeItem(histKey()); draw() } })
    if (!key || state.settings) return wireSettings()
    if (!ctx.inMock) wireChat(ctx)
  }

  function settingsHtml(key) {
    const cur = localStorage.getItem(MODEL) || ''
    const opts = (state.models || []).map((m) => `<option value="${esc(m)}" ${m === cur ? 'selected' : ''}>${esc(m)}</option>`).join('')
    return `<div class="tutor-msgs">
      <p>The tutor uses Google Gemini with your own free API key.</p>
      <ol class="small">
        <li>Open <a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener">aistudio.google.com/apikey</a> and sign in with Google.</li>
        <li>Click <b>Create API key</b> and copy it.</li>
        <li>Paste it below. It is saved only in this browser and sent only to Google.</li>
      </ol>
      <label class="field"><span>API key</span><input type="password" id="tutor-key" autocomplete="off" placeholder="${key ? 'Saved. Paste a new one to replace it.' : 'Paste your Gemini API key'}"></label>
      ${key ? `<label class="field"><span>Model</span><select id="tutor-model"><option value="">Automatic (newest Flash)</option>${opts}</select></label>` : ''}
      <div class="row-gap"><button class="btn btn-primary" id="tutor-save">Save</button>
        ${key ? '<button class="btn" id="tutor-forget">Remove key</button>' : ''}</div>
      <p class="muted small" id="tutor-msg"></p></div>`
  }

  function wireSettings() {
    const msg = root.querySelector('#tutor-msg')
    if (localStorage.getItem(KEY) && !state.models) listModels().then(() => { if (state.settings) draw() }).catch(() => {})
    root.querySelector('#tutor-save').onclick = async () => {
      const v = root.querySelector('#tutor-key').value.trim()
      const model = root.querySelector('#tutor-model')?.value
      if (model !== undefined) { if (model) localStorage.setItem(MODEL, model); else localStorage.removeItem(MODEL) }
      if (v) {
        msg.textContent = 'Checking the key...'
        const old = localStorage.getItem(KEY)
        localStorage.setItem(KEY, v)
        state.models = null
        try { await listModels() } catch (e) {
          if (old) localStorage.setItem(KEY, old); else localStorage.removeItem(KEY)
          msg.textContent = `That key did not work: ${e.message}`
          return
        }
      }
      state.settings = false
      draw()
    }
    root.querySelector('#tutor-forget')?.addEventListener('click', () => {
      localStorage.removeItem(KEY); localStorage.removeItem(MODEL); state.models = null; state.settings = false; draw()
    })
  }

  const CHIPS = [
    ['Why is my code wrong?', 'Look at my code and the last result. What is wrong and how do I fix it?'],
    ['Give me a hint', 'Give me one small hint for the next step. Do not give the solution.'],
    ['Explain the error', 'Explain the error message in my last result in plain words and point to the line that causes it.'],
    ['Explain selected code', 'Explain the code I selected in the editor, line by line, including the syntax.'],
    ['Is my approach right?', 'Is my approach on the right track? What is its time and space complexity?'],
  ]
  const PAGE_CHIPS = [
    ['Explain this simpler', 'Explain the main idea of this page more simply, with a small example.'],
    ['Quiz me', 'Ask me 3 short questions on this page, one at a time, and check my answers.'],
  ]

  function chatHtml(ctx) {
    const h = history()
    const chips = (ctx.problem ? CHIPS : PAGE_CHIPS).map(([label, q]) => `<button class="tutor-chip" data-q="${esc(q)}">${esc(label)}</button>`).join('')
    const msgs = h.length ? h.map((m) => `<div class="tutor-msg ${m.role}">${m.role === 'user' ? esc(m.text) : md(m.text)}</div>`).join('')
      : `<p class="muted small">Ask anything about ${ctx.problem ? 'this problem, your code, or an error' : 'this page'}. ${ctx.problem ? 'It sees the problem, your code, any lines you select, and the last Run result.' : ''}</p>`
    return `<div class="tutor-msgs" id="tutor-msgs">${msgs}${state.busy ? '<div class="tutor-msg model" id="tutor-live"><span class="tutor-typing">Typing<span>.</span><span>.</span><span>.</span></span></div>' : ''}</div>
      <div class="tutor-chips">${chips}</div>
      <form class="tutor-input" id="tutor-form"><textarea id="tutor-q" rows="2" placeholder="Ask a question (Enter sends, Shift+Enter for a new line)"></textarea>
        ${state.busy ? '<button type="button" class="btn" id="tutor-stop">Stop</button>' : '<button class="btn btn-primary" type="submit">Send</button>'}</form>`
  }

  function wireChat(ctx) {
    const box = root.querySelector('#tutor-msgs')
    box.scrollTop = box.scrollHeight
    const ta = root.querySelector('#tutor-q')
    const send = (q) => { q = q.trim(); if (q && !state.busy) ask(q) }
    root.querySelector('#tutor-form').onsubmit = (e) => { e.preventDefault(); send(ta.value) }
    ta.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send(ta.value) } })
    root.querySelectorAll('.tutor-chip').forEach((b) => { b.onclick = () => send(b.dataset.q) })
    root.querySelector('#tutor-stop')?.addEventListener('click', () => state.ctrl?.abort())
    if (!state.busy) ta.focus()
  }

  // ---------- Gemini ----------

  async function listModels() {
    const r = await fetch(`${API}/models?pageSize=200`, { headers: { 'x-goog-api-key': localStorage.getItem(KEY) } })
    const j = await r.json().catch(() => ({}))
    if (!r.ok) throw new Error(j.error?.message || `HTTP ${r.status}`)
    state.models = (j.models || [])
      .filter((m) => (m.supportedGenerationMethods || []).includes('generateContent'))
      .map((m) => m.name.replace(/^models\//, ''))
      .filter((n) => /^gemini-/.test(n) && !/(image|tts|audio|live|embedding|vision|thinking-exp|learnlm)/.test(n))
    return state.models
  }

  // Newest stable Flash model, else the newest preview Flash, else a fixed default
  function autoModel() {
    const ms = state.models || []
    const ver = (n) => parseFloat((n.match(/^gemini-(\d+(?:\.\d+)?)/) || [])[1] || 0)
    const flash = ms.filter((n) => /-flash(-latest)?$|-flash-\d{3}$/.test(n) && !/lite/.test(n))
    const stable = flash.filter((n) => !/preview|exp/.test(n))
    const pick = (list) => list.sort((a, b) => ver(b) - ver(a))[0]
    return pick(stable) || pick(ms.filter((n) => /flash/.test(n) && !/lite/.test(n))) || FALLBACK_MODEL
  }

  function contextText(ctx, q = '') {
    const parts = [`Current page: ${ctx.hash}`]
    const p = ctx.problem
    if (p) {
      parts.push(`PROBLEM: ${p.title} (${p.difficulty}, topic: ${p.topic}, language: ${p.language})`, p.statement)
      if (p.tables) parts.push(`Tables:\n${p.tables}`)
      if (p.examples) parts.push(`Examples:\n${p.examples}`)
      if (p.constraints) parts.push(`Constraints:\n${p.constraints}`)
      parts.push(`JOSH'S CURRENT CODE:\n\`\`\`\n${ctx.code || '(empty)'}\n\`\`\``)
      if (ctx.selection) parts.push(`LINES HE SELECTED:\n\`\`\`\n${ctx.selection}\n\`\`\``)
      if (ctx.result) parts.push(`LAST RESULT PANEL (what he sees under the editor):\n${ctx.result}`)
      if (ctx.tab) parts.push(`LEFT PANE HE IS READING:\n${ctx.tab}`)
      if (p.reference) parts.push(`REFERENCE SOLUTION (for your checking only; do not reveal unless he asks for the solution):\n\`\`\`\n${p.reference}\n\`\`\``)
      const idx = LC.app.topicIndex?.(ctx.id)
      if (idx) parts.push(`PROBLEMS IN THIS TOPIC (number. title):\n${idx}`)
    } else if (ctx.page) parts.push(`PAGE CONTENT:\n${ctx.page}`)
    const rel = LC.app.related?.(q, ctx.id) || []
    if (rel.length) parts.push(`OTHER PROBLEMS HE MENTIONED (from this site):\n\n${rel.join('\n\n---\n\n')}`)
    return parts.join('\n\n')
  }

  async function ask(q) {
    const ctx = LC.app?.context?.() || {}
    const h = history()
    h.push({ role: 'user', text: q })
    setHistory(h)
    state.busy = true
    draw()
    if (!state.models) await listModels().catch(() => {})
    const model = localStorage.getItem(MODEL) || autoModel()
    const contents = h.map((m, i) => ({
      role: m.role,
      parts: [{ text: i === h.length - 1 ? `${contextText(ctx, m.text)}\n\nJOSH'S QUESTION: ${m.text}` : m.text }],
    }))
    state.ctrl = new AbortController()
    let out = ''
    const live = () => root.querySelector('#tutor-live')
    try {
      const r = await fetch(`${API}/models/${encodeURIComponent(model)}:streamGenerateContent?alt=sse`, {
        method: 'POST', signal: state.ctrl.signal,
        headers: { 'Content-Type': 'application/json', 'x-goog-api-key': localStorage.getItem(KEY) },
        body: JSON.stringify({ systemInstruction: { parts: [{ text: SYSTEM }] }, contents, generationConfig: { temperature: 0.4 } }),
      })
      if (!r.ok) {
        const j = await r.json().catch(() => ({}))
        throw new Error(j.error?.message || `HTTP ${r.status}`)
      }
      const reader = r.body.getReader()
      const dec = new TextDecoder()
      let buf = ''
      for (;;) {
        const { done, value } = await reader.read()
        if (done) break
        buf += dec.decode(value, { stream: true })
        let i
        while ((i = buf.indexOf('\n')) >= 0) {
          const line = buf.slice(0, i).trim()
          buf = buf.slice(i + 1)
          if (!line.startsWith('data:')) continue
          try {
            const j = JSON.parse(line.slice(5))
            out += (j.candidates?.[0]?.content?.parts || []).map((x) => x.text || '').join('')
          } catch (e) { /* partial line */ }
        }
        const el = live()
        if (el) { el.innerHTML = md(out); const box = root.querySelector('#tutor-msgs'); box.scrollTop = box.scrollHeight }
      }
      if (!out) out = '_No answer came back. Try asking again._'
    } catch (e) {
      out = e.name === 'AbortError' ? (out || '_Stopped._') : `${out}\n\n**Error from Gemini** (${esc(model)}): ${e.message}`
    }
    state.busy = false
    state.ctrl = null
    const h2 = history()
    h2.push({ role: 'model', text: out.replace(/\u2014/g, ', ') })
    setHistory(h2)
    draw()
  }

  window.addEventListener('hashchange', () => { if (state.open && !state.busy) setTimeout(draw) })
  document.addEventListener('click', (e) => { if (e.target.closest('#ask-ai')) { state.open = !state.open; draw() } })
  document.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'i') { e.preventDefault(); state.open = !state.open; draw() }
  })
  draw()
})()
