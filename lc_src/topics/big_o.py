"""Foundations: Big-O and Complexity."""
from lc_helpers import frame, array, text, ints

# ---------- Visualizer traces ----------

NUMS = [2, 5, 8, 12, 16, 23, 38, 41, 47, 56, 61, 72, 77, 85, 91, 99]
TARGET = 77

LINEAR_CODE = """def linear_find(nums, target):
    for i in range(len(nums)):
        if nums[i] == target:
            return i
    return -1"""


def trace_linear():
    nums, target = NUMS, TARGET
    frames = [frame(f"Linear scan for {target} in a sorted list of {len(nums)} values. We check one index per step.",
                    array(nums, "nums"), line=1, vars={"i": "-", "steps": 0})]
    steps = 0
    for i in range(len(nums)):
        steps += 1
        if nums[i] == target:
            frames.append(frame(f"Step {steps}: nums[{i}] = {nums[i]} is the target. Found after {steps} checks.",
                                array(nums, "nums", {"i": i}, highlight=[i], done=list(range(i))), line=4,
                                vars={"i": i, "steps": steps}))
            break
        frames.append(frame(f"Step {steps}: nums[{i}] = {nums[i]} is not {target}. Move on by one.",
                            array(nums, "nums", {"i": i}, done=list(range(i))), line=3, vars={"i": i, "steps": steps}))
    frames.append(frame(f"Linear scan used {steps} steps. In the worst case it uses n = {len(nums)}. That is O(n).",
                        array(nums, "nums", done=list(range(steps))), text(f"{steps} steps", "cost"), line=4,
                        vars={"i": steps - 1, "steps": steps}))
    return frames


BINARY_CODE = """def binary_find(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1     # throw away the left half
        else:
            hi = mid - 1     # throw away the right half
    return -1"""


def trace_binary():
    nums, target = NUMS, TARGET
    lo, hi = 0, len(nums) - 1
    frames = [frame(f"Binary search for {target}. The live range is all {len(nums)} values.",
                    array(nums, "nums", {"lo": lo, "hi": hi}, window=[lo, hi]), line=2,
                    vars={"lo": lo, "hi": hi, "mid": "-", "range size": hi - lo + 1, "steps": 0})]
    steps = 0
    while lo <= hi:
        mid = (lo + hi) // 2
        steps += 1
        size = hi - lo + 1
        out = [i for i in range(len(nums)) if i < lo or i > hi]
        if nums[mid] == target:
            frames.append(frame(f"Step {steps}: nums[{mid}] = {nums[mid]} is the target. Done after only {steps} checks.",
                                array(nums, "nums", {"lo": lo, "mid": mid, "hi": hi}, highlight=[mid], window=[lo, hi], done=out),
                                line=6, vars={"lo": lo, "hi": hi, "mid": mid, "range size": size, "steps": steps}))
            break
        if nums[mid] < target:
            frames.append(frame(f"Step {steps}: nums[{mid}] = {nums[mid]} < {target}, so everything left of mid is too small. Range of {size} shrinks to about half.",
                                array(nums, "nums", {"lo": lo, "mid": mid, "hi": hi}, highlight=[mid], window=[lo, hi], done=out),
                                line=8, vars={"lo": lo, "hi": hi, "mid": mid, "range size": size, "steps": steps}))
            lo = mid + 1
        else:
            frames.append(frame(f"Step {steps}: nums[{mid}] = {nums[mid]} > {target}, so everything right of mid is too big. Range of {size} shrinks to about half.",
                                array(nums, "nums", {"lo": lo, "mid": mid, "hi": hi}, highlight=[mid], window=[lo, hi], done=out),
                                line=10, vars={"lo": lo, "hi": hi, "mid": mid, "range size": size, "steps": steps}))
            hi = mid - 1
    frames.append(frame(f"Binary search used {steps} steps. 16 halves to 8, 4, 2, 1, so at most about log2(16) + 1 = 5 steps. That is O(log n). For n = 1,000,000 it is about 20 steps, while a linear scan could take 1,000,000.",
                        array(nums, "nums", highlight=[mid]), text(f"{steps} steps", "cost"), line=6,
                        vars={"lo": lo, "hi": hi, "mid": mid, "range size": 1, "steps": steps}))
    return frames


