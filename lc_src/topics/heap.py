import heapq
from bisect import insort

from lc_helpers import frame, array, tree, text, ints, distinct_ints

# ---------- Visualizer traces ----------

HEAP_CODE = """def push(heap, x):
    heap.append(x)                    # add at the end (next free spot)
    i = len(heap) - 1
    while i > 0:
        parent = (i - 1) // 2
        if heap[parent] <= heap[i]:
            break                     # parent is smaller: heap is valid
        heap[parent], heap[i] = heap[i], heap[parent]
        i = parent                    # keep bubbling up

def pop(heap):
    top = heap[0]                     # the smallest value
    last = heap.pop()                 # remove the last slot
    if heap:
        heap[0] = last                # move it to the root
        i = 0
        while True:
            small = i
            for child in (2 * i + 1, 2 * i + 2):
                if child < len(heap) and heap[child] < heap[small]:
                    small = child
            if small == i:
                break                 # both children are bigger: done
            heap[i], heap[small] = heap[small], heap[i]
            i = small                 # keep sinking down
    return top"""


def _heap_panels(h, pointers=None, hl=None, current=None):
    return [array(h, "heap (the real Python list)", pointers or {}, highlight=hl or []),
            tree(h, "same list drawn as a tree", highlight=[h[i] for i in (hl or []) if i < len(h)], current=current)]


def trace_heap():
    heap = []
    frames = [frame("An empty heap is just an empty Python list. heapq keeps one rule: every parent is <= its children, so heap[0] is the smallest.",
                    *_heap_panels(heap), line=1, vars={"heap": "[]"})]
    for x in [5, 3, 8, 1, 6]:
        heap.append(x)
        i = len(heap) - 1
        frames.append(frame(f"push({x}): append {x} at index {i}, the next free spot in the tree.",
                            *_heap_panels(heap, {"i": i}, [i], x), line=2, vars={"x": x, "i": i, "parent": "-", "heap": str(heap)}))
        while i > 0:
            parent = (i - 1) // 2
            if heap[parent] <= heap[i]:
                frames.append(frame(f"Parent heap[{parent}] = {heap[parent]} is <= {heap[i]}. The rule holds, stop.",
                                    *_heap_panels(heap, {"i": i, "parent": parent}, [i, parent], heap[i]), line=7,
                                    vars={"x": x, "i": i, "parent": parent, "heap": str(heap)}))
                break
            frames.append(frame(f"Parent heap[{parent}] = {heap[parent]} is bigger than {heap[i]}. Swap them (bubble up).",
                                *_heap_panels(heap, {"i": i, "parent": parent}, [i, parent], heap[i]), line=8,
                                vars={"x": x, "i": i, "parent": parent, "heap": str(heap)}))
            heap[parent], heap[i] = heap[i], heap[parent]
            i = parent
        else:
            frames.append(frame(f"{heap[0]} reached the root, so it is the new smallest value.",
                                *_heap_panels(heap, {"i": 0}, [0], heap[0]), line=4, vars={"x": x, "i": 0, "parent": "-", "heap": str(heap)}))
    for _ in range(2):
        top = heap[0]
        last = heap.pop()
        frames.append(frame(f"pop(): the answer is heap[0] = {top}. Remove the last slot ({last}) so the list stays packed.",
                            *_heap_panels(heap + [] if heap else [], {}, []), text(top, "popped"), line=13,
                            vars={"top": top, "i": "-", "small": "-", "heap": str(heap)}))
        if heap:
            heap[0] = last
            i = 0
            frames.append(frame(f"Put {last} at the root. It is probably too big there, so it must sink.",
                                *_heap_panels(heap, {"i": 0}, [0], last), line=15, vars={"top": top, "i": 0, "small": "-", "heap": str(heap)}))
            while True:
                small = i
                for child in (2 * i + 1, 2 * i + 2):
                    if child < len(heap) and heap[child] < heap[small]:
                        small = child
                if small == i:
                    frames.append(frame(f"{heap[i]} is <= its children. Done. The smallest value is now at the root.",
                                        *_heap_panels(heap, {"i": i}, [i], heap[i]), line=23, vars={"top": top, "i": i, "small": small, "heap": str(heap)}))
                    break
                frames.append(frame(f"Smaller child is heap[{small}] = {heap[small]}. Swap it with {heap[i]} (sink down).",
                                    *_heap_panels(heap, {"i": i, "small": small}, [i, small], heap[i]), line=24,
                                    vars={"top": top, "i": i, "small": small, "heap": str(heap)}))
                heap[i], heap[small] = heap[small], heap[i]
                i = small
    return frames


TOPK_CODE = """def kth_largest(stream, k):
    heap = []                          # min-heap of the k biggest so far
    for x in stream:
        heapq.heappush(heap, x)
        if len(heap) > k:
            heapq.heappop(heap)        # throw away the smallest
    return heap[0]                     # smallest of the top k = kth largest"""


def trace_topk():
    stream, k = [4, 9, 2, 7, 5, 11], 3
    heap = []
    frames = [frame(f"Find the {k}rd largest of {stream}. Keep a min-heap holding at most {k} values: the biggest seen so far.",
                    array(stream, "stream"), array(heap, "heap"), line=2, vars={"x": "-", "heap": "[]", "len": 0})]
    for idx, x in enumerate(stream):
        heapq.heappush(heap, x)
        frames.append(frame(f"Push {x}. heapq puts the smallest value at heap[0].",
                            array(stream, "stream", {"x": idx}, done=list(range(idx))), array(heap, "heap", highlight=[0]),
                            tree(heap, "heap as a tree", current=heap[0]), line=4, vars={"x": x, "heap": str(heap), "len": len(heap)}))
        if len(heap) > k:
            gone = heapq.heappop(heap)
            frames.append(frame(f"Size is {k + 1} > {k}. Pop the smallest ({gone}). It can never be in the top {k} because {k} bigger values exist.",
                                array(stream, "stream", {"x": idx}, done=list(range(idx))), array(heap, "heap", highlight=[0]),
                                tree(heap, "heap as a tree", current=heap[0]), text(gone, "thrown away"), line=6,
                                vars={"x": x, "heap": str(heap), "len": len(heap)}))
    frames.append(frame(f"The heap holds the top {k}: {sorted(heap, reverse=True)}. The smallest of them, heap[0] = {heap[0]}, is the {k}rd largest.",
                        array(stream, "stream", done=list(range(len(stream)))), array(heap, "heap", highlight=[0]),
                        tree(heap, "heap as a tree", current=heap[0]), text(heap[0], "answer"), line=7,
                        vars={"x": "-", "heap": str(heap), "len": len(heap)}))
    return frames


LESSON = dict(
    title="Heap / Priority Queue",
    summary="A heap hands you the smallest (or largest) item in O(log n) per push or pop, so you can repeatedly grab 'the best one so far' without re-sorting.",
    signals=[
        "The statement says **k-th largest**, **k-th smallest**, **top k**, **k closest**, or **k most frequent**.",
        "You repeatedly need the **smallest or largest** item while new items keep arriving (a stream).",
        "You must **merge** several sorted lists, or pick the next event in time order.",
        "A **median** of a growing stream.",
        "A greedy choice of 'the most profitable / heaviest / most urgent available thing' many times in a row.",
        "Sorting would work but the data changes after every step, so you would have to sort again and again.",
    ],
    idea="""A **heap** (also called a **priority queue**) is a container where the top item is always the smallest. You can push a value or pop the smallest in **O(log n)**, and peek at the smallest in **O(1)**.

Under the hood it is a plain Python list where index `i` has children at `2*i + 1` and `2*i + 2`. The only rule is **every parent is <= its children**. That is much weaker than being sorted, which is why it is cheap to keep.

### Python's heapq in four facts

1. `heapq` works on an ordinary list: `heap = []`, `heapq.heappush(heap, x)`, `heapq.heappop(heap)`, `heap[0]` to peek. `heapq.heapify(lst)` turns a list into a heap in O(n).
2. It is **only a min-heap**. For a max-heap, push `-x` and negate again when you pop.
3. **Tuples** compare item by item, so `(priority, value)` orders by priority first. Use `(distance, x, y)` or `(-count, task)`. If the first items can tie, make sure the next item is comparable (ints or strings, not custom objects).
4. **The size k trick**: to keep the k largest values, use a *min*-heap and pop whenever its size goes over k. The smallest of the survivors is the k-th largest. That is O(n log k) instead of O(n log n).

### Two-heap trick

For a running median, keep the smaller half in a max-heap and the larger half in a min-heap. The middle values are the two tops.""",
    template="""import heapq

def top_k_largest(nums, k):
    heap = []                              # min-heap that keeps the k biggest values
    for x in nums:
        heapq.heappush(heap, x)            # O(log k)
        if len(heap) > k:                  # too many: the smallest can't be top k
            heapq.heappop(heap)            # remove the smallest
    return heap                            # heap[0] is the k-th largest


def repeatedly_take_largest(values):
    heap = [-v for v in values]            # negate: Python only has a min-heap
    heapq.heapify(heap)                    # O(n) to build
    while heap:
        biggest = -heapq.heappop(heap)     # negate back when you pop
        # ... use biggest, maybe push something new with heappush(heap, -new)


def by_priority(items):
    heap = []
    for priority, name in items:
        heapq.heappush(heap, (priority, name))   # tuples sort by first item, then second
    while heap:
        priority, name = heapq.heappop(heap)     # always the lowest priority number first""",
    example=dict(
        title="Third largest value of a stream",
        problem="Values arrive one at a time: `4, 9, 2, 7, 5, 11`. What is the 3rd largest once they have all arrived? Use a heap of size 3.",
        walkthrough="""1. Push 4, 9, 2. The heap holds `[2, 9, 4]` (as a list), and heap[0] = 2 is the smallest.
2. Push 7: size 4 is too big. Pop the smallest (2). Heap holds 4, 7, 9.
3. Push 5: pop the smallest (4). Heap holds 5, 7, 9.
4. Push 11: pop the smallest (5). Heap holds 7, 9, 11.
5. The heap holds the 3 largest values. The smallest of those, `heap[0] = 7`, is the 3rd largest.

Why a **min**-heap for the **largest** values? Because the thing we keep throwing away is the smallest of our candidates, and a min-heap gives us exactly that in O(log k).""",
        visual=1,
    ),
    visuals=[
        dict(title="Inside heapq: push bubbles up, pop sinks down", code=HEAP_CODE, trace=trace_heap),
        dict(title="Keep the top k with a size-k min-heap", code=TOPK_CODE, trace=trace_topk, given=dict(k=3)),
    ],
    complexity="""- `heappush` and `heappop`: **O(log n)**, because a value moves at most one tree level per step and a heap of n items has about log2(n) levels.
- `heap[0]` (peek): **O(1)**.
- `heapify(list)`: **O(n)**, cheaper than pushing items one by one.
- Size k trick over n items: **O(n log k)** time, **O(k)** space.
- Sorting everything instead: O(n log n). For small k the heap is faster, and it also works on a stream where you can't sort ahead of time.""",
    interview="""Say why a heap and what it holds:

1. "I keep needing the largest remaining item after each change, so re-sorting would be O(n log n) every time. A heap gives me the max in O(log n)."
2. "Python's heapq is a min-heap, so I store negatives for a max-heap" (or "I keep a min-heap of size k so the root is the k-th largest").
3. "Each of n items is pushed and popped at most once, so it's O(n log k) time and O(k) space."

Name what the tuples in the heap mean, like "(distance, x, y)", before you code.""",
    mistakes=[
        "Forgetting heapq is a min-heap and getting the smallest when you wanted the largest. Negate on push and on pop.",
        "Negating on push but forgetting to negate back on pop (your answer comes out negative).",
        "Using a max-heap for 'k largest'. You want a min-heap of size k, so the weakest candidate is on top and easy to throw out.",
        "Assuming the heap list is sorted. Only heap[0] is guaranteed; heap[1] is not necessarily the second smallest.",
        "Pushing tuples whose first items tie and whose second items can't be compared (like dicts or custom objects). Add a counter as a tie breaker.",
        "Calling `sorted()` inside a loop when a heap would do. That turns O(n log n) into O(n^2 log n).",
    ],
    quiz=[
        dict(q="You want a **max**-heap in Python. What do you do?",
             options=["`heapq.heapify(lst, reverse=True)`", "Push `-x` and negate the popped value", "Use `heapq.maxheap()`", "Sort the list descending"],
             answer=1, explain="heapq only offers a min-heap. Storing negatives flips the order: the most negative stored value is the largest original value."),
        dict(q="To find the k-th **largest** of n numbers in O(n log k), which heap do you keep?",
             options=["A max-heap of all n numbers", "A min-heap of size k", "A max-heap of size k", "Two heaps of size n/2"],
             answer=1, explain="A size-k min-heap keeps the k biggest seen so far. Its root, the smallest of them, is the k-th largest."),
        dict(q="`heap = [1, 4, 2, 9, 5]` is a valid heap. What is `heap[1]`?",
             options=["Always the second smallest value", "A child of the root, not necessarily the second smallest", "The largest value", "Undefined"],
             answer=1, explain="Here the second smallest is 2 at index 2. A heap only promises parent <= children."),
        dict(q="What does `heapq.heappush(h, (3, 'b'))` then `heapq.heappush(h, (3, 'a'))` give for `heapq.heappop(h)`?",
             options=["(3, 'b')", "(3, 'a')", "An error", "3"],
             answer=1, explain="Tuples compare item by item. The 3s tie, so 'a' < 'b' decides."),
    ],
    order=["hp-smash-stones", "hp-stream-rank", "hp-kth-largest-array", "hp-closest-points", "hp-k-smallest-pairs",
           "hp-task-cooldown", "hp-mini-feed", "hp-running-median", "hp-project-capital"],
)


