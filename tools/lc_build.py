#!/usr/bin/env python3
"""Build the LeetCode-style practice data:  python3 tools/lc_build.py [topic ...]

Reads lc_src/topics/<topic>.py, runs every reference solution through the same judge the browser uses
(LC_HARNESS in lc/judge.js) to compute expected outputs, checks everything, and writes lc/data/<topic>.js.
With no arguments it builds every topic in TOPICS order. It stops with an error on any problem.

A topic file defines LESSON (a dict) and PROBLEMS (a list of dicts). Write all text yourself, in plain words.
No em dashes or en dashes anywhere. Markdown in text fields: paragraphs, "- " lists, "1. " lists, `code`,
**bold**, ```python fenced code```, "### " headings, and | tables |.

LESSON fields
  title        "Two Pointers"
  summary      one or two sentences: what the pattern is for
  signals      list of strings: phrases in a problem statement that hint at this pattern
  idea         markdown: the core idea in plain words
  template     Python 3 code: a reusable template with a comment on (almost) every line
  example      dict(title, problem (markdown), walkthrough (markdown, step by step), visual=index into visuals or None)
  visuals      list of dict(title, code (Python shown beside the stepper), trace=function returning frames,
               see lc_src/lc_helpers.py). The build calls trace() and stores the frames.
  complexity   markdown: time and space, and why
  interview    markdown: how to explain the approach out loud in an interview
  mistakes     list of strings: common mistakes
  quiz         optional list of dict(q, options (4 strings), answer (index), explain)
  order        optional list of problem ids from easy to hard (defaults to Easy, Medium, Hard in file order)
  sections     optional list of dict(heading, body (markdown), visual=index into visuals (optional)) for extra
               material. Foundations topics (approach, big_o, python_toolkit, recursion) only need title, summary
               and sections, plus optional visuals, quiz and a few warm-up problems.

PROBLEM fields (required unless marked optional)
  id           kebab-case, unique across all topics
  title        your own title (never a LeetCode title)
  difficulty   "Easy" | "Medium" | "Hard"
  tags         list of pattern tags, like ["Hash Map", "Sorting"]
  statement    markdown, original wording
  fn           method name in snake_case (inside class Solution). Not used for design problems.
  params       list of (name, type) using Python 3 hints: "List[int]", "int", "str", "Optional[ListNode]",
               "Optional[TreeNode]", "List[List[int]]", "Optional[Node]" (graph from an adjacency list), ...
               ListNode / TreeNode / Node params are given in tests as lists (tree: level order with None).
  ret          return type hint, same rules (a returned ListNode/TreeNode is compared as a list)
  examples     2 or 3 of: dict(args=[...], explain="...") (explain optional). Output is computed.
  constraints  list of strings
  hints        list of 2 to 4 progressive hints, vaguest first
  solution     Python 3 reference solution written as class Solution with the method (or the design class)
  walkthrough  list of [code, explanation] pairs going through the solution line by line
  approach     markdown: the idea of the solution
  complexity   [time, space], like ["O(n)", "O(n)"]
  tests        hand-written hidden tests, edge cases first: each is a list of args, or dict(args=[...], note="empty list")
               The note is shown when that test fails, so say what it checks.
  gen          optional function(rng) -> list of args for one random test (rng is random.Random)
  n_random     optional, how many random tests to generate (default 10)
  brute        optional, a slower independent solution (same signature) used only to double check the reference
  compare      optional: "exact" (default) | "unordered" (any order of the top level list) | "unordered_nested"
               (any order at both levels, e.g. groups of anagrams) | "float" | "checker"
  checker      Python source defining check(args, got, expected) -> True or a message string. Use with
               compare="checker" when many answers are right (any valid topological order).
  adapter      Python source defining call(fn, *args) -> result, for problems whose input can't be built from
               types alone (a list with a cycle, nodes picked by value). Helpers available: build_list,
               list_values, build_tree, tree_values, find_tree_node, build_graph, graph_values, ListNode, TreeNode, Node.
  inplace      optional index of the param that is modified in place; the judge compares that param after the call
  design       optional class name for design problems. Then tests are [ops, args] like
               [["MinStack", "push", "top"], [[], [3], []]] and the result is the list of return values
               (None for the constructor). Design problems also need starter.
  starter      optional starter code (generated from fn/params/ret if missing)
  learn        REQUIRED "Learn this problem" walkthrough, shown before the learner codes:
                 dict(restate=markdown: the problem again in plain everyday words, what goes in and what comes out,
                      brute=markdown: the most obvious approach, WHY it is slow (its Big-O and what that means at the max
                            input size), and its FULL code as a ```python block with class Solution (or the design
                            class). Never pseudocode: the build runs it on every example and hidden test. If it is
                            too slow for the biggest tests, end the text with BRUTE_SLOW_NOTE,
                      insight=markdown: the key observation that leads to the pattern, and how the problem statement
                              hints at it,
                      trace=markdown: the fast approach traced step by step on Example 1 (numbered list or a | table |
                            of variable values per step),
                      chunks=[dict(code="a few lines of the solution", explain=markdown), ...]: the reference solution
                             built up in 3 to 7 small chunks, in order; every line in a chunk is explained, saying why
                             it exists. Joined in order, the chunks should read as the full solution.)
  guided       REQUIRED list of steps for guided mode (every problem: at least 1 mcq and at least 1 fill step):
                 dict(kind="mcq", q=markdown, options=[...], answer=index, explain=markdown)
                 dict(kind="fill", q=markdown, code="code with ___ blanks", blanks=["answer", ...], explain=markdown)
                   Blank answers are compared ignoring spaces; give alternatives as "a|b".
               After the steps the learner writes the full solution in the editor.
  teach        optional markdown shown above the statement: a short explanation of one concept plus a worked
               example (used by the tiny Python Fundamentals exercises)
  concept      optional short label for the concept an exercise practices, like "Slicing"
  mistake_hints optional dict: {"IndexError": "...", "TLE": "...", "wrong": "..."} targeted tips shown after a failed
               submission, keyed by error type, "TLE", or "wrong" (wrong answer)
"""
import importlib.util
import json
import random
import re
import signal
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "lc_src" / "topics"
OUT = ROOT / "lc" / "data"
sys.path.insert(0, str(ROOT / "lc_src"))