LESSON = dict(
    title="Big-O and Complexity",
    summary="Big-O describes how an algorithm's running time and memory grow as the input grows. It lets you predict, before coding, whether a solution will be fast enough.",
    sections=[
        dict(
            heading="What Big-O means",
            body="""Big-O counts **how many basic steps** an algorithm takes as a function of the input size `n`, and keeps only the part that grows fastest.

- Drop constants: `3n + 5` steps is **O(n)**.
- Keep the biggest term: `n^2 + n` is **O(n^2)**.
- Usually we mean the **worst case**.

Why drop constants? Because the shape of growth matters far more than the constant. When n doubles, an O(n) algorithm takes about twice as long, an O(n^2) algorithm takes four times as long, and an O(log n) algorithm takes one more step.

| n | log n | n | n log n | n^2 | 2^n |
| --- | --- | --- | --- | --- | --- |
| 10 | 3 | 10 | 33 | 100 | 1,024 |
| 1,000 | 10 | 1,000 | 10,000 | 1,000,000 | way too big |
| 100,000 | 17 | 100,000 | 1,700,000 | 10,000,000,000 | way too big |""",
        ),
        dict(
            heading="The common complexities, with Python examples",
            body="""**O(1), constant.** The work does not depend on n.

```python
def first_item(nums):
    return nums[0]          # indexing a list is one step no matter how long it is

seen = {3, 7, 9}
print(7 in seen)            # set membership is O(1) on average
```

**O(log n), logarithmic.** Each step cuts the problem in half.

```python
def halvings(n):
    steps = 0
    while n > 1:            # n, n/2, n/4, ... reaches 1 after about log2(n) steps
        n //= 2
        steps += 1
    return steps
```

**O(n), linear.** One pass over the input.

```python
def total(nums):
    s = 0
    for x in nums:          # runs n times, O(1) work each time
        s += x
    return s
```

**O(n log n).** Sorting, or doing an O(log n) step for each of n items.

```python
nums.sort()                 # Python's sort (Timsort) is O(n log n)
for x in queries:           # n queries
    bisect_left(nums, x)    # each binary search is O(log n)
```

**O(n^2), quadratic.** Every pair of items.

```python
def has_pair_sum(nums, target):
    for i in range(len(nums)):              # n times
        for j in range(i + 1, len(nums)):   # up to n times each
            if nums[i] + nums[j] == target:
                return True
    return False
```

**O(2^n), exponential.** Every subset, or a recursion that branches twice and only shrinks by 1.

```python
def all_subsets(nums):
    if not nums:
        return [[]]
    rest = all_subsets(nums[1:])            # subsets without the first item
    return rest + [[nums[0]] + s for s in rest]   # and with it: doubles each level
```""",
        ),
        dict(
            heading="How to count: loops, nested loops, halving",
            body="""Rules of thumb that cover most interview code:

1. **Sequential blocks add.** A loop of n, then another loop of n: O(n + n) = O(n).
2. **Nested loops multiply.** A loop of n inside a loop of n: O(n * n) = O(n^2). A loop of m inside a loop of n: O(n * m). Do not merge different inputs into one n.
3. **Halving gives log.** If a loop variable is divided (or multiplied) by 2 each time, it runs O(log n) times.
4. **Hidden loops count.** `x in list`, `list.index`, `list.pop(0)`, `s[a:b]`, `sorted()`, `"".join` and `sum()` all loop internally.

```python
for x in nums:            # n times
    if x in other_list:   # hidden loop over m items
        ...
# Total: O(n * m), not O(n)
```

5. **Recursion:** count (number of calls) times (work per call). A function that calls itself twice on n - 1 makes about 2^n calls.

6. **Amortized** cost: an operation that is occasionally slow but cheap on average. See the next section.""",
        ),
        dict(
            heading="See it: linear scan vs halving",
            body="""Step through both visuals. The list has 16 sorted values and we look for 77.

The linear scan checks one index per step. Binary search looks at the middle, then throws away the half that cannot contain the target. The live range goes 16, 8, 4, 2, 1. That halving is exactly where log n comes from: log2(16) = 4.""",
            visual=0,
        ),
        dict(
            heading="Binary search: the halving in action",
            body="""Watch the shaded range shrink by half each step. Compare the final step count with the linear scan.""",
            visual=1,
        ),
        dict(
            heading="Space complexity",
            body="""Space complexity counts the **extra** memory your algorithm uses, not counting the input (and usually not the output).

- A few variables: **O(1)**.
- A set, dict or list that can hold every input item: **O(n)**.
- A 2-D table of n by m: **O(n * m)**.
- **Recursion uses stack space.** Each call waiting on the stack costs memory, so recursion that goes n levels deep is O(n) space even with no lists.

```python
def has_repeat(nums):
    seen = set()          # can grow to n items: O(n) space
    for x in nums:
        if x in seen:
            return True
        seen.add(x)
    return False
# O(n) time, O(n) space. Sorting first and comparing neighbors is O(n log n) time but O(1) extra space.
```

That last line is a classic **time vs space tradeoff**. Mention it in interviews.""",
        ),
        dict(
            heading="Amortized cost: why list.append is O(1)",
            body="""A Python list stores items in a block of memory with some spare room. `append` usually just writes into the spare room: O(1).

When the room runs out, Python allocates a bigger block (about 1.125 times bigger plus a little) and copies everything over: O(n) for that one append.

Because the block grows by a constant factor, those expensive copies are rare. Spread over many appends, the total copying is O(n) for n appends, so each append is **O(1) amortized**.

Contrast:

- `nums.append(x)` and `nums.pop()`: O(1) amortized (end of the list).
- `nums.insert(0, x)` and `nums.pop(0)`: O(n) every time, because every other item shifts. Use `collections.deque` when you need the front.""",
        ),
        dict(
            heading="Input size tells you the target complexity",
            body="""A typical judge runs roughly 10^7 to 10^8 simple Python operations per second at best, and Python is slower than C++, so aim for about 10^7 basic steps. Use the constraint on n to guess what complexity the interviewer expects:

| Largest n | Acceptable complexity | Typical approach |
| --- | --- | --- |
| n <= 10 | O(n!) | Try every permutation |
| n <= 20 | O(2^n) | Every subset, backtracking |
| n <= 500 | O(n^3) | Three nested loops, some DP |
| n <= 5,000 | O(n^2) | Two nested loops, 2-D DP |
| n <= 10^5 to 10^6 | O(n log n) or O(n) | Sorting, heap, binary search, hashing, two pointers |
| n up to 10^9 or more | O(log n) or O(1) | Binary search on the answer, math |

So if a problem says `len(nums) <= 10^5`, an O(n^2) nested loop (10^10 steps) is out. You need O(n log n) or better.""",
        ),
        dict(
            heading="How to say it in an interview",
            body="""Always give both time and space, name the variables, and say why:

- "This is O(n) time because we visit each element once, and O(n) space for the hash set."
- "Sorting dominates, so it's O(n log n) time. Extra space is O(1) apart from the sort."
- "Two nested loops over the same list, so O(n^2) time, O(1) space."
- "Each recursive call halves the range, so the depth is O(log n)."

If there are two inputs, keep them separate: "O(n + m) where n and m are the lengths of the two strings." """,
        ),
        dict(
            heading="Common mistakes",
            body="""- Forgetting hidden loops: `x in list`, slicing, `pop(0)`, `str +=` in a loop.
- Calling two different input sizes both `n`.
- Saying a loop that halves is O(n). If the variable halves, it is O(log n).
- Forgetting recursion stack space when stating space complexity.
- Thinking O(n log n) is much slower than O(n) in practice. For n = 10^5, log n is only about 17.""",
        ),
    ],
    visuals=[
        dict(title="Linear scan: one step per element", code=LINEAR_CODE, trace=trace_linear),
        dict(title="Binary search: halve the range each step", code=BINARY_CODE, trace=trace_binary),
    ],
    quiz=[
        dict(q="What is the time complexity?\n\n```python\nfor i in range(n):\n    for j in range(i, n):\n        total += 1\n```",
             options=["O(n)", "O(n log n)", "O(n^2)", "O(2^n)"], answer=2,
             explain="The inner loop runs n, n-1, ..., 1 times: about n^2 / 2 total. Drop the constant: O(n^2)."),
        dict(q="What is the time complexity?\n\n```python\ni = 1\nwhile i < n:\n    i *= 2\n```",
             options=["O(1)", "O(log n)", "O(n)", "O(n^2)"], answer=1,
             explain="i doubles each time: 1, 2, 4, 8, ... It passes n after about log2(n) steps."),
        dict(q="`len(nums)` can be up to 10^5. Which approach is too slow?",
             options=["Sort, then one pass", "Hash set in one pass", "Check every pair with two nested loops", "Binary search for each element"],
             answer=2, explain="Every pair is about 5 * 10^9 checks. The others are O(n log n) or O(n)."),
        dict(q="What is the extra space used by a recursive function that calls itself on n - 1 until n reaches 0, with no lists?",
             options=["O(1)", "O(log n)", "O(n)", "O(n^2)"], answer=2,
             explain="Up to n calls wait on the call stack at the same time, each with its own frame. That is O(n) space."),
        dict(q="Inside a loop over n items, you call `queue.pop(0)` on a Python list of size n. What is the total time?",
             options=["O(n)", "O(n log n)", "O(n^2)", "O(1)"], answer=2,
             explain="`list.pop(0)` shifts every remaining item, which is O(n). Doing it n times is O(n^2). `deque.popleft()` is O(1)."),
    ],
)


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="bigo-count-below-threshold",
        title="Count Scores Below a Cutoff",
        difficulty="Easy",
        tags=["Binary Search", "Complexity"],
        statement="""A grading system keeps all exam scores in a list `scores` sorted in non-decreasing order. Given an integer `cutoff`, return how many scores are **strictly less than** `cutoff`.

The list can be large and this question is asked often, so aim for better than checking every score.""",
        fn="count_below",
        params=[("scores", "List[int]"), ("cutoff", "int")],
        ret="int",
        examples=[
            dict(args=[[40, 55, 55, 70, 88, 92], 60], explain="40, 55 and 55 are below 60."),
            dict(args=[[10, 20, 30], 5], explain="No score is below 5."),
            dict(args=[[1, 2, 2, 2, 3], 2], explain="Only the 1 is strictly below 2."),
        ],
        constraints=["0 <= len(scores) <= 10^5", "-10^9 <= scores[i], cutoff <= 10^9", "`scores` is sorted in non-decreasing order."],
        hints=[
            "A simple loop works but is O(n). The list is sorted, which is a big hint.",
            "The answer equals the index of the first score that is >= cutoff.",
            "Binary search for that first index. `bisect_left(scores, cutoff)` does exactly this in O(log n).",
        ],
        solution="""class Solution:
    def count_below(self, scores: List[int], cutoff: int) -> int:
        lo, hi = 0, len(scores)
        while lo < hi:
            mid = (lo + hi) // 2
            if scores[mid] < cutoff:
                lo = mid + 1
            else:
                hi = mid
        return lo
""",
        walkthrough=[
            ["lo, hi = 0, len(scores)", "The answer is some index from 0 to len(scores). hi starts one past the end, since every score might be below the cutoff."],
            ["while lo < hi:", "Keep halving until the range has one candidate left (lo == hi)."],
            ["mid = (lo + hi) // 2", "Look at the middle of the live range. Integer division keeps it a valid index."],
            ["if scores[mid] < cutoff: lo = mid + 1", "scores[mid] is below the cutoff, and so is everything before it. The first score >= cutoff must be after mid."],
            ["else: hi = mid", "scores[mid] >= cutoff, so mid might be the first such index. Keep it in the range by setting hi = mid (not mid - 1)."],
            ["return lo", "lo is the index of the first score >= cutoff, which equals how many scores come before it, all below the cutoff."],
        ],
        approach="""Because the list is sorted, all scores below the cutoff sit at the front. The count equals the index of the first score that is at least the cutoff. Binary search finds that boundary in O(log n) instead of scanning in O(n).

In real code you would write `return bisect_left(scores, cutoff)`, which does the same thing.""",
        complexity=["O(log n)", "O(1)"],
        tests=[
            dict(args=[[], 5], note="empty list"),
            dict(args=[[7], 7], note="single score equal to the cutoff (strictly less, so 0)"),
            dict(args=[[7], 8], note="single score below the cutoff"),
            dict(args=[[3, 3, 3, 3], 3], note="all scores equal the cutoff"),
            dict(args=[[3, 3, 3, 3], 4], note="all scores below the cutoff"),
            dict(args=[[-5, -2, 0, 4], -2], note="negative values"),
            dict(args=[[-1000000000, 1000000000], 1000000000], note="extreme values"),
            dict(args=[[1, 2, 3, 4, 5], 100], note="cutoff above everything"),
            dict(args=[[1, 2, 3, 4, 5], -100], note="cutoff below everything"),
        ],
        gen=lambda r: [sorted(ints(r, r.randint(0, 40), -50, 50)), r.randint(-60, 60)],
        brute="""class Solution:
    def count_below(self, scores, cutoff):
        return sum(1 for s in scores if s < cutoff)
""",
        guided=[
            dict(kind="mcq", q="The simplest solution loops over every score and counts. What is its time complexity, and what fact could make it faster?",
                 options=["O(n), and the list being sorted lets us use binary search", "O(n^2), use a set", "O(log n) already, nothing to improve", "O(n), and a heap would make it O(1)"],
                 answer=0, explain="One pass is O(n). Since scores are sorted, the scores below the cutoff form a prefix, and we can find where it ends by halving."),
            dict(kind="mcq", q="In the sorted list `[40, 55, 55, 70, 88]` with cutoff 60, the first score >= 60 is at index 3. How many scores are below 60?",
                 options=["2", "3", "4", "Cannot tell without counting"],
                 answer=1, explain="Indexes 0, 1, 2 are all before index 3, so there are exactly 3 of them. The boundary index is the count."),
            dict(kind="fill", q="Fill in the binary search update. When `scores[mid] < cutoff`, the boundary is to the right. Otherwise mid could be the boundary itself.",
                 code="if scores[mid] < cutoff:\n    lo = ___\nelse:\n    hi = ___",
                 blanks=["mid + 1|mid+1", "mid"],
                 explain="Move lo past mid because mid is below the cutoff. Set hi to mid (not mid - 1) so a possible answer is not thrown away."),
        ],
        mistake_hints={"TLE": "A loop over every score is O(n). Use binary search, the list is sorted.",
                       "wrong": "Check strictly less than: a score equal to the cutoff does not count. Also check the empty list returns 0.",
                       "IndexError": "If hi starts at len(scores), only read scores[mid] while lo < hi."},
    ),
    dict(
        id="bigo-range-total-queries",
        title="Sales Totals for Many Date Ranges",
        difficulty="Easy",
        tags=["Prefix Sum", "Complexity"],
        statement="""A store records its sales for each day in a list `sales`. An analyst sends many questions, each a pair `[start, end]` meaning "what were total sales from day `start` to day `end`, inclusive?" (days are 0-based indexes).

Return a list with the answer for each query, in order.

Adding up each range from scratch is O(n) per query. Find a way to answer every query in O(1) after some setup.""",
        fn="range_totals",
        params=[("sales", "List[int]"), ("queries", "List[List[int]]")],
        ret="List[int]",
        examples=[
            dict(args=[[3, 1, 4, 1, 5], [[0, 2], [1, 3], [4, 4]]], explain="3+1+4 = 8, 1+4+1 = 6, and day 4 alone is 5."),
            dict(args=[[10, -2, 7], [[0, 2], [1, 1]]], explain="Refunds can make a day negative: 10-2+7 = 15, and day 1 is -2."),
        ],
        constraints=["1 <= len(sales) <= 10^5", "0 <= len(queries) <= 10^5", "-10^4 <= sales[i] <= 10^4", "0 <= start <= end < len(sales)"],
        hints=[
            "With n days and q queries, summing each range is O(n * q). What work is repeated?",
            "Store running totals: `prefix[i]` = total of the first i days.",
            "The total from start to end is `prefix[end + 1] - prefix[start]`.",
        ],
        solution="""class Solution:
    def range_totals(self, sales: List[int], queries: List[List[int]]) -> List[int]:
        prefix = [0]
        for x in sales:
            prefix.append(prefix[-1] + x)
        return [prefix[end + 1] - prefix[start] for start, end in queries]
""",
        walkthrough=[
            ["prefix = [0]", "prefix[i] will hold the total of the first i days. The total of zero days is 0, which makes ranges starting at day 0 work without a special case."],
            ["for x in sales:", "One pass over the sales: O(n) setup, done once."],
            ["prefix.append(prefix[-1] + x)", "Each running total is the previous total plus today's sales. After the loop, prefix has len(sales) + 1 entries."],
            ["for start, end in queries", "Unpack each query pair."],
            ["prefix[end + 1] - prefix[start]", "Total of the first end + 1 days minus the total of the first start days leaves exactly days start..end. Two lookups and a subtraction: O(1) per query."],
        ],
        approach="""Precompute running totals once in O(n). Then each range total is the difference of two running totals, so each query is O(1). Total time O(n + q) instead of O(n * q).

This trade (spend O(n) memory to save repeated work) is the heart of complexity thinking.""",
        complexity=["O(n + q)", "O(n)"],
        tests=[
            dict(args=[[5], [[0, 0]]], note="single day"),
            dict(args=[[1, 2, 3], []], note="no queries"),
            dict(args=[[0, 0, 0], [[0, 2], [1, 1]]], note="all zeros"),
            dict(args=[[-3, -3, -3], [[0, 2], [0, 0]]], note="all negative"),
            dict(args=[[4, 4, 4, 4], [[0, 3], [0, 3], [2, 3]]], note="repeated query"),
            dict(args=[[10000, 10000, -10000], [[0, 1], [1, 2]]], note="extreme values"),
            dict(args=[[1, 2, 3, 4, 5], [[4, 4], [0, 0], [0, 4]]], note="first day, last day, whole range"),
            dict(args=[[7, -7, 7, -7], [[0, 1], [1, 2], [0, 3]]], note="ranges summing to zero"),
        ],
        gen=lambda r: (lambda a: [a, [sorted([r.randrange(len(a)), r.randrange(len(a))]) for _ in range(r.randint(0, 15))]])(ints(r, r.randint(1, 30))),
        brute="""class Solution:
    def range_totals(self, sales, queries):
        return [sum(sales[s:e + 1]) for s, e in queries]
""",
        guided=[
            dict(kind="mcq", q="With n days and q queries, what does summing each range from scratch cost?",
                 options=["O(n + q)", "O(n * q)", "O(q log n)", "O(1)"],
                 answer=1, explain="Each query can cover up to n days, and there are q queries: O(n * q). For 10^5 each, that is 10^10 steps."),
            dict(kind="mcq", q="If `prefix = [0, 3, 4, 8, 9, 14]` for sales `[3, 1, 4, 1, 5]`, what is the total for days 1 to 3?",
                 options=["prefix[3] - prefix[1] = 5", "prefix[4] - prefix[1] = 6", "prefix[4] - prefix[0] = 9", "prefix[3] = 8"],
                 answer=1, explain="prefix[4] is days 0..3 (9) and prefix[1] is day 0 (3). The difference is days 1..3: 1 + 4 + 1 = 6."),
            dict(kind="fill", q="Fill in the running total and the query formula.",
                 code="prefix = [0]\nfor x in sales:\n    prefix.append(___)\nreturn [prefix[___] - prefix[start] for start, end in queries]",
                 blanks=["prefix[-1] + x|prefix[-1]+x|x + prefix[-1]", "end + 1|end+1"],
                 explain="Each running total adds today's sale to the last total. The range start..end is the first end + 1 days minus the first start days."),
        ],
        mistake_hints={"TLE": "Summing a slice for every query is O(n) each. Build running totals once.",
                       "wrong": "Check the off by one: the range is inclusive, so use prefix[end + 1] - prefix[start]."},
    ),
    dict(
        id="bigo-smallest-gap",
        title="Closest Two Readings",
        difficulty="Easy",
        tags=["Sorting", "Complexity"],
        statement="""A sensor log has a list of integer readings `readings` with at least two values. Return the smallest absolute difference between any two readings at different positions.

Checking every pair is O(n^2). Find something faster.""",
        fn="smallest_gap",
        params=[("readings", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[30, 4, 17, 21, 9]], explain="Sorted: 4, 9, 17, 21, 30. The closest neighbors are 17 and 21, a gap of 4."),
            dict(args=[[8, -3, 8]], explain="The two 8s are at different positions, so the gap is 0."),
        ],
        constraints=["2 <= len(readings) <= 10^5", "-10^9 <= readings[i] <= 10^9"],
        hints=[
            "Brute force compares every pair. Is there an order in which the closest pair is easy to find?",
            "After sorting, could the closest pair ever be two values that are not next to each other?",
            "Sort, then only compare each value with the one right after it. Sorting is O(n log n).",
        ],
        solution="""class Solution:
    def smallest_gap(self, readings: List[int]) -> int:
        vals = sorted(readings)
        best = float('inf')
        for i in range(1, len(vals)):
            best = min(best, vals[i] - vals[i - 1])
        return best
""",
        walkthrough=[
            ["vals = sorted(readings)", "Sort a copy in O(n log n). In sorted order, the closest pair must be neighbors: any value between two others is closer to each of them."],
            ["best = float('inf')", "Start the best gap at infinity so the first real gap always replaces it."],
            ["for i in range(1, len(vals)):", "Visit each adjacent pair (i - 1, i). That is n - 1 pairs instead of n(n-1)/2."],
            ["best = min(best, vals[i] - vals[i - 1])", "Sorted, so the difference is never negative and needs no abs(). Keep the smallest."],
            ["return best", "The smallest gap between neighbors is the smallest gap overall."],
        ],
        approach="""Sorting puts close values next to each other. If a < b < c, then b - a and c - b are both smaller than c - a, so the closest pair is always adjacent after sorting. Sort in O(n log n), then one O(n) pass. Total O(n log n), much better than O(n^2) for large n.""",
        complexity=["O(n log n)", "O(n)"],
        tests=[
            dict(args=[[1, 2]], note="two values"),
            dict(args=[[5, 5]], note="two equal values"),
            dict(args=[[7, 7, 7, 7]], note="all the same"),
            dict(args=[[-10, -4, -20]], note="all negative"),
            dict(args=[[-1000000000, 1000000000]], note="extreme values, large gap"),
            dict(args=[[1, 100, 2]], note="closest pair is not adjacent in the input"),
            dict(args=[[10, 20, 30, 40]], note="all gaps equal"),
            dict(args=[[100, 50, 0, 49]], note="unsorted with a gap of 1"),
        ],
        gen=lambda r: [ints(r, r.randint(2, 40), -1000, 1000)],
        brute="""class Solution:
    def smallest_gap(self, readings):
        n = len(readings)
        return min(abs(readings[i] - readings[j]) for i in range(n) for j in range(i + 1, n))
""",
        mistake_hints={"TLE": "Comparing every pair is O(n^2). Sort first, then only compare neighbors.",
                       "wrong": "After sorting, compare each value with the one right before it. Do not compare readings that are equal at the same index."},
    ),
]


