"""Foundations: Python 3 Toolkit for Interviews."""
import heapq
from collections import deque

from lc_helpers import frame, array, queue, tree, text, word

# ---------- Visualizer traces ----------

HEAP_CODE = """import heapq

heap = []
for x in [5, 3, 8, 1, 9, 2]:
    heapq.heappush(heap, x)   # O(log n): sift the new value up

smallest = heapq.heappop(heap)  # O(log n): take heap[0], sift down
second = heapq.heappop(heap)"""


def trace_heap():
    frames = [frame("Start with an empty list. heapq treats a plain list as a min heap: heap[0] is always the smallest.",
                    array([], "heap (list)"), line=3, vars={"x": "-", "heap[0]": "-"})]
    heap = []
    for x in [5, 3, 8, 1, 9, 2]:
        heapq.heappush(heap, x)
        i = heap.index(x)
        frames.append(frame(f"Push {x}. It goes at the end, then swaps upward while it is smaller than its parent. It lands at index {i}. "
                            f"The smallest value, {heap[0]}, is at index 0.",
                            array(heap, "heap (list)", highlight=[i]), tree(heap, "same list drawn as a tree", highlight=[x], current=heap[0]),
                            line=5, vars={"x": x, "heap[0]": heap[0]}))
    got = heapq.heappop(heap)
    frames.append(frame(f"heappop returns {got}, the smallest. The last item moves to the root and sinks down until both children are bigger. New root: {heap[0]}.",
                        array(heap, "heap (list)", highlight=[0]), tree(heap, "same list drawn as a tree", current=heap[0]),
                        text(got, "smallest"), line=7, vars={"x": "-", "heap[0]": heap[0]}))
    got2 = heapq.heappop(heap)
    frames.append(frame(f"Pop again: {got2}. Note the list is not fully sorted, only heap[0] is guaranteed to be the minimum. That is why push and pop are O(log n) instead of a full O(n log n) sort.",
                        array(heap, "heap (list)", highlight=[0]), tree(heap, "same list drawn as a tree", current=heap[0]),
                        text(got2, "second"), line=8, vars={"x": "-", "heap[0]": heap[0]}))
    return frames


DEQUE_CODE = """from collections import deque

line = deque()
line.append("Ana")      # join at the back: O(1)
line.append("Ben")
line.append("Cy")
first = line.popleft()   # leave from the front: O(1)
line.append("Dee")
second = line.popleft()"""


def trace_deque():
    line = deque()
    frames = [frame("A deque is a double-ended queue. Use it whenever you need to add or remove at the front quickly (BFS, queues, sliding windows).",
                    queue(list(line), "line (front first)"), line=3, vars={"len": 0})]
    steps = [("append", "Ana", 4), ("append", "Ben", 5), ("append", "Cy", 6), ("popleft", None, 7), ("append", "Dee", 8), ("popleft", None, 9)]
    for op, val, ln in steps:
        if op == "append":
            line.append(val)
            note = f"append('{val}') adds to the back in O(1)."
            panels = [queue(list(line), "line (front first)")]
        else:
            got = line.popleft()
            note = f"popleft() removes '{got}' from the front in O(1). With a list, pop(0) would shift every other item: O(n)."
            panels = [queue(list(line), "line (front first)"), text(got, "served")]
        frames.append(frame(note, *panels, line=ln, vars={"len": len(line)}))
    return frames