# Roadmap order. group: Foundations come first, then the patterns, then the data science track.
TOPICS = [
    ("approach", "How to Solve Any Problem", "Foundations"),
    ("python_basics", "Python Fundamentals", "Foundations"),
    ("big_o", "Big-O and Complexity", "Foundations"),
    ("python_toolkit", "Python 3 Toolkit for Interviews", "Foundations"),
    ("recursion", "Recursion and the Call Stack", "Foundations"),
    ("bridge", "Bridge Problems", "Foundations"),
    ("arrays_hashing", "Arrays & Hashing", "Patterns"),
    ("two_pointers", "Two Pointers", "Patterns"),
    ("sliding_window", "Sliding Window", "Patterns"),
    ("stack", "Stack", "Patterns"),
    ("binary_search", "Binary Search", "Patterns"),
    ("linked_list", "Linked List", "Patterns"),
    ("trees", "Trees", "Patterns"),
    ("tries", "Tries", "Patterns"),
    ("heap", "Heap / Priority Queue", "Patterns"),
    ("backtracking", "Backtracking", "Patterns"),
    ("graphs", "Graphs", "Patterns"),
    ("advanced_graphs", "Advanced Graphs", "Patterns"),
    ("dp_1d", "1-D Dynamic Programming", "Patterns"),
    ("dp_2d", "2-D Dynamic Programming", "Patterns"),
    ("greedy", "Greedy", "Patterns"),
    ("intervals", "Intervals", "Patterns"),
    ("math_geometry", "Math & Geometry", "Patterns"),
    ("bit_manipulation", "Bit Manipulation", "Patterns"),
]
TOPIC_NAMES = {k: n for k, n, _ in TOPICS}
TOPIC_GROUP = {k: g for k, _, g in TOPICS}
DIFFS = ("Easy", "Medium", "Hard")
BAD_DASHES = {"\u2014": "em dash", "\u2013": "en dash"}
LESSON_REQUIRED = ["title", "summary", "signals", "idea", "template", "example", "visuals", "complexity", "interview", "mistakes"]
PROBLEM_REQUIRED = ["id", "title", "difficulty", "tags", "statement", "examples", "constraints", "hints", "solution",
                    "walkthrough", "approach", "complexity", "tests", "learn", "guided"]
LEARN_REQUIRED = ["restate", "brute", "insight", "trace", "chunks"]
MIN_HIDDEN = 8
# Ends the brute force step of problems whose brute force can't finish the biggest hidden tests
BRUTE_SLOW_NOTE = ("This code is correct and passes the examples, but the biggest hidden tests are too much for it, "
                   "so Submit can time out. That is why the next steps look for a faster idea.")
