'use strict'
// Judge for the coding problems: runs Python 3 answers in the browser through Pyodide, one test at a time,
// in a background worker so an endless loop can be stopped without freezing the page.
// tools/lc_build.py and verify.py read LC_HARNESS out of this file and run it in CPython, so the browser and
// the checks grade answers exactly the same way.

const LC_PYODIDE_VERSION = '0.27.2'
const LC_TEST_LIMIT_MS = 10000

const LC_HARNESS = String.raw`
import copy
import io
import json
import math
import sys
import time
import traceback
import contextlib

sys.setrecursionlimit(10000)

# Names every answer can use without importing, the way the LeetCode Python 3 editor provides them.
PRELUDE = '''
from typing import *
import collections, heapq, math, bisect, functools, itertools, random, re, string, operator
from collections import defaultdict, Counter, deque, OrderedDict
from heapq import heappush, heappop, heapify, heappushpop, heapreplace, nlargest, nsmallest
from functools import lru_cache, cache, reduce, cmp_to_key
from itertools import accumulate, combinations, permutations, product, chain, groupby, zip_longest
from bisect import bisect_left, bisect_right, insort
from math import inf, gcd, sqrt, ceil, floor, comb, factorial, isqrt, log2


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        return f"ListNode({self.val})"


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return f"TreeNode({self.val})"


class Node:
    # Graph node (val, neighbors) and linked list node with a random pointer (val, next, random)
    def __init__(self, val=0, neighbors=None, next=None, random=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []
        self.next = next
        self.random = random

    def __repr__(self):
        return f"Node({self.val})"


def build_list(values):
    dummy = ListNode()
    tail = dummy
    for v in values:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def list_values(head, limit=100000):
    out = []
    while head is not None:
        out.append(head.val)
        head = head.next
        if len(out) > limit:
            raise ValueError("The returned linked list never ends (it has a cycle).")
    return out


def build_tree(values):
    if not values or values[0] is None:
        return None
    root = TreeNode(values[0])
    queue = collections.deque([root])
    i = 1
    while queue and i < len(values):
        node = queue.popleft()
        if i < len(values) and values[i] is not None:
            node.left = TreeNode(values[i])
            queue.append(node.left)
        i += 1
        if i < len(values) and values[i] is not None:
            node.right = TreeNode(values[i])
            queue.append(node.right)
        i += 1
    return root


def tree_values(root, limit=100000):
    out = []
    queue = collections.deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
            continue
        out.append(node.val)
        if len(out) > limit:
            raise ValueError("The returned tree is too large or has a loop.")
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def find_tree_node(root, val):
    stack = [root]
    while stack:
        node = stack.pop()
        if node is None:
            continue
        if node.val == val:
            return node
        stack.append(node.left)
        stack.append(node.right)
    return None


def build_graph(adj):
    # adj[i] lists the neighbors of node i + 1 (nodes are numbered from 1)
    if not adj:
        return None
    nodes = [Node(i + 1) for i in range(len(adj))]
    for i, nbrs in enumerate(adj):
        nodes[i].neighbors = [nodes[j - 1] for j in nbrs]
    return nodes[0]


def graph_values(start):
    if start is None:
        return []
    seen = {start.val: start}
    queue = collections.deque([start])
    while queue:
        node = queue.popleft()
        for nb in node.neighbors:
            if nb.val not in seen:
                seen[nb.val] = nb
                queue.append(nb)
    return [[nb.val for nb in seen[v].neighbors] for v in sorted(seen)]
'''

BASE = {}
exec(PRELUDE, BASE)


def _short(e):
    text = str(e)
    return f"{type(e).__name__}: {text}" if text else type(e).__name__


def _bare(t):
    t = (t or "").replace(" ", "")
    while t.startswith("Optional[") and t.endswith("]"):
        t = t[len("Optional["):-1]
    return t


def to_arg(value, t):
    t = _bare(t)
    if t == "ListNode":
        return BASE["build_list"](value)
    if t == "TreeNode":
        return BASE["build_tree"](value)
    if t == "Node":
        return BASE["build_graph"](value)
    if t in ("List[ListNode]", "List[Optional[ListNode]]"):
        return [BASE["build_list"](v) for v in value]
    return copy.deepcopy(value)


def plain(value):
    # Turns an answer into JSON-friendly data: tuples become lists, nodes become lists
    if isinstance(value, bool) or value is None or isinstance(value, (int, str)):
        return value
    if isinstance(value, float):
        return value
    if isinstance(value, (list, tuple)):
        return [plain(v) for v in value]
    if isinstance(value, dict):
        return {str(k): plain(v) for k, v in value.items()}
    if isinstance(value, (set, frozenset)):
        return sorted((plain(v) for v in value), key=repr)
    name = type(value).__name__
    if name == "ListNode" or (hasattr(value, "next") and hasattr(value, "val") and not hasattr(value, "left")):
        return BASE["list_values"](value)
    if name == "TreeNode" or (hasattr(value, "left") and hasattr(value, "right")):
        return BASE["tree_values"](value)
    if hasattr(value, "neighbors"):
        return BASE["graph_values"](value)
    raise TypeError(f"Your function returned a {name}, which the judge can't compare. Return a list, number, string or bool.")


def from_result(value, t):
    t = _bare(t)
    if value is None and t in ("ListNode", "TreeNode", "Node"):
        return [] if t != "TreeNode" else []
    if t == "float" and isinstance(value, int) and not isinstance(value, bool):
        return float(value)
    return plain(value)


def show(value):
    # Python-style text for a value (True, None, 'text')
    return repr(value)


def _sort_key(v):
    return json.dumps(v, sort_keys=True)


def _canon(v, how):
    if how == "unordered" and isinstance(v, list):
        return sorted(v, key=_sort_key)
    if how == "unordered_nested" and isinstance(v, list):
        return sorted((sorted(x, key=_sort_key) if isinstance(x, list) else x for x in v), key=_sort_key)
    return v


def same(a, b, tol=1e-9):
    if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
        return type(a) is type(b) and a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if isinstance(a, float) or isinstance(b, float):
            return math.isclose(a, b, rel_tol=tol, abs_tol=tol)
        return a == b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k], tol) for k in a)
    return a == b


def _find_callable(ns, p):
    if p.get("design"):
        cls = p["design"]
        if cls not in ns:
            raise NameError(f"Define a class named {cls}.")
        return ns[cls]
    fn = p["fn"]
    if "Solution" in ns and isinstance(ns["Solution"], type) and hasattr(ns["Solution"], fn):
        return getattr(ns["Solution"](), fn)
    if fn in ns and callable(ns[fn]):
        return ns[fn]
    raise NameError(f"Define the method {fn} inside class Solution (or a function named {fn}).")


def _call(target, p, args, helpers):
    if p.get("design"):
        ops, params = args
        obj = target(*params[0])
        out = [None]
        for op, a in zip(ops[1:], params[1:]):
            out.append(plain(getattr(obj, op)(*a)))
        return out
    if p.get("adapter"):
        return plain(helpers["call"](target, *copy.deepcopy(args)))
    types = [t for _, t in p["params"]]
    real = [to_arg(v, t) for v, t in zip(args, types)]
    result = target(*real)
    if p.get("inplace") is not None:
        i = p["inplace"]
        return from_result(real[i], types[i])
    return from_result(result, p.get("ret"))


def _helpers(p):
    h = dict(BASE)
    for key in ("adapter", "checker"):
        if p.get(key):
            exec(p[key], h)
    return h


def compare(p, args, got, expected, helpers=None):
    how = p.get("compare", "exact")
    if how == "checker":
        helpers = helpers or _helpers(p)
        verdict = helpers["check"](copy.deepcopy(args), copy.deepcopy(got), copy.deepcopy(expected))
        if verdict is True:
            return True, ""
        return False, verdict if isinstance(verdict, str) else ""
    tol = 1e-5 if how == "float" else 1e-9
    return same(_canon(got, how), _canon(expected, how), tol), ""


def judge(code, problem_json, args_json, expected_json):
    """Runs one test. expected_json is 'null' with no expectation (custom input). Returns JSON text."""
    p = json.loads(problem_json)
    args = json.loads(args_json)
    expected = json.loads(expected_json) if expected_json is not None else None
    printed = io.StringIO()
    out = {"ok": False, "pass": False, "got": None, "gotText": "", "stdout": "", "error": None, "ms": 0, "why": ""}
    ns = dict(BASE)
    ns["__name__"] = "__main__"
    start = time.perf_counter()
    try:
        helpers = _helpers(p)
        with contextlib.redirect_stdout(printed):
            exec(compile(code, "solution.py", "exec"), ns)
            target = _find_callable(ns, p)
            got = _call(target, p, args, helpers)
        json.dumps(got)
        out["ok"] = True
        out["got"] = got
        out["gotText"] = show(got)
        if expected is not None:
            ok, why = compare(p, args, got, expected, helpers)
            out["pass"] = ok
            out["why"] = why
    except BaseException as e:
        out["error"] = _short(e)
        tb = traceback.extract_tb(e.__traceback__)
        lines = [f.lineno for f in tb if f.filename == "solution.py"]
        if isinstance(e, SyntaxError):
            out["line"] = e.lineno
        elif lines:
            out["line"] = lines[-1]
    out["ms"] = round((time.perf_counter() - start) * 1000, 1)
    out["stdout"] = printed.getvalue()[:5000]
    return json.dumps(out)
`