LESSON = dict(
    title="Python 3 Toolkit for Interviews",
    summary="The built-in Python tools that turn most interview problems into a few clean lines, and what each operation costs.",
    sections=[
        dict(
            heading="Why this matters",
            body="""Interviewers expect you to know your language's standard tools. Using `Counter` instead of a hand-written counting loop saves time and bugs, and knowing that `pop(0)` is O(n) keeps you from writing a slow solution by accident.

Everything below is already imported in this site's editor, the same way LeetCode's Python 3 editor provides `List`, `collections`, `heapq` and friends.""",
        ),
        dict(
            heading="Lists",
            body="""```python
nums = [5, 2, 9]
nums.append(4)          # add to the end: O(1) amortized
last = nums.pop()       # remove from the end: O(1)
nums.insert(0, 7)       # add at the front: O(n), everything shifts
first = nums.pop(0)     # remove from the front: O(n)
nums[1]                 # read by index: O(1)
9 in nums               # search: O(n), scans the list
nums[1:3]               # slice: O(k), copies k items into a new list
nums[::-1]              # reversed copy: O(n)
grid = [[0] * 3 for _ in range(2)]   # 2 rows, 3 cols. Never [[0] * 3] * 2 (rows would be the same object)
```""",
        ),
        dict(
            heading="Dicts and sets",
            body="""Hash tables: average O(1) to add, remove and look up a key.

```python
count = {}
for w in ["a", "b", "a"]:
    count[w] = count.get(w, 0) + 1     # get with a default avoids KeyError
# count == {'a': 2, 'b': 1}. Dicts keep insertion order (Python 3.7+).

for key, value in count.items():      # loop over pairs
    print(key, value)

seen = set()
seen.add(3)            # O(1)
3 in seen              # O(1), the main reason to use a set
seen.discard(3)        # remove if present, no error if missing
a, b = {1, 2, 3}, {2, 3, 4}
a & b, a | b, a - b    # intersection {2, 3}, union {1, 2, 3, 4}, difference {1}
```

Keys must be hashable: ints, strings, tuples. A list cannot be a key, so use `tuple(lst)` instead.""",
        ),
        dict(
            heading="Counter and defaultdict",
            body="""```python
from collections import Counter, defaultdict

c = Counter("banana")         # Counter({'a': 3, 'n': 2, 'b': 1})
c["z"]                        # 0 for a missing key, no KeyError
c.most_common(2)              # [('a', 3), ('n', 2)]  (ties keep first-seen order)
Counter("abc") == Counter("cab")   # True: same letters, same counts

groups = defaultdict(list)    # a missing key starts as an empty list
for name, team in [("Ana", "red"), ("Ben", "blue"), ("Cy", "red")]:
    groups[team].append(name)
# {'red': ['Ana', 'Cy'], 'blue': ['Ben']}

totals = defaultdict(int)     # a missing key starts as 0
```

`most_common` breaks ties by insertion order, which is usually **not** the tie-break the problem asks for. When a problem says "if tied, return the alphabetically smallest", sort yourself (see below).""",
        ),
        dict(
            heading="deque: a fast queue",
            body="""`collections.deque` adds and removes at **both** ends in O(1). Use it for BFS and any first-in first-out queue. Step through the visual to see a line of customers.

```python
from collections import deque
q = deque([1, 2])
q.append(3)        # back
q.popleft()        # front, O(1)  (list.pop(0) would be O(n))
q.appendleft(0)    # front
q[0], q[-1]        # peek at both ends
```""",
            visual=1,
        ),
        dict(
            heading="heapq: always grab the smallest",
            body="""`heapq` keeps a plain list arranged as a **min heap**: `heap[0]` is always the smallest. Step through the visual to see the list and the tree it represents.

```python
import heapq
heap = []
heapq.heappush(heap, 5)          # O(log n)
heapq.heappush(heap, 1)
heapq.heappop(heap)              # 1, O(log n)
heap[0]                          # peek at the smallest: O(1)
heapq.heapify(nums)              # turn a list into a heap in place: O(n)
heapq.nsmallest(3, nums)         # 3 smallest, sorted: O(n log k)
heapq.nlargest(3, nums)

# Max heap trick: push negatives
heapq.heappush(heap, -x)
biggest = -heapq.heappop(heap)

# Heap of tuples compares the first item, then the second on ties
heapq.heappush(heap, (distance, name))
```""",
            visual=0,
        ),
        dict(
            heading="Sorting with key and reverse",
            body="""```python
nums.sort()                          # in place, O(n log n), returns None
new = sorted(nums)                   # returns a new list
sorted(words, key=len)               # by length
sorted(words, key=str.lower)         # case-insensitive
sorted(nums, reverse=True)           # largest first

# Several keys: a tuple key compares item by item
people = [("Ana", 90), ("Ben", 85), ("Cy", 90)]
sorted(people, key=lambda p: (-p[1], p[0]))
# score high to low (negate a number to flip it), then name A to Z:
# [('Ana', 90), ('Cy', 90), ('Ben', 85)]
```

Tuples sort item by item: `(1, 'b') < (2, 'a')` because 1 < 2, and `(1, 'a') < (1, 'b')` because the first items tie. You cannot negate a string, so when you need one key descending and a string ascending, negate the number. Python's sort is **stable**: items with equal keys keep their original order.""",
        ),
        dict(
            heading="enumerate, zip, and string building",
            body="""```python
for i, x in enumerate(nums):        # index and value together
    ...
for a, b in zip(names, scores):     # walk two lists in step (stops at the shorter)
    ...
for prev, cur in zip(nums, nums[1:]):   # adjacent pairs
    ...

# Strings are immutable. s += c in a loop can copy the whole string each time.
parts = []
for c in "hello":
    parts.append(c.upper())
result = "".join(parts)             # O(n) total
words = "  a  b c ".split()         # ['a', 'b', 'c'], split() with no argument drops extra spaces
" ".join(reversed(words))           # 'c b a'
ord("a"), chr(98)                   # 97, 'b'
ord(c) - ord("a")                   # letter to 0..25
```""",
        ),
        dict(
            heading="Numbers: //, %, negatives and infinity",
            body="""```python
7 // 2      # 3
-7 // 2     # -4   floor division rounds DOWN, toward minus infinity (C and Java give -3)
int(-7 / 2) # -3   truncates toward zero, if you need C-style
7 % 3       # 1
-7 % 3      # 2    the result takes the sign of the divisor, so it is always 0..2 here
divmod(17, 5)   # (3, 2)

best = float('inf')      # bigger than any number: start a minimum search here
worst = float('-inf')    # start a maximum search here
# math.inf is the same thing

10 ** 20                 # Python ints never overflow
```""",
        ),
        dict(
            heading="Cost table of common operations",
            body="""| Operation | Cost |
| --- | --- |
| `lst.append(x)`, `lst.pop()` | O(1) amortized |
| `lst[i]`, `lst[i] = x`, `len(lst)` | O(1) |
| `lst.pop(0)`, `lst.insert(0, x)` | O(n) |
| `x in lst`, `lst.index(x)`, `lst.count(x)` | O(n) |
| `lst[a:b]` (slice) | O(b - a) |
| `min(lst)`, `max(lst)`, `sum(lst)` | O(n) |
| `lst.sort()`, `sorted(lst)` | O(n log n) |
| `x in s`, `s.add(x)`, `s.remove(x)` (set) | O(1) average |
| `d[k]`, `d[k] = v`, `k in d`, `del d[k]` (dict) | O(1) average |
| `Counter(lst)` | O(n) |
| `dq.append`, `dq.appendleft`, `dq.pop`, `dq.popleft` | O(1) |
| `heappush`, `heappop` | O(log n) |
| `heap[0]` (peek min) | O(1) |
| `heapify(lst)` | O(n) |
| `nsmallest(k, lst)`, `nlargest(k, lst)` | O(n log k) |
| `bisect_left(lst, x)` | O(log n) |
| `insort(lst, x)` | O(n) (the insert shifts items) |
| `"".join(parts)` | O(total length) |
| `s1 == s2`, `s[::-1]` (strings) | O(n) |""",
        ),
        dict(
            heading="Common mistakes",
            body="""- Using `list.pop(0)` as a queue. Use `deque.popleft()`.
- Writing `x in some_list` inside a loop. Make a set first.
- `[[0] * m] * n` makes n references to the same row. Use a list comprehension.
- Forgetting that `lst.sort()` returns `None`, so `x = lst.sort()` sets x to None.
- Expecting `-7 // 2` to be -3. It is -4.
- Trusting `Counter.most_common` to break ties the way the problem asks.
- Modifying a dict or set while looping over it.""",
        ),
    ],
    visuals=[
        dict(title="heapq: pushes and pops on a min heap", code=HEAP_CODE, trace=trace_heap),
        dict(title="deque as a queue", code=DEQUE_CODE, trace=trace_deque),
    ],
    quiz=[
        dict(q="You need a first-in first-out queue for BFS. Which is best?",
             options=["A list with append and pop(0)", "collections.deque with append and popleft", "A set", "heapq"],
             answer=1, explain="deque.popleft() is O(1). list.pop(0) shifts every item, O(n) each time."),
        dict(q="What does `-7 // 2` give in Python 3?",
             options=["-3", "-4", "-3.5", "3"], answer=1,
             explain="Floor division rounds toward minus infinity, so -3.5 becomes -4."),
        dict(q="Sort `people` (a list of (name, score) tuples) by score high to low, ties by name A to Z. Which key works?",
             options=["key=lambda p: (p[1], p[0]), reverse=True", "key=lambda p: (-p[1], p[0])", "key=lambda p: (p[0], -p[1])", "key=lambda p: -p[1]"],
             answer=1, explain="Negating the score flips its order while names stay ascending. With reverse=True the names would also be reversed."),
        dict(q="What is the cost of `x in s` where `s` is a set, and `x in lst` where `lst` is a list?",
             options=["Both O(1)", "Both O(n)", "Set O(1) average, list O(n)", "Set O(log n), list O(n)"],
             answer=2, explain="A set is a hash table, so membership is O(1) on average. A list must be scanned."),
        dict(q="`heap = [1, 4, 2, 9, 5]` is a valid min heap. What is `heapq.heappop(heap)`?",
             options=["1", "5", "9", "2"], answer=0,
             explain="heappop always returns heap[0], the smallest value. Afterwards the new heap[0] is 2."),
    ],
)


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="tk-top-word-tiebreak",
        title="Most Mentioned Word With a Tie-Break",
        difficulty="Easy",
        tags=["Hash Map", "Counting", "Sorting"],
        statement="""You are given a list of lowercase words `words` from customer feedback. Return the word that appears the most times. If several words tie for the most, return the one that comes first in alphabetical order.""",
        fn="top_word",
        params=[("words", "List[str]")],
        ret="str",
        examples=[
            dict(args=[["slow", "app", "slow", "crash", "app"]], explain="\"slow\" and \"app\" both appear twice. \"app\" comes first alphabetically."),
            dict(args=[["fee", "fee", "fee", "login"]], explain="\"fee\" appears 3 times."),
        ],
        constraints=["1 <= len(words) <= 10^4", "1 <= len(words[i]) <= 15", "Words contain only lowercase letters."],
        hints=[
            "First count how many times each word appears. Which tool counts for you?",
            "`Counter(words)` gives each word's count. Now you need the best word by two rules.",
            "Use `min` with a key: `(-count, word)`. A bigger count gives a smaller `-count`, and ties fall back to the word.",
        ],
        solution="""class Solution:
    def top_word(self, words: List[str]) -> str:
        counts = Counter(words)
        return min(counts, key=lambda w: (-counts[w], w))
""",
        walkthrough=[
            ["counts = Counter(words)", "Count every word in one O(n) pass. counts['slow'] is how many times 'slow' appears."],
            ["min(counts, ...)", "Looping over a Counter loops over its distinct words. min picks the one with the smallest key."],
            ["key=lambda w: (-counts[w], w)", "The key is a tuple. The most frequent word has the most negative first item, so it is smallest. If counts tie, the second item (the word itself) decides, and alphabetical order is smallest first."],
        ],
        approach="""Count with `Counter`, then choose the best word with a tuple key. Negating the count turns "largest count" into "smallest key", so a single `min` handles both rules. Do not rely on `most_common(1)`: it breaks ties by first appearance, not alphabetically.""",
        complexity=["O(n)", "O(k) for k distinct words"],
        tests=[
            dict(args=[["solo"]], note="single word"),
            dict(args=[["b", "a"]], note="all tied once, alphabetical first wins"),
            dict(args=[["zed", "zed", "abe"]], note="higher count beats alphabetical order"),
            dict(args=[["same", "same", "same"]], note="all the same word"),
            dict(args=[["b", "c", "b", "a", "c", "a"]], note="three-way tie"),
            dict(args=[["ab", "abc", "ab", "abc"]], note="tie where one word is a prefix of the other"),
            dict(args=[["x", "y", "y", "x", "z", "z", "z"]], note="winner appears last"),
            dict(args=[["delay"] * 3 + ["app"] * 2], note="most_common style answer is also correct here"),
        ],
        gen=lambda r: [[word(r, r.randint(1, 3), "abcd") for _ in range(r.randint(1, 25))]],
        brute="""class Solution:
    def top_word(self, words):
        best = None
        for w in sorted(set(words)):
            if best is None or words.count(w) > words.count(best):
                best = w
        return best
""",
        guided=[
            dict(kind="mcq", q="Which tool counts every word in one line?",
                 options=["`set(words)`", "`Counter(words)`", "`sorted(words)`", "`heapq.heapify(words)`"],
                 answer=1, explain="`Counter` builds a dict from word to count in O(n)."),
            dict(kind="mcq", q="Counts are {'slow': 2, 'app': 2, 'crash': 1}. Why is `counts.most_common(1)[0][0]` risky?",
                 options=["It returns the count, not the word", "On a tie it keeps first-seen order, which may not be alphabetical", "It is O(n^2)", "It crashes on ties"],
                 answer=1, explain="`most_common` breaks ties by insertion order. 'slow' was seen first, but the answer is 'app'."),
            dict(kind="fill", q="Fill in the key so `min` picks the highest count, then the alphabetically first word.",
                 code="return min(counts, key=lambda w: (___, ___))",
                 blanks=["-counts[w]", "w"],
                 explain="A negated count makes the biggest count the smallest key. The word is the tie-break."),
        ],
        mistake_hints={"wrong": "Check the tie-break: among words with the top count, return the alphabetically smallest. `most_common` does not do that.",
                       "KeyError": "Use `Counter` or `dict.get(w, 0)` so a new word starts at 0."},
    ),
    dict(
        id="tk-group-by-branch",
        title="Group Accounts by Branch",
        difficulty="Easy",
        tags=["Hash Map", "defaultdict"],
        statement="""A bank exports two lists of equal length: `accounts[i]` is an account id and `branches[i]` is the branch that holds it.

Group the account ids by branch. Return a list of groups, where each group lists that branch's account ids in the order they appear in the input. Order the groups by the first time their branch appears.""",
        fn="group_by_branch",
        params=[("accounts", "List[str]"), ("branches", "List[str]")],
        ret="List[List[str]]",
        examples=[
            dict(args=[["A1", "B7", "C3", "D2"], ["north", "south", "north", "east"]],
                 explain="north appears first (A1, C3), then south (B7), then east (D2)."),
            dict(args=[["X"], ["main"]], explain="One account, one group."),
        ],
        constraints=["1 <= len(accounts) == len(branches) <= 10^4", "Account ids are distinct."],
        hints=[
            "You need to collect values under a key. What data structure maps a key to a list?",
            "A `defaultdict(list)` lets you write `groups[branch].append(acct)` without checking whether the key exists.",
            "Python dicts remember insertion order, so `list(groups.values())` is already ordered by first appearance.",
        ],
        solution="""class Solution:
    def group_by_branch(self, accounts: List[str], branches: List[str]) -> List[List[str]]:
        groups = defaultdict(list)
        for acct, branch in zip(accounts, branches):
            groups[branch].append(acct)
        return list(groups.values())
""",
        walkthrough=[
            ["groups = defaultdict(list)", "A dict where a missing key automatically starts as an empty list."],
            ["for acct, branch in zip(accounts, branches):", "zip walks both lists together, giving one (account, branch) pair at a time."],
            ["groups[branch].append(acct)", "Add the account to its branch's list. The first time a branch is seen, defaultdict creates its list, which also fixes its position in the dict."],
            ["return list(groups.values())", "Dicts keep insertion order, so the groups come out in order of each branch's first appearance, and each list is in input order."],
        ],
        approach="One pass with `defaultdict(list)` keyed by branch. Insertion order of dicts gives the required group order for free.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[["a"], ["b"]], note="single account"),
            dict(args=[["a", "b", "c"], ["x", "x", "x"]], note="all in one branch"),
            dict(args=[["a", "b", "c"], ["x", "y", "z"]], note="every branch different"),
            dict(args=[["a", "b", "c", "d"], ["y", "x", "y", "x"]], note="alternating branches"),
            dict(args=[["z", "y", "x"], ["b", "a", "b"]], note="group order follows first appearance, not alphabetical"),
            dict(args=[["1", "2", "3", "4", "5"], ["e", "d", "e", "d", "c"]], note="last branch appears once at the end"),
            dict(args=[["p", "q"], ["Main", "main"]], note="branch names are case sensitive"),
            dict(args=[["a1", "a2", "a3"], ["", "", "z"]], note="empty string as a branch name"),
        ],
        gen=lambda r: (lambda n: [[f"acct{i}" for i in r.sample(range(1000), n)], [r.choice(["n", "s", "e", "w"]) for _ in range(n)]])(r.randint(1, 20)),
        brute="""class Solution:
    def group_by_branch(self, accounts, branches):
        order = []
        for b in branches:
            if b not in order:
                order.append(b)
        return [[a for a, x in zip(accounts, branches) if x == b] for b in order]
""",
        guided=[
            dict(kind="mcq", q="Which structure is the most natural fit for \"collect a list of values for each key\"?",
                 options=["A set", "A defaultdict(list)", "A heap", "A deque"],
                 answer=1, explain="`defaultdict(list)` maps each key to a list and creates the list automatically on first use."),
            dict(kind="mcq", q="How do you get the groups ordered by first appearance of each branch?",
                 options=["Sort the branch names", "Dicts already keep insertion order, so read the values in order", "Use a set", "Reverse the dict"],
                 answer=1, explain="Since Python 3.7, dicts keep keys in the order they were first inserted."),
            dict(kind="fill", q="Complete the loop body and the return.",
                 code="for acct, branch in zip(accounts, branches):\n    groups[___].append(___)\nreturn list(groups.___())",
                 blanks=["branch", "acct", "values"],
                 explain="Key by branch, append the account, then return the lists."),
        ],
        mistake_hints={"KeyError": "With a plain dict, a new branch has no list yet. Use defaultdict(list) or setdefault.",
                       "wrong": "Groups must follow first appearance order, not alphabetical order. Do not sort."},
    ),
    dict(
        id="tk-k-cheapest",
        title="The K Cheapest Prices",
        difficulty="Easy",
        tags=["Heap", "Sorting"],
        statement="""Given a list of integer prices `prices` and an integer `k`, return the `k` smallest prices in increasing order. Duplicates count separately (two items both priced 5 are two prices).""",
        fn="k_cheapest",
        params=[("prices", "List[int]"), ("k", "int")],
        ret="List[int]",
        examples=[
            dict(args=[[30, 10, 50, 20, 40], 2], explain="The two smallest are 10 and 20."),
            dict(args=[[5, 1, 5, 3], 3], explain="1, 3, and one of the 5s."),
        ],
        constraints=["0 <= k <= len(prices) <= 10^5", "-10^6 <= prices[i] <= 10^6"],
        hints=[
            "Sorting everything works in O(n log n). Can you avoid sorting all n items when k is small?",
            "Keep only the k smallest seen so far. Which structure lets you quickly drop the largest of them?",
            "`heapq.nsmallest(k, prices)` uses a heap of size k: O(n log k), and returns them sorted.",
        ],
        solution="""class Solution:
    def k_cheapest(self, prices: List[int], k: int) -> List[int]:
        heap = []
        for p in prices:
            heapq.heappush(heap, -p)
            if len(heap) > k:
                heapq.heappop(heap)
        return sorted(-x for x in heap)
""",
        walkthrough=[
            ["heap = []", "A max heap of the k smallest prices seen so far. heapq is a min heap, so we store negatives to make the largest price come out first."],
            ["for p in prices:", "Look at each price once."],
            ["heapq.heappush(heap, -p)", "Add this price (negated). O(log k) since the heap never grows past k + 1."],
            ["if len(heap) > k: heapq.heappop(heap)", "Too many. Pop the smallest negative, which is the largest price. It cannot be among the k smallest."],
            ["return sorted(-x for x in heap)", "Undo the negation and sort the k survivors: O(k log k)."],
        ],
        approach="""Keep a heap of size k holding the k smallest prices so far, with the largest of them on top (negated values make heapq act as a max heap). Each new price goes in and, if the heap is too big, the largest one leaves. The one-line version is `heapq.nsmallest(k, prices)`.""",
        complexity=["O(n log k)", "O(k)"],
        tests=[
            dict(args=[[], 0], note="empty list"),
            dict(args=[[4, 2], 0], note="k is zero"),
            dict(args=[[7], 1], note="single price"),
            dict(args=[[3, 1, 2], 3], note="k equals the length"),
            dict(args=[[2, 2, 2, 2], 2], note="all the same"),
            dict(args=[[-5, 3, -10, 0], 2], note="negative prices"),
            dict(args=[[1000000, -1000000, 0], 1], note="extreme values"),
            dict(args=[[9, 8, 7, 6, 5, 4], 3], note="descending input"),
        ],
        gen=lambda r: (lambda a: [a, r.randint(0, len(a))])([r.randint(-50, 50) for _ in range(r.randint(0, 40))]),
        brute="""class Solution:
    def k_cheapest(self, prices, k):
        return sorted(prices)[:k]
""",
        mistake_hints={"wrong": "Return the prices in increasing order, and keep duplicates.",
                       "IndexError": "Handle k = 0 and an empty list without reading heap[0]."},
    ),
    dict(
        id="tk-leaderboard-order",
        title="Leaderboard With Tie-Breaks",
        difficulty="Easy",
        tags=["Sorting"],
        statement="""A contest has players `names[i]` with scores `scores[i]` and finishing times `times[i]` (in seconds).

Return the names in leaderboard order:

1. Higher score first.
2. If scores tie, the faster (smaller) time first.
3. If both tie, alphabetical order of name.

Names are distinct.""",
        fn="leaderboard",
        params=[("names", "List[str]"), ("scores", "List[int]"), ("times", "List[int]")],
        ret="List[str]",
        examples=[
            dict(args=[["ana", "ben", "cy"], [90, 95, 90], [300, 400, 250]], explain="ben has the top score. ana and cy tie on 90, and cy was faster."),
            dict(args=[["zoe", "amy"], [50, 50], [100, 100]], explain="Full tie, so alphabetical: amy, zoe."),
        ],
        constraints=["1 <= len(names) <= 10^4", "0 <= scores[i] <= 1000", "0 <= times[i] <= 10^5", "Names are distinct."],
        hints=[
            "Put each player's data together first. `zip` is handy.",
            "A tuple key compares item by item. What tuple puts the best player first?",
            "Negate the score so higher scores sort first: key `(-score, time, name)`.",
        ],
        solution="""class Solution:
    def leaderboard(self, names: List[str], scores: List[int], times: List[int]) -> List[str]:
        players = sorted(zip(scores, times, names), key=lambda p: (-p[0], p[1], p[2]))
        return [name for _, _, name in players]
""",
        walkthrough=[
            ["zip(scores, times, names)", "Bundle each player's three values into one tuple: (score, time, name)."],
            ["key=lambda p: (-p[0], p[1], p[2])", "Sort by negated score (so higher is first), then time ascending, then name ascending. Tuples compare left to right, so later items only matter on ties."],
            ["sorted(...)", "O(n log n). sorted returns a new list and leaves the inputs alone."],
            ["return [name for _, _, name in players]", "Keep only the names, in leaderboard order. Underscores mark values we do not need."],
        ],
        approach="Zip the three lists, sort with one tuple key that encodes all three rules (negate the score to flip it), then pull out the names.",
        complexity=["O(n log n)", "O(n)"],
        tests=[
            dict(args=[["a"], [1], [1]], note="single player"),
            dict(args=[["a", "b", "c"], [5, 5, 5], [3, 2, 1]], note="same score, time decides"),
            dict(args=[["c", "b", "a"], [5, 5, 5], [1, 1, 1]], note="full tie, alphabetical"),
            dict(args=[["a", "b", "c"], [1, 2, 3], [9, 9, 9]], note="score decides"),
            dict(args=[["x", "y"], [0, 0], [0, 100000]], note="zero score and boundary times"),
            dict(args=[["m", "n", "o", "p"], [10, 20, 10, 20], [5, 5, 4, 6]], note="two tied pairs"),
            dict(args=[["bob", "Bob"], [3, 3], [2, 2]], note="uppercase sorts before lowercase"),
            dict(args=[["d", "c", "b", "a"], [1000, 0, 1000, 0], [1, 1, 2, 2]], note="max score"),
        ],
        gen=lambda r: (lambda n: [[f"p{i}" for i in r.sample(range(100), n)], [r.randint(0, 5) for _ in range(n)], [r.randint(0, 5) for _ in range(n)]])(r.randint(1, 20)),
        brute="""class Solution:
    def leaderboard(self, names, scores, times):
        idx = list(range(len(names)))
        idx.sort(key=lambda i: names[i])
        idx.sort(key=lambda i: times[i])
        idx.sort(key=lambda i: scores[i], reverse=True)
        return [names[i] for i in idx]
""",
        mistake_hints={"wrong": "Check the order of the rules: score high to low, then time low to high, then name A to Z. Using reverse=True on the whole tuple also reverses the time and name order."},
    ),
    dict(
        id="tk-recent-pings",
        title="Requests in the Last Window",
        difficulty="Easy",
        tags=["Queue", "deque"],
        statement="""A server logs request times in milliseconds in `times`, sorted in increasing order. For each request, report how many requests (including itself) arrived in the inclusive window `[t - window, t]`, where `t` is that request's time.

Return the counts as a list, one per request.""",
        fn="recent_counts",
        params=[("times", "List[int]"), ("window", "int")],
        ret="List[int]",
        examples=[
            dict(args=[[1, 100, 3001, 3002], 3000], explain="At 3001 the window is [1, 3001], holding 3 requests. At 3002 the window is [2, 3002], so 1 falls out."),
            dict(args=[[5, 5, 5], 0], explain="Window [5, 5] holds 1, then 2, then 3 requests."),
        ],
        constraints=["0 <= len(times) <= 10^5", "0 <= times[i] <= 10^9", "`times` is sorted in non-decreasing order.", "0 <= window <= 10^9"],
        hints=[
            "For each request you could count backward, but that can be O(n) each. Times are sorted: once a request is too old, is it ever useful again?",
            "Keep the requests still inside the window in a queue. New ones join at the back, old ones leave from the front.",
            "Use `deque`: `append(t)`, then `popleft()` while the front is older than `t - window`. The answer is `len(q)`.",
        ],
        solution="""class Solution:
    def recent_counts(self, times: List[int], window: int) -> List[int]:
        q = deque()
        out = []
        for t in times:
            q.append(t)
            while q[0] < t - window:
                q.popleft()
            out.append(len(q))
        return out
""",
        walkthrough=[
            ["q = deque()", "The requests that are still inside the current window, oldest at the front."],
            ["for t in times:", "Process requests in time order."],
            ["q.append(t)", "The new request always counts for itself, so it joins the back. O(1)."],
            ["while q[0] < t - window: q.popleft()", "Drop requests older than the window start. Because times only grow, a dropped request will never be inside a later window either. The queue is never empty here since t itself is in it."],
            ["out.append(len(q))", "Everything left in the queue is inside [t - window, t]."],
        ],
        approach="""A sliding queue: each time enters once and leaves at most once, so the total work is O(n) even with the inner while loop. Using a list with `pop(0)` would make each removal O(n).""",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[], 10], note="no requests"),
            dict(args=[[7], 0], note="single request"),
            dict(args=[[1, 2, 3], 0], note="zero window, distinct times"),
            dict(args=[[1, 2, 3], 1000], note="window covers everything"),
            dict(args=[[0, 10, 20], 10], note="request exactly on the window edge counts"),
            dict(args=[[4, 4, 4, 4], 1], note="all the same time"),
            dict(args=[[0, 1000000000], 999999999], note="huge gap, extreme values"),
            dict(args=[[1, 2, 100, 101, 102, 300], 2], note="bursts separated by gaps"),
        ],
        gen=lambda r: [sorted(r.randint(0, 60) for _ in range(r.randint(0, 30))), r.randint(0, 20)],
        brute="""class Solution:
    def recent_counts(self, times, window):
        return [sum(1 for s in times[:i + 1] if s >= t - window) for i, t in enumerate(times)]
""",
        mistake_hints={"TLE": "Counting backward for each request is O(n^2). Keep a deque of live requests and pop old ones from the front.",
                       "wrong": "The window is inclusive: a request at exactly t - window still counts. Pop only while q[0] < t - window.",
                       "IndexError": "Append the current time before the while loop so the queue is never empty when you read q[0]."},
    ),
]


