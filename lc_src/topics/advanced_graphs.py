"""Patterns: Advanced Graphs (Dijkstra, Bellman-Ford, MST, union-find, Hierholzer, topological order)."""
import heapq
from lc_helpers import frame, array, hashmap, graph, text

# ---------- Visualizer traces ----------

DIJKSTRA_CODE = """def dijkstra(graph, src):
    dist = {src: 0}                          # best known cost to each node
    heap = [(0, src)]                        # (cost so far, node), smallest first
    while heap:
        d, node = heapq.heappop(heap)        # cheapest unfinished node
        if d > dist.get(node, inf):
            continue                         # stale entry: a better one came first
        for nb, w in graph[node]:
            nd = d + w                       # cost to reach nb through node
            if nd < dist.get(nb, inf):
                dist[nb] = nd                # found a cheaper route
                heapq.heappush(heap, (nd, nb))
    return dist"""


def trace_dijkstra():
    nodes = ["A", "B", "C", "D", "E"]
    wedges = [("A", "B", 4), ("A", "C", 1), ("C", "B", 2), ("B", "D", 1), ("C", "D", 5), ("D", "E", 3)]
    edges = [[a, b] for a, b, _ in wedges]
    g = {x: [] for x in nodes}
    for a, b, w in wedges:
        g[a].append((b, w))
    weights = text(", ".join(f"{a}->{b}: {w}" for a, b, w in wedges), "edge costs")
    dist = {"A": 0}
    heap = [(0, "A")]
    done = []
    show = lambda h: [f"({d},{n})" for d, n in sorted(h)]
    frames = [frame("Directed graph with costs on the edges. Start at A with cost 0; every other node is unknown (infinity).",
                    graph(nodes, edges, "graph", directed=True), weights, hashmap(dict(dist), "dist"), array(show(heap), "heap (sorted view)"),
                    line=3, vars={"pop": "-", "dist": str(dist)})]
    while heap:
        d, node = heapq.heappop(heap)
        if d > dist.get(node, float("inf")):
            frames.append(frame(f"Pop ({d},{node}), but dist[{node}] is already {dist[node]}. This entry is out of date, skip it.",
                                graph(nodes, edges, "graph", directed=True, visited=done, current=node), weights,
                                hashmap(dict(dist), "dist"), array(show(heap), "heap (sorted view)"), line=7,
                                vars={"pop": f"({d},{node})", "dist": str(dist)}))
            continue
        done.append(node)
        changed = []
        for nb, w in g[node]:
            nd = d + w
            if nd < dist.get(nb, float("inf")):
                dist[nb] = nd
                heapq.heappush(heap, (nd, nb))
                changed.append(f"{nb} = {d} + {w} = {nd}")
        note = f"Pop ({d},{node}): the cheapest node left, so {d} is final for {node}. "
        note += ("Improve " + "; ".join(changed) + ", and push them.") if changed else "No neighbor gets cheaper."
        frames.append(frame(note, graph(nodes, edges, "graph", directed=True, visited=done, current=node), weights,
                            hashmap(dict(dist), "dist", highlight=[c.split(" ")[0] for c in changed]), array(show(heap), "heap (sorted view)"),
                            line=12 if changed else 8, vars={"pop": f"({d},{node})", "dist": str(dist)}))
    frames.append(frame(f"Heap empty. Final cheapest costs from A: {dist}. Notice B costs 3 through C, not 4 directly: BFS by edge count would get this wrong.",
                        graph(nodes, edges, "graph", directed=True, visited=done), weights, hashmap(dict(dist), "dist"),
                        array([], "heap (sorted view)"), line=13, vars={"pop": "-", "dist": str(dist)}))
    return frames


UF_CODE = """def find(x):
    if parent[x] != x:
        parent[x] = find(parent[x])   # path compression
    return parent[x]

def union(a, b):
    ra, rb = find(a), find(b)
    if ra == rb:
        return False                  # already in the same group
    if rank[ra] < rank[rb]:
        ra, rb = rb, ra               # make ra the taller tree
    parent[rb] = ra                   # hang the shorter tree under it
    if rank[ra] == rank[rb]:
        rank[ra] += 1
    return True"""