# ---------- Generators ----------

def _gen_stream(r):
    k = r.randint(1, 5)
    nums = ints(r, r.randint(max(0, k - 1), 8), -50, 50)
    ops, args = ["StreamRank"], [[k, nums]]
    for _ in range(r.randint(1, 10)):
        ops.append("add")
        args.append([r.randint(-50, 50)])
    return [ops, args]


def _gen_points(r):
    n = r.randint(1, 15)
    pts, used = [], set()
    while len(pts) < n:
        x, y = r.randint(-20, 20), r.randint(-20, 20)
        d = x * x + y * y
        if d not in used:
            used.add(d)
            pts.append([x, y])
    return [pts, r.randint(1, n)]


def _gen_feed(r):
    ops, args = ["MiniFeed"], [[]]
    pid = 100
    for _ in range(r.randint(5, 30)):
        c = r.random()
        if c < 0.45:
            pid += r.randint(1, 5)
            ops.append("post")
            args.append([r.randint(1, 4), pid])
        elif c < 0.7:
            ops.append("get_feed")
            args.append([r.randint(1, 4)])
        elif c < 0.88:
            ops.append("follow")
            args.append([r.randint(1, 4), r.randint(1, 4)])
        else:
            ops.append("unfollow")
            args.append([r.randint(1, 4), r.randint(1, 4)])
    ops.append("get_feed")
    args.append([r.randint(1, 4)])
    return [ops, args]


def _gen_median(r):
    ops, args = ["MedianTracker"], [[]]
    ops.append("add_num")
    args.append([r.randint(-100, 100)])
    for _ in range(r.randint(2, 20)):
        if r.random() < 0.6:
            ops.append("add_num")
            args.append([r.randint(-100, 100)])
        else:
            ops.append("find_median")
            args.append([])
    ops.append("find_median")
    args.append([])
    return [ops, args]


def _gen_capital(r):
    n = r.randint(1, 10)
    return [r.randint(1, n + 2), r.randint(0, 5), ints(r, n, 0, 20), ints(r, n, 0, 15)]


def _gen_pairs(r):
    a = sorted(ints(r, r.randint(1, 8), -20, 20))
    b = sorted(ints(r, r.randint(1, 8), -20, 20))
    return [a, b, r.randint(1, len(a) * len(b))]


