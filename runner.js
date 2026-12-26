'use strict'
// Runs answers to the coding questions:
//   SQL through sql.js (SQLite in WebAssembly), in the page.
//   Python through Pyodide (CPython in WebAssembly), in a background worker so a slow or looping
//   answer can't freeze the page.
// verify.py reads PY_HARNESS out of this file, so the browser and the verifier grade Python the same way.

const SQLJS_VERSION = '1.12.0'
const PYODIDE_VERSION = '0.27.2'
const PY_TIME_LIMIT_MS = 8000

// Python that runs a submission against a question's sample tests and reports the results as JSON.
// Two kinds of test:
//   Function tests: {name, setup?, expr, expect} (expr must equal expect) or {name, setup?, expr, raises}.
//     Every test gets a fresh copy of the submission.
//   Program tests, the way HackerRank grades: {name, stdin, stdout}. The whole file runs as __main__ with
//     stdin fed in and OUTPUT_PATH pointing at a file. What the program writes to that file (or, if it
//     writes nothing there, what it prints) must match stdout, ignoring trailing spaces and blank lines.
const PY_HARNESS = String.raw`
import contextlib
import io
import json
import math
import os
import sys
import tempfile
import time


def _short(e):
    text = str(e)
    return f"{type(e).__name__}: {text}" if text else type(e).__name__


def _same(a, b):
    # Floats compare with a small tolerance; booleans and None must match exactly
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return type(a) is type(b) and a == b
    if isinstance(a, float) or isinstance(b, float):
        try:
            return math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9)
        except TypeError:
            return False
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return type(a) is type(b) and len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    return a == b


def _load(code, out):
    namespace = {"__name__": "__main__"}
    with contextlib.redirect_stdout(out):
        exec(compile(code, "solution.py", "exec"), namespace)
    return namespace


def _lines(text):
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def _program(code, stdin_text):
    path = os.path.join(tempfile.gettempdir(), "hackerrank_output.txt")
    open(path, "w").close()
    printed = io.StringIO()
    old_stdin, old_path = sys.stdin, os.environ.get("OUTPUT_PATH")
    sys.stdin = io.StringIO(stdin_text)
    os.environ["OUTPUT_PATH"] = path
    error = None
    try:
        with contextlib.redirect_stdout(printed):
            exec(compile(code, "solution.py", "exec"), {"__name__": "__main__"})
    except SystemExit:
        pass
    except BaseException as e:
        error = e
    finally:
        sys.stdin = old_stdin
        if old_path is None:
            os.environ.pop("OUTPUT_PATH", None)
        else:
            os.environ["OUTPUT_PATH"] = old_path
    with open(path) as f:
        written = f.read()
    return printed.getvalue(), written, error


def _run_program_test(code, t):
    printed, written, error = _program(code, t["stdin"])
    graded = written if written.strip() else printed
    result = {"name": t["name"], "pass": False, "message": "", "stdin": t["stdin"], "expected": t["stdout"], "output": graded,
              "debug": printed if written.strip() else ""}
    if error is not None:
        result["message"] = _short(error)
        return result
    got, want = _lines(graded), _lines(t["stdout"])
    if got == want:
        result["pass"] = True
        return result
    for i, (g, w) in enumerate(zip(got, want)):
        if g != w:
            result["message"] = f"Line {i + 1}: expected {w!r}, got {g!r}"
            return result
    result["message"] = f"Expected {len(want)} line(s) of output, got {len(got)}"
    return result


def run_tests(code, tests_json):
    tests = json.loads(tests_json)
    printed = io.StringIO()
    report = {"error": None, "stdout": "", "tests": []}
    program = any("stdin" in t for t in tests)
    try:
        if program:
            compile(code, "solution.py", "exec")
        else:
            _load(code, printed)
    except BaseException as e:
        report["error"] = _short(e)
        report["stdout"] = printed.getvalue()
        report["tests"] = [{"name": t["name"], "pass": False, "message": "Your code did not run, so this test could not run."} for t in tests]
        return json.dumps(report)

    for t in tests:
        started = time.perf_counter()
        if "stdin" in t:
            result = _run_program_test(code, t)
        else:
            result = {"name": t["name"], "pass": False, "message": ""}
            during = io.StringIO()
            try:
                env = _load(code, io.StringIO())
                with contextlib.redirect_stdout(during):
                    if t.get("setup"):
                        exec(t["setup"], env)
                    if "raises" in t:
                        try:
                            exec(t["expr"], env)
                        except BaseException as e:
                            names = [c.__name__ for c in type(e).__mro__]
                            if t["raises"] in names:
                                result["pass"] = True
                            else:
                                result["message"] = f"Expected {t['raises']}, but got {_short(e)}"
                        else:
                            result["message"] = f"Expected {t['raises']} to be raised, but nothing was raised."
                    else:
                        got = eval(t["expr"], env)
                        want = eval(t["expect"], env)
                        result["expected"] = repr(want)
                        result["actual"] = repr(got)
                        if _same(got, want):
                            result["pass"] = True
                        else:
                            result["message"] = f"Expected {want!r}, got {got!r}"
            except BaseException as e:
                result["message"] = _short(e)
            if during.getvalue():
                printed.write(f"--- printed during '{t['name']}' ---\n{during.getvalue()}")
        result["seconds"] = round(time.perf_counter() - started, 3)
        if t.get("hidden"):
            result["hidden"] = True
        report["tests"].append(result)

    report["stdout"] = printed.getvalue()
    return json.dumps(report)


def run_custom(code, snippet):
    # Run the submission, then the user's scratch snippet in that same namespace.
    # If the last non-empty line is an expression, its repr is returned as value.
    printed = io.StringIO()
    report = {"error": None, "stdout": "", "value": None}
    try:
        env = _load(code, printed)
        lines = (snippet or "").splitlines()
        while lines and not lines[-1].strip():
            lines.pop()
        head = "\n".join(lines[:-1])
        tail = lines[-1] if lines else ""
        with contextlib.redirect_stdout(printed):
            if head.strip():
                exec(compile(head, "custom.py", "exec"), env)
            if tail.strip():
                try:
                    value = eval(compile(tail, "custom.py", "eval"), env)
                except SyntaxError:
                    exec(compile(tail, "custom.py", "exec"), env)
                else:
                    if value is not None:
                        report["value"] = repr(value)
    except BaseException as e:
        report["error"] = _short(e)
    report["stdout"] = printed.getvalue()
    return json.dumps(report)
`