# ---------- Learn walkthroughs and guided steps (attached to problems by id) ----------

LEARN = {}
GUIDED = {}

LEARN["bigo-count-below-threshold"] = dict(
    restate="""You get a **sorted** list of scores and one number, the cutoff. Count how many scores are **strictly smaller** than the cutoff.

Tiny example: scores `[2, 4, 4, 9]`, cutoff `5`. The scores below 5 are 2, 4, 4, so the answer is 3. A score equal to the cutoff does not count.""",
    brute="""Walk the list and count:

```python
class Solution:
    def count_below(self, scores: List[int], cutoff: int) -> int:
        count = 0
        for s in scores:
            if s < cutoff:
                count += 1
        return count
```

This is **O(n)**: one check per score. For one question that is fine. But the statement says the question is asked often on a large list. With n = 10^5 scores and 10^5 questions, that is 10^10 checks, far more than the roughly 10^7 to 10^8 simple steps Python does per second.""",
    insight="""The words **"sorted"** and **"better than checking every score"** point to **binary search**, the O(log n) example from the lesson.

Because the list is sorted, all the scores below the cutoff sit together at the **front**. So the count is just **the index of the first score that is >= cutoff**. Binary search finds that boundary by halving the range each step: about 17 steps for 10^5 values instead of 10^5. (Python's `bisect_left(scores, cutoff)` returns exactly this index.)""",
    trace="""Example 1: `scores = [40, 55, 55, 70, 88, 92]`, `cutoff = 60`. We look for the first index whose score is >= 60.

| step | lo | hi | mid | scores[mid] | decision |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | 6 | 3 | 70 | 70 >= 60, answer is at mid or left: hi = 3 |
| 2 | 0 | 3 | 1 | 55 | 55 < 60, answer is right of mid: lo = 2 |
| 3 | 2 | 3 | 2 | 55 | 55 < 60: lo = 3 |
| end | 3 | 3 | | | lo == hi, return 3 |

Three scores (40, 55, 55) are below 60.""",
    chunks=[
        dict(code="""class Solution:
    def count_below(self, scores: List[int], cutoff: int) -> int:
        lo, hi = 0, len(scores)""",
             explain="""- The method signature the judge calls.
- `lo` and `hi` bound where the answer (the boundary index) can be. The answer can be any index from 0 (nothing is below) to `len(scores)` (everything is below), so `hi` starts at `len(scores)`, **not** `len(scores) - 1`. The range is half-open: `lo` can be the answer, `hi` can be too, and we stop when they meet."""),
        dict(code="""        while lo < hi:
            mid = (lo + hi) // 2""",
             explain="""- Keep halving while the range still holds more than one candidate.
- `mid` is the middle index. `//` is integer division, so `mid` is always a whole index. Since `mid < hi`, `scores[mid]` is always a real position."""),
        dict(code="""            if scores[mid] < cutoff:
                lo = mid + 1""",
             explain="""- `scores[mid]` is below the cutoff, so it **counts**, and so does everything left of it (the list is sorted). The boundary must be after `mid`, so move `lo` past it. The `+ 1` matters: without it the loop could get stuck."""),
        dict(code="""            else:
                hi = mid""",
             explain="""- `scores[mid]` is at least the cutoff, so it does not count. The boundary is at `mid` or to its left. We keep `mid` in range (`hi = mid`, not `mid - 1`) because `mid` itself might be the first score that is >= cutoff."""),
        dict(code="""        return lo""",
             explain="""- When `lo == hi` the range has one candidate left: the first index whose score is >= cutoff. Every index before it holds a score below the cutoff, so the index **is** the count."""),
    ],
)