BRUTE_TEST_SECONDS = 0.3


class BuildError(Exception):
    pass


def load_harness():
    source = (ROOT / "lc" / "judge.js").read_text()
    m = re.search(r"const LC_HARNESS = String\.raw`(.*?)`\n", source, re.S)
    if not m:
        raise SystemExit("Could not find LC_HARNESS in lc/judge.js")
    ns = {}
    exec(m.group(1), ns)
    return ns


def load_module(path):
    spec = importlib.util.spec_from_file_location(f"lc_topic_{path.stem}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_dashes(where, value, errors):
    blob = json.dumps(value, ensure_ascii=False)
    for ch, name in BAD_DASHES.items():
        if ch in blob:
            errors.append(f"{where}: contains an {name}")


def starter_for(p):
    if p.get("starter"):
        return p["starter"]
    params = ", ".join(f"{n}: {t}" for n, t in p["params"])
    head = []
    blob = " ".join(t for _, t in p["params"]) + " " + (p.get("ret") or "")
    if "ListNode" in blob:
        head += ["# Definition for singly-linked list (provided by the judge, no need to paste it):",
                 "# class ListNode:", "#     def __init__(self, val=0, next=None):", "#         self.val = val",
                 "#         self.next = next", ""]
    if "TreeNode" in blob:
        head += ["# Definition for a binary tree node (provided by the judge, no need to paste it):",
                 "# class TreeNode:", "#     def __init__(self, val=0, left=None, right=None):", "#         self.val = val",
                 "#         self.left = left", "#         self.right = right", ""]
    if re.search(r"\bNode\b", blob):
        head += ["# Definition for a Node (provided by the judge, no need to paste it):",
                 "# class Node:", "#     def __init__(self, val=0, neighbors=None, next=None, random=None):",
                 "#         self.val = val", "#         self.neighbors = neighbors if neighbors is not None else []",
                 "#         self.next = next", "#         self.random = random", ""]
    ret = f" -> {p['ret']}" if p.get("ret") else ""
    return "\n".join(head + ["class Solution:", f"    def {p['fn']}(self{', ' if params else ''}{params}){ret}:", "        ", ""])


def fmt_input(p, args):
    if p.get("design"):
        return f"{json.dumps(args[0])}\n{json.dumps(args[1])}"
    return ", ".join(f"{n} = {args[i]!r}" for i, (n, _) in enumerate(p["params"]))


def slim(p):
    return json.dumps({k: p.get(k) for k in ("fn", "params", "ret", "design", "adapter", "checker", "compare", "inplace")})


def run(h, code, p, args, expected=None):
    raw = h["judge"](code, slim(p), json.dumps(args), None if expected is None else json.dumps(expected))
    return json.loads(raw)


class TooSlow(BaseException):
    pass


def _too_slow(*_):
    raise TooSlow()


def check_learn_brute(p, cases, run_case):
    """Runs the full brute force shown in the Learn tab. cases is a list of (args, expected, is_example) and
    run_case(code, args, expected) returns the judge's result. Returns a list of error strings."""
    text = p["learn"]["brute"]
    name = p.get("design") or "Solution"
    blocks = [b for b in re.findall(r"```python\n(.*?)```", text, re.S) if re.search(rf"^class {name}\b", b, re.M)]
    if len(blocks) != 1:
        return [f"learn.brute needs exactly one ```python block with the full class {name}, found {len(blocks)}"]
    slow_ok = BRUTE_SLOW_NOTE in text
    for args, expected, is_example in cases:
        timed = slow_ok and not is_example  # every other case has to finish
        timed_out = False
        if timed:
            old = signal.signal(signal.SIGALRM, _too_slow)
            signal.setitimer(signal.ITIMER_REAL, BRUTE_TEST_SECONDS)
        try:
            r = run_case(blocks[0], args, expected)
        except TooSlow:
            timed_out = True
        finally:
            if timed:
                signal.setitimer(signal.ITIMER_REAL, 0)
                signal.signal(signal.SIGALRM, old)
        if timed_out or (timed and not r["pass"] and "TooSlow" in (r.get("error") or "")):
            continue
        if not r["pass"]:
            return [f"the brute force in the Learn tab is wrong on {str(args)[:120]}: {r.get('error') or r.get('gotText')}"]
    return []


def build_problem(p, topic, h, errors, seen_ids):
    where = f"{topic}/{p.get('id', '?')}"
    for f in PROBLEM_REQUIRED:
        if f not in p or p[f] in (None, "", []):
            errors.append(f"{where}: missing {f}")
    if errors and any(e.startswith(where) for e in errors):
        return None
    if p["id"] in seen_ids:
        errors.append(f"{where}: duplicate id")
    seen_ids.add(p["id"])
    if p["difficulty"] not in DIFFS:
        errors.append(f"{where}: difficulty must be Easy, Medium or Hard")
    if not p.get("design") and (not p.get("fn") or "params" not in p):
        errors.append(f"{where}: needs fn and params (or design)")
        return None
    if p.get("design") and not p.get("starter"):
        errors.append(f"{where}: design problems need a starter")
    if not 2 <= len(p["examples"]) <= 3:
        errors.append(f"{where}: needs 2 or 3 examples")
    if not 2 <= len(p["hints"]) <= 4:
        errors.append(f"{where}: needs 2 to 4 hints")
    if p.get("compare") == "checker" and not p.get("checker"):
        errors.append(f"{where}: compare=checker needs checker")
    for pair in p["walkthrough"]:
        if not (isinstance(pair, (list, tuple)) and len(pair) == 2):
            errors.append(f"{where}: walkthrough entries must be [code, explanation]")
            break

    # Tests: hand-written, then random
    rng = random.Random(f"{p['id']}-seed")
    raw = []
    for t in p["tests"]:
        raw.append(t if isinstance(t, dict) else {"args": t})
    if p.get("gen"):
        for _ in range(p.get("n_random", 10)):
            raw.append({"args": p["gen"](rng), "note": "random case"})
    tests, keys = [], set()
    example_keys = {json.dumps(e["args"]) for e in p["examples"]}
    for t in raw:
        k = json.dumps(t["args"])
        if k in keys or k in example_keys:
            continue
        keys.add(k)
        tests.append({"args": t["args"], "note": t.get("note", "")})
    if len(tests) < MIN_HIDDEN:
        errors.append(f"{where}: only {len(tests)} distinct hidden tests, needs at least {MIN_HIDDEN}")

    sol = p["solution"]
    examples = []
    for e in p["examples"]:
        r = run(h, sol, p, e["args"])
        if not r["ok"]:
            errors.append(f"{where}: reference failed on example {e['args']!r}: {r['error']}")
            continue
        examples.append({"args": e["args"], "expected": r["got"], "input": fmt_input(p, e["args"]),
                         "output": r["gotText"], "explain": e.get("explain", "")})
    for t in tests:
        r = run(h, sol, p, t["args"])
        if not r["ok"]:
            errors.append(f"{where}: reference failed on test {str(t['args'])[:200]}: {r['error']}")
            continue
        t["expected"] = r["got"]
        # A checker must accept the reference's own answer
        if p.get("compare") == "checker":
            again = run(h, sol, p, t["args"], r["got"])
            if not again["pass"]:
                errors.append(f"{where}: checker rejects the reference answer on {str(t['args'])[:200]}: {again.get('why') or again.get('error')}")
        if p.get("brute"):
            b = run(h, p["brute"], p, t["args"], r["got"])
            if not b["pass"]:
                errors.append(f"{where}: brute force disagrees on {str(t['args'])[:200]}: brute {b.get('gotText') or b.get('error')}, reference {r['gotText']}")
    size = len(json.dumps(tests))
    if size > 200_000:
        errors.append(f"{where}: tests are {size} bytes, keep them under 200 KB")

    learn = p.get("learn") or {}
    for f in LEARN_REQUIRED:
        if not learn.get(f):
            errors.append(f"{where}: learn needs {f}")
    if learn.get("brute"):
        cases = [(e["args"], e["expected"], True) for e in examples] + [(t["args"], t["expected"], False) for t in tests if "expected" in t]
        errors += [f"{where}: {e}" for e in check_learn_brute(p, cases, lambda code, a, x: run(h, code, p, a, x))]
    chunks = learn.get("chunks") or []
    if chunks and not (2 <= len(chunks) <= 10 and all(c.get("code") and c.get("explain") for c in chunks)):
        errors.append(f"{where}: learn.chunks needs 2 to 10 entries, each with code and explain")
    kinds = {g.get("kind") for g in p.get("guided") or []}
    if not {"mcq", "fill"} <= kinds:
        errors.append(f"{where}: guided needs at least one mcq step and one fill step")
    for g in p.get("guided") or []:
        if g.get("kind") == "mcq":
            if not (len(g.get("options", [])) >= 2 and 0 <= g.get("answer", -1) < len(g["options"])):
                errors.append(f"{where}: guided mcq needs options and a valid answer")
        elif g.get("kind") == "fill":
            if g.get("code", "").count("___") != len(g.get("blanks", [])):
                errors.append(f"{where}: guided fill needs one blanks entry per ___")
        else:
            errors.append(f"{where}: guided step kind must be mcq or fill")

    out = {k: p[k] for k in ("id", "title", "difficulty", "tags", "statement", "constraints", "hints", "approach",
                             "complexity") if k in p}
    out.update({
        "topic": topic, "fn": p.get("fn"), "params": [list(x) for x in p.get("params", [])], "ret": p.get("ret"),
        "starter": starter_for(p), "solution": sol, "walkthrough": [list(x) for x in p["walkthrough"]],
        "examples": examples, "tests": tests,
    })
    for k in ("compare", "checker", "adapter", "inplace", "design", "guided", "mistake_hints", "brute", "teach", "concept", "learn"):
        if p.get(k) is not None:
            out[k] = p[k]
    check_dashes(where, {k: v for k, v in out.items() if k != "tests"}, errors)
    return out


def build_lesson(lesson, topic, errors):
    where = f"{topic}/lesson"
    # Foundations lessons are free-form: title, summary and sections are enough
    required = LESSON_REQUIRED if TOPIC_GROUP.get(topic) != "Foundations" else ["title", "summary", "sections"]
    for f in required:
        if f not in lesson:
            errors.append(f"{where}: missing {f}")
    out = {k: v for k, v in lesson.items() if k != "visuals"}
    visuals = []
    for i, v in enumerate(lesson.get("visuals", [])):
        try:
            frames = v["trace"]()
        except Exception as e:
            errors.append(f"{where}: visual {i} trace failed: {e!r}")
            continue
        if not frames:
            errors.append(f"{where}: visual {i} has no frames")
        visuals.append({"title": v["title"], "code": v.get("code", ""), "frames": frames, **({"given": v["given"]} if v.get("given") else {})})
    out["visuals"] = visuals
    check_dashes(where, out, errors)
    return out


def build_topic(topic, h, seen_ids):
    path = SRC / f"{topic}.py"
    if not path.exists():
        return None, [f"{topic}: no source file {path.relative_to(ROOT)}"]
    errors = []
    mod = load_module(path)
    lesson = build_lesson(getattr(mod, "LESSON", {}), topic, errors)
    problems = []
    for p in getattr(mod, "PROBLEMS", []):
        built = build_problem(p, topic, h, errors, seen_ids)
        if built:
            problems.append(built)
    ids = [p["id"] for p in problems]
    order = lesson.get("order") or [p["id"] for d in DIFFS for p in problems if p["difficulty"] == d]
    for pid in order:
        if pid not in ids:
            errors.append(f"{topic}: lesson order names unknown problem {pid}")
    missing = [i for i in ids if i not in order]
    lesson["order"] = order + missing
    data = {"key": topic, "name": TOPIC_NAMES.get(topic, topic), "group": TOPIC_GROUP.get(topic), "lesson": lesson, "problems": problems}
    return data, errors


def write_topic(data):
    OUT.mkdir(parents=True, exist_ok=True)
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    (OUT / f"{data['key']}.js").write_text(f"window.LC_DATA = (window.LC_DATA || []).concat([{body}]);\n")


def main(argv):
    h = load_harness()
    keys = argv or [k for k, _, _ in TOPICS if (SRC / f"{k}.py").exists()]
    seen = set()
    # Ids must be unique across every topic, so read the other topics' ids too
    if argv:
        for f in OUT.glob("*.js"):
            if f.stem in argv:
                continue
            txt = f.read_text()
            seen.update(re.findall(r'"id":"([^"]+)","title"', txt))
    all_errors = []
    for k in keys:
        if k not in TOPIC_NAMES:
            all_errors.append(f"{k}: not in TOPICS")
            continue
        data, errors = build_topic(k, h, seen)
        if errors:
            all_errors += errors
            continue
        write_topic(data)
        counts = {d: sum(p["difficulty"] == d for p in data["problems"]) for d in DIFFS}
        tests = sum(len(p["tests"]) for p in data["problems"])
        print(f"{k:18} {len(data['problems']):3} problems ({counts['Easy']} easy, {counts['Medium']} medium, {counts['Hard']} hard), "
              f"{tests} hidden tests, {len(data['lesson']['visuals'])} visual(s)")
    if all_errors:
        print("\nPROBLEMS FOUND:")
        for e in all_errors:
            print("  " + e)
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
