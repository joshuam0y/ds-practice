"""Patterns: Graphs (BFS, DFS, grids, topological sort, union-find basics)."""
from collections import deque, defaultdict
from lc_helpers import frame, array, stack, queue, hashmap, grid, graph, text

# ---------- Visualizer traces ----------

ISLAND_CODE = """def num_islands(grid):
    rows, cols = len(grid), len(grid[0])
    visited = set()
    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1" and (r, c) not in visited:
                count += 1                      # a brand new island
                visited.add((r, c))             # mark BEFORE queueing
                queue = deque([(r, c)])
                while queue:
                    cr, cc = queue.popleft()    # oldest cell first
                    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                        nr, nc = cr + dr, cc + dc
                        if (0 <= nr < rows and 0 <= nc < cols
                                and grid[nr][nc] == "1" and (nr, nc) not in visited):
                            visited.add((nr, nc))
                            queue.append((nr, nc))
    return count"""


def trace_islands():
    g = [["1", "1", "0", "0"],
         ["0", "1", "0", "1"],
         ["1", "0", "0", "1"]]
    rows, cols = len(g), len(g[0])
    visited, count = set(), 0
    fmt = lambda cells: [list(x) for x in sorted(cells)]
    qtxt = lambda q: [f"({a},{b})" for a, b in q]
    frames = [frame("A 3 x 4 map. '1' is land, '0' is water. Scan every cell; each unvisited land cell starts a new island.",
                    grid(g, "grid"), queue([], "queue"), line=5, vars={"count": 0, "cell": "-"})]
    for r in range(rows):
        for c in range(cols):
            if g[r][c] == "1" and (r, c) not in visited:
                count += 1
                visited.add((r, c))
                q = deque([(r, c)])
                frames.append(frame(f"({r},{c}) is land we have never seen. New island, count = {count}. Mark it visited and put it in the queue.",
                                    grid(g, "grid", highlight=fmt(visited), current=[r, c]), queue(qtxt(q), "queue"),
                                    line=8, vars={"count": count, "cell": f"({r},{c})"}))
                while q:
                    cr, cc = q.popleft()
                    added = []
                    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                        nr, nc = cr + dr, cc + dc
                        if 0 <= nr < rows and 0 <= nc < cols and g[nr][nc] == "1" and (nr, nc) not in visited:
                            visited.add((nr, nc))
                            q.append((nr, nc))
                            added.append(f"({nr},{nc})")
                    note = (f"Pop ({cr},{cc}) from the front. Check its 4 neighbors. "
                            + (f"New land: {', '.join(added)}. Mark and enqueue." if added else "No new land touches it."))
                    frames.append(frame(note, grid(g, "grid", highlight=fmt(visited), current=[cr, cc]), queue(qtxt(q), "queue"),
                                        line=18 if added else 13, vars={"count": count, "cell": f"({cr},{cc})"}))
                frames.append(frame(f"Queue empty: island {count} is fully explored. Keep scanning.",
                                    grid(g, "grid", highlight=fmt(visited)), queue([], "queue"), line=11,
                                    vars={"count": count, "cell": "-"}))
    frames.append(frame(f"Scan finished. Every land cell was visited exactly once. Return {count}.",
                        grid(g, "grid", highlight=fmt(visited)), text(count, "return"), line=19, vars={"count": count, "cell": "-"}))
    return frames


DFS_CODE = """def dfs(graph, start):
    visited = set()
    stack = [start]
    order = []
    while stack:
        node = stack.pop()          # newest item first
        if node in visited:
            continue                # already handled
        visited.add(node)
        order.append(node)
        for nb in graph[node]:
            if nb not in visited:
                stack.append(nb)
    return order"""


def trace_dfs():
    nodes = ["A", "B", "C", "D", "E", "F"]
    edges = [["A", "B"], ["A", "C"], ["B", "D"], ["C", "D"], ["D", "E"], ["C", "F"]]
    adj = defaultdict(list)
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    visited, st, order = set(), ["A"], []
    frames = [frame("Undirected graph. Start DFS at A by pushing it onto the stack.",
                    graph(nodes, edges, "graph"), stack(st, "stack"), text("[]", "order"), line=3,
                    vars={"node": "-", "visited": "{}"})]
    while st:
        node = st.pop()
        if node in visited:
            frames.append(frame(f"Pop {node}, but it was already visited through another path. Skip it.",
                                graph(nodes, edges, "graph", visited=sorted(visited), current=node), stack(st, "stack"),
                                text(order, "order"), line=8, vars={"node": node, "visited": "{" + ",".join(sorted(visited)) + "}"}))
            continue
        visited.add(node)
        order.append(node)
        pushed = [nb for nb in adj[node] if nb not in visited]
        st.extend(pushed)
        frames.append(frame(f"Pop {node}. Mark it visited and record it. "
                            + (f"Push its unvisited neighbors {pushed}. The last one pushed is explored next, which is why DFS dives deep."
                               if pushed else "No unvisited neighbors, so this branch is a dead end. Back up to whatever is on top of the stack."),
                            graph(nodes, edges, "graph", visited=sorted(visited), current=node), stack(st, "stack"),
                            text(order, "order"), line=13 if pushed else 10,
                            vars={"node": node, "visited": "{" + ",".join(sorted(visited)) + "}"}))
    frames.append(frame(f"Stack empty: everything reachable from A is visited. Order {order}.",
                        graph(nodes, edges, "graph", visited=sorted(visited)), stack([], "stack"), text(order, "order"),
                        line=14, vars={"node": "-", "visited": "{" + ",".join(sorted(visited)) + "}"}))
    return frames


TOPO_CODE = """def topo_order(n, edges):
    graph = defaultdict(list)
    indeg = [0] * n                      # arrows pointing INTO each node
    for a, b in edges:                   # a must come before b
        graph[a].append(b)
        indeg[b] += 1
    queue = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    while queue:
        node = queue.popleft()           # nothing blocks this node
        order.append(node)
        for nb in graph[node]:
            indeg[nb] -= 1               # one blocker removed
            if indeg[nb] == 0:
                queue.append(nb)         # nb is now free
    return order if len(order) == n else []"""


def trace_topo():
    n = 5
    edges = [[0, 1], [0, 2], [1, 3], [2, 3], [3, 4]]
    g = defaultdict(list)
    indeg = [0] * n
    for a, b in edges:
        g[a].append(b)
        indeg[b] += 1
    labels = list(range(n))
    q = deque(i for i in range(n) if indeg[i] == 0)
    order = []
    frames = [frame("Arrow a -> b means a must come before b. Count incoming arrows (in-degree). Nodes with in-degree 0 have no blockers, so they start in the queue.",
                    graph(labels, edges, "tasks", directed=True), array(indeg, "indeg"), queue(list(q), "queue"), text(order, "order"),
                    line=7, vars={"node": "-"})]
    while q:
        node = q.popleft()
        order.append(node)
        freed = []
        for nb in g[node]:
            indeg[nb] -= 1
            if indeg[nb] == 0:
                q.append(nb)
                freed.append(nb)
        frames.append(frame(f"Take {node}, add it to the order. Each arrow out of {node} loses its blocker: lower in-degree of {g[node] or 'nothing'}."
                            + (f" {freed} reached 0, so enqueue." if freed else ""),
                            graph(labels, edges, "tasks", directed=True, visited=order, current=node),
                            array(indeg, "indeg", highlight=g[node]), queue(list(q), "queue"), text(order, "order"),
                            line=15 if freed else 13, vars={"node": node}))
    frames.append(frame(f"Queue empty and all {n} nodes placed, so {order} is a valid order. If some node never reached in-degree 0, there was a cycle.",
                        graph(labels, edges, "tasks", directed=True, visited=order), array(indeg, "indeg"), queue([], "queue"),
                        text(order, "order"), line=16, vars={"node": "-"}))
    return frames


LESSON = dict(
    title="Graphs",
    summary="A graph is a set of things (nodes) plus connections between them (edges). Most graph interview problems are solved by visiting every reachable node once with BFS or DFS, and remembering what you visited.",
    signals=[
        "Things are **connected** to other things: friends, cities with roads, courses with prerequisites, words one letter apart.",
        "A 2-D **grid** where you move up, down, left, right (islands, mazes, spreading rot or fire).",
        "**Shortest number of steps / moves / minutes** in a setup where every move costs the same: BFS.",
        "Count **groups**, **regions** or **components**: run a search from every unvisited node.",
        "**Dependencies** or an order to do things in (\"X must happen before Y\"): topological sort.",
        "Detect a **cycle**, or check whether something is a **tree**.",
    ],
    idea="""**Vocabulary.** A *node* (or vertex) is a thing. An *edge* is a connection between two nodes. *Undirected* edges go both ways (friendship); *directed* edges go one way (a prerequisite, a one-way street). A node's *neighbors* are the nodes it has an edge to.

**Storing a graph.** Interviews usually hand you a list of edges like `[[0, 1], [1, 2]]`. Turn it into an *adjacency list*: a dict from each node to the list of its neighbors.

```python
graph = defaultdict(list)     # missing keys start as []
for a, b in edges:
    graph[a].append(b)
    graph[b].append(a)        # only for undirected graphs
```

**Visiting everything once.** Graphs can have cycles, so if you just follow edges you can loop forever. Keep a `visited` set and never process a node twice. That makes every search O(nodes + edges).

**BFS vs DFS.**
- **BFS** (breadth-first search) uses a queue (`collections.deque`). It explores in rings: all nodes 1 step away, then 2 steps, and so on. That is why BFS gives the **shortest path when every edge costs the same**.
- **DFS** (depth-first search) uses a stack, or recursion (the call stack is a stack). It dives as deep as possible before backing up. Good for "explore this whole region" or "detect a cycle". Either works for counting groups.

**Grids are graphs.** Each cell is a node, and its neighbors are the 4 cells up, down, left, right that are inside the grid. Loop over `[(1, 0), (-1, 0), (0, 1), (0, -1)]` and bounds-check.

**Topological sort** orders nodes so every arrow `a -> b` has `a` first. Kahn's algorithm: count incoming arrows for each node (its *in-degree*), start with nodes that have 0, and each time you take a node, remove its outgoing arrows. If you can't place every node, there is a cycle, so no order exists.""",
    template="""from collections import deque, defaultdict

def bfs_shortest(graph, start, target):
    queue = deque([start])          # nodes to explore, oldest first
    visited = {start}               # mark when you ENQUEUE, not when you pop
    steps = 0                       # distance of the current ring
    while queue:
        for _ in range(len(queue)): # process exactly one ring (one distance)
            node = queue.popleft()
            if node == target:
                return steps        # BFS reaches it first by the shortest route
            for nb in graph[node]:
                if nb not in visited:
                    visited.add(nb)
                    queue.append(nb)
        steps += 1                  # next ring is one step farther
    return -1                       # target unreachable


def dfs_recursive(graph, node, visited):
    visited.add(node)               # mark first so cycles stop here
    for nb in graph[node]:
        if nb not in visited:
            dfs_recursive(graph, nb, visited)   # go deep, come back


def grid_neighbors(r, c, rows, cols):
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:   # down, up, right, left
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols:           # stay on the board
            yield nr, nc""",
    example=dict(
        title="Counting islands with BFS",
        problem="Count the islands in this map, where `\"1\"` is land, `\"0\"` is water, and land cells touching up, down, left or right belong to the same island:\n\n```\n1 1 0 0\n0 1 0 1\n1 0 0 1\n```",
        walkthrough="""1. Scan row by row. `(0,0)` is land and unvisited: **new island**, count = 1. BFS from it.
2. Pop `(0,0)`. Its land neighbor `(0,1)` gets marked and queued.
3. Pop `(0,1)`. Neighbor `(1,1)` is land: mark and queue.
4. Pop `(1,1)`. Its neighbors are water or already visited. Queue empty, island 1 done.
5. Keep scanning. `(0,1)` and `(1,1)` are visited, so they are skipped. `(1,3)` is new land: count = 2. BFS marks `(2,3)`.
6. `(2,0)` is new land with no land neighbors: count = 3.
7. Answer **3**. Each cell was looked at a constant number of times: O(rows x cols).""",
        visual=0,
    ),
    visuals=[
        dict(title="BFS on a grid: counting islands", code=ISLAND_CODE, trace=trace_islands),
        dict(title="Iterative DFS with a stack", code=DFS_CODE, trace=trace_dfs),
        dict(title="Topological sort (Kahn's algorithm)", code=TOPO_CODE, trace=trace_topo),
    ],
    complexity="""- **BFS / DFS: O(V + E) time**, where V is the number of nodes and E the number of edges. Each node is visited once, and each edge is looked at once (twice for undirected).
- **Space O(V)** for the visited set plus the queue or stack (or the recursion depth).
- **Grids:** V = rows x cols and each cell has at most 4 edges, so O(rows x cols).
- **Topological sort:** also O(V + E).""",
    interview="""1. Name the graph: "Each cell is a node with up to 4 neighbors" or "each course is a node, each prerequisite is a directed edge."
2. Name the search and why: "Every move costs the same, so BFS gives the minimum number of moves." or "I just need to explore each region, so DFS is fine."
3. Mention the visited set: "I mark nodes when I add them so I never process one twice."
4. Complexity: "O(V + E), which for a grid is O(rows times cols)."

If the grid can be large, say that recursive DFS could hit Python's recursion limit and you'd switch to an explicit stack or BFS.""",
    mistakes=[
        "Forgetting the `visited` set (or marking too late), so nodes get processed many times or the search loops forever.",
        "Marking visited when you **pop** in BFS instead of when you **push**. The same cell can then sit in the queue many times.",
        "Swapping rows and columns: `grid[r][c]` with `0 <= r < len(grid)` and `0 <= c < len(grid[0])`.",
        "Building an undirected adjacency list with only one direction (`graph[a].append(b)` but not `graph[b].append(a)`).",
        "Using DFS when the question asks for the **fewest** steps. DFS finds *a* path, not the shortest one.",
        "Recursive DFS on a big grid hitting Python's recursion limit (about 1000 deep by default).",
        "Getting the prerequisite direction backwards: `[a, b]` meaning \"take b before a\" is the edge `b -> a`.",
    ],
    quiz=[
        dict(q="You need the **fewest moves** for a knight to reach a square, and every move counts as 1. Which search?",
             options=["DFS", "BFS", "Sort the squares", "Binary search"], answer=1,
             explain="BFS explores all positions 1 move away, then 2 moves away, and so on, so the first time it reaches the target is the fewest moves. DFS finds some path, not necessarily the shortest."),
        dict(q="In BFS, when should you add a node to `visited`?",
             options=["When you pop it", "When you push it onto the queue", "At the end of the search", "Never, the queue handles it"], answer=1,
             explain="Marking on push stops the same node from being queued twice by different neighbors. Marking on pop still gives correct answers but can blow up the queue."),
        dict(q="Kahn's algorithm finishes but placed only 4 of 6 nodes. What does that mean?",
             options=["The graph has a cycle, so no valid order exists", "The order is still valid", "Two nodes were isolated", "You should run DFS instead"], answer=0,
             explain="Nodes on a cycle all wait on each other, so their in-degree never reaches 0 and they never enter the queue."),
        dict(q="What is the time complexity of BFS on a grid with R rows and C columns?",
             options=["O(R + C)", "O(R x C)", "O((R x C)^2)", "O(log(R x C))"], answer=1,
             explain="There are R x C cells and each has at most 4 neighbors, so the work is proportional to the number of cells."),
        dict(q="Edges `[[0,1],[1,2],[2,0]]` with 3 nodes, undirected. Is it a tree?",
             options=["Yes", "No, it has a cycle", "No, it is disconnected", "Only if rooted at 0"], answer=1,
             explain="A tree with n nodes has exactly n - 1 edges and no cycle. Three edges on three nodes always make a loop."),
    ],
    order=["gr-count-groups", "gr-count-islands", "gr-largest-island", "gr-clone-network", "gr-rotting-fruit",
           "gr-gate-distance", "gr-capture-regions", "gr-two-coasts", "gr-can-finish", "gr-course-order",
           "gr-extra-cable", "gr-is-tree", "gr-ratio-queries", "gr-board-race", "gr-word-steps"],
)


# ---------- Generators and helpers ----------

def _rand_grid(r, chars, weights, max_side=7):
    R, C = r.randint(1, max_side), r.randint(1, max_side)
    return [[r.choices(chars, weights)[0] for _ in range(C)] for _ in range(R)]


def _rand_edges(r, n, p):
    return [[a, b] for a in range(n) for b in range(a + 1, n) if r.random() < p]


def _gen_components(r):
    n = r.randint(1, 10)
    e = _rand_edges(r, n, r.choice([0.1, 0.2, 0.35]))
    r.shuffle(e)
    return [n, e]


def _gen_clone(r):
    n = r.randint(1, 8)
    es = set()
    for v in range(2, n + 1):
        es.add((r.randint(1, v - 1), v))
    for a in range(1, n + 1):
        for b in range(a + 1, n + 1):
            if r.random() < 0.2:
                es.add((a, b))
    adj = [[] for _ in range(n)]
    for a, b in es:
        adj[a - 1].append(b)
        adj[b - 1].append(a)
    return [[sorted(x) for x in adj]]


def _gen_prereqs(r):
    n = r.randint(1, 8)
    perm = list(range(n))
    r.shuffle(perm)
    acyclic = r.random() < 0.6
    pairs = set()
    for _ in range(r.randint(0, n * 2)):
        a, b = r.randrange(n), r.randrange(n)
        if a == b:
            continue
        if acyclic and perm.index(a) < perm.index(b):
            a, b = b, a
        pairs.add((a, b))
    return [n, [list(x) for x in pairs]]


def _gen_redundant(r):
    n = r.randint(3, 10)
    es = [[r.randint(1, v - 1), v] for v in range(2, n + 1)]
    have = {tuple(e) for e in es}
    while True:
        a, b = sorted(r.sample(range(1, n + 1), 2))
        if (a, b) not in have:
            es.append([a, b])
            break
    labels = list(range(1, n + 1))
    r.shuffle(labels)
    es = [sorted([labels[a - 1], labels[b - 1]]) for a, b in es]
    r.shuffle(es)
    return [n, es]


def _gen_tree_check(r):
    n = r.randint(1, 8)
    if r.random() < 0.5:
        es = [[r.randrange(v), v] for v in range(1, n)]
        if es and r.random() < 0.3:
            es.pop(r.randrange(len(es)))
        elif n >= 3 and r.random() < 0.3:
            a, b = r.sample(range(n), 2)
            if [a, b] not in es and [b, a] not in es:
                es.append([a, b])
    else:
        es = _rand_edges(r, n, 0.3)
    r.shuffle(es)
    return [n, es]