def trace_union_find():
    n = 6
    parent = list(range(n))
    rank = [0] * n

    def find(x):
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]

    frames = [frame("Six items, each in its own group. parent[x] == x means x is a root (the name of its group). rank is a rough height.",
                    array(parent, "parent"), array(rank, "rank"), line=1, vars={"a": "-", "b": "-", "groups": n})]
    groups = n
    for a, b in [(0, 1), (2, 3), (1, 3), (4, 5), (0, 3), (5, 2)]:
        before = parent[:]
        ra, rb = find(a), find(b)
        compressed = [i for i in range(n) if before[i] != parent[i]]
        if ra == rb:
            frames.append(frame(f"union({a}, {b}): both roots are {ra}, so they are already connected. Nothing to merge (this is how you detect a cycle)."
                                + (f" find() also flattened {compressed} to point straight at the root." if compressed else ""),
                                array(parent, "parent", highlight=[a, b]), array(rank, "rank"), line=9,
                                vars={"a": a, "b": b, "groups": groups}))
            continue
        if rank[ra] < rank[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        grew = rank[ra] == rank[rb]
        if grew:
            rank[ra] += 1
        groups -= 1
        frames.append(frame(f"union({a}, {b}): roots {ra} and {rb} differ. Hang root {rb} under root {ra}"
                            + (" (equal ranks, so rank of the new root goes up)." if grew else " (the shorter tree goes under the taller one).")
                            + (f" Path compression also re-pointed {compressed}." if compressed else ""),
                            array(parent, "parent", highlight=[rb]), array(rank, "rank", highlight=[ra] if grew else []),
                            line=12, vars={"a": a, "b": b, "groups": groups}))
    frames.append(frame(f"{groups} group{'s' if groups != 1 else ''} remain{'' if groups != 1 else 's'}. Each find walks only a couple of links thanks to rank and compression, which is close to O(1).",
                        array(parent, "parent"), array(rank, "rank"), line=15, vars={"a": "-", "b": "-", "groups": groups}))
    return frames


LESSON = dict(
    title="Advanced Graphs",
    summary="When edges have different costs, plain BFS no longer finds the cheapest route. This topic covers Dijkstra's algorithm, Bellman-Ford with a step limit, minimum spanning trees, union-find, and a few classic graph puzzles.",
    signals=[
        "Edges have **weights** (time, price, distance) and you want the **cheapest / fastest** route: Dijkstra.",
        "Cheapest route but with a limit on the **number of edges** (stops, hops): Bellman-Ford style rounds.",
        "**Connect everything** for the lowest total cost: minimum spanning tree (Prim or Kruskal).",
        "Repeatedly asking \"are these two already in the same group?\" while merging groups: union-find.",
        "Minimize the **largest** value on a path (bottleneck), like the highest water level you must cross: Dijkstra with max instead of sum.",
        "Use **every edge exactly once** (an itinerary from tickets): Eulerian path, Hierholzer's algorithm.",
    ],
    idea="""**Why BFS is not enough.** BFS finds the route with the fewest *edges*. If one edge costs 10 and a two-edge detour costs 1 + 1, BFS picks the expensive one. With weights you need to always expand the **cheapest known** node next.

**Dijkstra's algorithm** does exactly that with a *min-heap* (a priority queue that always hands you the smallest item; Python's `heapq`). Push `(cost, node)`. Pop the cheapest. The first time a node is popped, its cost is final, because every other route would start from something at least as expensive and edge costs are never negative. Then try to improve its neighbors and push them. Old, worse entries stay in the heap; just skip them when popped (a *stale* entry).

**Bellman-Ford** relaxes (tries to improve) every edge in rounds. After round `i`, you have the cheapest cost using at most `i` edges. That is perfect for "at most k stops". Copy the cost array each round so one round can't chain several edges.

**Minimum spanning tree (MST).** Connect all nodes with the smallest total edge cost and no loops. *Prim's*: grow one tree, always adding the cheapest edge that reaches a new node (a heap again, or an O(n^2) scan on dense graphs). *Kruskal's*: sort all edges by cost and add each one unless it would make a loop, which union-find tells you instantly.

**Union-find** (also called disjoint set union, DSU) keeps groups. `find(x)` returns the group's root; `union(a, b)` merges two groups. Two tricks make it nearly O(1): *path compression* (point nodes straight at the root after a find) and *union by rank* (hang the shorter tree under the taller one).""",
    template="""import heapq
from collections import defaultdict

def dijkstra(n, edges, src):
    graph = defaultdict(list)
    for u, v, w in edges:
        graph[u].append((v, w))            # directed edge u -> v with cost w
    dist = {}                              # final costs
    heap = [(0, src)]                      # (cost so far, node)
    while heap:
        d, node = heapq.heappop(heap)      # cheapest node not finalized
        if node in dist:
            continue                       # already finalized with a smaller cost
        dist[node] = d                     # first pop = cheapest possible
        for nb, w in graph[node]:
            if nb not in dist:
                heapq.heappush(heap, (d + w, nb))
    return dist                            # nodes missing from dist are unreachable


class DSU:
    def __init__(self, n):
        self.parent = list(range(n))       # everyone is their own root
        self.rank = [0] * n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # path compression (halving)
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False                   # already together: this edge would make a cycle
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra               # shorter tree goes under the taller one
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True""",
    example=dict(
        title="Cheapest costs with Dijkstra",
        problem="Edges A->B 4, A->C 1, C->B 2, B->D 1, C->D 5, D->E 3. Find the cheapest cost from A to every node.",
        walkthrough="""1. Heap `[(0,A)]`. Pop A, final cost 0. Push B at 4 and C at 1.
2. Pop `(1,C)`: the cheapest, so C = 1 is final. Through C, B costs 1 + 2 = 3 (better than 4) and D costs 1 + 5 = 6. Push both.
3. Pop `(3,B)`. B = 3 is final. Through B, D costs 3 + 1 = 4 (better than 6). Push `(4,D)`.
4. Pop `(4,B)` (pushed back in step 1): stale, B is already 3. Skip.
5. Pop `(4,D)`. Final. E costs 4 + 3 = 7.
6. Pop `(6,D)`: stale. Pop `(7,E)`: final.
7. Result A 0, C 1, B 3, D 4, E 7. BFS would have said B is 1 edge away and missed the cheaper route.""",
        visual=0,
    ),
    visuals=[
        dict(title="Dijkstra with a min-heap", code=DIJKSTRA_CODE, trace=trace_dijkstra),
        dict(title="Union-find with path compression and union by rank", code=UF_CODE, trace=trace_union_find),
    ],
    complexity="""- **Dijkstra with a heap:** O(E log E) time (each edge can push one heap entry, each push or pop is O(log size)), O(V + E) space.
- **Bellman-Ford with k rounds:** O(k x E) time, O(V) space.
- **Prim on a dense graph (all pairs of points):** O(V^2) with a simple array scan, or O(E log E) with a heap.
- **Kruskal:** O(E log E) for the sort, plus nearly O(1) per union-find operation.
- **Union-find with both tricks:** each operation is O(a(n)), where a is the inverse Ackermann function, which is at most 4 for any realistic n. Say \"effectively constant\".""",
    interview="""1. Say why BFS fails: "Edges have different weights, so fewest edges is not cheapest. I'll use Dijkstra."
2. Name the data structure: "A min-heap of (cost, node). The first time I pop a node its cost is final, because all weights are non-negative."
3. Mention stale entries: "I don't decrease keys; I push a new entry and skip outdated ones when popped."
4. Complexity: "O(E log E)."

If there is a limit on the number of edges, say Dijkstra's \"final on first pop\" no longer holds, and use Bellman-Ford rounds instead.""",
    mistakes=[
        "Using BFS (fewest edges) when edges have different costs.",
        "Pushing `(node, cost)` instead of `(cost, node)`: heapq orders tuples by the first item, so the heap sorts by node name.",
        "Not skipping stale heap entries, which redoes work and can give wrong answers if you also finalize on push.",
        "Using Dijkstra with negative edge weights. It assumes costs only go up along a path.",
        "In Bellman-Ford with k stops, updating the same array you are reading from, so one round chains several flights.",
        "Union-find without path compression or rank, which can degrade to O(n) per find on a long chain.",
        "Comparing raw labels instead of roots: check `find(a) == find(b)`, not `parent[a] == parent[b]`.",
    ],
    quiz=[
        dict(q="Edges have different positive costs and you want the cheapest route from one node. Which algorithm?",
             options=["BFS", "Dijkstra", "DFS", "Topological sort"], answer=1,
             explain="BFS minimizes the number of edges, not the total cost. Dijkstra always expands the cheapest known node using a min-heap."),
        dict(q="What should each heap entry look like in Python's heapq for Dijkstra?",
             options=["(node, cost)", "(cost, node)", "[node]", "{node: cost}"], answer=1,
             explain="heapq compares tuples item by item, so the cost must come first for the smallest cost to come out first."),
        dict(q="Why does Kruskal's algorithm use union-find?",
             options=["To sort the edges", "To check quickly whether an edge would create a cycle", "To find the shortest path", "To count edges"], answer=1,
             explain="An edge makes a cycle exactly when its two ends are already in the same group, which is one find() comparison."),
        dict(q="Cheapest flight with **at most k stops**. Why is plain Dijkstra risky?",
             options=["Prices can be negative", "The cheapest route to a city might use too many stops, and Dijkstra would discard a pricier route that has fewer stops",
                      "Heaps can't store tuples", "Dijkstra only works on trees"], answer=1,
             explain="Dijkstra keeps one best cost per node. With a stop limit, a more expensive but shorter route can still be the only legal one. Bellman-Ford rounds track cost by number of edges."),
    ],
    order=["ag-count-regions", "ag-signal-delay", "ag-cable-cost", "ag-budget-flights", "ag-gene-steps",
           "ag-rising-water", "ag-trip-order", "ag-alien-order"],
)


# ---------- Generators ----------

def _gen_matrix(r):
    n = r.randint(1, 10)
    p = r.choice([0.1, 0.25, 0.4])
    m = [[0] * n for _ in range(n)]
    for i in range(n):
        m[i][i] = 1
        for j in range(i + 1, n):
            if r.random() < p:
                m[i][j] = m[j][i] = 1
    return [m]


def _gen_delay(r):
    n = r.randint(1, 8)
    times = []
    for u in range(1, n + 1):
        for v in range(1, n + 1):
            if u != v and r.random() < 0.3:
                times.append([u, v, r.randint(0, 10)])
    r.shuffle(times)
    return [times, n, r.randint(1, n)]


def _gen_flights(r):
    n = r.randint(2, 6)
    fl = [[u, v, r.randint(1, 20)] for u in range(n) for v in range(n) if u != v and r.random() < 0.4]
    src, dst = r.sample(range(n), 2)
    return [n, fl, src, dst, r.randint(0, n - 1)]


def _gen_points(r):
    n = r.randint(1, 12)
    pts = r.sample([(x, y) for x in range(-8, 9) for y in range(-8, 9)], n)
    return [[list(p) for p in pts]]


def _gen_water(r):
    n = r.randint(1, 5)
    vals = list(range(n * n))
    r.shuffle(vals)
    return [[vals[i * n:(i + 1) * n] for i in range(n)]]


def _gen_trip(r):
    ports = r.sample(["ATL", "BOS", "DEN", "LAX", "MIA", "ORD", "SEA"], r.randint(2, 5))
    start = ports[0]
    cur, tickets = start, []
    for _ in range(r.randint(1, 8)):
        nxt = r.choice([p for p in ports if p != cur])
        tickets.append([cur, nxt])
        cur = nxt
    r.shuffle(tickets)
    return [tickets, start]


def _gen_alien(r):
    letters = r.sample("abcdef", r.randint(2, 5))
    rank = {c: i for i, c in enumerate(letters)}
    words = sorted({"".join(r.choice(letters) for _ in range(r.randint(1, 4))) for _ in range(r.randint(1, 7))},
                   key=lambda w: [rank[c] for c in w])
    roll = r.random()
    if roll < 0.15 and len(words) >= 2:
        i = r.randrange(len(words) - 1)
        words[i], words[i + 1] = words[i + 1], words[i]
    elif roll < 0.25:
        w = words[0]
        words = [w + r.choice(letters), w] + words[1:]
    return [words]


def _gen_gene(r):
    def mutate(s):
        i = r.randrange(8)
        return s[:i] + r.choice([c for c in "ACGT" if c != s[i]]) + s[i + 1:]
    start = "".join(r.choice("ACGT") for _ in range(8))
    path, cur = [], start
    for _ in range(r.randint(1, 5)):
        cur = mutate(cur)
        path.append(cur)
    bank = set(path)
    for _ in range(r.randint(0, 6)):
        bank.add(mutate(r.choice(path)))
    bank.discard(start)
    if r.random() < 0.2 and len(path) > 1:
        bank.discard(path[len(path) // 2])
    end = path[-1] if r.random() < 0.85 else mutate(path[-1])
    if end == start:
        end = mutate(start)
    bank = sorted(bank)
    r.shuffle(bank)
    return [start, end, bank]


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="ag-count-regions",
        title="Count Linked Branch Offices",
        difficulty="Medium",
        tags=["Union Find", "Graph", "DFS"],
        statement="""A bank has `n` branch offices. `linked[i][j] == 1` means branches `i` and `j` share a direct network link, and `0` means they do not. The matrix is symmetric and every `linked[i][i]` is `1`. Links pass along: if A is linked to B and B to C, then A, B and C form one *region*.

Return the number of regions.""",
        fn="count_regions",
        params=[("linked", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[1, 0, 1], [0, 1, 0], [1, 0, 1]]], explain="Branches 0 and 2 form one region, branch 1 is alone."),
            dict(args=[[[1, 0, 0, 1], [0, 1, 1, 0], [0, 1, 1, 0], [1, 0, 0, 1]]], explain="{0, 3} and {1, 2}."),
            dict(args=[[[1]]], explain="One branch, one region."),
        ],
        constraints=["1 <= n <= 200", "linked[i][j] is 0 or 1", "linked[i][i] == 1 and linked[i][j] == linked[j][i]"],
        hints=[
            "The matrix is just another way to write the edges of a graph. You are counting connected groups.",
            "Union-find: start with n groups and merge the two ends of every link.",
            "Every successful union (two different roots) reduces the number of groups by exactly 1.",
        ],
        solution="""class Solution:
    def count_regions(self, linked: List[List[int]]) -> int:
        n = len(linked)
        parent = list(range(n))
        rank = [0] * n

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        groups = n
        for i in range(n):
            for j in range(i + 1, n):
                if linked[i][j] == 1:
                    ri, rj = find(i), find(j)
                    if ri == rj:
                        continue
                    if rank[ri] < rank[rj]:
                        ri, rj = rj, ri
                    parent[rj] = ri
                    if rank[ri] == rank[rj]:
                        rank[ri] += 1
                    groups -= 1
        return groups
""",
        walkthrough=[
            ["parent = list(range(n)); rank = [0] * n", "Each branch starts as the root of its own one-branch group."],
            ["def find(x):", "Walk up to the root, which names the group."],
            ["parent[x] = parent[parent[x]]", "Path compression (halving): skip a level while walking, so trees stay flat."],
            ["groups = n", "Before any links there are n regions."],
            ["for j in range(i + 1, n):", "The matrix is symmetric, so the upper triangle has every link once. Skip the diagonal."],
            ["ri, rj = find(i), find(j); if ri == rj: continue", "Already in the same region through some other links."],
            ["if rank[ri] < rank[rj]: ri, rj = rj, ri", "Union by rank: make ri the taller tree."],
            ["parent[rj] = ri", "Hang the shorter tree under the taller one, merging the regions."],
            ["if rank[ri] == rank[rj]: rank[ri] += 1", "Only equal heights make the merged tree taller."],
            ["groups -= 1", "Two regions became one."],
        ],
        approach="Union-find over all links in the upper triangle. Start with n groups and subtract one for every link that joins two different roots.",
        complexity=["O(n^2 x a(n))", "O(n)"],
        tests=[
            dict(args=[[[1, 0], [0, 1]]], note="two isolated branches"),
            dict(args=[[[1, 1], [1, 1]]], note="two linked branches"),
            dict(args=[[[1, 1, 1], [1, 1, 1], [1, 1, 1]]], note="everyone linked"),
            dict(args=[[[1, 0, 0], [0, 1, 0], [0, 0, 1]]], note="no links: n regions"),
            dict(args=[[[1, 1, 0, 0], [1, 1, 1, 0], [0, 1, 1, 1], [0, 0, 1, 1]]], note="chain through links"),
            dict(args=[[[1, 0, 0, 0, 1], [0, 1, 0, 0, 0], [0, 0, 1, 1, 0], [0, 0, 1, 1, 0], [1, 0, 0, 0, 1]]], note="first and last linked"),
            dict(args=[[[1, 0, 1, 0], [0, 1, 0, 1], [1, 0, 1, 0], [0, 1, 0, 1]]], note="alternating pattern"),
            dict(args=[[[1, 1, 0, 0, 0, 0], [1, 1, 0, 0, 0, 0], [0, 0, 1, 1, 0, 0], [0, 0, 1, 1, 0, 0], [0, 0, 0, 0, 1, 1], [0, 0, 0, 0, 1, 1]]], note="three pairs"),
        ],
        gen=_gen_matrix,
        brute="""class Solution:
    def count_regions(self, linked):
        n = len(linked); seen = set(); count = 0
        for s in range(n):
            if s in seen:
                continue
            count += 1; seen.add(s); st = [s]
            while st:
                u = st.pop()
                for v in range(n):
                    if linked[u][v] and v not in seen:
                        seen.add(v); st.append(v)
        return count
""",
        guided=[
            dict(kind="mcq", q="You union branches 0 and 1, then 1 and 2, then 0 and 2. How many of those unions actually merge two groups?",
                 options=["1", "2", "3", "0"], answer=1,
                 explain="0-1 merges, 1-2 merges. By the time we see 0-2 they share a root, so it changes nothing. That is why we only decrement on a real merge."),
            dict(kind="mcq", q="What does path compression do?",
                 options=["Deletes nodes from the structure", "Makes nodes on the find path point closer to (or directly at) the root",
                          "Sorts the parent list", "Merges two roots"], answer=1,
                 explain="After a find, nodes along the way point near the root, so the next find on them takes one or two steps."),
            dict(kind="fill", q="Finish the merge step.",
                 code="ri, rj = find(i), find(j)\nif ri == rj:\n    continue\nparent[___] = ri\ngroups ___ 1",
                 blanks=["rj", "-="], explain="Hang one root under the other and record that there is one fewer group."),
        ],
        mistake_hints={"wrong": "Only subtract from the group count when the two roots differ. Compare find(i) with find(j), not parent values.",
                       "TLE": "Add path compression to find so chains stay short."},
    ),
    dict(
        id="ag-signal-delay",
        title="How Long Until Every Server Hears the Alert",
        difficulty="Medium",
        tags=["Graph", "Dijkstra", "Heap"],
        statement="""There are `n` servers labeled `1` to `n`. `times[i] = [u, v, w]` means a message sent by server `u` reaches server `v` after `w` milliseconds (one direction only).

Server `k` sends an alert at time 0, and every server forwards it the moment it arrives. Return how long it takes until **all** `n` servers have received it, or `-1` if some server never does.""",
        fn="alert_time",
        params=[("times", "List[List[int]]"), ("n", "int"), ("k", "int")],
        ret="int",
        examples=[
            dict(args=[[[1, 2, 4], [1, 3, 1], [3, 2, 2], [2, 4, 1]], 4, 1], explain="Arrival times: 1 at 0, 3 at 1, 2 at 3 (through 3), 4 at 4. The last arrival is at 4."),
            dict(args=[[[1, 2, 5]], 2, 2], explain="Server 2 has no route to server 1: -1."),
            dict(args=[[], 1, 1], explain="Only the sender itself: 0."),
        ],
        constraints=["1 <= n <= 100", "0 <= len(times) <= 1000", "1 <= u, v, k <= n, u != v", "0 <= w <= 100", "No repeated (u, v) pair"],
        hints=[
            "Each server receives the alert at the cheapest total delay over all routes from k. That is a shortest path with weights.",
            "Weights are not all equal, so use Dijkstra with a min-heap of (time, server).",
            "The answer is the largest of the shortest times, provided every server got one.",
        ],
        solution="""class Solution:
    def alert_time(self, times: List[List[int]], n: int, k: int) -> int:
        graph = defaultdict(list)
        for u, v, w in times:
            graph[u].append((v, w))
        arrived = {}
        heap = [(0, k)]
        while heap:
            t, node = heapq.heappop(heap)
            if node in arrived:
                continue
            arrived[node] = t
            for nb, w in graph[node]:
                if nb not in arrived:
                    heapq.heappush(heap, (t + w, nb))
        return max(arrived.values()) if len(arrived) == n else -1
""",
        walkthrough=[
            ["graph[u].append((v, w))", "Directed weighted adjacency list: from u you can reach v in w ms."],
            ["arrived = {}", "Final arrival time for each server, filled when it is first popped."],
            ["heap = [(0, k)]", "Time first so heapq orders by time. The sender has the alert at time 0."],
            ["t, node = heapq.heappop(heap)", "The earliest pending arrival anywhere."],
            ["if node in arrived: continue", "A faster copy already arrived; this one is stale."],
            ["arrived[node] = t", "Nothing can beat it: every other pending message is at least t, and delays are not negative."],
            ["heapq.heappush(heap, (t + w, nb))", "Forward to each neighbor."],
            ["return max(arrived.values()) if len(arrived) == n else -1", "Everyone is reached when the slowest one is reached. Missing servers mean -1."],
        ],
        approach="Dijkstra from k with a min-heap of (time, server). Each server's first pop gives its earliest arrival. If all n servers are reached, the answer is the largest arrival time.",
        complexity=["O(E log E)", "O(V + E)"],
        tests=[
            dict(args=[[], 2, 1], note="no edges, two servers: -1"),
            dict(args=[[[1, 2, 0]], 2, 1], note="zero delay edge"),
            dict(args=[[[1, 2, 1], [2, 1, 1]], 2, 2], note="start is not server 1"),
            dict(args=[[[1, 2, 10], [1, 3, 1], [3, 2, 1]], 3, 1], note="detour beats the direct edge"),
            dict(args=[[[1, 2, 1], [2, 3, 1], [3, 4, 1], [4, 5, 1]], 5, 1], note="chain"),
            dict(args=[[[1, 2, 1], [2, 3, 1], [3, 4, 1], [4, 5, 1]], 5, 3], note="chain, start in the middle: -1"),
            dict(args=[[[1, 2, 3], [1, 3, 3], [1, 4, 3]], 4, 1], note="star with equal delays"),
            dict(args=[[[2, 1, 5], [3, 1, 1], [2, 3, 2]], 3, 2], note="two routes to the same server"),
        ],
        gen=_gen_delay,
        brute="""class Solution:
    def alert_time(self, times, n, k):
        INF = float("inf")
        d = [INF] * (n + 1); d[k] = 0
        for _ in range(n):
            for u, v, w in times:
                if d[u] + w < d[v]:
                    d[v] = d[u] + w
        m = max(d[1:])
        return m if m < INF else -1
""",
        guided=[
            dict(kind="mcq", q="Server 1 reaches server 2 directly in 10 ms, or through server 3 in 1 + 1 ms. Plain BFS from server 1 says server 2 is reached in one hop. What goes wrong?",
                 options=["Nothing", "BFS counts hops, not milliseconds, so it would use 10 instead of 2", "BFS would loop forever", "BFS can't handle directed edges"],
                 answer=1, explain="BFS is only right when every edge costs the same. Here the costs differ, so we need Dijkstra."),
            dict(kind="mcq", q="You pop `(7, 4)` from the heap but `arrived` already has server 4 at time 5. What do you do?",
                 options=["Overwrite with 7", "Skip it, it is a stale entry", "Push it back", "Return 7"], answer=1,
                 explain="Server 4 was finalized earlier with a smaller time. Older, worse heap entries are simply ignored."),
            dict(kind="fill", q="Finish the Dijkstra loop.",
                 code="t, node = heapq.___(heap)\nif node in arrived:\n    continue\narrived[node] = t\nfor nb, w in graph[node]:\n    if nb not in arrived:\n        heapq.heappush(heap, (___, nb))",
                 blanks=["heappop", "t + w|t+w|w + t"], explain="Pop the earliest arrival, finalize it, and push each neighbor with the time it would arrive."),
        ],
        mistake_hints={"wrong": "Return the MAXIMUM of the shortest times (everyone must hear it), and -1 if fewer than n servers were reached.",
                       "TypeError": "Push (time, node) tuples, time first, so heapq can compare them."},
    ),
    dict(
        id="ag-cable-cost",
        title="Cheapest Way to Wire Every Desk",
        difficulty="Medium",
        tags=["Graph", "Minimum Spanning Tree", "Heap"],
        statement="""An office has desks at integer coordinates `points[i] = [x, y]`. A cable between two desks costs their *Manhattan distance*, `|x1 - x2| + |y1 - y2|`. Cables can be chained, so a desk is connected if there is any path of cables to every other desk.

Return the minimum total cost to connect all desks.""",
        fn="min_wiring_cost",
        params=[("points", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[0, 0], [3, 1], [1, 4], [6, 0]]], explain="Cables 0-1 (cost 4), 1-3 (cost 4) and 0-2 (cost 5) connect all four desks for 13."),
            dict(args=[[[1, 1], [4, 1]]], explain="One cable of length 3."),
            dict(args=[[[5, 5]]], explain="Only one desk, nothing to wire."),
        ],
        constraints=["1 <= len(points) <= 300", "-1000 <= x, y <= 1000", "All points are distinct"],
        hints=[
            "Connecting everything for the least total cost with no wasted loops is a minimum spanning tree.",
            "Prim's algorithm: grow a connected set from desk 0. At each step, add the outside desk that is cheapest to attach.",
            "Keep `best[j]` = cheapest cable from the current set to desk j. After adding a desk, update best for the others. That is O(n^2) with no heap, which suits a graph where every pair has an edge.",
        ],
        solution="""class Solution:
    def min_wiring_cost(self, points: List[List[int]]) -> int:
        n = len(points)
        in_tree = [False] * n
        best = [inf] * n
        best[0] = 0
        total = 0
        for _ in range(n):
            u = -1
            for j in range(n):
                if not in_tree[j] and (u == -1 or best[j] < best[u]):
                    u = j
            in_tree[u] = True
            total += best[u]
            ux, uy = points[u]
            for j in range(n):
                if not in_tree[j]:
                    cost = abs(ux - points[j][0]) + abs(uy - points[j][1])
                    if cost < best[j]:
                        best[j] = cost
        return total
""",
        walkthrough=[
            ["in_tree = [False] * n", "Which desks are already wired into the growing tree."],
            ["best = [inf] * n; best[0] = 0", "best[j] = cheapest single cable from the tree to desk j. Desk 0 starts the tree for free."],
            ["for _ in range(n):", "Each round adds exactly one desk, so n rounds."],
            ["if not in_tree[j] and (u == -1 or best[j] < best[u]): u = j", "Pick the outside desk that is cheapest to attach right now."],
            ["in_tree[u] = True; total += best[u]", "Attach it and pay for its cable. Choosing the cheapest attachment is always safe for an MST (the cut property)."],
            ["cost = abs(ux - points[j][0]) + abs(uy - points[j][1])", "Manhattan distance from the new desk to each outside desk."],
            ["if cost < best[j]: best[j] = cost", "The new desk may offer a cheaper cable to j than anything before."],
            ["return total", "Sum of the n - 1 chosen cables."],
        ],
        approach="Prim's algorithm on the complete graph of desks. Grow a tree from desk 0, always attaching the outside desk with the cheapest cable, and update the cheapest attachment costs after each addition. O(n^2) with arrays.",
        complexity=["O(n^2)", "O(n)"],
        tests=[
            dict(args=[[[0, 0]]], note="single desk"),
            dict(args=[[[0, 0], [0, 1]]], note="two adjacent desks"),
            dict(args=[[[-5, -5], [5, 5]]], note="negative coordinates"),
            dict(args=[[[0, 0], [1, 0], [2, 0], [3, 0]]], note="all on a line"),
            dict(args=[[[0, 0], [10, 0], [0, 10], [10, 10]]], note="square corners"),
            dict(args=[[[0, 0], [1, 1], [1, 0], [0, 1]]], note="unit square"),
            dict(args=[[[1000, 1000], [-1000, -1000], [0, 0]]], note="extreme values"),
            dict(args=[[[2, -3], [-17, -8], [13, 8], [-17, -15]]], note="mixed signs"),
        ],
        gen=_gen_points,
        brute="""class Solution:
    def min_wiring_cost(self, points):
        n = len(points)
        es = sorted((abs(points[i][0]-points[j][0]) + abs(points[i][1]-points[j][1]), i, j)
                    for i in range(n) for j in range(i + 1, n))
        parent = list(range(n))
        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        total = 0
        for w, i, j in es:
            a, b = find(i), find(j)
            if a != b:
                parent[a] = b; total += w
        return total
""",
        guided=[
            dict(kind="mcq", q="Which structure are you building?",
                 options=["A shortest path from desk 0", "A minimum spanning tree: n - 1 cables connecting all desks with the smallest total",
                          "A topological order", "A cycle through every desk"], answer=1,
                 explain="We need every desk connected and want the cheapest total. Any loop would waste a cable, so the answer is a tree, and the cheapest such tree is the MST."),
            dict(kind="mcq", q="Prim's has wired desks {0, 2}. Desk 1 costs 4 from desk 0 and 3 from desk 2; desk 3 costs 6 from either. Which desk is attached next, for how much?",
                 options=["Desk 1 for 4", "Desk 1 for 3", "Desk 3 for 6", "Desk 3 for 3"], answer=1,
                 explain="best[1] = min(4, 3) = 3 is the cheapest attachment available, so desk 1 joins with cost 3."),
            dict(kind="fill", q="Update the cheapest attachment costs after adding desk u.",
                 code="for j in range(n):\n    if not in_tree[j]:\n        cost = abs(ux - points[j][0]) + abs(uy - points[j][1])\n        if cost < best[j]:\n            best[j] = ___",
                 blanks=["cost"], explain="Desk u is now in the tree, so it is a new place a cable to j could start from."),
        ],
        mistake_hints={"TLE": "Don't build and sort all n^2 edges with heavy objects. The O(n^2) array version of Prim's is the simplest fast option.",
                       "wrong": "Manhattan distance is |dx| + |dy|, not the straight-line distance. Make sure each desk is added once."},
    ),
    dict(
        id="ag-budget-flights",
        title="Cheapest Trip With Limited Layovers",
        difficulty="Medium",
        tags=["Graph", "Bellman-Ford", "Dynamic Programming"],
        statement="""There are `n` cities numbered `0` to `n - 1`. `flights[i] = [a, b, price]` is a one-way flight from `a` to `b`.

Return the cheapest total price to fly from `src` to `dst` using **at most `k` stops** (a stop is a city you land in between, so at most `k + 1` flights). Return `-1` if there is no such trip.""",
        fn="cheapest_trip",
        params=[("n", "int"), ("flights", "List[List[int]]"), ("src", "int"), ("dst", "int"), ("k", "int")],
        ret="int",
        examples=[
            dict(args=[4, [[0, 1, 100], [1, 2, 100], [2, 3, 100], [0, 2, 500], [1, 3, 600]], 0, 3, 1],
                 explain="0 -> 1 -> 2 -> 3 costs 300 but has 2 stops. With at most 1 stop, 0 -> 1 -> 3 costs 700 and 0 -> 2 -> 3 costs 600, so 600."),
            dict(args=[3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 0], explain="No stops allowed: only the direct 500 flight."),
            dict(args=[3, [[0, 1, 5]], 0, 2, 2], explain="City 2 cannot be reached: -1."),
        ],
        constraints=["2 <= n <= 100", "0 <= len(flights) <= 1000", "1 <= price <= 10^4", "No repeated (a, b) pair", "0 <= src, dst, k < n, src != dst"],
        hints=[
            "Plain Dijkstra keeps only the cheapest cost per city, but the cheapest route might use too many stops.",
            "Think in rounds: after round i you know the cheapest price using at most i flights.",
            "Do k + 1 rounds. In each round, relax every flight using the prices from the PREVIOUS round (make a copy).",
        ],
        solution="""class Solution:
    def cheapest_trip(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        cost = [inf] * n
        cost[src] = 0
        for _ in range(k + 1):
            nxt = cost[:]
            for a, b, price in flights:
                if cost[a] + price < nxt[b]:
                    nxt[b] = cost[a] + price
            cost = nxt
        return cost[dst] if cost[dst] < inf else -1
""",
        walkthrough=[
            ["cost = [inf] * n; cost[src] = 0", "Cheapest known price to each city using 0 flights: only src is reachable."],
            ["for _ in range(k + 1):", "At most k stops means at most k + 1 flights, so k + 1 rounds."],
            ["nxt = cost[:]", "A copy. We read from cost (last round) and write into nxt, so this round adds at most one flight to any route."],
            ["if cost[a] + price < nxt[b]: nxt[b] = cost[a] + price", "*Relax* the flight: reach b by flying a -> b after the best route to a from the previous round."],
            ["cost = nxt", "Now cost holds best prices using at most (round + 1) flights."],
            ["return cost[dst] if cost[dst] < inf else -1", "Still infinity means unreachable within the limit."],
        ],
        approach="Bellman-Ford limited to k + 1 rounds. Each round relaxes every flight using the previous round's prices, so after round i the prices use at most i flights.",
        complexity=["O(k x E)", "O(n)"],
        tests=[
            dict(args=[2, [[0, 1, 7]], 0, 1, 0], note="single direct flight"),
            dict(args=[2, [], 0, 1, 1], note="no flights"),
            dict(args=[3, [[0, 1, 1], [1, 2, 1]], 0, 2, 0], note="needs one stop but k = 0"),
            dict(args=[3, [[0, 1, 1], [1, 2, 1], [0, 2, 5]], 0, 2, 1], note="cheaper with one stop"),
            dict(args=[4, [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 10]], 0, 3, 1], note="cheapest route has too many stops"),
            dict(args=[3, [[1, 0, 1], [2, 1, 1]], 0, 2, 2], note="flights go the wrong direction"),
            dict(args=[4, [[0, 1, 1], [1, 0, 1], [1, 2, 5], [0, 2, 9], [2, 3, 1]], 0, 3, 3], note="cycle between two cities"),
            dict(args=[5, [[0, 1, 5], [1, 2, 5], [0, 3, 2], [3, 1, 2], [1, 4, 1], [2, 4, 1]], 0, 4, 2], note="several routes of different lengths"),
        ],
        gen=_gen_flights,
        brute="""class Solution:
    def cheapest_trip(self, n, flights, src, dst, k):
        out = {}
        for a, b, p in flights:
            out.setdefault(a, []).append((b, p))
        best = [float("inf")]
        def go(city, spent, used):
            if city == dst:
                best[0] = min(best[0], spent); return
            if used == k + 1:
                return
            for b, p in out.get(city, []):
                go(b, spent + p, used + 1)
        go(src, 0, 0)
        return best[0] if best[0] < float("inf") else -1
""",
        mistake_hints={"wrong": "Copy the price list at the start of each round. Updating in place lets one round chain several flights and break the stop limit. Also remember k stops means k + 1 flights.",
                       "TLE": "k + 1 rounds over all flights is enough. Avoid exploring every path."},
    ),
    dict(
        id="ag-gene-steps",
        title="Fewest Single-Letter Edits Between Gene Codes",
        difficulty="Medium",
        tags=["Graph", "BFS", "String"],
        statement="""A gene code is an 8-character string over the letters `A`, `C`, `G`, `T`. One *edit* changes exactly one character. Every code you pass through after `start` (including `end`) must appear in the approved list `bank`.

Return the fewest edits needed to turn `start` into `end`, or `-1` if it cannot be done.""",
        fn="fewest_edits",
        params=[("start", "str"), ("end", "str"), ("bank", "List[str]")],
        ret="int",
        examples=[
            dict(args=["ACGTACGT", "ACGTACGA", ["ACGTACGA"]], explain="Change the last letter: one edit."),
            dict(args=["CCCCAAAA", "CCCCAAGG", ["CCCCAAAG", "CCCCAATG", "CCCCAAGG"]], explain="CCCCAAAA -> CCCCAAAG -> CCCCAAGG: 2 edits."),
            dict(args=["AAAAAAAA", "CCCCCCCC", ["CCCCCCCC"]], explain="Eight letters differ and nothing in between is approved: -1."),
        ],
        constraints=["len(start) == len(end) == 8", "0 <= len(bank) <= 100", "start != end", "All codes use only A, C, G, T"],
        hints=[
            "Every edit costs the same, so the fewest edits is a BFS.",
            "From a code, try every position and every other letter: at most 8 x 3 = 24 neighbors.",
            "Keep only neighbors that are in a set built from the bank, and mark them visited.",
        ],
        solution="""class Solution:
    def fewest_edits(self, start: str, end: str, bank: List[str]) -> int:
        allowed = set(bank)
        if end not in allowed:
            return -1
        seen = {start}
        queue = deque([(start, 0)])
        while queue:
            code, steps = queue.popleft()
            if code == end:
                return steps
            for i in range(len(code)):
                for ch in "ACGT":
                    if ch == code[i]:
                        continue
                    nxt = code[:i] + ch + code[i + 1:]
                    if nxt in allowed and nxt not in seen:
                        seen.add(nxt)
                        queue.append((nxt, steps + 1))
        return -1
""",
        walkthrough=[
            ["allowed = set(bank)", "A set gives O(1) membership checks instead of scanning a list."],
            ["if end not in allowed: return -1", "The final code must be approved."],
            ["queue = deque([(start, 0)])", "BFS items carry the number of edits so far."],
            ["if code == end: return steps", "The first time BFS reaches end uses the fewest edits."],
            ["nxt = code[:i] + ch + code[i + 1:]", "Strings are immutable, so build a new one with position i replaced."],
            ["if nxt in allowed and nxt not in seen:", "Only approved, unvisited codes."],
            ["return -1", "BFS ran out of codes without reaching end."],
        ],
        approach="BFS over gene codes. Neighbors are generated by changing one position to another letter and keeping only approved, unvisited codes. The BFS level where end appears is the answer.",
        complexity=["O(B x 8 x 4)", "O(B)"],
        tests=[
            dict(args=["AAAAAAAA", "AAAAAAAC", []], note="empty bank"),
            dict(args=["AAAAAAAA", "AAAAAAAC", ["AAAAAAAC"]], note="one edit"),
            dict(args=["AAAAAAAA", "CAAAAAAA", ["AAAAAAAC"]], note="end not in bank"),
            dict(args=["AAAAAAAA", "AAAAAACC", ["AAAAAACA", "AAAAAACC"]], note="two edits"),
            dict(args=["AAAAAAAA", "AAAAAACC", ["AAAAAAAC", "AAAAAACA", "AAAAAACC"]], note="two routes, same length"),
            dict(args=["AAAAAAAA", "AAAAAAGG", ["AAAAAACC", "AAAAAAGG"]], note="no single-edit link"),
            dict(args=["AAAAAAAA", "AAAAAAAT", ["AAAAAAAT", "AAAAAAAA"]], note="start also in bank"),
            dict(args=["ACGTACGT", "TCGTACGA", ["ACGTACGA", "TCGTACGT", "TCGTACGA"]], note="order of edits does not matter"),
        ],
        gen=_gen_gene,
        brute="""class Solution:
    def fewest_edits(self, start, end, bank):
        if end not in bank:
            return -1
        def one(a, b):
            return sum(x != y for x, y in zip(a, b)) == 1
        dist = {start: 0}; q = [start]; i = 0
        while i < len(q):
            u = q[i]; i += 1
            if u == end:
                return dist[u]
            for w in bank:
                if w not in dist and one(u, w):
                    dist[w] = dist[u] + 1; q.append(w)
        return -1
""",
        mistake_hints={"wrong": "start does not need to be in the bank, but every later code does, including end.",
                       "TLE": "Turn bank into a set before the BFS."},
    ),
    dict(
        id="ag-rising-water",
        title="Escape the Flooding Grid",
        difficulty="Hard",
        tags=["Graph", "Dijkstra", "Heap", "Binary Search"],
        statement="""You stand on the top left cell of an `n x n` grid of distinct heights (`grid` holds every number from `0` to `n*n - 1` exactly once). Rain makes the water level equal to `t` at time `t`. You can swim from a cell to a neighbor (up, down, left, right) only if **both** cells have height `<= t`. Swimming itself takes no time.

Return the earliest time `t` at which you can reach the bottom right cell.""",
        fn="earliest_escape",
        params=[("grid", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[0, 2], [1, 3]]], explain="You need to stand on 3, so t = 3."),
            dict(args=[[[0, 5, 6, 7], [1, 15, 14, 8], [2, 13, 12, 9], [3, 4, 10, 11]]],
                 explain="Go down the left side and along the bottom. The highest cell on that route is the goal itself, 11."),
            dict(args=[[[0]]], explain="You are already at the goal."),
        ],
        constraints=["1 <= n <= 30", "grid is a permutation of 0..n*n - 1"],
        hints=[
            "The time you need for a path is the HIGHEST cell on that path. You want the path whose highest cell is as low as possible.",
            "That is Dijkstra, except the cost of a path is a max instead of a sum.",
            "Heap of (highest so far, r, c). Pop the smallest; moving to a neighbor costs max(current, neighbor height). The first time you pop the goal, you are done.",
        ],
        solution="""class Solution:
    def earliest_escape(self, grid: List[List[int]]) -> int:
        n = len(grid)
        heap = [(grid[0][0], 0, 0)]
        seen = {(0, 0)}
        while heap:
            level, r, c = heapq.heappop(heap)
            if r == n - 1 and c == n - 1:
                return level
            for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    heapq.heappush(heap, (max(level, grid[nr][nc]), nr, nc))
        return -1
""",
        walkthrough=[
            ["heap = [(grid[0][0], 0, 0)]", "Even the start cell must be under water, so the path cost starts at its height."],
            ["seen = {(0, 0)}", "Mark cells when pushed. Safe here because heights are fixed, so the first push of a neighbor comes from the lowest frontier."],
            ["level, r, c = heapq.heappop(heap)", "The reachable frontier cell with the lowest required water level."],
            ["if r == n - 1 and c == n - 1: return level", "Popped in order of level, so the first time we pop the goal is the earliest time."],
            ["heapq.heappush(heap, (max(level, grid[nr][nc]), nr, nc))", "Path cost is the max height along it, so going to a taller cell raises it and a shorter cell keeps it."],
        ],
        approach="Dijkstra where a path's cost is the maximum height on it. Pop the frontier cell with the lowest required level and push neighbors with max(level, their height). The level when the goal is popped is the answer.",
        complexity=["O(n^2 log n)", "O(n^2)"],
        tests=[
            dict(args=[[[0]]], note="1 x 1"),
            dict(args=[[[3, 2], [0, 1]]], note="start is the highest cell"),
            dict(args=[[[0, 1], [2, 3]]], note="goal is the highest cell"),
            dict(args=[[[0, 8, 7], [1, 6, 5], [2, 3, 4]]], note="go down then right"),
            dict(args=[[[0, 1, 2], [7, 8, 3], [6, 5, 4]]], note="spiral path"),
            dict(args=[[[0, 3, 6], [1, 4, 7], [2, 5, 8]]], note="increasing every way"),
            dict(args=[[[1, 0, 3], [8, 2, 4], [7, 6, 5]]], note="start is not 0"),
            dict(args=[[[0, 15, 14, 13], [1, 12, 11, 10], [2, 3, 4, 5], [9, 8, 7, 6]]], note="snake path"),
        ],
        gen=_gen_water,
        brute="""class Solution:
    def earliest_escape(self, grid):
        n = len(grid)
        for t in range(n * n):
            if grid[0][0] > t:
                continue
            seen = {(0, 0)}; st = [(0, 0)]
            while st:
                r, c = st.pop()
                for x, y in ((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
                    if 0 <= x < n and 0 <= y < n and (x, y) not in seen and grid[x][y] <= t:
                        seen.add((x, y)); st.append((x, y))
            if (n - 1, n - 1) in seen:
                return t
""",
        mistake_hints={"wrong": "The path cost is the MAX height along it, not the sum. Start the heap at grid[0][0], not 0.",
                       "TLE": "Use a heap. Trying every t with a fresh search is O(n^4); binary search on t or Dijkstra fixes that."},
    ),
    dict(
        id="ag-trip-order",
        title="Rebuild the Trip From Boarding Passes",
        difficulty="Hard",
        tags=["Graph", "DFS", "Eulerian Path"],
        statement="""You found a pile of boarding passes from one trip. Each `tickets[i] = [from, to]` is a flight between airport codes. The trip started at airport `start` and used **every** ticket exactly once.

Return the airports in the order visited. If more than one order uses all tickets, return the one that is smallest in dictionary order when compared as a list of strings (`["ATL", "BOS"] < ["ATL", "DEN"]`). At least one valid order is guaranteed.""",
        fn="rebuild_trip",
        params=[("tickets", "List[List[str]]"), ("start", "str")],
        ret="List[str]",
        examples=[
            dict(args=[[["BOS", "DEN"], ["ATL", "BOS"], ["DEN", "MIA"]], "ATL"], explain="Only one way: ATL -> BOS -> DEN -> MIA."),
            dict(args=[[["ATL", "DEN"], ["ATL", "BOS"], ["BOS", "ATL"]], "ATL"], explain="Going to BOS first would be smaller, and ATL -> BOS -> ATL -> DEN still uses every ticket."),
            dict(args=[[["ATL", "MIA"], ["ATL", "BOS"], ["MIA", "ATL"]], "ATL"], explain="Going to BOS first strands you, so the answer is ATL -> MIA -> ATL -> BOS."),
        ],
        constraints=["1 <= len(tickets) <= 300", "Airport codes are 3 uppercase letters", "from != to", "A trip using all tickets from start exists"],
        hints=[
            "Using every edge exactly once is called an Eulerian path. Greedy \"always take the smallest destination\" can get stuck, as example 3 shows.",
            "Hierholzer's algorithm: walk greedily, and when you get stuck at an airport, that airport belongs at the END of the remaining trip.",
            "Store destinations sorted in reverse so `pop()` gives the smallest. Run DFS; append an airport to the route after all its tickets are used; reverse the route at the end.",
        ],
        solution="""class Solution:
    def rebuild_trip(self, tickets: List[List[str]], start: str) -> List[str]:
        graph = defaultdict(list)
        for a, b in sorted(tickets, reverse=True):
            graph[a].append(b)
        route = []
        stack = [start]
        while stack:
            while graph[stack[-1]]:
                stack.append(graph[stack[-1]].pop())
            route.append(stack.pop())
        return route[::-1]
""",
        walkthrough=[
            ["for a, b in sorted(tickets, reverse=True): graph[a].append(b)", "Each airport's destinations end up in reverse dictionary order, so list.pop() (O(1) from the end) returns the smallest."],
            ["stack = [start]", "The current walk."],
            ["while graph[stack[-1]]: stack.append(graph[stack[-1]].pop())", "Keep flying from the current airport using its smallest unused ticket. Each ticket is removed as it is used."],
            ["route.append(stack.pop())", "Stuck: no tickets left here. This airport must come after everything still on the stack, so add it to the route (built backwards)."],
            ["return route[::-1]", "The route was built from the end, so reverse it."],
        ],
        approach="Hierholzer's algorithm with smallest-first destinations. Walk greedily; when an airport has no tickets left, add it to the route. Dead ends get placed at the end of the trip automatically, and reversing the route gives the smallest valid itinerary.",
        complexity=["O(E log E)", "O(E)"],
        tests=[
            dict(args=[[["ATL", "BOS"]], "ATL"], note="single ticket"),
            dict(args=[[["BOS", "ATL"], ["ATL", "BOS"]], "ATL"], note="round trip"),
            dict(args=[[["ATL", "BOS"], ["ATL", "BOS"], ["BOS", "ATL"]], "ATL"], note="duplicate tickets"),
            dict(args=[[["ATL", "SEA"], ["ATL", "DEN"], ["SEA", "ATL"], ["DEN", "ATL"]], "ATL"], note="two loops, smaller first"),
            dict(args=[[["ATL", "BOS"], ["ATL", "DEN"], ["DEN", "ATL"]], "ATL"], note="smallest choice is a dead end"),
            dict(args=[[["MIA", "ORD"], ["ORD", "MIA"], ["MIA", "BOS"], ["BOS", "MIA"]], "MIA"], note="start is not alphabetically first"),
            dict(args=[[["ATL", "BOS"], ["BOS", "DEN"], ["DEN", "ATL"], ["ATL", "DEN"], ["DEN", "BOS"], ["BOS", "ATL"]], "ATL"], note="every pair both ways"),
            dict(args=[[["LAX", "SEA"], ["SEA", "LAX"], ["LAX", "ATL"], ["ATL", "LAX"], ["LAX", "MIA"]], "LAX"], note="must end away from start"),
        ],
        gen=_gen_trip,
        brute="""class Solution:
    def rebuild_trip(self, tickets, start):
        ts = sorted(tickets)
        used = [False] * len(ts)
        path = [start]
        def go():
            if len(path) == len(ts) + 1:
                return True
            for i, (a, b) in enumerate(ts):
                if not used[i] and a == path[-1]:
                    used[i] = True; path.append(b)
                    if go():
                        return True
                    used[i] = False; path.pop()
            return False
        go()
        return path
""",
        mistake_hints={"wrong": "Always taking the smallest destination can strand you. Add an airport to the route only when it has no tickets left, then reverse at the end.",
                       "IndexError": "Check that graph[stack[-1]] is non-empty before popping from it."},
    ),
    dict(
        id="ag-alien-order",
        title="Recover an Alphabet From a Sorted Word List",
        difficulty="Hard",
        tags=["Graph", "Topological Sort", "String"],
        statement="""A language uses lowercase English letters in an unknown order. You get `words`, a list that is claimed to be sorted in that language's dictionary order (compared letter by letter; a word that is a prefix of another comes first).

Return a string containing every letter that appears in `words`, each once, in an order consistent with the list. If several orders work, any one is accepted. If no order can make the list sorted, return `""`.""",
        fn="alien_order",
        params=[("words", "List[str]")],
        ret="str",
        compare="checker",
        checker="""def check(args, got, expected):
    words = args[0]
    letters = set("".join(words))
    if expected == "":
        return True if got == "" else "No alphabet can make this list sorted. Return \\"\\"."
    if not isinstance(got, str):
        return "Return a string."
    if len(got) != len(letters) or set(got) != letters:
        return "Include every letter that appears in the words exactly once, and no others."
    pos = {c: i for i, c in enumerate(got)}
    for w1, w2 in zip(words, words[1:]):
        for a, b in zip(w1, w2):
            if a != b:
                if pos[a] > pos[b]:
                    return f"'{w1}' comes before '{w2}', so '{a}' must come before '{b}'."
                break
    return True
""",
        examples=[
            dict(args=[["cb", "ca", "bc", "a"]], explain="cb before ca says b comes before a. ca before bc says c comes before b. So the alphabet is c, b, a."),
            dict(args=[["xz", "x"]], explain="A longer word cannot come before its own prefix: \"\"."),
            dict(args=[["p", "q", "p"]], explain="p < q and q < p at the same time: \"\"."),
        ],
        constraints=["1 <= len(words) <= 100", "1 <= len(words[i]) <= 20", "Lowercase English letters only"],
        hints=[
            "Compare each pair of neighboring words. The first position where they differ tells you one letter comes before another. That is a directed edge.",
            "Nothing else in those two words gives information: stop at the first difference.",
            "Topologically sort the letters (Kahn's algorithm). A cycle, or a word followed by its own prefix, means return \"\".",
        ],
        solution="""class Solution:
    def alien_order(self, words: List[str]) -> str:
        letters = {c for w in words for c in w}
        after = {c: set() for c in letters}
        indeg = {c: 0 for c in letters}
        for w1, w2 in zip(words, words[1:]):
            for a, b in zip(w1, w2):
                if a != b:
                    if b not in after[a]:
                        after[a].add(b)
                        indeg[b] += 1
                    break
            else:
                if len(w1) > len(w2):
                    return ""
        queue = deque(c for c in letters if indeg[c] == 0)
        order = []
        while queue:
            c = queue.popleft()
            order.append(c)
            for nxt in after[c]:
                indeg[nxt] -= 1
                if indeg[nxt] == 0:
                    queue.append(nxt)
        return "".join(order) if len(order) == len(letters) else ""
""",
        walkthrough=[
            ["letters = {c for w in words for c in w}", "Every letter that must appear in the answer, even ones we learn nothing about."],
            ["after = {c: set() for c in letters}", "after[a] = letters known to come after a. A set avoids counting the same edge twice."],
            ["for w1, w2 in zip(words, words[1:]):", "Only neighboring words need comparing; sortedness is transitive."],
            ["if a != b: ... break", "The first difference gives edge a -> b. Later letters tell us nothing, so stop."],
            ["if b not in after[a]: after[a].add(b); indeg[b] += 1", "Add each edge once so in-degrees stay correct."],
            ["else: if len(w1) > len(w2): return \"\"", "for-else: runs when the loop found no difference. Then w2 is a prefix of w1, and a longer word before its prefix is impossible."],
            ["queue = deque(c for c in letters if indeg[c] == 0)", "Kahn's algorithm: letters with nothing required before them."],
            ["return \"\".join(order) if len(order) == len(letters) else \"\"", "If some letters never reached in-degree 0, the rules contradict each other (a cycle)."],
        ],
        approach="Turn each neighboring word pair into one ordering rule from their first differing letter, catch the invalid prefix case, then topologically sort the letters with Kahn's algorithm. A cycle means no alphabet works.",
        complexity=["O(total letters)", "O(1) (at most 26 letters)"],
        tests=[
            dict(args=[["z"]], note="one word, one letter"),
            dict(args=[["abc"]], note="one word, letters in any order"),
            dict(args=[["a", "a"]], note="duplicate words"),
            dict(args=[["ab", "abc"]], note="prefix first is fine"),
            dict(args=[["abc", "ab"]], note="longer word before its prefix"),
            dict(args=[["a", "b", "c", "a"]], note="cycle across the list"),
            dict(args=[["ca", "cb", "ba"]], note="a < b and c < b"),
            dict(args=[["tk", "tm", "kt", "km", "mm"]], note="chain of rules gives t, k, m"),
            dict(args=[["x", "y", "z"]], note="single letters fully ordered"),
        ],
        gen=_gen_alien,
        brute="""class Solution:
    def alien_order(self, words):
        letters = sorted({c for w in words for c in w})
        for perm in itertools.permutations(letters):
            pos = {c: i for i, c in enumerate(perm)}
            key = lambda w: [pos[c] for c in w]
            if all(key(a) <= key(b) for a, b in zip(words, words[1:])):
                return "".join(perm)
        return ""
""",
        mistake_hints={"wrong": "Use only the FIRST differing letter of each neighboring pair. Return \"\" for a longer word followed by its own prefix, and include letters that have no rules.",
                       "KeyError": "Create an entry for every letter up front, not only letters that appear in rules."},
    ),
]