# ---------- Learn walkthroughs and guided steps (attached to problems by id) ----------

LEARN = {}
GUIDED = {}

LEARN["tk-top-word-tiebreak"] = dict(
    restate="""You get a list of words. Find the word that shows up the most. If two or more words share the top count, return the one that comes first alphabetically.

Tiny example: `["b", "a", "b", "a"]`. Both appear twice, so the tie-break picks `"a"`.""",
    brute="""For each distinct word, count it with `words.count(w)`:

```python
class Solution:
    def top_word(self, words: List[str]) -> str:
        best = None
        best_c = 0
        for w in set(words):
            c = words.count(w)  # scans the whole list every time
            if best is None or c > best_c or (c == best_c and w < best):
                best, best_c = w, c
        return best
```

`words.count` is O(n) and runs once per distinct word, so the worst case (all words different) is **O(n^2)**. For 10^5 words that is 10^10 steps.""",
    insight="""**"Appears the most times"** means counting, which is `collections.Counter` from the toolkit: one O(n) pass builds word -> count.

The tie-break is the second trick: sort or pick by a **tuple key**. Python compares tuples item by item, so the key `(-count, word)` means "biggest count first (negated so smaller is better), then alphabetical". `min(counts, key=...)` returns the word with the smallest key in one O(k) pass over the k distinct words.""",
    trace="""Example 1: `words = ["slow", "app", "slow", "crash", "app"]`.

1. `Counter(words)` gives `{"slow": 2, "app": 2, "crash": 1}`.
2. Keys for `min`:

| word | key (-count, word) |
| --- | --- |
| slow | (-2, "slow") |
| app | (-2, "app") |
| crash | (-1, "crash") |

3. Compare tuples: -2 < -1, so slow and app beat crash. Between them the first items tie at -2, so compare the second items: "app" < "slow".
4. Return **"app"**.""",
    chunks=[
        dict(code="""class Solution:
    def top_word(self, words: List[str]) -> str:
        counts = Counter(words)""",
             explain="""- The method the judge calls.
- `Counter(words)` is a dict subclass that maps each word to how many times it appears. It is built in one pass, O(n). `Counter` is preloaded here; in your own code write `from collections import Counter`."""),
        dict(code="""        return min(counts, key=lambda w: (-counts[w], w))""",
             explain="""- Looping over a dict (or Counter) gives its keys, so `min` looks at each distinct word once.
- `key=` tells `min` what to compare instead of the words themselves. The `lambda` builds a tuple for each word.
- `-counts[w]`: negating turns "most" into "smallest", so the most frequent word has the smallest first item.
- `w` as the second item breaks ties: among equal counts, the alphabetically first word is the smallest.
- Why not `counts.most_common(1)`? On a tie it returns whichever word was **seen first**, not the alphabetical one."""),
    ],
)