def _gen_ladder(r):
    import itertools as it
    words = ["".join(p) for p in it.product("abc", repeat=3)]
    lst = r.sample(words, r.randint(5, 16))
    begin = r.choice(words)
    end = r.choice(lst) if r.random() < 0.85 else r.choice(words)
    if begin == end:
        end = r.choice([w for w in lst if w != begin] or ["ccc"])
    if begin == end:
        begin = "aaa" if end != "aaa" else "bbb"
    return [begin, end, lst]


def _gen_division(r):
    names = r.sample(["a", "b", "c", "d", "e", "f", "g"], r.randint(2, 6))
    val = {x: r.randint(1, 9) for x in names}
    eqs, vals = [], []
    for _ in range(r.randint(1, len(names))):
        a, b = r.sample(names, 2)
        if [a, b] in eqs or [b, a] in eqs:
            continue
        eqs.append([a, b])
        vals.append(val[a] / val[b])
    pool = names + ["z"]
    qs = [[r.choice(pool), r.choice(pool)] for _ in range(r.randint(1, 6))]
    return [eqs, vals, qs]


def _gen_board(r):
    n = r.randint(2, 5)
    total = n * n
    board = [[-1] * n for _ in range(n)]
    for s in range(2, total):
        if r.random() < 0.25:
            dest = r.randint(2, total)
            if dest != s:
                q, rem = divmod(s - 1, n)
                row = n - 1 - q
                col = rem if q % 2 == 0 else n - 1 - rem
                board[row][col] = dest
    return [board]


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="gr-count-groups",
        title="Count the Friend Circles",
        difficulty="Easy",
        tags=["Graph", "DFS", "BFS", "Union Find"],
        statement="""There are `n` students numbered `0` to `n - 1`. Each pair in `edges` says those two students are friends (friendship goes both ways). A *friend circle* is a group where everyone can reach everyone else through a chain of friendships, and nobody outside the group is connected to it.

Return the number of friend circles. A student with no friends is a circle of one.""",
        fn="count_groups",
        params=[("n", "int"), ("edges", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[5, [[0, 1], [1, 2], [3, 4]]], explain="{0, 1, 2} and {3, 4} are the two circles."),
            dict(args=[4, [[0, 1]]], explain="{0, 1}, {2} and {3}."),
            dict(args=[3, [[0, 1], [1, 2], [2, 0]]], explain="Everyone is linked: one circle."),
        ],
        constraints=["1 <= n <= 2000", "0 <= len(edges) <= 5000", "edges[i] = [a, b] with a != b", "No pair appears twice."],
        hints=[
            "Think of students as nodes and friendships as undirected edges. A circle is a connected group of nodes.",
            "If you start a search at some student, which students will it reach?",
            "Loop over every student. If they are not visited yet, that is a new circle: count it and run BFS or DFS to mark everyone in it.",
        ],
        solution="""class Solution:
    def count_groups(self, n: int, edges: List[List[int]]) -> int:
        graph = defaultdict(list)
        for a, b in edges:
            graph[a].append(b)
            graph[b].append(a)
        visited = set()
        count = 0
        for start in range(n):
            if start in visited:
                continue
            count += 1
            visited.add(start)
            stack = [start]
            while stack:
                node = stack.pop()
                for nb in graph[node]:
                    if nb not in visited:
                        visited.add(nb)
                        stack.append(nb)
        return count
""",
        walkthrough=[
            ["graph = defaultdict(list)", "An adjacency list: graph[x] is the list of x's friends. defaultdict(list) means a student with no friends just gives []."],
            ["for a, b in edges: graph[a].append(b); graph[b].append(a)", "Friendship is undirected, so record the edge in both directions."],
            ["visited = set(); count = 0", "visited remembers who already belongs to a counted circle."],
            ["for start in range(n):", "Try every student as a possible starting point, including ones with no edges."],
            ["if start in visited: continue", "Already part of a circle we counted. Skip."],
            ["count += 1", "An unvisited student means a circle we have not seen yet."],
            ["visited.add(start); stack = [start]", "Mark the start and begin an iterative DFS from it."],
            ["node = stack.pop()", "Take the most recently added student."],
            ["for nb in graph[node]: if nb not in visited: visited.add(nb); stack.append(nb)", "Every friend we haven't seen is in the same circle. Mark now so no one is pushed twice."],
            ["return count", "Each search wiped out one whole circle, so count is the number of circles."],
        ],
        approach="Build an adjacency list. For each student not yet visited, add one to the count and flood the whole circle with DFS so its members are never counted again.",
        complexity=["O(n + E)", "O(n + E)"],
        tests=[
            dict(args=[1, []], note="single student, no edges"),
            dict(args=[6, []], note="no friendships at all: n circles"),
            dict(args=[4, [[0, 1], [1, 2], [2, 3]]], note="one long chain"),
            dict(args=[4, [[3, 0]]], note="edge listed with the larger number first"),
            dict(args=[5, [[0, 1], [0, 2], [0, 3], [0, 4]]], note="star shape"),
            dict(args=[6, [[0, 1], [2, 3], [4, 5]]], note="three separate pairs"),
            dict(args=[5, [[0, 1], [1, 2], [2, 0], [3, 4]]], note="cycle plus a pair"),
            dict(args=[7, [[5, 6]]], note="only the last two are friends"),
        ],
        gen=_gen_components,
        brute="""class Solution:
    def count_groups(self, n, edges):
        parent = list(range(n))
        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        for a, b in edges:
            parent[find(a)] = find(b)
        return len({find(i) for i in range(n)})
""",
        guided=[
            dict(kind="mcq", q="How should you model this problem?",
                 options=["Students are nodes, friendships are undirected edges, circles are connected groups",
                          "Sort the edges and count pairs", "Students are edges, friendships are nodes", "Use a stack of students in order"],
                 answer=0, explain="Whenever things are linked to other things, think graph. A circle is exactly a *connected component*: the set of nodes you can reach from one node."),
            dict(kind="mcq", q="You run a DFS starting from student 0 and it marks students 0, 1 and 2. What do you now know?",
                 options=["There are 3 circles", "0, 1 and 2 form one complete circle", "Student 3 is in the same circle", "Nothing until all edges are sorted"],
                 answer=1, explain="A search reaches exactly the nodes connected to the start, which is the whole circle. So one search = one circle."),
            dict(kind="fill", q="Complete the outer loop that counts circles.",
                 code="for start in range(n):\n    if start in ___:\n        continue\n    count ___ 1\n    explore(start)   # marks the whole circle",
                 blanks=["visited", "+="], explain="Skip students who were already reached. Every remaining unvisited student starts a new circle."),
        ],
        mistake_hints={"wrong": "Did you add each edge in both directions? And did you loop over all n students, including those with no edges?",
                       "KeyError": "Use defaultdict(list) so students with no friends map to an empty list."},
    ),
    dict(
        id="gr-count-islands",
        title="Count the Islands on a Map",
        difficulty="Medium",
        tags=["Graph", "BFS", "DFS", "Matrix"],
        statement="""A satellite map is a grid of strings: `"1"` is land and `"0"` is water. An *island* is a group of land cells joined up, down, left or right (diagonals do not count). Everything outside the grid is water.

Return the number of islands.""",
        fn="num_islands",
        params=[("grid", "List[List[str]]")],
        ret="int",
        examples=[
            dict(args=[[["1", "1", "0", "0"], ["0", "1", "0", "1"], ["1", "0", "0", "1"]]], explain="Islands: {(0,0),(0,1),(1,1)}, {(1,3),(2,3)} and {(2,0)}."),
            dict(args=[[["1", "0", "1"], ["0", "1", "0"], ["1", "0", "1"]]], explain="Diagonal neighbors do not join, so each of the 5 land cells is its own island."),
            dict(args=[[["0", "0"], ["0", "0"]]], explain="No land at all."),
        ],
        constraints=["1 <= rows, cols <= 50", "grid[r][c] is \"0\" or \"1\""],
        hints=[
            "Each land cell is a node; its neighbors are the land cells directly above, below, left and right.",
            "This is the friend circle problem on a grid: count connected groups.",
            "Scan every cell. When you find land you have not visited, count it and BFS/DFS to mark the whole island.",
        ],
        solution="""class Solution:
    def num_islands(self, grid: List[List[str]]) -> int:
        rows, cols = len(grid), len(grid[0])
        visited = set()
        count = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] != "1" or (r, c) in visited:
                    continue
                count += 1
                visited.add((r, c))
                queue = deque([(r, c)])
                while queue:
                    cr, cc = queue.popleft()
                    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                        nr, nc = cr + dr, cc + dc
                        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1" and (nr, nc) not in visited:
                            visited.add((nr, nc))
                            queue.append((nr, nc))
        return count
""",
        walkthrough=[
            ["rows, cols = len(grid), len(grid[0])", "Grid size. r goes with rows, c with cols."],
            ["visited = set()", "Stores (r, c) tuples of land we have already assigned to an island."],
            ["for r in range(rows): for c in range(cols):", "Look at every cell once as a possible new island."],
            ["if grid[r][c] != \"1\" or (r, c) in visited: continue", "Water, or land that belongs to an island we already counted. Note the cells are strings, so compare with \"1\"."],
            ["count += 1", "Unvisited land: a new island."],
            ["visited.add((r, c)); queue = deque([(r, c)])", "Mark it and start a BFS. deque gives O(1) popleft; a list's pop(0) is O(n)."],
            ["cr, cc = queue.popleft()", "Take the oldest cell in the queue."],
            ["for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:", "The four directions: down, up, right, left."],
            ["if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == \"1\" and (nr, nc) not in visited:", "Check bounds FIRST so we never index outside the grid, then check it is unvisited land."],
            ["visited.add((nr, nc)); queue.append((nr, nc))", "Mark on push so the same cell is never queued twice."],
            ["return count", "Each BFS consumed one whole island."],
        ],
        approach="Treat the grid as a graph. Scan all cells; every unvisited land cell starts a new island, and a BFS from it marks every connected land cell so it is not counted again.",
        complexity=["O(rows x cols)", "O(rows x cols)"],
        tests=[
            dict(args=[[["1"]]], note="single land cell"),
            dict(args=[[["0"]]], note="single water cell"),
            dict(args=[[["1", "1", "1"], ["1", "1", "1"]]], note="all land: one island"),
            dict(args=[[["1", "0", "1", "0", "1"]]], note="single row, alternating"),
            dict(args=[[["1"], ["0"], ["1"], ["1"]]], note="single column"),
            dict(args=[[["1", "1", "1"], ["1", "0", "1"], ["1", "1", "1"]]], note="ring around a lake is one island"),
            dict(args=[[["0", "1", "0"], ["1", "0", "1"], ["0", "1", "0"]]], note="diagonal touching does not join"),
            dict(args=[[["1", "1", "0", "0", "0"], ["1", "1", "0", "0", "0"], ["0", "0", "1", "0", "0"], ["0", "0", "0", "1", "1"]]], note="three islands of different sizes"),
        ],
        gen=lambda r: [_rand_grid(r, ["0", "1"], [55, 45])],
        brute="""class Solution:
    def num_islands(self, grid):
        g = [row[:] for row in grid]
        R, C = len(g), len(g[0])
        def sink(r, c):
            if r < 0 or c < 0 or r >= R or c >= C or g[r][c] != "1":
                return
            g[r][c] = "0"
            sink(r + 1, c); sink(r - 1, c); sink(r, c + 1); sink(r, c - 1)
        n = 0
        for r in range(R):
            for c in range(C):
                if g[r][c] == "1":
                    n += 1
                    sink(r, c)
        return n
""",
        guided=[
            dict(kind="mcq", q="In this grid, which cells are the neighbors of cell (r, c)?",
                 options=["All 8 surrounding cells", "(r+1, c), (r-1, c), (r, c+1), (r, c-1) that are inside the grid",
                          "Only (r, c+1)", "Every cell in the same row"], answer=1,
                 explain="The statement says up, down, left and right only. Always bounds-check, since a cell on the edge has fewer neighbors."),
            dict(kind="mcq", q="You find unvisited land at (2, 3). What should you do?",
                 options=["count += 1, then BFS from it marking all connected land",
                          "count += 1 and move on", "BFS first, then decide whether to count", "Turn it into water and stop"],
                 answer=0, explain="Unvisited land can only be the first cell we see of a brand new island. The BFS marks the rest so the scan won't count them again."),
            dict(kind="fill", q="Fill in the neighbor check inside the BFS.",
                 code="nr, nc = cr + dr, cc + dc\nif 0 <= nr < ___ and 0 <= nc < cols and grid[nr][nc] == \"1\" and (nr, nc) not in ___:\n    visited.add((nr, nc))\n    queue.append((nr, nc))",
                 blanks=["rows", "visited"], explain="Bounds first (so the index is safe), then land, then not visited."),
        ],
        mistake_hints={"IndexError": "Check `0 <= nr < rows and 0 <= nc < cols` BEFORE reading grid[nr][nc]. Python allows grid[-1], so negatives silently wrap around instead of erroring.",
                       "wrong": "The cells are strings: compare with \"1\", not 1. Also make sure diagonals are not treated as neighbors.",
                       "TLE": "Mark cells visited when you add them to the queue, and use deque.popleft(), not list.pop(0)."},
    ),
    dict(
        id="gr-largest-island",
        title="Biggest Patch of Land",
        difficulty="Medium",
        tags=["Graph", "DFS", "BFS", "Matrix"],
        statement="""A field survey is a grid of integers: `1` is land and `0` is water. Land cells joined up, down, left or right form one island, and an island's *area* is how many cells it has.

Return the largest island area, or `0` if there is no land.""",
        fn="max_area",
        params=[("grid", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[1, 1, 0, 0], [0, 1, 0, 1], [1, 0, 1, 1]]], explain="Islands have areas 3, 3 and 1. The answer is 3."),
            dict(args=[[[0, 1, 1, 1], [0, 0, 1, 0], [1, 0, 0, 0]]], explain="The top right island has 4 cells."),
            dict(args=[[[0, 0, 0]]], explain="No land."),
        ],
        constraints=["1 <= rows, cols <= 50", "grid[r][c] is 0 or 1"],
        hints=[
            "This is island counting again, but now each search should return a size.",
            "A DFS on a cell can return 1 (for itself) plus the sizes it finds from its four neighbors.",
            "Keep a running maximum of the sizes returned by searches started from unvisited land.",
        ],
        solution="""class Solution:
    def max_area(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        visited = set()

        def dfs(r, c):
            if r < 0 or r >= rows or c < 0 or c >= cols:
                return 0
            if grid[r][c] == 0 or (r, c) in visited:
                return 0
            visited.add((r, c))
            return 1 + dfs(r + 1, c) + dfs(r - 1, c) + dfs(r, c + 1) + dfs(r, c - 1)

        best = 0
        for r in range(rows):
            for c in range(cols):
                best = max(best, dfs(r, c))
        return best
""",
        walkthrough=[
            ["visited = set()", "Cells already counted in some island."],
            ["def dfs(r, c):", "Returns the number of NEW land cells reachable from (r, c), including itself. Defined inside so it can see grid and visited."],
            ["if r < 0 or r >= rows or c < 0 or c >= cols: return 0", "Off the map counts as water: contributes nothing. This is the base case that stops the recursion."],
            ["if grid[r][c] == 0 or (r, c) in visited: return 0", "Water, or land already counted, adds nothing."],
            ["visited.add((r, c))", "Mark before recursing so neighbors don't come back and count this cell again."],
            ["return 1 + dfs(r + 1, c) + dfs(r - 1, c) + dfs(r, c + 1) + dfs(r, c - 1)", "This cell is 1, plus whatever each direction finds. The recursion spreads over the whole island."],
            ["for r ...: for c ...: best = max(best, dfs(r, c))", "Try every cell. Water and visited cells return 0 instantly, so this only really searches each island once."],
            ["return best", "The biggest area seen."],
        ],
        approach="Recursive DFS that returns the size of the island it explores. Start it from every cell and keep the maximum. A visited set guarantees each cell is counted once.",
        complexity=["O(rows x cols)", "O(rows x cols)"],
        tests=[
            dict(args=[[[1]]], note="single land cell"),
            dict(args=[[[0]]], note="single water cell"),
            dict(args=[[[1, 1], [1, 1]]], note="all land"),
            dict(args=[[[1, 0, 1, 0, 1, 0, 1]]], note="many islands of size 1"),
            dict(args=[[[1, 1, 1], [1, 0, 1], [1, 1, 1]]], note="ring of 8 around water"),
            dict(args=[[[1, 0], [0, 1]]], note="diagonal does not join"),
            dict(args=[[[0, 0, 0, 1], [1, 1, 0, 1], [1, 1, 0, 1], [0, 0, 0, 1]]], note="vertical strip of 4 versus block of 4"),
            dict(args=[[[1], [1], [1], [0], [1]]], note="single column"),
        ],
        gen=lambda r: [_rand_grid(r, [0, 1], [50, 50])],
        brute="""class Solution:
    def max_area(self, grid):
        R, C = len(grid), len(grid[0])
        seen = set()
        best = 0
        for r in range(R):
            for c in range(C):
                if grid[r][c] == 1 and (r, c) not in seen:
                    q = [(r, c)]; seen.add((r, c)); size = 0
                    while q:
                        a, b = q.pop(); size += 1
                        for x, y in ((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                            if 0 <= x < R and 0 <= y < C and grid[x][y] == 1 and (x, y) not in seen:
                                seen.add((x, y)); q.append((x, y))
                    best = max(best, size)
        return best
""",
        guided=[
            dict(kind="mcq", q="Compared with counting islands, what extra information does each search need to produce?",
                 options=["Nothing", "The number of cells it visited", "The coordinates of the top left cell", "Whether the island touches the border"],
                 answer=1, explain="Area is the number of cells in the island, which is exactly how many cells the search marks."),
            dict(kind="mcq", q="`dfs(r, c)` is called on a water cell. What should it return?",
                 options=["1", "0", "-1", "It should raise an error"], answer=1,
                 explain="Water adds no area. Returning 0 for water, out-of-bounds and visited cells lets the caller just add up all four directions."),
            dict(kind="fill", q="Complete the recursive step.",
                 code="visited.add((r, c))\nreturn ___ + dfs(r + 1, c) + dfs(r - 1, c) + dfs(r, c + 1) + dfs(r, c - ___)",
                 blanks=["1", "1"], explain="Count this cell (1) and add the areas found in all four directions."),
        ],
        mistake_hints={"RecursionError": "Deep recursion on a big island. Python's default limit is about 1000; switch to an explicit stack if needed.",
                       "wrong": "Mark the cell visited BEFORE recursing, or neighbors will count it again. Return 0 (not best) when there is no land.",
                       "IndexError": "Do the bounds check before reading grid[r][c]."},
    ),
    dict(
        id="gr-clone-network",
        title="Copy a Network of Nodes",
        difficulty="Medium",
        tags=["Graph", "BFS", "DFS", "Hash Map"],
        statement="""You get one node of a connected, undirected graph. Each `Node` has an integer `val` and a list `neighbors`. Build a **deep copy**: a brand new set of `Node` objects with the same values and the same connections. None of the nodes you return may be an object from the original graph.

Return the copy of the node you were given (or `None` if you were given `None`).

In the tests the graph is written as an adjacency list: entry `i` lists the neighbors of the node with value `i + 1`, and you receive node 1.""",
        fn="clone_graph",
        params=[("node", "Optional[Node]")],
        ret="Optional[Node]",
        examples=[
            dict(args=[[[2, 3], [1, 3], [1, 2, 4], [3]]], explain="A triangle 1-2-3 with node 4 hanging off node 3. The copy has the same links but all new objects."),
            dict(args=[[[]]], explain="A single node with no neighbors."),
            dict(args=[[]], explain="No graph: return None (shown as [])."),
        ],
        constraints=["0 <= number of nodes <= 100", "Node values are 1..n and unique", "No repeated edges, no self loops", "The graph is connected"],
        hints=[
            "You need to visit every node once, so this is a BFS or DFS.",
            "The hard part is connecting copies. When you meet a neighbor, how do you know whether its copy already exists?",
            "Keep a dict from original node to its copy. Create a copy the first time you see a node, and use the dict to wire up neighbors.",
        ],
        solution="""class Solution:
    def clone_graph(self, node: Optional['Node']) -> Optional['Node']:
        if node is None:
            return None
        copies = {node: Node(node.val)}
        queue = deque([node])
        while queue:
            cur = queue.popleft()
            for nb in cur.neighbors:
                if nb not in copies:
                    copies[nb] = Node(nb.val)
                    queue.append(nb)
                copies[cur].neighbors.append(copies[nb])
        return copies[node]
""",
        walkthrough=[
            ["if node is None: return None", "Empty graph: nothing to copy."],
            ["copies = {node: Node(node.val)}", "Maps each ORIGINAL node object to its NEW copy. It doubles as the visited set."],
            ["queue = deque([node])", "BFS over the original graph."],
            ["cur = queue.popleft()", "An original node whose copy exists but whose neighbor list is not filled yet."],
            ["for nb in cur.neighbors:", "Look at each original neighbor."],
            ["if nb not in copies: copies[nb] = Node(nb.val); queue.append(nb)", "First time we see nb: make its copy and schedule it so its own neighbors get wired later."],
            ["copies[cur].neighbors.append(copies[nb])", "Connect the copies: copy of cur points to copy of nb. Never append nb itself, that would link back into the original graph."],
            ["return copies[node]", "The copy of the node we were handed."],
        ],
        approach="BFS over the original graph with a dict original -> copy. Create each copy the first time a node is seen, and for every edge link the two copies.",
        complexity=["O(V + E)", "O(V)"],
        tests=[
            dict(args=[[]], note="empty graph"),
            dict(args=[[[]]], note="single node"),
            dict(args=[[[2], [1]]], note="two nodes"),
            dict(args=[[[2, 3], [1, 3], [1, 2]]], note="triangle (cycle)"),
            dict(args=[[[2], [1, 3], [2, 4], [3, 5], [4]]], note="path of 5"),
            dict(args=[[[2, 3, 4, 5], [1], [1], [1], [1]]], note="star centered at the start"),
            dict(args=[[[2], [1, 3, 4, 5], [2], [2], [2]]], note="star centered away from the start"),
            dict(args=[[[2, 3, 4], [1, 3, 4], [1, 2, 4], [1, 2, 3]]], note="complete graph on 4"),
        ],
        gen=_gen_clone,
        adapter="""def call(fn, adj):
    start = build_graph(adj)
    originals = set()
    stack = [start] if start is not None else []
    while stack:
        x = stack.pop()
        if id(x) in originals:
            continue
        originals.add(id(x))
        stack.extend(x.neighbors)
    keep = start
    result = fn(start)
    seen = set()
    stack = [result] if result is not None else []
    while stack:
        x = stack.pop()
        if id(x) in seen:
            continue
        seen.add(id(x))
        if id(x) in originals:
            raise ValueError(f"Node {x.val} in your answer is an object from the original graph. Create new Node objects for every node.")
        stack.extend(x.neighbors)
    return graph_values(result)
""",
        brute="""class Solution:
    def clone_graph(self, node):
        if node is None:
            return None
        made = {}
        def copy(n):
            if n.val in made:
                return made[n.val]
            c = Node(n.val)
            made[n.val] = c
            c.neighbors = [copy(x) for x in n.neighbors]
            return c
        return copy(node)
""",
        mistake_hints={"ValueError": "You returned or linked an original node. Every neighbor you append must come from your copies dict, not the original graph.",
                       "RecursionError": "Recursive copy without a map loops forever on cycles. Store the copy in the dict BEFORE visiting neighbors.",
                       "wrong": "Each edge should be added once per direction. Only append copies[nb] while processing cur, and don't also append in the other direction."},
    ),
    dict(
        id="gr-rotting-fruit",
        title="Spreading Mold in a Fruit Crate",
        difficulty="Medium",
        tags=["Graph", "BFS", "Matrix", "Multi-source BFS"],
        statement="""A crate is a grid where `0` is an empty slot, `1` is a fresh fruit and `2` is a moldy fruit. Every minute, each fresh fruit directly above, below, left or right of a moldy fruit becomes moldy.

Return the number of minutes until no fresh fruit is left. If some fresh fruit can never be reached, return `-1`. If there is no fresh fruit at the start, return `0`.""",
        fn="minutes_to_spoil",
        params=[("grid", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[2, 1, 0], [1, 1, 1], [0, 1, 1]]], explain="The mold spreads outward from the top left corner; the far corner (2,2) is the last to turn, after 4 minutes."),
            dict(args=[[[2, 1, 0], [0, 0, 1]]], explain="The fruit at (1,2) is cut off by empty slots, so -1."),
            dict(args=[[[0, 2]]], explain="No fresh fruit, so 0 minutes."),
        ],
        constraints=["1 <= rows, cols <= 10", "grid[r][c] is 0, 1 or 2"],
        hints=[
            "Mold spreads one step per minute in every direction at once. Which search moves out in rings of equal distance?",
            "Start BFS from ALL moldy fruits at the same time: put every one of them in the queue first.",
            "Process the queue one level (one minute) at a time, and count fresh fruit so you can tell at the end whether any are left.",
        ],
        solution="""class Solution:
    def minutes_to_spoil(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        queue = deque()
        fresh = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 2:
                    queue.append((r, c))
                elif grid[r][c] == 1:
                    fresh += 1
        minutes = 0
        while queue and fresh > 0:
            for _ in range(len(queue)):
                r, c = queue.popleft()
                for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:
                        grid[nr][nc] = 2
                        fresh -= 1
                        queue.append((nr, nc))
            minutes += 1
        return minutes if fresh == 0 else -1
""",
        walkthrough=[
            ["queue = deque(); fresh = 0", "The queue will hold moldy fruit whose neighbors still need checking; fresh counts what is left to spoil."],
            ["if grid[r][c] == 2: queue.append((r, c))", "Every moldy fruit is a starting point. This is called *multi-source BFS*: all sources start at minute 0 together."],
            ["elif grid[r][c] == 1: fresh += 1", "Count fresh fruit so we can detect unreachable ones at the end."],
            ["while queue and fresh > 0:", "Keep spreading while there is mold that can spread and fruit left to spoil. Stopping at fresh == 0 avoids counting an extra minute."],
            ["for _ in range(len(queue)):", "len(queue) is fixed at the start, so this processes exactly the fruit that went moldy in the previous minute: one BFS level."],
            ["if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1:", "In bounds and fresh."],
            ["grid[nr][nc] = 2; fresh -= 1; queue.append((nr, nc))", "It turns moldy now. Changing the grid doubles as marking it visited."],
            ["minutes += 1", "One whole level done = one minute passed."],
            ["return minutes if fresh == 0 else -1", "If any fresh fruit survived, the mold could never reach it."],
        ],
        approach="Multi-source BFS: start the queue with every moldy fruit and expand one level per minute, turning fresh neighbors moldy. Count levels until no fresh fruit remains; if fruit remains when the queue empties, return -1.",
        complexity=["O(rows x cols)", "O(rows x cols)"],
        tests=[
            dict(args=[[[0]]], note="single empty slot"),
            dict(args=[[[1]]], note="single fresh fruit, no mold: -1"),
            dict(args=[[[2]]], note="single moldy fruit: 0"),
            dict(args=[[[2, 1, 1, 1, 1]]], note="one row, spreads in a line"),
            dict(args=[[[2, 1, 1, 1, 2]]], note="two sources meet in the middle"),
            dict(args=[[[1, 1], [1, 1]]], note="fresh fruit but no mold anywhere"),
            dict(args=[[[2, 2], [2, 2]]], note="everything already moldy"),
            dict(args=[[[2, 0, 1], [0, 0, 0], [1, 0, 2]]], note="diagonals do not spread"),
            dict(args=[[[1, 1, 1], [1, 2, 1], [1, 1, 1]]], note="source in the middle"),
        ],
        gen=lambda r: [_rand_grid(r, [0, 1, 2], [25, 60, 15], 6)],
        brute="""class Solution:
    def minutes_to_spoil(self, grid):
        g = [row[:] for row in grid]
        R, C = len(g), len(g[0])
        t = 0
        while True:
            if not any(1 in row for row in g):
                return t
            new = [row[:] for row in g]
            changed = False
            for r in range(R):
                for c in range(C):
                    if g[r][c] == 1:
                        for x, y in ((r+1,c),(r-1,c),(r,c+1),(r,c-1)):
                            if 0 <= x < R and 0 <= y < C and g[x][y] == 2:
                                new[r][c] = 2; changed = True; break
            if not changed:
                return -1
            g = new
            t += 1
""",
        mistake_hints={"wrong": "Off by one? Stop the loop when fresh hits 0, or you count a final minute where nothing changed. Also return 0 when there was no fresh fruit.",
                       "TLE": "Put all moldy fruit in the queue at the start instead of running one BFS per moldy fruit."},
    ),
    dict(
        id="gr-gate-distance",
        title="Distance to the Nearest Exit",
        difficulty="Medium",
        tags=["Graph", "BFS", "Matrix", "Multi-source BFS"],
        statement="""A building floor is a grid of integers:

- `-1` is a wall,
- `0` is an exit,
- `2147483647` is an open room (think of it as infinity).

Overwrite every open room **in place** with the number of steps (up, down, left, right, never through walls) to its nearest exit. Rooms that cannot reach any exit keep the value `2147483647`. Return nothing.""",
        fn="fill_distances",
        params=[("rooms", "List[List[int]]")],
        ret="None",
        inplace=0,
        examples=[
            dict(args=[[[2147483647, 2147483647, 0], [2147483647, -1, 2147483647], [0, 2147483647, -1]]],
                 explain="Each room gets the distance to the closer exit; the top left corner is 2 steps from either one."),
            dict(args=[[[0, 2147483647, 2147483647]]], explain="Distances 1 and 2 along the row."),
            dict(args=[[[2147483647, -1, 0]]], explain="The left room is walled off, so it stays 2147483647."),
        ],
        constraints=["1 <= rows, cols <= 30", "Each cell is -1, 0 or 2147483647"],
        hints=[
            "Running a BFS from every room is slow. Can you flip the direction?",
            "Start one BFS from all exits at the same time (multi-source BFS).",
            "The first time BFS reaches a room is its shortest distance. Write it in and only expand cells that are still 2147483647.",
        ],
        solution="""class Solution:
    def fill_distances(self, rooms: List[List[int]]) -> None:
        INF = 2147483647
        rows, cols = len(rooms), len(rooms[0])
        queue = deque((r, c) for r in range(rows) for c in range(cols) if rooms[r][c] == 0)
        while queue:
            r, c = queue.popleft()
            for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and rooms[nr][nc] == INF:
                    rooms[nr][nc] = rooms[r][c] + 1
                    queue.append((nr, nc))
""",
        walkthrough=[
            ["INF = 2147483647", "Name the magic number so the code reads clearly."],
            ["queue = deque((r, c) for ... if rooms[r][c] == 0)", "Every exit starts in the queue at distance 0."],
            ["r, c = queue.popleft()", "BFS pops cells in order of distance, closest first."],
            ["if 0 <= nr < rows and 0 <= nc < cols and rooms[nr][nc] == INF:", "Only open rooms that have not been reached. Walls (-1), exits (0) and already-filled rooms fail this test."],
            ["rooms[nr][nc] = rooms[r][c] + 1", "One step farther than the cell we came from. Since BFS reaches cells in distance order, this first value is the shortest."],
            ["queue.append((nr, nc))", "Expand from this room later."],
        ],
        approach="Multi-source BFS from all exits at once. Each open room is filled the first time BFS reaches it, which is its shortest distance. Writing the distance also marks it visited.",
        complexity=["O(rows x cols)", "O(rows x cols)"],
        tests=[
            dict(args=[[[0]]], note="single exit"),
            dict(args=[[[-1]]], note="single wall"),
            dict(args=[[[2147483647]]], note="single room, no exit"),
            dict(args=[[[2147483647, 2147483647], [2147483647, 2147483647]]], note="no exits at all"),
            dict(args=[[[0, 2147483647, 2147483647, 2147483647, 0]]], note="two exits, middle room equally far"),
            dict(args=[[[0, -1, 2147483647]]], note="room blocked by a wall"),
            dict(args=[[[2147483647, 2147483647, 2147483647], [2147483647, 0, 2147483647], [2147483647, 2147483647, 2147483647]]], note="exit in the center"),
            dict(args=[[[0, 2147483647, -1], [-1, 2147483647, -1], [2147483647, 2147483647, 2147483647]]], note="winding path"),
        ],
        gen=lambda r: [_rand_grid(r, [-1, 0, 2147483647], [20, 10, 70], 6)],
        brute="""class Solution:
    def fill_distances(self, rooms):
        INF = 2147483647
        R, C = len(rooms), len(rooms[0])
        orig = [row[:] for row in rooms]
        for r in range(R):
            for c in range(C):
                if orig[r][c] != INF:
                    continue
                seen = {(r, c)}; q = [(r, c, 0)]; i = 0
                while i < len(q):
                    a, b, d = q[i]; i += 1
                    if orig[a][b] == 0:
                        rooms[r][c] = d; break
                    for x, y in ((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                        if 0 <= x < R and 0 <= y < C and orig[x][y] != -1 and (x, y) not in seen:
                            seen.add((x, y)); q.append((x, y, d + 1))
""",
        mistake_hints={"wrong": "Modify the rooms grid itself; the judge checks it after your function returns. Only expand cells equal to 2147483647.",
                       "TLE": "Don't BFS from every room. Put all exits in one queue and BFS once."},
    ),
    dict(
        id="gr-capture-regions",
        title="Capture the Enclosed Territory",
        difficulty="Medium",
        tags=["Graph", "DFS", "BFS", "Matrix"],
        statement="""A board holds `"X"` and `"O"` cells. A group of `"O"` cells joined up, down, left or right is **captured** if none of its cells is on the outer edge of the board. Change every captured `"O"` into `"X"`, **in place**. `"O"` groups that touch the edge stay as they are. Return nothing.""",
        fn="capture",
        params=[("board", "List[List[str]]")],
        ret="None",
        inplace=0,
        examples=[
            dict(args=[[["X", "X", "X", "X", "X"], ["X", "O", "X", "O", "X"], ["X", "O", "X", "X", "O"], ["X", "X", "X", "X", "X"]]],
                 explain="The two-cell group on the left and the single O at (1,3) are enclosed and flip. The O on the right edge stays."),
            dict(args=[[["O", "O"], ["O", "O"]]], explain="Every cell is on the edge, nothing changes."),
        ],
        constraints=["1 <= rows, cols <= 30", "Each cell is \"X\" or \"O\""],
        hints=[
            "Deciding whether a group is enclosed is awkward. It is easier to find the groups that are NOT enclosed.",
            "Any O that is connected to an edge O is safe. Start searches from the O cells on the border.",
            "Mark safe cells (for example with a temporary letter), then flip every remaining O to X and restore the safe ones.",
        ],
        solution="""class Solution:
    def capture(self, board: List[List[str]]) -> None:
        rows, cols = len(board), len(board[0])

        def mark_safe(r, c):
            stack = [(r, c)]
            while stack:
                r, c = stack.pop()
                if 0 <= r < rows and 0 <= c < cols and board[r][c] == "O":
                    board[r][c] = "S"
                    stack.extend([(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)])

        for r in range(rows):
            for c in range(cols):
                if r in (0, rows - 1) or c in (0, cols - 1):
                    mark_safe(r, c)
        for r in range(rows):
            for c in range(cols):
                if board[r][c] == "O":
                    board[r][c] = "X"
                elif board[r][c] == "S":
                    board[r][c] = "O"
""",
        walkthrough=[
            ["def mark_safe(r, c):", "Iterative DFS that turns every O connected to (r, c) into a temporary \"S\" (safe)."],
            ["if 0 <= r < rows and 0 <= c < cols and board[r][c] == \"O\":", "Check after popping: out of bounds, X, or already S cells are ignored. Changing to S marks it visited."],
            ["stack.extend([...4 neighbors...])", "Push all neighbors; invalid ones are filtered when popped."],
            ["if r in (0, rows - 1) or c in (0, cols - 1): mark_safe(r, c)", "Only start from border cells. Anything they can reach touches the edge through a chain of O's."],
            ["if board[r][c] == \"O\": board[r][c] = \"X\"", "An O that was not reached from the border is enclosed: capture it."],
            ["elif board[r][c] == \"S\": board[r][c] = \"O\"", "Restore the safe cells."],
        ],
        approach="Reverse the question: flood from every border O and mark what you reach as safe. Every O not marked is enclosed, so flip it; then turn the safe marks back into O.",
        complexity=["O(rows x cols)", "O(rows x cols)"],
        tests=[
            dict(args=[[["X"]]], note="single X"),
            dict(args=[[["O"]]], note="single O on the edge"),
            dict(args=[[["X", "X", "X"], ["X", "O", "X"], ["X", "X", "X"]]], note="one enclosed cell"),
            dict(args=[[["X", "O", "X"], ["X", "O", "X"], ["X", "X", "X"]]], note="middle O connected to the edge"),
            dict(args=[[["O", "O", "O"], ["O", "X", "O"], ["O", "O", "O"]]], note="ring of O on the edge"),
            dict(args=[[["X", "X", "X", "X", "X"], ["X", "O", "X", "O", "X"], ["X", "X", "X", "X", "X"]]], note="two separate enclosed cells"),
            dict(args=[[["X", "O", "X", "X"]]], note="single row: everything is on the edge"),
            dict(args=[[["X", "X", "X", "X"], ["X", "O", "O", "X"], ["X", "O", "X", "X"], ["X", "X", "O", "X"]]], note="diagonal neighbor of an edge O is still enclosed"),
        ],
        gen=lambda r: [_rand_grid(r, ["X", "O"], [55, 45], 6)],
        brute="""class Solution:
    def capture(self, board):
        R, C = len(board), len(board[0])
        seen = set()
        for r in range(R):
            for c in range(C):
                if board[r][c] == "O" and (r, c) not in seen:
                    comp = [(r, c)]; seen.add((r, c)); i = 0
                    while i < len(comp):
                        a, b = comp[i]; i += 1
                        for x, y in ((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                            if 0 <= x < R and 0 <= y < C and board[x][y] == "O" and (x, y) not in seen:
                                seen.add((x, y)); comp.append((x, y))
                    if not any(a in (0, R-1) or b in (0, C-1) for a, b in comp):
                        for a, b in comp:
                            board[a][b] = "X"
""",
        mistake_hints={"wrong": "Start your searches only from O cells on the border, and remember to turn the temporary marks back into O.",
                       "RecursionError": "A long snake of O cells makes recursive DFS too deep. Use an explicit stack."},
    ),
    dict(
        id="gr-two-coasts",
        title="Rain That Reaches Both Coasts",
        difficulty="Medium",
        tags=["Graph", "DFS", "BFS", "Matrix"],
        statement="""An island is a grid of land heights. The **west coast** ocean touches the top edge and the left edge; the **east coast** ocean touches the bottom edge and the right edge. Rain water on a cell can flow to a neighbor (up, down, left, right) whose height is **less than or equal to** the current cell's height. Water on an edge cell can flow straight into the ocean that touches that edge.

Return the coordinates `[r, c]` of every cell from which water can reach **both** oceans, in any order.""",
        fn="both_coasts",
        params=[("heights", "List[List[int]]")],
        ret="List[List[int]]",
        compare="unordered",
        examples=[
            dict(args=[[[1, 2, 3], [8, 9, 4], [7, 6, 5]]], explain="Seven cells qualify, including the peak 9 in the middle and the corners (0,2) and (2,0). Cells 1 and 2 on the top row are too low to drain east."),
            dict(args=[[[5]]], explain="A single cell touches all four edges."),
            dict(args=[[[3, 1], [1, 3]]], explain="(0,0) sits on the west edge and can flow down to (1,0), which is on the bottom (east) edge. The same works for every cell, so all four qualify."),
        ],
        constraints=["1 <= rows, cols <= 30", "0 <= heights[r][c] <= 10^5"],
        hints=[
            "Checking every cell with its own search is slow. Reverse the flow.",
            "Start from the ocean and walk UPHILL: from a cell you may move to a neighbor that is greater than or equal to it.",
            "Do one reverse search from all west-edge cells and one from all east-edge cells. The answer is the cells in both visited sets.",
        ],
        solution="""class Solution:
    def both_coasts(self, heights: List[List[int]]) -> List[List[int]]:
        rows, cols = len(heights), len(heights[0])

        def climb(starts):
            seen = set(starts)
            queue = deque(starts)
            while queue:
                r, c = queue.popleft()
                for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    nr, nc = r + dr, c + dc
                    if (0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen
                            and heights[nr][nc] >= heights[r][c]):
                        seen.add((nr, nc))
                        queue.append((nr, nc))
            return seen

        west = climb([(0, c) for c in range(cols)] + [(r, 0) for r in range(rows)])
        east = climb([(rows - 1, c) for c in range(cols)] + [(r, cols - 1) for r in range(rows)])
        return [[r, c] for r, c in west & east]
""",
        walkthrough=[
            ["def climb(starts):", "Multi-source BFS that returns every cell whose water can reach the ocean the starts touch."],
            ["seen = set(starts); queue = deque(starts)", "All edge cells of that ocean reach it directly. A set removes the corner that appears twice."],
            ["if ... heights[nr][nc] >= heights[r][c]:", "We walk backwards: water flows from the neighbor down into (r, c) only if the neighbor is at least as high."],
            ["west = climb(top row + left column)", "Cells that can drain into the west ocean."],
            ["east = climb(bottom row + right column)", "Cells that can drain into the east ocean."],
            ["return [[r, c] for r, c in west & east]", "Set intersection: cells in both. Order does not matter for this problem."],
        ],
        approach="Instead of letting water flow down from every cell, climb uphill from each ocean's edge with BFS. A cell drains to an ocean exactly when it is reachable by climbing from that ocean, so the answer is the intersection of the two reachable sets.",
        complexity=["O(rows x cols)", "O(rows x cols)"],
        tests=[
            dict(args=[[[1]]], note="single cell"),
            dict(args=[[[1, 2, 3]]], note="single row: every cell touches both"),
            dict(args=[[[3], [2], [1]]], note="single column"),
            dict(args=[[[2, 2], [2, 2]]], note="flat land: equal heights flow"),
            dict(args=[[[1, 1, 1], [1, 9, 1], [1, 1, 1]]], note="peak in the middle"),
            dict(args=[[[9, 9, 9], [9, 1, 9], [9, 9, 9]]], note="pit in the middle drains nowhere"),
            dict(args=[[[1, 2, 3, 4], [12, 13, 14, 5], [11, 16, 15, 6], [10, 9, 8, 7]]], note="spiral"),
            dict(args=[[[10, 1, 1], [1, 1, 1], [1, 1, 10]]], note="high corners"),
        ],
        gen=lambda r: [_rand_grid(r, [0, 1, 2, 3, 4, 5], [1] * 6, 6)],
        brute="""class Solution:
    def both_coasts(self, h):
        R, C = len(h), len(h[0])
        out = []
        for r in range(R):
            for c in range(C):
                seen = {(r, c)}; st = [(r, c)]; w = e = False
                while st:
                    a, b = st.pop()
                    if a == 0 or b == 0: w = True
                    if a == R - 1 or b == C - 1: e = True
                    for x, y in ((a+1,b),(a-1,b),(a,b+1),(a,b-1)):
                        if 0 <= x < R and 0 <= y < C and (x, y) not in seen and h[x][y] <= h[a][b]:
                            seen.add((x, y)); st.append((x, y))
                if w and e:
                    out.append([r, c])
        return out
""",
        mistake_hints={"wrong": "When climbing from the ocean, move to neighbors with height >= the current one (equal counts). Top + left edges are west, bottom + right are east.",
                       "TLE": "Two multi-source searches from the edges are enough. Don't search from every cell."},
    ),
    dict(
        id="gr-can-finish",
        title="Can You Finish Every Course?",
        difficulty="Medium",
        tags=["Graph", "Topological Sort", "BFS"],
        statement="""There are `n` courses numbered `0` to `n - 1`. Each pair `[a, b]` in `prereqs` means you must finish course `b` before you can take course `a`.

Return `True` if it is possible to finish every course, and `False` otherwise.""",
        fn="can_finish",
        params=[("n", "int"), ("prereqs", "List[List[int]]")],
        ret="bool",
        examples=[
            dict(args=[3, [[1, 0], [2, 1]]], explain="Take 0, then 1, then 2."),
            dict(args=[2, [[1, 0], [0, 1]]], explain="Each course waits for the other: impossible."),
            dict(args=[4, []], explain="No prerequisites."),
        ],
        constraints=["1 <= n <= 2000", "0 <= len(prereqs) <= 5000", "a != b", "No pair appears twice."],
        hints=[
            "Model courses as nodes and each prerequisite as a directed edge b -> a.",
            "When is it impossible? Think about courses that wait on each other in a loop.",
            "Kahn's algorithm: repeatedly take a course with no remaining prerequisites. If you can take all n, the answer is True.",
        ],
        solution="""class Solution:
    def can_finish(self, n: int, prereqs: List[List[int]]) -> bool:
        graph = defaultdict(list)
        indeg = [0] * n
        for a, b in prereqs:
            graph[b].append(a)
            indeg[a] += 1
        queue = deque(i for i in range(n) if indeg[i] == 0)
        taken = 0
        while queue:
            course = queue.popleft()
            taken += 1
            for nxt in graph[course]:
                indeg[nxt] -= 1
                if indeg[nxt] == 0:
                    queue.append(nxt)
        return taken == n
""",
        walkthrough=[
            ["graph[b].append(a)", "Edge b -> a: finishing b unlocks progress on a. Watch the order, the pair is [a, b]."],
            ["indeg[a] += 1", "indeg[a] = how many prerequisites a still waits on."],
            ["queue = deque(i for i in range(n) if indeg[i] == 0)", "Courses you can take right now."],
            ["course = queue.popleft(); taken += 1", "Take a course."],
            ["for nxt in graph[course]: indeg[nxt] -= 1", "Every course that needed it has one fewer blocker."],
            ["if indeg[nxt] == 0: queue.append(nxt)", "All its prerequisites are done, so it is available."],
            ["return taken == n", "Courses on a cycle never reach 0 and are never taken."],
        ],
        approach="Topological sort with Kahn's algorithm. Count each course's prerequisites, repeatedly take courses with zero remaining, and see whether every course gets taken. Any leftover course is stuck in a cycle.",
        complexity=["O(n + P)", "O(n + P)"],
        tests=[
            dict(args=[1, []], note="single course"),
            dict(args=[2, [[0, 1]]], note="one prerequisite"),
            dict(args=[3, [[0, 1], [1, 2], [2, 0]]], note="cycle of three"),
            dict(args=[4, [[1, 0], [2, 0], [3, 1], [3, 2]]], note="diamond, no cycle"),
            dict(args=[5, [[1, 0], [2, 1], [3, 4], [4, 3]]], note="cycle in one part only"),
            dict(args=[6, [[5, 4], [4, 3], [3, 2], [2, 1], [1, 0]]], note="long chain"),
            dict(args=[3, [[1, 0], [2, 0], [0, 2]]], note="cycle including the root"),
            dict(args=[5, []], note="no prerequisites, several courses"),
        ],
        gen=_gen_prereqs,
        brute="""class Solution:
    def can_finish(self, n, prereqs):
        g = [[] for _ in range(n)]
        for a, b in prereqs:
            g[b].append(a)
        state = [0] * n
        def has_cycle(u):
            state[u] = 1
            for v in g[u]:
                if state[v] == 1 or (state[v] == 0 and has_cycle(v)):
                    return True
            state[u] = 2
            return False
        return not any(state[u] == 0 and has_cycle(u) for u in range(n))
""",
        mistake_hints={"wrong": "Check the edge direction: [a, b] means b comes first, so the edge is b -> a and a's in-degree goes up.",
                       "TLE": "Use a deque and an in-degree array. Rescanning all courses every round is O(n^2)."},
    ),
    dict(
        id="gr-course-order",
        title="Plan a Valid Course Order",
        difficulty="Medium",
        tags=["Graph", "Topological Sort", "BFS"],
        statement="""There are `n` courses numbered `0` to `n - 1`. Each pair `[a, b]` in `prereqs` means course `b` must be taken before course `a`.

Return a list of all `n` courses in an order you could take them. If several orders work, any one is accepted. If it is impossible to take all courses, return an empty list.""",
        fn="course_order",
        params=[("n", "int"), ("prereqs", "List[List[int]]")],
        ret="List[int]",
        compare="checker",
        checker="""def check(args, got, expected):
    n, pre = args
    if expected == []:
        return True if got == [] else "There is a cycle in the prerequisites, so no order works. Return []."
    if not isinstance(got, list) or len(got) != n:
        return f"Return all {n} courses exactly once."
    try:
        if sorted(got) != list(range(n)):
            return f"Return every course 0..{n - 1} exactly once."
    except TypeError:
        return "Return a list of course numbers."
    pos = {c: i for i, c in enumerate(got)}
    for a, b in pre:
        if pos[b] > pos[a]:
            return f"Course {b} must come before course {a}."
    return True
""",
        examples=[
            dict(args=[4, [[2, 0], [1, 2], [3, 0]]], explain="0 must come before 2 and 3, and 2 before 1. [0, 2, 3, 1] is one valid order; [0, 3, 2, 1] is also accepted."),
            dict(args=[2, [[0, 1], [1, 0]]], explain="A cycle, so []."),
            dict(args=[1, []], explain="Just course 0."),
        ],
        constraints=["1 <= n <= 2000", "0 <= len(prereqs) <= 5000", "a != b", "No pair appears twice."],
        hints=[
            "This is the previous problem, but you must record the order you took courses in.",
            "In Kahn's algorithm, the order you pop courses from the queue is already a valid order.",
            "If the recorded order has fewer than n courses, there was a cycle: return [].",
        ],
        solution="""class Solution:
    def course_order(self, n: int, prereqs: List[List[int]]) -> List[int]:
        graph = defaultdict(list)
        indeg = [0] * n
        for a, b in prereqs:
            graph[b].append(a)
            indeg[a] += 1
        queue = deque(i for i in range(n) if indeg[i] == 0)
        order = []
        while queue:
            course = queue.popleft()
            order.append(course)
            for nxt in graph[course]:
                indeg[nxt] -= 1
                if indeg[nxt] == 0:
                    queue.append(nxt)
        return order if len(order) == n else []
""",
        walkthrough=[
            ["graph[b].append(a); indeg[a] += 1", "Edge b -> a and a's count of unfinished prerequisites."],
            ["queue = deque(i for i in range(n) if indeg[i] == 0)", "Start with courses that need nothing."],
            ["order.append(course)", "Popping a course means all its prerequisites are already in `order`, so appending it keeps the order valid."],
            ["indeg[nxt] -= 1; if indeg[nxt] == 0: queue.append(nxt)", "Unlock courses whose last prerequisite was just taken."],
            ["return order if len(order) == n else []", "A short order means some courses were stuck on a cycle."],
        ],
        approach="Kahn's topological sort: start with courses that have no prerequisites, take them one at a time, and unlock courses whose prerequisites are all taken. The pop order is the answer; if it misses courses, there is a cycle.",
        complexity=["O(n + P)", "O(n + P)"],
        tests=[
            dict(args=[2, [[1, 0]]], note="one prerequisite"),
            dict(args=[3, []], note="no prerequisites: any order"),
            dict(args=[3, [[0, 1], [1, 2], [2, 0]]], note="cycle: return []"),
            dict(args=[3, [[0, 1], [0, 2]]], note="course 0 needs both others"),
            dict(args=[5, [[1, 0], [2, 1], [3, 2], [4, 3]]], note="single chain, only one order"),
            dict(args=[4, [[1, 0], [2, 3], [3, 2]]], note="cycle in a separate part"),
            dict(args=[6, [[5, 0], [5, 1], [4, 2], [4, 3], [0, 4]]], note="layered dependencies"),
            dict(args=[2, [[0, 1]]], note="higher number comes first"),
        ],
        gen=_gen_prereqs,
        brute="""class Solution:
    def course_order(self, n, prereqs):
        g = [[] for _ in range(n)]
        for a, b in prereqs:
            g[b].append(a)
        state = [0] * n
        out = []
        def visit(u):
            state[u] = 1
            for v in g[u]:
                if state[v] == 1:
                    return False
                if state[v] == 0 and not visit(v):
                    return False
            state[u] = 2
            out.append(u)
            return True
        for u in range(n):
            if state[u] == 0 and not visit(u):
                return []
        return out[::-1]
""",
        mistake_hints={"wrong": "Return [] when there is a cycle (your order has fewer than n courses). Edge direction: [a, b] means b before a."},
    ),
    dict(
        id="gr-extra-cable",
        title="Find the Extra Cable",
        difficulty="Medium",
        tags=["Graph", "Union Find", "DFS"],
        statement="""A network of `n` computers, labeled `1` to `n`, was wired as a tree (connected, no loops). Then one extra cable was added between two computers that were not already directly connected, creating exactly one loop. `edges` lists all `n` cables.

Return the cable you could remove so the network becomes a tree again. If several cables would work, return the one that appears **last** in `edges`.""",
        fn="extra_cable",
        params=[("n", "int"), ("edges", "List[List[int]]")],
        ret="List[int]",
        examples=[
            dict(args=[3, [[1, 3], [2, 3], [1, 2]]], explain="All three cables are on the loop; [1, 2] is listed last."),
            dict(args=[5, [[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]], explain="The loop is 1-2-3-4-1. Of those cables, [1, 4] comes last."),
        ],
        constraints=["3 <= n <= 1000", "len(edges) == n", "edges[i] = [a, b] with 1 <= a < b <= n", "No repeated cables; the graph is connected."],
        hints=[
            "Add cables one at a time. Which cable is the first one that connects two computers that were ALREADY connected?",
            "That cable closes the loop, and every earlier cable on the loop came before it, so it is the last loop cable in the list.",
            "Union-find (disjoint set) answers \"are these already connected?\" in nearly O(1) per cable.",
        ],
        solution="""class Solution:
    def extra_cable(self, n: int, edges: List[List[int]]) -> List[int]:
        parent = list(range(n + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return [a, b]
            parent[ra] = rb
        return []
""",
        walkthrough=[
            ["parent = list(range(n + 1))", "Union-find: every computer starts as its own group, its own *root*. Size n + 1 because labels start at 1."],
            ["def find(x):", "Follow parent links up to the root, which names x's group."],
            ["parent[x] = parent[parent[x]]", "Path compression (halving): point x at its grandparent while walking up, so future finds are shorter."],
            ["ra, rb = find(a), find(b)", "Which group is each end of the cable in?"],
            ["if ra == rb: return [a, b]", "Same group already: this cable adds a second route, so it closes the loop. It is the last loop cable in the list."],
            ["parent[ra] = rb", "Different groups: the cable merges them (a *union*)."],
        ],
        approach="Process cables in order with union-find. The first cable whose two ends are already in the same group closes the loop, and it is the latest loop cable in the list, so return it.",
        complexity=["O(n * a(n)) (about O(n))", "O(n)"],
        tests=[
            dict(args=[3, [[1, 2], [2, 3], [1, 3]]], note="triangle, last listed"),
            dict(args=[4, [[1, 2], [3, 4], [2, 3], [1, 4]]], note="square, closing cable last"),
            dict(args=[4, [[1, 4], [1, 2], [2, 3], [3, 4]]], note="loop closed by the final cable"),
            dict(args=[5, [[1, 2], [1, 3], [2, 3], [3, 4], [4, 5]]], note="loop closes early, tree edges after"),
            dict(args=[6, [[1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [1, 6]]], note="loop through every node"),
            dict(args=[5, [[4, 5], [1, 2], [1, 5], [2, 4], [3, 4]]], note="loop cable not last in list"),
            dict(args=[3, [[2, 3], [1, 3], [1, 2]]], note="different listing order"),
            dict(args=[7, [[1, 2], [1, 3], [2, 4], [2, 5], [3, 6], [3, 7], [6, 7]]], note="loop deep in a tree"),
        ],
        gen=_gen_redundant,
        brute="""class Solution:
    def extra_cable(self, n, edges):
        for skip in range(len(edges) - 1, -1, -1):
            g = {i: [] for i in range(1, n + 1)}
            for i, (a, b) in enumerate(edges):
                if i != skip:
                    g[a].append(b); g[b].append(a)
            seen = {1}; st = [1]
            while st:
                u = st.pop()
                for v in g[u]:
                    if v not in seen:
                        seen.add(v); st.append(v)
            if len(seen) == n:
                return edges[skip]
""",
        mistake_hints={"IndexError": "Labels go from 1 to n, so the parent list needs n + 1 slots.",
                       "wrong": "Return the first cable whose ends already share a root. Compare roots (find(a) == find(b)), not the raw labels."},
    ),
    dict(
        id="gr-is-tree",
        title="Is This Network a Tree?",
        difficulty="Medium",
        tags=["Graph", "Union Find", "DFS", "BFS"],
        statement="""You have `n` nodes labeled `0` to `n - 1` and a list of undirected `edges`. Return `True` if these edges form a single **tree**: everything is connected and there are no loops. Otherwise return `False`.""",
        fn="is_tree",
        params=[("n", "int"), ("edges", "List[List[int]]")],
        ret="bool",
        examples=[
            dict(args=[5, [[1, 0], [1, 2], [2, 3], [2, 4]]], explain="4 edges for 5 nodes, all connected, no loop."),
            dict(args=[4, [[0, 1], [1, 2], [2, 0], [2, 3]]], explain="0-1-2-0 is a loop."),
            dict(args=[4, [[0, 1], [2, 3]]], explain="Two separate pieces."),
        ],
        constraints=["1 <= n <= 2000", "0 <= len(edges) <= 5000", "No self loops or repeated edges."],
        hints=[
            "Count first: how many edges does a tree with n nodes have?",
            "A tree has exactly n - 1 edges. With exactly n - 1 edges, being connected is enough.",
            "Check len(edges) == n - 1, then BFS from node 0 and see whether you reach all n nodes.",
        ],
        solution="""class Solution:
    def is_tree(self, n: int, edges: List[List[int]]) -> bool:
        if len(edges) != n - 1:
            return False
        graph = defaultdict(list)
        for a, b in edges:
            graph[a].append(b)
            graph[b].append(a)
        seen = {0}
        queue = deque([0])
        while queue:
            node = queue.popleft()
            for nb in graph[node]:
                if nb not in seen:
                    seen.add(nb)
                    queue.append(nb)
        return len(seen) == n
""",
        walkthrough=[
            ["if len(edges) != n - 1: return False", "Fewer edges cannot connect everything; more edges must create a loop."],
            ["graph = defaultdict(list) ...", "Undirected adjacency list."],
            ["seen = {0}; queue = deque([0])", "BFS from any node, 0 is convenient."],
            ["if nb not in seen: seen.add(nb); queue.append(nb)", "Standard BFS marking."],
            ["return len(seen) == n", "n - 1 edges plus connected means no room for a loop, so it is a tree."],
        ],
        approach="A graph is a tree exactly when it has n - 1 edges and is connected. Check the count, then BFS from node 0 and confirm every node is reached.",
        complexity=["O(n + E)", "O(n + E)"],
        tests=[
            dict(args=[1, []], note="single node is a tree"),
            dict(args=[2, []], note="two nodes, no edge: disconnected"),
            dict(args=[2, [[0, 1]]], note="one edge"),
            dict(args=[3, [[0, 1], [1, 2], [2, 0]]], note="triangle: loop"),
            dict(args=[4, [[0, 1], [1, 0], [2, 3]]], note="n - 1 edges but a duplicate pair and disconnected"),
            dict(args=[4, [[0, 1], [2, 3], [1, 2]]], note="path in shuffled order"),
            dict(args=[5, [[0, 1], [1, 2], [2, 0], [3, 4]]], note="right edge count, loop plus separate piece"),
            dict(args=[4, [[3, 2], [2, 1], [1, 0]]], note="path written backwards"),
        ],
        gen=_gen_tree_check,
        brute="""class Solution:
    def is_tree(self, n, edges):
        parent = list(range(n))
        def find(x):
            while parent[x] != x:
                x = parent[x]
            return x
        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return False
            parent[ra] = rb
        return len({find(i) for i in range(n)}) == 1
""",
        mistake_hints={"wrong": "Both conditions matter: exactly n - 1 edges AND connected. A single node with no edges is a tree."},
    ),
    dict(
        id="gr-ratio-queries",
        title="Answer Ratio Questions",
        difficulty="Medium",
        tags=["Graph", "BFS", "DFS"],
        statement="""You know some exchange rates. `pairs[i] = [a, b]` together with `rates[i]` means `a / b = rates[i]`, where `a` and `b` are variable names. All rates are positive.

For each query `[x, y]` in `queries`, return the value of `x / y` if it can be worked out from the known rates, and `-1.0` otherwise. A variable that never appears in `pairs` is unknown, so any query that uses it gives `-1.0` (even `x / x`).""",
        fn="answer_ratios",
        params=[("pairs", "List[List[str]]"), ("rates", "List[float]"), ("queries", "List[List[str]]")],
        ret="List[float]",
        compare="float",
        examples=[
            dict(args=[[["usd", "eur"], ["eur", "gbp"]], [2.0, 4.0], [["usd", "gbp"], ["gbp", "usd"], ["usd", "yen"], ["eur", "eur"]]],
                 explain="usd/gbp = 2 * 4 = 8, gbp/usd = 1/8, yen is unknown, eur/eur = 1."),
            dict(args=[[["a", "b"]], [0.5], [["b", "a"], ["a", "c"]]], explain="b/a = 1 / 0.5 = 2; c is unknown."),
        ],
        constraints=["1 <= len(pairs) <= 20", "0 < rates[i] <= 20", "1 <= len(queries) <= 20", "Variable names are short lowercase strings.", "The known rates never contradict each other."],
        hints=[
            "Draw it: each variable is a node, and a / b = k is an edge a -> b with weight k, plus b -> a with weight 1/k.",
            "x / y is the product of the weights along any path from x to y.",
            "For each query, BFS or DFS from x carrying the running product until you reach y.",
        ],
        solution="""class Solution:
    def answer_ratios(self, pairs: List[List[str]], rates: List[float], queries: List[List[str]]) -> List[float]:
        graph = defaultdict(list)
        for (a, b), k in zip(pairs, rates):
            graph[a].append((b, k))
            graph[b].append((a, 1.0 / k))
        out = []
        for x, y in queries:
            if x not in graph or y not in graph:
                out.append(-1.0)
                continue
            seen = {x}
            queue = deque([(x, 1.0)])
            answer = -1.0
            while queue:
                node, value = queue.popleft()
                if node == y:
                    answer = value
                    break
                for nb, k in graph[node]:
                    if nb not in seen:
                        seen.add(nb)
                        queue.append((nb, value * k))
            out.append(answer)
        return out
""",
        walkthrough=[
            ["graph[a].append((b, k)); graph[b].append((a, 1.0 / k))", "Weighted edges in both directions: a / b = k means b / a = 1 / k."],
            ["if x not in graph or y not in graph: out.append(-1.0)", "Unknown variable. Checking `in graph` instead of using graph[x] avoids defaultdict creating empty entries."],
            ["queue = deque([(x, 1.0)])", "Each item carries a node and the value x / node. x / x = 1."],
            ["if node == y: answer = value; break", "We reached y: value is x / y."],
            ["queue.append((nb, value * k))", "x / nb = (x / node) * (node / nb). Multiply as you walk."],
            ["out.append(answer)", "Stays -1.0 if y was not reachable (different groups of variables)."],
        ],
        approach="Build a weighted graph where a / b = k gives edges a -> b (k) and b -> a (1/k). For each query, BFS from x multiplying weights along the way; reaching y gives x / y.",
        complexity=["O(Q x (V + E))", "O(V + E)"],
        tests=[
            dict(args=[[["a", "b"]], [2.0], [["a", "b"]]], note="direct rate"),
            dict(args=[[["a", "b"]], [2.0], [["b", "a"]]], note="reversed rate"),
            dict(args=[[["a", "b"]], [2.0], [["a", "a"], ["z", "z"]]], note="same variable, known and unknown"),
            dict(args=[[["a", "b"], ["c", "d"]], [2.0, 3.0], [["a", "d"]]], note="two separate groups"),
            dict(args=[[["a", "b"], ["b", "c"], ["c", "d"]], [2.0, 3.0, 4.0], [["a", "d"], ["d", "a"]]], note="long chain"),
            dict(args=[[["x", "y"]], [0.25], [["y", "x"], ["x", "q"]]], note="fraction rate and unknown"),
            dict(args=[[["a", "b"], ["a", "c"]], [2.0, 6.0], [["b", "c"], ["c", "b"]]], note="through a shared variable"),
            dict(args=[[["ab", "cd"]], [5.0], [["ab", "cd"], ["cd", "ab"], ["a", "b"]]], note="multi-letter names"),
        ],
        gen=_gen_division,
        brute="""class Solution:
    def answer_ratios(self, pairs, rates, queries):
        names = sorted({v for p in pairs for v in p})
        r = {}
        for v in names:
            r[(v, v)] = 1.0
        for (a, b), k in zip(pairs, rates):
            r[(a, b)] = k; r[(b, a)] = 1.0 / k
        for m in names:
            for i in names:
                for j in names:
                    if (i, m) in r and (m, j) in r and (i, j) not in r:
                        r[(i, j)] = r[(i, m)] * r[(m, j)]
        return [r.get((x, y), -1.0) for x, y in queries]
""",
        mistake_hints={"wrong": "Remember the reverse edge with weight 1 / k, and return -1.0 for a variable that never appeared, even for x / x.",
                       "KeyError": "Check `x in graph` before reading graph[x]."},
    ),
    dict(
        id="gr-board-race",
        title="Fewest Rolls on a Chutes Board",
        difficulty="Medium",
        tags=["Graph", "BFS", "Matrix"],
        statement="""A square `n x n` board has squares numbered `1` to `n*n`, starting at the **bottom left** and snaking: the bottom row goes left to right, the row above goes right to left, and so on, alternating.

You start on square `1`. Each turn you roll a die and move from square `s` to any square from `s + 1` to `min(s + 6, n*n)` (you choose the roll). If the square you land on has `board[r][c] != -1`, you are immediately carried to square `board[r][c]` (a chute or a ladder). You only follow one chute or ladder per turn, even if it lands on another one.

Return the fewest turns to reach square `n*n`, or `-1` if it is impossible. Squares `1` and `n*n` never have chutes or ladders.""",
        fn="fewest_rolls",
        params=[("board", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[-1, -1, -1], [-1, -1, -1], [-1, -1, -1]]], explain="Squares 1..9. From 1 you can reach at most 7, and from 7 you can reach 9: 2 turns."),
            dict(args=[[[-1, -1], [-1, 4]]], explain="Bottom row is squares 1, 2. Rolling from 1 reaches 4 directly: 1 turn."),
            dict(args=[[[-1, -1, -1], [-1, -1, -1], [-1, 9, -1]]], explain="Square 2 (bottom middle) has a ladder to 9. Roll a 1: one turn."),
        ],
        constraints=["2 <= n <= 20", "board[r][c] is -1 or between 2 and n*n", "Squares 1 and n*n hold -1"],
        hints=[
            "Every roll costs one turn. Fewest equal-cost steps means BFS over squares.",
            "Write a helper that turns a square number into (row, col). Row counts up from the bottom, and odd rows from the bottom are reversed.",
            "From square s, the neighbors are s+1..s+6, each replaced by its ladder or chute destination if it has one.",
        ],
        solution="""class Solution:
    def fewest_rolls(self, board: List[List[int]]) -> int:
        n = len(board)
        target = n * n

        def cell(s):
            q, rem = divmod(s - 1, n)
            row = n - 1 - q
            col = rem if q % 2 == 0 else n - 1 - rem
            return row, col

        seen = {1}
        queue = deque([1])
        turns = 0
        while queue:
            for _ in range(len(queue)):
                s = queue.popleft()
                if s == target:
                    return turns
                for nxt in range(s + 1, min(s + 6, target) + 1):
                    r, c = cell(nxt)
                    dest = board[r][c] if board[r][c] != -1 else nxt
                    if dest not in seen:
                        seen.add(dest)
                        queue.append(dest)
            turns += 1
        return -1
""",
        walkthrough=[
            ["def cell(s):", "Convert a square number to grid coordinates."],
            ["q, rem = divmod(s - 1, n)", "Use 0-based numbering: q is which row from the bottom, rem the position within that row."],
            ["row = n - 1 - q", "Rows in the list go top to bottom, but squares count from the bottom."],
            ["col = rem if q % 2 == 0 else n - 1 - rem", "Even rows from the bottom run left to right, odd rows run right to left."],
            ["seen = {1}; queue = deque([1]); turns = 0", "BFS over square numbers starting at 1."],
            ["for _ in range(len(queue)):", "Process one level = all squares reachable in exactly `turns` turns."],
            ["if s == target: return turns", "BFS reaches the last square first by the fewest turns."],
            ["dest = board[r][c] if board[r][c] != -1 else nxt", "Follow a chute or ladder once if there is one."],
            ["if dest not in seen: seen.add(dest); queue.append(dest)", "Mark the square we actually end the turn on."],
            ["return -1", "Every reachable square explored without hitting the target."],
        ],
        approach="BFS over squares. Each square's neighbors are the next six squares, each replaced by its chute or ladder destination. Count BFS levels until square n*n is popped.",
        complexity=["O(n^2)", "O(n^2)"],
        tests=[
            dict(args=[[[-1, -1], [-1, -1]]], note="2 x 2 with nothing: one turn"),
            dict(args=[[[-1, -1, -1, -1], [-1, -1, -1, -1], [-1, -1, -1, -1], [-1, -1, -1, -1]]], note="plain 4 x 4"),
            dict(args=[[[-1, -1, -1], [-1, -1, -1], [-1, -1, -1]]], note="plain 3 x 3"),
            dict(args=[[[-1, -1, -1, -1], [-1, -1, -1, -1], [-1, -1, -1, -1], [-1, 16, -1, -1]]], note="ladder straight to the end"),
            dict(args=[[[-1, -1, -1, -1, -1, -1, -1], [-1, 2, 2, 2, 2, 2, 2], [-1, -1, -1, -1, -1, -1, -1], [-1, -1, -1, -1, -1, -1, -1], [-1, -1, -1, -1, -1, -1, -1], [-1, -1, -1, -1, -1, -1, -1], [-1, -1, -1, -1, -1, -1, -1]]], note="a full row of chutes blocks every route: -1"),
            dict(args=[[[-1, -1, -1], [-1, 9, 8], [-1, 8, 9]]], note="several ladders, the best one wins"),
            dict(args=[[[-1, -1, -1, -1, -1], [-1, -1, -1, -1, -1], [-1, -1, -1, -1, -1], [-1, 2, -1, -1, -1], [-1, -1, -1, -1, -1]]], note="a chute back to the start area"),
            dict(args=[[[-1, 2, -1], [-1, -1, -1], [-1, -1, -1]]], note="chute from near the end back to 2"),
        ],
        gen=_gen_board,
        brute="""class Solution:
    def fewest_rolls(self, board):
        n = len(board); T = n * n
        def jump(s):
            q, rem = divmod(s - 1, n)
            r = n - 1 - q; c = rem if q % 2 == 0 else n - 1 - rem
            return board[r][c] if board[r][c] != -1 else s
        INF = float("inf")
        d = [INF] * (T + 1); d[1] = 0
        changed = True
        while changed:
            changed = False
            for s in range(1, T + 1):
                if d[s] == INF:
                    continue
                for t in range(s + 1, min(s + 6, T) + 1):
                    j = jump(t)
                    if d[s] + 1 < d[j]:
                        d[j] = d[s] + 1; changed = True
        return d[T] if d[T] < INF else -1
""",
        mistake_hints={"wrong": "Most bugs are in the square-to-cell conversion. Count rows from the bottom and flip the column on every other row. Also follow only one chute or ladder per turn.",
                       "IndexError": "Square s maps to divmod(s - 1, n), not divmod(s, n)."},
    ),
    dict(
        id="gr-word-steps",
        title="Shortest Word Chain",
        difficulty="Hard",
        tags=["Graph", "BFS", "String", "Hash Map"],
        statement="""You want to turn `start` into `goal` by changing **one letter at a time**. Every word you pass through after `start` (including `goal`) must be in the list `words`. All words have the same length.

Return the number of words in the shortest chain from `start` to `goal`, counting both ends. Return `0` if no chain exists.""",
        fn="chain_length",
        params=[("start", "str"), ("goal", "str"), ("words", "List[str]")],
        ret="int",
        examples=[
            dict(args=["cold", "warm", ["cord", "card", "ward", "warm", "worm", "word", "wore"]], explain="cold -> cord -> card -> ward -> warm has 5 words."),
            dict(args=["cat", "dog", ["cot", "cog", "dot"]], explain="dog is not in the list, so 0."),
            dict(args=["hit", "hot", ["hot"]], explain="One change: 2 words."),
        ],
        constraints=["1 <= len(start) <= 6", "len(goal) == len(start), goal != start", "1 <= len(words) <= 1000", "All words are lowercase and the same length; no duplicates."],
        hints=[
            "Each word is a node, and two words are linked if they differ in exactly one letter. Shortest chain = BFS.",
            "Comparing every pair of words is slow. Instead, for each position, replace the letter with a wildcard like `c*ld`.",
            "Group words by their wildcard patterns in a dict. Two words are neighbors exactly when they share a pattern.",
            "BFS from start, counting levels. Remove or mark patterns once used so you never rescan them.",
        ],
        solution="""class Solution:
    def chain_length(self, start: str, goal: str, words: List[str]) -> int:
        if goal not in words:
            return 0
        buckets = defaultdict(list)
        for w in words:
            for i in range(len(w)):
                buckets[w[:i] + "*" + w[i + 1:]].append(w)
        seen = {start}
        queue = deque([start])
        length = 1
        while queue:
            for _ in range(len(queue)):
                word = queue.popleft()
                if word == goal:
                    return length
                for i in range(len(word)):
                    pattern = word[:i] + "*" + word[i + 1:]
                    for nb in buckets.pop(pattern, []):
                        if nb not in seen:
                            seen.add(nb)
                            queue.append(nb)
            length += 1
        return 0
""",
        walkthrough=[
            ["if goal not in words: return 0", "The last word of the chain must come from the list."],
            ["buckets[w[:i] + \"*\" + w[i + 1:]].append(w)", "For \"cold\": \"*old\", \"c*ld\", \"co*d\", \"col*\". Words in the same bucket differ only in that one position."],
            ["seen = {start}; queue = deque([start]); length = 1", "BFS. length counts words in the chain so far, and start is word 1."],
            ["for _ in range(len(queue)):", "One BFS level = all chains of the same length."],
            ["if word == goal: return length", "First time we reach goal is the shortest chain."],
            ["for nb in buckets.pop(pattern, []):", "All words one letter away through this position. pop removes the bucket, so no later word rescans it, which keeps BFS fast."],
            ["if nb not in seen: seen.add(nb); queue.append(nb)", "Usual BFS marking."],
            ["length += 1", "Next level is one word longer."],
            ["return 0", "Goal is not reachable."],
        ],
        approach="BFS over words where neighbors differ by one letter. Precompute wildcard buckets (\"c*ld\") so neighbors are found by lookup instead of comparing all pairs, and count BFS levels until the goal appears.",
        complexity=["O(N x L^2)", "O(N x L^2)"],
        tests=[
            dict(args=["a", "c", ["a", "b", "c"]], note="single letter words: direct change"),
            dict(args=["ab", "cd", ["ad", "cd"]], note="two steps"),
            dict(args=["ab", "cd", ["cd"]], note="goal two letters away, no middle word"),
            dict(args=["aaa", "bbb", ["aab", "abb", "bbb", "baa", "bba"]], note="several shortest routes"),
            dict(args=["hot", "dog", ["hot", "dog"]], note="start in list, no path"),
            dict(args=["abc", "abd", ["abd", "xyz"]], note="direct neighbor"),
            dict(args=["red", "tax", ["ted", "tex", "red", "tax", "tad", "den", "rex", "pee"]], note="branching paths"),
            dict(args=["aaa", "ccc", ["aab", "abb", "bbb", "bbc", "bcc", "ccc", "acc"]], note="long chain vs shortcut"),
        ],
        gen=_gen_ladder,
        brute="""class Solution:
    def chain_length(self, start, goal, words):
        if goal not in words:
            return 0
        def one(a, b):
            return sum(x != y for x, y in zip(a, b)) == 1
        dist = {start: 1}; q = [start]; i = 0
        while i < len(q):
            u = q[i]; i += 1
            if u == goal:
                return dist[u]
            for w in words:
                if w not in dist and one(u, w):
                    dist[w] = dist[u] + 1; q.append(w)
        return 0
""",
        mistake_hints={"TLE": "Don't compare every pair of words. Use wildcard buckets, and pop each bucket after using it.",
                       "wrong": "The answer counts WORDS, so a single change gives 2. Return 0 if goal is not in the list."},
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
    "gr-count-groups": dict(
        restate="""You get a number of students `n` and a list of friend pairs. Friends of friends are in the same circle. Count how many separate circles there are.

Tiny example: 4 students, one pair `[0, 1]`. Students 0 and 1 are one circle, 2 is alone, 3 is alone: **3** circles.""",
        brute="""A naive idea: for every pair of students, check whether some chain of friendships connects them, and then group them.

```python
class Solution:
    def count_groups(self, n: int, edges: List[List[int]]) -> int:
        friends = {i: [] for i in range(n)}
        for a, b in edges:
            friends[a].append(b)
            friends[b].append(a)

        def path_exists(start, goal):  # a full search for one pair
            seen = {start}
            stack = [start]
            while stack:
                u = stack.pop()
                if u == goal:
                    return True
                for v in friends[u]:
                    if v not in seen:
                        seen.add(v)
                        stack.append(v)
            return False

        groups = 0
        for a in range(n):
            is_new = True
            for b in range(a):  # is a connected to anyone we already counted?
                if path_exists(a, b):
                    is_new = False
                    break
            if is_new:
                groups += 1
        return groups
```

That is n^2 searches, each O(n + E). With n = 2000 and E = 5000 that is about 4 million searches times thousands of steps: billions of operations. Far too slow, and it repeats the same work over and over.""",
        insight="""One search from a student reaches **exactly** that student's whole circle. So you never need to ask about pairs: start a search from any student who is not yet visited, count 1, and let the search mark the entire circle.

The words "connected", "group", "friends of friends" all point at *connected components*. This is the lesson's **dfs / bfs template** plus an outer loop over every node.""",
        trace="""Example 1: `n = 5`, edges `[[0,1],[1,2],[3,4]]`.

| step | start | action | visited after | count |
|---|---|---|---|---|
| 1 | 0 | not visited, count it, DFS reaches 1 then 2 | {0,1,2} | 1 |
| 2 | 1 | already visited, skip | {0,1,2} | 1 |
| 3 | 2 | already visited, skip | {0,1,2} | 1 |
| 4 | 3 | not visited, count it, DFS reaches 4 | {0,1,2,3,4} | 2 |
| 5 | 4 | already visited, skip | all | 2 |

Answer **2**.""",
        chunks=[
            ("class Solution", "Build the adjacency list. `defaultdict(list)` makes a missing key start as an empty list, so a student with no friends needs no special case. Each friendship is stored in **both** directions because it goes both ways."),
            ("visited = set()", "`visited` remembers every student already placed in a counted circle. `count` is the answer we are building."),
            ("for start in range(n)", "Try every student as a starting point. Skip anyone already visited: they belong to a circle we already counted. Otherwise this is a new circle, so add 1 and start a DFS with an explicit stack (a list where we push and pop at the end)."),
            ("while stack", "The DFS: pop a student, look at each friend, and push the friends we have not seen. Marking them visited **when pushing** guarantees nobody is pushed twice."),
            ("return count", "Each DFS consumed one entire circle, so `count` is the number of circles."),
        ],
    ),
    "gr-count-islands": dict(
        restate="""You get a map made of `"1"` (land) and `"0"` (water). Land squares that touch on a side are the same island. Count the islands.

Tiny example: `[["1","0","1"]]` has two separate land squares, so **2** islands.""",
        brute="""You could compare every land cell with every other land cell and ask "are these connected?", each time running a search. With a 50 x 50 grid that is 2500 cells, so up to about 6 million pairs, each needing a search of up to 2500 cells: around 10^10 steps. Far too slow.

In code:

```python
class Solution:
    def num_islands(self, grid: List[List[str]]) -> int:
        rows, cols = len(grid), len(grid[0])
        land = [(r, c) for r in range(rows) for c in range(cols) if grid[r][c] == "1"]

        def connected(start, goal):  # a full search for one pair of cells
            seen = {start}
            stack = [start]
            while stack:
                r, c = stack.pop()
                if (r, c) == goal:
                    return True
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "1" and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        stack.append((nr, nc))
            return False

        islands = 0
        for i in range(len(land)):
            # a new island only if it connects to no earlier land cell
            if not any(connected(land[i], land[j]) for j in range(i)):
                islands += 1
        return islands
```""",
        insight="""A grid is a graph: each cell is a node and its neighbors are up, down, left, right. An island is a connected component, so this is exactly "count the friend circles" on a grid.

Scan every cell. The first time you see unvisited land, it must be a brand new island: count it and run the lesson's **BFS on a grid** to mark the whole island. Words like "connected horizontally or vertically" are the hint.""",
        trace="""Example 1 (rows top to bottom): `1100 / 0101 / 1001`.

1. (0,0) is unvisited land: count = 1. BFS marks (0,0), then (0,1), then (1,1).
2. (0,1), (1,1) are visited later in the scan, so skipped. Water is skipped.
3. (1,3) is unvisited land: count = 2. BFS marks (1,3) and (2,3).
4. (2,0) is unvisited land: count = 3. BFS finds no land neighbors.
5. (2,3) is already visited. Scan ends. Answer **3**.

The lesson's first visual animates exactly this grid.""",
        chunks=[
            ("class Solution", "Read the grid size. `visited` holds `(r, c)` tuples we have already assigned to an island; `count` is the answer."),
            ("for r in range(rows)", "Look at every cell. Skip water (note the cells are **strings**, so compare with `\"1\"`) and land we already visited. Anything left is the first cell of a new island, so `count += 1`."),
            ("visited.add((r, c))", "Mark the starting cell and put it in a `deque` (a queue with fast removal from the front). BFS will spread from here."),
            ("while queue", "Pop the oldest cell, try its 4 neighbors with the direction list, and compute each neighbor's row and column."),
            ("if 0 <= nr < rows", "Bounds first (so we never read outside the grid; Python would silently wrap negative indexes), then land, then unvisited. Mark when adding to the queue so a cell is never queued twice."),
            ("return count", "Every BFS removed one whole island from consideration, so `count` is the number of islands."),
        ],
    ),
    "gr-largest-island": dict(
        restate="""Same kind of map as island counting (`1` land, `0` water, now as integers), but you must return the **size** of the biggest island, counted in cells. No land means 0.

Tiny example: `[[1,1,0,1]]` has islands of size 2 and 1, so the answer is **2**.""",
        brute="""For every land cell, run a fresh search to measure the island it belongs to, without remembering anything between searches. An island of k cells gets measured k times, each costing O(k). For a 50 x 50 grid that is all land, that is 2500 searches of 2500 cells: over 6 million steps, and it gets worse quadratically.

In code:

```python
class Solution:
    def max_area(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])

        def size_from(start):  # measure the island that contains start
            seen = {start}
            stack = [start]
            while stack:
                r, c = stack.pop()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 1 and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        stack.append((nr, nc))
            return len(seen)

        best = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 1:
                    best = max(best, size_from((r, c)))  # measures the same island again and again
        return best
```""",
        insight="""Measure each island **once**. A shared `visited` set means a cell is only ever counted by the first search that reaches it.

Recursive DFS fits nicely: the size of the island from a cell is `1 + size from each of the 4 neighbors`, where water, out of bounds and visited cells contribute 0. This is the lesson's **dfs_recursive template** returning a number.""",
        trace="""Example 1: `1100 / 0101 / 1011`.

| start cell | what dfs finds | returns | best |
|---|---|---|---|
| (0,0) | (0,0), (0,1), (1,1) | 3 | 3 |
| (0,1), (1,1) | already visited | 0 | 3 |
| (1,3) | (1,3), (2,3), (2,2) | 3 | 3 |
| (2,0) | just itself | 1 | 3 |
| water cells | water | 0 | 3 |

Answer **3**.""",
        chunks=[
            ("class Solution", "Grid size and a `visited` set shared by every search, so no cell is ever counted twice."),
            ("def dfs", "A helper that returns how many **new** land cells are reachable from `(r, c)`. First two base cases: outside the grid counts as water (0), and so do water and already visited cells (0). These stop the recursion."),
            ("visited.add", "Mark the cell before recursing, so neighbors cannot come back and count it again. Then return 1 for this cell plus whatever each of the four directions finds."),
            ("best = 0", "Run `dfs` from every cell and keep the biggest result. Water and visited cells return 0 immediately, so each island is really only explored once."),
            ("return best", "The largest island size, or 0 if there was no land."),
        ],
    ),
    "gr-clone-network": dict(
        restate="""You are handed one node of a connected graph. Make a completely separate copy: new `Node` objects with the same values and the same links. Return the copy of the node you were given.

Tiny example: two nodes 1 and 2 linked together. You must return a new node 1 whose neighbor list holds a new node 2, whose neighbor list holds that same new node 1.""",
        brute="""The tempting version: recursively copy a node and then recursively copy each neighbor, with no memory of what was already copied.

```python
def copy(node):
    c = Node(node.val)
    c.neighbors = [copy(nb) for nb in node.neighbors]
```

On any cycle (1 links to 2, 2 links back to 1) this never ends: it copies 1, then 2, then 1 again, forever. Even on a graph without cycles it would make duplicate copies of shared nodes.

A version that does work lists every node first, then copies them. Searching that list for every link is slow, **O(E * n)**:

```python
class Solution:
    def clone_graph(self, node: Optional['Node']) -> Optional['Node']:
        if node is None:
            return None

        # 1. Find every node
        nodes = [node]
        i = 0
        while i < len(nodes):
            for nb in nodes[i].neighbors:
                if nb not in nodes:  # O(n) search in a list
                    nodes.append(nb)
            i += 1

        # 2. Make one copy of each, in the same order
        copies = [Node(old.val) for old in nodes]

        # 3. Connect the copies
        for old, new in zip(nodes, copies):
            for nb in old.neighbors:
                new.neighbors.append(copies[nodes.index(nb)])  # another O(n) search
        return copies[0]
```""",
        insight="""Keep a dictionary `original node -> its copy`. It answers "have I already copied this node?" and "what is its copy?" in O(1). It also works as the visited set for the traversal.

Walk the original graph with the lesson's **BFS template**. When you meet a neighbor for the first time, create its copy. For every edge, link the two **copies**. "Deep copy" in the statement is the hint that you need this mapping.""",
        trace="""Example 1: nodes 1..4, links 1-2, 1-3, 2-3, 3-4.

1. copies = {1: 1'}. Queue [1].
2. Pop 1. Neighbor 2 is new: make 2', queue it. Link 1' -> 2'. Neighbor 3 is new: make 3', queue it. Link 1' -> 3'.
3. Pop 2. Neighbor 1 is known: link 2' -> 1'. Neighbor 3 known: link 2' -> 3'.
4. Pop 3. Link 3' -> 1', 3' -> 2'. Neighbor 4 is new: make 4', queue it. Link 3' -> 4'.
5. Pop 4. Link 4' -> 3'. Queue empty.
6. Return 1'. Every link of the copy points at a copy, never at an original.""",
        chunks=[
            ("class Solution", "An empty graph (`None`) has nothing to copy."),
            ("copies = ", "The map from each original node to its copy. Seed it with the copy of the starting node and start a BFS queue there."),
            ("while queue", "Pop an original node whose copy exists. For each original neighbor: if it has no copy yet, create one and queue the neighbor so its own links get handled later."),
            ("copies[cur].neighbors.append", "Link the copy of `cur` to the copy of `nb`. Never append `nb` itself, or your copy would point back into the original graph. Each original edge is seen once from each side, so each direction is added exactly once."),
            ("return copies[node]", "The copy of the node we were given; through its links you can reach the whole copied graph."),
        ],
    ),
    "gr-rotting-fruit": dict(
        restate="""A crate grid has empty slots (0), fresh fruit (1) and moldy fruit (2). Each minute, mold spreads from every moldy fruit to the fresh fruit right next to it. How many minutes until nothing is fresh? Return -1 if some fruit can never be reached, and 0 if nothing was fresh to begin with.

Tiny example: `[[2, 1, 1]]`. Minute 1 the middle turns, minute 2 the right one turns: **2**.""",
        brute="""Simulate minute by minute: scan the whole grid, find fresh fruit next to mold, turn them, repeat until nothing changes.

Each minute costs a full scan of R x C cells, and the number of minutes can be as large as R x C (a long winding path of fruit). That is O((R x C)^2). It works for tiny crates but wastes time rescanning cells that cannot change.

In code:

```python
class Solution:
    def minutes_to_spoil(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        minutes = 0
        while True:
            # scan the whole grid for fresh fruit next to mold
            to_spoil = []
            fresh = 0
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] == 1:
                        fresh += 1
                        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 2:
                                to_spoil.append((r, c))
                                break
            if fresh == 0:
                return minutes
            if not to_spoil:  # fresh fruit is left but nothing can reach it
                return -1
            for r, c in to_spoil:  # change them only after the scan is done
                grid[r][c] = 2
            minutes += 1
```""",
        insight="""Mold spreads one step per minute **in every direction at once**: that is BFS moving in rings. Because many fruits start moldy, put **all** of them in the queue at the start. This is called *multi-source BFS*.

Process the queue one level at a time (the lesson's `for _ in range(len(queue))` trick): one level is one minute. Count fresh fruit at the start so you know at the end whether any survived. "Every minute ... adjacent" is the hint.""",
        trace="""Example 1: `[[2,1,0],[1,1,1],[0,1,1]]`, fresh = 6.

| minute | queue at start of level | newly moldy | fresh left |
|---|---|---|---|
| 1 | (0,0) | (1,0), (0,1) | 4 |
| 2 | (1,0), (0,1) | (1,1) | 3 |
| 3 | (1,1) | (2,1), (1,2) | 1 |
| 4 | (2,1), (1,2) | (2,2) | 0 |

fresh reached 0, so the loop stops. Answer **4**.""",
        chunks=[
            ("class Solution", "Set up the grid size, an empty queue, and a counter for fresh fruit."),
            ("for r in range(rows)", "One scan: every moldy fruit goes into the queue (they all spread at minute 0, together), and every fresh fruit is counted."),
            ("minutes = 0", "Keep spreading while there is mold to spread **and** fresh fruit left. Stopping as soon as `fresh` hits 0 avoids counting an extra minute where nothing changes. `len(queue)` is read once, so the inner loop handles exactly one minute's worth of fruit."),
            ("r, c = queue.popleft()", "For each of the 4 neighbors that is inside the grid and fresh: turn it moldy (this also marks it visited), lower the fresh count, and queue it for next minute."),
            ("minutes += 1", "One level done equals one minute passed. At the end, any fresh fruit left was unreachable, so return -1."),
        ],
    ),
    "gr-gate-distance": dict(
        restate="""A floor plan has walls (-1), exits (0) and open rooms (a huge number meaning "unknown"). Replace each open room's number with how many steps it is from the closest exit. Rooms that cannot reach any exit keep the huge number. You change the grid itself and return nothing.

Tiny example: `[[0, INF, INF]]` becomes `[[0, 1, 2]]`.""",
        brute="""For each open room, run its own BFS until it finds an exit. With R x C rooms and each BFS costing up to R x C, that is O((R x C)^2). On a 30 x 30 floor that is about 800,000 steps, and it grows fast with the grid.

In code:

```python
class Solution:
    def fill_distances(self, rooms: List[List[int]]) -> None:
        EMPTY = 2147483647
        rows, cols = len(rooms), len(rooms[0])

        def nearest_exit(start_r, start_c):  # one BFS for one room
            seen = {(start_r, start_c)}
            queue = deque([(start_r, start_c, 0)])
            while queue:
                r, c, steps = queue.popleft()
                if rooms[r][c] == 0:
                    return steps
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < rows and 0 <= nc < cols and rooms[nr][nc] != -1 and (nr, nc) not in seen:
                        seen.add((nr, nc))
                        queue.append((nr, nc, steps + 1))
            return EMPTY  # no exit can be reached

        for r in range(rows):
            for c in range(cols):
                if rooms[r][c] == EMPTY:
                    rooms[r][c] = nearest_exit(r, c)
```""",
        insight="""Turn the question around: instead of every room searching for an exit, let **all exits search outward at the same time**. Multi-source BFS from every exit reaches each room first through its nearest exit, because BFS visits cells in order of distance.

So the first time BFS touches a room, its distance is final. Writing that distance into the grid also marks it visited. Same pattern as the spreading mold problem.""",
        trace="""Example 1: `[[INF,INF,0],[INF,-1,INF],[0,INF,-1]]`. Exits at (0,2) and (2,0).

1. Queue starts with (0,2), (2,0), both distance 0.
2. Pop (0,2): fill (0,1) = 1 and (1,2) = 1.
3. Pop (2,0): fill (1,0) = 1 and (2,1) = 1.
4. Pop (0,1): fill (0,0) = 2. (1,1) is a wall.
5. Pop (1,2), (1,0), (2,1), (0,0): every neighbor is a wall, an exit or already filled.

Result `[[2,1,0],[1,-1,1],[0,1,-1]]`.""",
        chunks=[
            ("class Solution", "Name the magic number `INF` so the code reads clearly, and read the grid size."),
            ("queue = deque", "A generator expression puts every exit into the queue at once. They are all at distance 0."),
            ("while queue", "Standard BFS: pop the oldest cell and look at its 4 neighbors."),
            ("if 0 <= nr < rows", "Only open rooms that are still `INF` qualify, which skips walls, exits, and rooms already filled. The room is one step farther than the cell we came from, and because BFS goes in distance order this is its shortest distance. Queue it so it can fill its own neighbors."),
        ],
    ),
    "gr-capture-regions": dict(
        restate="""A board has `"X"` and `"O"` cells. A group of touching `"O"` cells that does **not** reach the outer edge is surrounded, so flip it to `"X"`. Groups touching the edge survive. Change the board in place.

Tiny example: a 3 x 3 board of X with one O in the middle: the O flips, giving all X.""",
        brute="""For each `"O"` group, run a search to collect it and check whether any cell is on the border; flip it if not. That is actually O(R x C) if you keep a visited set, so it is not slow. The trouble is that it is fiddly: you must finish exploring a whole group before you know whether to flip it, so you need to store the group first.

In code:

```python
class Solution:
    def capture(self, board: List[List[str]]) -> None:
        rows, cols = len(board), len(board[0])
        seen = set()
        for r in range(rows):
            for c in range(cols):
                if board[r][c] != "O" or (r, c) in seen:
                    continue
                # collect the whole group first
                group = [(r, c)]
                seen.add((r, c))
                touches_border = False
                for a, b in group:  # the list grows while we loop over it
                    if a in (0, rows - 1) or b in (0, cols - 1):
                        touches_border = True
                    for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if 0 <= x < rows and 0 <= y < cols and board[x][y] == "O" and (x, y) not in seen:
                            seen.add((x, y))
                            group.append((x, y))
                # only now do we know whether to flip it
                if not touches_border:
                    for a, b in group:
                        board[a][b] = "X"
```""",
        insight="""Flip the question: it is much easier to find the groups that are **safe**. Any O connected to a border O is safe. So start searches only from O cells on the border and mark everything they reach (for example with a temporary letter `"S"`).

After that, every O still on the board is surrounded: flip it to X. Then turn the S marks back into O. "Not on the border" in the statement is the hint to start from the border.""",
        trace="""Example 1 (4 x 5):

```
X X X X X
X O X O X
X O X X O
X X X X X
```

1. Border scan: the only border O is (2,4). DFS from it marks (2,4) as S; its neighbors are X, so it stops.
2. Second pass: (1,1), (1,3), (2,1) are still O, so they become X. (2,4) is S, so it becomes O again.
3. Result: everything is X except (2,4).""",
        chunks=[
            ("class Solution", "Read the board size."),
            ("def mark_safe", "An iterative DFS that turns every O connected to `(r, c)` into `\"S\"`. It checks each popped cell: if it is outside the board, or not an O (X or already S), it is ignored. Otherwise mark it S (which also counts as visited) and push all 4 neighbors."),
            ("for r in range(rows)", "Start `mark_safe` from every cell on the outer edge: first or last row, first or last column. Cells that are not O are ignored by the helper."),
            ("for r in range(rows)", "Second pass over the whole board: a remaining O was never reached from the border, so it is captured and becomes X. An S is safe, so it goes back to O."),
        ],
    ),
    "gr-two-coasts": dict(
        restate="""Each cell has a height. Water flows to neighbors that are the same height or lower. The west ocean touches the top and left edges, the east ocean touches the bottom and right edges. List every cell whose water can reach **both** oceans.

Tiny example: a single cell touches every edge, so the answer is that cell.""",
        brute="""For every cell, run a search that follows downhill flow and see whether it touches a west edge and an east edge. That is R x C searches, each up to R x C cells: O((R x C)^2). For 30 x 30 that is about 800,000 steps; it explodes on bigger grids.

In code:

```python
class Solution:
    def both_coasts(self, heights: List[List[int]]) -> List[List[int]]:
        rows, cols = len(heights), len(heights[0])
        out = []
        for r in range(rows):
            for c in range(cols):
                # follow the water downhill from this one cell
                seen = {(r, c)}
                stack = [(r, c)]
                west = east = False
                while stack:
                    a, b = stack.pop()
                    if a == 0 or b == 0:
                        west = True
                    if a == rows - 1 or b == cols - 1:
                        east = True
                    for x, y in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                        if 0 <= x < rows and 0 <= y < cols and (x, y) not in seen and heights[x][y] <= heights[a][b]:
                            seen.add((x, y))
                            stack.append((x, y))
                if west and east:
                    out.append([r, c])
        return out
```""",
        insight="""Reverse the water. Instead of asking "where can this cell drain?", ask "which cells can drain **into** this ocean?". Start at the ocean's edge cells and walk **uphill** (to neighbors that are greater than or equal). Everything you reach can flow down to that ocean.

Do this once for the west ocean and once for the east ocean using multi-source BFS. The answer is the intersection of the two reached sets. This "search backwards from the targets" trick is the same idea as the exits problem.""",
        trace="""Example 1: heights `[[1,2,3],[8,9,4],[7,6,5]]`.

1. West search starts at the top row and left column. Climbing reaches 9 from 2, 4 from 3, 5 from 4, 6 from 5: all 9 cells.
2. East search starts at the bottom row and right column: (2,0)=7, (2,1)=6, (2,2)=5, (0,2)=3, (1,2)=4. Climbing adds (1,0)=8 from 7 and (1,1)=9 from 6. The cells with 1 and 2 are lower than every neighbor that reaches them, so they are not added.
3. Intersection: 7 cells, everything except (0,0) and (0,1).""",
        chunks=[
            ("class Solution", "Read the grid size."),
            ("def climb", "A multi-source BFS. All the starting edge cells reach their ocean directly, so they start in both the queue and the `seen` set (a set also removes the corner that appears in two edge lists)."),
            ("while queue", "Pop a cell and try its 4 neighbors. A neighbor is added when it is inside the grid, not seen yet, and **at least as high** as the current cell, because then water could flow from the neighbor down into this cell."),
            ("west = climb", "Run the search from the top row plus left column (west), then from the bottom row plus right column (east)."),
            ("return", "`west & east` is set intersection: cells in both sets. Turn each `(r, c)` tuple into a list `[r, c]`."),
        ],
    ),
    "gr-can-finish": dict(
        restate="""There are `n` courses. Each pair `[a, b]` says "take b before a". Can you take all of them in some order?

Tiny example: `[[1, 0], [0, 1]]` means 1 needs 0 and 0 needs 1. Neither can go first, so **False**.""",
        brute="""Try every possible order of the n courses and check whether any order respects all the rules. There are n! orders; for n = 10 that is 3.6 million, for n = 20 it is about 2.4 x 10^18. Hopeless.

In code:

```python
class Solution:
    def can_finish(self, n: int, prereqs: List[List[int]]) -> bool:
        for order in permutations(range(n)):  # every possible order of the courses
            place = {course: i for i, course in enumerate(order)}
            ok = True
            for course, needed in prereqs:
                if place[needed] > place[course]:  # the prerequisite comes too late
                    ok = False
                    break
            if ok:
                return True
        return False
```""",
        insight="""The only thing that makes it impossible is a **cycle**: courses that wait on each other in a loop. So you only need to know whether the prerequisite graph has a cycle.

Kahn's algorithm (the lesson's **topological sort** visual) answers that: count each course's unfinished prerequisites (*in-degree*), repeatedly take a course whose count is 0, and lower the count of the courses it unlocks. If you manage to take all n, there is no cycle. "Must take b before a" is the classic hint for topological sort.""",
        trace="""Example 1: `n = 3`, prereqs `[[1,0],[2,1]]`, so edges 0 -> 1 and 1 -> 2.

| step | queue | take | in-degrees after | taken |
|---|---|---|---|---|
| start | [0] | | [0,1,1] | 0 |
| 1 | [1] | 0 | [0,0,1] | 1 |
| 2 | [2] | 1 | [0,0,0] | 2 |
| 3 | [] | 2 | [0,0,0] | 3 |

taken == n, so **True**.""",
        chunks=[
            ("class Solution", "Build the directed graph. For `[a, b]` the edge goes **b -> a** (finishing b helps unlock a), and a's in-degree goes up by 1 because a now waits on one more course."),
            ("queue = deque", "Start with every course that waits on nothing. `taken` counts how many courses we manage to take."),
            ("while queue", "Take a course. Each course it unlocks loses one blocker; when a course's count hits 0, all its prerequisites are done, so it joins the queue."),
            ("return taken == n", "Courses on a cycle never reach in-degree 0, so they are never taken. If every course was taken, there is no cycle."),
        ],
    ),
    "gr-course-order": dict(
        restate="""Same courses and prerequisite pairs as before, but now return an actual order to take all `n` courses. Any valid order is accepted. If no order exists, return `[]`.

Tiny example: `n = 2`, `[[1, 0]]`: take 0 then 1, so `[0, 1]`.""",
        brute="""Generate permutations of the courses until one respects every rule. That is up to n! orders, each checked in O(P). For n = 12 that is already 479 million orders.

In code:

```python
class Solution:
    def course_order(self, n: int, prereqs: List[List[int]]) -> List[int]:
        for order in permutations(range(n)):  # every possible order of the courses
            place = {course: i for i, course in enumerate(order)}
            ok = True
            for course, needed in prereqs:
                if place[needed] > place[course]:  # the prerequisite comes too late
                    ok = False
                    break
            if ok:
                return list(order)
        return []
```""",
        insight="""Kahn's algorithm already produces the order: the sequence in which courses come out of the queue is valid, because a course only enters the queue after **all** its prerequisites were taken.

So this is the previous problem with one extra line: append each popped course to `order`. If `order` ends up shorter than n, there was a cycle and the answer is `[]`.""",
        trace="""Example 1: `n = 4`, prereqs `[[2,0],[1,2],[3,0]]`, so edges 0 -> 2, 2 -> 1, 0 -> 3. In-degrees [0,1,1,1].

1. Queue [0]. Take 0, order [0]. Lower 2 and 3 to 0: queue [2, 3].
2. Take 2, order [0,2]. Lower 1 to 0: queue [3, 1].
3. Take 3, order [0,2,3].
4. Take 1, order [0,2,3,1].

All 4 placed, return **[0, 2, 3, 1]**.""",
        chunks=[
            ("class Solution", "Same setup as the previous problem: edge b -> a for each pair `[a, b]`, and a's in-degree counts its prerequisites."),
            ("queue = deque", "Start with courses that need nothing, and an empty `order` list."),
            ("while queue", "Pop a course and append it to `order`: everything it needs is already in the list. Then unlock the courses that depended on it."),
            ("return order", "A complete order has all n courses. Fewer means a cycle blocked some of them, so return `[]`."),
        ],
    ),
    "gr-extra-cable": dict(
        restate="""A network of `n` computers was a tree (connected, no loops), then one extra cable was added, making one loop. Find a cable you can remove to get a tree back; if several work, pick the one listed last.

Tiny example: cables `[[1,3],[2,3],[1,2]]` form a triangle. Removing any works, and `[1,2]` is listed last.""",
        brute="""Try removing each cable, from the last one backwards, and check whether the remaining cables form a tree with a BFS. That is n removals times an O(n) check: O(n^2). For n = 1000 it is about a million steps, which works but is wasteful.

In code:

```python
class Solution:
    def extra_cable(self, n: int, edges: List[List[int]]) -> List[int]:
        for skip in range(len(edges) - 1, -1, -1):  # try removing each cable, last one first
            links = {i: [] for i in range(1, n + 1)}
            for i in range(len(edges)):
                if i != skip:
                    a, b = edges[i]
                    links[a].append(b)
                    links[b].append(a)
            # BFS from 1: can we still reach everything?
            seen = {1}
            queue = deque([1])
            while queue:
                u = queue.popleft()
                for v in links[u]:
                    if v not in seen:
                        seen.add(v)
                        queue.append(v)
            if len(seen) == n:
                return edges[skip]
```""",
        insight="""Add the cables one by one. The first cable whose two computers are **already connected** is the one that closes the loop. All other loop cables were added before it, so it is the loop cable that appears last in the list, exactly what the problem asks for.

"Already connected?" while adding edges is the signal for **union-find** (see the union-find section of the Advanced Graphs lesson): `find` tells you which group a computer is in, and `union` merges two groups.""",
        trace="""Example 1: `[[1,3],[2,3],[1,2]]`.

| cable | find(a) | find(b) | action | parent after |
|---|---|---|---|---|
| [1,3] | 1 | 3 | different: parent[1] = 3 | 1->3 |
| [2,3] | 2 | 3 | different: parent[2] = 3 | 1->3, 2->3 |
| [1,2] | 3 | 3 | same group: return | |

Answer **[1, 2]**.""",
        chunks=[
            ("class Solution", "`parent[x]` is x's parent in the union-find forest. Everyone starts as their own parent (their own group). The list has n + 1 slots because labels start at 1."),
            ("def find", "Walk up parent links until a node is its own parent: that is the group's root. `parent[x] = parent[parent[x]]` is *path halving*, a form of path compression that keeps the trees short."),
            ("for a, b in edges", "Process cables in order. If both ends already have the same root, this cable adds a second route between them, so it closes the loop: return it. Otherwise merge the two groups by pointing one root at the other."),
            ("return []", "Never reached for valid input, but keeps the function's return type consistent."),
        ],
    ),
    "gr-is-tree": dict(
        restate="""Given `n` nodes and some undirected edges, decide whether they form one tree: everything connected and no loops.

Tiny example: 3 nodes with edges `[[0,1],[1,2]]` is a path, so **True**. Adding `[2,0]` makes a loop, so **False**.""",
        brute="""Check "no loop" with a cycle-finding DFS that tracks parents, and separately check "connected" with another search. That is already O(n + E), so the brute force is not slow. It is just easy to get wrong: detecting cycles in undirected graphs means remembering which edge you came in on.

In code:

```python
class Solution:
    def is_tree(self, n: int, edges: List[List[int]]) -> bool:
        links = {i: [] for i in range(n)}
        for a, b in edges:
            links[a].append(b)
            links[b].append(a)

        def has_loop(node, came_from, seen):  # DFS that remembers where it came from
            seen.add(node)
            for nb in links[node]:
                if nb == came_from:  # the edge we just used is not a loop
                    continue
                if nb in seen or has_loop(nb, node, seen):
                    return True
            return False

        def count_reachable():  # a second, separate search
            seen = {0}
            stack = [0]
            while stack:
                u = stack.pop()
                for v in links[u]:
                    if v not in seen:
                        seen.add(v)
                        stack.append(v)
            return len(seen)

        return not has_loop(0, -1, set()) and count_reachable() == n
```""",
        insight="""Use a counting fact: a tree with n nodes has exactly **n - 1 edges**. With exactly n - 1 edges, "connected" and "no loop" become the same thing. So:

1. If `len(edges) != n - 1`, return False right away.
2. Otherwise, BFS from node 0 and check that all n nodes are reached.

The lesson's **bfs template** plus one line of arithmetic.""",
        trace="""Example 1: `n = 5`, edges `[[1,0],[1,2],[2,3],[2,4]]`.

1. 4 edges, n - 1 = 4. Passes.
2. BFS from 0: seen {0}. Pop 0, add 1. Pop 1, add 2. Pop 2, add 3 and 4. Pop 3, pop 4.
3. seen has 5 nodes = n. **True**.""",
        chunks=[
            ("class Solution", "The edge count check. Fewer than n - 1 edges cannot connect n nodes; more than n - 1 must create a loop."),
            ("graph = defaultdict", "Undirected adjacency list: store each edge both ways."),
            ("seen = {0}", "BFS from node 0, marking nodes when they are queued."),
            ("return len(seen)", "With exactly n - 1 edges, reaching every node means it is a tree."),
        ],
    ),
    "gr-ratio-queries": dict(
        restate="""You know some ratios like `usd / eur = 2`. For each question `x / y`, work out the value from the known ratios, or answer -1.0 if you cannot.

Tiny example: `a / b = 2` and `b / c = 3` means `a / c = 2 * 3 = 6`.""",
        brute="""Derive every possible ratio up front: repeatedly combine any two known ratios that share a variable until nothing new appears (like Floyd-Warshall). With V variables that is O(V^3). It works here because the inputs are tiny, but it computes many ratios nobody asked about.

In code:

```python
class Solution:
    def answer_ratios(self, pairs: List[List[str]], rates: List[float], queries: List[List[str]]) -> List[float]:
        known = {}  # (x, y) -> x divided by y
        for (a, b), rate in zip(pairs, rates):
            known[(a, b)] = rate
            known[(b, a)] = 1 / rate
            known[(a, a)] = 1.0
            known[(b, b)] = 1.0

        names = {name for pair in pairs for name in pair}
        # if x/mid and mid/y are known, then x/y is their product
        for mid in names:
            for x in names:
                for y in names:
                    if (x, mid) in known and (mid, y) in known and (x, y) not in known:
                        known[(x, y)] = known[(x, mid)] * known[(mid, y)]

        return [known.get((x, y), -1.0) for x, y in queries]
```""",
        insight="""Draw a graph: each variable is a node, and `a / b = k` gives an edge a -> b with weight k and an edge b -> a with weight 1 / k. Then `x / y` is the **product of weights along any path** from x to y, because the middle variables cancel: (x / m) * (m / y) = x / y.

So each query is a BFS from x that carries the running product. Unknown variables or no path means -1.0. Words like "ratio", "exchange rate", "a / b" hint at a weighted graph.""",
        trace="""Example 1: `usd/eur = 2`, `eur/gbp = 4`.

Edges: usd -> eur (2), eur -> usd (0.5), eur -> gbp (4), gbp -> eur (0.25).

| query | BFS path | product |
|---|---|---|
| usd / gbp | usd -> eur -> gbp | 2 * 4 = 8.0 |
| gbp / usd | gbp -> eur -> usd | 0.25 * 0.5 = 0.125 |
| usd / yen | yen is unknown | -1.0 |
| eur / eur | start equals goal | 1.0 |""",
        chunks=[
            ("class Solution", "Build the weighted graph. `zip(pairs, rates)` walks both lists together. Each ratio becomes two edges: forward with k, backward with 1 / k."),
            ("out = []", "Answer each query in turn. If either variable never appeared, the answer is -1.0. Checking `in graph` (instead of reading `graph[x]`) avoids the defaultdict creating empty entries."),
            ("seen = {x}", "BFS from x. Each queue item carries a node and the value `x / node`, which is 1.0 for x itself. `answer` stays -1.0 unless we reach y."),
            ("while queue", "Pop a node. If it is y we are done. Otherwise extend to each unseen neighbor, multiplying the running value by the edge weight: x / nb = (x / node) * (node / nb)."),
            ("out.append(answer)", "Record the answer for this query and move on. Return all answers at the end."),
        ],
    ),
    "gr-board-race": dict(
        restate="""A square board is numbered 1 to n*n snaking up from the bottom left. Each turn you move 1 to 6 squares ahead (your choice). Landing on a chute or ladder carries you to its destination. What is the fewest number of turns to reach the last square? -1 if impossible.

Tiny example: on a 2 x 2 board with no chutes or ladders, one roll of 3 takes you from 1 to 4: **1** turn.""",
        brute="""Try every sequence of rolls with recursion, keeping the shortest that reaches the end. With 6 choices per turn and maybe 20 turns, that is 6^20, about 3.6 x 10^15 sequences. Chutes can even send you backward forever.

In code:

```python
class Solution:
    def fewest_rolls(self, board: List[List[int]]) -> int:
        n = len(board)
        target = n * n

        def land_on(square):  # follow a ladder or chute if there is one
            q, rem = divmod(square - 1, n)
            row = n - 1 - q
            col = rem if q % 2 == 0 else n - 1 - rem
            return board[row][col] if board[row][col] != -1 else square

        def can_reach(square, turns):  # try every sequence of this many rolls
            if square == target:
                return True
            if turns == 0:
                return False
            for roll in range(1, 7):
                if square + roll <= target and can_reach(land_on(square + roll), turns - 1):
                    return True
            return False

        for turns in range(target + 1):  # 0 turns, then 1, then 2: the first success is the shortest
            if can_reach(1, turns):
                return turns
        return -1
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Every turn costs exactly 1, and you want the **fewest** turns. That is BFS on a graph where each square is a node and its neighbors are the (up to) six squares you can end the turn on.

The only tricky part is converting a square number to a row and column, because rows alternate direction. "Fewest moves" with equal-cost moves is the BFS signal from the lesson.""",
        trace="""Example 1: plain 3 x 3 board (squares 1..9, no chutes or ladders).

| turns | squares in this BFS level |
|---|---|
| 0 | 1 |
| 1 | 2, 3, 4, 5, 6, 7 |
| 2 | 8, 9 (reached from 2..7) |

Square 9 is popped while `turns` is 2, so the answer is **2**.""",
        chunks=[
            ("class Solution", "Board size and the target square n*n."),
            ("def cell", "Convert a square number to `(row, col)`. `divmod(s - 1, n)` gives which row from the bottom (`q`) and the position in that row (`rem`), using 0-based counting. Rows in the list go top to bottom, so flip with `n - 1 - q`. Every other row runs right to left, so flip the column when `q` is odd."),
            ("seen = {1}", "BFS from square 1. `turns` is the number of turns used by the current level."),
            ("while queue", "Process one level (one number of turns) at a time. If we popped the target, `turns` is the answer."),
            ("for nxt in range", "Try each roll from 1 to 6 without passing the last square. If the landing square has a chute or ladder, the turn ends at its destination instead. Queue squares we have not seen."),
            ("turns += 1", "The next level is one turn later. If the queue empties without reaching the target, return -1."),
        ],
    ),
    "gr-word-steps": dict(
        restate="""Change a start word into a goal word one letter at a time, where every word after the start must be in a given list. Return how many words the shortest chain has (counting both ends), or 0 if impossible.

Tiny example: `hit -> hot` with list `["hot"]` is a 2-word chain.""",
        brute="""BFS where, for each word, you compare it against **every** word in the list to find the ones that differ by one letter. With N = 1000 words of length L, that is N comparisons per word, N^2 x L overall: about 6 million character checks for this size, and 25 x 10^9 if the list had 50,000 words like real word games.

In code:

```python
class Solution:
    def chain_length(self, start: str, goal: str, words: List[str]) -> int:
        def one_letter_apart(a, b):
            different = 0
            for x, y in zip(a, b):
                if x != y:
                    different += 1
            return different == 1

        length = {start: 1}  # word -> chain length to reach it
        queue = deque([start])
        while queue:
            word = queue.popleft()
            if word == goal:
                return length[word]
            for other in words:  # compare against every word in the list
                if other not in length and one_letter_apart(word, other):
                    length[other] = length[word] + 1
                    queue.append(other)
        return 0
```""",
        insight="""Two words are neighbors when they match everywhere except one position. Replace that position with a wildcard: `cold` and `cord` both become `co*d`. So group words into **buckets** by each of their wildcard patterns. Neighbors are exactly the other words in your buckets: a dictionary lookup instead of a scan.

"Shortest chain" with each change costing the same is BFS (the lesson's **bfs_shortest template**, counting levels).""",
        trace="""Example 1: `cold -> warm`, list `[cord, card, ward, warm, worm, word, wore]`.

| length | level | how they were found |
|---|---|---|
| 1 | cold | start |
| 2 | cord | bucket co*d |
| 3 | word, card | buckets *ord and c*rd |
| 4 | ward, worm, wore | w*rd from word; wor* from word |
| 5 | warm | war* from ward |

warm is popped at length **5**.""",
        chunks=[
            ("class Solution", "The goal must be in the list, or no chain can end there."),
            ("buckets = defaultdict", "For every word and every position, file the word under its wildcard pattern. Words sharing a bucket differ in exactly that position."),
            ("seen = {start}", "BFS from the start word. `length` is the number of words in chains of the current level; the start alone is 1 word."),
            ("while queue", "Process one level at a time. If the popped word is the goal, `length` is the answer."),
            ("for i in range(len(word))", "Build each of the word's patterns and visit every word in that bucket. `buckets.pop(pattern, [])` removes the bucket after one use: any later word with this pattern would only find words already seen, so this keeps the BFS fast."),
            ("length += 1", "The next level is one word longer. If the queue empties, the goal is unreachable: return 0."),
        ],
    ),
}


