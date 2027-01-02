#!/usr/bin/env python3
"""Check the whole question bank. Run from the project folder:  python3 verify.py

1. SQL coding questions: loads each question's sample tables into sqlite3, runs the reference
   solution, and prints the output so it can be compared with the prompt.
2. Python coding questions: runs the reference solution against its sample tests (all must pass),
   then the starter stub (every test should fail). It uses the same test harness the browser uses,
   read straight out of runner.js. Questions with hiddenTests are checked the same way, and the
   reference solution has to finish those quickly. Counting Triplets and Maximum Reward Points are
   also recomputed by a separate oracle (brute force on the smaller cases).
3. Multiple choice: 4 distinct options, a valid answer index, an explanation per option, required
   fields, unique ids. Questions with a "check" block are recomputed independently, and exactly one
   option may match the recomputed answer.
4. Every section has enough questions to fill a test.
5. Question generators (generators.js): runs tools/check_generators.mjs with Node, which builds hundreds
   of questions from every template and re-derives each answer independently.
7. Coding practice site (lc/data/*.js, built by tools/lc_build.py from lc_src/topics/*.py): every problem has
   all required fields (statement, examples, constraints, hints, Learn walkthrough, guided steps, solution,
   line-by-line walkthrough, at least 8 hidden tests), ids are unique, the reference solution passes every
   example and hidden test through the same judge the browser uses (LC_HARNESS in lc/judge.js), the brute force
   (when there is one) agrees, and the starter code fails at least one test. Every topic in tools/lc_build.py
   is loaded by index.html, and the lesson visualizers have frames.
It also rejects em dashes and en dashes anywhere in the bank and in the coding practice site.

Usage: python3 verify.py          everything
       python3 verify.py --lc     only the coding practice site (fast)

Exits with status 1 if anything is wrong.
"""
import json
import math
import re
import shutil
import sqlite3
import subprocess
import sys
import time
from collections import Counter
from datetime import date
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = ["sql_intermediate", "statistics", "sql_basic", "python", "applied_math", "python_problems", "pandas", "machine_learning",
         "numpy", "ab_testing", "data_engineering"]
# Extra practice sections (not in the full test) need enough for one skill test: 2 coding or 10 multiple choice
PER_TEST = {"sqlint": 1, "stats": 4, "sqlbasic": 3, "python": 1, "math": 5, "algo": 2, "pandas": 2, "ml": 10, "numpy": 2, "ab": 10, "de": 9}
TARGET = {"sqlint": 8, "stats": 20, "sqlbasic": 15, "python": 8, "math": 25, "algo": 12, "pandas": 8, "ml": 15, "numpy": 8, "ab": 15, "de": 15}
NAMES = {"sqlint": "SQL (Intermediate)", "stats": "Statistics", "sqlbasic": "SQL (Basic)", "python": "Python (Basic)", "math": "Applied Math",
         "algo": "Python (Problem Solving)", "pandas": "pandas", "ml": "Machine Learning", "numpy": "NumPy", "ab": "A/B Testing & Product",
         "de": "Data Engineering"}
TYPE_FOR = {"sqlint": {"sql"}, "python": {"python"}, "stats": {"mcq", "multi"}, "sqlbasic": {"mcq", "multi"}, "math": {"mcq", "multi"},
            "algo": {"python"}, "pandas": {"python"}, "ml": {"mcq", "multi"}, "numpy": {"python"}, "ab": {"mcq", "multi"},
            "de": {"mcq", "multi", "python"}}
PREFIX = "window.BANK = (window.BANK || []).concat("
BAD_DASHES = {"\u2014": "em dash", "\u2013": "en dash"}

problems = []
SKIPPED = []   # questions that need a package (like pandas) that isn't installed here


def problem(where, message):
    problems.append(f"{where}: {message}")


def text(v):
    return "\n".join(v) if isinstance(v, list) else (v or "")


# ---------- Loading ----------

def load_bank():
    bank = []
    for name in FILES:
        path = ROOT / "questions" / f"{name}.js"
        raw = path.read_text(encoding="utf-8")
        for ch, label in BAD_DASHES.items():
            for lineno, line in enumerate(raw.splitlines(), 1):
                if ch in line:
                    problem(f"{path.name}:{lineno}", f"contains an {label}")
        first, _, rest = raw.partition("\n")
        if first.strip() != PREFIX:
            problem(path.name, f"first line must be exactly: {PREFIX}")
            continue
        body = rest.rstrip()
        if not body.endswith(");"):
            problem(path.name, "must end with );")
            continue
        try:
            items = json.loads(body[:-2])
        except json.JSONDecodeError as e:
            problem(path.name, f"is not valid JSON: {e}")
            continue
        for q in items:
            q["_file"] = path.name
        bank.extend(items)
    return bank