LEARN["tk-group-by-branch"] = dict(
    restate="""Two lists line up position by position: account `accounts[i]` belongs to branch `branches[i]`. Put the accounts into groups, one group per branch. Inside a group keep the input order, and list the groups in the order each branch first shows up.

Tiny example: accounts `["x", "y", "z"]`, branches `["b", "a", "b"]` gives `[["x", "z"], ["y"]]`: branch b appeared first.""",
    brute="""For each distinct branch, scan the whole input again to collect its accounts:

```python
class Solution:
    def group_by_branch(self, accounts: List[str], branches: List[str]) -> List[List[str]]:
        order = []  # branches in first-seen order
        for b in branches:
            if b not in order:  # O(n) check on a list
                order.append(b)
        groups = []
        for b in order:
            group = []
            for a, b2 in zip(accounts, branches):  # rescan everything for this branch
                if b2 == b:
                    group.append(a)
            groups.append(group)
        return groups
```

With up to n distinct branches, both the `b not in order` checks and the rescans make this **O(n^2)**.""",
    insight="""**"Group by"** is the signal for a dict of lists. `defaultdict(list)` from the toolkit creates an empty list the first time you touch a new key, so you can just `append`.

A second toolkit fact makes the order free: since Python 3.7, a dict **remembers insertion order**. Branches become keys in the order they first appear, so `groups.values()` is already in the required group order. One pass: O(n).""",
    trace="""Example 1: `accounts = ["A1", "B7", "C3", "D2"]`, `branches = ["north", "south", "north", "east"]`.

| step | acct | branch | groups after the step |
| --- | --- | --- | --- |
| 1 | A1 | north | {north: [A1]} |
| 2 | B7 | south | {north: [A1], south: [B7]} |
| 3 | C3 | north | {north: [A1, C3], south: [B7]} |
| 4 | D2 | east | {north: [A1, C3], south: [B7], east: [D2]} |

`list(groups.values())` = **[["A1", "C3"], ["B7"], ["D2"]]**.""",
    chunks=[
        dict(code="""class Solution:
    def group_by_branch(self, accounts: List[str], branches: List[str]) -> List[List[str]]:
        groups = defaultdict(list)""",
             explain="""- The method the judge calls.
- `defaultdict(list)` is a dict where reading a missing key first stores an empty list there. That saves the `if branch not in groups: groups[branch] = []` check."""),
        dict(code="""        for acct, branch in zip(accounts, branches):
            groups[branch].append(acct)""",
             explain="""- `zip` walks both lists together, giving one `(account, branch)` pair per position. No index math needed.
- `groups[branch]` is that branch's list (created empty the first time). Appending keeps accounts in input order. Each step is O(1) on average."""),
        dict(code="""        return list(groups.values())""",
             explain="""- `groups.values()` gives the lists in the order their keys were first inserted, which is the order branches first appeared.
- `list(...)` turns the view into a real list of lists for the judge."""),
    ],
)