PAIRS_CHECKER = """def check(args, got, expected):
    nums1, nums2, k = args
    if not isinstance(got, list):
        return "Return a list of [u, v] pairs."
    if len(got) != len(expected):
        return f"Expected {len(expected)} pairs, got {len(got)}."
    c1, c2 = Counter(nums1), Counter(nums2)
    used = Counter()
    for p in got:
        if not (isinstance(p, list) and len(p) == 2):
            return "Each pair must be a list [u, v]."
        u, v = p
        if c1[u] == 0 or c2[v] == 0:
            return f"{p} is not a pair of one value from nums1 and one from nums2."
        used[(u, v)] += 1
        if used[(u, v)] > c1[u] * c2[v]:
            return f"{p} appears more times than it can be formed."
    if sorted(a + b for a, b in got) != sorted(a + b for a, b in expected):
        return "These pairs are not the k smallest sums."
    return True
"""


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="hp-smash-stones",
        title="Smash the Two Heaviest Rocks",
        difficulty="Easy",
        tags=["Heap", "Simulation"],
        statement="""A geology club plays a game with a pile of rocks. `stones[i]` is the weight of rock `i`.

Each turn, pick the **two heaviest** rocks, with weights `x >= y`, and smash them together:
- If `x == y`, both rocks are destroyed.
- Otherwise the lighter one is destroyed and the heavier one becomes a rock of weight `x - y`.

The game ends when at most one rock is left. Return the weight of the last rock, or `0` if none are left.""",
        fn="last_rock",
        params=[("stones", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[3, 8, 2, 6, 1]], explain="8 and 6 leave 2: [3, 2, 1, 2]. 3 and 2 leave 1: [1, 1, 2]. 2 and 1 leave 1: [1, 1]. 1 and 1 vanish. Answer 0."),
            dict(args=[[10, 4]], explain="10 and 4 leave a rock of weight 6."),
            dict(args=[[7]], explain="Only one rock, the game is already over."),
        ],
        constraints=["1 <= len(stones) <= 30", "1 <= stones[i] <= 1000"],
        hints=[
            "Every turn you need the two largest values of a collection that keeps changing.",
            "Sorting after every turn works but is wasteful. Which structure gives you the max quickly after each insert?",
            "Python's heapq is a min-heap. Store `-weight` so the heaviest rock is on top.",
        ],
        solution="""class Solution:
    def last_rock(self, stones: List[int]) -> int:
        heap = [-s for s in stones]
        heapq.heapify(heap)
        while len(heap) > 1:
            first = -heapq.heappop(heap)
            second = -heapq.heappop(heap)
            if first != second:
                heapq.heappush(heap, -(first - second))
        return -heap[0] if heap else 0
""",
        walkthrough=[
            ["heap = [-s for s in stones]", "heapq only gives the smallest item. Negating every weight makes the heaviest rock the 'smallest' number, so it comes out first."],
            ["heapq.heapify(heap)", "Rearrange the list into heap order in O(n). After this, heap[0] is the most negative value, which is the heaviest rock."],
            ["while len(heap) > 1:", "Keep playing while there are at least two rocks to smash."],
            ["first = -heapq.heappop(heap)", "Pop the heaviest rock and negate it back to a normal positive weight."],
            ["second = -heapq.heappop(heap)", "Pop the next heaviest. Now first >= second."],
            ["if first != second:", "Equal rocks both vanish, so we only push something back when they differ."],
            ["heapq.heappush(heap, -(first - second))", "The leftover rock weighs first - second. Negate it before pushing, to keep the max-heap trick consistent."],
            ["return -heap[0] if heap else 0", "One rock left: return its weight (negate back). No rocks: return 0."],
        ],
        approach="Max-heap simulation. Store negated weights in a heapq list, pop the two heaviest each turn, and push back the difference if it is not zero.",
        complexity=["O(n log n)", "O(n)"],
        tests=[
            dict(args=[[1]], note="single rock"),
            dict(args=[[5, 5]], note="two equal rocks cancel out"),
            dict(args=[[2, 2, 2]], note="all the same, odd count"),
            dict(args=[[4, 4, 4, 4]], note="all the same, even count"),
            dict(args=[[1, 1000]], note="extreme difference"),
            dict(args=[[1, 2, 3, 4, 5, 6, 7, 8]], note="increasing input"),
            dict(args=[[9, 3, 3]], note="heavy rock survives everything"),
            dict(args=[[2, 7, 4, 1, 8, 1]], note="several rounds with leftovers"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 30), 1, 1000)],
        brute="""class Solution:
    def last_rock(self, stones):
        s = list(stones)
        while len(s) > 1:
            s.sort()
            x = s.pop()
            y = s.pop()
            if x != y:
                s.append(x - y)
        return s[0] if s else 0
""",
        guided=[
            dict(kind="mcq", q="Each turn you need the two heaviest rocks, and then the pile changes. What structure fits best?",
                 options=["A sorted list, re-sorted every turn", "A max-heap", "A set", "A queue"],
                 answer=1, explain="A heap gives the largest item in O(log n) after every change. Re-sorting costs O(n log n) per turn. A set loses duplicate weights."),
            dict(kind="mcq", q="Python's heapq always pops the **smallest** item. How do you make it pop the heaviest rock?",
                 options=["Push weights in reverse order", "Push `-weight` and negate what you pop", "Call `heapq.heappop(heap, max=True)`", "Pop from the end of the list"],
                 answer=1, explain="Negating flips the order. The heaviest rock becomes the most negative number, which is the smallest, so it pops first."),
            dict(kind="fill", q="Fill in the two pops and the push back.",
                 code="first = ___heapq.heappop(heap)\nsecond = -heapq.heappop(heap)\nif first != second:\n    heapq.heappush(heap, ___)",
                 blanks=["-", "-(first - second)|second - first|second-first"],
                 explain="Negate when popping to get a real weight, and push back the negated difference."),
        ],
        mistake_hints={"wrong": "Did you negate on both push and pop? A positive value pushed into a 'negated' heap breaks the order. Also return 0 when no rock is left.",
                       "IndexError": "When the heap ends empty, `heap[0]` fails. Return 0 in that case."},
    ),
    dict(
        id="hp-stream-rank",
        title="Leaderboard K-th Best Score",
        difficulty="Easy",
        tags=["Heap", "Design", "Data Stream"],
        statement="""An arcade leaderboard keeps receiving scores. Build a class `StreamRank`:

- `StreamRank(k, nums)` starts with the integer `k` and an initial list of scores `nums`.
- `add(val)` records a new score `val` and returns the **k-th largest** score recorded so far (counting duplicates, so in `[5, 5, 3]` the 2nd largest is 5).

It is guaranteed that every call to `add` happens when at least `k` scores have been recorded (including the new one).""",
        design="StreamRank",
        starter="""class StreamRank:

    def __init__(self, k: int, nums: List[int]):


    def add(self, val: int) -> int:

""",
        examples=[
            dict(args=[["StreamRank", "add", "add", "add", "add"], [[3, [6, 2, 9]], [4], [10], [7], [1]]],
                 explain="Scores 6, 2, 9, then 4: the 3rd largest of [9, 6, 4, 2] is 4. Add 10: [10, 9, 6, 4, 2] gives 6. Add 7: 7. Add 1: still 7."),
            dict(args=[["StreamRank", "add", "add"], [[1, []], [-3], [5]]],
                 explain="With k = 1 the answer is simply the maximum so far."),
        ],
        constraints=["1 <= k <= 10^4", "0 <= len(nums) <= 10^4", "-10^4 <= nums[i], val <= 10^4", "At most 10^4 calls to add."],
        hints=[
            "You never need to know about scores below the k-th largest ever again. Why?",
            "Keep only the k largest scores seen so far.",
            "Keep them in a min-heap of size k. After each push, pop if the size is over k. The answer is heap[0].",
        ],
        solution="""class StreamRank:

    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.heap = []
        for x in nums:
            self.add(x)

    def add(self, val: int) -> int:
        heapq.heappush(self.heap, val)
        if len(self.heap) > self.k:
            heapq.heappop(self.heap)
        return self.heap[0]
""",
        walkthrough=[
            ["self.k = k", "Remember k for every later call."],
            ["self.heap = []", "A min-heap that will hold the k largest scores seen so far. Nothing else is worth keeping."],
            ["for x in nums: self.add(x)", "Feed the starting scores through the same logic. The return value is ignored here."],
            ["heapq.heappush(self.heap, val)", "Add the new score, O(log k)."],
            ["if len(self.heap) > self.k: heapq.heappop(self.heap)", "If we now hold k + 1 scores, the smallest one can never be in the top k again (k bigger scores already exist), so throw it away."],
            ["return self.heap[0]", "The heap holds exactly the k largest. The smallest of them, the root, is the k-th largest."],
        ],
        approach="Keep a min-heap of the k largest scores. Each new score is pushed, and if the heap grows past k the smallest is popped. The root is the answer.",
        complexity=["O(log k) per add (O(n log k) to build)", "O(k)"],
        tests=[
            dict(args=[["StreamRank", "add"], [[1, []], [5]]], note="k = 1, no starting scores"),
            dict(args=[["StreamRank", "add", "add"], [[2, [1]], [1], [1]]], note="duplicates count separately"),
            dict(args=[["StreamRank", "add", "add", "add"], [[3, [5, 5, 5]], [5], [6], [4]]], note="all the same score"),
            dict(args=[["StreamRank", "add", "add"], [[2, [-1, -5]], [-10], [-2]]], note="negative scores"),
            dict(args=[["StreamRank", "add", "add", "add"], [[3, [1, 2]], [100], [50], [75]]], note="starts with k - 1 scores"),
            dict(args=[["StreamRank", "add", "add"], [[1, [3, 1, 2]], [0], [4]]], note="k = 1 tracks the maximum"),
            dict(args=[["StreamRank", "add", "add", "add"], [[2, [10, 9, 8, 7]], [1], [11], [12]]], note="small values do not change the answer"),
            dict(args=[["StreamRank", "add"], [[4, [10000, -10000, 0]], [0]]], note="extreme values"),
        ],
        gen=_gen_stream,
        brute="""class StreamRank:
    def __init__(self, k, nums):
        self.k = k
        self.all = list(nums)

    def add(self, val):
        self.all.append(val)
        return sorted(self.all, reverse=True)[self.k - 1]
""",
        guided=[
            dict(kind="mcq", q="k = 3 and the scores so far are 9, 6, 4, 2. A score of 2 is recorded again. Can a 2 ever become the 3rd largest later?",
                 options=["Yes, if larger scores are removed", "No, scores only get added, and 3 scores bigger than 2 already exist", "Only if k changes", "Yes, when another 2 arrives"],
                 answer=1, explain="Scores are never removed, so once k scores beat a value, it is out for good. We only need to keep the k largest."),
            dict(kind="mcq", q="You keep the k largest scores. Which heap lets you cheaply drop the weakest of them when a new one arrives?",
                 options=["A max-heap of size k", "A min-heap of size k", "A max-heap of every score", "A sorted list"],
                 answer=1, explain="The one to throw out is the smallest of the k, and a min-heap keeps exactly that at heap[0]."),
            dict(kind="fill", q="Fill in the add method.",
                 code="heapq.heappush(self.heap, val)\nif len(self.heap) > ___:\n    heapq.___(self.heap)\nreturn self.heap[___]",
                 blanks=["self.k", "heappop", "0"],
                 explain="Push, trim back to k items by popping the smallest, and the root is the k-th largest."),
        ],
        mistake_hints={"wrong": "Are you using a max-heap? For the k-th largest you want a min-heap of size k, and the answer is heap[0].",
                       "TLE": "Sorting all scores on every add is O(n log n) per call. A size-k heap makes each add O(log k).",
                       "IndexError": "The heap might be empty while building. Push before you read heap[0]."},
    ),
    dict(
        id="hp-kth-largest-array",
        title="K-th Biggest Sale of the Day",
        difficulty="Medium",
        tags=["Heap", "Array", "Sorting"],
        statement="""`sales` lists the dollar amount of every sale in a day, in no particular order. Return the **k-th largest** amount (duplicates count: in `[8, 8, 3]` the 2nd largest is 8).

Try to do better than sorting the whole list.""",
        fn="kth_biggest",
        params=[("sales", "List[int]"), ("k", "int")],
        ret="int",
        examples=[
            dict(args=[[12, 5, 30, 7, 19], 2], explain="Sorted from large to small: 30, 19, 12, 7, 5. The 2nd is 19."),
            dict(args=[[4, 9, 9, 1, 9, 2], 3], explain="9, 9, 9 are the top three, so the 3rd largest is 9."),
        ],
        constraints=["1 <= k <= len(sales) <= 10^5", "-10^4 <= sales[i] <= 10^4"],
        hints=[
            "Sorting gives O(n log n). Do you really need the order of all n values?",
            "You only care about the k biggest values. Keep just those as you scan.",
            "Use a min-heap of size k: push each value, pop when the size passes k. The root is the answer.",
        ],
        solution="""class Solution:
    def kth_biggest(self, sales: List[int], k: int) -> int:
        heap = []
        for x in sales:
            heapq.heappush(heap, x)
            if len(heap) > k:
                heapq.heappop(heap)
        return heap[0]
""",
        walkthrough=[
            ["heap = []", "A min-heap that will hold the k largest values seen so far."],
            ["for x in sales:", "One pass over the data."],
            ["heapq.heappush(heap, x)", "Treat every value as a candidate for the top k."],
            ["if len(heap) > k: heapq.heappop(heap)", "With k + 1 candidates, the smallest one is beaten by k others, so it can't be in the top k. Pop it. The heap never grows past k + 1, so each operation is O(log k)."],
            ["return heap[0]", "The heap holds the k largest values. Its root, the smallest of them, is the k-th largest overall."],
        ],
        approach="Size-k min-heap. Stream every value through it, popping the smallest whenever there are more than k. The root at the end is the k-th largest. (`heapq.nlargest(k, sales)[-1]` does the same thing in one line.)",
        complexity=["O(n log k)", "O(k)"],
        tests=[
            dict(args=[[5], 1], note="single element"),
            dict(args=[[3, 1, 2], 3], note="k = n gives the minimum"),
            dict(args=[[3, 1, 2], 1], note="k = 1 gives the maximum"),
            dict(args=[[7, 7, 7, 7], 2], note="all the same"),
            dict(args=[[-1, -5, -3], 2], note="all negative"),
            dict(args=[[1, 2, 3, 4, 5, 6], 4], note="already sorted ascending"),
            dict(args=[[10000, -10000, 0], 2], note="extreme values"),
            dict(args=[[2, 2, 1, 3, 3], 3], note="duplicates around the answer"),
        ],
        gen=lambda r: (lambda a: [a, r.randint(1, len(a))])(ints(r, r.randint(1, 60), -100, 100)),
        brute="""class Solution:
    def kth_biggest(self, sales, k):
        return sorted(sales, reverse=True)[k - 1]
""",
        guided=[
            dict(kind="mcq", q="You hold the 3 largest values seen so far in a min-heap, and a 4th value is pushed. Which value should leave?",
                 options=["The largest", "The newest", "The smallest, which is heap[0]", "The oldest"],
                 answer=2, explain="Three values beat the smallest one, so it can't be in the top 3. A min-heap pops exactly that value."),
            dict(kind="fill", q="Fill in the loop body and the answer.",
                 code="for x in sales:\n    heapq.heappush(heap, x)\n    if len(heap) > ___:\n        heapq.heappop(heap)\nreturn ___",
                 blanks=["k", "heap[0]"],
                 explain="Trim back to k after each push. The root of the remaining k is the k-th largest."),
        ],
        mistake_hints={"wrong": "If you used a max-heap of size k you kept the k smallest values. Keep a min-heap so the small ones get thrown out.",
                       "IndexError": "Index k - 1 in a descending sort, not k."},
    ),
    dict(
        id="hp-closest-points",
        title="Nearest Delivery Drop-offs",
        difficulty="Medium",
        tags=["Heap", "Geometry", "Sorting"],
        statement="""A delivery depot sits at the origin `(0, 0)`. `points[i] = [x, y]` is a drop-off location. Return the `k` drop-offs closest to the depot using straight-line (Euclidean) distance, in any order.

In this problem every point has a different distance from the origin, so the answer is unique.""",
        fn="nearest_k",
        params=[("points", "List[List[int]]"), ("k", "int")],
        ret="List[List[int]]",
        compare="unordered",
        examples=[
            dict(args=[[[3, 4], [1, -1], [-2, 0], [6, 1]], 2], explain="Squared distances: 25, 2, 4, 37. The two smallest are [1, -1] and [-2, 0]."),
            dict(args=[[[5, 5], [0, 3]], 1], explain="[0, 3] is 3 away; [5, 5] is about 7.07 away."),
        ],
        constraints=["1 <= k <= len(points) <= 10^4", "-10^4 <= x, y <= 10^4", "All distances from the origin are different."],
        hints=[
            "You don't need the square root to compare distances. Why?",
            "This is 'the k smallest' of a list of numbers. Sorting works in O(n log n); can you do O(n log k)?",
            "Keep a max-heap (negated distances) of size k. When it grows past k, pop the farthest point.",
        ],
        solution="""class Solution:
    def nearest_k(self, points: List[List[int]], k: int) -> List[List[int]]:
        heap = []
        for x, y in points:
            dist = x * x + y * y
            heapq.heappush(heap, (-dist, x, y))
            if len(heap) > k:
                heapq.heappop(heap)
        return [[x, y] for _, x, y in heap]
""",
        walkthrough=[
            ["heap = []", "Will hold the k closest points so far, with the farthest of them on top."],
            ["for x, y in points:", "Unpack each [x, y] pair directly in the loop."],
            ["dist = x * x + y * y", "Squared distance. sqrt is increasing, so comparing squares gives the same order and avoids floats."],
            ["heapq.heappush(heap, (-dist, x, y))", "A tuple sorts by its first item. Negating the distance turns the min-heap into a max-heap on distance, so the farthest point sits at heap[0]."],
            ["if len(heap) > k: heapq.heappop(heap)", "One too many: drop the farthest, which can't be among the k closest."],
            ["return [[x, y] for _, x, y in heap]", "The heap holds exactly the k closest. Throw away the distance (the `_`) and return the coordinates."],
        ],
        approach="Size-k max-heap on squared distance (store negatives in heapq). Push every point, pop the farthest when there are more than k. What remains are the k closest.",
        complexity=["O(n log k)", "O(k)"],
        tests=[
            dict(args=[[[1, 2]], 1], note="single point"),
            dict(args=[[[0, 0], [5, 5]], 1], note="point at the origin"),
            dict(args=[[[1, 0], [0, 2], [3, 0]], 3], note="k = n returns everything"),
            dict(args=[[[-3, -4], [-1, 0], [2, 2]], 1], note="negative coordinates"),
            dict(args=[[[10000, 10000], [-10000, 9999]], 1], note="large coordinates"),
            dict(args=[[[2, 0], [0, 1], [0, 3], [4, 0], [1, 1]], 2], note="points on the axes"),
            dict(args=[[[1, 1], [2, 1], [2, 2], [3, 1]], 3], note="close distances that differ by little"),
            dict(args=[[[0, 5], [3, 3], [6, 0], [1, 4], [2, 0]], 2], note="answer not at the front"),
        ],
        gen=_gen_points,
        brute="""class Solution:
    def nearest_k(self, points, k):
        return sorted(points, key=lambda p: p[0] ** 2 + p[1] ** 2)[:k]
""",
        mistake_hints={"wrong": "With a min-heap on distance you need to pop k times. With a size-k heap you need the max on top: push -dist.",
                       "TypeError": "Push a tuple like (-dist, x, y). Pushing (dist, [x, y]) can break when distances tie and lists get compared."},
    ),
    dict(
        id="hp-k-smallest-pairs",
        title="Cheapest Outfit Combinations",
        difficulty="Medium",
        tags=["Heap", "Array"],
        statement="""A shop sells shirts and pants. `shirts` and `pants` are lists of prices, each sorted in non-decreasing order. An outfit is one shirt price `u` from `shirts` and one pants price `v` from `pants`, and costs `u + v`.

Return the `k` cheapest outfits as pairs `[u, v]`, in any order. Each position can be combined with each position once, so equal prices at different positions give separate outfits. If several outfits tie at the cutoff, any of them is accepted.""",
        fn="cheapest_outfits",
        params=[("shirts", "List[int]"), ("pants", "List[int]"), ("k", "int")],
        ret="List[List[int]]",
        compare="checker",
        checker=PAIRS_CHECKER,
        examples=[
            dict(args=[[1, 4, 10], [2, 3, 8], 3], explain="Sums: 1+2=3, 1+3=4, 4+2=6 are the three smallest."),
            dict(args=[[1, 1, 2], [1, 2], 2], explain="Two different 1s from shirts can each pair with the 1 from pants: [1, 1] twice."),
        ],
        constraints=["1 <= len(shirts), len(pants) <= 1000", "-10^4 <= prices <= 10^4", "Both lists are sorted in non-decreasing order.",
                     "1 <= k <= len(shirts) * len(pants)"],
        hints=[
            "Making all n * m pairs and sorting is too slow when k is small. Which pair is definitely the cheapest?",
            "If [shirts[i], pants[j]] was just taken, the next candidate in that 'row' is [shirts[i], pants[j + 1]].",
            "Start the heap with (shirts[i] + pants[0], i, 0) for each i (at most k of them). Pop k times; after popping (i, j), push (i, j + 1).",
        ],
        solution="""class Solution:
    def cheapest_outfits(self, shirts: List[int], pants: List[int], k: int) -> List[List[int]]:
        heap = [(shirts[i] + pants[0], i, 0) for i in range(min(k, len(shirts)))]
        heapq.heapify(heap)
        result = []
        while heap and len(result) < k:
            total, i, j = heapq.heappop(heap)
            result.append([shirts[i], pants[j]])
            if j + 1 < len(pants):
                heapq.heappush(heap, (shirts[i] + pants[j + 1], i, j + 1))
        return result
""",
        walkthrough=[
            ["heap = [(shirts[i] + pants[0], i, 0) for i in range(min(k, len(shirts)))]",
             "Think of a grid where row i is shirt i and column j is pants j. Each row is sorted, so its cheapest cell is column 0. Seed the heap with the first cell of each row. We store indexes (i, j), not prices, so we know where to step next. Rows past k can't matter."],
            ["heapq.heapify(heap)", "Turn the list into a heap in O(k). Tuples sort by total first."],
            ["result = []", "The outfits we have taken, cheapest first."],
            ["while heap and len(result) < k:", "Take outfits until we have k."],
            ["total, i, j = heapq.heappop(heap)", "The cheapest outfit not taken yet. Every other cell is at least as expensive as some cell in the heap."],
            ["result.append([shirts[i], pants[j]])", "Record the actual prices."],
            ["if j + 1 < len(pants): heapq.heappush(heap, (shirts[i] + pants[j + 1], i, j + 1))",
             "The next cheapest outfit in this row is one column to the right. Add it as a new candidate. The heap never holds more than k items."],
            ["return result", "k outfits, in increasing cost."],
        ],
        approach="Treat the pairs as a grid with sorted rows. Seed a min-heap with the first column, then pop the cheapest k times, each time pushing the next cell in the same row. This is the same as merging k sorted lists.",
        complexity=["O(k log k)", "O(k)"],
        tests=[
            dict(args=[[1], [1], 1], note="one shirt, one pants"),
            dict(args=[[1, 2], [3], 2], note="only one pants price"),
            dict(args=[[5], [1, 2, 3], 3], note="only one shirt price, take all"),
            dict(args=[[1, 1, 1], [1, 1], 6], note="all equal, take every pair"),
            dict(args=[[-5, -1, 3], [-2, 0], 4], note="negative prices"),
            dict(args=[[1, 7, 11], [2, 4, 6], 9], note="k = n * m"),
            dict(args=[[1, 2, 3], [10, 20, 30], 4], note="the second list dominates the cost"),
            dict(args=[[0, 0, 0, 100], [0, 100], 3], note="ties at the cutoff"),
        ],
        gen=_gen_pairs,
        brute="""class Solution:
    def cheapest_outfits(self, shirts, pants, k):
        allp = [[u, v] for u in shirts for v in pants]
        allp.sort(key=lambda p: p[0] + p[1])
        return allp[:k]
""",
        mistake_hints={"TLE": "Don't build all n * m pairs. Seed the heap with one cell per row and only push the right neighbor of what you pop.",
                       "wrong": "Store indexes (i, j) in the heap, not just sums, so you know which cell comes next. Seed with column 0 of each row (or row 0 of each column) and push only one neighbor per pop to avoid duplicates."},
    ),
    dict(
        id="hp-task-cooldown",
        title="Print Jobs With Cooldown",
        difficulty="Medium",
        tags=["Heap", "Greedy", "Queue", "Counting"],
        statement="""A lab printer runs jobs labeled with letters in `jobs`. Each job takes exactly **one** time unit. After a job of some letter runs, the printer must wait at least `n` time units before running another job of the **same** letter (it may run other letters in between, or sit idle).

Jobs can run in any order. Return the **minimum** number of time units (including idle ones) needed to finish every job.""",
        fn="least_time",
        params=[("jobs", "List[str]"), ("n", "int")],
        ret="int",
        examples=[
            dict(args=[["A", "A", "A", "B", "B", "C"], 2], explain="A B C A B idle A takes 7 units. Each A is at least 2 units after the previous A."),
            dict(args=[["A", "A", "B", "B"], 0], explain="No cooldown, so 4 jobs take 4 units."),
            dict(args=[["X", "X", "X"], 3], explain="X idle idle idle X idle idle idle X takes 9 units."),
        ],
        constraints=["1 <= len(jobs) <= 10^4", "jobs[i] is an uppercase letter.", "0 <= n <= 100"],
        hints=[
            "Only the counts of each letter matter, not their order in the input.",
            "Greedy: at each time unit, run the available letter with the **most** jobs left. Why is that safe?",
            "Keep a max-heap of remaining counts for letters that are ready, and a queue of (count, time it becomes ready) for letters cooling down.",
        ],
        solution="""class Solution:
    def least_time(self, jobs: List[str], n: int) -> int:
        heap = [-c for c in Counter(jobs).values()]
        heapq.heapify(heap)
        cooling = deque()
        time = 0
        while heap or cooling:
            time += 1
            if heap:
                left = heapq.heappop(heap) + 1
                if left != 0:
                    cooling.append((left, time + n))
            if cooling and cooling[0][1] == time:
                heapq.heappush(heap, cooling.popleft()[0])
        return time
""",
        walkthrough=[
            ["heap = [-c for c in Counter(jobs).values()]", "Count each letter. We only need the counts, stored negated so heapq acts as a max-heap (largest count on top)."],
            ["heapq.heapify(heap)", "Build the heap in O(26)."],
            ["cooling = deque()", "Letters that just ran and must wait. Entries are (negated count left, time when it may run again). A deque gives O(1) pops from the front."],
            ["time = 0", "The clock."],
            ["while heap or cooling:", "Keep going while any job is waiting to run, ready or not."],
            ["time += 1", "One time unit passes, whether we run a job or sit idle."],
            ["if heap: left = heapq.heappop(heap) + 1", "Run one job of the letter with the most left. Counts are negative, so adding 1 means one fewer job (for example -3 becomes -2)."],
            ["if left != 0: cooling.append((left, time + n))", "If that letter still has jobs, it may run again at time + n, once n more units have passed. Letters enter the queue in time order, so the front is always the next to be ready."],
            ["if cooling and cooling[0][1] == time: heapq.heappush(heap, cooling.popleft()[0])", "A letter's cooldown just ended, so it is ready for the next unit. Move it back into the heap."],
            ["return time", "The clock when the last job finished."],
        ],
        approach="Greedy simulation: at every unit, run the ready letter with the most remaining jobs (max-heap), and park it in a FIFO cooldown queue until it can run again. Running the most frequent letter first keeps the long chains from forcing idle time at the end.",
        complexity=["O(total time), at most O(len(jobs) * (n + 1)) with log 26 heap steps", "O(26)"],
        tests=[
            dict(args=[["A"], 5], note="single job"),
            dict(args=[["A", "A"], 0], note="no cooldown"),
            dict(args=[["A", "A", "A"], 1], note="one letter, short cooldown"),
            dict(args=[["A", "B", "C", "D"], 3], note="all different, never idle"),
            dict(args=[["A", "A", "B", "B", "C", "C", "D", "D"], 2], note="enough variety to fill gaps"),
            dict(args=[["A", "A", "A", "B", "B", "B"], 2], note="two letters tie for the most"),
            dict(args=[["A", "A", "A", "A", "B", "C", "D", "E", "F", "G"], 2], note="many letters to fill idle slots"),
            dict(args=[["Z", "Z"], 100], note="maximum cooldown"),
        ],
        gen=lambda r: [[r.choice("ABCDE"[: r.randint(1, 5)]) for _ in range(r.randint(1, 25))], r.randint(0, 5)],
        brute="""class Solution:
    def least_time(self, jobs, n):
        c = sorted(Counter(jobs).values())
        top = c[-1]
        ties = c.count(top)
        return max(len(jobs), (top - 1) * (n + 1) + ties)
""",
        mistake_hints={"wrong": "When a count goes to zero, don't put it back. And remember the clock still ticks when the heap is empty but letters are cooling (idle time).",
                       "TLE": "Make sure time always moves forward by 1 each loop and that the loop ends when both the heap and the queue are empty."},
    ),
    dict(
        id="hp-mini-feed",
        title="Campus Microblog Feed",
        difficulty="Medium",
        tags=["Heap", "Design", "Hash Map"],
        statement="""Design a tiny social feed for a campus app. Implement the class `MiniFeed`:

- `MiniFeed()` starts with no users, posts or follows.
- `post(user_id, post_id)` user `user_id` publishes a post with a unique id `post_id`.
- `get_feed(user_id)` returns up to **10** post ids from the user and the people they follow, **most recent first**.
- `follow(follower_id, followee_id)` the follower starts following the followee. Following yourself does nothing.
- `unfollow(follower_id, followee_id)` stops following. Unfollowing someone you don't follow does nothing.

"Most recent" means posted by a later call. Users exist as soon as they are mentioned.""",
        design="MiniFeed",
        starter="""class MiniFeed:

    def __init__(self):


    def post(self, user_id: int, post_id: int) -> None:


    def get_feed(self, user_id: int) -> List[int]:


    def follow(self, follower_id: int, followee_id: int) -> None:


    def unfollow(self, follower_id: int, followee_id: int) -> None:

""",
        examples=[
            dict(args=[["MiniFeed", "post", "get_feed", "follow", "post", "get_feed", "unfollow", "get_feed"],
                       [[], [1, 11], [1], [1, 2], [2, 22], [1], [1, 2], [1]]],
                 explain="User 1 posts 11 and sees [11]. After following user 2, who posts 22, the feed is [22, 11]. After unfollowing, it is [11] again."),
            dict(args=[["MiniFeed", "post", "post", "follow", "get_feed", "get_feed"],
                       [[], [3, 5], [3, 6], [3, 3], [3], [4]]],
                 explain="Following yourself does nothing special. User 4 has no posts and follows nobody, so their feed is empty."),
        ],
        constraints=["1 <= user_id, follower_id, followee_id <= 500", "Every post_id is unique.", "At most 3 * 10^4 calls in total."],
        hints=[
            "Give each post a global timestamp (a counter you increase on every post) so you can compare recency across users.",
            "Each user's posts are already in time order. The feed is a merge of several sorted lists, but you only need the first 10.",
            "Push the newest post of each relevant user into a heap keyed by -time. Pop 10 times, and after each pop push that user's next older post.",
        ],
        solution="""class MiniFeed:

    def __init__(self):
        self.time = 0
        self.posts = defaultdict(list)
        self.following = defaultdict(set)

    def post(self, user_id: int, post_id: int) -> None:
        self.time += 1
        self.posts[user_id].append((self.time, post_id))

    def get_feed(self, user_id: int) -> List[int]:
        heap = []
        for person in self.following[user_id] | {user_id}:
            mine = self.posts[person]
            if mine:
                i = len(mine) - 1
                heapq.heappush(heap, (-mine[i][0], mine[i][1], person, i))
        feed = []
        while heap and len(feed) < 10:
            _, post_id, person, i = heapq.heappop(heap)
            feed.append(post_id)
            if i > 0:
                t, older = self.posts[person][i - 1]
                heapq.heappush(heap, (-t, older, person, i - 1))
        return feed

    def follow(self, follower_id: int, followee_id: int) -> None:
        if follower_id != followee_id:
            self.following[follower_id].add(followee_id)

    def unfollow(self, follower_id: int, followee_id: int) -> None:
        self.following[follower_id].discard(followee_id)
""",
        walkthrough=[
            ["self.time = 0", "A global clock. Every post gets the next number, so a bigger number always means more recent, across all users."],
            ["self.posts = defaultdict(list)", "user -> list of (time, post_id), oldest first. defaultdict means a new user starts with an empty list automatically."],
            ["self.following = defaultdict(set)", "user -> set of people they follow. A set makes follow and unfollow O(1) and ignores repeats."],
            ["self.time += 1; self.posts[user_id].append((self.time, post_id))", "Stamp the post and add it to the end of that user's list, which keeps each list sorted by time."],
            ["for person in self.following[user_id] | {user_id}:", "The feed includes the user's own posts, so union their followees with themselves."],
            ["heapq.heappush(heap, (-mine[i][0], mine[i][1], person, i))", "Push only each person's newest post. -time makes the newest pop first. We also store who posted it and its index so we can step to the next older one."],
            ["while heap and len(feed) < 10:", "Stop after 10 posts or when every list is exhausted."],
            ["_, post_id, person, i = heapq.heappop(heap)", "The most recent post among all candidates."],
            ["if i > 0: ... heapq.heappush(heap, (-t, older, person, i - 1))", "That person's next older post becomes a candidate. This is the 'merge k sorted lists' pattern: one candidate per list in the heap."],
            ["if follower_id != followee_id: self.following[follower_id].add(followee_id)", "Ignore self-follows; we already add the user themselves in get_feed."],
            ["self.following[follower_id].discard(followee_id)", "`discard` (unlike `remove`) does not raise an error if the followee is not in the set."],
        ],
        approach="Store each user's posts with a global timestamp and each user's followees in a set. For the feed, merge the relevant users' post lists newest-first with a heap, stopping after 10.",
        complexity=["post/follow/unfollow O(1); get_feed O(f log f) for f followees", "O(users + posts + follows)"],
        tests=[
            dict(args=[["MiniFeed", "get_feed"], [[], [1]]], note="feed of a user with nothing"),
            dict(args=[["MiniFeed", "post", "post", "post", "post", "post", "post", "post", "post", "post", "post", "post", "post", "get_feed"],
                       [[], [1, 1], [1, 2], [1, 3], [1, 4], [1, 5], [1, 6], [1, 7], [1, 8], [1, 9], [1, 10], [1, 11], [1, 12], [1]]],
                  note="more than 10 posts, only the newest 10"),
            dict(args=[["MiniFeed", "follow", "follow", "post", "get_feed"], [[], [1, 2], [1, 2], [2, 7], [1]]], note="following twice is the same as once"),
            dict(args=[["MiniFeed", "unfollow", "post", "get_feed"], [[], [1, 2], [1, 5], [1]]], note="unfollow someone never followed"),
            dict(args=[["MiniFeed", "follow", "post", "unfollow", "get_feed"], [[], [1, 1], [1, 4], [1, 1], [1]]], note="unfollowing yourself still shows your posts"),
            dict(args=[["MiniFeed", "post", "post", "post", "follow", "follow", "get_feed"],
                       [[], [2, 20], [3, 30], [2, 21], [1, 2], [1, 3], [1]]], note="interleaved posts from two followees"),
            dict(args=[["MiniFeed", "follow", "post", "get_feed", "get_feed"], [[], [1, 2], [2, 9], [2], [1]]], note="follow is one-way"),
            dict(args=[["MiniFeed", "post", "follow", "unfollow", "follow", "get_feed"],
                       [[], [5, 50], [6, 5], [6, 5], [6, 5], [6]]], note="follow again after unfollow"),
        ],
        gen=_gen_feed,
        brute="""class MiniFeed:
    def __init__(self):
        self.all = []
        self.f = {}

    def post(self, user_id, post_id):
        self.all.append((user_id, post_id))

    def get_feed(self, user_id):
        people = self.f.get(user_id, set()) | {user_id}
        out = []
        for u, p in reversed(self.all):
            if u in people:
                out.append(p)
            if len(out) == 10:
                break
        return out

    def follow(self, a, b):
        if a != b:
            self.f.setdefault(a, set()).add(b)

    def unfollow(self, a, b):
        self.f.get(a, set()).discard(b)
""",
        mistake_hints={"wrong": "Use one global counter for time (not per user), include the user's own posts, and ignore self-follows.",
                       "KeyError": "Use defaultdict or .get(), and `discard` instead of `remove` when unfollowing."},
    ),
    dict(
        id="hp-running-median",
        title="Live Median of Sensor Readings",
        difficulty="Hard",
        tags=["Heap", "Design", "Data Stream"],
        statement="""A sensor sends integer readings one at a time. Build a class `MedianTracker`:

- `MedianTracker()` starts empty.
- `add_num(num)` records a reading.
- `find_median()` returns the median of all readings so far as a float. With an odd count it is the middle value; with an even count it is the average of the two middle values.

`find_median` is only called after at least one reading.""",
        design="MedianTracker",
        compare="float",
        starter="""class MedianTracker:

    def __init__(self):


    def add_num(self, num: int) -> None:


    def find_median(self) -> float:

""",
        examples=[
            dict(args=[["MedianTracker", "add_num", "find_median", "add_num", "find_median", "add_num", "find_median"],
                       [[], [4], [], [10], [], [1], []]],
                 explain="[4] gives 4.0. [4, 10] gives 7.0. [1, 4, 10] gives 4.0."),
            dict(args=[["MedianTracker", "add_num", "add_num", "add_num", "add_num", "find_median"],
                       [[], [-2], [3], [8], [-7], []]],
                 explain="Sorted: [-7, -2, 3, 8]. Middle two are -2 and 3, average 0.5."),
        ],
        constraints=["-10^5 <= num <= 10^5", "At most 5 * 10^4 calls in total.", "find_median is called only when at least one reading exists."],
        hints=[
            "Keeping a sorted list costs O(n) per insert. You only ever need the one or two middle values.",
            "Split the readings into a smaller half and a larger half. The median comes from the top of the smaller half and the bottom of the larger half.",
            "Smaller half: max-heap (store negatives). Larger half: min-heap. Keep their sizes equal, or the smaller half one bigger.",
            "To add: push into the smaller half, move its max over to the larger half, then if the larger half got bigger, move its min back.",
        ],
        solution="""class MedianTracker:

    def __init__(self):
        self.low = []
        self.high = []

    def add_num(self, num: int) -> None:
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def find_median(self) -> float:
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2
""",
        walkthrough=[
            ["self.low = []", "Max-heap (negated values) holding the smaller half. Its top, -low[0], is the largest of the small values."],
            ["self.high = []", "Min-heap holding the larger half. Its top, high[0], is the smallest of the big values."],
            ["heapq.heappush(self.low, -num)", "Start by putting the new reading in the small half."],
            ["heapq.heappush(self.high, -heapq.heappop(self.low))", "Move the largest value of the small half over to the big half. This guarantees every value in low is <= every value in high, even if num was huge."],
            ["if len(self.high) > len(self.low): heapq.heappush(self.low, -heapq.heappop(self.high))", "Rebalance: we want low to have the same size as high or exactly one more. If high got bigger, move its smallest back."],
            ["if len(self.low) > len(self.high): return float(-self.low[0])", "Odd count: low has the extra value, and its max is the middle one. float() because the method promises a float."],
            ["return (-self.low[0] + self.high[0]) / 2", "Even count: average the two middle values. In Python 3, `/` always gives a float."],
        ],
        approach="Two heaps: a max-heap for the lower half and a min-heap for the upper half, balanced so low has the same size or one more. The median is low's top, or the average of both tops.",
        complexity=["add_num O(log n), find_median O(1)", "O(n)"],
        tests=[
            dict(args=[["MedianTracker", "add_num", "find_median"], [[], [5], []]], note="single reading"),
            dict(args=[["MedianTracker", "add_num", "add_num", "find_median"], [[], [1], [2], []]], note="two readings average to a .5"),
            dict(args=[["MedianTracker", "add_num", "add_num", "add_num", "find_median"], [[], [3], [3], [3], []]], note="all the same"),
            dict(args=[["MedianTracker", "add_num", "add_num", "add_num", "add_num", "find_median"], [[], [-1], [-2], [-3], [-4], []]], note="all negative, decreasing"),
            dict(args=[["MedianTracker", "add_num", "find_median", "add_num", "find_median", "add_num", "find_median", "add_num", "find_median"],
                       [[], [1], [], [2], [], [3], [], [4], []]], note="increasing input"),
            dict(args=[["MedianTracker", "add_num", "add_num", "find_median", "add_num", "find_median"],
                       [[], [100000], [-100000], [], [0], []]], note="extreme values"),
            dict(args=[["MedianTracker", "add_num", "add_num", "add_num", "find_median", "add_num", "find_median"],
                       [[], [10], [1], [9], [], [2], []]], note="readings alternate between big and small"),
            dict(args=[["MedianTracker", "add_num", "add_num", "find_median", "find_median"], [[], [7], [8], [], []]], note="median asked twice in a row"),
        ],
        gen=_gen_median,
        brute="""class MedianTracker:
    def __init__(self):
        self.a = []

    def add_num(self, num):
        insort(self.a, num)

    def find_median(self):
        n = len(self.a)
        if n % 2:
            return float(self.a[n // 2])
        return (self.a[n // 2 - 1] + self.a[n // 2]) / 2
""",
        mistake_hints={"wrong": "Check the invariant after every add: every value in low <= every value in high, and len(low) is len(high) or len(high) + 1. Remember low stores negatives.",
                       "TLE": "Sorting on every find_median is O(n log n) per call. Two heaps make add O(log n) and find O(1)."},
    ),
    dict(
        id="hp-project-capital",
        title="Startup Funding Rounds",
        difficulty="Hard",
        tags=["Heap", "Greedy", "Sorting"],
        statement="""A small startup has `w` dollars of capital and can finish at most `k` projects before its next pitch. Project `i` needs at least `capital[i]` dollars on hand to start (the money is not spent) and adds a pure profit of `profits[i]` to the capital when finished. Each project can be done at most once, one at a time.

Choose projects to **maximize** the final capital and return it.""",
        fn="max_capital",
        params=[("k", "int"), ("w", "int"), ("profits", "List[int]"), ("capital", "List[int]")],
        ret="int",
        examples=[
            dict(args=[2, 0, [1, 2, 3], [0, 1, 1]], explain="With 0 dollars only project 0 is open: capital 1. Now projects 1 and 2 are open; take project 2 (profit 3). Final 4."),
            dict(args=[3, 1, [5, 2, 4], [3, 0, 1]], explain="Take project 2 (needs 1, gives 4): capital 5. Take project 0 (needs 3, gives 5): 10. Take project 1: 12."),
            dict(args=[1, 0, [10], [1]], explain="Nothing is affordable, so the capital stays 0."),
        ],
        constraints=["1 <= k <= 10^5", "0 <= w <= 10^9", "1 <= len(profits) == len(capital) <= 10^5", "0 <= profits[i] <= 10^4", "0 <= capital[i] <= 10^9"],
        hints=[
            "Profits never hurt, and capital only grows. Among the projects you can afford right now, which one should you take?",
            "Taking the most profitable affordable project is always safe: it unlocks at least as many projects as any other choice.",
            "Sort projects by required capital. Walk a pointer forward to add every newly affordable project to a max-heap of profits, then pop the best.",
        ],
        solution="""class Solution:
    def max_capital(self, k: int, w: int, profits: List[int], capital: List[int]) -> int:
        projects = sorted(zip(capital, profits))
        available = []
        i = 0
        for _ in range(k):
            while i < len(projects) and projects[i][0] <= w:
                heapq.heappush(available, -projects[i][1])
                i += 1
            if not available:
                break
            w -= heapq.heappop(available)
        return w
""",
        walkthrough=[
            ["projects = sorted(zip(capital, profits))", "Pair each project's requirement with its profit and sort by requirement. Now the affordable ones are always a prefix of this list."],
            ["available = []", "Max-heap (negated) of profits for projects we can afford but have not done."],
            ["i = 0", "Pointer to the first project not yet moved into `available`."],
            ["for _ in range(k):", "We may do at most k projects."],
            ["while i < len(projects) and projects[i][0] <= w: ...", "Capital only grows, so once a project is affordable it stays affordable. Move every newly affordable project into the heap. Each project is pushed at most once overall."],
            ["if not available: break", "Nothing affordable is left, and capital can't grow, so stop early."],
            ["w -= heapq.heappop(available)", "Take the most profitable affordable project. The heap stores -profit, so subtracting it adds the profit."],
            ["return w", "Final capital."],
        ],
        approach="Greedy with a sorted list and a max-heap. Sort by required capital; before each pick, push every project you can now afford onto a max-heap of profits; take the top. Since capital only grows, the most profitable affordable project is always the best move.",
        complexity=["O(n log n + k log n)", "O(n)"],
        tests=[
            dict(args=[1, 0, [1], [0]], note="single affordable project"),
            dict(args=[5, 0, [1], [0]], note="k larger than the number of projects"),
            dict(args=[3, 0, [5, 6], [1, 2]], note="nothing affordable at the start"),
            dict(args=[2, 10, [0, 0, 0], [0, 0, 0]], note="all profits zero"),
            dict(args=[2, 0, [3, 3, 3], [0, 0, 0]], note="all projects identical"),
            dict(args=[3, 0, [1, 1, 1], [0, 1, 2]], note="each project unlocks the next"),
            dict(args=[1, 5, [1, 100, 50], [0, 6, 5]], note="best project is just out of reach"),
            dict(args=[2, 1000000000, [10000, 1], [1000000000, 0]], note="large capital values"),
        ],
        gen=_gen_capital,
        brute="""class Solution:
    def max_capital(self, k, w, profits, capital):
        used = [False] * len(profits)
        for _ in range(k):
            best = -1
            for j in range(len(profits)):
                if not used[j] and capital[j] <= w and (best == -1 or profits[j] > profits[best]):
                    best = j
            if best == -1:
                break
            used[best] = True
            w += profits[best]
        return w
""",
        mistake_hints={"TLE": "Don't rescan all projects for each pick. Sort by capital once and move a pointer forward; each project enters the heap once.",
                       "wrong": "Required capital is not spent. Only add the profit. And stop early when nothing is affordable."},
    ),
]