# ---------- MySQL-style functions, matching runner.js ----------

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DATE_RE = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})(?:[ T](\d{1,2}):(\d{2})(?::(\d{2}))?)?")


def parse_date(v):
    if v is None:
        return None
    m = DATE_RE.match(str(v))
    if not m:
        return None
    return [int(g or 0) for g in m.groups()]


def date_format(v, fmt):
    t = parse_date(v)
    if t is None or fmt is None:
        return None
    y, mo, d, h, mi, s = t
    weekday = DAYS[date(y, mo, d).weekday()]
    codes = {"Y": y, "y": f"{y % 100:02d}", "m": f"{mo:02d}", "c": mo, "d": f"{d:02d}", "e": d, "M": MONTHS[mo - 1],
             "b": MONTHS[mo - 1][:3], "W": weekday, "a": weekday[:3], "H": f"{h:02d}", "i": f"{mi:02d}", "s": f"{s:02d}",
             "S": f"{s:02d}", "%": "%"}
    return re.sub(r"%(.)", lambda m: str(codes[m.group(1)]) if m.group(1) in codes else m.group(0), str(fmt))


def datediff(a, b):
    x, y = parse_date(a), parse_date(b)
    if x is None or y is None:
        return None
    return (date(*x[:3]) - date(*y[:3])).days


def substring_index(s, delim, n):
    if s is None or delim is None or n is None:
        return None
    if delim == "" or n == 0:
        return ""
    parts = str(s).split(str(delim))
    return str(delim).join(parts[:n] if n > 0 else parts[n:])


def mysql_group_concat(sql):
    """MySQL's GROUP_CONCAT(expr ORDER BY ... SEPARATOR 's') -> SQLite's group_concat(expr, 's' ORDER BY ...).
    Same rewrite as runner.js, so reference solutions can be written the MySQL way."""
    out, i, low = [], 0, sql.lower()
    while True:
        j = low.find("group_concat(", i)
        if j < 0:
            out.append(sql[i:])
            return "".join(out)
        k, depth, quote = j + len("group_concat("), 1, None
        while k < len(sql) and depth:
            ch = sql[k]
            if quote:
                if ch == quote:
                    quote = None
            elif ch in "'\"":
                quote = ch
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            k += 1
        body = sql[j + len("group_concat("):k - 1]
        out.append(sql[i:j] + "group_concat(" + _rewrite_gc_body(body) + ")")
        i = k


def _top_level(body, word):
    """Index of a keyword outside quotes and parentheses, or -1."""
    depth, quote, low = 0, None, body.lower()
    for n, ch in enumerate(body):
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in "'\"":
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif depth == 0 and low.startswith(word, n) and (not word[0].isalnum() or n == 0 or not (low[n - 1].isalnum() or low[n - 1] == "_")):
            return n
    return -1


def _rewrite_gc_body(body):
    sep_at = _top_level(body, "separator")
    sep = "','"
    if sep_at >= 0:
        sep = body[sep_at + len("separator"):].strip()
        body = body[:sep_at]
    order_at = _top_level(body, "order by")
    expr, order = (body[:order_at], body[order_at:]) if order_at >= 0 else (body, "")
    if sep_at < 0 and (not order or _top_level(expr, ",") >= 0):
        return body  # already SQLite style
    return f"{expr.strip()}, {sep}" + (f" {order.strip()}" if order else "")


def connect(question):
    db = sqlite3.connect(":memory:")
    db.create_function("YEAR", 1, lambda v: (parse_date(v) or [None])[0])
    db.create_function("MONTH", 1, lambda v: (parse_date(v) or [None, None])[1])
    db.create_function("DAY", 1, lambda v: (parse_date(v) or [None, None, None])[2])
    db.create_function("DATE_FORMAT", 2, date_format)
    db.create_function("DATEDIFF", 2, datediff)
    db.create_function("SUBSTRING_INDEX", 3, substring_index)
    for t in question["tables"]:
        cols = ", ".join(f"{n} {ty}" for n, ty in t["columns"])
        db.execute(f"CREATE TABLE {t['name']} ({cols})")
        marks = ", ".join("?" for _ in t["columns"])
        for row in t["rows"]:
            if len(row) != len(t["columns"]):
                problem(question["id"], f"table {t['name']} has a row with {len(row)} values for {len(t['columns'])} columns: {row}")
                continue
            db.execute(f"INSERT INTO {t['name']} VALUES ({marks})", row)
    return db


