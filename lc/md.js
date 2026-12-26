'use strict'
// Small helpers shared by the coding practice pages: escaping, a Markdown subset, localStorage.

const LC = window.LC || (window.LC = {})

LC.esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]))
LC.text = (v) => (Array.isArray(v) ? v.join('\n') : v ?? '')

LC.load = (key, fallback) => {
  try {
    const raw = localStorage.getItem(key)
    return raw === null ? fallback : JSON.parse(raw)
  } catch (e) {
    return fallback
  }
}
LC.save = (key, value) => {
  try { localStorage.setItem(key, JSON.stringify(value)) } catch (e) { /* storage full or blocked */ }
}

// Inline Markdown: `code`, **bold**, *italic*, [text](link)
LC.inline = (s) => String(s ?? '').split(/(`[^`]+`)/g)
  .map((part, i) => {
    if (i % 2) return `<code>${LC.esc(part.slice(1, -1))}</code>`
    return LC.esc(part)
      .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
      .replace(/(^|[\s(])\*([^*\s][^*]*)\*/g, '$1<em>$2</em>')
      .replace(/\[([^\]]+)\]\((#[^)\s]*|https?:[^)\s]+)\)/g, '<a href="$2">$1</a>')
  })
  .join('')

function mdTable(lines) {
  const cells = (l) => l.trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim())
  const rows = lines.filter((l) => !/^\s*\|[\s:|-]+\|\s*$/.test(l))
  const [head, ...body] = rows
  return `<div class="md-table"><table><thead><tr>${cells(head).map((c) => `<th>${LC.inline(c)}</th>`).join('')}</tr></thead><tbody>${
    body.map((r) => `<tr>${cells(r).map((c) => `<td>${LC.inline(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
}

function mdBlocks(src) {
  const out = []
  const lines = src.split('\n')
  let i = 0
  while (i < lines.length) {
    const line = lines[i]
    if (!line.trim()) { i++; continue }
    const h = line.match(/^(#{1,4})\s+(.*)$/)
    if (h) { const n = Math.min(h[1].length + 2, 6); out.push(`<h${n}>${LC.inline(h[2])}</h${n}>`); i++; continue }
    const take = (test) => { const run = []; while (i < lines.length && test(lines[i])) run.push(lines[i++]); return run }
    if (/^\s*[-*] /.test(line)) {
      const run = take((l) => /^\s*[-*] /.test(l) || (/^\s{2,}\S/.test(l)))
      const items = []
      for (const l of run) { if (/^\s*[-*] /.test(l)) items.push(l.replace(/^\s*[-*] /, '')); else items[items.length - 1] += ' ' + l.trim() }
      out.push(`<ul>${items.map((t) => `<li>${LC.inline(t)}</li>`).join('')}</ul>`)
      continue
    }
    if (/^\s*\d+[.)] /.test(line)) {
      const run = take((l) => /^\s*\d+[.)] /.test(l) || (/^\s{2,}\S/.test(l)))
      const items = []
      for (const l of run) { if (/^\s*\d+[.)] /.test(l)) items.push(l.replace(/^\s*\d+[.)] /, '')); else items[items.length - 1] += ' ' + l.trim() }
      out.push(`<ol>${items.map((t) => `<li>${LC.inline(t)}</li>`).join('')}</ol>`)
      continue
    }
    if (line.trim().startsWith('|')) { out.push(mdTable(take((l) => l.trim().startsWith('|')))); continue }
    if (/^>\s?/.test(line)) { out.push(`<blockquote>${LC.inline(take((l) => /^>\s?/.test(l)).map((l) => l.replace(/^>\s?/, '')).join(' '))}</blockquote>`); continue }
    const para = take((l) => l.trim() && !/^(#{1,4}\s|\s*[-*] |\s*\d+[.)] |\s*\||>)/.test(l))
    if (!para.length) { out.push(`<p>${LC.inline(line)}</p>`); i++; continue }
    out.push(`<p>${para.map(LC.inline).join('<br>')}</p>`)
  }
  return out.join('')
}

// Markdown subset: headings, paragraphs, lists, tables, quotes, ```code``` (Python is highlighted)
LC.md = (src) => LC.text(src).split(/```([a-z0-9]*)\n?([\s\S]*?)```/g)
  .map((part, i, all) => {
    if (i % 3 === 1) return ''
    if (i % 3 === 2) return LC.codeBlock(part.replace(/\n$/, ''), all[i - 1] || 'python')
    return mdBlocks(part)
  })
  .join('')

// Light Python syntax highlighting for read-only code (lessons, solutions)
const PY_KEYWORDS = new Set(('False None True and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield').split(' '))
const PY_BUILTINS = new Set(('len range print int str list dict set tuple min max sum sorted enumerate zip abs any all map filter reversed isinstance float bool self super divmod ord chr pow round iter next deque defaultdict Counter heapq heappush heappop heapify bisect_left bisect_right cache lru_cache inf').split(' '))
LC.highlight = (code, lang = 'python') => {
  if (lang !== 'python' && lang !== 'py' && lang !== '') return LC.esc(code)
  const re = /(#[^\n]*)|("""[\s\S]*?"""|'''[\s\S]*?'''|f?"(?:[^"\\\n]|\\.)*"|f?'(?:[^'\\\n]|\\.)*')|\b(\d+(?:\.\d+)?)\b|\b([A-Za-z_]\w*)\b/g
  let out = ''
  let last = 0
  let m
  while ((m = re.exec(code))) {
    out += LC.esc(code.slice(last, m.index))
    if (m[1]) out += `<span class="tk-com">${LC.esc(m[1])}</span>`
    else if (m[2]) out += `<span class="tk-str">${LC.esc(m[2])}</span>`
    else if (m[3]) out += `<span class="tk-num">${m[3]}</span>`
    else if (PY_KEYWORDS.has(m[4])) out += `<span class="tk-kw">${m[4]}</span>`
    else if (PY_BUILTINS.has(m[4])) out += `<span class="tk-bi">${m[4]}</span>`
    else out += m[4]
    last = re.lastIndex
  }
  return out + LC.esc(code.slice(last))
}
LC.codeBlock = (code, lang = 'python', opts = {}) => {
  const lines = LC.highlight(code, lang).split('\n')
  const raw = code.split('\n')
  // wrap: a wrapped line continues under its own code, not at the left edge (hanging indent per line)
  const hang = (i) => { if (!opts.wrap) return ''; const n = (raw[i] || '').match(/^ */)[0].length + 4; return ` style="padding-left:calc(var(--gut) + ${n}ch);text-indent:calc(-1 * (var(--gut) + ${n}ch))"` }
  const body = lines.map((l, i) => `<span class="cl${opts.line === i + 1 ? ' cl-on' : ''}" data-ln="${i + 1}"${hang(i)}>${l || ' '}</span>`).join('\n')
  return `<pre class="code${opts.numbers ? ' numbered' : ''}"><code>${body}</code></pre>`
}

LC.fmtDate = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
LC.parseDate = (s) => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d) }
LC.addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x }
LC.dayDiff = (a, b) => Math.round((LC.parseDate(LC.fmtDate(b)) - LC.parseDate(LC.fmtDate(a))) / 86400000)