LEARN["tk-k-cheapest"] = dict(
    restate="""You get a list of prices and a number `k`. Return the `k` smallest prices, smallest first. Repeated prices count as separate items.

Tiny example: prices `[4, 1, 4, 2]`, k = 3 gives `[1, 2, 4]`.""",
    brute="""Sort everything and slice:

```python
class Solution:
    def k_cheapest(self, prices: List[int], k: int) -> List[int]:
        return sorted(prices)[:k]
```

That is **O(n log n)** and honestly fine for this problem's limits. The interview follow-up is: what if n is huge (or the prices arrive as a stream) and k is small? Then sorting all n values is wasted work, and you only want to keep k values in memory.""",
    insight="""**"The k smallest"** is the classic signal for a **heap of size k** (the `heapq` section of the lesson). Python's `heapq` is a **min**-heap: `heap[0]` is the smallest.

To keep the k smallest seen so far, you need to quickly find and throw out the **largest** of them. Trick: store **negated** prices. Then the min-heap's top is the most negative value, which is the largest real price. Push each price; if the heap grows past k, pop the top (the largest). Each push and pop is O(log k), so the total is O(n log k) with O(k) memory.""",
    trace="""Example 1: `prices = [30, 10, 50, 20, 40]`, `k = 2`. The heap holds negated prices.

| p | after push | size > k? | after pop | k cheapest so far |
| --- | --- | --- | --- | --- |
| 30 | [-30] | no | [-30] | 30 |
| 10 | [-30, -10] | no | [-30, -10] | 10, 30 |
| 50 | [-50, -10, -30] | yes, pop -50 | [-30, -10] | 10, 30 |
| 20 | [-30, -10, -20] | yes, pop -30 | [-20, -10] | 10, 20 |
| 40 | [-40, -10, -20] | yes, pop -40 | [-20, -10] | 10, 20 |

Negate back and sort: **[10, 20]**.""",
    chunks=[
        dict(code="""class Solution:
    def k_cheapest(self, prices: List[int], k: int) -> List[int]:
        heap = []""",
             explain="""- The method the judge calls.
- A heap in Python is just a list that the `heapq` functions keep in heap order. It will hold at most k + 1 values at any moment."""),
        dict(code="""        for p in prices:
            heapq.heappush(heap, -p)""",
             explain="""- Look at each price once.
- Push `-p`, not `p`. `heapq` always keeps the **smallest** value at `heap[0]`; with negated values that is the **largest** real price, which is the one we want to be able to throw away. O(log k)."""),
        dict(code="""            if len(heap) > k:
                heapq.heappop(heap)""",
             explain="""- If we now hold k + 1 prices, one of them cannot be among the k cheapest: the largest. `heappop` removes `heap[0]`, which is exactly that price (as a negative). O(log k).
- After this, the heap always holds the k cheapest prices seen so far."""),
        dict(code="""        return sorted(-x for x in heap)""",
             explain="""- The heap is in heap order, not sorted order, so sort at the end. `-x` turns the stored negatives back into real prices. Sorting k values costs O(k log k).
- Shortcut worth knowing: `heapq.nsmallest(k, prices)` does all of this in one call."""),
    ],
)

