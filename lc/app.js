'use strict'
// Coding practice app: Learn (roadmap and lessons, the home page), Problems (list with filters),
// problem pages (statement, guided mode, hints, solution, editor, Run and Submit), Review and timed mocks.
// Everything is saved in localStorage. Pages are chosen by the URL hash, like #/p/<problem id>.

;(() => {
  const { esc, md, inline, load, save } = LC
  const app = document.getElementById('app')
  const DIFFS = ['Easy', 'Medium', 'Hard']

  // ---------- Data ----------

  const TOPICS = (window.LC_DATA || []).map((t) => ({ ...t }))
  const BANK = window.BANK || []
  // Data Science group: lessons from ds_lessons.js, in order. SQL and pandas also get coding problems
  // from the assessment bank; the other lessons link to practice sets in the assessment app.
  // NumPy and ML share the numpy bank: the "ML from scratch" problems go to the ML lesson, the rest to NumPy.
  const ML_TOPIC = 'ML from scratch'
  const DS_TRACKS = { sql: { section: 'sqlint', kind: 'sql' }, pandas: { section: 'pandas', kind: 'pandas' },
    ds_numpy: { section: 'numpy', kind: 'pandas', keep: (q) => q.topic !== ML_TOPIC }, ds_ml: { section: 'numpy', kind: 'pandas', keep: (q) => q.topic === ML_TOPIC } }
  for (const d of window.LC_DS_LESSONS || []) {
    const tr = DS_TRACKS[d.key]
    let problems = []
    if (tr) {
      const items = BANK.filter((q) => q.section === tr.section && (q.type === 'sql' || q.type === 'python') && (!tr.keep || tr.keep(q)))
      const order = DIFFS.flatMap((x) => items.filter((q) => q.difficulty === x)).concat(items.filter((q) => !DIFFS.includes(q.difficulty)))
      problems = order.map((q) => ({ id: `${d.key}-${q.id}`, title: q.title, difficulty: DIFFS.includes(q.difficulty) ? q.difficulty : 'Medium',
        tags: [q.topic].filter(Boolean), kind: tr.kind, q }))
    }
    TOPICS.push({ key: d.key, name: d.name, group: 'Data Science', lesson: d.lesson, problems })
  }
  const TOPIC = Object.fromEntries(TOPICS.map((t) => [t.key, t]))
  const PROBLEMS = []
  const PROBLEM = {}
  for (const t of TOPICS) {
    const byId = Object.fromEntries(t.problems.map((p) => [p.id, p]))
    const order = t.lesson?.order?.filter((id) => byId[id]) || t.problems.map((p) => p.id)
    t.order = order
    for (const id of order) {
      const p = byId[id]
      p.topic = t.key
      p.num = PROBLEMS.length + 1
      PROBLEMS.push(p)
      PROBLEM[p.id] = p
    }
  }
  const GROUPS = ['Foundations', 'Patterns', 'Data Science']
  const topicName = (k) => TOPIC[k]?.name || k

  // ---------- Saved progress ----------

  const status = () => load('lc.status', {})
  const setStatus = (id, s) => { const all = status(); if (all[id] === 'solved' && s !== 'solved') return; all[id] = s; save('lc.status', all) }
  const lessonsDone = () => load('lc.lessons', {})
  const revealed = () => load('lc.revealed', {})
  function noteSolved(id) {
    const recent = load('lc.recent', []).filter((r) => r.id !== id)
    recent.unshift({ id, date: LC.fmtDate(new Date()) })
    save('lc.recent', recent.slice(0, 60))
  }
  function topicProgress(t) {
    const st = status()
    const solved = t.problems.filter((p) => st[p.id] === 'solved').length
    return { solved, total: t.problems.length, lesson: !!lessonsDone()[t.key] }
  }

  // Best score on a lesson's practice set (untimed drill or timed skill test) from the assessment app's history
  function drillMeta(t) {
    const keys = (t.lesson?.practice || []).map((x) => (x.href.match(/#(?:drill|skill)=([\w-]+)/) || [])[1]).filter(Boolean)
    if (!keys.length) return ''
    let best = null
    for (const a of load('dsp.history', [])) {
      if (!a?.submittedAt || !['drill', 'skill'].includes(a.mode) || !keys.includes(a.section) || !a.questionIds?.length) continue
      const right = a.questionIds.filter((id) => (a.selfMarks?.[id] ?? a.results?.[id]?.points ?? 0) > 0).length
      const n = a.questionIds.length
      if (!best || right / n > best.right / best.n) best = { right, n }
    }
    return best ? `Practice set: best ${best.right}/${best.n}` : 'Practice set: not tried yet'
  }

  // Next problem to do: first unsolved in roadmap order within the topics (null = any topic)
  function nextProblem(topics, opts = {}) {
    const st = status()
    const pool = PROBLEMS.filter((p) => (!topics || topics.includes(p.topic)) && st[p.id] !== 'solved')
    let pick = pool.find((p) => (opts.guided ? p.guided?.length : true) && (opts.hard ? p.difficulty !== 'Easy' : true))
    pick = pick || pool[0]
    return pick ? `#/p/${pick.id}` : (topics ? `#/learn/${topics[0]}` : '#/problems')
  }
  // Suggests what to learn next: the first topic in roadmap order whose lesson isn't done or that is under half solved
  function suggestion() {
    for (const t of TOPICS) {
      if (t.group === 'Data Science') continue
      const pr = topicProgress(t)
      if (t.lesson && !pr.lesson) return { topic: t, why: 'Lesson not finished yet', link: `#/learn/${t.key}`, action: 'Read the lesson' }
      if (pr.total && pr.solved < Math.ceil(pr.total / 2)) return { topic: t, why: `${pr.solved} of ${pr.total} problems solved`, link: nextProblem([t.key]), action: 'Solve the next problem' }
    }
    return null
  }

  // ---------- Shell ----------

  function theme() { return document.documentElement.dataset.theme }
  function toggleTheme() {
    const next = theme() === 'dark' ? 'light' : 'dark'
    document.documentElement.dataset.theme = next
    save('dsp.theme', next)
    if (LC.editor?.cm) LC.editor.cm.setOption('theme', next === 'dark' ? 'material-darker' : 'default')
  }

  function shell(active, body, opts = {}) {
    const st = status()
    const solved = PROBLEMS.filter((p) => st[p.id] === 'solved').length
    const nav = [['week', '#/week', 'This week'], ['learn', '#/learn', 'Learn'], ['problems', '#/problems', 'Problems'], ['review', '#/review', 'Review'], ['mock', '#/mock', 'Timed mock']]
    app.innerHTML = `<header class="top">
      <a class="brand" href="#/"><span class="logo">{ }</span> DS Practice</a>
      <nav>${nav.map(([k, h, n]) => `<a href="${h}" class="${active === k ? 'on' : ''}">${n}</a>`).join('')}
        <a href="assessment.html" title="Timed data science, analyst and engineer assessments">Assessments</a></nav>
      <div class="top-right"><button class="btn btn-sm ask-ai" id="ask-ai" title="Ask the AI tutor about this page (Cmd/Ctrl + I)">Ask AI</button><span class="solved-pill" title="Problems solved">${solved} / ${PROBLEMS.length} solved</span>
        <button class="icon-btn" id="theme" title="Toggle dark mode" aria-label="Toggle dark mode">${theme() === 'dark' ? '&#9788;' : '&#9790;'}</button></div>
    </header>
    <main class="${opts.full ? 'full' : 'page'}">${body}</main>${opts.full ? '' : '<p class="made-by">Made by <a href="https://joshuamoy.com/">Joshua Moy</a></p>'}`
    app.querySelector('#theme').addEventListener('click', () => { toggleTheme(); route() })
  }

  const diffTag = (d) => `<span class="diff ${String(d).toLowerCase()}">${esc(d)}</span>`
  const statusIcon = (id) => {
    const s = status()[id]
    return s === 'solved' ? '<span class="st solved" title="Solved">&#10003;</span>' : s === 'attempted' ? '<span class="st tried" title="Attempted">&#9679;</span>' : '<span class="st"></span>'
  }
  const bar = (a, b) => `<span class="bar"><span style="width:${b ? Math.round((100 * a) / b) : 0}%"></span></span>`

  // ---------- Learn ----------

  function pageLearn() {
    const groups = GROUPS.map((g) => {
      const ts = TOPICS.filter((t) => t.group === g)
      if (!ts.length) return ''
      return `<section class="road-group"><h2>${esc(g)}</h2>
        ${g === 'Data Science' ? '<p class="muted">For data scientist, analyst and engineer roles. Each lesson ends with a practice set (your best score shows on its card); SQL, pandas, NumPy and Machine Learning also have runnable coding problems here. Timed tests live in <a href="assessment.html">Assessments</a>.</p>' : g === 'Foundations' ? '<p class="muted">Start here if you are new to coding interviews.</p>' : g === 'Patterns' ? '<p class="muted">The coding interview (SWE / LeetCode) patterns, in the order to learn them.</p>' : ''}
        <div class="road">${ts.map((t, i) => {
          const p = topicProgress(t)
          const href = t.lesson ? `#/learn/${t.key}` : `#/problems?topic=${t.key}`
          return `<a class="road-node ${p.lesson ? 'lesson-done' : ''} ${p.total && p.solved === p.total ? 'complete' : ''}" href="${href}">
            <span class="road-num">${g === 'Data Science' ? '' : TOPICS.filter((x) => x.group !== 'Data Science').indexOf(t) + 1}</span>
            <span class="road-body"><b>${esc(t.name)}</b><small>${esc(t.lesson?.card || t.lesson?.summary || `${p.total} problems`)}</small>
            <span class="road-meta">${t.lesson ? (p.lesson ? '<span class="ok">Lesson done</span>' : 'Lesson not done') : ''}${p.total ? ` &middot; ${p.solved}/${p.total} solved ${bar(p.solved, p.total)}` : ''}</span>${g === 'Data Science' && drillMeta(t) ? `<span class="road-meta">${drillMeta(t)}</span>` : ''}</span></a>`
        }).join('')}</div></section>`
    }).join('')
    const sug = suggestion()
    shell('learn', `<div class="learn-head"><div><h1>Learn</h1><p class="muted">Work top to bottom. Each pattern has a lesson (signals, core idea, template, a step-through visualizer, a worked example, mistakes and a quiz), then problems from Easy to Hard. Every problem has a step-by-step walkthrough and a guided mode.</p></div>
      ${sug ? `<a class="btn btn-primary" href="${sug.link}">Continue: ${esc(sug.topic.name)}</a>` : ''}</div>${groups}`)
  }

  function quizHtml(quiz, prefix) {
    return quiz.map((q, i) => `<div class="quiz" data-quiz="${prefix}${i}"><div class="quiz-q">${md(q.q)}</div>
      <div class="quiz-opts">${q.options.map((o, j) => `<button class="opt" data-q="${i}" data-o="${j}">${inline(o)}</button>`).join('')}</div>
      <div class="quiz-exp" hidden></div></div>`).join('')
  }
  function wireQuiz(root, quiz) {
    root.querySelectorAll('.quiz .opt').forEach((b) => b.addEventListener('click', () => {
      const q = quiz[+b.dataset.q]
      const box = b.closest('.quiz')
      const right = +b.dataset.o === q.answer
      box.querySelectorAll('.opt').forEach((x) => x.classList.remove('right', 'wrong'))
      b.classList.add(right ? 'right' : 'wrong')
      if (!right) box.querySelectorAll('.opt')[q.answer].classList.add('answer-hint')
      const exp = box.querySelector('.quiz-exp')
      exp.hidden = false
      exp.innerHTML = `<b>${right ? 'Correct.' : 'Not quite.'}</b> ${md(q.explain || '')}`
    }))
  }

  function problemRows(ids) {
    return `<div class="plist">${ids.map((id) => PROBLEM[id]).filter(Boolean).map((p) => `<a class="prow" href="#/p/${p.id}">${statusIcon(p.id)}<span class="pnum">${p.num}.</span><span class="ptitle">${esc(p.title)}${p.concept ? ` <span class="badge soft">${esc(p.concept)}</span>` : ''}</span>${diffTag(p.difficulty)}</a>`).join('')}</div>`
  }

  // Note-taking (on paper): a fill-in template per lesson, shown at the top of each lesson

  // ---------- Python syntax cards (lc/data/syntax.js) ----------
  // For a pattern lesson, find every syntax card whose regex matches the template or a problem's reference solution.
  // Cards that already matched an earlier pattern are "review"; the rest are new in this lesson.
  const SYN = (window.LC_SYNTAX || []).map((c) => ({ ...c, rx: new RegExp(c.detect, 'm') }))
  const topicCode = (t) => [t.lesson?.template || '', ...(t.problems || []).map((p) => p.solution || '')].join('\n')
  const synCache = {}
  // Basics that stay under "review" once seen, even when the template uses them
  const SYN_BASIC = new Set(['for-in', 'aug-assign', 'unpack', 'multi-assign', 'truthy', 'in-op', 'while', 'type-hints', 'max-min', 'list-ops', 'range-step', 'class-solution'])
  function syntaxFor(t) {
    if (synCache[t.key]) return synCache[t.key]
    const code = topicCode(t), tpl = t.lesson?.template || '', pats = TOPICS.filter((x) => x.group === 'Patterns')
    const before = pats.slice(0, pats.indexOf(t))
    const earlier = before.map(topicCode).join('\n'), earlierTpl = before.map((x) => x.lesson?.template || '').join('\n')
    const hit = SYN.filter((c) => c.rx.test(code)), old = (c) => c.rx.test(earlier)
    const inTpl = hit.filter((c) => c.rx.test(tpl) && !(SYN_BASIC.has(c.id) && c.rx.test(earlierTpl)))
    const fresh = hit.filter((c) => !inTpl.includes(c) && !old(c))
    const seen = hit.filter((c) => !inTpl.includes(c) && !fresh.includes(c))
    return (synCache[t.key] = { inTpl, fresh, seen })
  }
  function synCard(c) {
    const rows = Math.min(14, c.code.split('\n').length + 1)
    return `<div class="syn-card" data-syn="${esc(c.id)}"><h3>${esc(c.title)}</h3>${md(c.what)}
      <textarea class="syn-code" rows="${rows}" spellcheck="false">${esc(c.code)}</textarea>
      <div class="sq-row"><button class="btn btn-sm btn-primary syn-run">Run</button><button class="btn btn-sm syn-reset">Reset</button><span class="muted small">Change the code and run it again. That is the fastest way to learn what a line does.</span></div>
      <div class="syn-out-label muted small">Output</div><pre class="syn-out">${esc(c.out)}</pre>
      ${c.gotcha ? `<div class="syn-gotcha"><b>Watch out:</b> ${inline(c.gotcha)}</div>` : ''}</div>`
  }
  function syntaxSection(t) {
    const { inTpl, fresh, seen } = syntaxFor(t)
    if (!inTpl.length && !fresh.length && !seen.length) return ''
    const many = fresh.length > 5
    return `<p class="muted">The Python this pattern uses, one piece at a time. Read each card, press <b>Run</b>, then change a line and run it again. Do this before the template: it is much easier to read once every line looks familiar.</p>
      ${inTpl.length ? `<h3 class="syn-h">Used in the template below (${inTpl.length})</h3>${inTpl.map(synCard).join('')}` : ''}
      ${fresh.length ? `<details class="syn-group" ${many ? '' : 'open'}><summary><b>New in this pattern's problems (${fresh.length})</b> <span class="muted small">${many ? 'open these before you start the problems' : ''}</span></summary>${fresh.map(synCard).join('')}</details>` : ''}
      ${seen.length ? `<details class="syn-group"><summary><b>Review: from earlier patterns (${seen.length})</b> <span class="muted small">${seen.map((c) => esc(c.title.split(':')[0])).join(', ')}</span></summary>${seen.map(synCard).join('')}</details>` : ''}`
  }
  function wireSyntax(root) {
    root.querySelectorAll('.syn-card').forEach((card) => {
      const c = SYN.find((x) => x.id === card.dataset.syn), ta = card.querySelector('.syn-code'), out = card.querySelector('.syn-out')
      const run = async () => {
        if (typeof Runner === 'undefined') { out.textContent = 'Python is not available on this page.'; return }
        out.textContent = Runner.pythonState() === 'idle' ? 'Loading Python (first run takes a few seconds)...' : 'Running...'
        try {
          const r = await Runner.runCustom({ packages: [] }, ta.value, 'None')
          out.textContent = ((r.stdout || '').replace(/\n$/, '') + (r.error ? (r.stdout ? '\n' : '') + r.error : '')) || '(nothing printed)'
          out.classList.toggle('bad', !!r.error)
        } catch (e) { out.textContent = e.message; out.classList.add('bad') }
      }
      card.querySelector('.syn-run').addEventListener('click', run)
      ta.addEventListener('keydown', (e) => {
        if ((e.metaKey || e.ctrlKey) && e.key === 'Enter') { e.preventDefault(); run() }
        else if (e.key === 'Tab' && !e.shiftKey) { e.preventDefault(); ta.setRangeText('    ', ta.selectionStart, ta.selectionEnd, 'end') }
      })
      card.querySelector('.syn-reset').addEventListener('click', () => { ta.value = c.code; out.textContent = c.out; out.classList.remove('bad') })
    })
  }

  function pageLesson(key, jump) {
    const t = TOPIC[key]
    if (!t) return pageNotFound()
    if (!t.lesson) { location.hash = `#/problems?topic=${key}`; return }
    const L = t.lesson
    const visuals = L.visuals || []
    const usedVisual = new Set()
    const vis = (i) => { if (i === null || i === undefined || !visuals[i]) return ''; usedVisual.add(i); return `<div class="visual" data-visual="${i}"></div>` }
    const notePrompt = (text) => (text ? `<div class="note-prompt"><span class="note-tag">Write down</span>${inline(text)}</div>` : '')
    const DS = t.group === 'Data Science'
    const GENERIC = {
      signals: DS ? 'The 2 signals you are most likely to forget.' : 'The 2 or 3 signals, in your own words. These are how you will recognize the pattern in a new problem.',
      idea: 'The core idea in one sentence, no code.',
      template: 'Close the lesson and write this template from memory. Then compare, and circle what you got wrong.',
      example: 'The one step that made this example work, in a sentence.',
      yourturn: 'Every Your turn you missed: the right answer and why you missed it.',
      visuals: 'For one input, what the data structure holds after each step.',
      complexity: 'Time and space, each with a one-line reason.',
      interview: 'Your 2-sentence explanation, the way you would say it out loud.',
      mistakes: 'The one mistake you are most likely to make.',
      quiz: 'Any question you missed, and the fact that would have got it right.',
      syntax: 'Each card that was new to you: its one-line example from memory, plus the Watch out.',
    }
    const sec = (id, title, html, note) => (html ? `${id === 'yourturn' && !DS ? '<div class="part-break"><b>Part 2 starts here.</b> Splitting the lesson over two days? Stop above this line on day 1.</div>' : ''}<section class="lesson-sec" id="sec-${id}"><h2>${esc(title)}</h2>${html}${notePrompt(note ?? GENERIC[id])}</section>` : '')
    const parts = []
    if (L.signals?.length) parts.push(['signals', 'When to use it', `<p class="muted">Signals in a problem statement that point to this pattern:</p><ul class="signals">${L.signals.map((s) => `<li>${inline(s)}</li>`).join('')}</ul>`])
    if (L.idea) parts.push(['idea', 'The core idea', md(L.idea)])
    if (t.group === 'Patterns') { const sx = syntaxSection(t); if (sx) parts.push(['syntax', 'Python you will see in this pattern', sx]) }
    const tryHtml = (items, si) => (items || []).map((x, k) => `<div class="tryit"><div class="tryit-q"><span class="tryit-tag">Your turn</span>${md(x.q)}</div>
      <p class="muted small">Work it out on paper or in your head first, then check.</p><button class="btn btn-sm" data-reveal="${si}-${k}">Show answer</button><div class="tryit-a" id="ans-${si}-${k}" hidden>${md(x.a)}</div></div>`).join('')
    for (const [i, s] of (L.sections || []).entries()) parts.push([`s${i}`, s.heading, md(s.body)
      + (s.diagram ? `<figure class="diagram">${s.diagram.svg}<figcaption>${inline(s.diagram.caption)}</figcaption></figure>` : '')
      + vis(s.visual) + (s.lab ? `<div class="lab" data-lab="${esc(s.lab)}"></div>` : '') + tryHtml(s.tryit, i), s.note || (DS ? '' : 'The rule from this section in one sentence, plus a tiny example.')])
    if (L.template) parts.push(['template', 'Python 3 template', LC.codeBlock(L.template, 'python', { numbers: true })])
    if (L.example) parts.push(['example', `Worked example: ${L.example.title || ''}`, md(L.example.problem) + md(L.example.walkthrough) + vis(L.example.visual)])
    const drills = (window.LC_DRILLS || {})[key]
    if (drills?.length) parts.push(['yourturn', 'Your turn: think it through', `<p class="muted">Do these before the problems. Answer on paper or out loud, then check. If you miss one, reread the core idea above.</p>${tryHtml(drills, 'd')}`])
    const rest = visuals.map((_, i) => i).filter((i) => !usedVisual.has(i))
    // Visuals not placed above get their own section (computed after the others are placed)
    const visSecIndex = parts.length
    if (L.complexity) parts.push(['complexity', 'Time and space', md(L.complexity)])
    if (L.interview) parts.push(['interview', 'Explaining it in an interview', md(L.interview)])
    if (L.mistakes?.length) parts.push(['mistakes', 'Common mistakes', `<ul class="mistakes">${L.mistakes.map((m) => `<li>${inline(m)}</li>`).join('')}</ul>`])
    if (L.quiz?.length) parts.push(['quiz', 'Quick check', quizHtml(L.quiz, 'q')])
    const remaining = rest.filter((i) => !usedVisual.has(i))
    if (remaining.length) parts.splice(visSecIndex, 0, ['visuals', 'Step through it', remaining.map((i) => vis(i)).join('')])
    if (L.practice?.length) parts.push(['practice-it', 'Practice it', `<p class="muted">Do these after the Quick check. Untimed first; the timed one once you score about 80%.</p><div class="practice-list">${L.practice.map((x, i) => `<a class="practice-item" href="${esc(x.href)}" ${x.href.startsWith('http') ? 'target="_blank" rel="noopener"' : ''}><b>${i + 1}. ${esc(x.label)}</b><small>${esc(x.note || '')}</small></a>`).join('')}</div>`])
    if (t.order.length) parts.push(['practice', 'Practice problems (easiest first)', problemRows(t.order)])
    const pr = topicProgress(t)
    const idx = TOPICS.indexOf(t)
    const next = TOPICS.slice(idx + 1).find((x) => x.lesson)
    const prev = TOPICS.slice(0, idx).reverse().find((x) => x.lesson)
    shell('learn', `<div class="lesson-layout">
      <nav class="toc"><a href="#/learn" class="muted">&larr; All lessons</a><div class="toc-title">${esc(t.name)}</div>
        ${parts.map(([id, title]) => `<a href="javascript:void 0" data-sec="${id}">${esc(title)}</a>`).join('')}</nav>
      <article class="lesson">
        <div class="eyebrow">${esc(t.group)} lesson</div><h1>${esc(L.title || t.name)}</h1>
        <p class="lead">${inline(L.summary)}</p>
        ${parts.map(([id, title, html, note]) => sec(id, title, html, note)).join('')}
        <div class="lesson-foot">
          <button class="btn ${pr.lesson ? '' : 'btn-primary'}" id="lesson-done">${pr.lesson ? '&#10003; Lesson done (click to undo)' : 'Mark lesson as done'}</button>
          ${L.practice?.length ? `<a class="btn" href="${esc(L.practice[0].href)}">Start practicing</a>` : t.order.length ? `<a class="btn" href="${nextProblem([t.key], { guided: true })}">Start practicing</a>` : ''}
          <span class="grow"></span>
          ${prev ? `<a href="#/learn/${prev.key}">&larr; ${esc(prev.name)}</a>` : ''}
          ${next ? `<a href="#/learn/${next.key}">${esc(next.name)} &rarr;</a>` : ''}
        </div>
      </article></div>`)
    app.querySelectorAll('[data-visual]').forEach((el) => LC.mountVisual(el, visuals[+el.dataset.visual]))
    app.querySelectorAll('[data-lab]').forEach((el) => LC.mountLab && LC.mountLab(el, el.dataset.lab))
    app.querySelectorAll('[data-reveal]').forEach((b) => b.addEventListener('click', () => {
      const box = document.getElementById(`ans-${b.dataset.reveal}`); box.hidden = !box.hidden; b.textContent = box.hidden ? 'Show answer' : 'Hide answer' }))
    if (L.quiz) wireQuiz(app, L.quiz)
    wireSyntax(app)
    app.querySelectorAll('[data-sec]').forEach((a) => a.addEventListener('click', () => document.getElementById(`sec-${a.dataset.sec}`)?.scrollIntoView({ behavior: 'smooth' })))
    if (jump) setTimeout(() => document.getElementById(`sec-${jump}`)?.scrollIntoView(), 50)
    app.querySelector('#lesson-done').addEventListener('click', () => {
      const all = lessonsDone()
      if (all[key]) delete all[key]; else all[key] = true
      save('lc.lessons', all)
      route()
    })
    if (pendingAnchor) { document.getElementById(`sec-${pendingAnchor}`)?.scrollIntoView(); pendingAnchor = null } else window.scrollTo(0, 0)
  }

  // ---------- Problems list ----------

  function pageProblems(params) {
    const f = { topic: params.get('topic') || '', diff: params.get('diff') || '', status: params.get('status') || '', q: params.get('q') || '', tag: params.get('tag') || '' }
    const st = status()
    const tags = [...new Set(PROBLEMS.flatMap((p) => p.tags || []))].sort((a, b) => a.localeCompare(b))
    const list = PROBLEMS.filter((p) => (!f.topic || p.topic === f.topic) && (!f.diff || p.difficulty === f.diff) && (!f.tag || (p.tags || []).includes(f.tag))
      && (!f.status || (f.status === 'todo' ? !st[p.id] : st[p.id] === f.status))
      && (!f.q || `${p.num} ${p.title} ${(p.tags || []).join(' ')} ${topicName(p.topic)}`.toLowerCase().includes(f.q.toLowerCase())))
    const counts = DIFFS.map((d) => { const all = PROBLEMS.filter((p) => p.difficulty === d); return [d, all.filter((p) => st[p.id] === 'solved').length, all.length] })
    const link = (patch) => { const n = { ...f, ...patch }; const qs = Object.entries(n).filter(([, v]) => v).map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join('&'); return `#/problems${qs ? `?${qs}` : ''}` }
    shell('problems', `
      <div class="stats-row">${counts.map(([d, a, b]) => `<div class="stat ${d.toLowerCase()}"><span>${d}</span><b>${a}<small>/${b}</small></b>${bar(a, b)}</div>`).join('')}
        <div class="stat"><span>Total</span><b>${counts.reduce((n, c) => n + c[1], 0)}<small>/${PROBLEMS.length}</small></b></div></div>
      <div class="chips">${['', ...TOPICS.map((t) => t.key)].map((k) => `<a class="chip ${f.topic === k ? 'on' : ''}" href="${link({ topic: k })}">${k ? esc(topicName(k)) : 'All topics'} <small>${k ? TOPIC[k].problems.length : PROBLEMS.length}</small></a>`).join('')}</div>
      <div class="filters">
        <input type="search" id="q" placeholder="Search problems" value="${esc(f.q)}">
        <select id="diff"><option value="">Difficulty</option>${DIFFS.map((d) => `<option ${f.diff === d ? 'selected' : ''}>${d}</option>`).join('')}</select>
        <select id="status"><option value="">Status</option>${[['todo', 'Todo'], ['solved', 'Solved'], ['attempted', 'Attempted']].map(([v, n]) => `<option value="${v}" ${f.status === v ? 'selected' : ''}>${n}</option>`).join('')}</select>
        <select id="tag"><option value="">Tags</option>${tags.map((t) => `<option ${f.tag === t ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select>
        <button class="btn" id="random" title="Open a random unsolved problem from this list">Pick one</button>
        ${Object.values(f).some(Boolean) ? `<a href="#/problems" class="muted">Clear filters</a>` : ''}
        <span class="grow"></span><span class="muted">${list.length} problems</span>
      </div>
      <div class="table-card"><table class="ptable"><thead><tr><th>Status</th><th>Title</th><th>Topic</th><th>Difficulty</th></tr></thead><tbody>
        ${list.map((p) => `<tr data-id="${p.id}"><td>${statusIcon(p.id)}</td><td><a href="#/p/${p.id}">${p.num}. ${esc(p.title)}</a></td><td><a class="muted" href="${link({ topic: p.topic })}">${esc(topicName(p.topic))}</a></td><td>${diffTag(p.difficulty)}</td></tr>`).join('') || '<tr><td colspan="4" class="muted">No problems match.</td></tr>'}
      </tbody></table></div>`)
    const go = (patch) => { location.hash = link(patch) }
    let t
    app.querySelector('#q').addEventListener('input', (e) => { clearTimeout(t); t = setTimeout(() => { go({ q: e.target.value }); setTimeout(() => { const q = app.querySelector('#q'); q.focus(); q.setSelectionRange(q.value.length, q.value.length) }) }, 250) })
    app.querySelector('#diff').addEventListener('change', (e) => go({ diff: e.target.value }))
    app.querySelector('#status').addEventListener('change', (e) => go({ status: e.target.value }))
    app.querySelector('#tag').addEventListener('change', (e) => go({ tag: e.target.value }))
    app.querySelector('#random').addEventListener('click', () => {
      const pool = list.filter((p) => st[p.id] !== 'solved')
      const pick = (pool.length ? pool : list)[Math.floor(Math.random() * (pool.length || list.length))]
      if (pick) location.hash = `#/p/${pick.id}`
    })
    app.querySelectorAll('.ptable tr[data-id]').forEach((tr) => tr.addEventListener('click', (e) => { if (!e.target.closest('a')) location.hash = `#/p/${tr.dataset.id}` }))
  }

  // ---------- Review ----------

  function pageReview() {
    const st = status()
    const rev = revealed()
    const tried = PROBLEMS.filter((p) => st[p.id] === 'attempted')
    const peeked = PROBLEMS.filter((p) => rev[p.id] && st[p.id] === 'solved')
    const recent = load('lc.recent', []).map((r) => PROBLEM[r.id] && { ...PROBLEM[r.id], date: r.date }).filter(Boolean).slice(0, 15)
    shell('review', `<h1>Review</h1><p class="muted">Re-solving a problem a few days later, from memory, is the fastest way to make a pattern stick.</p>
      <div class="review-grid">
        <section class="card"><h3>Attempted, not solved yet (${tried.length})</h3>${tried.length ? problemRows(tried.map((p) => p.id)) : '<p class="muted">Nothing here. Failed submissions show up here until you pass.</p>'}</section>
        <section class="card"><h3>Solved after looking at the solution (${peeked.length})</h3>${peeked.length ? problemRows(peeked.map((p) => p.id)) : '<p class="muted">Problems where you opened the solution before passing. Redo them from scratch.</p>'}</section>
        <section class="card"><h3>Recently solved (warm-up redo)</h3>${recent.length ? problemRows(recent.map((p) => p.id)) : '<p class="muted">Solve a few problems first.</p>'}</section>
      </div>`)
  }

  // ---------- Timed mock ----------

  function activeMock() {
    const m = load('lc.mock', null)
    return m && Date.now() < m.end + 6 * 3600 * 1000 ? m : null
  }
  function pageMock(spec) {
    const topics = (spec || '').split(',').filter((k) => TOPIC[k])
    const m = activeMock()
    const st = status()
    const live = m && Date.now() < m.end
    if (m && (live || !topics.length || m.topics.join(',') === topics.join(','))) {
      const left = Math.max(0, m.end - Date.now())
      shell('mock', `<section class="card mock-card"><div class="eyebrow">Timed mock</div><h1>${live ? 'In progress' : 'Time is up'}</h1>
        <p class="timer-big" id="mock-left">${fmtClock(left)}</p>
        <p class="muted">Two problems, ${m.minutes} minutes. No hints or solutions until the timer ends. Talk through your approach out loud.</p>
        ${problemRows(m.ids)}
        <div class="row-gap">${live ? '<button class="btn" id="mock-end">End the mock now</button>' : `<span>Solved ${m.ids.filter((id) => st[id] === 'solved').length} of ${m.ids.length}. Read both solution walkthroughs now.</span> <button class="btn" id="mock-clear">Clear</button>`}</div></section>`)
      app.querySelector('#mock-end')?.addEventListener('click', () => { save('lc.mock', { ...m, end: Date.now() }); route() })
      app.querySelector('#mock-clear')?.addEventListener('click', () => { localStorage.removeItem('lc.mock'); route() })
      return
    }
    const pool = PROBLEMS.filter((p) => (!topics.length || topics.includes(p.topic)) && !p.kind)
    shell('mock', `<section class="card mock-card"><div class="eyebrow">Timed mock</div><h1>2 problems in 30 minutes</h1>
      <p>${topics.length ? `From: ${topics.map((k) => esc(topicName(k))).join(', ')}.` : 'From any pattern.'} One Easy or Medium and one Medium or Hard, preferring problems you haven't solved. Hints and solutions stay locked until the timer ends.</p>
      <button class="btn btn-primary" id="mock-start" ${pool.length < 2 ? 'disabled' : ''}>Start the timer</button></section>`)
    app.querySelector('#mock-start').addEventListener('click', () => {
      const fresh = pool.filter((p) => st[p.id] !== 'solved')
      const pickFrom = (arr, diffs) => { const a = arr.filter((p) => diffs.includes(p.difficulty)); return a[Math.floor(Math.random() * a.length)] }
      const a = pickFrom(fresh, ['Easy', 'Medium']) || pickFrom(pool, ['Easy', 'Medium']) || pool[0]
      const rest = pool.filter((p) => p !== a)
      const b = pickFrom(fresh.filter((p) => p !== a), ['Medium', 'Hard']) || pickFrom(rest, ['Medium', 'Hard']) || rest[0]
      save('lc.mock', { topics, ids: [a.id, b.id], start: Date.now(), end: Date.now() + 30 * 60000, minutes: 30 })
      route()
    })
  }
  const fmtClock = (ms) => { const s = Math.ceil(ms / 1000); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}` }
  const mockLocks = (id) => { const m = activeMock(); return !!(m && Date.now() < m.end && m.ids.includes(id)) }

  // ---------- Problem page ----------

  let pendingAnchor = null
  const ui = { tab: 'desc', consoleTab: 'cases', caseAt: 0, resultAt: 0, running: false }

  function pageProblem(id) {
    const p = PROBLEM[id]
    if (!p) return pageNotFound()
    const t = TOPIC[p.topic]
    const idx = PROBLEMS.indexOf(p)
    const prev = PROBLEMS[idx - 1]
    const next = PROBLEMS[idx + 1]
    if (ui.problem !== id) {
      const teach = load('lc.teachFirst', true) && p.learn && status()[id] !== 'solved'
      Object.assign(ui, { problem: id, tab: teach ? 'learn' : 'desc', consoleTab: 'cases', caseAt: 0, resultAt: 0, result: null, submit: null, cases: null })
    }
    const lang = p.kind === 'sql' ? 'SQL' : 'Python 3'
    shell('problems', `<div class="pbar"><a href="#/problems?topic=${p.topic}" class="muted">&larr; ${esc(t.name)}</a>
        <span class="pbar-nav">${prev ? `<a class="icon-btn" href="#/p/${prev.id}" title="Previous problem">&lsaquo;</a>` : ''}${next ? `<a class="icon-btn" href="#/p/${next.id}" title="Next problem">&rsaquo;</a>` : ''}</span>
        <span class="grow"></span><span id="mock-bar"></span>
        ${p.learn ? `<label class="toggle" title="Open the step-by-step Learn tab first on problems you haven't solved"><input type="checkbox" id="teach-first" ${load('lc.teachFirst', true) ? 'checked' : ''}> Teach me first</label>` : ''}
        ${t.lesson ? `<a class="btn btn-sm" href="#/learn/${t.key}">Lesson: ${esc(t.name)}</a>` : ''}</div>
      <div class="split" id="split">
        <section class="pane left"><div class="tabs" id="ltabs"></div><div class="pane-body" id="lbody"></div></section>
        <div class="gutter-drag" id="drag" title="Drag to resize"></div>
        <section class="pane right">
          <div class="editor-head"><span class="lang">${lang}</span><span class="grow"></span>
            <span class="py-state" id="py-state"></span>
            <button class="btn btn-sm" id="reset" title="Put the starter code back">Reset code</button></div>
          <div class="editor-wrap" id="editor"></div>
          <div class="console"><div class="tabs" id="ctabs"></div><div class="console-body" id="cbody"></div>
            <div class="console-actions"><span class="muted small">Ctrl/Cmd + Enter runs, add Shift to submit</span><span class="grow"></span>
              <button class="btn" id="run">Run</button><button class="btn btn-submit" id="submit">Submit</button></div></div>
        </section>
      </div>`, { full: true })
    const w = load('lc.split', 45)
    app.querySelector('.pane.left').style.flexBasis = `${w}%`
    wireDrag()
    mountEditor(p)
    drawLeft(p)
    drawConsole(p)
    app.querySelector('#teach-first')?.addEventListener('change', (e) => save('lc.teachFirst', e.target.checked))
    app.querySelector('#run').addEventListener('click', () => run(p, false))
    app.querySelector('#submit').addEventListener('click', () => run(p, true))
    app.querySelector('#reset').addEventListener('click', () => {
      LC.editor.setValue(starterOf(p))
      localStorage.removeItem(`lc.code.${p.id}`)
    })
    if (!p.kind || p.kind === 'pandas') {
      const ps = app.querySelector('#py-state')
      const label = { idle: '', loading: 'Loading Python...', ready: 'Python ready', failed: 'Python failed to load' }
      const paint = () => { const s = p.kind ? '' : LCJudge.state(); ps.textContent = label[s] || ''; ps.className = `py-state ${s}` }
      if (!p.kind) { LCJudge.onState(paint); LCJudge.warm().catch(() => {}) } else Runner.warmPython()
      paint()
    }
    tickMock(p)
  }

  function tickMock(p) {
    const el = app.querySelector('#mock-bar')
    const m = activeMock()
    if (!el || !m || !m.ids.includes(p.id) || Date.now() > m.end) return
    const tick = () => {
      if (!document.body.contains(el)) return
      const left = m.end - Date.now()
      el.innerHTML = left > 0 ? `<a href="#/mock" class="mock-pill">Mock: ${fmtClock(left)} left</a>` : '<a href="#/mock" class="mock-pill over">Mock time is up</a>'
      if (left > 0) setTimeout(tick, 1000)
    }
    tick()
  }

  function wireDrag() {
    const drag = app.querySelector('#drag')
    const split = app.querySelector('#split')
    const left = app.querySelector('.pane.left')
    drag.addEventListener('pointerdown', (e) => {
      drag.setPointerCapture(e.pointerId)
      const move = (ev) => {
        const r = split.getBoundingClientRect()
        const pct = Math.min(75, Math.max(25, ((ev.clientX - r.left) / r.width) * 100))
        left.style.flexBasis = `${pct}%`
        save('lc.split', Math.round(pct))
        LC.editor?.refresh()
      }
      const up = () => { drag.removeEventListener('pointermove', move); drag.removeEventListener('pointerup', up) }
      drag.addEventListener('pointermove', move)
      drag.addEventListener('pointerup', up)
    })
  }

  const starterOf = (p) => (p.kind ? LC.text(p.q.starter) : p.starter)

  // CodeMirror 5 when it loaded from the CDN, otherwise a plain textarea with Tab and auto-indent
  function mountEditor(p) {
    const el = app.querySelector('#editor')
    const saved = localStorage.getItem(`lc.code.${p.id}`)
    const value = saved !== null ? saved : starterOf(p)
    const persist = (v) => { try { localStorage.setItem(`lc.code.${p.id}`, v) } catch (e) { /* full */ } }
    const keys = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); run(p, e.shiftKey); return true }
      return false
    }
    if (window.CodeMirror) {
      const cm = window.CodeMirror(el, {
        value, mode: p.kind === 'sql' ? 'text/x-sql' : 'python', theme: theme() === 'dark' ? 'material-darker' : 'default',
        lineNumbers: true, indentUnit: 4, tabSize: 4, indentWithTabs: false, matchBrackets: true, autoCloseBrackets: true,
        extraKeys: {
          Tab: (c) => (c.somethingSelected() ? c.indentSelection('add') : c.replaceSelection('    ', 'end')),
          'Shift-Tab': (c) => c.indentSelection('subtract'),
          'Ctrl-/': 'toggleComment', 'Cmd-/': 'toggleComment',
        },
      })
      cm.on('change', () => { persist(cm.getValue()); cm.getAllMarks().forEach((m) => m.clear()); cm.eachLine((l) => cm.removeLineClass(l, 'background', 'err-line')) })
      cm.on('keydown', (c, e) => keys(e))
      LC.editor = {
        cm, getValue: () => cm.getValue(), setValue: (v) => cm.setValue(v), focus: () => cm.focus(), refresh: () => cm.refresh(),
        markLine: (n) => { if (n && n <= cm.lineCount()) cm.addLineClass(n - 1, 'background', 'err-line') },
      }
      setTimeout(() => cm.refresh())
      return
    }
    el.innerHTML = `<textarea spellcheck="false" class="plain-editor" aria-label="Code editor">${esc(value)}</textarea>`
    const ta = el.querySelector('textarea')
    ta.addEventListener('input', () => persist(ta.value))
    ta.addEventListener('keydown', (e) => {
      if (keys(e)) return
      if (e.key === 'Tab') {
        e.preventDefault()
        const s = ta.selectionStart
        ta.setRangeText('    ', s, ta.selectionEnd, 'end')
        persist(ta.value)
      } else if (e.key === 'Enter') {
        const s = ta.selectionStart
        const lineStart = ta.value.lastIndexOf('\n', s - 1) + 1
        const line = ta.value.slice(lineStart, s)
        let indent = line.match(/^\s*/)[0]
        if (/:\s*$/.test(line)) indent += '    '
        e.preventDefault()
        ta.setRangeText('\n' + indent, s, ta.selectionEnd, 'end')
        persist(ta.value)
      }
    })
    LC.editor = { cm: null, getValue: () => ta.value, setValue: (v) => { ta.value = v }, focus: () => ta.focus(), refresh: () => {}, markLine: () => {} }
  }

  // ----- Left pane: description, guided, hints, solution, submissions -----

  function drawLeft(p) {
    const tabs = p.learn ? [['learn', 'Learn this problem'], ['desc', 'Description']] : [['desc', 'Description']]
    if (p.guided?.length) tabs.push(['guided', 'Guided'])
    tabs.push(['hints', 'Hints'], ['solution', 'Solution'], ['subs', 'Submissions'])
    if (!tabs.some(([k]) => k === ui.tab)) ui.tab = 'desc'
    const lt = app.querySelector('#ltabs')
    lt.innerHTML = tabs.map(([k, n]) => `<button class="tab ${ui.tab === k ? 'on' : ''}" data-tab="${k}">${n}</button>`).join('')
    lt.querySelectorAll('[data-tab]').forEach((b) => b.addEventListener('click', () => { ui.tab = b.dataset.tab; drawLeft(p) }))
    const body = app.querySelector('#lbody')
    body.scrollTop = 0
    const fn = { learn: leftLearn, desc: leftDesc, guided: leftGuided, hints: leftHints, solution: leftSolution, subs: leftSubs }[ui.tab]
    fn(p, body)
  }

  // Step-by-step walkthrough of one problem: restate, brute force, insight, trace, then the solution in chunks
  function leftLearn(p, body) {
    const L = p.learn
    if (mockLocks(p.id)) { body.innerHTML = '<p class="muted">The walkthrough is locked during a timed mock.</p>'; return }
    const stages = [
      ['In plain words', md(L.restate)],
      ['The obvious way (brute force), and why it is slow', md(L.brute)],
      ['The key insight', md(L.insight)],
      ['Trace it on Example 1', md(L.trace)],
      ...L.chunks.map((c, i) => [`Build the solution, part ${i + 1} of ${L.chunks.length}`, LC.codeBlock(c.code) + md(c.explain)]),
    ]
    const all = load('lc.learnAt', {})
    const at = Math.min(all[p.id] ?? 1, stages.length)
    const setAt = (n) => { const a = load('lc.learnAt', {}); a[p.id] = n; save('lc.learnAt', a); drawLeft(p) }
    const ex = p.examples?.[0]
    body.innerHTML = `<h1 class="ptitle-big">${p.num}. ${esc(p.title)}</h1>
      <div class="pmeta">${diffTag(p.difficulty)}${(p.tags || []).map((g) => `<span class="tag">${esc(g)}</span>`).join('')}${statusIcon(p.id)}</div>
      <p class="muted">Read one step at a time. Before opening the next step, guess what it will say: that is where the learning happens.</p>
      ${ex ? `<pre class="ex learn-ex"><b>Example 1:</b> ${esc(ex.input)}  ->  ${esc(ex.output)}</pre>` : ''}
      <div class="lsteps">${stages.slice(0, at).map(([h, html], i) => `<section class="lstep ${i === at - 1 ? 'current' : ''}"><div class="lstep-head"><span class="gnum">${i + 1}</span><b>${esc(h)}</b></div>${html}</section>`).join('')}</div>
      <div class="row-gap">${at < stages.length
        ? `<button class="btn btn-primary" id="l-next">Next: ${esc(stages[at][0])}</button><button class="btn" id="l-all">Show everything</button>`
        : `<div class="callout ok-box"><b>Your turn.</b> Close this, then write the solution yourself in the editor${p.guided?.length ? ', or warm up with guided mode first (fill in the key lines)' : ''}. Try not to copy from above: rebuilding it from memory is the practice.
            <div class="row-gap">${p.guided?.length ? '<button class="btn btn-primary" id="l-guided">Guided mode</button>' : ''}<button class="btn" id="l-desc">Read the full description</button><button class="btn" id="l-code">Go to the editor</button><button class="btn" id="l-restart">Start the walkthrough over</button></div></div>`}</div>`
    body.querySelector('#l-next')?.addEventListener('click', () => { setAt(at + 1); requestAnimationFrame(() => { const c = app.querySelector('.lstep.current'); c?.scrollIntoView({ behavior: 'smooth', block: 'start' }) }) })
    body.querySelector('#l-all')?.addEventListener('click', () => setAt(stages.length))
    body.querySelector('#l-guided')?.addEventListener('click', () => { ui.tab = 'guided'; drawLeft(p) })
    body.querySelector('#l-desc')?.addEventListener('click', () => { ui.tab = 'desc'; drawLeft(p) })
    body.querySelector('#l-code')?.addEventListener('click', () => LC.editor.focus())
    body.querySelector('#l-restart')?.addEventListener('click', () => setAt(1))
  }

  function leftDesc(p, body) {
    const t = TOPIC[p.topic]
    const head = `<h1 class="ptitle-big">${p.num}. ${esc(p.title)}</h1>
      <div class="pmeta">${diffTag(p.difficulty)}${(p.tags || []).map((g) => `<span class="tag">${esc(g)}</span>`).join('')}${statusIcon(p.id)}</div>`
    if (p.kind) {
      const q = p.q
      const tables = p.kind === 'sql' && q.tables ? `<h3>Tables</h3>${q.tables.map((tb) => `<div class="eyebrow">${esc(tb.name)}</div>${dataTable(tb.columns.map((c) => c[0]), tb.rows)}`).join('')}` : ''
      body.innerHTML = `${head}<div class="statement">${md(q.prompt)}</div>${tables}
        <p class="muted small">From the data science assessment bank. Run checks your ${p.kind === 'sql' ? 'query against the expected output' : 'code against the sample tests'}; Submit does the same and records the result.</p>`
      return
    }
    const guidedBanner = p.guided?.length && status()[p.id] !== 'solved'
      ? `<div class="callout guide"><b>New to this one?</b> Guided mode breaks it into small steps with questions, then you write the code. <button class="btn btn-sm btn-primary" id="to-guided">Start guided mode</button></div>` : ''
    const examples = (p.examples || []).map((e, i) => `<div class="example"><b>Example ${i + 1}:</b>
      <pre class="ex"><b>Input:</b> ${esc(e.input)}\n<b>Output:</b> ${esc(e.output)}${e.explain ? `\n<b>Explanation:</b> ${esc(e.explain)}` : ''}</pre></div>`).join('')
    body.innerHTML = `${head}
      ${p.teach ? `<div class="teach"><div class="eyebrow">Learn it first${p.concept ? `: ${esc(p.concept)}` : ''}</div>${md(p.teach)}</div>` : ''}
      ${guidedBanner}
      <div class="statement">${md(p.statement)}</div>
      ${examples}
      ${p.constraints?.length ? `<h3>Constraints</h3><ul class="constraints">${p.constraints.map((c) => `<li>${inline(c)}</li>`).join('')}</ul>` : ''}
      ${t.lesson ? `<div class="callout"><b>Pattern:</b> ${esc(t.name)}. Stuck? <a href="#/learn/${t.key}">Review the lesson</a> (template and visualizer).</div>` : ''}`
    body.querySelector('#to-guided')?.addEventListener('click', () => { ui.tab = 'guided'; drawLeft(p) })
  }

  function dataTable(cols, rows) {
    const cell = (v) => (v === null || v === undefined ? '<td class="null">NULL</td>' : `<td>${esc(typeof v === 'number' ? +v.toFixed(4) : v)}</td>`)
    return `<div class="md-table"><table><thead><tr>${cols.map((c) => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${rows.length ? rows.map((r) => `<tr>${r.map(cell).join('')}</tr>`).join('') : `<tr><td colspan="${cols.length}" class="null">no rows</td></tr>`}</tbody></table></div>`
  }

  function leftGuided(p, body) {
    const steps = p.guided
    const prog = load('lc.guided', {})
    const at = Math.min(prog[p.id] || 0, steps.length)
    const setAt = (n) => { const g = load('lc.guided', {}); g[p.id] = n; save('lc.guided', g); drawLeft(p) }
    const done = steps.slice(0, at).map((s, i) => `<div class="gstep done"><div class="gnum">${i + 1}</div><div>${md(s.q)}${s.kind === 'mcq' ? `<p class="ok">&#10003; ${inline(s.options[s.answer])}</p>` : LC.codeBlock(fillAnswer(s))}</div></div>`).join('')
    let cur = ''
    if (at < steps.length) {
      const s = steps[at]
      if (s.kind === 'mcq') {
        cur = `<div class="gstep current"><div class="gnum">${at + 1}</div><div>${md(s.q)}<div class="quiz-opts">${s.options.map((o, j) => `<button class="opt" data-o="${j}">${inline(o)}</button>`).join('')}</div><div class="quiz-exp" hidden></div></div></div>`
      } else {
        let k = 0
        const code = esc(s.code).replace(/___/g, () => `<input class="blank" data-b="${k++}" size="${Math.max(4, (s.blanks[k - 1] || '').split('|')[0].length + 1)}" autocomplete="off" spellcheck="false">`)
        cur = `<div class="gstep current"><div class="gnum">${at + 1}</div><div>${md(s.q)}<pre class="code fill"><code>${code}</code></pre>
          <div class="row-gap"><button class="btn btn-primary" id="fill-check">Check</button><button class="btn" id="fill-show">Show answer</button></div><div class="quiz-exp" hidden></div></div></div>`
      }
    } else {
      cur = `<div class="callout ok-box"><b>All steps done.</b> Now write the whole solution in the editor on the right, then Run it on the examples and Submit.
        <div class="row-gap"><button class="btn btn-primary" id="go-code">Go to the editor</button><button class="btn" id="g-restart">Restart guided steps</button></div></div>`
    }
    body.innerHTML = `<h2>Guided mode</h2><p class="muted">Answer each small question to build the solution one idea at a time. Step ${Math.min(at + 1, steps.length)} of ${steps.length}.</p>
      <div class="gsteps">${done}${cur}</div>`
    const s = steps[at]
    body.querySelectorAll('.gstep.current .opt').forEach((b) => b.addEventListener('click', () => {
      const right = +b.dataset.o === s.answer
      b.classList.add(right ? 'right' : 'wrong')
      const exp = body.querySelector('.gstep.current .quiz-exp')
      exp.hidden = false
      exp.innerHTML = right ? `<b>Correct.</b> ${md(s.explain || '')}<button class="btn btn-primary btn-sm" id="g-next">Next step</button>`
        : `<b>Not quite.</b> Think about what the problem needs at this moment and try another option. <button class="btn btn-sm" id="g-show">Show me</button>`
      body.querySelector('#g-next')?.addEventListener('click', () => setAt(at + 1))
      body.querySelector('#g-show')?.addEventListener('click', () => {
        body.querySelectorAll('.gstep.current .opt')[s.answer].classList.add('right')
        exp.innerHTML = `<b>Answer:</b> ${inline(s.options[s.answer])}. ${md(s.explain || '')}<button class="btn btn-primary btn-sm" id="g-next">Next step</button>`
        body.querySelector('#g-next').addEventListener('click', () => setAt(at + 1))
      })
    }))
    body.querySelector('#fill-check')?.addEventListener('click', () => {
      const inputs = [...body.querySelectorAll('.blank')]
      const norm = (x) => x.replace(/\s+/g, '').replace(/"/g, "'")
      let all = true
      inputs.forEach((inp, i) => {
        const ok = s.blanks[i].split('|').some((a) => norm(a) === norm(inp.value))
        inp.classList.toggle('right', ok)
        inp.classList.toggle('wrong', !ok)
        all = all && ok
      })
      const exp = body.querySelector('.gstep.current .quiz-exp')
      exp.hidden = false
      exp.innerHTML = all ? `<b>Correct.</b> ${md(s.explain || '')}<button class="btn btn-primary btn-sm" id="g-next">Next step</button>` : 'Some blanks are not right yet (red). Fix them, or use Show answer.'
      body.querySelector('#g-next')?.addEventListener('click', () => setAt(at + 1))
    })
    body.querySelector('#fill-show')?.addEventListener('click', () => {
      body.querySelectorAll('.blank').forEach((inp, i) => { inp.value = s.blanks[i].split('|')[0]; inp.classList.add('shown') })
      const exp = body.querySelector('.gstep.current .quiz-exp')
      exp.hidden = false
      exp.innerHTML = `${md(s.explain || '')}<button class="btn btn-primary btn-sm" id="g-next">Next step</button>`
      body.querySelector('#g-next').addEventListener('click', () => setAt(at + 1))
    })
    body.querySelector('#go-code')?.addEventListener('click', () => LC.editor.focus())
    body.querySelector('#g-restart')?.addEventListener('click', () => setAt(0))
  }
  function fillAnswer(s) { let k = 0; return s.code.replace(/___/g, () => s.blanks[k++].split('|')[0]) }

  function leftHints(p, body) {
    if (p.kind) {
      body.innerHTML = `<h2>Approach</h2><ul>${[].concat(p.q.approach || []).map((a) => `<li>${inline(a)}</li>`).join('')}</ul>`
      return
    }
    if (mockLocks(p.id)) { body.innerHTML = '<p class="muted">Hints are locked during a timed mock.</p>'; return }
    const shown = load('lc.hints', {})[p.id] || 0
    body.innerHTML = `<h2>Hints</h2><p class="muted">Open one at a time. Try for a few minutes after each.</p>
      ${p.hints.map((h, i) => (i < shown ? `<div class="hint"><b>Hint ${i + 1}</b>${md(h)}</div>` : '')).join('')}
      ${shown < p.hints.length ? `<button class="btn" id="more-hint">Show hint ${shown + 1} of ${p.hints.length}</button>` : '<p class="muted">That is every hint. The Solution tab has a full walkthrough.</p>'}`
    body.querySelector('#more-hint')?.addEventListener('click', () => { const h = load('lc.hints', {}); h[p.id] = shown + 1; save('lc.hints', h); drawLeft(p) })
  }

  function leftSolution(p, body) {
    if (mockLocks(p.id)) { body.innerHTML = '<p class="muted">The solution is locked during a timed mock.</p>'; return }
    const isRevealed = revealed()[p.id] || status()[p.id] === 'solved'
    if (!isRevealed) {
      body.innerHTML = `<div class="reveal"><h2>Solution</h2><p>Try the hints first. Struggling for a while is how the pattern sticks.</p>
        <p class="muted">If you open it before solving, this problem goes on your Review list so you can redo it from scratch later.</p>
        <button class="btn btn-primary" id="reveal">Reveal the solution</button></div>`
      body.querySelector('#reveal').addEventListener('click', () => { const r = revealed(); r[p.id] = true; save('lc.revealed', r); drawLeft(p) })
      return
    }
    if (p.kind) {
      const q = p.q
      body.innerHTML = `<h2>Solution</h2>${LC.codeBlock(LC.text(q.solution), p.kind === 'sql' ? 'sql' : 'python', { numbers: true })}
        ${q.walkthrough ? `<h3>Line by line</h3><ul class="walk-list">${[].concat(q.walkthrough).map((w) => `<li>${inline(w)}</li>`).join('')}</ul>` : ''}
        ${q.mistakes ? `<h3>Common mistakes</h3><ul>${[].concat(q.mistakes).map((w) => `<li>${inline(w)}</li>`).join('')}</ul>` : ''}`
      return
    }
    body.innerHTML = `<h2>Approach</h2>${md(p.approach)}
      <p class="cx"><span>Time <b>${esc(p.complexity?.[0] || '')}</b></span><span>Space <b>${esc(p.complexity?.[1] || '')}</b></span></p>
      <h3>Python 3 solution</h3>${LC.codeBlock(p.solution, 'python', { numbers: true })}
      <button class="btn btn-sm" id="copy-sol">Copy into the editor</button>
      <h3>Line by line</h3>
      <div class="walk">${p.walkthrough.map(([c, e]) => `<div class="walk-row"><pre class="code"><code>${LC.highlight(c)}</code></pre><div>${md(e)}</div></div>`).join('')}</div>`
    body.querySelector('#copy-sol').addEventListener('click', () => { LC.editor.setValue(p.solution) })
  }

  function leftSubs(p, body) {
    const subs = load('lc.subs', {})[p.id] || []
    body.innerHTML = `<h2>Submissions</h2>${subs.length ? `<table class="subs"><thead><tr><th>When</th><th>Result</th><th>Tests</th><th></th></tr></thead><tbody>${subs.map((s, i) => `<tr><td>${new Date(s.t).toLocaleString()}</td><td class="${s.ok ? 'ok' : 'bad'}">${esc(s.verdict)}</td><td>${s.passed}/${s.total}</td><td>${s.code ? `<button class="btn btn-sm" data-load="${i}">Load code</button>` : ''}</td></tr>`).join('')}</tbody></table>` : '<p class="muted">No submissions yet.</p>'}`
    body.querySelectorAll('[data-load]').forEach((b) => b.addEventListener('click', () => LC.editor.setValue(subs[+b.dataset.load].code)))
  }

  function recordSub(p, verdict, ok, passed, total, code) {
    const all = load('lc.subs', {})
    const list = all[p.id] || []
    list.unshift({ t: Date.now(), verdict, ok, passed, total, code: code.slice(0, 20000) })
    all[p.id] = list.slice(0, 10)
    save('lc.subs', all)
    if (ok) { setStatus(p.id, 'solved'); noteSolved(p.id) } else setStatus(p.id, 'attempted')
  }

  // ----- Console: test cases and results -----

  const pyLit = (v) => JSON.stringify(v).replace(/\bnull\b/g, 'None').replace(/\btrue\b/g, 'True').replace(/\bfalse\b/g, 'False')
  function parseLit(s) {
    // Accept Python or JSON literals: True/False/None and single quoted strings
    let out = ''
    let q = null
    for (let i = 0; i < s.length; i++) {
      const ch = s[i]
      if (q) {
        if (ch === '\\') { out += ch + s[++i]; continue }
        if (ch === q) { out += '"'; q = null; continue }
        out += ch === '"' ? '\\"' : ch
        continue
      }
      if (ch === "'" || ch === '"') { q = ch; out += '"'; continue }
      out += ch
    }
    out = out.replace(/\bNone\b/g, 'null').replace(/\bTrue\b/g, 'true').replace(/\bFalse\b/g, 'false').replace(/,\s*([\]}])/g, '$1').replace(/\(/g, '[').replace(/\)/g, ']')
    return JSON.parse(out)
  }
  function caseFields(p) { return p.design ? [['operations', 0], ['arguments', 1]] : p.params.map(([n], i) => [n, i]) }
  function initCases(p) {
    if (ui.cases) return
    const saved = load('lc.cases', {})[p.id]
    ui.cases = saved || p.examples.map((e) => ({ fields: e.args.map(pyLit) }))
  }
  function saveCases(p) { const all = load('lc.cases', {}); all[p.id] = ui.cases; save('lc.cases', all) }

  function drawConsole(p) {
    const ct = app.querySelector('#ctabs')
    const tabs = p.kind ? [['result', 'Result']] : [['cases', 'Testcase'], ['result', 'Test Result']]
    if (p.kind) ui.consoleTab = 'result'
    ct.innerHTML = tabs.map(([k, n]) => `<button class="tab ${ui.consoleTab === k ? 'on' : ''}" data-ct="${k}">${n}</button>`).join('')
    ct.querySelectorAll('[data-ct]').forEach((b) => b.addEventListener('click', () => { ui.consoleTab = b.dataset.ct; drawConsole(p) }))
    const body = app.querySelector('#cbody')
    if (ui.consoleTab === 'cases') {
      initCases(p)
      ui.caseAt = Math.min(ui.caseAt, ui.cases.length - 1)
      const c = ui.cases[ui.caseAt]
      body.innerHTML = `<div class="case-tabs">${ui.cases.map((_, i) => `<button class="case ${i === ui.caseAt ? 'on' : ''}" data-case="${i}">Case ${i + 1}${ui.cases.length > 1 ? `<span class="x" data-del="${i}" title="Remove">&times;</span>` : ''}</button>`).join('')}
        ${ui.cases.length < 8 ? '<button class="case add" id="add-case" title="Add a test case of your own">+</button>' : ''}<span class="grow"></span><button class="btn btn-sm" id="reset-cases" title="Back to the examples">Reset cases</button></div>
        ${caseFields(p).map(([n, i]) => `<label class="field"><span>${esc(n)} =</span><textarea rows="1" data-field="${i}" spellcheck="false">${esc(c.fields[i])}</textarea></label>`).join('')}
        <p class="muted small">Edit the values or add a case. For your own cases, the expected answer comes from the reference solution.</p>`
      body.querySelectorAll('[data-case]').forEach((b) => b.addEventListener('click', (e) => {
        if (e.target.dataset.del !== undefined) { ui.cases.splice(+e.target.dataset.del, 1); saveCases(p) } else ui.caseAt = +b.dataset.case
        drawConsole(p)
      }))
      body.querySelector('#add-case')?.addEventListener('click', () => { ui.cases.push({ fields: [...ui.cases[ui.caseAt].fields] }); ui.caseAt = ui.cases.length - 1; saveCases(p); drawConsole(p) })
      body.querySelector('#reset-cases').addEventListener('click', () => { ui.cases = null; const all = load('lc.cases', {}); delete all[p.id]; save('lc.cases', all); ui.caseAt = 0; drawConsole(p) })
      body.querySelectorAll('[data-field]').forEach((ta) => {
        const fit = () => { ta.style.height = 'auto'; ta.style.height = `${Math.min(ta.scrollHeight, 160)}px` }
        fit()
        ta.addEventListener('input', () => { ui.cases[ui.caseAt].fields[+ta.dataset.field] = ta.value; saveCases(p); fit() })
      })
      return
    }
    body.innerHTML = resultHtml(p)
    body.querySelectorAll('[data-res]').forEach((b) => b.addEventListener('click', () => { ui.resultAt = +b.dataset.res; drawConsole(p) }))
    body.querySelector('#hint-more')?.addEventListener('click', () => { ui.tab = 'hints'; const h = load('lc.hints', {}); h[p.id] = Math.max(h[p.id] || 0, 1); save('lc.hints', h); drawLeft(p) })
    body.querySelector('#see-walk')?.addEventListener('click', () => { ui.tab = 'solution'; drawLeft(p) })
    body.querySelector('#eb-check')?.addEventListener('click', () => {
      const all = load('lc.explain', {})
      all[p.id] = { trick: body.querySelector('#eb-trick').value.trim(), cost: body.querySelector('#eb-cost').value.trim(), checked: true }
      save('lc.explain', all)
      drawConsole(p)
    })
    body.querySelector('#go-guided')?.addEventListener('click', () => { ui.tab = 'guided'; drawLeft(p) })
  }

  const io = (label, v, cls = '') => `<div class="io ${cls}"><div class="io-label">${label}</div><pre>${esc(v)}</pre></div>`

  function resultHtml(p) {
    if (ui.running) return `<div class="running"><span class="spinner"></span> ${esc(ui.running)}</div>`
    const r = ui.result
    if (!r) return '<p class="muted">Run your code to see results here.</p>'
    if (r.fatal) return `<div class="verdict bad">${esc(r.title || 'Error')}</div><pre class="err">${esc(r.fatal)}</pre>`
    if (r.kind === 'sql') {
      const res = r.res
      return `<div class="verdict ${res.pass ? 'ok' : 'bad'}">${res.pass ? 'Accepted' : 'Wrong Answer'}</div>
        <p>${esc(res.reason || '')}</p>${res.error ? `<pre class="err">${esc(res.error)}</pre>` : ''}
        <div class="two-col">${res.got ? `<div><div class="io-label">Your output</div>${dataTable(res.got.columns, res.got.rows)}</div>` : ''}
        ${res.expected ? `<div><div class="io-label">Expected</div>${dataTable(res.expected.columns, res.expected.rows)}</div>` : ''}</div>`
    }
    if (r.kind === 'pandas') {
      const res = r.res
      const passed = res.tests.filter((t) => t.pass).length
      return `<div class="verdict ${!res.error && passed === res.tests.length ? 'ok' : 'bad'}">${res.error ? 'Error' : passed === res.tests.length ? 'Accepted' : 'Wrong Answer'} <small>${passed}/${res.tests.length} tests passed</small></div>
        ${res.error ? `<pre class="err">${esc(res.error)}</pre>` : ''}
        <ul class="test-list">${res.tests.map((t) => `<li class="${t.pass ? 'ok' : 'bad'}">${t.pass ? '&#10003;' : '&#10007;'} ${esc(t.name)}${t.message ? `<div class="muted small">${esc(t.message)}</div>` : ''}</li>`).join('')}</ul>
        ${res.stdout ? io('Stdout', res.stdout) : ''}`
    }
    if (r.mode === 'run') {
      const all = r.cases.every((c) => c.pass)
      const c = r.cases[Math.min(ui.resultAt, r.cases.length - 1)]
      return `<div class="verdict ${all ? 'ok' : 'bad'}">${r.cases.some((x) => x.error) ? (r.cases.find((x) => x.error).tle ? 'Time Limit Exceeded' : 'Runtime Error') : all ? 'Accepted' : 'Wrong Answer'} <small>Runtime ${Math.round(r.cases.reduce((n, x) => n + (x.ms || 0), 0))} ms</small></div>
        <div class="case-tabs">${r.cases.map((x, i) => `<button class="case ${i === ui.resultAt ? 'on' : ''}" data-res="${i}"><span class="dot ${x.pass ? 'ok' : 'bad'}"></span>Case ${i + 1}</button>`).join('')}</div>
        ${caseDetail(p, c)}`
    }
    // Submit
    if (r.allPassed) {
      return `<div class="verdict ok">Accepted <small>${r.total}/${r.total} testcases passed &middot; ${Math.round(r.ms)} ms total</small></div>
        <p>Nice work. Before moving on, read the line-by-line walkthrough and compare it with your code: is there a simpler line, or an edge case you handled by luck?</p>
        ${explainBack(p)}
        <div class="row-gap"><button class="btn" id="see-walk">See the walkthrough</button>${nextAfter(p)}</div>`
    }
    const f = r.fail
    const kind = f.tle ? 'Time Limit Exceeded' : f.error ? 'Runtime Error' : 'Wrong Answer'
    return `<div class="verdict bad">${kind} <small>${r.passed}/${r.total} testcases passed</small></div>
      ${caseDetail(p, f)}
      ${coach(p, f)}`
  }

  // After solving: say the trick and the complexity in your own words, then compare with the reference
  function explainBack(p) {
    const saved = load('lc.explain', {})[p.id]
    if (saved?.checked) {
      return `<div class="explain-back"><div class="eyebrow">Explain it back</div>
        <div class="two-col"><div><div class="io-label">You said</div><p>${esc(saved.trick)}</p><p class="muted">${esc(saved.cost)}</p></div>
        <div><div class="io-label">Reference</div>${md(p.approach || '')}<p class="muted">Time ${esc(p.complexity?.[0] || '')}, space ${esc(p.complexity?.[1] || '')}</p></div></div>
        <p class="small muted">Did you name the same trick and the same Big-O? If not, re-read the insight step in the Learn tab.</p></div>`
    }
    return `<div class="explain-back"><div class="eyebrow">Explain it back (30 seconds, like in an interview)</div>
      <label class="field"><span>What was the trick? Which pattern, and why does it work?</span><textarea id="eb-trick" rows="2">${esc(saved?.trick || '')}</textarea></label>
      <label class="field"><span>Time and space complexity, and why?</span><textarea id="eb-cost" rows="1">${esc(saved?.cost || '')}</textarea></label>
      <button class="btn btn-primary btn-sm" id="eb-check">Compare with the reference</button></div>`
  }

  function nextAfter(p) {
    const t = TOPIC[p.topic]
    const st = status()
    const n = t.order.map((id) => PROBLEM[id]).find((x) => x.id !== p.id && st[x.id] !== 'solved')
    return n ? `<a class="btn btn-primary" href="#/p/${n.id}">Next in ${esc(t.name)}: ${esc(n.title)}</a>` : `<a class="btn btn-primary" href="#/">Back to the roadmap</a>`
  }

  function caseDetail(p, c) {
    if (!c) return ''
    let html = ''
    if (c.error) html += `<pre class="err">${esc(c.error)}${c.line ? `\n(line ${c.line} of your code)` : ''}</pre>`
    if (c.inputText) html += io('Input', c.inputText)
    if (c.note) html += `<div class="note">This test checks: <b>${esc(c.note)}</b></div>`
    if (!c.error) html += io('Output', c.gotText, c.pass ? '' : 'bad')
    if (c.expectedText !== undefined) html += io('Expected', c.expectedText, 'exp')
    if (c.why) html += `<p class="muted">${esc(c.why)}</p>`
    if (c.stdout) html += io('Stdout (your prints)', c.stdout)
    return html
  }

  // Targeted help after a failed submission: the problem's own tip for this kind of failure, a general tip,
  // and links to the next hint, the lesson and guided mode
  function coach(p, f) {
    const tips = []
    const mh = p.mistake_hints || {}
    const errType = (f.error || '').split(':')[0].trim()
    if (f.tle && mh.TLE) tips.push(mh.TLE)
    else if (errType && mh[errType]) tips.push(mh[errType])
    else if (!f.error && mh.wrong) tips.push(mh.wrong)
    const generic = {
      IndexError: 'An index went past the end of a list. Check loop bounds (range(len(x)) stops at len - 1) and any i + 1 or i - 1 access. Empty input is the usual trigger.',
      KeyError: 'A dict lookup used a key that is not there. Use d.get(key, default), a defaultdict, or check `key in d` first.',
      TypeError: 'A value had the wrong type: maybe a None where a number was expected, or a function that forgot to return. Print the values right before the failing line.',
      AttributeError: 'You called .something on a value that does not have it, very often None (like node.next when node is None). Check for None before following a pointer.',
      RecursionError: 'The recursion went too deep: a base case is missing or never reached, or the input is large enough that a loop would be safer.',
      NameError: 'A name is not defined. Check spelling, and that the method is inside class Solution with the exact name in the starter.',
      ZeroDivisionError: 'Something divided by zero. Which input makes the divisor 0, like an empty list?',
      UnboundLocalError: 'A variable is used before it gets a value on this path. Give it a starting value before the loop.',
      SyntaxError: 'Python could not read the code. Look at the line shown: a missing colon, bracket or quote, or mixed indentation.',
      IndentationError: 'Indentation is off. Use 4 spaces per level and keep the body of each def/for/if indented under it.',
    }
    if (f.tle) tips.push('Your code is correct on smaller tests but too slow here. Look for a nested loop over the input, repeated list.index / `in list` checks inside a loop, or recursion without memoization. The lesson explains the faster pattern.')
    else if (generic[errType]) tips.push(generic[errType])
    else if (!f.error) tips.push('Trace this exact input by hand, line by line, and compare with the expected output. The note above says which edge case it targets.')
    const t = TOPIC[p.topic]
    return `<div class="coach"><div class="eyebrow">How to fix it</div><ul>${tips.map((x) => `<li>${inline(x)}</li>`).join('')}</ul>
      <div class="row-gap">${p.hints?.length ? '<button class="btn btn-sm" id="hint-more">Open a hint</button>' : ''}
        ${t.lesson?.mistakes ? `<a class="btn btn-sm" href="#/learn/${t.key}" data-anchor="mistakes">Lesson: common mistakes</a>` : ''}
        ${p.guided?.length ? '<button class="btn btn-sm" id="go-guided">Try guided mode</button>' : ''}</div></div>`
  }

  function inputText(p, args) {
    if (p.design) return `${JSON.stringify(args[0])}\n${pyLit(args[1])}`
    return p.params.map(([n], i) => `${n} = ${pyLit(args[i])}`).join('\n')
  }

  async function run(p, submit) {
    if (ui.running) return
    const code = LC.editor.getValue()
    ui.consoleTab = 'result'
    ui.result = null
    if (p.kind) return runBank(p, code, submit)
    ui.running = LCJudge.state() === 'ready' ? (submit ? 'Submitting...' : 'Running...') : 'Loading Python (first run takes a few seconds)...'
    drawConsole(p)
    try {
      if (!submit) {
        initCases(p)
        const cases = []
        for (const c of ui.cases) {
          let args
          try { args = c.fields.map(parseLit) } catch (e) { cases.push({ pass: false, error: `Could not read this test case's input: ${e.message}`, inputText: c.fields.join('\n') }); continue }
          const ex = p.examples.find((e) => JSON.stringify(e.args) === JSON.stringify(args))
          let expected = ex ? ex.expected : undefined
          if (!ex) {
            const ref = await LCJudge.runOne(p, p.solution, args)
            if (!ref.ok) { cases.push({ pass: false, error: `This custom input is not valid for the problem (the reference solution failed: ${ref.error}).`, inputText: inputText(p, args) }); continue }
            expected = ref.got
          }
          const res = await LCJudge.runOne(p, code, args, expected)
          ui.running = 'Running...'
          cases.push({ ...res, inputText: inputText(p, args), expectedText: pyLit(expected).replace(/,/g, ', ').replace(/:/g, ': ') })
          if (res.tle) break
        }
        ui.result = { mode: 'run', cases }
        const bad = cases.find((c) => c.line)
        if (bad) LC.editor.markLine(bad.line)
      } else {
        const tests = p.examples.map((e) => ({ args: e.args, expected: e.expected, note: 'example' })).concat(p.tests)
        let passed = 0
        let ms = 0
        let fail = null
        for (const [i, t] of tests.entries()) {
          ui.running = `Submitting... test ${i + 1} of ${tests.length}`
          drawConsole(p)
          const res = await LCJudge.runOne(p, code, t.args, t.expected)
          ms += res.ms || 0
          if (!res.pass) { fail = { ...res, note: t.note, inputText: inputText(p, t.args), expectedText: pyLit(t.expected).replace(/,/g, ', ').replace(/:/g, ': ') }; break }
          passed++
        }
        ui.result = { mode: 'submit', allPassed: !fail, passed, total: tests.length, fail, ms }
        recordSub(p, fail ? (fail.tle ? 'Time Limit Exceeded' : fail.error ? 'Runtime Error' : 'Wrong Answer') : 'Accepted', !fail, passed, tests.length, code)
        if (fail?.line) LC.editor.markLine(fail.line)
      }
    } catch (e) {
      ui.result = { fatal: e.message, title: 'Could not run' }
    }
    ui.running = false
    ui.resultAt = 0
    if (PROBLEM[ui.problem] !== p) return
    drawConsole(p)
    if (submit) { drawLeft(p); refreshHeader() }
  }

  async function runBank(p, code, submit) {
    ui.running = p.kind === 'sql' ? 'Running your query...' : 'Running (Python packages load on first use, this can take a while)...'
    drawConsole(p)
    try {
      if (p.kind === 'sql') {
        const res = await Runner.runSql(p.q, code)
        ui.result = { kind: 'sql', res }
        if (submit) recordSub(p, res.pass ? 'Accepted' : 'Wrong Answer', !!res.pass, res.pass ? 1 : 0, 1, code)
      } else {
        const res = await Runner.runPython(p.q, code)
        ui.result = { kind: 'pandas', res }
        const passed = res.tests.filter((t) => t.pass).length
        const ok = !res.error && passed === res.tests.length
        if (submit) recordSub(p, ok ? 'Accepted' : 'Wrong Answer', ok, passed, res.tests.length, code)
      }
    } catch (e) {
      ui.result = { fatal: e.message, title: 'Could not run' }
    }
    ui.running = false
    drawConsole(p)
    if (submit) { drawLeft(p); refreshHeader() }
  }

  function refreshHeader() {
    const st = status()
    const pill = app.querySelector('.solved-pill')
    if (pill) pill.textContent = `${PROBLEMS.filter((p) => st[p.id] === 'solved').length} / ${PROBLEMS.length} solved`
  }

  function pageNotFound() {
    shell('', '<section class="card"><h1>Not found</h1><p><a href="#/">Go to This week</a></p></section>')
  }

  // ---------- This week (a light weekly checklist) ----------

  // Dec 26 (Josh: needs more time per session): the big patterns get two weeks. Week 1 is the lesson and the first
  // problems, week 2 (phase 2) is new Mediums. Every coding block is one problem, so each gets 45 to 90 minutes.
  const WEEK_TOPICS = [['2026-12-21', 'arrays_hashing'], ['2026-12-28', 'arrays_hashing', 2], ['2027-01-04', 'two_pointers'],
    ['2027-01-11', 'sliding_window'], ['2027-01-18', 'stack'], ['2027-01-25', 'binary_search'],
    ['2027-02-01', 'linked_list'], ['2027-02-08', 'linked_list', 2], ['2027-02-15', 'trees'], ['2027-02-22', 'trees', 2],
    ['2027-03-01', 'heap'], ['2027-03-08', 'graphs'], ['2027-03-15', 'graphs', 2], ['2027-03-22', 'dp_1d'], ['2027-03-29', 'dp_1d', 2],
    ['2027-04-05', 'backtracking'], ['2027-04-12', 'intervals'], ['2027-04-19', 'greedy'], ['2027-04-26', 'dp_2d'], ['2027-05-03', 'dp_2d', 2]]
  // Data topic rotates weekly (Statistics, Probability, A/B), and so does the role topic. Each points at its lesson
  // and its practice sets, so every task has a real place to go.
  const DATA_ROTATION = [
    { name: 'Statistics', key: 'ds_stats', drill: 'stats' },
    { name: 'Probability & Math', key: 'ds_prob', drill: 'math' },
    { name: 'A/B Testing', key: 'ds_ab', drill: 'ab' }]
  const ROLE_ROTATION = [
    { name: 'Machine learning', who: 'data scientist', key: 'ds_ml', drill: 'ml', role: 'role-ml' },
    { name: 'Data engineering', who: 'data engineer', key: 'ds_de', drill: 'de', role: 'role-de' },
    { name: 'pandas', who: 'data analyst', key: 'pandas', drill: 'pandas', role: 'role-da' }]
  // Sunday coding skill workshop: a new skill every week, for CodeSignal / LeetCode / HackerRank style assessments
  const WORKSHOPS = ['approach', 'big_o', 'recursion', 'python_toolkit', 'tries', 'bit_manipulation', 'math_geometry', 'advanced_graphs']
  // Sunday data lesson outside the weekly rotation
  const EXTRA_DATA = ['sql', 'ds_numpy']
  const SQL50 = 'https://leetcode.com/studyplan/top-sql-50/'
  const SQL50_START = '2027-01-11'
  const SCHOOL_START = '2027-01-13'
  // The plan starts on Thu, Dec 24, so those four days run the first four days of a normal week
  const SPECIAL = { '2026-12-24': 0, '2026-12-25': 1, '2026-12-26': 2, '2026-12-27': 6 }
  const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
  const mondayOf = (d) => { const m = new Date(d); m.setHours(12, 0, 0, 0); m.setDate(m.getDate() - ((m.getDay() + 6) % 7)); return m }
  function weekInfo(mon) {
    const key = iso(mon)
    let topic = WEEK_TOPICS[0][1], phase = 1
    for (const [d, t, ph] of WEEK_TOPICS) if (key >= d) { topic = t; phase = ph || 1 }
    const n = Math.round((mon - new Date('2026-12-21T12:00:00')) / 6048e5)
    const r = ((n % 3) + 3) % 3
    let prev = topic
    for (const [d, t] of WEEK_TOPICS) if (key > d && t !== topic) prev = t
    const ws = WORKSHOPS[((n % WORKSHOPS.length) + WORKSHOPS.length) % WORKSHOPS.length]
    const extra = EXTRA_DATA[((n % EXTRA_DATA.length) + EXTRA_DATA.length) % EXTRA_DATA.length]
    return { key, topic, phase, tname: TOPIC[topic]?.name || topic, prev, pname: TOPIC[prev]?.name || prev, data: DATA_ROTATION[r], role: ROLE_ROTATION[r], ws, extra }
  }
  const LESSON_HOW = 'Read one section at a time and do each Write down box. Try every Your turn before showing the answer, then the Quick check. The practice set is on a later day. Stop when time is up and continue there next time.'
  const T = (kind, min, text, href, how) => ({ kind, min, text, href, how })
  // Dec 27: Josh skipped Dec 27, so Dec 27 to Jan 1 each move back one day (Dec 28 to Jan 2). The slip is absorbed
  // by the Jan 2 timed-mock day (mocks repeat every Saturday); its ML catch-up block moves to Sun Jan 3.
  // This keeps the school-year weeks (from Jan 13) lined up.
  function dayTasks(date, w) {
    const k = iso(date)
    if (k === '2026-12-27') return []
    if (k >= '2026-12-28' && k <= '2027-01-02') {
      const prev = new Date(date); prev.setDate(prev.getDate() - 1)
      return baseTasks(prev, weekInfo(mondayOf(prev)))
    }
    if (k === '2027-01-03') return [...baseTasks(date, w), T('data', 60, 'Machine learning: lesson sections 2-4 (catch-up)', '#/learn/ds_ml', 'Sections 2 (overfitting), 3 (models) and 4 (metrics), one at a time with notes. Do each Your turn and the labs. Sections 5-7 are on Jan 13.')]
    return baseTasks(date, w)
  }
  function baseTasks(date, w) {
    const k = iso(date)
    if (k < '2026-12-24') return []
    const { tname, data, role } = w
    const L = `#/learn/${w.topic}`, P = `#/problems?topic=${w.topic}`, school = k >= SCHOOL_START
    // SQL order: site first (lesson, playgrounds, site problems) until LeetCode starts, then LeetCode SQL 50, then HackerRank
    const sqlSite = k < SQL50_START
    const sqlLesson = (min) => T('sql', min, 'SQL: next lesson section + its playground', '#/learn/sql', 'Pick up the SQL lesson where you stopped: read the next section with notes, then do every playground task in it (Run and check tells you exactly what is wrong). Same MySQL syntax as LeetCode works here.')
    const sql50 = (n, min) => sqlSite ? sqlLesson(min) : T('sql', min, `LeetCode SQL 50: next ${n} problems`, SQL50, `Open SQL 50 on LeetCode (sign in) and do the next ${n} in order. After each one, read the top solution and note any new function (window functions, CASE WHEN, date math). Stuck on a concept? The SQL lesson is under Learn > Data Science.`)
    const roleLesson = (min) => T('data', min, `${role.name} (${role.who} topic): lesson`, `#/learn/${role.key}`, LESSON_HOW)
    const drill = (d, min, label) => T('data', min, label, `assessment.html#drill=${d.drill}`, 'Untimed set. Say your reasoning before you check each answer. For every miss, reread that part of the lesson and add it to your notes. Aim for 80% or better.')
    const missed = (min) => T('data', min, 'Data: retry every question you missed', 'assessment.html#missed', 'Retries every multiple choice question you have missed so far, in a new order. Read the explanation again for any you still miss.')
    // Pacing (Dec 24 feedback: one lesson + problems in one sitting was too much). Each coding lesson is split over
    // two days: part 1 is reading through the worked example, part 2 is the Your turn drills and the Quick check.
    // Problems start the day after, one or two at a time.
    const P1 = (min) => T('code', min, `${tname}: lesson part 1 (When to use it to the worked example)`, L, 'Read one section at a time and do the Write down box at the end of each before moving on. Stop at the worked example, even if you have time left. Out of time before that? Stop where you are; part 2 tomorrow starts from there.')
    const P2 = (min) => T('code', min, `${tname}: lesson part 2 (Your turn + Quick check)`, `${L}?sec=yourturn`, 'Skim yesterday\'s notes first (5 min). Then the Your turn drills on paper, the Quick check, and write the template from memory. Go lets you land on Your turn.')
    const dataLesson = (min) => T('data', min, `${data.name}: lesson (reading only)`, `#/learn/${data.key}`, 'One section at a time, with each Write down box. Try every Your turn before showing the answer. No practice set today. Stop when time is up and continue there next time.')
    // Break: about 4 hours a day (mornings). School (from Jan 13): about 2.5 hours. Practice only.
    const easy1 = (min) => T('code', min, `${tname}: first Easy problem`, P, 'Just the first Easy problem. 20 min before a hint, then hints one at a time. Write one line: the signal that pointed to the pattern.')
    // One problem per coding block (Dec 26). Next unsolved in list order, which runs easiest first.
    const one = (min, label, how) => T('code', min, `${tname}: ${label}`, P, how || 'One problem, the next unsolved one in the list. Take the whole block: 20 to 25 min before a hint, then hints one at a time, then Learn this problem if still stuck. When it passes, read the solution walkthrough and write one line: the signal that pointed to the pattern. Done early? Start the next one.')
    const med = (min, label = '1 new Medium') => one(min, label, 'The next unsolved Medium. No hints for the first 25 min. Stuck after that? Hints, then Guided mode. When it passes, read the walkthrough and write the one idea that cracked it. Done early? Start the next Medium.')
    const siteSql = (n, min) => !sqlSite ? T('sql', min, `LeetCode SQL 50: next ${n + 1} problems`, SQL50, `Open SQL 50 on LeetCode (sign in) and do the next ${n + 1} in order. Finished all 50? Do HackerRank's SQL track (Aggregation, Basic Join, Advanced Join) instead.`) : T('sql', min, `Site SQL: ${n} problem${n > 1 ? 's' : ''}`, '#/problems?topic=sql', 'SQL problems on this site. Run checks your query against the sample tables and shows what is wrong. Stuck on a concept? Read the SQL lesson under Learn > Data Science.')
    const prevNew = (n, min) => w.prev === w.topic ? one(min, '1 more problem') : T('code', min, `${w.pname}: 1 new problem (keeps the last pattern fresh)`, `#/problems?topic=${w.prev}`, 'Pick a problem you have NOT done yet, next unsolved first. Name the pattern out loud before you code. 25 min before a hint.')
    const wsTopic = TOPIC[w.ws], wsName = wsTopic?.name || w.ws, wsHasProbs = (wsTopic?.order || wsTopic?.problems || []).length > 0
    const workshop = (min) => T('code', min, `Coding workshop: ${wsName}`, `#/learn/${w.ws}`, 'A new skill for online assessments (CodeSignal, LeetCode, HackerRank). Read it one section at a time with notes, do every Your turn and the Quick check, and run every code example yourself.')
    const wsProbs = (min) => wsHasProbs
      ? T('code', min, `Coding workshop: first ${wsName} problems`, `#/problems?topic=${w.ws}`, 'Use the new skill right away: the first 2 problems, Easy first. Guided mode after 20 min stuck.')
      : one(min, '1 new problem')
    const extraLesson = (min) => T('data', min, `${TOPIC[w.extra]?.name || w.extra}: lesson and its exercises`, `#/learn/${w.extra}`, 'New data coding skills. One section at a time with notes; do every exercise and playground task. This lesson comes back every other Sunday: continue from where you stopped, so each time is new material.')
    const p2 = w.phase === 2
    const breakDays = [
      [p2 ? med(80) : P1(80), dataLesson(70), sql50(3, 45), prevNew(1, 45)],
      [p2 ? med(70) : P2(70), p2 ? one(50, '1 new problem') : easy1(50), drill(data, 50, `${data.name}: practice set`), siteSql(2, 45)],
      [p2 ? med(80) : one(80, '1 new problem'), roleLesson(75), sql50(3, 45), prevNew(1, 30)],
      [p2 ? med(90) : one(90, '1 new problem'),
        drill(role, 45, `${role.name}: practice set`), drill(data, 45, `${data.name}: practice set 2`), siteSql(2, 45)],
      [p2 ? med(75) : med(75, 'first Medium'), med(60, p2 ? '1 more Medium (Guided mode is fine)' : 'keep going on the Medium, or start the next one'),
        sql50(5, 60), siteSql(2, 45)],
      [T('mock', 45, 'Timed coding mock: 2 problems', '#/mock', 'Timer on, no hints, like a real online assessment. Afterwards, note what slowed you down.'),
        T('mock', 75, `Timed assessment: ${role.who}`, `assessment.html#role=${role.role}`, 'A full timed test shaped like real screening tests for this role. No notes. When it ends, read the explanation for every miss.'),
        sql50(3, 45), prevNew(1, 45)],
      [workshop(90), wsProbs(75), extraLesson(60)],
    ]
    const schoolDays = [
      [p2 ? med(60) : P1(60), dataLesson(50), sql50(2, 30)],
      [p2 ? med(50) : P2(50), p2 ? one(40, '1 new problem') : easy1(40), drill(data, 45, `${data.name}: practice set`)],
      [p2 ? med(70) : one(70, '1 new problem'), roleLesson(60), siteSql(1, 25)],
      [p2 ? med(75) : one(75, '1 new problem'), sql50(3, 45), drill(role, 30, `${role.name}: practice set`)],
      [p2 ? med(60) : med(60, 'first Medium'), drill(data, 30, `${data.name}: practice set 2`), siteSql(2, 45)],
      // School weekends are long days (Dec 27, Josh: about 6 hours on weekends during the school year)
      [T('mock', 45, 'Timed coding mock', '#/mock', 'Timer on, no hints.'), T('mock', 75, `Timed assessment: ${role.who}`, `assessment.html#role=${role.role}`, 'Full timed test; read every explanation after.'),
        p2 ? med(75) : one(75, '1 new problem'), sql50(4, 45), drill(data, 45, `${data.name}: practice set 3`), prevNew(1, 35)],
      [workshop(90), wsProbs(75), extraLesson(45), med(75), sql50(3, 45)],
    ]
    const idx = SPECIAL[k] ?? (date.getDay() + 6) % 7
    // One-off changes. Dec 24: Josh did the arrays lesson but not the Statistics lesson, so it moves to Dec 25
    // and its practice set moves to Dec 27 (in place of SQL 50, which starts next week).
    const ONE_OFF = {
      '2026-12-24': () => [T('code', 120, `${tname}: lesson part 1 (When to use it to the worked example)`, L, 'Done: 2 hours on the arrays lesson. The Statistics lesson moved to Dec 25.')],
      '2026-12-25': () => [P2(60), dataLesson(60), T('code', 30, `${tname}: first Easy problem`, P, 'Just the first Easy problem, if there is time. If not, it moves to tomorrow.')],
      // Dec 26 also takes the Statistics practice set moved from Dec 25
      '2026-12-26': () => [breakDays[2][0], roleLesson(75), drill(data, 50, `${data.name}: practice set`), sql50(3, 45)],
      // Dec 27: Josh finished only section 1 of the ML lesson on Dec 26. Catch up before the Jan 14 ML practice set:
      // sections 2-4 on Jan 2 (extra block), sections 5-7 in the Jan 13 lesson block.
      '2027-01-02': () => [...breakDays[5], T('data', 60, 'Machine learning: lesson sections 2-4 (catch-up)', '#/learn/ds_ml', 'Sections 2 (overfitting), 3 (models) and 4 (metrics), one at a time with notes. Do each Your turn and the labs. Sections 5-7 are on Jan 13.')],
      '2027-01-13': () => schoolDays[2].map((t) => (t.href === `#/learn/${role.key}` ? { ...t, text: 'Machine learning (data scientist topic): lesson sections 5-7', how: 'Sections 5 (data leakage), 6 (preprocessing) and 7 (regression), with notes. The ML practice set is tomorrow.' } : t)),
      // Dec 27: Josh asked for 20 min on problem 73, at the end of the day
      '2026-12-27': () => [...breakDays[6], T('code', 20, 'Finish problem 73: Same Letters, Different Order', '#/p/same-letter-mix', 'Pick up where you left off on problem 73. Stuck? Ask the AI tutor or open the next hint.')],
    }
    if (ONE_OFF[k]) return ONE_OFF[k]()
    // Short days: Josh only has 2 hours, so use the 2-hour version of that day
    const SHORT = { '2026-12-24': true }
    return (school || SHORT[k] ? schoolDays : breakDays)[idx]
  }
  const KIND = { code: 'Coding', data: 'Data', sql: 'SQL', mock: 'Timed' }
  const fmtMin = (m) => m >= 60 ? `${Math.floor(m / 60)}h${m % 60 ? ' ' + (m % 60) + 'm' : ''}` : `${m}m`

  function pageWeek(offset) {
    const today = new Date(); today.setHours(12, 0, 0, 0)
    const mon = mondayOf(today); mon.setDate(mon.getDate() + 7 * (offset || 0))
    const w = weekInfo(mon), skey = `lc.week.${w.key}`, st = load(skey, {})
    const days = [...Array(7)].map((_, i) => { const d = new Date(mon); d.setDate(d.getDate() + i); return d })
    const pick = location.hash.match(/day=(\d)/), sel = pick ? +pick[1] : (offset ? 0 : (today.getDay() + 6) % 7)
    const names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    const tasks = (i) => dayTasks(days[i], w)
    const doneCount = (i) => tasks(i).filter((_, j) => st[`${i}.${j}`]).length
    const sd = days[sel], list = tasks(sel)
    const isToday = iso(sd) === iso(today)
    const total = list.reduce((a, t) => a + t.min, 0)
    const carry = sel > 0 && iso(sd) <= iso(today) ? tasks(sel - 1).filter((t, j) => !st[`${sel - 1}.${j}`] && !t.href.startsWith('#/week') && !list.some((x) => x.text === t.text)) : []
    const weekMin = days.reduce((a, _, i) => a + tasks(i).reduce((b, t) => b + t.min, 0), 0)
    const range = `${days[0].toLocaleDateString(undefined, { month: 'short', day: 'numeric' })} - ${days[6].toLocaleDateString(undefined, { month: 'short', day: 'numeric' })}`
    shell('week', `<section class="wk">
      <div class="wk-head"><div><div class="eyebrow">${offset ? (offset > 0 ? `${offset === 1 ? 'Next week' : `In ${offset} weeks`}` : 'Past week') : 'This week'}</div><h1>${esc(range)}</h1>
        <div class="muted small">Coding: <a href="#/learn/${w.topic}">${esc(w.tname)}</a>${w.phase === 2 ? " (week 2: new Mediums)" : ""} · Data: <a href="#/learn/${w.data.key}">${esc(w.data.name)}</a> · Role topic: <a href="#/learn/${w.role.key}">${esc(w.role.name)}</a> (${esc(w.role.who)}) · ${fmtMin(weekMin)} total</div></div>
        <div class="wk-nav"><a class="btn" href="#/week?w=${(offset || 0) - 1}" title="Previous week">&larr;</a>${offset ? '<a class="btn" href="#/week">Today</a>' : ''}<a class="btn" href="#/week?w=${(offset || 0) + 1}" title="Next week">&rarr;</a></div></div>
      <details class="card wk-help"><summary><b>How this works</b> <span class="muted small">(read once)</span></summary>
        <ol><li>Do it in the morning. Break days are about 4 hours, school days about 2.5. Sundays are a coding skill workshop: a new skill every week. Each day has 3 or 4 blocks. Click <b>Go</b> to land exactly where you need to be; the line under each block says what to do there.</li>
        <li>Tick the box when a block is done. Ran out of time? Unfinished blocks show at the top of the next day: do those first and drop that day's last block. Going slow is fine; skipping notes is not.</li>
        <li>Take notes on paper. Each lesson section ends with a <b>Write down</b> prompt saying what to note. Note time is already inside each block.</li>
        <li>Coding blocks prepare you for SWE / LeetCode-style interviews. Data blocks prepare you for data scientist, analyst and engineer screens (SQL, stats, A/B tests, ML).</li></ol></details>
      <div class="wk-strip">${days.map((d, i) => {
        const n = tasks(i).length, c = doneCount(i), td = iso(d) === iso(today)
        return `<a href="#/week?w=${offset || 0}&day=${i}" class="wk-day ${i === sel ? 'sel' : ''} ${td ? 'today' : ''} ${n && c === n ? 'done' : ''}"><b>${names[i]}</b><span>${d.getDate()}</span><i>${!n ? '&ndash;' : c === n ? '&#10003;' : `${c}/${n}`}</i></a>` }).join('')}</div>
      <div class="card wk-card"><div class="wk-title"><h2>${isToday ? 'Today' : esc(sd.toLocaleDateString(undefined, { weekday: 'long', month: 'short', day: 'numeric' }))}</h2><span class="muted small">${fmtMin(total)}</span></div>
        ${list.length ? '' : `<p class="muted">${iso(sd) < '2026-12-24' ? 'Nothing planned. Your plan starts Thu, Dec 24.' : 'Nothing planned.'}</p>`}
        ${carry.length ? `<div class="wk-carry"><b>Left over from yesterday:</b> ${carry.map((t) => `<a href="${esc(t.href)}">${esc(t.text)}</a>`).join(', ')}. Do ${carry.length > 1 ? 'these' : 'this'} first, then drop today's last block if you run out of time.</div>` : ''}
        ${list.map((t, j) => { const id = `${sel}.${j}`, on = !!st[id]
          return `<div class="wk-item ${on ? 'on' : ''}"><label class="wk-task ${on ? 'on' : ''}"><input type="checkbox" data-id="${id}" ${on ? 'checked' : ''}>
            <span class="wk-tag ${t.kind}">${KIND[t.kind]}</span><span class="wk-text">${esc(t.text)}</span><span class="muted small">${fmtMin(t.min)}</span>
            <a class="btn btn-sm btn-primary" href="${esc(t.href)}" ${t.href.startsWith('http') ? 'target="_blank" rel="noopener"' : ''}>Go${t.href.startsWith('http') ? ' &#8599;' : ''}</a></label>
            <div class="wk-how">${inline(t.how)}</div></div>` }).join('')}
      </div>
      </section>`)
    app.querySelectorAll('.wk-task input').forEach((b) => b.addEventListener('change', () => { st[b.dataset.id] = b.checked; save(skey, st); route() }))
  }

  // ---------- Router ----------

  function route() {
    const hash = location.hash.replace(/^#/, '') || '/'
    const [path, qs] = hash.split('?')
    const parts = path.split('/').filter(Boolean)
    const params = new URLSearchParams(qs || '')
    document.title = 'DS Practice: Learn to code interview problems in Python 3'
    // Old study plan links (#/today, #/plan) land on the roadmap
    if (!parts.length) return pageWeek(0)
    if (parts[0] === 'today' || parts[0] === 'plan') return pageLearn()
    if (parts[0] === 'learn') return parts[1] ? pageLesson(parts[1], params.get('sec')) : pageLearn()
    if (parts[0] === 'problems') return pageProblems(params)
    if (parts[0] === 'review') return pageReview()
    if (parts[0] === 'mock') return pageMock(parts[1])
    if (parts[0] === 'week') return pageWeek(+(params.get('w') || 0))
    if (parts[0] === 'p' && parts[1]) {
      const p = PROBLEM[decodeURIComponent(parts[1])]
      if (p) document.title = `${p.num}. ${p.title} - DS Practice`
      return pageProblem(decodeURIComponent(parts[1]))
    }
    return pageNotFound()
  }

  document.addEventListener('click', (e) => {
    const a = e.target.closest('a[data-anchor]')
    if (a) pendingAnchor = a.dataset.anchor
  })
  window.addEventListener('hashchange', route)
  route()
  // What the AI tutor (lc/tutor.js) sees: the page, the problem, the code and the last result
  function context() {
    const hash = location.hash || '#/'
    const ctx = { hash, inMock: false, page: (app.querySelector('main')?.innerText || '').slice(0, 40000) }
    const m = hash.match(/^#\/p\/([^?]+)/)
    const p = m && PROBLEM[decodeURIComponent(m[1])]
    if (p) {
      const mk = activeMock()
      ctx.inMock = !!(mk && Date.now() < mk.end && (mk.ids || []).includes(p.id))
      const q = p.q
      ctx.problem = {
        title: `${p.num}. ${p.title}`, difficulty: p.difficulty, topic: topicName(p.topic),
        language: p.kind === 'sql' ? 'SQL (SQLite in the browser, MySQL-style functions supported)' : 'Python 3',
        statement: LC.text(q ? q.prompt : p.statement),
        examples: (p.examples || []).map((e) => `Input: ${e.input}\nOutput: ${e.output}`).join('\n\n'),
        constraints: (p.constraints || []).join('\n'),
        tables: q?.tables ? q.tables.map((t) => `${t.name}(${t.columns.map((c) => c.join(' ')).join(', ')})`).join('\n') : '',
        reference: LC.text(q ? q.solution : p.solution),
      }
      ctx.id = p.id
      ctx.code = LC.editor?.getValue?.() || ''
      ctx.selection = LC.editor?.cm?.getSelection?.() || ''
      ctx.result = (app.querySelector('#cbody')?.innerText || '').slice(0, 3000)
      ctx.tab = app.querySelector('#lbody')?.innerText?.slice(0, 3000) || ''
      ctx.page = ''
    }
    return ctx
  }
  // Short description of any problem, for the tutor when Josh mentions another problem by number or title
  function brief(p) {
    const q = p.q
    const st = status()[p.id] || 'not started'
    const mine = localStorage.getItem(`lc.code.${p.id}`)
    return [`PROBLEM ${p.num}. ${p.title} (${p.difficulty}, topic: ${topicName(p.topic)}, Josh's status: ${st})`,
      LC.text(q ? q.prompt : p.statement),
      (p.examples || []).slice(0, 2).map((e) => `Input: ${e.input}\nOutput: ${e.output}`).join('\n'),
      `Reference solution:\n\`\`\`\n${LC.text(q ? q.solution : p.solution)}\n\`\`\``,
      mine ? `Josh's saved code for it:\n\`\`\`\n${mine}\n\`\`\`` : ''].filter(Boolean).join('\n\n')
  }
  // Problems a question refers to: "71", "#71", "problem 71", or a title. Also the problems right before and after.
  function related(text, currentId) {
    const out = new Map()
    const add = (p) => { if (p && p.id !== currentId && out.size < 6) out.set(p.id, p) }
    for (const m of String(text).matchAll(/(?:#|\b(?:problem|question|q|number|no\.?)\s*)?\b(\d{1,3})\b/gi)) {
      const n = +m[1]
      if (n >= 1 && n <= PROBLEMS.length) add(PROBLEMS[n - 1])
    }
    const low = String(text).toLowerCase()
    for (const p of PROBLEMS) if (p.title.length > 6 && low.includes(p.title.toLowerCase())) add(p)
    return [...out.values()].map(brief)
  }
  // One line per problem in the current topic, so the tutor knows what comes before and after
  function topicIndex(id) {
    const p = PROBLEM[id]
    if (!p) return ''
    const st = status()
    return TOPIC[p.topic].order.map((x) => PROBLEM[x]).map((q) => `${q.num}. ${q.title} (${q.difficulty}${st[q.id] ? `, ${st[q.id]}` : ''})${q.id === id ? '  <- current' : ''}`).join('\n')
  }
  const planFor = (date) => dayTasks(date, weekInfo(mondayOf(date)))
  LC.app = { PROBLEMS, TOPICS, route, context, related, topicIndex, planFor }
})()