def show_table(columns, rows):
    cells = [[("NULL" if v is None else str(round(v, 4)) if isinstance(v, float) else str(v)) for v in r] for r in rows]
    widths = [max([len(c)] + [len(r[i]) for r in cells]) for i, c in enumerate(columns)]
    line = lambda vals: "  | " + " | ".join(v.ljust(w) for v, w in zip(vals, widths)) + " |"
    out = [line(columns), "  |" + "|".join("-" * (w + 2) for w in widths) + "|"]
    out += [line(r) for r in cells] or ["  (no rows)"]
    return "\n".join(out)


# ---------- Checks ----------

COMMON = ["id", "section", "type", "topic", "title", "prompt", "approach"]
NEEDS = {
    "mcq": ["options", "answer", "explanations"],
    "multi": ["options", "answers", "explanations"],
    "sql": ["tables", "solution", "starter", "mistakes"],
    "python": ["tests", "solution", "starter", "mistakes"],
}


def check_structure(bank):
    seen = {}
    for q in bank:
        where = f"{q.get('id', '?')} ({q['_file']})"
        for field in COMMON + NEEDS.get(q.get("type"), []):
            if field not in q or q[field] in ("", [], None):
                problem(where, f"missing field '{field}'")
        if q.get("id") in seen:
            problem(where, f"duplicate id (also in {seen[q['id']]})")
        seen[q.get("id")] = q["_file"]
        sec = q.get("section")
        if sec not in PER_TEST:
            problem(where, f"unknown section '{sec}'")
        elif q.get("type") not in TYPE_FOR[sec]:
            problem(where, f"type '{q.get('type')}' does not fit section '{sec}' (expected one of {sorted(TYPE_FOR[sec])})")
        if q.get("type") == "multi":
            opts = q.get("options", [])
            if not 4 <= len(opts) <= 7 or len(set(map(str.strip, opts))) != len(opts):
                problem(where, f"multi-select needs 4 to 7 distinct options, has {len(opts)}")
            answers = q.get("answers", [])
            if not answers or len(set(answers)) != len(answers) or not all(isinstance(a, int) and 0 <= a < len(opts) for a in answers):
                problem(where, f"answers {answers!r} must be distinct valid option indexes, at least one")
            exps = q.get("explanations", [])
            if len(exps) != len(opts):
                problem(where, "needs one explanation per option")
            else:
                for i, e in enumerate(exps):
                    if (i in answers) != e.startswith("Correct"):
                        problem(where, f"option {i + 1}: explanations must start with 'Correct' exactly for the options that should be selected")
        if q.get("type") == "mcq":
            opts = q.get("options", [])
            if len(opts) != 4:
                problem(where, f"has {len(opts)} options, needs exactly 4")
            if len(set(map(str.strip, opts))) != len(opts):
                problem(where, "has duplicate options")
            ans = q.get("answer")
            if not isinstance(ans, int) or isinstance(ans, bool) or not 0 <= ans < len(opts):
                problem(where, f"answer index {ans!r} is not valid")
            if len(q.get("explanations", [])) != len(opts) or not all(e.strip() for e in q.get("explanations", [])):
                problem(where, "needs one non-empty explanation per option")
            elif isinstance(ans, int) and 0 <= ans < len(opts) and not q["explanations"][ans].startswith("Correct"):
                problem(where, "the correct option's explanation should start with 'Correct'")


def check_difficulty(bank):
    for q in bank:
        if "difficulty" in q and q["difficulty"] not in ("Easy", "Medium", "Hard"):
            problem(q.get("id", "?"), f"difficulty must be Easy, Medium or Hard, not {q['difficulty']!r}")