LEARN["bigo-range-total-queries"] = dict(
    restate="""You have a list of daily sales and a list of questions. Each question is two day numbers `[start, end]` and asks for the total sales from `start` to `end`, both included. Answer every question in order.

Tiny example: sales `[5, 1, 2]`, question `[1, 2]` means day 1 + day 2 = 1 + 2 = 3.""",
    brute="""Answer each question by adding its range:

```python
class Solution:
    def range_totals(self, sales: List[int], queries: List[List[int]]) -> List[int]:
        answers = []
        for s, e in queries:
            answers.append(sum(sales[s:e + 1]))  # adds up to n days for every query
        return answers
```

Each `sum` touches up to n days, so with q questions the total is **O(n * q)**. With n = 10^5 days and q = 10^5 questions that is up to 10^10 additions, far too slow. The waste: the same days get added again and again by overlapping questions.""",
    insight="""The phrases **"many questions"** and **"sum of a range"** are the signal for **prefix sums** (the setup-then-O(1) idea from the lesson).

Build `prefix` once, where `prefix[i]` is the total of the first `i` days (`prefix[0] = 0`). Then the total of days `start..end` is "everything up to `end`" minus "everything before `start`":

`prefix[end + 1] - prefix[start]`

Setup is O(n) and each question is one subtraction, so the total is O(n + q).""",
    trace="""Example 1: `sales = [3, 1, 4, 1, 5]`.

Building prefix:

| step | x | prefix after the step |
| --- | --- | --- |
| start | | [0] |
| 1 | 3 | [0, 3] |
| 2 | 1 | [0, 3, 4] |
| 3 | 4 | [0, 3, 4, 8] |
| 4 | 1 | [0, 3, 4, 8, 9] |
| 5 | 5 | [0, 3, 4, 8, 9, 14] |

Answering:

1. `[0, 2]`: prefix[3] - prefix[0] = 8 - 0 = **8**.
2. `[1, 3]`: prefix[4] - prefix[1] = 9 - 3 = **6**.
3. `[4, 4]`: prefix[5] - prefix[4] = 14 - 9 = **5**.""",
    chunks=[
        dict(code="""class Solution:
    def range_totals(self, sales: List[int], queries: List[List[int]]) -> List[int]:
        prefix = [0]""",
             explain="""- The method the judge calls.
- `prefix` starts as `[0]`: the total of the first 0 days is 0. This extra leading 0 is what lets a range that starts at day 0 work without a special case."""),
        dict(code="""        for x in sales:
            prefix.append(prefix[-1] + x)""",
             explain="""- One pass over the days. `prefix[-1]` is the last running total, so each new entry is "total so far plus today".
- After the loop, `prefix` has `len(sales) + 1` entries and `prefix[i]` is the sum of `sales[0..i-1]`. This setup is O(n) and happens **once**."""),
        dict(code="""        return [prefix[end + 1] - prefix[start] for start, end in queries]""",
             explain="""- A list comprehension that answers each query in order. `for start, end in queries` unpacks each pair.
- `prefix[end + 1]` is the total of days 0 through `end`; `prefix[start]` is the total of days 0 through `start - 1`. Subtracting leaves exactly days `start..end`. One subtraction per query: O(1)."""),
    ],
)