const Runner = (() => {
  const lines = (v) => (Array.isArray(v) ? v.join('\n') : v ?? '')

  // ---------- SQL ----------

  let sqlPromise = null
  function loadSql() {
    sqlPromise ??= initSqlJs({ locateFile: (file) => `https://cdnjs.cloudflare.com/ajax/libs/sql.js/${SQLJS_VERSION}/${file}` })
    return sqlPromise
  }

  const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
  const DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']

  function parseDate(value) {
    if (value === null || value === undefined) return null
    const m = String(value).match(/^(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T](\d{1,2}):(\d{2})(?::(\d{2}))?)?/)
    if (!m) return null
    return { y: +m[1], mo: +m[2], d: +m[3], h: +(m[4] || 0), mi: +(m[5] || 0), s: +(m[6] || 0) }
  }

  function dateFormat(value, format) {
    const t = parseDate(value)
    if (!t || format === null || format === undefined) return null
    const pad = (n) => String(n).padStart(2, '0')
    const weekday = new Date(Date.UTC(t.y, t.mo - 1, t.d)).getUTCDay()
    const codes = {
      Y: t.y, y: pad(t.y % 100), m: pad(t.mo), c: t.mo, d: pad(t.d), e: t.d,
      M: MONTHS[t.mo - 1], b: MONTHS[t.mo - 1].slice(0, 3), W: DAYS[weekday], a: DAYS[weekday].slice(0, 3),
      H: pad(t.h), i: pad(t.mi), s: pad(t.s), S: pad(t.s), '%': '%',
    }
    return String(format).replace(/%(.)/g, (whole, code) => (code in codes ? String(codes[code]) : whole))
  }

  // MySQL SUBSTRING_INDEX(s, delim, n): text before the nth delimiter (n > 0) or after the nth from the end (n < 0)
  function substringIndex(s, delim, n) {
    if (s === null || delim === null || n === null) return null
    if (delim === '' || n === 0) return ''
    const parts = String(s).split(String(delim))
    return (n > 0 ? parts.slice(0, n) : parts.slice(n)).join(String(delim))
  }

  const pad2 = (n) => String(n).padStart(2, '0')
  const isoDate = (y, mo, d) => `${y}-${pad2(mo)}-${pad2(d)}`
  // MySQL DATE_ADD / DATE_SUB on a 'YYYY-MM-DD[ hh:mm:ss]' value; month and year math clamps the day like MySQL
  function dateAdd(value, n, unit, sign) {
    const t = parseDate(value)
    if (!t || n === null || n === undefined) return null
    const k = Number(n) * sign
    const u = String(unit).toUpperCase()
    let { y, mo, d, h, mi, s } = t
    if (u === 'YEAR' || u === 'MONTH' || u === 'QUARTER') {
      const months = u === 'YEAR' ? 12 * k : u === 'QUARTER' ? 3 * k : k
      const total = y * 12 + (mo - 1) + months
      y = Math.floor(total / 12); mo = (total % 12 + 12) % 12 + 1
      d = Math.min(d, new Date(Date.UTC(y, mo, 0)).getUTCDate())
    } else {
      const ms = { WEEK: 7 * 864e5, DAY: 864e5, HOUR: 36e5, MINUTE: 6e4, SECOND: 1e3 }[u]
      if (!ms) return null
      const x = new Date(Date.UTC(y, mo - 1, d, h, mi, s) + k * ms)
      ;[y, mo, d, h, mi, s] = [x.getUTCFullYear(), x.getUTCMonth() + 1, x.getUTCDate(), x.getUTCHours(), x.getUTCMinutes(), x.getUTCSeconds()]
    }
    const hasTime = /\d[ T]\d/.test(String(value)) || !['YEAR', 'QUARTER', 'MONTH', 'WEEK', 'DAY'].includes(u)
    return isoDate(y, mo, d) + (hasTime ? ` ${pad2(h)}:${pad2(mi)}:${pad2(s)}` : '')
  }

  // MySQL habits on SQLite: date functions, IF, LEFT/RIGHT, REGEXP, CHAR_LENGTH and more (see mysqlCompat below)
  function addMysqlFunctions(db) {
    db.create_function('MYSQL_DATE_ADD', (v, n, u) => dateAdd(v, n, u, 1))
    db.create_function('MYSQL_DATE_SUB', (v, n, u) => dateAdd(v, n, u, -1))
    db.create_function('MYSQL_LEFT', (s, n) => (s === null || n === null ? null : String(s).slice(0, Math.max(0, n))))
    db.create_function('MYSQL_RIGHT', (s, n) => (s === null || n === null ? null : n <= 0 ? '' : String(s).slice(-n)))
    // MySQL REGEXP is case-insensitive for normal text columns
    db.create_function('regexp', (pattern, s) => (pattern === null || s === null ? null : new RegExp(pattern, 'i').test(String(s)) ? 1 : 0))
    db.create_function('CHAR_LENGTH', (s) => (s === null ? null : [...String(s)].length))
    db.create_function('CURDATE', () => { const x = new Date(); return isoDate(x.getFullYear(), x.getMonth() + 1, x.getDate()) })
    db.create_function('DAYNAME', (v) => { const t = parseDate(v); return t ? DAYS[new Date(Date.UTC(t.y, t.mo - 1, t.d)).getUTCDay()] : null })
    db.create_function('MONTHNAME', (v) => { const t = parseDate(v); return t ? MONTHS[t.mo - 1] : null })
    db.create_function('DAYOFWEEK', (v) => { const t = parseDate(v); return t ? new Date(Date.UTC(t.y, t.mo - 1, t.d)).getUTCDay() + 1 : null })
    db.create_function('WEEKDAY', (v) => { const t = parseDate(v); return t ? (new Date(Date.UTC(t.y, t.mo - 1, t.d)).getUTCDay() + 6) % 7 : null })
    db.create_function('LAST_DAY', (v) => { const t = parseDate(v); return t ? isoDate(t.y, t.mo, new Date(Date.UTC(t.y, t.mo, 0)).getUTCDate()) : null })
    db.create_aggregate('mysql_gc_distinct', {
      init: () => ({ seen: new Set(), items: [], sep: ',' }),
      step: (st, v, sep) => { if (sep !== null && sep !== undefined) st.sep = String(sep); if (v !== null && !st.seen.has(String(v))) { st.seen.add(String(v)); st.items.push(String(v)) } return st },
      finalize: (st) => (st.items.length ? st.items.join(st.sep) : null),
    })
    db.create_function('FLOOR', (x) => (x === null ? null : Math.floor(x)))
    db.create_function('CEIL', (x) => (x === null ? null : Math.ceil(x)))
    db.create_function('CEILING', (x) => (x === null ? null : Math.ceil(x)))
    db.create_function('TRUNCATE', (x, dgt) => (x === null ? null : Math.trunc(x * 10 ** dgt) / 10 ** dgt))
    db.create_function('YEAR', (v) => parseDate(v)?.y ?? null)
    db.create_function('MONTH', (v) => parseDate(v)?.mo ?? null)
    db.create_function('DAY', (v) => parseDate(v)?.d ?? null)
    db.create_function('DATE_FORMAT', (v, f) => dateFormat(v, f))
    db.create_function('SUBSTRING_INDEX', (s, d, n) => substringIndex(s, d, n))
    db.create_function('DATEDIFF', (a, b) => {
      const x = parseDate(a)
      const y = parseDate(b)
      if (!x || !y) return null
      return Math.round((Date.UTC(x.y, x.mo - 1, x.d) - Date.UTC(y.y, y.mo - 1, y.d)) / 86400000)
    })
  }

  // MySQL's GROUP_CONCAT(expr ORDER BY ... SEPARATOR 's') -> SQLite's group_concat(expr, 's' ORDER BY ...),
  // so MySQL habits work here. Default separator is ',' as in MySQL. Already-SQLite calls are left alone.
  function topLevel(body, word) {
    let depth = 0, quote = null
    const low = body.toLowerCase()
    for (let n = 0; n < body.length; n++) {
      const ch = body[n]
      if (quote) { if (ch === quote) quote = null; continue }
      if (ch === "'" || ch === '"') quote = ch
      else if (ch === '(') depth++
      else if (ch === ')') depth--
      else if (depth === 0 && low.startsWith(word, n) && (!/[a-z0-9_]/.test(word[0]) || n === 0 || !/[a-z0-9_]/.test(low[n - 1]))) return n
    }
    return -1
  }
  function rewriteGcBody(body) {
    const sepAt = topLevel(body, 'separator')
    let sep = "','"
    if (sepAt >= 0) { sep = body.slice(sepAt + 'separator'.length).trim(); body = body.slice(0, sepAt) }
    const orderAt = topLevel(body, 'order by')
    const expr = orderAt >= 0 ? body.slice(0, orderAt) : body
    const order = orderAt >= 0 ? body.slice(orderAt) : ''
    if (sepAt < 0 && (!order || topLevel(expr, ',') >= 0)) return body
    // SQLite allows DISTINCT only with a single argument, so DISTINCT + separator uses our own aggregate
    const dm = expr.trim().match(/^distinct\s+([\s\S]+)$/i)
    if (dm) return { distinct: true, body: `${dm[1].trim()}, ${sep}` + (order ? ` ${order.trim()}` : '') }
    return `${expr.trim()}, ${sep}` + (order ? ` ${order.trim()}` : '')
  }
  function mysqlGroupConcat(sql) {
    const out = []
    const low = sql.toLowerCase()
    let i = 0
    for (;;) {
      const j = low.indexOf('group_concat(', i)
      if (j < 0) { out.push(sql.slice(i)); return out.join('') }
      let k = j + 'group_concat('.length, depth = 1, quote = null
      while (k < sql.length && depth) {
        const ch = sql[k]
        if (quote) { if (ch === quote) quote = null }
        else if (ch === "'" || ch === '"') quote = ch
        else if (ch === '(') depth++
        else if (ch === ')') depth--
        k++
      }
      const rw = rewriteGcBody(sql.slice(j + 'group_concat('.length, k - 1))
      out.push(sql.slice(i, j) + (typeof rw === 'string' ? `group_concat(${rw})` : `mysql_gc_distinct(${rw.body})`))
      i = k
    }
  }

  // Rewrites MySQL-only syntax into SQLite so LeetCode (MySQL) habits work here. Only code is touched:
  // text inside quotes and comments is left alone.
  //  - a / b is real division in MySQL (2 / 3 = 0.6667) but integer division in SQLite (0), so / becomes * 1.0 /
  //  - a DIV b is MySQL integer division; IF(c, a, b) -> IIF; LEFT( / RIGHT( -> functions (they are keywords here)
  //  - DATE_ADD(d, INTERVAL n DAY) / DATE_SUB(...) -> MYSQL_DATE_ADD(d, n, 'DAY')
  function mysqlCompat(sql) {
    const parts = []
    let i = 0, code = ''
    const flush = () => { if (code) { parts.push({ code: true, text: code }); code = '' } }
    while (i < sql.length) {
      const ch = sql[i], two = sql.slice(i, i + 2)
      let j = -1
      if (ch === "'" || ch === '"' || ch === '`') {
        j = i + 1
        while (j < sql.length && !(sql[j] === ch && sql[j + 1] !== ch)) j += sql[j] === ch ? 2 : 1
        j++
      } else if (two === '--' || ch === '#') { j = sql.indexOf('\n', i); if (j < 0) j = sql.length }
      else if (two === '/*') { j = sql.indexOf('*/', i + 2); j = j < 0 ? sql.length : j + 2 }
      if (j > i) { flush(); parts.push({ code: false, text: (ch === '#' ? '--' + sql.slice(i + 1, j) : sql.slice(i, j)) }); i = j }
      else { code += ch; i++ }
    }
    flush()
    const UNITS = 'MICROSECOND|SECOND|MINUTE|HOUR|DAY|WEEK|MONTH|QUARTER|YEAR'
    return parts.map((p) => !p.code ? p.text : p.text
      .replace(/\//g, ' * 1.0 / ')
      .replace(/\bDIV\b/gi, '/')
      .replace(/\bIF\s*\(/gi, 'IIF(')
      .replace(/\bLEFT\s*\(/gi, 'MYSQL_LEFT(')
      .replace(/\bRIGHT\s*\(/gi, 'MYSQL_RIGHT(')
      .replace(/\b(DATE_ADD|DATE_SUB|ADDDATE|SUBDATE)\s*\(/gi, (m, f) => (/SUB/i.test(f) ? 'MYSQL_DATE_SUB(' : 'MYSQL_DATE_ADD('))
      .replace(new RegExp(`\\bINTERVAL\\s+(.+?)\\s+(${UNITS})\\b`, 'gi'), (m, n, u) => `${n}, '${u.toUpperCase()}'`)
      .replace(/\bNOW\s*\(\s*\)/gi, "datetime('now')")
    ).join('')
  }

  function buildDb(SQL, question) {
    const db = new SQL.Database()
    addMysqlFunctions(db)
    for (const table of question.tables) {
      // Text columns compare and sort case-insensitively, like MySQL's default collation on LeetCode
      db.run(`CREATE TABLE ${table.name} (${table.columns.map(([name, type]) => `${name} ${type}${/char|text|clob|enum/i.test(type) ? ' COLLATE NOCASE' : ''}`).join(', ')})`)
      const insert = db.prepare(`INSERT INTO ${table.name} VALUES (${table.columns.map(() => '?').join(', ')})`)
      for (const row of table.rows) insert.run(row)
      insert.free()
    }
    return db
  }

  // Runs every statement and keeps the last result set, the way a query editor shows the final SELECT
  function runOn(SQL, question, sql) {
    const db = buildDb(SQL, question)
    try {
      const results = db.exec(mysqlCompat(mysqlGroupConcat(sql)))
      const last = results[results.length - 1]
      return last ? { columns: last.columns, rows: last.values } : { columns: [], rows: [] }
    } finally {
      db.close()
    }
  }

  // Numbers (and numeric text) compare rounded to 2 decimals; everything else compares as text
  function normalize(v) {
    if (v === null || v === undefined) return null
    if (typeof v === 'number') return Math.round(v * 100) / 100
    if (/^-?\d+(\.\d+)?$/.test(String(v).trim())) return Math.round(Number(v) * 100) / 100
    return String(v)
  }
  const showRow = (row) => `(${row.map((v) => (v === null ? 'NULL' : typeof v === 'string' ? `'${v}'` : String(v))).join(', ')})`

  function compare(got, expected) {
    if (!got.columns.length) {
      return { pass: false, reason: 'Your query returned no rows or columns. Make sure the last statement is a SELECT.' }
    }
    if (got.columns.length !== expected.columns.length) {
      return {
        pass: false,
        reason: `Wrong columns: expected ${expected.columns.length} (${expected.columns.join(', ')}), got ${got.columns.length} (${got.columns.join(', ')}).`,
      }
    }
    const nameNote = got.columns.some((c, i) => c.toLowerCase() !== expected.columns[i].toLowerCase())
      ? ` Your column names differ from the expected ones (${expected.columns.join(', ')}). HackerRank usually compares values only, but match the names the prompt asks for.`
      : ''
    if (got.rows.length !== expected.rows.length) {
      return { pass: false, reason: `Wrong row count: expected ${expected.rows.length}, got ${got.rows.length}.${nameNote}` }
    }
    const key = (row) => JSON.stringify(row.map(normalize))
    const g = got.rows.map(key)
    const e = expected.rows.map(key)
    const first = g.findIndex((k, i) => k !== e[i])
    if (first === -1) return { pass: true, reason: `Output matches.${nameNote}` }
    const sameRows = [...g].sort().join('\n') === [...e].sort().join('\n')
    if (sameRows) {
      return { pass: false, reason: `Right rows, wrong order. Row ${first + 1} should be ${showRow(expected.rows[first])}, but yours is ${showRow(got.rows[first])}. Check ORDER BY and its tie-breaker.${nameNote}` }
    }
    return { pass: false, reason: `Wrong values in row ${first + 1}: expected ${showRow(expected.rows[first])}, got ${showRow(got.rows[first])}.${nameNote}` }
  }

  async function runSql(question, sql) {
    const SQL = await loadSql()
    const expected = runOn(SQL, question, lines(question.solution))
    if (!sql.trim()) return { pass: false, reason: 'Write a query first.', expected }
    let got
    try {
      got = runOn(SQL, question, sql)
    } catch (e) {
      return { pass: false, error: e.message, reason: 'Your query has an error.', expected }
    }
    return { got, expected, ...compare(got, expected) }
  }

  async function expectedSql(question) {
    const SQL = await loadSql()
    return runOn(SQL, question, lines(question.solution))
  }

  // ---------- Python ----------

  const WORKER_SOURCE = `
    importScripts('https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/pyodide.js')
    const ready = loadPyodide().then((py) => { postMessage({ type: 'ready' }); return py })
      .catch((e) => { postMessage({ type: 'failed', error: String(e) }); throw e })
    let harnessLoaded = false
    const loadedPackages = new Set()
    onmessage = async (event) => {
      const { id, kind, harness, code, tests, snippet, packages } = event.data
      try {
        const py = await ready
        // pandas, numpy and friends download once, the first time a question needs them
        const missing = (packages || []).filter((p) => !loadedPackages.has(p))
        if (missing.length) { await py.loadPackage(missing); missing.forEach((p) => loadedPackages.add(p)) }
        if (!harnessLoaded) { py.runPython(harness); harnessLoaded = true }
        let out
        if (kind === 'custom') {
          const runCustom = py.globals.get('run_custom')
          out = runCustom(code, snippet || '')
          runCustom.destroy()
        } else {
          const runTests = py.globals.get('run_tests')
          out = runTests(code, JSON.stringify(tests))
          runTests.destroy()
        }
        postMessage({ type: 'result', id, result: JSON.parse(out) })
      } catch (e) {
        postMessage({ type: 'result', id, error: String(e) })
      }
    }`

  let worker = null
  let workerReady = null
  const pending = new Map()
  let nextId = 1

  function startWorker() {
    const url = URL.createObjectURL(new Blob([WORKER_SOURCE], { type: 'text/javascript' }))
    worker = new Worker(url)
    workerReady = new Promise((resolve, reject) => {
      worker.addEventListener('message', (event) => {
        const msg = event.data
        if (msg.type === 'ready') resolve()
        else if (msg.type === 'failed') reject(new Error(`Python could not load: ${msg.error}`))
        else if (msg.type === 'result') {
          const job = pending.get(msg.id)
          if (!job) return
          pending.delete(msg.id)
          clearTimeout(job.timer)
          if (msg.error) job.reject(new Error(msg.error))
          else job.resolve(msg.result)
        }
      })
      worker.addEventListener('error', (e) => reject(new Error(`Python could not load: ${e.message || 'network error'}`)))
    })
    workerReady.catch(() => {})
  }

  // Start downloading Python early so the first Run is quick
  function warmPython() {
    if (!worker) startWorker()
    return workerReady
  }

  // options.tests overrides the question's sample tests (used for hidden cases).
  // options.timeLimit is the whole-run cap in milliseconds.
  async function callWorker(question, payload, timeLimit) {
    await warmPython()
    const limit = timeLimit || (question.packages?.length ? Math.max(PY_TIME_LIMIT_MS, 90000) : PY_TIME_LIMIT_MS)
    const id = nextId++
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        // A loop that never ends, or a solution that is far too slow: stop this worker and start fresh next time
        pending.delete(id)
        if (worker) worker.terminate()
        worker = null
        reject(new Error(`Your code ran for more than ${limit / 1000} seconds and was stopped. Look for a loop that never ends, or for nested loops that do too much work on a large input.`))
      }, limit)
      pending.set(id, { resolve, reject, timer })
      worker.postMessage({ id, harness: PY_HARNESS, packages: question.packages || [], ...payload })
    })
  }

  function runPython(question, code, options) {
    return callWorker(question, { kind: 'tests', code, tests: options?.tests || question.tests }, options?.timeLimit)
  }

  function runCustom(question, code, snippet, timeLimit) {
    return callWorker(question, { kind: 'custom', code, snippet }, timeLimit)
  }

  const pythonState = () => (!worker ? 'idle' : 'started')

  return { loadSql, runSql, expectedSql, warmPython, runPython, runCustom, pythonState, compare, dateFormat, mysqlCompat }
})()