# ---------- Learn walkthroughs and guided steps for every problem ----------

def _chunks(solution, parts):
    """Split the reference solution into consecutive chunks. parts: [(marker, explain), ...]; each chunk starts at the
    first line (after the previous chunk's start) whose stripped text starts with marker."""
    lines = solution.rstrip("\n").split("\n")
    starts, i = [], 0
    for k, (marker, _) in enumerate(parts):
        if k == 0:
            starts.append(0)
            continue
        i += 1
        while not lines[i].strip().startswith(marker):
            i += 1
        starts.append(i)
    starts.append(len(lines))
    return [dict(code="\n".join(lines[starts[k]:starts[k + 1]]), explain=parts[k][1]) for k in range(len(parts))]


def _mcq(q, options, answer, explain):
    return dict(kind="mcq", q=q, options=options, answer=answer, explain=explain)


def _fill(q, code, blanks, explain):
    return dict(kind="fill", q=q, code=code, blanks=blanks, explain=explain)


_LEARN = {
    "ag-count-regions": dict(
        restate="""You get an n x n table where a 1 at row i, column j means branches i and j are directly linked. Links chain together. Count how many separate regions there are.

Tiny example: 3 branches where only 0 and 2 are linked: regions {0, 2} and {1}, so **2**.""",
        brute="""For each pair of branches, search to see whether they are connected, then group them. That is n^2 searches of O(n^2) each (the table has n^2 cells): O(n^4). For n = 200 that is 1.6 billion steps.

In code:

```python
class Solution:
    def count_regions(self, linked: List[List[int]]) -> int:
        n = len(linked)

        def connected(start, goal):  # a full search for one pair
            seen = {start}
            stack = [start]
            while stack:
                u = stack.pop()
                if u == goal:
                    return True
                for v in range(n):
                    if linked[u][v] and v not in seen:
                        seen.add(v)
                        stack.append(v)
            return False

        regions = 0
        for a in range(n):
            # a new region only if it connects to no earlier branch
            if not any(connected(a, b) for b in range(a)):
                regions += 1
        return regions
```""",
        insight="""This is counting connected components again, just with the edges given as a table. A neat way to count components is **union-find**: start with n groups and merge the two ends of every link. Each merge of two *different* groups lowers the count by exactly 1, so you never need a separate counting pass.

It is the lesson's **DSU template**: `find` with path compression and `union` by rank. (A DFS from each unvisited branch would also work; union-find is practice for the harder problems.)""",
        trace="""Example 1: `[[1,0,1],[0,1,0],[1,0,1]]`, groups = 3.

| link (i, j) | find(i) | find(j) | action | groups |
|---|---|---|---|---|
| (0, 1) | | | value 0, no link | 3 |
| (0, 2) | 0 | 2 | different: parent[2] = 0 | 2 |
| (1, 2) | | | value 0, no link | 2 |

Answer **2**.""",
        chunks=[
            ("class Solution", "Every branch starts as its own group: `parent[i] = i` means i is a root. `rank` is a rough height of each root's tree, used to keep trees short."),
            ("def find", "Follow parent links up to the root, which is the name of the group. `parent[x] = parent[parent[x]]` points x at its grandparent while walking (path halving, a form of path compression), so later finds are faster."),
            ("groups = n", "Before any links, there are n regions."),
            ("for i in range(n)", "Look at each pair once: `j` starts at `i + 1` because the table is symmetric and the diagonal is always 1. For a link, find both roots; the same root means they are already in one region, so skip."),
            ("if rank[ri] < rank[rj]", "Union by rank: hang the shorter tree under the taller one so trees stay flat. Only when both had equal height does the new root's rank grow. A real merge means one fewer region."),
            ("return groups", "The number of regions left."),
        ],
    ),
    "ag-signal-delay": dict(
        restate="""Servers pass an alert along one-way links, each link taking some milliseconds. Server k starts at time 0. When has every server received it? -1 if some server never does.

Tiny example: links 1 -> 2 (5 ms) and 2 -> 3 (1 ms), start at 1: server 3 gets it at 6 ms, which is the last arrival, so **6**.""",
        brute="""Try every route from k to every server and keep the fastest one for each. The number of routes grows exponentially with the number of servers. A slightly smarter brute force, Bellman-Ford (relax every edge n times), is O(n x E): 100 x 1000 = 100,000 steps here, fine, but it does not scale to large graphs.

In code:

```python
class Solution:
    def alert_time(self, times: List[List[int]], n: int, k: int) -> int:
        links = {i: [] for i in range(1, n + 1)}
        for u, v, w in times:
            links[u].append((v, w))

        best = {i: inf for i in range(1, n + 1)}

        def go(server, time, visited):  # walk every route that never repeats a server
            best[server] = min(best[server], time)
            for other, w in links[server]:
                if other not in visited:
                    go(other, time + w, visited | {other})

        go(k, 0, {k})
        slowest = max(best.values())
        return slowest if slowest < inf else -1
```""",
        insight="""Each server's arrival time is its **cheapest weighted path** from k, and the answer is the latest of those times. Edges have different weights, so BFS (which counts hops) is wrong.

Use **Dijkstra** from the lesson: a min-heap of `(time, server)`. Pop the earliest arrival; the first pop of a server is final because all delays are non-negative. "Each edge takes w time" plus "how long until all" is the hint.""",
        trace="""Example 1: links 1->2 (4), 1->3 (1), 3->2 (2), 2->4 (1), start 1.

| pop | final arrival | pushes | heap after |
|---|---|---|---|
| (0,1) | 1 at 0 | (4,2), (1,3) | (1,3), (4,2) |
| (1,3) | 3 at 1 | (3,2) | (3,2), (4,2) |
| (3,2) | 2 at 3 | (4,4) | (4,2), (4,4) |
| (4,2) | stale, skip | | (4,4) |
| (4,4) | 4 at 4 | | empty |

All 4 servers reached; the largest arrival is **4**.""",
        chunks=[
            ("class Solution", "Build a directed adjacency list where each entry is `(neighbor, delay)`."),
            ("arrived = {}", "`arrived` stores the final arrival time of each server. The heap starts with the sender at time 0. Time comes first in the tuple because `heapq` compares tuples item by item."),
            ("while heap", "Pop the earliest pending arrival. If that server already has a final time, this entry is stale (a faster copy came first), so skip it."),
            ("arrived[node] = t", "First pop is final: every other pending message arrives at time t or later, and delays are never negative, so nothing can beat t. Then forward the alert to each neighbor that has not arrived yet."),
            ("return max", "If all n servers got the alert, the time everyone has it is the largest arrival. Otherwise return -1."),
        ],
    ),
    "ag-cable-cost": dict(
        restate="""Desks sit at grid points, and a cable between two desks costs their Manhattan distance (|dx| + |dy|). Connect all desks (directly or through other desks) for the least total cost.

Tiny example: desks (1,1) and (4,1): one cable of cost 3.""",
        brute="""Try every possible set of n - 1 cables and keep the cheapest one that connects everything. With 300 desks there are about 45,000 possible cables, and the number of ways to choose 299 of them is astronomically large. Impossible.

In code:

```python
class Solution:
    def min_wiring_cost(self, points: List[List[int]]) -> int:
        n = len(points)
        cables = []  # every possible cable: (cost, i, j)
        for i in range(n):
            for j in range(i + 1, n):
                cost = abs(points[i][0] - points[j][0]) + abs(points[i][1] - points[j][1])
                cables.append((cost, i, j))

        def connects_all(chosen):
            reached = {0}
            grew = True
            while grew:  # keep adding desks until nothing new is reached
                grew = False
                for _, i, j in chosen:
                    if (i in reached) != (j in reached):
                        reached.add(i)
                        reached.add(j)
                        grew = True
            return len(reached) == n

        best = inf
        for chosen in combinations(cables, n - 1):  # every possible set of n - 1 cables
            total = sum(cost for cost, _, _ in chosen)
            if total < best and connects_all(chosen):
                best = total
        return best
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""The cheapest way to connect everything has no loops (a loop always has a removable cable), so it is a **minimum spanning tree (MST)**.

**Prim's algorithm** grows the tree greedily: keep, for every desk outside the tree, the cheapest cable that would attach it (`best[j]`). Repeatedly attach the outside desk with the smallest `best`, then update `best` using the new desk. Every pair of desks has a cable here (a *dense* graph), so a plain O(n^2) array scan beats a heap. "Connect all points with minimum total cost" is the MST signal.""",
        trace="""Example 1: desks 0 (0,0), 1 (3,1), 2 (1,4), 3 (6,0).

| step | attach | cost | total | best after (for desks not in tree) |
|---|---|---|---|---|
| 1 | desk 0 | 0 | 0 | 1: 4, 2: 5, 3: 6 |
| 2 | desk 1 | 4 | 4 | 2: 5 (5 from desk 1 too), 3: 4 |
| 3 | desk 3 | 4 | 8 | 2: 5 (9 from desk 3) |
| 4 | desk 2 | 5 | 13 | |

Answer **13**.""",
        chunks=[
            ("class Solution", "`in_tree` marks desks already wired. `best[j]` is the cheapest single cable from the tree to desk j; it starts as infinity, except desk 0, which starts the tree for free. `total` is the answer."),
            ("for _ in range(n)", "Each round attaches exactly one desk, so n rounds. Scan for the outside desk with the smallest `best`; `u == -1` handles the first candidate."),
            ("in_tree[u] = True", "Attach it and pay its cable cost. Picking the cheapest attachment is always safe for an MST (this is called the *cut property*)."),
            ("ux, uy = points[u]", "The new desk might offer cheaper cables. For every outside desk, compute its Manhattan distance to the new desk and keep it if it beats the old `best`."),
            ("return total", "The sum of the n - 1 cables chosen (desk 0 added 0)."),
        ],
    ),
    "ag-budget-flights": dict(
        restate="""One-way flights have prices. Find the cheapest way from `src` to `dst` using at most `k` stops in between (so at most k + 1 flights). -1 if there is no such trip.

Tiny example: 0 -> 1 costs 1, 1 -> 2 costs 1, 0 -> 2 costs 5. With k = 0 the answer is 5 (direct only); with k = 1 it is 2.""",
        brute="""Explore every route from src with at most k + 1 flights using DFS and keep the cheapest that ends at dst. Each city can branch to up to n others, so this is up to n^(k+1) routes. For n = 100 and k = 5 that is 10^12. Too slow.

In code:

```python
class Solution:
    def cheapest_trip(self, n: int, flights: List[List[int]], src: int, dst: int, k: int) -> int:
        leaving = {city: [] for city in range(n)}
        for a, b, price in flights:
            leaving[a].append((b, price))

        best = inf

        def go(city, spent, used):  # try every route
            nonlocal best
            if city == dst:
                best = min(best, spent)
                return
            if used == k + 1:  # no flights left
                return
            for other, price in leaving[city]:
                go(other, spent + price, used + 1)

        go(src, 0, 0)
        return best if best < inf else -1
```""",
        insight="""Plain Dijkstra keeps just one best price per city, but the cheapest route to a city might use too many stops, and Dijkstra would have thrown away a pricier route with fewer stops.

Instead think in **rounds** (the lesson's Bellman-Ford idea): after round i, `cost[c]` is the cheapest price to reach c using at most i flights. Each round tries every flight once, using **last round's** prices (a copy), so a round adds at most one flight. Run k + 1 rounds. "At most k stops" is the hint to count edges instead of using plain Dijkstra.""",
        trace="""Example 1: flights 0->1 (100), 1->2 (100), 2->3 (100), 0->2 (500), 1->3 (600); src 0, dst 3, k = 1, so 2 rounds.

| round | cost before | improvements | cost after |
|---|---|---|---|
| 1 | [0, inf, inf, inf] | 1 = 100, 2 = 500 | [0, 100, 500, inf] |
| 2 | [0, 100, 500, inf] | 2 = 200 via 1; 3 = 600 via 2 (700 via 1 is worse) | [0, 100, 200, 600] |

Answer **600**. The 300 route needs 3 flights, which round 2 cannot build because it reads round 1's price for city 2 (500), not the new 200.""",
        chunks=[
            ("class Solution", "`cost[c]` is the cheapest known price to reach c. Before any flight only src is reachable, at price 0. `inf` comes from the math module and is bigger than any number."),
            ("for _ in range(k + 1)", "k stops means at most k + 1 flights, so k + 1 rounds. `nxt = cost[:]` copies the list: we read from last round's `cost` and write into `nxt`, so no route grows by more than one flight per round."),
            ("for a, b, price", "*Relax* every flight: arriving at b by flying a -> b after the best route to a from last round. Keep it if cheaper."),
            ("cost = nxt", "The new round's prices become the base for the next round."),
            ("return", "Still infinity means dst cannot be reached within the stop limit."),
        ],
    ),
    "ag-gene-steps": dict(
        restate="""Gene codes are 8 letters from A, C, G, T. One edit changes one letter, and every code you pass through after the start must be in the approved bank. What is the fewest number of edits to reach `end`? -1 if impossible.

Tiny example: `ACGTACGT -> ACGTACGA` with that end code in the bank: **1** edit.""",
        brute="""Try every sequence of edits with recursion, tracking the shortest that reaches end. Each code has 24 possible edits, so a depth of 10 already means 24^10, about 6 x 10^13 sequences. Hopeless without remembering visited codes.

In code:

```python
class Solution:
    def fewest_edits(self, start: str, end: str, bank: List[str]) -> int:
        def one_letter_apart(a, b):
            different = 0
            for x, y in zip(a, b):
                if x != y:
                    different += 1
            return different == 1

        best = inf

        def go(code, edits, used):  # try every sequence of edits
            nonlocal best
            if code == end:
                best = min(best, edits)
                return
            for other in bank:
                if other not in used and one_letter_apart(code, other):
                    go(other, edits + 1, used | {other})

        go(start, 0, {start})
        return best if best < inf else -1
```""",
        insight="""Every edit costs the same and we want the fewest, so this is **BFS** where codes are nodes and one-letter edits are edges (exactly like the word chain problem). Each code has only 8 x 3 = 24 possible edits, so generate them and keep the ones in the bank (as a set, for O(1) lookups).""",
        trace="""Example 1: start `ACGTACGT`, end `ACGTACGA`, bank `[ACGTACGA]`.

1. end is in the bank. Queue [(ACGTACGT, 0)].
2. Pop the start. Of its 24 edits, only `ACGTACGA` (last letter T -> A) is in the bank. Queue it with 1.
3. Pop `(ACGTACGA, 1)`: it equals end. Answer **1**.""",
        chunks=[
            ("class Solution", "Turn the bank into a set for O(1) membership checks. If end is not approved, no chain can finish there."),
            ("seen = {start}", "BFS from start. Each queue item carries a code and how many edits it took."),
            ("while queue", "Pop a code. BFS pops codes in order of edit count, so the first time we pop end, its count is the minimum."),
            ("for i in range(len(code))", "Try every position and every other letter. Strings cannot be changed in place, so build a new string from the parts before and after position i."),
            ("if nxt in allowed", "Keep only approved codes we have not visited, and queue them one edit farther."),
            ("return -1", "BFS ran out of codes without reaching end."),
        ],
    ),
    "ag-rising-water": dict(
        restate="""Each cell of an n x n grid has a different height. At time t you can swim between neighboring cells only if both are at most t tall. What is the earliest t at which you can get from the top left to the bottom right?

Tiny example: `[[0, 2], [1, 3]]`. The goal itself has height 3, so you need at least t = 3, and at t = 3 everything is swimmable: **3**.""",
        brute="""Try t = 0, 1, 2, ... and for each one run a BFS to see whether the goal is reachable using only cells with height <= t. Up to n^2 values of t times an O(n^2) search: O(n^4). For n = 30 that is about 800,000 steps, fine here but wasteful; binary search on t would cut it to O(n^2 log n).

In code:

```python
class Solution:
    def earliest_escape(self, grid: List[List[int]]) -> int:
        n = len(grid)

        def can_escape(t):  # BFS that only uses cells with height <= t
            if grid[0][0] > t:
                return False
            seen = {(0, 0)}
            queue = deque([(0, 0)])
            while queue:
                r, c = queue.popleft()
                if (r, c) == (n - 1, n - 1):
                    return True
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in seen and grid[nr][nc] <= t:
                        seen.add((nr, nc))
                        queue.append((nr, nc))
            return False

        t = 0
        while not can_escape(t):  # a new BFS for every t
            t += 1
        return t
```""",
        insight="""For a given path, the time you need is the **highest cell on it**. You want the path whose highest cell is as low as possible (a *bottleneck* or *minimax* path).

That is Dijkstra from the lesson, except a path's cost is `max` instead of `+`: pushing a neighbor costs `max(level so far, neighbor height)`. The first time the goal is popped, its level is the answer. The hint is "earliest time" combined with "both cells at most t".""",
        trace="""Example 1: `[[0, 2], [1, 3]]`.

| pop (level, cell) | push |
|---|---|
| (0, (0,0)) | (1, (1,0)), (2, (0,1)) |
| (1, (1,0)) | (3, (1,1)) since max(1, 3) = 3 |
| (2, (0,1)) | (1,1) already seen |
| (3, (1,1)) | goal: return **3** |""",
        chunks=[
            ("class Solution", "The heap starts with the top left cell. Its level is its own height, since you must be able to stand there. Mark it seen."),
            ("while heap", "Pop the frontier cell with the lowest required level. If it is the goal, that level is the answer: everything still in the heap needs a level at least this high."),
            ("for dr, dc in", "Try the 4 neighbors. For each one inside the grid and not seen yet, mark it and push it with `max(level, its height)`: moving onto a taller cell raises the requirement, a shorter one keeps it."),
            ("return -1", "Never reached, since the goal is always reachable once t is large enough."),
        ],
    ),
    "ag-trip-order": dict(
        restate="""You have a pile of flight tickets `[from, to]` from one trip that started at `start` and used every ticket exactly once. Put the airports in travel order. If several orders work, return the alphabetically smallest one.

Tiny example: tickets `[["ATL","BOS"], ["BOS","DEN"]]` from ATL: `["ATL", "BOS", "DEN"]`.""",
        brute="""Backtracking: sort the tickets, and from the current airport try each unused ticket in alphabetical order. If you get stuck before using every ticket, undo and try the next one. The first full trip found is the smallest. In the worst case this explores a huge number of partial trips (exponential in the number of tickets).

In code:

```python
class Solution:
    def rebuild_trip(self, tickets: List[List[str]], start: str) -> List[str]:
        ordered = sorted(tickets)  # alphabetical, so the first full trip is the smallest
        used = [False] * len(ordered)
        path = [start]

        def go():
            if len(path) == len(ordered) + 1:  # every ticket is used
                return True
            for i, (a, b) in enumerate(ordered):
                if not used[i] and a == path[-1]:
                    used[i] = True
                    path.append(b)
                    if go():
                        return True
                    used[i] = False  # stuck later on, so undo and try the next ticket
                    path.pop()
            return False

        go()
        return path
```""",
        insight="""Using every edge exactly once is called an **Eulerian path**. Greedily taking the smallest destination almost works, but can walk into a dead end too early (example 3).

**Hierholzer's algorithm** fixes that: walk greedily, and when you are stuck at an airport (no tickets left there), that airport must be the **last** stop of whatever remains. So add it to the route at that moment, and reverse the route at the end. Store each airport's destinations in reverse sorted order so `pop()` returns the smallest in O(1).""",
        trace="""Example 1: tickets BOS->DEN, ATL->BOS, DEN->MIA, start ATL.

| stack | action | route (built backwards) |
|---|---|---|
| [ATL] | ATL has BOS: push | [] |
| [ATL, BOS] | BOS has DEN: push | [] |
| [ATL, BOS, DEN] | DEN has MIA: push | [] |
| [ATL, BOS, DEN, MIA] | MIA stuck: pop to route | [MIA] |
| [ATL, BOS, DEN] | DEN stuck | [MIA, DEN] |
| [ATL, BOS] | BOS stuck | [MIA, DEN, BOS] |
| [ATL] | ATL stuck | [MIA, DEN, BOS, ATL] |

Reversed: **ATL, BOS, DEN, MIA**. In example 3 (ATL->MIA, ATL->BOS, MIA->ATL) the walk goes ATL, BOS and gets stuck, so BOS is placed last, which is exactly right.""",
        chunks=[
            ("class Solution", "Build the adjacency lists. Sorting the tickets in reverse means each airport's destination list ends with the alphabetically smallest, so `list.pop()` (fast, from the end) gives the smallest."),
            ("route = []", "`route` collects airports in reverse travel order. `stack` is the current walk, starting at the start airport."),
            ("while stack", "While the airport on top still has tickets, use the smallest one: remove it from the list and push the destination."),
            ("route.append", "The top airport has no tickets left, so it comes after everything still on the stack. Move it to the route."),
            ("return route[::-1]", "The route was built from the end, so reverse it."),
        ],
    ),
    "ag-alien-order": dict(
        restate="""Some language uses lowercase letters in an unknown order. You get a word list that is sorted in that language. Return any letter order that is consistent with the list, or `""` if none can be.

Tiny example: `["b", "a"]` means b comes before a, so `"ba"`.""",
        brute="""Try every permutation of the letters and check whether the list is sorted under it. With up to 26 letters that is 26! (about 4 x 10^26) permutations. Even 10 letters is 3.6 million permutations, each needing a full check.

In code:

```python
class Solution:
    def alien_order(self, words: List[str]) -> str:
        letters = sorted(set("".join(words)))
        for order in permutations(letters):  # every possible alphabet
            place = {ch: i for i, ch in enumerate(order)}
            as_numbers = [[place[ch] for ch in w] for w in words]
            if as_numbers == sorted(as_numbers):  # is the list sorted under this alphabet?
                return "".join(order)
        return ""
```""",
        insight="""Sorted order only tells you something at the **first position where two neighboring words differ**: that gives one rule "letter a comes before letter b". Those rules are directed edges between letters.

A valid alphabet is a **topological order** of those letters, so use Kahn's algorithm from the Graphs lesson. A cycle in the rules, or a longer word listed before its own prefix (like "abc" before "ab"), means no alphabet works. "Order" + "before" is the topological sort hint.""",
        trace="""Example 1: `["cb", "ca", "bc", "a"]`.

| pair | first difference | rule |
|---|---|---|
| cb, ca | b vs a | b before a |
| ca, bc | c vs b | c before b |
| bc, a | b vs a | b before a (already known) |

In-degrees: a 1, b 1, c 0. Kahn: take c (b drops to 0), take b (a drops to 0), take a. Answer **"cba"**.""",
        chunks=[
            ("class Solution", "Collect every letter that appears (all must be in the answer), and prepare an empty set of \"comes after\" letters and an in-degree of 0 for each."),
            ("for w1, w2 in zip", "Compare each pair of neighboring words. At the first differing position, record the rule `a -> b` (only once, thanks to the set check, so in-degrees stay right) and `break`: later letters tell us nothing."),
            ("else:", "Python's `for ... else` runs the `else` only if the loop did **not** break, meaning no difference was found. Then one word is a prefix of the other, and a longer word before its own prefix is impossible."),
            ("queue = deque", "Kahn's algorithm: start with letters nothing has to come before."),
            ("while queue", "Take a letter, add it to the order, and lower the in-degree of the letters that must follow it. A letter with no remaining blockers joins the queue."),
            ("return", "If every letter was placed, join them into a string. Otherwise the rules contain a cycle, so return `\"\"`."),
        ],
    ),
}