LEARN["bigo-smallest-gap"] = dict(
    restate="""You have a list of numbers. Pick two of them (from different positions) so that their difference is as small as possible, and return that difference.

Tiny example: `[10, 3, 7]`. The pairs give gaps 7, 3 and 4, so the answer is 3 (between 10 and 7).""",
    brute="""Try every pair:

```python
class Solution:
    def smallest_gap(self, readings: List[int]) -> int:
        n = len(readings)
        best = inf
        for i in range(n):
            for j in range(i + 1, n):
                best = min(best, abs(readings[i] - readings[j]))
        return best
```

That is about n^2 / 2 pairs: **O(n^2)**. For n = 10^5 that is 5 * 10^9 comparisons, which would take minutes in Python.""",
    insight="""Ask: in a **sorted** list, where can the closest pair be? Only between **neighbors**. If `a <= b <= c`, then `c - a = (c - b) + (b - a)`, which is at least as big as either neighbor gap. So any pair that skips over a value is never better than a neighbor pair.

So: sort (O(n log n)), then compare each value with the one before it (O(n)). The O(n log n) row from the lesson's table: sorting is often the step that removes a nested loop.""",
    trace="""Example 1: `readings = [30, 4, 17, 21, 9]`. Sorted: `[4, 9, 17, 21, 30]`.

| i | vals[i - 1] | vals[i] | gap | best |
| --- | --- | --- | --- | --- |
| start | | | | inf |
| 1 | 4 | 9 | 5 | 5 |
| 2 | 9 | 17 | 8 | 5 |
| 3 | 17 | 21 | 4 | 4 |
| 4 | 21 | 30 | 9 | 4 |

Return **4**.""",
    chunks=[
        dict(code="""class Solution:
    def smallest_gap(self, readings: List[int]) -> int:
        vals = sorted(readings)""",
             explain="""- The method the judge calls.
- `sorted(...)` returns a **new** sorted list in O(n log n) and leaves the input alone. After sorting, the closest pair must be two neighbors."""),
        dict(code="""        best = float('inf')""",
             explain="""- The smallest gap found so far. Starting at infinity means the first real gap always replaces it. (Starting at 0 would be a bug: no gap is smaller than 0, so `min` would never change it.)"""),
        dict(code="""        for i in range(1, len(vals)):
            best = min(best, vals[i] - vals[i - 1])""",
             explain="""- Start at `i = 1` so `vals[i - 1]` always exists.
- Each neighbor gap is `vals[i] - vals[i - 1]`. It is never negative because the list is sorted, so no `abs` is needed. Keep the smaller of it and `best`. This loop is O(n)."""),
        dict(code="""        return best""",
             explain="""- With at least two readings there is at least one neighbor pair, so `best` is a real number here. Total cost O(n log n), dominated by the sort."""),
    ],
)