_GUIDED = {
    "gr-clone-network": [
        _mcq("Why can't you just call `Node(nb.val)` every time you see a neighbor?",
             ["It is too slow", "Nodes shared by several neighbors (and cycles) would be copied many times, and a cycle would never end",
              "Node has no constructor", "It would change the original graph"], 1,
             "You need each original node to map to exactly **one** copy, so links between copies line up."),
        _mcq("What should the dict `copies` map?",
             ["value -> index", "original node -> its copy", "copy -> list of neighbors", "node -> visited flag"], 1,
             "Original to copy answers both \"did I already copy this?\" and \"which copy do I link to?\"."),
        _fill("Fill in the neighbor handling inside the BFS.",
              "for nb in cur.neighbors:\n    if nb not in ___:\n        copies[nb] = Node(nb.val)\n        queue.append(nb)\n    copies[cur].neighbors.append(___)",
              ["copies", "copies[nb]"], "Create a copy the first time; always link copy to copy, never to the original `nb`."),
    ],
    "gr-rotting-fruit": [
        _mcq("Mold spreads one step per minute in every direction. Which search matches that?",
             ["DFS", "BFS, one level per minute", "Binary search", "Sorting by position"], 1,
             "BFS explores in rings of equal distance, so each level is exactly one minute."),
        _mcq("Several fruits are moldy at the start. Where does the BFS begin?",
             ["At the first moldy fruit only", "At every moldy fruit at once (all in the queue at minute 0)", "At a fresh fruit", "At (0, 0)"], 1,
             "This is multi-source BFS: all sources spread together, so they all start in the queue."),
        _mcq("The queue is empty but `fresh` is still 2. What is the answer?",
             ["The minute count", "0", "-1", "2"], 2,
             "Those fruits could never be reached by the mold."),
        _fill("Process exactly one minute of spreading.",
              "while queue and fresh > 0:\n    for _ in range(___(queue)):\n        r, c = queue.popleft()\n        ...\n    minutes ___ 1",
              ["len", "+="], "`len(queue)` is read once, so the inner loop handles only last minute's mold."),
    ],
    "gr-gate-distance": [
        _mcq("Running a BFS from each room to find an exit costs O((R x C)^2). What is the faster idea?",
             ["DFS from each room", "One BFS that starts from all exits at once", "Sort rooms by distance", "Check only neighbors of exits"], 1,
             "Multi-source BFS from the exits reaches each room first by its nearest exit."),
        _mcq("BFS reaches a room that already holds a number smaller than 2147483647. What do you do?",
             ["Overwrite it", "Skip it, it was already reached by a closer exit", "Add 1 to it", "Stop the search"], 1,
             "BFS reaches cells in distance order, so the first value written is already the smallest."),
        _fill("Fill in the update for a newly reached room.",
              "if 0 <= nr < rows and 0 <= nc < cols and rooms[nr][nc] == ___:\n    rooms[nr][nc] = rooms[r][c] + ___\n    queue.append((nr, nc))",
              ["INF|2147483647", "1"], "Only unreached rooms, and they are one step farther than the cell we came from."),
    ],
    "gr-capture-regions": [
        _mcq("Which O cells are definitely safe from capture?",
             ["O cells with an X neighbor", "O cells on the border, and every O connected to them", "O cells in the middle", "None"], 1,
             "A group survives exactly when it touches the edge."),
        _mcq("So where should the searches start?",
             ["From every O", "From the O cells on the outer edge", "From the center", "From every X"], 1,
             "Mark everything reachable from border O cells as safe; whatever O remains is enclosed."),
        _fill("Finish the final pass.",
              "if board[r][c] == \"O\":\n    board[r][c] = ___\nelif board[r][c] == \"S\":\n    board[r][c] = ___",
              ["\"X\"|'X'", "\"O\"|'O'"], "Unmarked O cells are captured; safe marks go back to O."),
    ],
    "gr-two-coasts": [
        _mcq("Searching downhill from every cell is O((R x C)^2). What is the trick?",
             ["Sort the heights", "Search uphill starting from each ocean's edge cells", "Only check border cells", "Use binary search on height"], 1,
             "Two reverse searches find every cell that can drain into each ocean."),
        _mcq("Climbing from the ocean, you are at height 4. Which neighbor heights can you move to?",
             ["Only lower than 4", "4 or higher", "Exactly 4", "Any"], 1,
             "Water flows from the neighbor down to you if the neighbor is at least as high."),
        _fill("Combine the two searches.",
              "west = climb(top row + left column)\neast = climb(bottom row + right column)\nreturn [[r, c] for r, c in west ___ east]",
              ["&"], "Set intersection keeps the cells that reach both oceans."),
    ],
    "gr-can-finish": [
        _mcq("What makes finishing all courses impossible?",
             ["Too many prerequisites", "A cycle of courses waiting on each other", "A course with no prerequisites", "Courses with the same number"], 1,
             "Without a cycle, some course always has no unfinished prerequisites."),
        _mcq("For the pair `[a, b]`, which edge and in-degree change are right?",
             ["edge a -> b, indeg[b] += 1", "edge b -> a, indeg[a] += 1", "edge a -> b, indeg[a] += 1", "no edge"], 1,
             "b must be taken first, so b points to a, and a waits on one more course."),
        _fill("Kahn's main loop.",
              "while queue:\n    course = queue.popleft()\n    taken += 1\n    for nxt in graph[course]:\n        indeg[nxt] ___ 1\n        if indeg[nxt] == ___:\n            queue.append(nxt)",
              ["-=", "0"], "Each taken course removes one blocker; a course with no blockers left is available."),
    ],
    "gr-course-order": [
        _mcq("In Kahn's algorithm, why is the pop order a valid course order?",
             ["It is sorted", "A course only enters the queue after all its prerequisites were popped", "BFS is always correct", "It isn't"], 1,
             "So when it is popped and appended, everything it needs is already in the list."),
        _mcq("The loop ends with `order` holding 3 of 5 courses. Return what?",
             ["order", "[]", "order plus the rest", "None"], 1,
             "Missing courses are stuck on a cycle, so no full order exists."),
        _fill("Record the order.",
              "course = queue.popleft()\norder.___(course)\n...\nreturn order if len(order) == ___ else []",
              ["append", "n"], "Append each popped course and check that all n were placed."),
    ],
    "gr-extra-cable": [
        _mcq("Adding cables one by one, how do you recognize the cable that closes the loop?",
             ["It has the largest label", "Its two computers are already connected through earlier cables", "It is the first cable", "It touches computer 1"], 1,
             "A second route between already-connected computers is exactly what makes a loop."),
        _mcq("Which structure answers \"are these already connected?\" fastest while edges are added?",
             ["A sorted list", "Union-find (find roots, union groups)", "A stack", "A BFS from scratch each time"], 1,
             "Union-find makes each check nearly O(1)."),
        _fill("Process one cable.",
              "ra, rb = find(a), find(b)\nif ra ___ rb:\n    return [a, b]\nparent[ra] = ___",
              ["==", "rb"], "Same root means already connected; otherwise merge the groups."),
    ],
    "gr-is-tree": [
        _mcq("How many edges does a tree with n nodes have?",
             ["n", "n - 1", "n + 1", "2n"], 1,
             "Each node except the root hangs from exactly one edge."),
        _mcq("You have exactly n - 1 edges and BFS from node 0 reaches all n nodes. Is it a tree?",
             ["Yes", "Not necessarily, check for cycles too", "No", "Only if n is even"], 0,
             "With n - 1 edges, connected implies no cycle, since any loop would leave too few edges to connect everything."),
        _fill("Finish the checks.",
              "if len(edges) != n - ___:\n    return False\n...\nreturn len(seen) == ___",
              ["1", "n"], "Right number of edges, and every node reached."),
    ],
    "gr-ratio-queries": [
        _mcq("How should `a / b = 3` be stored?",
             ["Only a -> b with 3", "a -> b with 3 and b -> a with 1/3", "a -> b with 1/3", "As a single number"], 1,
             "You may need to travel the edge either way, and b / a is the reciprocal."),
        _mcq("Along the path x -> m -> y with weights 2 and 5, what is x / y?",
             ["7", "10", "2.5", "0.4"], 1,
             "(x / m) * (m / y) = 2 * 5 = 10: multiply along the path."),
        _fill("Extend the BFS to a neighbor.",
              "for nb, k in graph[node]:\n    if nb not in seen:\n        seen.add(nb)\n        queue.append((nb, value ___ k))",
              ["*"], "The running ratio x / nb is (x / node) * k."),
    ],
    "gr-board-race": [
        _mcq("Every roll costs one turn and you want the fewest turns. Which search?",
             ["DFS", "BFS over square numbers", "Greedy: always roll 6", "Dijkstra"], 1,
             "Equal-cost moves and fewest moves means BFS. Greedy fails because of chutes and ladders."),
        _mcq("On a 4 x 4 board, square 5 is in which row from the bottom (0-based) and which direction does that row run?",
             ["Row 1, right to left", "Row 0, left to right", "Row 1, left to right", "Row 2, right to left"], 0,
             "(5 - 1) // 4 = 1, so row 1 from the bottom, and odd rows run right to left."),
        _fill("Convert a square to its cell.",
              "q, rem = divmod(s - ___, n)\nrow = n - 1 - q\ncol = rem if q % 2 == 0 else n - 1 - ___",
              ["1", "rem"], "0-based counting, rows flipped vertically, and every other row flipped horizontally."),
    ],
    "gr-word-steps": [
        _mcq("Why BFS here?",
             ["Words are sorted", "Each change costs the same and we want the shortest chain", "The list is small", "DFS can't handle strings"], 1,
             "Fewest equal-cost steps is the BFS signal."),
        _mcq("Which pair of words shares the bucket `co*d`?",
             ["cold and bold", "cold and cord", "cold and colt", "cold and card"], 1,
             "`co*d` keeps c, o and d fixed and lets position 2 change: cold and cord. cold and bold share `*old` instead."),
        _fill("Build the buckets.",
              "for w in words:\n    for i in range(len(w)):\n        buckets[w[:i] + \"*\" + w[___:]].append(w)",
              ["i + 1|i+1"], "Keep everything before and after position i, with a wildcard in between."),
    ],
}

for _p in PROBLEMS:
    _l = dict(_LEARN[_p["id"]])
    _l["chunks"] = _chunks(_p["solution"], _l["chunks"])
    _p["learn"] = _l
    if _p["id"] in _GUIDED:
        _p["guided"] = _GUIDED[_p["id"]]