# ---------- Learn walkthroughs and extra guided steps (second pass) ----------

_LEARN = {
    "hp-smash-stones": dict(
        restate="""You have a pile of numbers (rock weights). Over and over: take the two biggest, throw both away, and if they were different, put their difference back into the pile. Stop when 0 or 1 numbers remain and report that number (or 0).

Tiny example: `[10, 4]` gives one turn: 10 and 4 leave 6, so the answer is 6.""",
        brute="""Sort the list every turn and take the last two:

```python
class Solution:
    def last_rock(self, stones: List[int]) -> int:
        s = list(stones)
        while len(s) > 1:
            s.sort()
            x = s.pop()
            y = s.pop()
            if x != y:
                s.append(x - y)
        return s[0] if s else 0
```

Each sort is O(n log n), and there can be up to n turns, so this is **O(n^2 log n)**. With n = 30 that is fine in practice, but it is the wrong habit: we re-sort a list that barely changed. In a bigger version (n = 10^5) it would be around 10^11 steps.""",
        insight="""The phrase "pick the **two heaviest**" repeated **every turn** on a pile that keeps changing is the textbook signal for a **heap**. A heap hands you the maximum in O(log n) after each insert, with no re-sorting.

Python's `heapq` is a min-heap, so use the lesson's **max-heap by negation** trick: store `-weight`, and negate again when you pop.""",
        trace="""Example 1: `stones = [3, 8, 2, 6, 1]`. The heap stores negatives, but here we show the real weights left.

| Turn | Pop first | Pop second | Push back | Rocks left |
| --- | --- | --- | --- | --- |
| start | | | | 8, 6, 3, 2, 1 |
| 1 | 8 | 6 | 2 | 3, 2, 2, 1 |
| 2 | 3 | 2 | 1 | 2, 1, 1 |
| 3 | 2 | 1 | 1 | 1, 1 |
| 4 | 1 | 1 | nothing | (empty) |

The heap is empty, so the answer is **0**.""",
        chunks=[
            dict(code="""class Solution:
    def last_rock(self, stones: List[int]) -> int:
        heap = [-s for s in stones]
        heapq.heapify(heap)""",
                 explain="""**Set up a max-heap.**
- `[-s for s in stones]` is a list comprehension that builds a new list with every weight negated. The heaviest rock becomes the most negative number.
- `heapq.heapify(heap)` rearranges that list in place into heap order in O(n). Now `heap[0]` is the smallest stored number, which is the heaviest real rock."""),
            dict(code="""        while len(heap) > 1:
            first = -heapq.heappop(heap)
            second = -heapq.heappop(heap)""",
                 explain="""**Play turns while two rocks exist.**
- The loop condition `len(heap) > 1` means we need at least two rocks to smash.
- Each `heappop` removes the smallest stored number (the heaviest rock). The minus sign turns it back into a positive weight. Because we pop the heaviest first, `first >= second`."""),
            dict(code="""            if first != second:
                heapq.heappush(heap, -(first - second))""",
                 explain="""**Push back the leftover.**
- Equal rocks destroy each other, so nothing goes back.
- Otherwise a rock of weight `first - second` survives. We push its **negative** so the heap stays a max-heap. Pushing a positive here is the most common bug."""),
            dict(code="""        return -heap[0] if heap else 0""",
                 explain="""**Answer.** A conditional expression: if one rock remains, negate the stored value back to its weight; if the heap is empty, return 0. Checking `if heap` first avoids an IndexError on an empty list."""),
        ],
    ),
    "hp-stream-rank": dict(
        restate="""Scores keep arriving one at a time. After each new score, report the k-th biggest score seen so far (with k fixed at the start).

Tiny example: k = 1 means "report the maximum so far". Scores -3 then 5 give answers -3 then 5.""",
        brute="""Keep every score in a list and sort it after each add:

```python
class StreamRank:
    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.all = list(nums)

    def add(self, val: int) -> int:
        self.all.append(val)
        ordered = sorted(self.all, reverse=True)  # sorts everything again
        return ordered[self.k - 1]
```

Each add costs O(n log n) for n scores so far. With 10^4 starting scores and 10^4 adds, that is about 10^4 * (2 * 10^4 * 15), roughly 3 * 10^9 steps. Too slow.""",
        insight="""Scores are **never removed**. Once k scores beat some value, that value can never become the k-th largest again. So we only ever need the **top k**.

That is the lesson's **heap of size k** trick: keep a **min**-heap of the k largest. The weakest of them sits at `heap[0]`, which is both the answer and the one to throw out when a better score arrives. The words "k-th largest" plus "stream" point straight at it.""",
        trace="""Example 1: k = 3, starting scores `[6, 2, 9]`, then add 4, 10, 7, 1.

| Step | Push | Heap size > 3? | Heap after (sorted for reading) | Return heap[0] |
| --- | --- | --- | --- | --- |
| init | 6, 2, 9 | no | 2, 6, 9 | (ignored) |
| add(4) | 4 | yes, pop 2 | 4, 6, 9 | **4** |
| add(10) | 10 | yes, pop 4 | 6, 9, 10 | **6** |
| add(7) | 7 | yes, pop 6 | 7, 9, 10 | **7** |
| add(1) | 1 | yes, pop 1 | 7, 9, 10 | **7** |""",
        chunks=[
            dict(code="""class StreamRank:

    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.heap = []""",
                 explain="""**State.** A design problem keeps data on `self` between calls.
- `self.k` remembers k.
- `self.heap` will be a min-heap holding at most k scores: the k largest seen so far."""),
            dict(code="""        for x in nums:
            self.add(x)""",
                 explain="""**Reuse add for the starting scores.** Feeding them through `add` keeps the heap rule in one place. The return values are ignored here, and since `add` pushes before reading `heap[0]`, it never reads an empty heap."""),
            dict(code="""    def add(self, val: int) -> int:
        heapq.heappush(self.heap, val)
        if len(self.heap) > self.k:
            heapq.heappop(self.heap)""",
                 explain="""**Push, then trim to k.**
- Every new score is a candidate, so push it (O(log k)).
- If we now hold k + 1 scores, `heappop` removes the smallest. Exactly k scores beat it, so it can never be the k-th largest again."""),
            dict(code="""        return self.heap[0]""",
                 explain="""**Answer.** The heap holds the k largest scores, and `heap[0]` is the smallest of them, which is by definition the k-th largest."""),
        ],
    ),
    "hp-kth-largest-array": dict(
        restate="""Given a list of numbers and a k, return the value that would be in position k if you sorted the list from biggest to smallest (counting duplicates).

Tiny example: `[12, 5, 30, 7, 19]` with k = 2. Biggest to smallest: 30, 19, ... so the answer is 19.""",
        brute="""Sort everything and index:

```python
class Solution:
    def kth_biggest(self, sales: List[int], k: int) -> int:
        return sorted(sales, reverse=True)[k - 1]
```

This is **O(n log n)**, about 10^5 * 17 = 1.7 * 10^6 steps at the max size, which actually passes. It is a fine first answer in an interview. The follow-up is: can you avoid ordering all n values when you only care about k of them?""",
        insight="""You never need the order of the small values, only the **k biggest**. Keep exactly those with the lesson's **heap of size k** template: a min-heap where the weakest of the top k sits at the root and is easy to evict. That gives **O(n log k)**, which beats sorting when k is small.""",
        trace="""Example 1: `sales = [12, 5, 30, 7, 19]`, k = 2.

| x | Push | Size > 2? | Heap after (sorted for reading) |
| --- | --- | --- | --- |
| 12 | 12 | no | 12 |
| 5 | 5 | no | 5, 12 |
| 30 | 30 | yes, pop 5 | 12, 30 |
| 7 | 7 | yes, pop 7 | 12, 30 |
| 19 | 19 | yes, pop 12 | 19, 30 |

`heap[0] = 19`, the 2nd largest.""",
        chunks=[
            dict(code="""class Solution:
    def kth_biggest(self, sales: List[int], k: int) -> int:
        heap = []""",
                 explain="""**Set up.** `heap` is a plain list that `heapq` will keep in min-heap order. It will hold the k largest values seen so far."""),
            dict(code="""        for x in sales:
            heapq.heappush(heap, x)
            if len(heap) > k:
                heapq.heappop(heap)""",
                 explain="""**One pass, trimming to k.**
- Push every value; any of them might be in the top k.
- When the heap has k + 1 values, the smallest one is beaten by k others, so `heappop` throws it away. The heap never exceeds k + 1 items, so each step costs O(log k)."""),
            dict(code="""        return heap[0]""",
                 explain="""**Answer.** After the loop the heap holds the k largest values, and its root (the smallest of them) is the k-th largest."""),
        ],
    ),
    "hp-closest-points": dict(
        restate="""You get a list of (x, y) points and a number k. Return the k points that are nearest to (0, 0). Order of the output does not matter.

Tiny example: points (5, 5) and (0, 3), k = 1. (0, 3) is 3 away and (5, 5) is about 7 away, so return [[0, 3]].""",
        brute="""Sort all points by distance and take the first k:

```python
class Solution:
    def nearest_k(self, points: List[List[int]], k: int) -> List[List[int]]:
        return sorted(points, key=lambda p: p[0] ** 2 + p[1] ** 2)[:k]
```

**O(n log n)**: about 10^4 * 14 steps at the max size, which passes. The heap version is **O(n log k)**, better when k is much smaller than n, and it works even if points arrive as a stream.""",
        insight=""""The k closest" is "the k **smallest** distances", the same shape as "k largest" but flipped. Use the **heap of size k** trick, keeping the k best so far with the **worst of them on top** so it is cheap to evict. The worst of the closest is the **farthest**, so we need a max-heap on distance: push `-distance` (negation trick) inside a tuple `(-dist, x, y)`.

Also: comparing squared distances gives the same order as real distances, so skip the square root.""",
        trace="""Example 1: `points = [[3, 4], [1, -1], [-2, 0], [6, 1]]`, k = 2. Squared distances: 25, 2, 4, 37.

| Point | dist | Push | Size > 2? | Kept (farthest first) |
| --- | --- | --- | --- | --- |
| [3, 4] | 25 | (-25, 3, 4) | no | [3,4] |
| [1, -1] | 2 | (-2, 1, -1) | no | [3,4], [1,-1] |
| [-2, 0] | 4 | (-4, -2, 0) | yes, pop -25 ([3,4]) | [-2,0], [1,-1] |
| [6, 1] | 37 | (-37, 6, 1) | yes, pop -37 ([6,1]) | [-2,0], [1,-1] |

Return `[[-2, 0], [1, -1]]` (any order).""",
        chunks=[
            dict(code="""class Solution:
    def nearest_k(self, points: List[List[int]], k: int) -> List[List[int]]:
        heap = []""",
                 explain="""**Set up.** The heap will hold at most k tuples, with the farthest kept point on top."""),
            dict(code="""        for x, y in points:
            dist = x * x + y * y""",
                 explain="""**Squared distance.** `for x, y in points` unpacks each `[x, y]`. The true distance is `sqrt(x*x + y*y)`, but sqrt never changes which number is bigger, so comparing squares is enough and keeps everything in integers."""),
            dict(code="""            heapq.heappush(heap, (-dist, x, y))
            if len(heap) > k:
                heapq.heappop(heap)""",
                 explain="""**Size-k max-heap.**
- A tuple compares by its first item, so `-dist` decides the order. The most negative value (the farthest point) is at `heap[0]`.
- When we hold k + 1 points, pop the farthest. It can't be among the k closest."""),
            dict(code="""        return [[x, y] for _, x, y in heap]""",
                 explain="""**Answer.** Unpack each tuple, ignore the distance (`_` is a conventional name for a value you don't use), and return the coordinates."""),
        ],
    ),
    "hp-k-smallest-pairs": dict(
        restate="""Two sorted price lists. An outfit takes one price from each list and costs their sum. Return the k cheapest outfits.

Tiny example: shirts [1, 4], pants [2, 3], k = 2. Sums: 1+2 = 3, 1+3 = 4, 4+2 = 6, 4+3 = 7. The two cheapest are [1, 2] and [1, 3].""",
        brute="""Build every pair, sort by sum, keep k:

```python
class Solution:
    def cheapest_outfits(self, shirts: List[int], pants: List[int], k: int) -> List[List[int]]:
        allp = [[u, v] for u in shirts for v in pants]
        allp.sort(key=lambda p: p[0] + p[1])
        return allp[:k]
```

With 1000 prices in each list that is 10^6 pairs and a sort of 10^6 items (about 2 * 10^7 steps), plus a lot of memory, even when k is 3.""",
        insight="""Picture a grid: row i is `shirts[i]`, column j is `pants[j]`, the cell holds the sum. Because both lists are sorted, **every row increases left to right**. So each row is a sorted list, and the k cheapest cells are the first k items of **merging those sorted rows**.

Merging sorted lists is a classic heap job: keep one candidate per row (its next unused cell) in a min-heap, pop the cheapest, and push that row's next cell. It is the lesson's "tuples for priorities" idea: `(sum, i, j)`.""",
        trace="""Example 1: shirts `[1, 4, 10]`, pants `[2, 3, 8]`, k = 3. Seed with column 0 of each row: (3, 0, 0), (6, 1, 0), (12, 2, 0).

| Step | Pop (sum, i, j) | Take | Push next in row |
| --- | --- | --- | --- |
| 1 | (3, 0, 0) | [1, 2] | (4, 0, 1) |
| 2 | (4, 0, 1) | [1, 3] | (9, 0, 2) |
| 3 | (6, 1, 0) | [4, 2] | (7, 1, 1) |

Three outfits taken: `[[1, 2], [1, 3], [4, 2]]`.""",
        chunks=[
            dict(code="""class Solution:
    def cheapest_outfits(self, shirts: List[int], pants: List[int], k: int) -> List[List[int]]:
        heap = [(shirts[i] + pants[0], i, 0) for i in range(min(k, len(shirts)))]
        heapq.heapify(heap)""",
                 explain="""**Seed one candidate per row.**
- Row i's cheapest cell is column 0, so push `(sum, i, 0)`. Storing the indexes lets us find the next cell later.
- Only the first k rows can matter: row k or later starts with a sum at least as big as k other cells.
- `heapify` builds the min-heap in O(k)."""),
            dict(code="""        result = []
        while heap and len(result) < k:
            total, i, j = heapq.heappop(heap)
            result.append([shirts[i], pants[j]])""",
                 explain="""**Take the cheapest remaining outfit.** Every cell not yet taken is at least as expensive as some candidate in the heap (it lies to the right of one in its row), so the heap's minimum is the global minimum. Record the actual prices."""),
            dict(code="""            if j + 1 < len(pants):
                heapq.heappush(heap, (shirts[i] + pants[j + 1], i, j + 1))""",
                 explain="""**Advance in that row.** The next cheapest cell in row i is one column right. Push it if it exists. Each pop pushes at most one item, so the heap stays at about k items."""),
            dict(code="""        return result""",
                 explain="""**Answer.** k pairs, in increasing order of cost."""),
        ],
    ),
    "hp-task-cooldown": dict(
        restate="""You have a bag of jobs labeled with letters. Each job takes 1 time unit. Two jobs with the same letter must be at least n units apart (other letters or idle time can fill the gap). Find the shortest total time.

Tiny example: jobs X, X, X with n = 3. You must wait 3 units between Xs: X _ _ _ X _ _ _ X, so 9 units.""",
        brute="""Try every order of the jobs, insert the idle time each order forces, and keep the best. With m jobs that is up to m! orders: 10! is already 3.6 million, and the limit is 10^4 jobs. Hopeless.

In code:

```python
class Solution:
    def least_time(self, jobs: List[str], n: int) -> int:
        best = inf
        for order in permutations(jobs):
            last_run = {}  # job -> the time slot it last ran in
            time = 0
            for job in order:
                if job in last_run:
                    # idle until n slots have passed since this job last ran
                    time = max(time, last_run[job] + n + 1)
                last_run[job] = time
                time += 1
            best = min(best, time)
        return best
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Only the **count** of each letter matters. Greedy rule: at every time unit, run the ready letter with the **most jobs left**. The letter with the biggest pile is the one most likely to force idle time at the end, so you want to chip away at it as early as possible.

"The one with the most left, every step, while things change" means a **max-heap** (negated counts, from the lesson). Letters that just ran wait in a **queue** until their cooldown ends, then go back in the heap.""",
        trace="""Example 1: jobs A A A B B C, n = 2. Counts A:3, B:2, C:1.

| time | Run | Left after | Cooling queue after this unit (letter, ready time) | Moved back to heap |
| --- | --- | --- | --- | --- |
| 1 | A | A:2 | (A, 3) | |
| 2 | B | B:1 | (A, 3), (B, 4) | |
| 3 | C | C:0, done | (B, 4) | A |
| 4 | A | A:1 | (A, 6) | B |
| 5 | B | B:0, done | (A, 6) | |
| 6 | idle | | (empty) | A |
| 7 | A | A:0, done | (empty) | |

Both the heap and the queue are empty, so the answer is **7**.""",
        chunks=[
            dict(code="""class Solution:
    def least_time(self, jobs: List[str], n: int) -> int:
        heap = [-c for c in Counter(jobs).values()]
        heapq.heapify(heap)""",
                 explain="""**Counts in a max-heap.** `Counter(jobs)` maps each letter to how many times it appears. We keep only the counts, negated so `heapq` pops the largest count first."""),
            dict(code="""        cooling = deque()
        time = 0""",
                 explain="""**Cooldown queue and clock.** `deque` is a double-ended queue with O(1) `popleft`. Each entry is `(negated count left, time it can go back)`. Letters enter in time order, so the front is always the next one to finish cooling."""),
            dict(code="""        while heap or cooling:
            time += 1""",
                 explain="""**One loop iteration = one time unit.** We keep ticking while any job remains, ready or cooling. The clock advances even if we end up idle."""),
            dict(code="""            if heap:
                left = heapq.heappop(heap) + 1
                if left != 0:
                    cooling.append((left, time + n))""",
                 explain="""**Run the most frequent ready letter.**
- Popping gives the most negative number, the biggest count. Adding 1 moves it toward 0, which means one fewer job (for example -3 becomes -2).
- If jobs remain, park it: it may run again after n more units, so it returns to the heap at the end of `time + n`.
- If the heap is empty, this unit is idle."""),
            dict(code="""            if cooling and cooling[0][1] == time:
                heapq.heappush(heap, cooling.popleft()[0])
        return time""",
                 explain="""**Wake up a letter whose cooldown just ended**, so it is available next unit. At most one letter can finish per unit (one letter runs per unit). When everything is done, `time` is the total length."""),
        ],
    ),
    "hp-mini-feed": dict(
        restate="""Build a tiny social network object. Users post items, follow and unfollow each other, and ask for their feed: the 10 newest posts written by themselves or by anyone they follow, newest first.

Tiny example: user 1 posts 11, follows user 2, who posts 22. User 1's feed is [22, 11].""",
        brute="""Keep one global list of every post in time order. For a feed, walk it backwards and keep posts by the user or their followees until you have 10.

This is **O(total posts)** per feed request in the worst case (if the user follows nobody who posts). With 3 * 10^4 calls it could be about 10^8 to 10^9 steps. It is a reasonable first answer, and it is exactly what the brute force in this problem does.

In code:

```python
class MiniFeed:
    def __init__(self):
        self.posts = []      # (user_id, post_id), oldest first
        self.following = {}  # user_id -> set of users they follow

    def post(self, user_id: int, post_id: int) -> None:
        self.posts.append((user_id, post_id))

    def get_feed(self, user_id: int) -> List[int]:
        people = self.following.get(user_id, set()) | {user_id}
        feed = []
        for author, post_id in reversed(self.posts):  # newest first, over every post
            if author in people:
                feed.append(post_id)
                if len(feed) == 10:
                    break
        return feed

    def follow(self, a: int, b: int) -> None:
        if a not in self.following:
            self.following[a] = set()
        self.following[a].add(b)

    def unfollow(self, a: int, b: int) -> None:
        if a in self.following:
            self.following[a].discard(b)  # discard: no error if b isn't there
```""",
        insight="""Each user's posts are **already sorted by time** (we append as they come). The feed is the first 10 items of **merging several sorted lists**, one per followed user. That is the same merge pattern as the k smallest pairs problem: put each list's newest post in a heap, pop the newest overall, and push the next older post from the same list.

Two supporting ideas: a **global counter** as a timestamp, so posts from different users can be compared, and a **set** per user for follows (O(1) add and remove, no duplicates).""",
        trace="""Example 1:

1. `post(1, 11)`: time 1. posts[1] = [(1, 11)].
2. `get_feed(1)`: people = {1}. Heap gets (-1, 11, user 1, index 0). Pop it: feed [11].
3. `follow(1, 2)`: following[1] = {2}.
4. `post(2, 22)`: time 2. posts[2] = [(2, 22)].
5. `get_feed(1)`: people = {1, 2}. Heap: (-1, 11, ...), (-2, 22, ...). Pop -2 first (newest): 22, then 11. Feed **[22, 11]**.
6. `unfollow(1, 2)`: following[1] = {}.
7. `get_feed(1)`: back to **[11]**.""",
        chunks=[
            dict(code="""class MiniFeed:

    def __init__(self):
        self.time = 0
        self.posts = defaultdict(list)
        self.following = defaultdict(set)""",
                 explain="""**State.**
- `self.time`: a global clock; larger means newer.
- `self.posts`: user -> list of `(time, post_id)`, oldest first. `defaultdict(list)` creates an empty list the first time a user is looked up, so there is no KeyError.
- `self.following`: user -> set of user ids they follow."""),
            dict(code="""    def post(self, user_id: int, post_id: int) -> None:
        self.time += 1
        self.posts[user_id].append((self.time, post_id))""",
                 explain="""**Post.** Stamp it with the next time and append. Appending keeps each user's list sorted by time, which the merge relies on."""),
            dict(code="""    def get_feed(self, user_id: int) -> List[int]:
        heap = []
        for person in self.following[user_id] | {user_id}:
            mine = self.posts[person]
            if mine:
                i = len(mine) - 1
                heapq.heappush(heap, (-mine[i][0], mine[i][1], person, i))""",
                 explain="""**Seed the merge.**
- `|` is set union: everyone they follow, plus themselves.
- For each person with posts, push only their newest post. The tuple is `(-time, post_id, person, index)`: negative time so the newest pops first, and person plus index so we can step to their next older post."""),
            dict(code="""        feed = []
        while heap and len(feed) < 10:
            _, post_id, person, i = heapq.heappop(heap)
            feed.append(post_id)
            if i > 0:
                t, older = self.posts[person][i - 1]
                heapq.heappush(heap, (-t, older, person, i - 1))
        return feed""",
                 explain="""**Pop the newest, push that person's next older post.** This is the merge-k-sorted-lists loop. It stops at 10 posts or when every list is used up. The heap never holds more than one post per person."""),
            dict(code="""    def follow(self, follower_id: int, followee_id: int) -> None:
        if follower_id != followee_id:
            self.following[follower_id].add(followee_id)

    def unfollow(self, follower_id: int, followee_id: int) -> None:
        self.following[follower_id].discard(followee_id)""",
                 explain="""**Follow and unfollow.**
- Ignore self-follows. The feed always includes the user anyway, and this way unfollowing yourself can't hide your own posts.
- `discard` removes the value if present and silently does nothing otherwise. `remove` would raise a KeyError."""),
        ],
    ),
    "hp-running-median": dict(
        restate="""Numbers arrive one by one. At any moment you may be asked for the median: the middle value of everything so far if you lined it up in order (or the average of the two middle values when the count is even).

Tiny example: 4, then 10, then 1. Medians: 4.0, then 7.0 (average of 4 and 10), then 4.0 (middle of 1, 4, 10).""",
        brute="""Keep a list, sort it when asked:

```python
class MedianTracker:
    def __init__(self):
        self.a = []

    def add_num(self, num: int) -> None:
        self.a.append(num)

    def find_median(self) -> float:
        s = sorted(self.a)  # sorts everything again on every call
        n = len(s)
        if n % 2 == 1:
            return float(s[n // 2])
        return (s[n // 2 - 1] + s[n // 2]) / 2
```

With 5 * 10^4 calls, sorting up to 5 * 10^4 items each time is around 10^10 steps. Keeping the list sorted with `insort` makes the median O(1) but each insert O(n) because the list shifts items, still about 10^9 in the worst case.""",
        insight="""The median only depends on the **one or two middle values**. Split the numbers into a **lower half** and an **upper half**:
- The lower half needs its **largest** value handy: a max-heap (negated, from the lesson).
- The upper half needs its **smallest** value handy: a min-heap.

Keep the halves balanced (equal sizes, or the lower half one bigger). Then the median is the top of the lower half, or the average of both tops. This is the lesson's **two-heap trick**; the words "median" and "stream" are the signal.""",
        trace="""Example 1: add 4, find, add 10, find, add 1, find. `low` shows real values (stored negated).

| Step | low (max-heap) | high (min-heap) | Median |
| --- | --- | --- | --- |
| add 4: push 4 to low, move 4 to high, high bigger so move 4 back | {4} | {} | |
| find | {4} | {} | low bigger: **4.0** |
| add 10: push to low, move max (10) to high | {4} | {10} | |
| find | {4} | {10} | equal sizes: (4 + 10) / 2 = **7.0** |
| add 1: push to low, move max (4) to high, high bigger so move min (4) back | {1, 4} | {10} | |
| find | {1, 4} | {10} | low bigger: **4.0** |""",
        chunks=[
            dict(code="""class MedianTracker:

    def __init__(self):
        self.low = []
        self.high = []""",
                 explain="""**Two heaps.**
- `low`: the smaller half, stored as negatives so it acts as a max-heap. `-self.low[0]` is its largest value.
- `high`: the larger half, a normal min-heap. `self.high[0]` is its smallest value."""),
            dict(code="""    def add_num(self, num: int) -> None:
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))""",
                 explain="""**Insert and keep the halves ordered.** First put the number in `low`. Then move `low`'s largest over to `high`. After this, everything in `low` is <= everything in `high`, no matter how big or small `num` was. Note the double negation: popping from `low` gives a negative, and we negate it back before pushing into `high`."""),
            dict(code="""        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))""",
                 explain="""**Rebalance sizes.** Our rule is `len(low) == len(high)` or `len(low) == len(high) + 1`. If `high` got bigger, move its smallest back into `low` (negated). Order is still fine because it was the smallest of the upper half."""),
            dict(code="""    def find_median(self) -> float:
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2""",
                 explain="""**Read the middle.**
- Odd count: `low` has the extra value, and its max is the middle one. `float(...)` because the method promises a float.
- Even count: average the two tops. In Python 3, `/` always returns a float (`//` would do integer division)."""),
        ],
    ),
    "hp-project-capital": dict(
        restate="""You have some money `w`. Each project has a minimum money requirement (you just need to have it, you don't spend it) and a profit. You may do up to k projects, one at a time. Pick projects to end with as much money as possible.

Tiny example: k = 1, w = 0, one project needing 1 dollar. You can't afford it, so you end with 0.""",
        brute="""Each round, scan every project, find the most profitable affordable one not done yet, and take it:

```python
class Solution:
    def max_capital(self, k: int, w: int, profits: List[int], capital: List[int]) -> int:
        n = len(profits)
        used = [False] * n
        for _ in range(k):
            best = -1  # index of the best project found this round
            for j in range(n):  # scan every project
                if used[j] or capital[j] > w:  # already done, or can't afford it
                    continue
                if best == -1 or profits[j] > profits[best]:
                    best = j
            if best == -1:  # nothing affordable is left
                break
            used[best] = True
            w += profits[best]
        return w
```

That is **O(k * n)**: with k = n = 10^5, about 10^10 steps. Trying every subset or order of projects would be even worse (2^n).""",
        insight="""Two observations:
1. **Capital only goes up**, so a project that is affordable now stays affordable forever. If projects are **sorted by requirement**, the affordable ones are always a growing prefix: one pointer can sweep forward and never go back.
2. Among affordable projects, taking the **most profitable** is always best: it raises capital the most, which unlocks at least as many projects as any other choice.

"Repeatedly take the best available thing while new things become available" is the heap signal. Use a **max-heap of profits** (negated) of the unlocked projects.""",
        trace="""Example 1: k = 2, w = 0, profits [1, 2, 3], capital [0, 1, 1]. Sorted (capital, profit): (0, 1), (1, 2), (1, 3).

| Round | Unlock (capital <= w) | Heap of profits | Take | w after |
| --- | --- | --- | --- | --- |
| 1 | (0, 1) | {1} | 1 | 1 |
| 2 | (1, 2), (1, 3) | {2, 3} | 3 | **4** |""",
        chunks=[
            dict(code="""class Solution:
    def max_capital(self, k: int, w: int, profits: List[int], capital: List[int]) -> int:
        projects = sorted(zip(capital, profits))
        available = []
        i = 0""",
                 explain="""**Set up.**
- `zip(capital, profits)` pairs each project's requirement with its profit; `sorted` orders them by requirement.
- `available` is a max-heap (negated profits) of projects we can afford but have not done.
- `i` points to the first project not yet unlocked."""),
            dict(code="""        for _ in range(k):
            while i < len(projects) and projects[i][0] <= w:
                heapq.heappush(available, -projects[i][1])
                i += 1""",
                 explain="""**Unlock everything now affordable.** Up to k rounds. Because capital never drops, every project we unlock stays valid, and the pointer only moves forward, so across all rounds each project is pushed once."""),
            dict(code="""            if not available:
                break
            w -= heapq.heappop(available)""",
                 explain="""**Take the best.**
- If nothing is affordable, capital can't grow, so further rounds are useless: stop.
- Otherwise pop the biggest profit. It is stored negated, so `w -= negative` adds the profit."""),
            dict(code="""        return w""",
                 explain="""**Answer.** The capital after at most k projects."""),
        ],
    ),
}