def check_sql(q):
    where = q["id"]
    print(f"\n[SQL] {q['id']}: {q['title']}")
    try:
        db = connect(q)
        cur = db.execute(mysql_group_concat(text(q["solution"])))
        columns = [d[0] for d in cur.description]
        rows = cur.fetchall()
    except sqlite3.Error as e:
        problem(where, f"reference solution fails in sqlite3: {e}")
        return
    print(show_table(columns, rows))
    prompt = text(q["prompt"])
    if not rows:
        problem(where, "reference solution returns no rows on the sample data")
    for c in columns:
        if f"`{c}`" not in prompt:
            problem(where, f"output column '{c}' is not named in the prompt")
    if "ORDER BY" not in text(q["solution"]).upper():
        problem(where, "reference solution has no ORDER BY, so row order is undefined")
    if "sort" not in prompt.lower():
        problem(where, "prompt does not state the sort order")


def load_harness():
    source = (ROOT / "runner.js").read_text(encoding="utf-8")
    m = re.search(r"const PY_HARNESS = String\.raw`(.*?)`", source, re.S)
    if not m:
        sys.exit("Could not find PY_HARNESS in runner.js")
    namespace = {}
    exec(m.group(1), namespace)
    return namespace["run_tests"]


def triplets_residues(arr, d):
    """Count i < j < k with (arr[i] + arr[j] + arr[k]) % d == 0 from remainder frequencies.
    Independent of the reference solution, which walks pairs and looks left."""
    cnt = Counter(x % d for x in arr)
    keys = list(cnt)
    rank = {r: i for i, r in enumerate(keys)}
    ans = 0
    for r, c in cnt.items():
        if (3 * r) % d == 0:
            ans += c * (c - 1) * (c - 2) // 6
    for a, c in cnt.items():
        if c < 2:
            continue
        b = (-2 * a) % d
        if b != a:
            ans += (c * (c - 1) // 2) * cnt[b]
    for i, a in enumerate(keys):
        for b in keys[i + 1:]:
            c = (-(a + b)) % d
            if c == a or c == b:
                continue
            rc = rank.get(c)
            if rc is None or rc <= rank[b]:
                continue
            ans += cnt[a] * cnt[b] * cnt[c]
    return ans


def triplets_brute(arr, d):
    n = len(arr)
    ans = 0
    for i in range(n):
        ai = arr[i]
        for j in range(i + 1, n):
            s = ai + arr[j]
            for k in range(j + 1, n):
                if (s + arr[k]) % d == 0:
                    ans += 1
    return ans


def oracle_triplet_count(arr, d):
    fast = triplets_residues(arr, d)
    if len(arr) <= 520:
        brute = triplets_brute(arr, d)
        if brute != fast:
            raise AssertionError(f"triplet oracles disagree: brute {brute}, residues {fast}")
    return fast


def oracle_max_reward(k, reward_1, reward_2):
    base = sum(reward_2)
    diffs = sorted((a - b for a, b in zip(reward_1, reward_2)), reverse=True)
    by_diff = base + sum(diffs[:k])
    order = sorted(range(len(reward_1)), key=lambda i: (reward_1[i] - reward_2[i], -i), reverse=True)
    chosen = set(order[:k])
    by_index = sum(reward_1[i] if i in chosen else reward_2[i] for i in range(len(reward_1)))
    if by_diff != by_index:
        raise AssertionError(f"reward oracles disagree: {by_diff} vs {by_index}")
    n = len(reward_1)
    if n <= 18:
        best = None
        for mask in range(1 << n):
            if bin(mask).count("1") != k:
                continue
            total = sum(reward_1[i] if (mask >> i) & 1 else reward_2[i] for i in range(n))
            if best is None or total > best:
                best = total
        if best != by_diff:
            raise AssertionError(f"reward brute {best} != greedy {by_diff}")
    return by_diff


def check_oracle(q, tests):
    """Recompute each test with an independent oracle when this question has one."""
    src = text(q.get("solution", ""))
    if "def getTripletCount(" in src:
        fn_name, fn = "getTripletCount", oracle_triplet_count
    elif "def getMaximumRewardPoints(" in src:
        fn_name, fn = "getMaximumRewardPoints", oracle_max_reward
    else:
        return
    env = {"__builtins__": __builtins__, fn_name: fn}
    for t in tests:
        if "expr" not in t or "expect" not in t:
            continue
        try:
            got = eval(t["expr"], env)
            want = eval(t["expect"], env)
        except Exception as e:
            problem(q["id"], f"oracle failed on '{t.get('name')}': {e}")
            continue
        if got != want:
            problem(q["id"], f"oracle got {got} for '{t.get('name')}', file says {want}")
        else:
            print(f"  oracle OK  {t['name']} -> {got}")


def check_hidden(q, run_tests, where):
    hidden = q.get("hiddenTests") or []
    if not hidden:
        return
    if not isinstance(hidden, list):
        problem(where, "hiddenTests must be a list")
        return
    names = [t.get("name") for t in q.get("tests", [])]
    for t in hidden:
        if not isinstance(t, dict) or not {"name", "expr", "expect"} <= set(t):
            problem(where, f"hidden test {t.get('name')!r} needs name, expr, and expect")
            continue
        if t["name"] in names:
            problem(where, f"hidden test name {t['name']!r} collides with a sample test")
        names.append(t["name"])
    started = time.perf_counter()
    ref = json.loads(run_tests(text(q["solution"]), json.dumps(hidden)))
    elapsed = time.perf_counter() - started
    print(f"  hidden reference finished in {elapsed:.3f}s")
    if elapsed > 1.0:
        problem(where, f"reference solution took {elapsed:.2f}s on hidden tests (an efficient solution should finish in well under a second)")
    if ref["error"]:
        problem(where, f"reference solution raised {ref['error']} on hidden tests")
    for t in ref["tests"]:
        print(f"  hidden {'PASS' if t['pass'] else 'FAIL'}  {t['name']}{'' if t['pass'] else '  -> ' + t['message']}")
        if not t["pass"]:
            problem(where, f"reference solution fails hidden test '{t['name']}': {t['message']}")
    stub = json.loads(run_tests(text(q["starter"]), json.dumps(hidden)))
    passing = [t["name"] for t in stub["tests"] if t["pass"]]
    if passing:
        problem(where, f"starter stub already passes hidden tests: {', '.join(passing)}")
    check_oracle(q, list(q.get("tests", [])) + hidden)


def check_python(q, run_tests):
    where = q["id"]
    tests = q["tests"]
    print(f"\n[Python] {q['id']}: {q['title']}  ({len(tests)} tests)")
    if not 5 <= len(tests) <= 6:
        problem(where, f"has {len(tests)} sample tests, needs 5 or 6")
    names = [t["name"] for t in tests]
    if len(set(names)) != len(names):
        problem(where, "has duplicate test names")
    ref = json.loads(run_tests(text(q["solution"]), json.dumps(tests)))
    if ref["error"]:
        problem(where, f"reference solution raised {ref['error']}")
    for t in ref["tests"]:
        print(f"  solution {'PASS' if t['pass'] else 'FAIL'}  {t['name']}{'' if t['pass'] else '  -> ' + t['message']}")
        if not t["pass"]:
            problem(where, f"reference solution fails test '{t['name']}': {t['message']}")
    stub = json.loads(run_tests(text(q["starter"]), json.dumps(tests)))
    passing = [t["name"] for t in stub["tests"] if t["pass"]]
    print(f"  starter stub passes {len(passing)} of {len(tests)} tests (should be 0)")
    if passing:
        problem(where, f"starter stub already passes: {', '.join(passing)}")
    check_hidden(q, run_tests, where)


SAFE = {"math": math, "Fraction": Fraction, "comb": math.comb, "perm": math.perm, "factorial": math.factorial,
        "sqrt": math.sqrt, "exp": math.exp, "e": math.e, "__builtins__": {"abs": abs, "round": round, "sum": sum, "min": min, "max": max, "float": float, "int": int, "len": len}}


def check_truth(q):
    """Multi-select: each option's claim is evaluated independently and must match the answer set."""
    where = q["id"]
    try:
        truths = [bool(eval(expr, dict(SAFE))) for expr in q["check"]["truth"]]
    except Exception as e:
        problem(where, f"truth check does not evaluate: {e}")
        return None
    expected = [i for i, t in enumerate(truths) if t]
    if sorted(q["answers"]) != expected:
        problem(where, f"truth check says options {expected} are true, but the answers are {sorted(q['answers'])}")
    return expected


def check_numeric(q):
    c = q["check"]
    where = q["id"]
    try:
        target = eval(c["compute"], dict(SAFE))
        values = [eval(v, dict(SAFE)) for v in c["values"]]
    except Exception as e:
        problem(where, f"check block does not evaluate: {e}")
        return None
    if len(values) != len(q["options"]):
        problem(where, "check block needs one value per option")
        return None
    rule = c.get("rule", "equal")
    if rule == "equal":
        hits = [i for i, v in enumerate(values) if math.isclose(float(v), float(target), rel_tol=1e-9, abs_tol=1e-12)]
    elif rule == "only_greater":
        hits = [i for i, v in enumerate(values) if float(v) > float(target)]
    elif rule == "only_less":
        hits = [i for i, v in enumerate(values) if float(v) < float(target)]
    else:
        problem(where, f"unknown check rule '{rule}'")
        return None
    if hits != [q["answer"]]:
        problem(where, f"recomputed answer {float(target):.6g} matches options {hits}, but the answer key is {q['answer']}")
    return float(target)


def normalize_row(row):
    return [round(v, 2) if isinstance(v, (int, float)) and not isinstance(v, bool) else v for v in row]


def check_generated_code(node, run_tests, per_template=60):
    """Each generated coding question has expected output computed in JavaScript and a reference solution in
    Python or SQL. Run the reference here and require it to match, for many instances of every template."""
    run = subprocess.run([node, str(ROOT / "tools" / "dump_code.mjs"), str(per_template)], capture_output=True, text=True)
    if run.returncode != 0:
        problem("generators_code.js", f"could not build coding questions: {run.stderr.strip()[:300]}")
        return
    questions = json.loads(run.stdout)
    counts = {}
    for q in questions:
        key = q["generated"]
        where = f"{key} ({q['id']})"
        counts[key] = counts.get(key, 0) + 1
        for ch, label in BAD_DASHES.items():
            if ch in json.dumps(q, ensure_ascii=False):
                problem(where, f"contains an {label}")
        if q["type"] == "python" and q.get("packages") and not all(_importable(m) for m in q["packages"]):
            if key not in SKIPPED:
                SKIPPED.append(key)
            continue
        if q["type"] == "python":
            if len(q["tests"]) not in (5, 6):
                problem(where, f"has {len(q['tests'])} tests")
            ref = json.loads(run_tests(text(q["solution"]), json.dumps(q["tests"])))
            bad = [t for t in ref["tests"] if not t["pass"]]
            if ref["error"] or bad:
                problem(where, f"reference solution fails: {ref['error'] or bad[0]['name'] + ': ' + bad[0]['message']}")
            stub = json.loads(run_tests(text(q["starter"]), json.dumps(q["tests"])))
            if any(t["pass"] for t in stub["tests"]):
                problem(where, "starter stub passes a test")
        else:
            try:
                db = connect(q)
                cur = db.execute(mysql_group_concat(text(q["solution"])))
                columns = [d[0] for d in cur.description]
                rows = [normalize_row(list(r)) for r in cur.fetchall()]
            except sqlite3.Error as e:
                problem(where, f"reference SQL fails: {e}")
                continue
            want = [normalize_row(r) for r in q["expected"]["rows"]]
            if columns != q["expected"]["columns"]:
                problem(where, f"columns {columns} differ from expected {q['expected']['columns']}")
            if rows != want:
                problem(where, f"reference SQL returned {rows[:4]}... but the generator expected {want[:4]}...")
            prompt = text(q["prompt"])
            for c in columns:
                if f"`{c}`" not in prompt:
                    problem(where, f"output column '{c}' is not named in the prompt")
    for key, n in sorted(counts.items()):
        print(f"  {key:<28} {n} generated, reference solution checked against independent expected output")


def _importable(module):
    try:
        __import__(module)
        return True
    except ImportError:
        return False


LC_PROBLEM_FIELDS = ["id", "title", "difficulty", "tags", "statement", "examples", "constraints", "hints", "solution",
                     "walkthrough", "approach", "complexity", "tests", "learn", "guided", "starter", "topic"]
LC_LEARN_FIELDS = ["restate", "brute", "insight", "trace", "chunks"]
LC_MIN_HIDDEN = 8


def check_lc():
    sys.path.insert(0, str(ROOT / "tools"))
    import lc_build
    harness = lc_build.load_harness()
    judge = harness["judge"]
    prefix = "window.LC_DATA = (window.LC_DATA || []).concat("
    index_html = (ROOT / "index.html").read_text()
    topics = []
    for key, _, _ in lc_build.TOPICS:
        path = ROOT / "lc" / "data" / f"{key}.js"
        if not path.exists():
            problem(f"lc/{key}", "built data file is missing (run python3 tools/lc_build.py)")
            continue
        if f"lc/data/{key}.js" not in index_html:
            problem(f"lc/{key}", "index.html does not load this topic")
        raw = path.read_text().strip()
        if not raw.startswith(prefix):
            problem(f"lc/{key}", "unexpected file format")
            continue
        topics += json.loads(raw[len(prefix):].rstrip(";").rstrip()[:-1])
    for f in [ROOT / "index.html", ROOT / "assessment.html"] + sorted((ROOT / "lc").glob("*.js")) + sorted((ROOT / "lc").glob("*.css")) + sorted((ROOT / "lc" / "data").glob("*.js")):
        txt = f.read_text()
        for ch, name in BAD_DASHES.items():
            if ch in txt:
                problem(str(f.relative_to(ROOT)), f"contains an {name}")

    seen = set()
    total_tests = 0
    print(f"  {'Topic':<34}{'Problems':>9}{'Easy':>6}{'Med':>6}{'Hard':>6}{'Tests':>8}  Visuals")
    for t in topics:
        where_t = f"lc/{t['key']}"
        lesson = t.get("lesson") or {}
        for i, v in enumerate(lesson.get("visuals", [])):
            if not v.get("frames"):
                problem(where_t, f"visual {i} has no frames")
        if t.get("group") == "Patterns":
            for f in ("signals", "idea", "template", "complexity", "interview", "mistakes"):
                if not lesson.get(f):
                    problem(where_t, f"lesson is missing {f}")
            if not lesson.get("visuals"):
                problem(where_t, "lesson has no visualizer")
        n_tests = 0
        for p in t["problems"]:
            where = f"{where_t}/{p.get('id')}"
            missing = [f for f in LC_PROBLEM_FIELDS if not p.get(f)]
            if missing:
                problem(where, f"missing {', '.join(missing)}")
                continue
            if p["id"] in seen:
                problem(where, "duplicate id")
            seen.add(p["id"])
            if p["difficulty"] not in ("Easy", "Medium", "Hard"):
                problem(where, "bad difficulty")
            if len(p["tests"]) < LC_MIN_HIDDEN:
                problem(where, f"only {len(p['tests'])} hidden tests")
            if [f for f in LC_LEARN_FIELDS if not p["learn"].get(f)]:
                problem(where, "Learn walkthrough is incomplete")
            if not {"mcq", "fill"} <= {g.get("kind") for g in p["guided"]}:
                problem(where, "guided mode needs a multiple choice and a fill-in step")
            slim = json.dumps({k: p.get(k) for k in ("fn", "params", "ret", "design", "adapter", "checker", "compare", "inplace")})
            cases = [(e["args"], e["expected"]) for e in p["examples"]] + [(c["args"], c["expected"]) for c in p["tests"]]
            n_tests += len(cases)
            n_ex = len(p["examples"])
            for e in lc_build.check_learn_brute(p, [(a, x, i < n_ex) for i, (a, x) in enumerate(cases)],
                                                lambda code, a, x: json.loads(judge(code, slim, json.dumps(a), json.dumps(x)))):
                problem(where, e)
            starter_failed = False
            for args, expected in cases:
                a, e = json.dumps(args), json.dumps(expected)
                r = json.loads(judge(p["solution"], slim, a, e))
                if not r["pass"]:
                    problem(where, f"reference fails on {a[:120]}: {r.get('error') or r.get('gotText')}")
                    break
                if p.get("brute"):
                    b = json.loads(judge(p["brute"], slim, a, e))
                    if not b["pass"]:
                        problem(where, f"brute force disagrees on {a[:120]}")
                        break
                if not starter_failed:
                    st = json.loads(judge(p["starter"], slim, a, e))
                    starter_failed = not st["pass"]
            if not starter_failed:
                problem(where, "the starter code passes every test, so the tests check nothing")
        total_tests += n_tests
        d = [sum(p.get("difficulty") == x for p in t["problems"]) for x in ("Easy", "Medium", "Hard")]
        print(f"  {t['name']:<34}{len(t['problems']):>9}{d[0]:>6}{d[1]:>6}{d[2]:>6}{n_tests:>8}  {len(lesson.get('visuals', []))}")
    print(f"  {'Total':<34}{len(seen):>9}{'':>18}{total_tests:>8}")


def main():
    if "--lc" in sys.argv:
        print("Coding practice site: lessons and problems")
        check_lc()
        print()
        if problems:
            print(f"FAILED: {len(problems)} problem(s)")
            for p in problems[:80]:
                print(f"  - {p}")
            sys.exit(1)
        print("ALL CHECKS PASSED")
        return
    bank = load_bank()
    check_structure(bank)
    check_difficulty(bank)
    by_section = {s: [q for q in bank if q.get("section") == s] for s in PER_TEST}

    print("=" * 70)
    print("1. SQL coding questions: reference output on the sample tables")
    print("=" * 70)
    for q in by_section["sqlint"]:
        if q.get("tables") and q.get("solution"):
            check_sql(q)

    print("\n" + "=" * 70)
    print("2. Python coding questions: reference solution and starter stub")
    print("=" * 70)
    run_tests = load_harness()
    for q in by_section["python"] + by_section["algo"] + by_section["pandas"] + by_section["numpy"] + [q for q in by_section["de"] if q.get("type") == "python"]:
        if q.get("tests") and q.get("solution"):
            if q.get("packages") and not all(_importable(m) for m in q["packages"]):
                SKIPPED.append(q["id"])
                print(f"\n[Python] {q['id']}: SKIPPED, needs {' and '.join(q['packages'])} (pip install {' '.join(q['packages'])})")
                continue
            check_python(q, run_tests)

    print("\n" + "=" * 70)
    print("3. Multiple choice: structure and recomputed numeric answers")
    print("=" * 70)
    mcqs = [q for q in bank if q.get("type") == "mcq"]
    multis = [q for q in bank if q.get("type") == "multi"]
    for q in multis:
        if "check" in q and "truth" in q["check"]:
            got = check_truth(q)
            if got is not None:
                print(f"  {q['id']}: truth check -> options {[i + 1 for i in got]} are true")
    print(f"  {len(multis)} multi-select questions, {sum('check' in q for q in multis)} with every option checked")
    checked = 0
    for q in mcqs:
        if "check" in q:
            target = check_numeric(q)
            if target is not None:
                checked += 1
                print(f"  {q['id']}: recomputed {target:.6g} -> option {q['answer'] + 1} ({q['options'][q['answer']]})")
    print(f"  {len(mcqs)} multiple choice questions, {checked} with numeric answers recomputed")
    # The correct option shouldn't sit in the same position so often that guessing it pays off
    for s in ("stats", "sqlbasic", "math", "ml", "ab", "de"):
        positions = [q["answer"] for q in by_section[s] if isinstance(q.get("answer"), int)]
        if not positions:
            continue
        counts = [positions.count(i) for i in range(4)]
        limit = math.ceil(len(positions) / 4) + 1
        print(f"  {NAMES[s]}: correct answer positions A-D = {counts}")
        if min(counts) == 0 or max(counts) > limit:
            problem(NAMES[s], f"correct answers are unevenly spread across positions {counts} (each should be used, at most {limit})")

    print("\n" + "=" * 70)
    print("4. Section sizes")
    print("=" * 70)
    for s, need in PER_TEST.items():
        have = len(by_section[s])
        flag = "" if have >= need else "  <- NOT ENOUGH FOR A TEST"
        if have < need:
            problem(NAMES[s], f"has {have} questions but a test needs {need}")
        print(f"  {NAMES[s]:<20} {have:>3} in bank  (test uses {need}, target {TARGET[s]}){flag}")
    print(f"  {'Total':<20} {len(bank):>3}")

    print("\n" + "=" * 70)
    print("5. Question generators")
    print("=" * 70)
    node = shutil.which("node")
    if not node:
        print("  Node.js not found, so the generators were not checked. Install Node to check them.")
    else:
        run = subprocess.run([node, str(ROOT / "tools" / "check_generators.mjs")], capture_output=True, text=True)
        print("  " + (run.stdout + run.stderr).strip().replace("\n", "\n  "))
        if run.returncode != 0:
            problem("generators.js", "the generator check failed (see above)")

    print("\n" + "=" * 70)
    print("6. Generated coding questions (Python and SQL)")
    print("=" * 70)
    if node:
        check_generated_code(node, run_tests)

    print("\n" + "=" * 70)
    print("7. Coding practice site: lessons and problems (reference, brute force and starter run on every test)")
    print("=" * 70)
    check_lc()

    print()
    if problems:
        print(f"FAILED: {len(problems)} problem(s)")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)
    if SKIPPED:
        print(f"ALL CHECKS PASSED, except {len(SKIPPED)} question(s) or generator(s) skipped because pandas or numpy isn't installed here: pip install pandas numpy")
    else:
        print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