GUIDED["tk-k-cheapest"] = [
    dict(kind="mcq", q="You keep the k cheapest prices seen so far. A new price arrives and you now hold k + 1. Which one must go?",
         options=["The smallest", "The largest", "The oldest", "A random one"],
         answer=1, explain="The largest of k + 1 values can't be among the k smallest, so it goes."),
    dict(kind="mcq", q="`heapq` is a min-heap: `heap[0]` is the smallest value. How do you make it give you the **largest** price quickly?",
         options=["Use `heap[-1]`", "Push negated prices so the largest price becomes the smallest value", "Call `heapq.heapify(heap, reverse=True)`", "Sort the heap after each push"],
         answer=1, explain="`heap[-1]` is not guaranteed to be the max, and heapq has no reverse option. Negating values is the standard Python max-heap trick."),
    dict(kind="mcq", q="With n prices and a heap capped at size k, what is the running time?",
         options=["O(n)", "O(n log n)", "O(n log k)", "O(k log n)"],
         answer=2, explain="Each of the n prices does a push (and maybe a pop) on a heap of size about k, so each is O(log k)."),
    dict(kind="fill", q="Fill in the push and the size check.",
         code="for p in prices:\n    heapq.heappush(heap, ___)\n    if len(heap) ___ k:\n        heapq.heappop(heap)\nreturn sorted(-x for x in heap)",
         blanks=["-p", ">"], explain="Push the negated price, and pop as soon as the heap holds more than k values."),
]