_EXTRA_GUIDED = {
    "hp-closest-points": [
        dict(kind="mcq", q="Do you need `math.sqrt` to decide which point is closer?",
             options=["Yes, otherwise the order is wrong", "No, comparing x*x + y*y gives the same order", "Only for negative coordinates", "Only when k > 1"],
             answer=1, explain="sqrt is increasing: a bigger squared distance always means a bigger distance. Skipping it avoids floats."),
        dict(kind="mcq", q="You keep the k closest points in a heap of size k. Which point should be on top, ready to be evicted?",
             options=["The closest", "The farthest of the k", "The newest", "The one with the smallest x"],
             answer=1, explain="When a new point arrives and the heap is too big, the farthest kept point is the one to drop. So you need a max-heap on distance: push -dist."),
        dict(kind="fill", q="Fill in the push and the trim.",
             code="dist = x * x + y * y\nheapq.heappush(heap, (___, x, y))\nif len(heap) > ___:\n    heapq.heappop(heap)",
             blanks=["-dist", "k"], explain="Negate the distance so the farthest point is the smallest tuple, then trim back to k."),
    ],
    "hp-k-smallest-pairs": [
        dict(kind="mcq", q="Think of a grid with shirts as rows and pants as columns. Since both lists are sorted, what is true about each row?",
             options=["It is random", "Its sums increase left to right", "Its sums decrease left to right", "All its sums are equal"],
             answer=1, explain="shirts[i] is fixed in a row and pants[j] grows with j, so the sums grow too. Each row is a sorted list."),
        dict(kind="mcq", q="You pop the cell (i, j) as the cheapest remaining outfit. Which cell should you push next?",
             options=["(i + 1, j + 1)", "(i, j + 1), the next cell in the same row", "Every cell in row i", "(0, 0)"],
             answer=1, explain="This is merging sorted lists: once a list's front is taken, its next item becomes the new front. The other rows' fronts are already in the heap."),
        dict(kind="fill", q="Fill in the seed tuple and the push after a pop.",
             code="heap = [(shirts[i] + pants[0], i, ___) for i in range(min(k, len(shirts)))]\n...\nif j + 1 < len(pants):\n    heapq.heappush(heap, (shirts[i] + pants[j + 1], i, ___))",
             blanks=["0", "j + 1|j+1"], explain="Each row starts at column 0, and after popping (i, j) the next candidate in that row is column j + 1."),
    ],
    "hp-task-cooldown": [
        dict(kind="mcq", q="Which information from `jobs` actually affects the answer?",
             options=["The order of the letters", "How many times each letter appears", "Which letter comes first alphabetically", "The length of the list only"],
             answer=1, explain="We may run jobs in any order, so only the counts matter. `Counter(jobs)` gives them."),
        dict(kind="mcq", q="Several letters are ready. Which should run now?",
             options=["The one with the fewest jobs left", "The one with the most jobs left", "Alphabetically first", "Any, it never matters"],
             answer=1, explain="The letter with the most jobs left is the one that forces idle time at the end if you delay it. Running it first spreads it out."),
        dict(kind="mcq", q="A letter just ran at time t with cooldown n. When may it run again?",
             options=["At t + 1", "At t + n", "At t + n + 1", "Never"],
             answer=2, explain="There must be at least n units between two runs, so the earliest is t + n + 1. That is why it goes back into the heap at the end of unit t + n."),
        dict(kind="fill", q="Fill in how a letter is parked after running and when it comes back.",
             code="left = heapq.heappop(heap) + 1\nif left != 0:\n    cooling.append((left, time + ___))\nif cooling and cooling[0][1] == ___:\n    heapq.heappush(heap, cooling.popleft()[0])",
             blanks=["n", "time"], explain="It becomes ready after n more units; once the clock reaches that time, move it back to the heap."),
    ],
    "hp-mini-feed": [
        dict(kind="mcq", q="How can you tell which of two posts by different users is newer?",
             options=["Compare post ids", "Keep a global counter and stamp every post", "Compare user ids", "Use the list index in each user's list"],
             answer=1, explain="Post ids are arbitrary and list indexes are per user. A single global counter gives a comparable timestamp."),
        dict(kind="mcq", q="Each followed user's posts are already in time order. The feed is the 10 newest across all of them. Which pattern is that?",
             options=["Sliding window", "Merging k sorted lists with a heap", "Binary search", "Two pointers"],
             answer=1, explain="Push each list's newest post, pop the newest overall, push the next older one from the same list."),
        dict(kind="mcq", q="What should `unfollow(3, 7)` do if user 3 never followed user 7?",
             options=["Raise an error", "Nothing", "Make 7 unfollow 3", "Delete user 7's posts"],
             answer=1, explain="The statement says to do nothing. `set.discard` does exactly that, while `set.remove` would raise a KeyError."),
        dict(kind="fill", q="Fill in the heap key so the newest post pops first, and the set method for unfollow.",
             code="heapq.heappush(heap, (___, mine[i][1], person, i))\n...\nself.following[follower_id].___(followee_id)",
             blanks=["-mine[i][0]", "discard"], explain="Negate the timestamp for newest-first, and use discard so a missing followee is ignored."),
    ],
    "hp-running-median": [
        dict(kind="mcq", q="To report the median you need at most which values?",
             options=["All of them, in order", "The one or two middle values", "The min and max", "The most recent value"],
             answer=1, explain="So keep the data split into two halves whose boundary values are cheap to read."),
        dict(kind="mcq", q="Which heaps hold the halves?",
             options=["Two min-heaps", "Two max-heaps", "Lower half in a max-heap, upper half in a min-heap", "Lower half in a min-heap, upper half in a max-heap"],
             answer=2, explain="We need the largest of the lower half and the smallest of the upper half, both at the tops."),
        dict(kind="mcq", q="The lower half has 3 values and the upper half has 3. Where is the median?",
             options=["Top of the lower half", "Top of the upper half", "Average of the two tops", "Middle of the lower heap list"],
             answer=2, explain="An even total means two middle values: the largest of the lower half and the smallest of the upper half."),
        dict(kind="fill", q="Fill in the moves in add_num.",
             code="heapq.heappush(self.low, ___)\nheapq.heappush(self.high, -heapq.heappop(self.low))\nif len(self.high) > len(self.low):\n    heapq.heappush(self.low, ___)",
             blanks=["-num", "-heapq.heappop(self.high)"], explain="low stores negatives. Push into low, pass its max to high, and move high's min back if high grew bigger."),
    ],
    "hp-project-capital": [
        dict(kind="mcq", q="Once a project is affordable, can it become unaffordable later?",
             options=["Yes, after you spend capital", "No, capital is never spent and profits are never negative", "Only if k runs out", "Only for the most profitable one"],
             answer=1, explain="Capital only grows, so the set of affordable projects only grows. Sorting by requirement lets a single pointer unlock them in order."),
        dict(kind="mcq", q="Several projects are affordable. Which should you take?",
             options=["The cheapest requirement", "The most profitable", "The one added first", "The least profitable, to save the best"],
             answer=1, explain="The biggest profit raises capital the most, which unlocks at least as much as any other choice. Saving it gains nothing."),
        dict(kind="fill", q="Fill in the unlock loop condition and the profit update.",
             code="while i < len(projects) and projects[i][0] <= ___:\n    heapq.heappush(available, -projects[i][1])\n    i += 1\nif not available:\n    break\nw ___ heapq.heappop(available)",
             blanks=["w", "-="], explain="Unlock while the requirement is within the current capital. The heap stores negative profits, so subtracting adds the profit."),
    ],
}

for _p in PROBLEMS:
    _p["learn"] = _LEARN[_p["id"]]
    if _p["id"] in _EXTRA_GUIDED:
        _p["guided"] = (_p.get("guided") or []) + _EXTRA_GUIDED[_p["id"]]