GUIDED["bigo-smallest-gap"] = [
    dict(kind="mcq", q="Checking every pair is O(n^2). For n = 10^5, about how many pair checks is that?",
         options=["About 10^5", "About 17 (log n)", "About 5 * 10^9", "About 10^7"],
         answer=2, explain="n^2 / 2 = 10^10 / 2 = 5 * 10^9. At roughly 10^7 to 10^8 Python steps per second, that is way too slow."),
    dict(kind="mcq", q="After sorting, the values are `a <= b <= c`. Can the gap `c - a` ever be smaller than both `b - a` and `c - b`?",
         options=["Yes, when b is close to a", "No, because c - a equals (c - b) + (b - a)", "Yes, when the values are negative", "Only if there are duplicates"],
         answer=1, explain="Both pieces are >= 0, so their sum is at least as big as each piece. That is why only **neighbors** in sorted order need checking."),
    dict(kind="mcq", q="What is the total time of \"sort, then compare neighbors\"?",
         options=["O(n)", "O(n log n)", "O(n^2)", "O(log n)"],
         answer=1, explain="Sorting is O(n log n) and the neighbor loop is O(n). The bigger term wins: O(n log n)."),
    dict(kind="fill", q="Fill in the start of the loop and the neighbor gap.",
         code="vals = sorted(readings)\nbest = float('inf')\nfor i in range(___, len(vals)):\n    best = min(best, vals[i] - vals[___])\nreturn best",
         blanks=["1", "i-1"], explain="Start at 1 so there is always a previous value, and compare `vals[i]` with `vals[i - 1]`."),
]

for _p in PROBLEMS:
    _p["learn"] = LEARN[_p["id"]]
    if _p["id"] in GUIDED:
        _p["guided"] = GUIDED[_p["id"]]