_GUIDED = {
    "ag-budget-flights": [
        _mcq("Why is plain Dijkstra risky with a stop limit?",
             ["Prices can be negative", "It keeps only the cheapest price per city, which may come from a route with too many stops",
              "Heaps are slow", "It cannot handle directed flights"], 1,
             "A pricier route with fewer stops may be the only legal one, and Dijkstra would discard it."),
        _mcq("After round i of Bellman-Ford, what does `cost[c]` mean?",
             ["Cheapest price using exactly i flights", "Cheapest price using at most i flights", "Number of stops to c", "Price of the last flight"], 1,
             "Each round can add one more flight to the best routes so far."),
        _mcq("Why copy `cost` into `nxt` at the start of each round?",
             ["To save memory", "So one round cannot chain several flights and break the stop limit", "Because lists are immutable", "It is not needed"], 1,
             "Reading the old prices while writing new ones keeps each round to one extra flight."),
        _fill("One round of relaxation.",
              "nxt = cost[___]\nfor a, b, price in flights:\n    if cost[a] + price < nxt[b]:\n        nxt[b] = cost[a] + ___\ncost = nxt",
              [":", "price"], "Copy the list, then improve each destination using last round's prices."),
    ],
    "ag-gene-steps": [
        _mcq("Every edit counts as 1 and you want the fewest edits. Which algorithm?",
             ["Dijkstra", "BFS", "DFS", "Union-find"], 1,
             "Equal costs plus fewest steps means BFS."),
        _mcq("How many codes are one edit away from a given 8-letter code (before checking the bank)?",
             ["8", "24", "32", "4"], 1,
             "8 positions times 3 other letters."),
        _fill("Generate one neighbor and keep it if approved.",
              "nxt = code[:i] + ch + code[___:]\nif nxt in ___ and nxt not in seen:\n    seen.add(nxt)\n    queue.append((nxt, steps + 1))",
              ["i + 1|i+1", "allowed"], "Replace position i, then check the bank set."),
    ],
    "ag-rising-water": [
        _mcq("For a fixed path, what time t do you need to swim along it?",
             ["The sum of its heights", "The highest cell on the path", "The number of cells", "The last cell's height"], 1,
             "Every cell on the path must be under water, so the tallest one decides."),
        _mcq("So which algorithm finds the best path?",
             ["BFS", "Dijkstra where a path's cost is the max height instead of a sum", "Kahn's algorithm", "Union by rank"], 1,
             "Always expanding the frontier cell with the lowest requirement gives the minimax path."),
        _fill("Push a neighbor.",
              "heapq.heappush(heap, (___(level, grid[nr][nc]), nr, nc))",
              ["max"], "Moving onto a taller cell raises the requirement; a shorter cell keeps it."),
    ],
    "ag-trip-order": [
        _mcq("Greedy \"always fly to the smallest destination\" fails when...",
             ["There are duplicate tickets", "The smallest destination is a dead end that would leave tickets unused", "The start is not first alphabetically", "Never"], 1,
             "Example 3: going to BOS first strands you with tickets left over."),
        _mcq("In Hierholzer's algorithm, when is an airport added to the route?",
             ["When first visited", "When it has no unused tickets left", "When it is the smallest", "At the very start"], 1,
             "A stuck airport must be the last stop of what remains, so the route is built backwards."),
        _fill("The core loop.",
              "while stack:\n    while graph[stack[-1]]:\n        stack.append(graph[stack[-1]].___())\n    route.append(stack.pop())\nreturn route[___]",
              ["pop", "::-1"], "Use the smallest remaining ticket; reverse the backwards route at the end."),
    ],
    "ag-alien-order": [
        _mcq("What does the neighboring pair `\"tk\"`, `\"tm\"` tell you?",
             ["t comes before k", "k comes before m", "t comes before m", "Nothing"], 1,
             "The first differing position is index 1: k vs m."),
        _mcq("The list has `\"abc\"` followed by `\"ab\"`. What is the answer?",
             ["\"abc\"", "\"cba\"", "\"\"", "Any order"], 2,
             "A word can't come after a longer word that starts with it, in any alphabet."),
        _mcq("After collecting the rules, how do you produce an alphabet?",
             ["Sort the letters", "Topological sort (Kahn's algorithm) on the letters", "Union-find", "Dijkstra"], 1,
             "Rules \"a before b\" are directed edges; a topological order respects all of them."),
        _fill("Record a rule at the first difference.",
              "for a, b in zip(w1, w2):\n    if a != b:\n        if b not in after[a]:\n            after[a].add(b)\n            indeg[___] += 1\n        ___",
              ["b", "break"], "b gains a blocker, and later positions give no information."),
    ],
}

for _p in PROBLEMS:
    _l = dict(_LEARN[_p["id"]])
    _l["chunks"] = _chunks(_p["solution"], _l["chunks"])
    _p["learn"] = _l
    if _p["id"] in _GUIDED:
        _p["guided"] = _GUIDED[_p["id"]]