LEARN["tk-leaderboard-order"] = dict(
    restate="""Each player has a name, a score and a finishing time (three lists, lined up by position). Sort the names by: higher score first; on a score tie, smaller time first; if both tie, alphabetical name.

Tiny example: `("amy", 10, 5)`, `("bo", 10, 3)`, `("cal", 12, 9)` gives `["cal", "bo", "amy"]`: cal has the top score, then bo beats amy on time.""",
    brute="""You could write your own comparison sort (bubble sort with an `if` ladder for the three rules). That is **O(n^2)**, and the `if` ladder is easy to get wrong.

There is no slower "obvious" approach worth worrying about: sorting is the answer. The real challenge is expressing three rules with mixed directions (score descending, time and name ascending) in one clean sort.

In code:

```python
class Solution:
    def leaderboard(self, names: List[str], scores: List[int], times: List[int]) -> List[str]:
        order = list(range(len(names)))

        def goes_before(i, j):  # the "if ladder" for the three rules
            if scores[i] != scores[j]:
                return scores[i] > scores[j]
            if times[i] != times[j]:
                return times[i] < times[j]
            return names[i] < names[j]

        # bubble sort: swap neighbors that are in the wrong order
        for end in range(len(order) - 1, 0, -1):
            for k in range(end):
                if goes_before(order[k + 1], order[k]):
                    order[k], order[k + 1] = order[k + 1], order[k]
        return [names[i] for i in order]
```""",
    insight="""**"First by, then by, then by"** is the signal for a **tuple sort key** (from the sorting section of the lesson). Python compares tuples one item at a time and only looks at the next item on a tie, which is exactly how tie-breaking rules work.

Mixed directions: `reverse=True` would flip **every** rule. Instead, negate the numeric field you want descending: key `(-score, time, name)`. `sorted` is O(n log n).""",
    trace="""Example 1: names `["ana", "ben", "cy"]`, scores `[90, 95, 90]`, times `[300, 400, 250]`.

1. `zip(scores, times, names)` makes `(90, 300, "ana")`, `(95, 400, "ben")`, `(90, 250, "cy")`.
2. Keys `(-score, time, name)`:

| player | key |
| --- | --- |
| ana | (-90, 300, "ana") |
| ben | (-95, 400, "ben") |
| cy | (-90, 250, "cy") |

3. Sorted by key: `(-95, ...)` first (ben). ana and cy tie on -90, so compare times: 250 < 300, cy first.
4. Return **["ben", "cy", "ana"]**.""",
    chunks=[
        dict(code="""class Solution:
    def leaderboard(self, names: List[str], scores: List[int], times: List[int]) -> List[str]:""",
             explain="""- The method the judge calls: three parallel lists in, a list of names out."""),
        dict(code="""        players = sorted(zip(scores, times, names), key=lambda p: (-p[0], p[1], p[2]))""",
             explain="""- `zip(scores, times, names)` glues the three lists into one tuple per player, so a player's fields travel together while sorting.
- `key=lambda p: (-p[0], p[1], p[2])` builds the comparison tuple: `-p[0]` puts the **highest** score first, `p[1]` puts the smaller time first, `p[2]` puts names alphabetically.
- Python compares the key tuples item by item and moves to the next item only on a tie, so the three rules apply in the right priority. O(n log n)."""),
        dict(code="""        return [name for _, _, name in players]""",
             explain="""- Each sorted item is `(score, time, name)`. Unpacking with `_, _, name` ignores the first two (`_` is the usual name for "don't care") and keeps the name, in sorted order."""),
    ],
)

