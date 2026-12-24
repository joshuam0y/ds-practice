"""Helpers for writing lessons and problems in lc_src/topics/*.py. See tools/lc_build.py for the full format.

Visualizer frames: a lesson's trace function returns a list of frame(...) values. The site steps through them
with Prev / Next and also builds a trace table from each frame's vars.
"""
import random


def frame(note, *panels, line=None, vars=None):
    """One step of a visualizer. note: what happens in this step (plain words). line: 1-based line of the
    visual's code to highlight. vars: variable values for the trace table, like {"left": 0, "right": 5}."""
    return {"note": note, "line": line, "vars": dict(vars or {}), "panels": list(panels)}


def array(values, label="", pointers=None, highlight=None, window=None, done=None):
    """An array. pointers: {"L": 0, "R": 4} draws named arrows under those indexes. highlight: indexes to color.
    window: [lo, hi] inclusive range to shade (sliding window, binary search range). done: indexes to dim."""
    return {"kind": "array", "label": label, "values": list(values), "pointers": dict(pointers or {}),
            "highlight": list(highlight or []), "window": list(window) if window else None, "done": list(done or [])}


def stack(values, label="stack"):
    """A stack, bottom first. The last value is the top."""
    return {"kind": "stack", "label": label, "values": list(values)}


def queue(values, label="queue"):
    """A queue, front first."""
    return {"kind": "queue", "label": label, "values": list(values)}


def hashmap(entries, label="map", highlight=None):
    """A dict or set. Pass a dict, or a list/set for a set. highlight: keys to color."""
    if not isinstance(entries, dict):
        entries = {k: None for k in entries}
    return {"kind": "map", "label": label, "entries": [[k, v] for k, v in entries.items()],
            "highlight": list(highlight or [])}


def grid(rows, label="", highlight=None, current=None, row_labels=None, col_labels=None):
    """A 2-D table (DP table, matrix, island map). highlight: [[r, c], ...]. current: [r, c]."""
    return {"kind": "grid", "label": label, "rows": [list(r) for r in rows], "highlight": [list(x) for x in (highlight or [])],
            "current": list(current) if current else None, "rowLabels": row_labels, "colLabels": col_labels}


def tree(values, label="", highlight=None, current=None, visited=None):
    """A binary tree from a level-order list (None for missing children). highlight/visited/current are node
    values, so give the tree distinct values."""
    return {"kind": "tree", "label": label, "values": list(values), "highlight": list(highlight or []),
            "current": current, "visited": list(visited or [])}


def graph(nodes, edges, label="", directed=False, highlight=None, current=None, visited=None):
    """A graph. nodes: list of labels. edges: [[a, b], ...]. visited/highlight: node labels."""
    return {"kind": "graph", "label": label, "nodes": list(nodes), "edges": [list(e) for e in edges], "directed": directed,
            "highlight": list(highlight or []), "current": current, "visited": list(visited or [])}


def text(value, label=""):
    """A plain text box (for a call stack line, a string being built, an answer so far)."""
    return {"kind": "text", "label": label, "value": str(value)}


# ---------- Random input helpers for test generators ----------

def ints(rng, n, lo=-100, hi=100):
    return [rng.randint(lo, hi) for _ in range(n)]


def distinct_ints(rng, n, lo=-1000, hi=1000):
    return rng.sample(range(lo, hi + 1), n)


def word(rng, n, alphabet="abcdefghijklmnopqrstuvwxyz"):
    return "".join(rng.choice(alphabet) for _ in range(n))


def random_tree(rng, n, lo=-100, hi=100, distinct=False, bst=False):
    """Level-order list for a random binary tree with n nodes. bst=True makes a valid BST with distinct values."""
    if n == 0:
        return []
    if bst:
        vals = sorted(rng.sample(range(lo, hi + 1), n))

        def build(a, b):
            if a > b:
                return None
            m = rng.randint(a, b)
            return [vals[m], build(a, m - 1), build(m + 1, b)]
        root = build(0, n - 1)
    else:
        vals = rng.sample(range(lo, hi + 1), n) if distinct else [rng.randint(lo, hi) for _ in range(n)]
        root = [vals[0], None, None]
        nodes = [root]
        for v in vals[1:]:
            while True:
                parent = rng.choice(nodes)
                side = rng.randint(1, 2)
                if parent[side] is None:
                    parent[side] = [v, None, None]
                    nodes.append(parent[side])
                    break
    out, q = [], [root]
    while q:
        node = q.pop(0)
        if node is None:
            out.append(None)
            continue
        out.append(node[0])
        q.append(node[1])
        q.append(node[2])
    while out and out[-1] is None:
        out.pop()
    return out


Random = random.Random