const LCJudge = (() => {
  const WORKER_SOURCE = `
    importScripts('https://cdn.jsdelivr.net/pyodide/v${LC_PYODIDE_VERSION}/full/pyodide.js')
    const ready = loadPyodide().then((py) => { postMessage({ type: 'ready' }); return py })
      .catch((e) => { postMessage({ type: 'failed', error: String(e) }); throw e })
    let judge = null
    onmessage = async (event) => {
      const { id, harness, code, problem, args, expected } = event.data
      try {
        const py = await ready
        if (!judge) { py.runPython(harness); judge = py.globals.get('judge') }
        const out = judge(code, problem, args, expected)
        postMessage({ type: 'result', id, result: JSON.parse(out) })
      } catch (e) {
        postMessage({ type: 'result', id, error: String(e) })
      }
    }`

  let worker = null
  let workerReady = null
  const pending = new Map()
  let nextId = 1
  let state = 'idle'
  const listeners = new Set()
  const setState = (s) => { state = s; listeners.forEach((f) => f(s)) }

  function start() {
    const url = URL.createObjectURL(new Blob([WORKER_SOURCE], { type: 'text/javascript' }))
    worker = new Worker(url)
    setState('loading')
    workerReady = new Promise((resolve, reject) => {
      worker.addEventListener('message', (event) => {
        const msg = event.data
        if (msg.type === 'ready') { setState('ready'); resolve() }
        else if (msg.type === 'failed') { setState('failed'); reject(new Error(`Python could not load: ${msg.error}`)) }
        else if (msg.type === 'result') {
          const job = pending.get(msg.id)
          if (!job) return
          pending.delete(msg.id)
          clearTimeout(job.timer)
          if (msg.error) job.reject(new Error(msg.error))
          else job.resolve(msg.result)
        }
      })
      worker.addEventListener('error', (e) => { setState('failed'); reject(new Error(`Python could not load: ${e.message || 'network error'}`)) })
    })
    workerReady.catch(() => {})
  }

  function warm() {
    if (!worker) start()
    return workerReady
  }

  // The problem without its tests, as JSON, which is all the harness needs
  const slim = (p) => JSON.stringify({ fn: p.fn, params: p.params, ret: p.ret, design: p.design, adapter: p.adapter,
    checker: p.checker, compare: p.compare, inplace: p.inplace })

  // Runs one test. expected undefined means custom input: no grading. Resolves with the harness result,
  // or {tle: true} if the code ran past the time limit.
  async function runOne(problem, code, args, expected) {
    warm()
    await workerReady
    const id = nextId++
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        pending.delete(id)
        worker.terminate()
        worker = null
        setState('idle')
        resolve({ tle: true, ok: false, pass: false, error: `Time Limit Exceeded: this test ran longer than ${LC_TEST_LIMIT_MS / 1000} seconds.` })
      }, LC_TEST_LIMIT_MS)
      pending.set(id, { resolve, reject, timer })
      worker.postMessage({ id, harness: LC_HARNESS, code, problem: slim(problem), args: JSON.stringify(args),
        expected: expected === undefined ? null : JSON.stringify(expected) })
    })
  }

  return { warm, runOne, state: () => state, onState: (f) => listeners.add(f) }
})()