GUIDED["tk-leaderboard-order"] = [
    dict(kind="mcq", q="How does Python compare the tuples `(-90, 300, \"ana\")` and `(-90, 250, \"cy\")`?",
         options=["By their lengths", "First items tie, so it compares second items: 250 < 300, so cy's tuple is smaller", "Alphabetically by the whole tuple's text", "It raises an error because the tuples mix types"],
         answer=1, explain="Tuples compare item by item and stop at the first difference. That is exactly a list of tie-break rules."),
    dict(kind="mcq", q="Score must be descending but time and name ascending. What works?",
         options=["`sorted(..., reverse=True)`", "Key `(-score, time, name)`", "Key `(score, -time, name)`", "Sort three separate times with no key"],
         answer=1, explain="`reverse=True` would flip time and name too. Negating only the score flips only that rule."),
    dict(kind="fill", q="Fill in the sort key.",
         code="players = sorted(zip(scores, times, names), key=lambda p: (___, p[1], p[2]))\nreturn [name for _, _, name in players]",
         blanks=["-p[0]"], explain="`p[0]` is the score; negating it sorts higher scores first."),
]

LEARN["tk-recent-pings"] = dict(
    restate="""Request times arrive in increasing order. For each request at time `t`, count how many requests (itself included) happened between `t - window` and `t`, both ends included. Return one count per request.

Tiny example: times `[1, 5, 9]`, window 4. At 1: just itself (1). At 5: window [1, 5] holds 1 and 5 (2). At 9: window [5, 9] holds 5 and 9 (2). Answer `[1, 2, 2]`.""",
    brute="""For each request, look back through all earlier requests and count those inside the window:

```python
class Solution:
    def recent_counts(self, times: List[int], window: int) -> List[int]:
        out = []
        for i, t in enumerate(times):
            count = 0
            for s in times[:i + 1]:  # look back at every request so far
                if s >= t - window:
                    count += 1
            out.append(count)
        return out
```

That is **O(n^2)**: for 10^5 requests, about 5 * 10^9 checks.""",
    insight="""Because the times are **sorted**, a request that falls out of the window for time `t` is also out for every later time. Old requests only ever leave from the **front** and new ones join at the **back**: that is a **queue**.

`collections.deque` (from the toolkit) does `append` and `popleft` in O(1). Keep the live requests in a deque, drop expired ones from the front, and the deque's length is the answer. Each request is added once and removed at most once, so the total is O(n). (A plain list's `pop(0)` is O(n), which would bring back the slowdown.)""",
    trace="""Example 1: `times = [1, 100, 3001, 3002]`, `window = 3000`.

| t | t - window | append t | pop front while q[0] < t - window | q | count |
| --- | --- | --- | --- | --- | --- |
| 1 | -2999 | [1] | nothing | [1] | 1 |
| 100 | -2900 | [1, 100] | nothing | [1, 100] | 2 |
| 3001 | 1 | [1, 100, 3001] | 1 < 1? no | [1, 100, 3001] | 3 |
| 3002 | 2 | [1, 100, 3001, 3002] | 1 < 2, pop 1; 100 < 2? no | [100, 3001, 3002] | 3 |

Return **[1, 2, 3, 3]**.""",
    chunks=[
        dict(code="""class Solution:
    def recent_counts(self, times: List[int], window: int) -> List[int]:
        q = deque()
        out = []""",
             explain="""- The method the judge calls.
- `q` holds the times of requests still inside the current window, oldest at the front. `deque` gives O(1) removal from the front.
- `out` collects one count per request."""),
        dict(code="""        for t in times:
            q.append(t)""",
             explain="""- Process requests in time order.
- The current request always counts, so add it to the back first. That also guarantees the deque is never empty when we look at `q[0]` next."""),
        dict(code="""            while q[0] < t - window:
                q.popleft()""",
             explain="""- `q[0]` is the oldest live request. If it is earlier than `t - window`, it is outside the window now and forever after (times only grow), so drop it.
- Use `<`, not `<=`: a request exactly at `t - window` is still inside the inclusive window.
- Each request is popped at most once over the whole run, so all these loops together cost O(n)."""),
        dict(code="""            out.append(len(q))
        return out""",
             explain="""- Everything left in the deque is inside `[t - window, t]`, so its length is the count for this request. `len` of a deque is O(1).
- Return all the counts in order."""),
    ],
)

GUIDED["tk-recent-pings"] = [
    dict(kind="mcq", q="Times are sorted. A request falls outside the window for time `t`. Can it be inside the window for a later time?",
         options=["Yes, windows can move backward", "No, later times only push the window's start further right", "Only if the window is 0", "Only for the very next request"],
         answer=1, explain="The window start `t - window` only grows, so an expired request stays expired. That is why we can throw it away for good."),
    dict(kind="mcq", q="New requests join at the back and expired ones leave from the front. Which structure fits best?",
         options=["A list with `pop(0)`", "A `collections.deque` with `popleft()`", "A set", "A heap"],
         answer=1, explain="A deque removes from the front in O(1). `list.pop(0)` shifts every remaining item, which is O(n)."),
    dict(kind="mcq", q="The window is inclusive. A request sits exactly at time `t - window`. Should it be popped?",
         options=["Yes", "No, it still counts, so pop only while `q[0] < t - window`", "Only if it is the first request", "It depends on t"],
         answer=1, explain="Inclusive means the boundary counts. Pop strictly older requests only."),
    dict(kind="fill", q="Fill in the expiry loop and the count.",
         code="for t in times:\n    q.append(t)\n    while q[0] ___ t - window:\n        q.___()\n    out.append(len(q))",
         blanks=["<", "popleft"], explain="Drop requests older than the window from the front with `popleft`."),
]

for _p in PROBLEMS:
    _p["learn"] = LEARN[_p["id"]]
    if _p["id"] in GUIDED:
        _p["guided"] = GUIDED[_p["id"]]
