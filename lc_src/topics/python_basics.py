"""Foundations: Python Fundamentals. Many tiny runnable exercises, grouped by concept."""
from lc_helpers import frame, array, hashmap, text, ints, word, distinct_ints

# ---------- Visualizer traces ----------

LOOP_CODE = """nums = [4, 7, 1, 9]
total = 0
for i in range(len(nums)):   # i = 0, 1, 2, 3 (never 4)
    total += nums[i]         # read the value at position i
print(total)                 # 21"""


def trace_loop():
    nums = [4, 7, 1, 9]
    frames = [frame("We have a list of 4 numbers. len(nums) is 4, so range(len(nums)) will hand out 0, 1, 2, 3. "
                    "The stop value 4 is NOT included, which is exactly right because the last valid index is 3.",
                    array(nums, "nums"), text("range(4) -> 0, 1, 2, 3", "range"), line=1, vars={"i": "-", "nums[i]": "-", "total": "-"})]
    total = 0
    frames.append(frame("Start the running total at 0 before the loop, so there is something to add to.",
                        array(nums, "nums"), text(total, "total"), line=2, vars={"i": "-", "nums[i]": "-", "total": total}))
    done = []
    for i in range(len(nums)):
        total += nums[i]
        frames.append(frame(f"i = {i}. nums[{i}] is {nums[i]}. Add it: total becomes {total}.",
                            array(nums, "nums", {"i": i}, highlight=[i], done=list(done)), text(total, "total"),
                            line=4, vars={"i": i, "nums[i]": nums[i], "total": total}))
        done.append(i)
    frames.append(frame("range ran out after i = 3, so the loop ends. If we had used range(len(nums) + 1), i would reach 4 and "
                        "nums[4] would raise IndexError. That is the classic off-by-one bug.",
                        array(nums, "nums", done=done), text(total, "total"), line=5, vars={"i": 3, "nums[i]": "-", "total": total}))
    return frames


SLICE_CODE = """s = [10, 20, 30, 40, 50, 60]
a = s[1:4]     # [20, 30, 40]  start included, stop excluded
b = s[:2]      # [10, 20]      missing start means 0
c = s[-2:]     # [50, 60]      negative counts from the end
d = s[::2]     # [10, 30, 50]  step 2 takes every other item
e = s[::-1]    # [60, 50, 40, 30, 20, 10]  step -1 walks backward"""


def trace_slicing():
    s = [10, 20, 30, 40, 50, 60]
    frames = [frame("A list with 6 items. Indexes run 0 to 5. Negative indexes also work: -1 is the last item, -2 the one before it.",
                    array(s, "s"), line=1, vars={"slice": "-", "result": "-"})]
    cases = [
        ("s[1:4]", 1, 4, 1, 2, "Start at index 1 and stop BEFORE index 4. So you get indexes 1, 2, 3. "
                               "Handy fact: the length of s[a:b] is b - a, here 4 - 1 = 3."),
        ("s[:2]", 0, 2, 1, 3, "No start means start at 0. Stop before 2, so indexes 0 and 1. s[:k] is 'the first k items'."),
        ("s[-2:]", 4, 6, 1, 4, "-2 means index len(s) - 2 = 4. No stop means go to the end. s[-k:] is 'the last k items'."),
        ("s[::2]", 0, 6, 2, 5, "No start, no stop, step 2: take index 0, skip 1, take 2, skip 3, take 4."),
        ("s[::-1]", 0, 6, -1, 6, "Step -1 walks from the end to the start. This is the standard way to reverse a list or string."),
    ]
    for label, lo, hi, step, ln, note in cases:
        idx = list(range(len(s)))[lo:hi:step] if step > 0 else list(range(len(s)))[::-1]
        result = [s[i] for i in idx]
        frames.append(frame(f"{label}: {note}",
                            array(s, "s", highlight=idx, window=[idx[0], idx[-1]] if step == 1 else None),
                            text(result, label), line=ln, vars={"slice": label, "result": str(result)}))
    frames.append(frame("Slices never raise IndexError. s[4:100] just gives [50, 60]. And a slice is a NEW list, so changing it does not change s.",
                        array(s, "s", highlight=[4, 5]), text(s[4:100], "s[4:100]"), line=1, vars={"slice": "s[4:100]", "result": str(s[4:100])}))
    return frames


COUNT_CODE = """word = "banana"
counts = {}
for ch in word:
    counts[ch] = counts.get(ch, 0) + 1
print(counts)   # {'b': 1, 'a': 3, 'n': 2}"""


def trace_counting():
    w = "banana"
    counts = {}
    frames = [frame("Start with an empty dict. Keys will be letters, values will be how many times we have seen them.",
                    array(list(w), "word"), hashmap(counts, "counts"), line=2, vars={"ch": "-", "counts.get(ch, 0)": "-"})]
    for i, ch in enumerate(w):
        before = counts.get(ch, 0)
        counts[ch] = before + 1
        why = "new letter, so get returns the default 0" if before == 0 else f"seen before, get returns {before}"
        frames.append(frame(f"ch = '{ch}': {why}. Store {before} + 1 = {counts[ch]}.",
                            array(list(w), "word", {"ch": i}, highlight=[i]), hashmap(counts, "counts", highlight=[ch]),
                            line=4, vars={"ch": ch, "counts.get(ch, 0)": before}))
    frames.append(frame("Done. Writing counts[ch] + 1 instead would crash with KeyError on the first new letter, because the key does not exist yet. "
                        ".get(ch, 0) avoids that by returning 0 for a missing key.",
                        hashmap(counts, "counts"), line=5, vars={"ch": "-", "counts.get(ch, 0)": "-"}))
    return frames


ORDER = [
    "py-sum-up-to-n", "py-count-evens", "py-countdown",
    "py-ends-of-list", "py-reverse-text", "py-first-k-items",
    "py-word-count", "py-tidy-text", "py-dash-join",
    "py-keep-positives", "py-remove-value", "py-double-in-place",
    "py-letter-tally", "py-price-lookup", "py-group-by-first-letter",
    "py-distinct-count", "py-has-repeat", "py-shared-values",
    "py-min-and-max", "py-closest-point",
    "py-first-negative-index", "py-add-lists", "py-top-scorer",
    "py-sort-by-length", "py-sort-pairs-by-second", "py-rank-players",
    "py-odd-squares", "py-length-map", "py-flatten-grid",
    "py-return-not-print", "py-helper-digit-sums", "py-early-exit",
    "py-tally-class", "py-linked-list-sum", "py-build-linked-list", "py-tree-family-sum", "py-leftmost-value",
    "py-io-passing-positions", "py-io-zero-negatives", "py-io-letter-and-digit",
]

LESSON = dict(
    title="Python Fundamentals",
    summary="The Python 3 you actually need for interview problems, practiced through many tiny exercises: loops, slicing, strings, lists, dicts, sets, tuples, sorting, comprehensions, functions, small classes, and how to read a problem's input and output.",
    sections=[
        dict(
            heading="How to use this topic",
            body="""Every exercise here is tiny on purpose: 3 to 10 lines. Each one starts with a short **lesson box** that explains one idea and shows a worked example, then asks you to use that idea once.

Go in order. The early exercises in each group are very gentle. If one feels hard, reread the lesson box, then run the worked example in your head line by line.

You do not need to finish all of them in one sitting. A good pace is one concept group (3 exercises) per session. When these feel easy, move on to the **Bridge Problems** topic, which mixes these ideas together.

A note on the code shape. Every answer goes inside this:

```python
class Solution:
    def some_name(self, nums: List[int]) -> int:
        # your code here
        return answer
```

`self` is just the first parameter every method gets. Ignore it for now. The parts after `self` are the inputs. The `-> int` tells you what to return.""",
        ),
        dict(
            heading="1. Loops and range",
            body="""A `for` loop repeats a block once for each item you hand it.

```python
for x in [3, 5, 8]:
    print(x)        # prints 3, then 5, then 8
```

`range` hands out whole numbers:

| Call | Numbers | Note |
| --- | --- | --- |
| `range(4)` | 0, 1, 2, 3 | starts at 0, stops BEFORE 4 |
| `range(2, 5)` | 2, 3, 4 | start included, stop excluded |
| `range(0, 10, 3)` | 0, 3, 6, 9 | third number is the step |
| `range(5, 0, -1)` | 5, 4, 3, 2, 1 | negative step counts down |

**Gotchas**

- The stop value is never included. To get 1 to n, write `range(1, n + 1)`. Forgetting the `+ 1` is the most common off-by-one bug.
- `range(len(nums))` gives the valid indexes `0` to `len(nums) - 1`. Use it when you need the position; use `for x in nums` when you only need the value.
- Set up a running total or counter **before** the loop, not inside it, or it resets every time.""",
            visual=0,
        ),
        dict(
            heading="2. Indexing and slicing",
            body="""Indexes start at 0. Negative indexes count from the end: `s[-1]` is the last item.

A slice `s[start:stop:step]` makes a **new** list (or string) of a range of items.

- `start` is included, `stop` is **excluded** (same rule as range).
- Leave out `start` to begin at 0; leave out `stop` to go to the end.
- `s[:k]` is the first k items, `s[-k:]` the last k, `s[::-1]` is reversed.

**Gotchas**

- `s[len(s)]` raises IndexError, but slices never do: `s[2:100]` just stops at the end.
- `s[-1]` on an empty list raises IndexError. Check `if not s:` first.
- Slicing copies, which costs O(k) time for k items. Fine for small things, but slicing inside a loop can turn O(n) into O(n^2).""",
            visual=1,
        ),
        dict(
            heading="3. String methods",
            body="""Strings are sequences of characters, so indexing, slicing and `for ch in s` all work. They also have handy methods:

| Method | Example | Result |
| --- | --- | --- |
| `s.lower()`, `s.upper()` | `"Hi".lower()` | `"hi"` |
| `s.strip()` | `"  hi  ".strip()` | `"hi"` |
| `s.split()` | `"a  b c".split()` | `["a", "b", "c"]` |
| `sep.join(list)` | `"-".join(["a", "b"])` | `"a-b"` |
| `s.replace(a, b)` | `"a.b".replace(".", "")` | `"ab"` |
| `s.count(x)` | `"banana".count("a")` | `3` |
| `ch.isalpha()`, `ch.isdigit()`, `ch.isalnum()` | `"7".isdigit()` | `True` |

**Gotchas**

- Strings are **immutable** (can't be changed). `s.lower()` returns a new string; it does not change `s`. Write `s = s.lower()`.
- `split()` with no argument splits on any run of spaces and drops empty pieces. `split(" ")` splits on every single space and can give empty strings.
- `join` is called on the separator, not the list: `" ".join(words)`, not `words.join(" ")`.
- Building a string with `+=` in a loop is slow for long strings. Collect pieces in a list and `"".join(pieces)` at the end.""",
        ),
        dict(
            heading="4. Building and modifying lists",
            body="""Common list moves:

```python
out = []            # start empty
out.append(5)       # add to the end: O(1)
out.pop()           # remove and return the last item: O(1)
out.insert(0, 9)    # add at the front: O(n), everything shifts
nums[2] = 7         # overwrite position 2
len(out)            # how many items
```

**Gotchas**

- **Do not remove items from a list while looping over it.** The loop skips the item right after each removal. Build a new list instead.
- `for x in nums: x = x * 2` does **not** change the list. `x` is just a name for the value. To change the list, loop over indexes: `nums[i] = nums[i] * 2`.
- `b = a` does not copy a list. Both names point at the same list. Use `b = a[:]` or `list(a)` for a copy.
- `[[0] * 3] * 2` makes two references to the SAME inner list. Use `[[0] * 3 for _ in range(2)]`.""",
        ),
        dict(
            heading="5. Dict counting and grouping",
            body="""A dict maps keys to values with O(1) average lookup.

```python
ages = {"ana": 20, "ben": 22}
ages["cy"] = 19          # add or overwrite
ages["ana"]              # 20
ages.get("zed", 0)       # 0, because "zed" is missing
"ben" in ages            # True (checks keys)
for name, age in ages.items():
    print(name, age)
```

**The counting pattern:** `counts[x] = counts.get(x, 0) + 1`.

**The grouping pattern:** make a list the first time you see a key, then append.

```python
groups = {}
for w in words:
    key = w[0]
    if key not in groups:
        groups[key] = []
    groups[key].append(w)
```

**Gotchas**

- `d[key]` on a missing key raises **KeyError**. `d.get(key, default)` returns the default instead.
- Keys must be immutable: strings, numbers, tuples. A list can't be a key.
- `collections.Counter` and `collections.defaultdict(list)` do these two patterns for you. Learn the plain version first so you know what they do.""",
            visual=2,
        ),
        dict(
            heading="6. Sets",
            body="""A set holds **unique** values with O(1) average membership checks.

```python
seen = set()          # NOT {} (that makes an empty dict)
seen.add(3)
3 in seen             # True
set([1, 1, 2])        # {1, 2}
{1, 2} & {2, 3}       # {2}       in both
{1, 2} | {2, 3}       # {1, 2, 3} in either
{1, 2} - {2, 3}       # {1}       in the first only
```

**Gotchas**

- Sets have no order. If the answer must be sorted, return `sorted(the_set)`, which gives a list.
- `x in some_list` is O(n); `x in some_set` is O(1). Turning a list into a set first is the most common speedup in interviews.""",
        ),
        dict(
            heading="7. Tuples and unpacking",
            body="""A tuple is a fixed, unchangeable group of values: `point = (3, 4)`.

**Unpacking** splits a group into names in one line:

```python
x, y = point              # x = 3, y = 4
a, b = b, a               # swap two variables
lo, hi = 0, len(nums) - 1 # set two pointers at once
for x, y in [[1, 2], [3, 4]]:
    print(x + y)          # 3, then 7
```

A function can return several values as a tuple: `return lo, hi`. The caller writes `lo, hi = f(...)`.

**Gotchas**

- Unpacking needs the exact count: `a, b = [1, 2, 3]` raises ValueError.
- Tuples can be dict keys and set items; lists can't.
- The judge on this site shows a returned tuple as a list, so `(1, 5)` prints as `[1, 5]`.""",
        ),
        dict(
            heading="8. enumerate and zip",
            body="""`enumerate` gives you the index AND the value:

```python
for i, name in enumerate(["ana", "ben"]):
    print(i, name)        # 0 ana, then 1 ben
```

`zip` walks two (or more) lists side by side:

```python
for name, score in zip(["ana", "ben"], [90, 75]):
    print(name, score)    # ana 90, then ben 75
```

**Gotchas**

- `zip` stops at the shorter list without any error.
- Use `enumerate(nums)` instead of `range(len(nums))` when you want both the index and the value; it reads more clearly and avoids `nums[i]` typos.""",
        ),
        dict(
            heading="9. Sorting with key=lambda",
            body="""Two ways to sort:

```python
nums = [3, 1, 2]
new = sorted(nums)     # returns a NEW sorted list; nums is unchanged
nums.sort()            # sorts nums itself and returns None
```

A **key** function tells Python what to compare. A `lambda` is a tiny one-line function: `lambda w: len(w)` means "given w, return len(w)".

```python
words = ["kiwi", "fig", "banana"]
sorted(words, key=len)                     # ['fig', 'kiwi', 'banana']
sorted(words, key=lambda w: w[-1])         # by last letter
sorted(words, reverse=True)                # Z to A
pairs = [["b", 2], ["a", 2], ["c", 1]]
sorted(pairs, key=lambda p: (-p[1], p[0])) # high number first, ties by name
```

**Gotchas**

- `nums = nums.sort()` sets `nums` to **None**. Either call `nums.sort()` on its own line or use `sorted`.
- Python's sort is **stable**: items with equal keys keep their original order.
- To sort one part descending and another ascending, negate the number in a tuple key: `(-score, name)`.""",
        ),
        dict(
            heading="10. List and dict comprehensions",
            body="""A comprehension builds a list (or dict, or set) in one line.

```python
squares = [x * x for x in range(5)]              # [0, 1, 4, 9, 16]
evens = [x for x in nums if x % 2 == 0]          # filter
lengths = {w: len(w) for w in ["hi", "hey"]}     # {'hi': 2, 'hey': 3}
flat = [x for row in grid for x in row]          # loops read left to right
```

Read it as: "make a list of **this expression**, for each x in nums, **if** the condition holds."

**Gotchas**

- The `if` at the end filters. An `if/else` that chooses a value goes at the front: `[x if x > 0 else 0 for x in nums]`.
- In a nested comprehension the loops are in the same order as nested `for` statements: outer first.
- If a comprehension gets hard to read, a normal loop is fine. Clear beats clever.""",
        ),
        dict(
            heading="11. Functions: return vs print",
            body="""`print` shows text on the screen. `return` hands a value back to whoever called the function. **The judge only sees what you return.**

```python
def double_print(x):
    print(x * 2)      # shows 10, but the function gives back None

def double_return(x):
    return x * 2      # gives back 10

a = double_print(5)   # screen shows 10, a is None
b = double_return(5)  # b is 10
```

**Gotchas**

- A function with no `return` returns `None`. If your answer comes out as `None`, you probably forgot to return.
- `return` ends the function immediately, even inside a loop. Use that to stop early once you know the answer.
- A "not found" return usually belongs **after** the loop, not in an `else` inside it, or you give up after checking only the first item.
- You can write helper functions. Inside `class Solution`, call another method with `self.helper(x)`, or define a small function inside your method.""",
        ),
        dict(
            heading="12. Simple classes, ListNode and TreeNode",
            body="""A class bundles data (attributes) with functions that use it (methods).

```python
class Wallet:
    def __init__(self):        # runs when you write Wallet()
        self.money = 0         # self.money is stored on this object
    def add(self, amount):
        self.money += amount
    def balance(self):
        return self.money

w = Wallet()
w.add(5)
w.add(3)
w.balance()                    # 8
```

`self` is the object itself. Anything you want to remember between method calls goes on `self`.

Linked list and tree problems give you small node classes:

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val         # the value stored here
        self.next = next       # the next node, or None at the end

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left       # left child or None
        self.right = right     # right child or None
```

On this site (and on LeetCode) the judge already defines these, so you do not paste them. A test written as `head = [1, 2, 3]` is turned into the chain `1 -> 2 -> 3` before your function runs. A tree written as `[1, 2, 3]` is listed level by level: root 1, left child 2, right child 3. `None` in that list marks a missing child.

**Gotchas**

- Always check for `None` before reading `.val` or `.next`, or you get `AttributeError: 'NoneType' object has no attribute 'val'`.
- Forgetting `self.` inside a method makes a temporary local variable that vanishes when the method ends.""",
        ),
        dict(
            heading="13. Reading a problem's input and output",
            body="""Problem examples look like this:

```
Input: nums = [2, 5, 9], target = 14
Output: [1, 2]
```

That means:

- Your function is called with `nums = [2, 5, 9]` and `target = 14`. These names match the parameters in the starter code: `def f(self, nums: List[int], target: int) -> List[int]`.
- Your function must **return** `[1, 2]`. Not print it.
- The type after `->` tells you what kind of value to return. `-> bool` means return `True` or `False`. If the problem shows `Output: true` (lowercase, from other languages), in Python that is `True`.
- If the problem says "modify nums in place" or the return type is `-> None`, change the list you were given and return nothing. The judge reads the list after your function finishes.
- "Return the indices" means positions (0, 1, 2...), not the values.

Read the **constraints** too: `1 <= len(nums)` means the list is never empty, so you do not need an empty check. `0 <= len(nums)` means it can be empty, so you do.""",
        ),
    ],
    visuals=[
        dict(title="A for loop over range(len(nums))", code=LOOP_CODE, trace=trace_loop),
        dict(title="Slicing a list", code=SLICE_CODE, trace=trace_slicing),
        dict(title="Counting with a dict and .get", code=COUNT_CODE, trace=trace_counting),
    ],
    quiz=[
        dict(q="Which numbers does `range(2, 6)` produce?", options=["2, 3, 4, 5, 6", "2, 3, 4, 5", "3, 4, 5, 6", "2, 4, 6"],
             answer=1, explain="Start is included and stop is excluded, so 6 is left out."),
        dict(q="`s = [5, 6, 7, 8]`. What is `s[1:3]`?", options=["[5, 6, 7]", "[6, 7, 8]", "[6, 7]", "[6]"],
             answer=2, explain="Indexes 1 and 2. The stop index 3 is excluded."),
        dict(q="`nums = [3, 1, 2]` then `nums = nums.sort()`. What is `nums` now?", options=["[1, 2, 3]", "[3, 1, 2]", "None", "An error"],
             answer=2, explain="`.sort()` sorts in place and returns None, and that None is what gets assigned. Use `sorted(nums)` to get a new list back."),
        dict(q="`d = {'a': 1}`. What does `d['b']` do?", options=["Returns None", "Returns 0", "Raises KeyError", "Adds 'b' to the dict"],
             answer=2, explain="Missing keys raise KeyError with square brackets. `d.get('b', 0)` returns 0 instead."),
        dict(q="A function prints the right answer but the judge says your output is None. Why?",
             options=["The judge is broken", "You printed instead of returning", "You used the wrong variable name", "Python prints None by default"],
             answer=1, explain="The judge only sees the returned value. A function with no return gives back None."),
    ],
    order=ORDER,
)


# ---------- Exercise builder ----------

def ex(concept, **kw):
    kw.setdefault("difficulty", "Easy")
    kw["tags"] = ["Python Basics", concept]
    kw["concept"] = concept
    return kw


L, S, ST, LI, D, SE, T, EZ, SO, C, F, CL, IO = ("Loops and range", "Indexing and slicing", "String methods",
                                              "Building lists", "Dict counting and grouping", "Sets",
                                              "Tuples and unpacking", "enumerate and zip", "Sorting with key",
                                              "Comprehensions", "Functions and return", "Simple classes",
                                              "Reading input and output")

PROBLEMS = [
    # ===================== Loops and range =====================
    ex(L,
       id="py-sum-up-to-n",
       title="Add Up 1 Through n",
       teach="""**Concept: a `for` loop with `range`, and a running total.**

`range(start, stop)` hands out the whole numbers from `start` up to, but **not including**, `stop`. A loop with a running total looks like this:

```python
total = 0                 # 1. make the total before the loop
for i in range(1, 4):     # 2. i takes the values 1, 2, 3
    total += i            # 3. total = total + i
print(total)              # 6
```

Step by step: total starts at 0. i = 1, total becomes 1. i = 2, total becomes 3. i = 3, total becomes 6. range stops before 4, so the loop ends. Result 6.

Notice we wrote `range(1, 4)` to get 1 through 3. To include a number n you must write `n + 1` as the stop.""",
       statement="""Given a whole number `n`, return the sum `1 + 2 + ... + n`. If `n` is 0, return 0.

Use a `for` loop with `range` (that is the skill being practiced).""",
       fn="sum_up_to", params=[("n", "int")], ret="int",
       examples=[dict(args=[4], explain="1 + 2 + 3 + 4 = 10."), dict(args=[1], explain="Just 1.")],
       constraints=["0 <= n <= 1000"],
       hints=["Start a variable `total` at 0 before the loop.",
              "Which range gives exactly 1, 2, ..., n? Remember the stop is excluded.",
              "`for i in range(1, n + 1): total += i`, then return total."],
       solution="""class Solution:
    def sum_up_to(self, n: int) -> int:
        total = 0
        for i in range(1, n + 1):
            total += i
        return total
""",
       walkthrough=[["total = 0", "We need somewhere to keep the sum. It starts at 0 because nothing has been added yet. It must be outside the loop or it would reset every step."],
                    ["for i in range(1, n + 1):", "range(1, n + 1) gives 1, 2, ..., n. The `+ 1` is needed because range stops before its stop value. When n is 0 this is range(1, 1), which is empty, so the loop body never runs."],
                    ["total += i", "Short for total = total + i. Adds the current number to the running sum."],
                    ["return total", "Hand the answer back to the judge. This is outside the loop so it runs once, after all numbers are added."]],
       approach="Keep a running total and add every number from 1 to n with a range loop.",
       complexity=["O(n)", "O(1)"],
       tests=[dict(args=[0], note="n = 0: the loop should not run, answer 0"),
              dict(args=[2], note="small n, checks the stop is n + 1"),
              dict(args=[3], note="1 + 2 + 3"),
              dict(args=[10], note="n = 10"),
              dict(args=[100], note="n = 100"),
              dict(args=[1000], note="largest n"),
              dict(args=[7], note="odd n"),
              dict(args=[50], note="n = 50")],
       gen=lambda r: [r.randint(0, 1000)],
       brute="""class Solution:
    def sum_up_to(self, n):
        return n * (n + 1) // 2
""",
       guided=[dict(kind="mcq", q="Which `range` gives exactly the numbers 1, 2, ..., n?",
                    options=["`range(n)`", "`range(1, n)`", "`range(1, n + 1)`", "`range(0, n - 1)`"], answer=2,
                    explain="The stop value is never included, so to reach n you stop at n + 1. `range(n)` gives 0 to n - 1, and `range(1, n)` misses n."),
               dict(kind="mcq", q="Where should `total = 0` go?",
                    options=["Inside the loop, as the first line", "Before the loop", "After the loop", "It is not needed"], answer=1,
                    explain="Inside the loop it would reset to 0 on every step and you would only keep the last number."),
               dict(kind="fill", q="Fill in the loop.", code="total = 0\nfor i in range(1, ___):\n    total ___ i\nreturn total",
                    blanks=["n + 1|n+1", "+="], explain="Stop at n + 1 so n is included, and add each i to the total.")],
       mistake_hints={"wrong": "Off by one? range(1, n) stops at n - 1. Use range(1, n + 1).",
                      "TypeError": "Make sure you return a number, and that total starts as 0 (not None)."},
       ),
    ex(L,
       id="py-count-evens",
       title="Count the Even Numbers",
       teach="""**Concept: looping over the values of a list, with a counter and an `if`.**

When you only need each value (not its position), loop over the list directly. `x % 2` is the remainder after dividing by 2: 0 for even numbers, 1 for odd ones.

```python
nums = [3, 8, 5, 6]
count = 0
for x in nums:            # x is 3, then 8, then 5, then 6
    if x % 2 == 0:        # True for 8 and 6
        count += 1
print(count)              # 2
```

In Python, `-4 % 2` is also 0, so negative even numbers work too. And 0 is even.""",
       statement="""Given a list of integers `nums`, return how many of them are even.""",
       fn="count_evens", params=[("nums", "List[int]")], ret="int",
       examples=[dict(args=[[3, 8, 5, 6]], explain="8 and 6 are even."), dict(args=[[1, 3, 5]], explain="No even numbers.")],
       constraints=["0 <= len(nums) <= 1000", "-1000 <= nums[i] <= 1000"],
       hints=["Keep a counter that starts at 0.", "A number x is even when `x % 2 == 0`.",
              "Loop `for x in nums:` and add 1 to the counter when x is even."],
       solution="""class Solution:
    def count_evens(self, nums: List[int]) -> int:
        count = 0
        for x in nums:
            if x % 2 == 0:
                count += 1
        return count
""",
       walkthrough=[["count = 0", "The counter starts at 0 because we have not seen any even numbers yet."],
                    ["for x in nums:", "Visit every value. We do not need positions, so we loop over the values directly."],
                    ["if x % 2 == 0:", "The remainder after dividing by 2 is 0 only for even numbers (including 0 and negatives like -4)."],
                    ["count += 1", "Found one more even number."],
                    ["return count", "After the loop has seen every value, return the count. An empty list never enters the loop and returns 0."]],
       approach="Loop over the values and count the ones whose remainder mod 2 is 0.",
       complexity=["O(n)", "O(1)"],
       tests=[dict(args=[[]], note="empty list"), dict(args=[[0]], note="0 is even"), dict(args=[[7]], note="single odd number"),
              dict(args=[[-4, -3]], note="negative numbers: -4 is even"), dict(args=[[2, 4, 6, 8]], note="all even"),
              dict(args=[[1, 1, 1]], note="all odd, repeated"), dict(args=[[2, 2, 3, 3]], note="duplicates")],
       gen=lambda r: [ints(r, r.randint(0, 30))],
       brute="""class Solution:
    def count_evens(self, nums):
        return len([x for x in nums if x % 2 == 0])
""",
       guided=[dict(kind="mcq", q="How do you test if `x` is even?",
                    options=["`x / 2 == 0`", "`x % 2 == 0`", "`x // 2 == 0`", "`x % 2 == 1`"], answer=1,
                    explain="`%` gives the remainder. Even numbers leave remainder 0. `x / 2 == 0` is only true for x = 0."),
               dict(kind="fill", q="Fill in the condition and the update.",
                    code="count = 0\nfor x in nums:\n    if x ___ 2 == 0:\n        count ___ 1\nreturn count",
                    blanks=["%", "+="], explain="Remainder 0 means even; add one to the counter.")],
       mistake_hints={"wrong": "Check negatives and 0: both -4 and 0 are even. `x % 2 == 0` handles them.",
                      "TypeError": "Did you return the count? A missing return gives None."},
       ),
    ex(L,
       id="py-countdown",
       title="Countdown List",
       teach="""**Concept: `range` with a step, and building a list in a loop.**

`range(start, stop, step)` moves by `step` each time. A negative step counts down. The stop is still excluded.

```python
out = []
for i in range(5, 0, -1):   # 5, 4, 3, 2, 1  (stops before 0)
    out.append(i)
print(out)                  # [5, 4, 3, 2, 1]
```

To count down to 1 you stop at 0. To count down to 0 you would stop at -1.""",
       statement="""Given `n`, return the list `[n, n - 1, ..., 2, 1]`. If `n` is 0, return an empty list.""",
       fn="countdown", params=[("n", "int")], ret="List[int]",
       examples=[dict(args=[5], explain="Counts down from 5 to 1."), dict(args=[0], explain="Nothing to count.")],
       constraints=["0 <= n <= 500"],
       hints=["Start with an empty list and append numbers to it.", "Use a range with a step of -1.",
              "`range(n, 0, -1)` gives n down to 1."],
       solution="""class Solution:
    def countdown(self, n: int) -> List[int]:
        out = []
        for i in range(n, 0, -1):
            out.append(i)
        return out
""",
       walkthrough=[["out = []", "An empty list to collect the numbers."],
                    ["for i in range(n, 0, -1):", "Start at n, step by -1, and stop before 0. So the last value is 1. If n is 0 the range is empty."],
                    ["out.append(i)", "Add each number to the end of the list, so they stay in countdown order."],
                    ["return out", "Return the finished list."]],
       approach="Loop with a negative step from n down to 1 and append each number.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[1], note="n = 1 gives [1]"), dict(args=[2], note="two numbers"), dict(args=[3], note="checks 1 is included and 0 is not"),
              dict(args=[10], note="n = 10"), dict(args=[500], note="largest n"), dict(args=[7], note="odd n"),
              dict(args=[4], note="even n"), dict(args=[25], note="medium n")],
       gen=lambda r: [r.randint(0, 100)],
       brute="""class Solution:
    def countdown(self, n):
        return list(range(1, n + 1))[::-1]
""",
       guided=[dict(kind="mcq", q="Which range gives 5, 4, 3, 2, 1?",
                    options=["`range(5, 1, -1)`", "`range(5, 0, -1)`", "`range(5, -1, -1)`", "`range(0, 5, -1)`"], answer=1,
                    explain="Stop is excluded, so stop at 0 to include 1. `range(5, 1, -1)` misses 1, `range(5, -1, -1)` adds 0, and `range(0, 5, -1)` is empty because it can't count up with a negative step."),
               dict(kind="fill", q="Fill in the range.", code="out = []\nfor i in range(n, ___, ___):\n    out.append(i)\nreturn out",
                    blanks=["0", "-1"], explain="Stop before 0 and step down by 1.")],
       mistake_hints={"wrong": "Check the ends: the list must start at n and end at 1 (not 0)."},
       ),

    # ===================== Indexing and slicing =====================
    ex(S,
       id="py-ends-of-list",
       title="First and Last",
       teach="""**Concept: indexing, including negative indexes.**

Position 0 is the first item. Position -1 is the last item, -2 the one before it, and so on.

```python
nums = [10, 20, 30]
nums[0]     # 10
nums[2]     # 30
nums[-1]    # 30, same item as nums[2]
nums[3]     # IndexError: the last valid index is len(nums) - 1 = 2
```

`nums[-1]` is the easy way to get the last item without computing `len(nums) - 1`.""",
       statement="""Given a non-empty list `nums`, return a list of two values: the first item and the last item. If the list has one item, that item is both first and last.""",
       fn="first_and_last", params=[("nums", "List[int]")], ret="List[int]",
       examples=[dict(args=[[10, 20, 30]], explain="First is 10, last is 30."), dict(args=[[7]], explain="One item is both.")],
       constraints=["1 <= len(nums) <= 1000"],
       hints=["The first item is at index 0.", "Negative index -1 is the last item.", "Return `[nums[0], nums[-1]]`."],
       solution="""class Solution:
    def first_and_last(self, nums: List[int]) -> List[int]:
        return [nums[0], nums[-1]]
""",
       walkthrough=[["return [nums[0], nums[-1]]", "Build a new two-item list. nums[0] is the first item, nums[-1] the last. The constraints say the list is never empty, so both indexes are safe. With one item, both point at the same value."]],
       approach="Index 0 and index -1.",
       complexity=["O(1)", "O(1)"],
       tests=[dict(args=[[1, 2]], note="two items"), dict(args=[[5, 5, 5]], note="all the same"), dict(args=[[-1, 0, 1]], note="negatives"),
              dict(args=[[0]], note="single zero"), dict(args=[[9, 1, 1, 1, 9]], note="same first and last"),
              dict(args=[[3, 2, 1]], note="descending"), dict(args=[list(range(100))], note="long list"),
              dict(args=[[-50]], note="single negative")],
       gen=lambda r: [ints(r, r.randint(1, 20))],
       mistake_hints={"IndexError": "The last index is len(nums) - 1, not len(nums). Or just use nums[-1]."},
       ),
    ex(S,
       id="py-reverse-text",
       title="Backwards Text",
       teach="""**Concept: slicing with a step, `s[start:stop:step]`.**

A slice copies a range of items. Leaving out start and stop means "the whole thing". A step of -1 walks backward.

```python
s = "data"
s[1:3]      # "at"   (indexes 1 and 2; 3 is excluded)
s[:2]       # "da"
s[::2]      # "dt"   (every other character)
s[::-1]     # "atad" (reversed)
```

Slicing works the same way on strings and lists, and an empty string reversed is still empty.""",
       statement="""Given a string `s`, return it reversed.""",
       fn="reverse_text", params=[("s", "str")], ret="str",
       examples=[dict(args=["data"], explain="d-a-t-a backward is a-t-a-d."), dict(args=["level"], explain="A palindrome reads the same backward.")],
       constraints=["0 <= len(s) <= 1000"],
       hints=["A slice can have a step.", "A negative step walks backward.", "`s[::-1]`"],
       solution="""class Solution:
    def reverse_text(self, s: str) -> str:
        return s[::-1]
""",
       walkthrough=[["return s[::-1]", "No start and no stop means the whole string. Step -1 means walk from the end to the start. The result is a new reversed string; s itself is not changed (strings can't be changed)."]],
       approach="Slice with step -1.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[""], note="empty string"), dict(args=["a"], note="single character"), dict(args=["ab"], note="two characters"),
              dict(args=["hello world"], note="contains a space"), dict(args=["123"], note="digits"), dict(args=["Aa"], note="case is kept"),
              dict(args=["racecar"], note="palindrome")],
       gen=lambda r: [word(r, r.randint(0, 15), "abcxyz ")],
       brute="""class Solution:
    def reverse_text(self, s):
        out = ""
        for ch in s:
            out = ch + out
        return out
""",
       mistake_hints={"wrong": "s[::-1] reverses. s[:-1] (no second colon) just drops the last character."},
       ),
    ex(S,
       id="py-first-k-items",
       title="Take the First k",
       teach="""**Concept: `s[:k]` and why slices never crash.**

`nums[:k]` means "from the start up to, not including, index k", which is exactly the first k items.

```python
nums = [4, 8, 15, 16]
nums[:2]     # [4, 8]
nums[:0]     # []  (zero items)
nums[:10]    # [4, 8, 15, 16]  asking for more than exists is fine
```

Indexing past the end (`nums[10]`) raises IndexError, but **slicing** past the end just stops at the end. That makes slices great for "first k" or "last k" questions where k might be too big.""",
       statement="""Given a list `nums` and a number `k`, return a new list with the first `k` items. If the list has fewer than `k` items, return all of them.""",
       fn="first_k", params=[("nums", "List[int]"), ("k", "int")], ret="List[int]",
       examples=[dict(args=[[4, 8, 15, 16], 2], explain="The first two items."), dict(args=[[1, 2], 5], explain="Only two items exist, so return both.")],
       constraints=["0 <= len(nums) <= 1000", "0 <= k <= 2000"],
       hints=["You do not need a loop.", "A slice with only a stop value starts at 0.", "`nums[:k]`"],
       solution="""class Solution:
    def first_k(self, nums: List[int], k: int) -> List[int]:
        return nums[:k]
""",
       walkthrough=[["return nums[:k]", "Slice from the start up to index k (excluded), which is k items. If k is larger than the list, the slice simply stops at the end, so no special case is needed."]],
       approach="Slice the first k items.",
       complexity=["O(k)", "O(k)"],
       tests=[dict(args=[[], 3], note="empty list"), dict(args=[[1, 2, 3], 0], note="k = 0 gives an empty list"),
              dict(args=[[1, 2, 3], 3], note="k equals the length"), dict(args=[[1, 2, 3], 4], note="k one more than the length"),
              dict(args=[[9], 1], note="single item"), dict(args=[[5, 5, 5, 5], 2], note="duplicates"),
              dict(args=[[-3, -2, -1], 1], note="negatives")],
       gen=lambda r: [ints(r, r.randint(0, 15)), r.randint(0, 20)],
       brute="""class Solution:
    def first_k(self, nums, k):
        out = []
        for i in range(min(k, len(nums))):
            out.append(nums[i])
        return out
""",
       mistake_hints={"IndexError": "A loop over range(k) breaks when k > len(nums). The slice nums[:k] is safe."},
       ),

    # ===================== String methods =====================
    ex(ST,
       id="py-word-count",
       title="How Many Words",
       teach="""**Concept: `split()` turns a string into a list of words.**

With no argument, `split()` cuts on any run of whitespace and ignores spaces at the ends.

```python
"the  quick fox ".split()   # ['the', 'quick', 'fox']
"".split()                  # []
"   ".split()               # []
"a b".split(" ")            # ['a', 'b']
"a  b".split(" ")           # ['a', '', 'b']   careful: an empty piece!
```

So for counting words, use plain `split()` and then `len(...)` on the result.""",
       statement="""Given a string `s` of words separated by one or more spaces (there may also be spaces at the start or end), return the number of words.""",
       fn="count_words", params=[("s", "str")], ret="int",
       examples=[dict(args=["the  quick fox "], explain="Three words; the extra spaces do not matter."), dict(args=["   "], explain="Only spaces, no words.")],
       constraints=["0 <= len(s) <= 1000", "`s` contains lowercase letters and spaces."],
       hints=["Turn the string into a list of words first.", "`split()` with no argument handles repeated spaces.", "`len(s.split())`"],
       solution="""class Solution:
    def count_words(self, s: str) -> int:
        words = s.split()
        return len(words)
""",
       walkthrough=[["words = s.split()", "Cut the string on any amount of whitespace. Empty pieces are dropped, so extra spaces never create fake words."],
                    ["return len(words)", "The number of items in the list is the number of words."]],
       approach="Split on whitespace and count the pieces.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[""], note="empty string"), dict(args=["one"], note="single word"), dict(args=["  padded  "], note="spaces at both ends"),
              dict(args=["a b c d"], note="single letters"), dict(args=["x     y"], note="many spaces between words"),
              dict(args=["word word word"], note="repeated words still count")],
       gen=lambda r: [" ".join(word(r, r.randint(0, 4), "ab") for _ in range(r.randint(0, 8)))],
       brute="""class Solution:
    def count_words(self, s):
        count, inside = 0, False
        for ch in s:
            if ch != " " and not inside:
                count += 1
            inside = ch != " "
        return count
""",
       mistake_hints={"wrong": "split(\" \") makes empty pieces for double spaces. Use split() with no argument."},
       ),
    ex(ST,
       id="py-tidy-text",
       title="Tidy Up a Label",
       teach="""**Concept: strings can't be changed, so methods return new strings.**

```python
s = "  Data Science "
s.strip()           # "Data Science"   (removes spaces at both ends)
s.lower()           # "  data science " (all lowercase)
s.strip().lower()   # "data science"   (you can chain methods)
print(s)            # "  Data Science " unchanged!
```

Calling `s.lower()` on its own line does nothing useful, because the new string is thrown away. Save it: `s = s.lower()`, or return it directly.""",
       statement="""Given a string `s`, return it with the spaces at the start and end removed and every letter in lowercase. Spaces in the middle stay as they are.""",
       fn="tidy", params=[("s", "str")], ret="str",
       examples=[dict(args=["  Data Science "], explain="Ends trimmed, letters lowered."), dict(args=["NEU"], explain="No spaces to trim.")],
       constraints=["0 <= len(s) <= 1000"],
       hints=["There is a method that removes spaces at the ends.", "There is a method that lowercases.", "`s.strip().lower()`"],
       solution="""class Solution:
    def tidy(self, s: str) -> str:
        return s.strip().lower()
""",
       walkthrough=[["return s.strip().lower()", "strip() returns a copy without leading and trailing whitespace. Calling .lower() on that copy returns another copy in lowercase. We return the final copy. The order of the two calls does not matter here."]],
       approach="Chain strip and lower.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[""], note="empty string"), dict(args=["   "], note="only spaces becomes empty"), dict(args=["a"], note="already tidy"),
              dict(args=["  Mixed   Case  "], note="middle spaces are kept"), dict(args=["ABC123"], note="digits are unchanged"),
              dict(args=["\tTab "], note="tabs count as whitespace"), dict(args=["Hello, World!"], note="punctuation kept")],
       gen=lambda r: [word(r, r.randint(0, 12), "aBcD  ")],
       mistake_hints={"wrong": "Did you call s.lower() without saving the result? Strings can't change; return the new string."},
       ),
    ex(ST,
       id="py-dash-join",
       title="Join With Dashes",
       teach="""**Concept: `separator.join(list_of_strings)`.**

`join` glues a list of strings together, putting the separator between each pair. You call it **on the separator**.

```python
"-".join(["2026", "01", "13"])   # "2026-01-13"
" ".join(["hi", "there"])        # "hi there"
"".join(["a", "b", "c"])         # "abc"
"-".join(["solo"])               # "solo" (no separator needed)
"-".join([])                     # ""
```

`join` only accepts strings. To join numbers, convert first: `"-".join(str(x) for x in nums)`.""",
       statement="""Given a list of strings `words`, return one string with the words joined by a single dash `-`.""",
       fn="join_with_dashes", params=[("words", "List[str]")], ret="str",
       examples=[dict(args=[["2026", "01", "13"]], explain="Dashes go between the pieces."), dict(args=[["solo"]], explain="One word needs no dash.")],
       constraints=["0 <= len(words) <= 100"],
       hints=["You want something between each pair of words, not after the last one.", "Strings have a join method.", "`\"-\".join(words)`"],
       solution="""class Solution:
    def join_with_dashes(self, words: List[str]) -> str:
        return "-".join(words)
""",
       walkthrough=[["return \"-\".join(words)", "join is called on the separator string \"-\". It places a dash between neighbors only, so there is no dash at the start or end, and an empty list gives \"\"."]],
       approach="Use the string join method with a dash separator.",
       complexity=["O(total length)", "O(total length)"],
       tests=[dict(args=[[]], note="empty list gives empty string"), dict(args=[["a", "b"]], note="two words"),
              dict(args=[["", ""]], note="two empty strings give a single dash"), dict(args=[["x", "y", "z"]], note="three words"),
              dict(args=[["same", "same"]], note="duplicates"), dict(args=[["has space", "ok"]], note="spaces inside a word are kept")],
       gen=lambda r: [[word(r, r.randint(1, 4)) for _ in range(r.randint(0, 6))]],
       brute="""class Solution:
    def join_with_dashes(self, words):
        out = ""
        for i, w in enumerate(words):
            if i > 0:
                out += "-"
            out += w
        return out
""",
       mistake_hints={"wrong": "A loop that adds \"-\" after every word leaves an extra dash at the end. join avoids that.",
                      "AttributeError": "join is a string method: \"-\".join(words), not words.join(\"-\")."},
       ),

    # ===================== Building and modifying lists =====================
    ex(LI,
       id="py-keep-positives",
       title="Keep Only the Positives",
       teach="""**Concept: build a new list with `append`.**

Start with `[]`, loop over the input, and `append` the items you want to keep.

```python
nums = [3, -1, 0, 5]
out = []
for x in nums:
    if x > 10:          # keep only big numbers (different rule than the task)
        out.append(x)
print(out)              # []
```

`append` adds one item to the end of a list in O(1) time. The original list is not touched.""",
       statement="""Given a list `nums`, return a new list with only the values greater than 0, in their original order.""",
       fn="keep_positives", params=[("nums", "List[int]")], ret="List[int]",
       examples=[dict(args=[[3, -1, 0, 5]], explain="0 is not greater than 0, so only 3 and 5 stay."), dict(args=[[-2, -7]], explain="No positives.")],
       constraints=["0 <= len(nums) <= 1000"],
       hints=["Start with an empty list.", "Loop over nums and check `x > 0`.", "Append the ones that pass, then return the new list."],
       solution="""class Solution:
    def keep_positives(self, nums: List[int]) -> List[int]:
        out = []
        for x in nums:
            if x > 0:
                out.append(x)
        return out
""",
       walkthrough=[["out = []", "A new empty list for the answer. We build a new one instead of changing nums."],
                    ["for x in nums:", "Look at each value in order, so the kept values keep their order."],
                    ["if x > 0:", "Strictly greater than 0. Zero is not positive."],
                    ["out.append(x)", "Add the value to the end of the answer list."],
                    ["return out", "Return the finished list."]],
       approach="Filter into a new list with a loop and append.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[[]], note="empty list"), dict(args=[[0]], note="zero is not positive"), dict(args=[[1]], note="single positive"),
              dict(args=[[5, 5, -5]], note="duplicates kept"), dict(args=[[1, 2, 3]], note="all positive"),
              dict(args=[[-1, 0, -1]], note="none positive")],
       gen=lambda r: [ints(r, r.randint(0, 20), -9, 9)],
       brute="""class Solution:
    def keep_positives(self, nums):
        return [x for x in nums if x > 0]
""",
       mistake_hints={"wrong": "Use x > 0, not x >= 0: zero is not positive."},
       ),
    ex(LI,
       id="py-remove-value",
       title="Remove Every Copy of a Value",
       teach="""**Concept: why you should not remove items from a list while looping over it.**

This looks right but is buggy:

```python
nums = [2, 2, 3]
for x in nums:
    if x == 2:
        nums.remove(x)
print(nums)   # [2, 3]  one 2 survived!
```

Why: the loop walks by position. After removing the item at position 0, everything shifts left, the second 2 moves into position 0, and the loop moves on to position 1, skipping it.

The safe way is to **build a new list** of the items you keep:

```python
out = []
for x in [2, 2, 3]:
    if x != 2:
        out.append(x)
print(out)    # [3]
```""",
       statement="""Given a list `nums` and a value `target`, return a new list with every copy of `target` removed. Keep the other values in their original order.""",
       fn="without_value", params=[("nums", "List[int]"), ("target", "int")], ret="List[int]",
       examples=[dict(args=[[2, 2, 3], 2], explain="Both 2s go."), dict(args=[[1, 4, 1, 5], 9], explain="9 is not there, nothing changes.")],
       constraints=["0 <= len(nums) <= 1000"],
       hints=["Do not call remove while looping.", "Build a new list instead.", "Append x when `x != target`."],
       solution="""class Solution:
    def without_value(self, nums: List[int], target: int) -> List[int]:
        out = []
        for x in nums:
            if x != target:
                out.append(x)
        return out
""",
       walkthrough=[["out = []", "A fresh list. Building a new one avoids the skipping bug from removing while looping."],
                    ["for x in nums:", "Walk the original list. We never change it, so the loop never skips."],
                    ["if x != target:", "Keep everything that is not the value we are removing."],
                    ["out.append(x)", "Add kept values in order."],
                    ["return out", "The list without any copy of target."]],
       approach="Keep values that differ from target in a new list.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[[], 1], note="empty list"), dict(args=[[1], 1], note="remove the only item"),
              dict(args=[[1, 1, 1, 1], 1], note="every item removed, catches the skipping bug"),
              dict(args=[[3, 1, 1, 3], 1], note="adjacent copies in the middle"), dict(args=[[5, 6, 7], 7], note="target at the end"),
              dict(args=[[-1, 0, -1], -1], note="negative target")],
       gen=lambda r: [ints(r, r.randint(0, 20), 0, 4), r.randint(0, 4)],
       brute="""class Solution:
    def without_value(self, nums, target):
        return [x for x in nums if x != target]
""",
       mistake_hints={"wrong": "If some copies survive, you probably removed while looping. Build a new list instead.",
                      "ValueError": "list.remove raises ValueError when the value is missing. A new list with a filter avoids it."},
       ),
    ex(LI,
       id="py-double-in-place",
       title="Double Every Value In Place",
       teach="""**Concept: changing a list in place needs indexes.**

This does nothing to the list:

```python
nums = [1, 2, 3]
for x in nums:
    x = x * 2      # x is a separate name; nums is unchanged
print(nums)        # [1, 2, 3]
```

To change the list itself, assign to a position:

```python
nums = [1, 2, 3]
for i in range(len(nums)):
    nums[i] = nums[i] * 10
print(nums)        # [10, 20, 30]
```

"In place" means change the list you were given rather than making a new one. The function then returns nothing (`-> None`).""",
       statement="""Given a list `nums`, double every value **in place**. Do not return anything; the judge checks `nums` after your function runs.""",
       fn="double_all", params=[("nums", "List[int]")], ret="None", inplace=0,
       examples=[dict(args=[[1, 2, 3]], explain="Each value is multiplied by 2."), dict(args=[[-4, 0]], explain="Negatives and zero work too.")],
       constraints=["0 <= len(nums) <= 1000"],
       hints=["`for x in nums: x *= 2` does not change the list.", "Loop over the indexes with `range(len(nums))`.", "`nums[i] *= 2`"],
       solution="""class Solution:
    def double_all(self, nums: List[int]) -> None:
        for i in range(len(nums)):
            nums[i] *= 2
""",
       walkthrough=[["for i in range(len(nums)):", "Loop over positions 0 to len(nums) - 1, because we need to write back into each position."],
                    ["nums[i] *= 2", "Read the value at position i, double it, and store it back at the same position. This changes the list itself."],
                    ["(no return)", "The problem asks for an in-place change, so there is nothing to return. The function returns None automatically."]],
       approach="Loop over indexes and overwrite each slot.",
       complexity=["O(n)", "O(1)"],
       tests=[dict(args=[[]], note="empty list"), dict(args=[[0]], note="zero stays zero"), dict(args=[[5]], note="single value"),
              dict(args=[[7, 7, 7]], note="all the same"), dict(args=[[-1, -2]], note="negatives"),
              dict(args=[[1000, -1000]], note="large values")],
       gen=lambda r: [ints(r, r.randint(0, 20))],
       mistake_hints={"wrong": "Did nums actually change? `x *= 2` in a value loop does not change the list. Write `nums[i] *= 2`.",
                      "TypeError": "If you built a new list, nums is still the old one. Assign into nums[i] instead (or use nums[:] = ...)."},
       ),

    # ===================== Dicts =====================
    ex(D,
       id="py-letter-tally",
       title="Tally Each Character",
       teach="""**Concept: counting with a dict and `.get`.**

```python
counts = {}
for ch in "abca":
    counts[ch] = counts.get(ch, 0) + 1
print(counts)    # {'a': 2, 'b': 1, 'c': 1}
```

`counts.get(ch, 0)` means "the count so far, or 0 if this character has never been seen". Writing `counts[ch] + 1` instead crashes with **KeyError** the first time you meet a new character, because that key does not exist yet.

(`collections.Counter("abca")` does the same in one call. Practice the plain version first.)""",
       statement="""Given a string `s`, return a dict mapping each character to how many times it appears.""",
       fn="letter_counts", params=[("s", "str")], ret="Dict[str, int]",
       examples=[dict(args=["abca"], explain="'a' twice, 'b' and 'c' once."), dict(args=["zz"], explain="Only 'z', twice.")],
       constraints=["0 <= len(s) <= 1000"],
       hints=["Start with an empty dict.", "For each character, add 1 to its count.", "`counts[ch] = counts.get(ch, 0) + 1`"],
       solution="""class Solution:
    def letter_counts(self, s: str) -> Dict[str, int]:
        counts = {}
        for ch in s:
            counts[ch] = counts.get(ch, 0) + 1
        return counts
""",
       walkthrough=[["counts = {}", "An empty dict. Keys will be characters, values will be counts."],
                    ["for ch in s:", "Visit every character, one at a time."],
                    ["counts[ch] = counts.get(ch, 0) + 1", "Look up the count so far (0 if new), add 1, and store it back. .get avoids the KeyError a brand new key would cause."],
                    ["return counts", "Return the whole dict. The order of keys does not matter for a dict."]],
       approach="One pass, increment a dict entry per character.",
       complexity=["O(n)", "O(k) for k distinct characters"],
       tests=[dict(args=[""], note="empty string gives an empty dict"), dict(args=["a"], note="single character"),
              dict(args=["aaaa"], note="all the same"), dict(args=["a a"], note="spaces are counted too"),
              dict(args=["AaA"], note="upper and lower case are different characters"), dict(args=["112233"], note="digits")],
       gen=lambda r: [word(r, r.randint(0, 20), "abc")],
       brute="""class Solution:
    def letter_counts(self, s):
        return {ch: s.count(ch) for ch in set(s)}
""",
       guided=None,
       mistake_hints={"KeyError": "counts[ch] + 1 fails for a new character. Use counts.get(ch, 0) + 1."},
       ),
    ex(D,
       id="py-price-lookup",
       title="Look Up Prices",
       teach="""**Concept: build a dict for fast lookup, and use `.get` for missing keys.**

When you need to look things up many times, put them in a dict once. Then each lookup is O(1) instead of searching a list.

```python
menu = {}
items = ["tea", "bagel"]
costs = [3, 4]
for i in range(len(items)):
    menu[items[i]] = costs[i]     # {'tea': 3, 'bagel': 4}

menu["tea"]              # 3
menu.get("soup", -1)     # -1, soup is not on the menu
menu["soup"]             # KeyError: 'soup'
```""",
       statement="""You get two lists of the same length: `names` (all different) and `prices`, where `prices[i]` is the price of `names[i]`. You also get a list `queries` of names.

Return a list with the price of each queried name, in order. Use `-1` for a name that is not in `names`.""",
       fn="prices_for", params=[("names", "List[str]"), ("prices", "List[int]"), ("queries", "List[str]")], ret="List[int]",
       examples=[dict(args=[["tea", "bagel"], [3, 4], ["bagel", "soup", "tea"]], explain="bagel costs 4, soup is missing (-1), tea costs 3."),
                 dict(args=[[], [], ["tea"]], explain="Nothing is for sale.")],
       constraints=["0 <= len(names) == len(prices) <= 500", "0 <= len(queries) <= 500", "All names are different."],
       hints=["Searching the names list for each query works but is slow. Build something faster first.",
              "Make a dict from name to price.", "For each query append `menu.get(q, -1)`."],
       solution="""class Solution:
    def prices_for(self, names: List[str], prices: List[int], queries: List[str]) -> List[int]:
        menu = {}
        for i in range(len(names)):
            menu[names[i]] = prices[i]
        out = []
        for q in queries:
            out.append(menu.get(q, -1))
        return out
""",
       walkthrough=[["menu = {}", "A dict from name to price, so each lookup later is O(1)."],
                    ["for i in range(len(names)): menu[names[i]] = prices[i]", "The two lists line up by position, so position i connects a name to its price. (zip, coming up later, does this more neatly.)"],
                    ["out = []", "The answers, one per query."],
                    ["for q in queries: out.append(menu.get(q, -1))", "Look up each query. .get returns -1 when the name is missing instead of crashing with KeyError."],
                    ["return out", "Return all the prices in query order."]],
       approach="Build a name to price dict once, then look up each query with a default.",
       complexity=["O(n + q)", "O(n)"],
       tests=[dict(args=[["a"], [1], []], note="no queries"), dict(args=[["a"], [1], ["a", "a"]], note="same query twice"),
              dict(args=[["a", "b"], [0, 0], ["b"]], note="price 0 is a real price, not missing"),
              dict(args=[["x"], [5], ["y", "z"]], note="all missing"), dict(args=[["Tea"], [2], ["tea"]], note="names are case sensitive"),
              dict(args=[["a", "b", "c"], [3, 2, 1], ["c", "b", "a"]], note="queries in reverse order")],
       gen=lambda r: (lambda names: [names, ints(r, len(names), 0, 50), [r.choice(names + ["zz", "yy"]) for _ in range(r.randint(0, 8))]])(
           list(dict.fromkeys(word(r, 2, "abc") for _ in range(r.randint(1, 6))))),
       brute="""class Solution:
    def prices_for(self, names, prices, queries):
        out = []
        for q in queries:
            out.append(prices[names.index(q)] if q in names else -1)
        return out
""",
       mistake_hints={"KeyError": "menu[q] crashes for a missing name. Use menu.get(q, -1).",
                      "wrong": "Check that a price of 0 is returned as 0. `menu.get(q) or -1` would turn 0 into -1."},
       ),
    ex(D,
       id="py-group-by-first-letter",
       title="Group Words by First Letter",
       teach="""**Concept: grouping with a dict of lists.**

The pattern: the first time you see a key, give it an empty list; then always append.

```python
groups = {}
for name in ["ana", "ben", "abe"]:
    key = name[0]                 # 'a', 'b', 'a'
    if key not in groups:
        groups[key] = []          # first time: make the list
    groups[key].append(name)
print(groups)   # {'a': ['ana', 'abe'], 'b': ['ben']}
```

`collections.defaultdict(list)` makes the empty list automatically, so you can skip the `if`. Either is fine.""",
       statement="""Given a list of non-empty lowercase words, return a dict that maps each first letter to the list of words starting with it. Inside each list keep the words in their original order (duplicates included).""",
       fn="group_by_initial", params=[("words", "List[str]")], ret="Dict[str, List[str]]",
       examples=[dict(args=[["ana", "ben", "abe"]], explain="'a' gets ana and abe in that order, 'b' gets ben."),
                 dict(args=[["cat", "cat"]], explain="Duplicates both go in the list.")],
       constraints=["0 <= len(words) <= 500", "1 <= len(words[i]) <= 10"],
       hints=["The key is `w[0]`.", "Make an empty list the first time a key shows up.", "Then `groups[key].append(w)`."],
       solution="""class Solution:
    def group_by_initial(self, words: List[str]) -> Dict[str, List[str]]:
        groups = {}
        for w in words:
            key = w[0]
            if key not in groups:
                groups[key] = []
            groups[key].append(w)
        return groups
""",
       walkthrough=[["groups = {}", "Maps a letter to a list of words."],
                    ["for w in words:", "Go through the words in order, so each group keeps the original order."],
                    ["key = w[0]", "The first character decides the group. Words are never empty, so w[0] is safe."],
                    ["if key not in groups: groups[key] = []", "First time we meet this letter: create its empty list. Without this, the append below would raise KeyError."],
                    ["groups[key].append(w)", "Add the word to its group."],
                    ["return groups", "The finished dict of groups."]],
       approach="Dict of lists keyed by first letter; create on first sight, append always.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[[]], note="no words gives an empty dict"), dict(args=[["a"]], note="single one-letter word"),
              dict(args=[["bb", "ba", "bc"]], note="one group keeps input order (not sorted)"),
              dict(args=[["x", "y", "z"]], note="every word in its own group"),
              dict(args=[["apple", "avocado", "banana", "apricot"]], note="group continues after a different letter"),
              dict(args=[["q", "q", "q"]], note="all duplicates")],
       gen=lambda r: [[word(r, r.randint(1, 3), "abc") for _ in range(r.randint(0, 10))]],
       brute="""class Solution:
    def group_by_initial(self, words):
        out = {}
        for k in set(w[0] for w in words):
            out[k] = [w for w in words if w[0] == k]
        return out
""",
       mistake_hints={"KeyError": "Create the empty list before appending: `if key not in groups: groups[key] = []`.",
                      "wrong": "Keep words in input order inside each group; do not sort them."},
       ),

    # ===================== Sets =====================
    ex(SE,
       id="py-distinct-count",
       title="Count Distinct Values",
       teach="""**Concept: a set keeps only unique values.**

```python
set([4, 4, 2, 4])     # {2, 4}
len(set([4, 4, 2]))   # 2
s = set()             # an empty set (NOT {}, which is an empty dict)
s.add(7)
s.add(7)              # adding again does nothing
len(s)                # 1
```""",
       statement="""Given a list `nums`, return how many different values it contains.""",
       fn="count_distinct", params=[("nums", "List[int]")], ret="int",
       examples=[dict(args=[[4, 4, 2, 4]], explain="Only 2 and 4."), dict(args=[[]], explain="No values.")],
       constraints=["0 <= len(nums) <= 1000"],
       hints=["Which container drops duplicates automatically?", "`set(nums)`", "Return its length."],
       solution="""class Solution:
    def count_distinct(self, nums: List[int]) -> int:
        return len(set(nums))
""",
       walkthrough=[["return len(set(nums))", "set(nums) keeps one copy of each value. len counts them. An empty list gives an empty set with length 0."]],
       approach="Turn the list into a set and count it.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[[1]], note="single value"), dict(args=[[3, 3, 3]], note="all the same"), dict(args=[[1, 2, 3]], note="all different"),
              dict(args=[[0, -0]], note="0 and -0 are the same number"), dict(args=[[-1, 1]], note="negative and positive differ"),
              dict(args=[[5, 1, 5, 1, 5]], note="alternating duplicates")],
       gen=lambda r: [ints(r, r.randint(0, 25), -5, 5)],
       brute="""class Solution:
    def count_distinct(self, nums):
        seen = []
        for x in nums:
            if x not in seen:
                seen.append(x)
        return len(seen)
""",
       ),
    ex(SE,
       id="py-has-repeat",
       title="Any Repeats?",
       teach="""**Concept: a `seen` set to remember what you have met.**

Checking `x in some_set` is O(1) on average. So you can walk a list once and ask "have I seen this before?" for each item.

```python
seen = set()
for name in ["ana", "ben", "ana"]:
    if name in seen:
        print("repeat:", name)   # prints repeat: ana
        break
    seen.add(name)
```

Order matters: check first, **then** add. If you add first, every item looks like a repeat of itself.""",
       statement="""Given a list `nums`, return `True` if any value appears more than once, otherwise `False`.""",
       fn="has_repeat", params=[("nums", "List[int]")], ret="bool",
       examples=[dict(args=[[1, 2, 1]], explain="1 appears twice."), dict(args=[[1, 2, 3]], explain="All different.")],
       constraints=["0 <= len(nums) <= 1000"],
       hints=["Keep a set of values you have already seen.", "For each value: if it is already in the set, you found a repeat.",
              "Otherwise add it and keep going. If the loop ends, return False."],
       solution="""class Solution:
    def has_repeat(self, nums: List[int]) -> bool:
        seen = set()
        for x in nums:
            if x in seen:
                return True
            seen.add(x)
        return False
""",
       walkthrough=[["seen = set()", "Values met so far. A set gives O(1) membership checks."],
                    ["for x in nums:", "Visit each value once."],
                    ["if x in seen: return True", "We met this value before, so it repeats. Return right away; no need to look further."],
                    ["seen.add(x)", "Remember this value for later items. This comes after the check so x is not compared with itself."],
                    ["return False", "The loop finished without a repeat. This line is after the loop, not inside it."]],
       approach="Walk once with a seen set; the first value already in the set proves a repeat.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[[]], note="empty list has no repeats"), dict(args=[[7]], note="single value"), dict(args=[[7, 7]], note="two equal values"),
              dict(args=[[1, 2, 3, 4, 1]], note="repeat at the very end"), dict(args=[[-1, 1]], note="negative and positive differ"),
              dict(args=[[0, 0, 0]], note="all the same")],
       gen=lambda r: [ints(r, r.randint(0, 12), 0, 30)],
       brute="""class Solution:
    def has_repeat(self, nums):
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] == nums[j]:
                    return True
        return False
""",
       mistake_hints={"wrong": "Check `x in seen` before `seen.add(x)`, and put `return False` after the loop, not in an else."},
       ),
    ex(SE,
       id="py-shared-values",
       title="Values In Both Lists",
       teach="""**Concept: set operations, and sorting a set back into a list.**

```python
a = {1, 2, 3}
b = {2, 3, 4}
a & b          # {2, 3}       intersection: in both
a | b          # {1, 2, 3, 4} union: in either
a - b          # {1}          difference: in a, not in b
sorted(a & b)  # [2, 3]       a sorted LIST
```

Sets have no reliable order, so when a problem wants a sorted answer, finish with `sorted(...)`.""",
       statement="""Given two lists `a` and `b`, return a sorted list (smallest first) of the distinct values that appear in both.""",
       fn="shared_values", params=[("a", "List[int]"), ("b", "List[int]")], ret="List[int]",
       examples=[dict(args=[[1, 2, 2, 3], [2, 3, 4]], explain="2 and 3 are in both. 2 is listed once."), dict(args=[[1], [2]], explain="Nothing shared.")],
       constraints=["0 <= len(a), len(b) <= 1000"],
       hints=["Turn both lists into sets.", "The `&` operator keeps values in both sets.", "`sorted(set(a) & set(b))`"],
       solution="""class Solution:
    def shared_values(self, a: List[int], b: List[int]) -> List[int]:
        return sorted(set(a) & set(b))
""",
       walkthrough=[["set(a) & set(b)", "Make each list a set (drops duplicates) and keep only values present in both."],
                    ["return sorted(...)", "sorted turns the set into a list in increasing order, which is the required format."]],
       approach="Set intersection, then sort.",
       complexity=["O(n log n)", "O(n)"],
       tests=[dict(args=[[], [1]], note="first list empty"), dict(args=[[1], []], note="second list empty"),
              dict(args=[[5, 5], [5]], note="duplicates appear once in the answer"), dict(args=[[3, 1, 2], [2, 3, 1]], note="all shared, output sorted"),
              dict(args=[[-2, -1], [-1, 0]], note="negatives"), dict(args=[[9, 8, 7], [7, 8, 9, 10]], note="answer must be sorted ascending")],
       gen=lambda r: [ints(r, r.randint(0, 12), -6, 6), ints(r, r.randint(0, 12), -6, 6)],
       brute="""class Solution:
    def shared_values(self, a, b):
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        out.sort()
        return out
""",
       mistake_hints={"wrong": "Remove duplicates and sort the result. sorted(set(a) & set(b)) does both."},
       ),

    # ===================== Tuples and unpacking =====================
    ex(T,
       id="py-min-and-max",
       title="Smallest and Largest Together",
       teach="""**Concept: multiple assignment and returning a tuple.**

Python can set several names at once and return several values at once.

```python
lo, hi = 5, 5            # lo = 5 and hi = 5

def low_high(nums):
    lo, hi = nums[0], nums[0]
    for x in nums:
        if x < lo:
            lo = x
        if x > hi:
            hi = x
    return lo, hi        # a tuple (lo, hi)

a, b = low_high([3, 9, 1])   # unpack: a = 1, b = 9
```

Starting `lo` and `hi` at the first item (not at 0) matters: if every number is negative, starting `hi` at 0 would give a wrong answer.""",
       statement="""Given a non-empty list `nums`, return a tuple `(smallest, largest)`. Try doing it in a single loop. (The judge shows the tuple as a list.)""",
       fn="min_max", params=[("nums", "List[int]")], ret="Tuple[int, int]",
       examples=[dict(args=[[3, 9, 1]], explain="Smallest 1, largest 9."), dict(args=[[-5, -2]], explain="Works with all-negative values.")],
       constraints=["1 <= len(nums) <= 1000"],
       hints=["Start both answers at nums[0].", "In one loop, update lo when you see something smaller and hi when you see something bigger.",
              "`return lo, hi` returns a tuple."],
       solution="""class Solution:
    def min_max(self, nums: List[int]) -> Tuple[int, int]:
        lo, hi = nums[0], nums[0]
        for x in nums:
            if x < lo:
                lo = x
            if x > hi:
                hi = x
        return lo, hi
""",
       walkthrough=[["lo, hi = nums[0], nums[0]", "Multiple assignment. Both start at a real value from the list, which is always a fair starting guess (0 would be wrong for all-negative lists)."],
                    ["for x in nums:", "Check every value once."],
                    ["if x < lo: lo = x", "Found something smaller, so it becomes the new smallest."],
                    ["if x > hi: hi = x", "Found something bigger. These are two separate ifs because the first value can update neither."],
                    ["return lo, hi", "Return both answers as a tuple (lo, hi)."]],
       approach="One pass tracking the smallest and largest seen so far.",
       complexity=["O(n)", "O(1)"],
       tests=[dict(args=[[7]], note="single value is both"), dict(args=[[2, 2, 2]], note="all the same"),
              dict(args=[[-1, -9, -3]], note="all negative: starting hi at 0 would fail"), dict(args=[[0, 100]], note="two values"),
              dict(args=[[5, 4, 3, 2, 1]], note="descending"), dict(args=[[1, 2, 3, 4, 5]], note="ascending")],
       gen=lambda r: [ints(r, r.randint(1, 20))],
       brute="""class Solution:
    def min_max(self, nums):
        return (min(nums), max(nums))
""",
       mistake_hints={"wrong": "Start lo and hi at nums[0], not 0 or a fixed number.", "TypeError": "Return both values: `return lo, hi`."},
       ),
    ex(T,
       id="py-closest-point",
       title="Point Closest to the Origin",
       teach="""**Concept: unpacking in a `for` loop.**

When each item is a small group, you can name its parts right in the loop header.

```python
points = [[3, 4], [1, 1]]
for x, y in points:        # unpack each [x, y] pair
    print(x * x + y * y)   # 25, then 2
```

This is the same as writing `p = points[i]; x = p[0]; y = p[1]` but much easier to read.

The squared distance from the origin `(0, 0)` is `x * x + y * y`. Comparing squared distances gives the same winner as real distances, without square roots.""",
       statement="""Given a non-empty list of points `points`, where each point is `[x, y]`, return the point closest to `(0, 0)`. If several are equally close, return the one that appears first.""",
       fn="closest_to_origin", params=[("points", "List[List[int]]")], ret="List[int]",
       examples=[dict(args=[[[3, 4], [1, 1], [-2, 0]]], explain="Squared distances are 25, 2, 4. [1, 1] wins."),
                 dict(args=[[[1, 0], [0, 1]]], explain="Both have squared distance 1, so the first one wins.")],
       constraints=["1 <= len(points) <= 500", "-100 <= x, y <= 100"],
       hints=["Keep the best point and its distance so far.", "Unpack with `for x, y in points:`.",
              "Only replace the best when the new distance is strictly smaller, so ties keep the earlier point."],
       solution="""class Solution:
    def closest_to_origin(self, points: List[List[int]]) -> List[int]:
        best = points[0]
        best_d = best[0] * best[0] + best[1] * best[1]
        for x, y in points:
            d = x * x + y * y
            if d < best_d:
                best, best_d = [x, y], d
        return best
""",
       walkthrough=[["best = points[0]", "Start by assuming the first point is the closest."],
                    ["best_d = best[0] * best[0] + best[1] * best[1]", "Its squared distance from the origin."],
                    ["for x, y in points:", "Unpack each [x, y] pair into two names."],
                    ["d = x * x + y * y", "Squared distance of this point."],
                    ["if d < best_d: best, best_d = [x, y], d", "Strictly smaller, so earlier points win ties. Tuple assignment updates both names in one line."],
                    ["return best", "The closest point."]],
       approach="Track the best point and its squared distance; replace only on a strictly smaller distance.",
       complexity=["O(n)", "O(1)"],
       tests=[dict(args=[[[5, 5]]], note="single point"), dict(args=[[[0, 0], [1, 1]]], note="origin itself"),
              dict(args=[[[2, 2], [-2, -2], [2, -2]]], note="three-way tie, first wins"), dict(args=[[[-3, 0], [0, -2]]], note="negatives"),
              dict(args=[[[10, 0], [0, 9], [6, 6]]], note="closest is in the middle"), dict(args=[[[1, 1], [1, 1]]], note="duplicate points")],
       gen=lambda r: [[[r.randint(-6, 6), r.randint(-6, 6)] for _ in range(r.randint(1, 8))]],
       brute="""class Solution:
    def closest_to_origin(self, points):
        return min(points, key=lambda p: p[0] ** 2 + p[1] ** 2)
""",
       mistake_hints={"wrong": "For ties keep the first point: replace only when the new distance is strictly smaller (<, not <=)."},
       ),

    # ===================== enumerate and zip =====================
    ex(EZ,
       id="py-first-negative-index",
       title="Where Is the First Negative?",
       teach="""**Concept: `enumerate` gives the index and the value together.**

```python
for i, x in enumerate([5, -2, 7]):
    print(i, x)       # 0 5, then 1 -2, then 2 7
```

That is cleaner than `for i in range(len(nums)): x = nums[i]`. It is perfect when you need to report a **position**.""",
       statement="""Given a list `nums`, return the index of the first negative number, or `-1` if there is none.""",
       fn="first_negative", params=[("nums", "List[int]")], ret="int",
       examples=[dict(args=[[5, -2, 7, -1]], explain="-2 is the first negative, at index 1."), dict(args=[[0, 3]], explain="No negatives.")],
       constraints=["0 <= len(nums) <= 1000"],
       hints=["You need both the position and the value.", "`for i, x in enumerate(nums):`", "Return i as soon as x < 0. Return -1 after the loop."],
       solution="""class Solution:
    def first_negative(self, nums: List[int]) -> int:
        for i, x in enumerate(nums):
            if x < 0:
                return i
        return -1
""",
       walkthrough=[["for i, x in enumerate(nums):", "enumerate hands out pairs (index, value). We unpack them into i and x."],
                    ["if x < 0: return i", "The first negative we meet is the answer, so return its index immediately. return also stops the loop."],
                    ["return -1", "Reached only if no value was negative."]],
       approach="Scan with enumerate and return the first index whose value is negative.",
       complexity=["O(n)", "O(1)"],
       tests=[dict(args=[[]], note="empty list"), dict(args=[[-1]], note="negative at index 0"), dict(args=[[0]], note="zero is not negative"),
              dict(args=[[1, 2, 3, -4]], note="negative at the end"), dict(args=[[-3, -3]], note="return the first, not the last"),
              dict(args=[[4, 4, 4]], note="all positive")],
       gen=lambda r: [ints(r, r.randint(0, 12), -3, 10)],
       brute="""class Solution:
    def first_negative(self, nums):
        negs = [i for i in range(len(nums)) if nums[i] < 0]
        return negs[0] if negs else -1
""",
       mistake_hints={"wrong": "Return the index i, not the value x. And put return -1 after the loop."},
       ),
    ex(EZ,
       id="py-add-lists",
       title="Add Two Lists Position by Position",
       teach="""**Concept: `zip` walks lists side by side.**

```python
a = [1, 2, 3]
b = [10, 20, 30]
for x, y in zip(a, b):
    print(x + y)          # 11, 22, 33
list(zip(a, b))           # [(1, 10), (2, 20), (3, 30)]
```

`zip` pairs the first items, then the second items, and so on. It stops when the shorter list runs out.""",
       statement="""Given two lists `a` and `b` of the same length, return a new list where item `i` is `a[i] + b[i]`.""",
       fn="add_lists", params=[("a", "List[int]"), ("b", "List[int]")], ret="List[int]",
       examples=[dict(args=[[1, 2, 3], [10, 20, 30]], explain="1+10, 2+20, 3+30."), dict(args=[[], []], explain="Empty in, empty out.")],
       constraints=["0 <= len(a) == len(b) <= 1000"],
       hints=["You need matching items from both lists at the same time.", "`zip(a, b)` gives pairs.", "Append `x + y` for each pair."],
       solution="""class Solution:
    def add_lists(self, a: List[int], b: List[int]) -> List[int]:
        out = []
        for x, y in zip(a, b):
            out.append(x + y)
        return out
""",
       walkthrough=[["out = []", "The new list of sums."],
                    ["for x, y in zip(a, b):", "zip pairs a[0] with b[0], a[1] with b[1], and so on. Unpack each pair into x and y."],
                    ["out.append(x + y)", "Add the matching items and store the sum."],
                    ["return out", "One sum per position."]],
       approach="zip the lists and add each pair.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[[5], [5]], note="single pair"), dict(args=[[-1, -2], [1, 2]], note="sums of zero"),
              dict(args=[[0, 0, 0], [0, 0, 0]], note="all zeros"), dict(args=[[1000], [-1000]], note="large opposite values"),
              dict(args=[[1, 2], [3, 4]], note="small lists")],
       gen=lambda r: (lambda n: [ints(r, n), ints(r, n)])(r.randint(0, 15)),
       brute="""class Solution:
    def add_lists(self, a, b):
        return [a[i] + b[i] for i in range(len(a))]
""",
       mistake_hints={"wrong": "a + b joins two lists end to end. You need the sum of each pair: zip them."},
       ),
    ex(EZ,
       id="py-top-scorer",
       title="Name of the Top Scorer",
       teach="""**Concept: zip two parallel lists and track the best.**

"Parallel lists" means item i of one list goes with item i of the other.

```python
names = ["ana", "ben", "cy"]
scores = [70, 95, 95]
best_name, best_score = names[0], scores[0]
for name, score in zip(names, scores):
    if score > best_score:            # strictly greater keeps the first on ties
        best_name, best_score = name, score
print(best_name)                      # ben
```""",
       statement="""You are given two lists of the same non-zero length: `names` and `scores`, where `scores[i]` belongs to `names[i]`. Return the name with the highest score. If several tie, return the one that comes first in the lists.""",
       fn="top_scorer", params=[("names", "List[str]"), ("scores", "List[int]")], ret="str",
       examples=[dict(args=[["ana", "ben", "cy"], [70, 95, 95]], explain="ben and cy tie at 95; ben comes first."),
                 dict(args=[["solo"], [3]], explain="Only one player.")],
       constraints=["1 <= len(names) == len(scores) <= 1000"],
       hints=["Track the best name and best score so far.", "Walk both lists with zip.", "Replace only on a strictly higher score."],
       solution="""class Solution:
    def top_scorer(self, names: List[str], scores: List[int]) -> str:
        best_name, best_score = names[0], scores[0]
        for name, score in zip(names, scores):
            if score > best_score:
                best_name, best_score = name, score
        return best_name
""",
       walkthrough=[["best_name, best_score = names[0], scores[0]", "Start with the first player as the leader."],
                    ["for name, score in zip(names, scores):", "Walk the two lists together, getting each player's name with their score."],
                    ["if score > best_score:", "Strictly greater, so on a tie the earlier player stays the leader."],
                    ["best_name, best_score = name, score", "New leader. Update both together."],
                    ["return best_name", "Return the name, not the score."]],
       approach="zip the lists and keep the first player with the highest score.",
       complexity=["O(n)", "O(1)"],
       tests=[dict(args=[["a", "b"], [1, 1]], note="tie, first wins"), dict(args=[["a", "b"], [1, 2]], note="last one wins"),
              dict(args=[["a", "b", "c"], [-5, -1, -3]], note="all negative scores"), dict(args=[["x", "y", "z"], [0, 0, 0]], note="all zero"),
              dict(args=[["p", "q", "r"], [9, 3, 9]], note="tie between first and last")],
       gen=lambda r: (lambda n: [[f"p{i}" for i in range(n)], ints(r, n, 0, 10)])(r.randint(1, 10)),
       brute="""class Solution:
    def top_scorer(self, names, scores):
        return names[scores.index(max(scores))]
""",
       mistake_hints={"wrong": "Use > (not >=) so ties keep the earlier name, and return the name rather than the score."},
       ),

    # ===================== Sorting with key =====================
    ex(SO,
       id="py-sort-by-length",
       title="Shortest Words First",
       teach="""**Concept: `sorted(..., key=...)` and stable sorting.**

A key function tells sort what to compare. `key=len` compares lengths.

```python
words = ["kiwi", "fig", "plum", "banana"]
sorted(words, key=len)    # ['fig', 'kiwi', 'plum', 'banana']
```

"kiwi" and "plum" both have length 4. Python's sort is **stable**, meaning equal items keep the order they had before, so "kiwi" stays ahead of "plum".

`sorted(x)` returns a new list. `x.sort()` changes x and returns **None**. So `x = x.sort()` sets x to None, a classic bug.""",
       statement="""Given a list of words, return a new list sorted from shortest to longest. Words of the same length keep their original order.""",
       fn="by_length", params=[("words", "List[str]")], ret="List[str]",
       examples=[dict(args=[["kiwi", "fig", "plum", "banana"]], explain="kiwi and plum tie at 4 letters and keep their order."),
                 dict(args=[["bb", "a"]], explain="a is shorter.")],
       constraints=["0 <= len(words) <= 1000"],
       hints=["You do not need to write a sort yourself.", "Sort by length with a key.", "`sorted(words, key=len)`"],
       solution="""class Solution:
    def by_length(self, words: List[str]) -> List[str]:
        return sorted(words, key=len)
""",
       walkthrough=[["return sorted(words, key=len)", "sorted builds a new list. key=len means compare words by their length. Because Python's sort is stable, words with equal length stay in their original order."]],
       approach="Stable sort by length.",
       complexity=["O(n log n)", "O(n)"],
       tests=[dict(args=[[]], note="empty list"), dict(args=[["one"]], note="single word"), dict(args=[["ccc", "bbb", "aaa"]], note="all same length keep original order"),
              dict(args=[["a", "bb", "ccc"]], note="already sorted"), dict(args=[["ccc", "bb", "a"]], note="reverse order"),
              dict(args=[["", "a", ""]], note="empty strings are shortest")],
       gen=lambda r: [[word(r, r.randint(0, 4), "ab") for _ in range(r.randint(0, 10))]],
       brute="""class Solution:
    def by_length(self, words):
        out = []
        for L in range(0, 1 + max([len(w) for w in words] + [0])):
            out += [w for w in words if len(w) == L]
        return out
""",
       mistake_hints={"TypeError": "words.sort() returns None. Use sorted(words, key=len), or sort first and then return words.",
                      "wrong": "Do not sort alphabetically for ties; a stable sort keeps the original order."},
       ),
    ex(SO,
       id="py-sort-pairs-by-second",
       title="Sort Pairs by Their Second Number",
       teach="""**Concept: `key=lambda` with a tuple for tie-breaks.**

A `lambda` is a one-line function. `lambda p: p[1]` means "given p, return p[1]".

```python
pairs = [[1, 3], [2, 1], [0, 3]]
sorted(pairs, key=lambda p: p[1])           # [[2, 1], [1, 3], [0, 3]]
sorted(pairs, key=lambda p: (p[1], p[0]))   # [[2, 1], [0, 3], [1, 3]]
```

A tuple key compares the first item, and only on a tie looks at the second. So `(p[1], p[0])` means "by second number, then by first number".""",
       statement="""Given a list of pairs `[a, b]`, return them sorted by `b` from small to large. If two pairs have the same `b`, put the one with the smaller `a` first.""",
       fn="sort_by_second", params=[("pairs", "List[List[int]]")], ret="List[List[int]]",
       examples=[dict(args=[[[1, 3], [2, 1], [0, 3]]], explain="b values are 3, 1, 3. [2, 1] first, then the two b = 3 pairs by a."),
                 dict(args=[[[5, 5]]], explain="One pair.")],
       constraints=["0 <= len(pairs) <= 1000"],
       hints=["Use sorted with a key.", "The key should look at p[1] first.", "`key=lambda p: (p[1], p[0])`"],
       solution="""class Solution:
    def sort_by_second(self, pairs: List[List[int]]) -> List[List[int]]:
        return sorted(pairs, key=lambda p: (p[1], p[0]))
""",
       walkthrough=[["sorted(pairs, ...)", "Make a new sorted list; the input is left alone."],
                    ["key=lambda p: (p[1], p[0])", "For each pair p, compare by the tuple (b, a). Tuples compare item by item, so b decides first and a breaks ties."]],
       approach="Sort with a tuple key (second, first).",
       complexity=["O(n log n)", "O(n)"],
       tests=[dict(args=[[]], note="empty"), dict(args=[[[3, 1], [2, 1], [1, 1]]], note="all same b, sorted by a"),
              dict(args=[[[1, 3], [1, 2], [1, 1]]], note="all same a"), dict(args=[[[0, -1], [0, 5]]], note="negative b"),
              dict(args=[[[2, 2], [2, 2]]], note="identical pairs"), dict(args=[[[9, 0], [1, 9]]], note="already sorted by b")],
       gen=lambda r: [[[r.randint(-5, 5), r.randint(-3, 3)] for _ in range(r.randint(0, 10))]],
       brute="""class Solution:
    def sort_by_second(self, pairs):
        out = [p[:] for p in pairs]
        for i in range(len(out)):
            for j in range(len(out) - 1 - i):
                if (out[j][1], out[j][0]) > (out[j + 1][1], out[j + 1][0]):
                    out[j], out[j + 1] = out[j + 1], out[j]
        return out
""",
       mistake_hints={"wrong": "Sort by the second number first, then the first number: key=lambda p: (p[1], p[0])."},
       ),
    ex(SO,
       id="py-rank-players",
       title="Leaderboard Order",
       teach="""**Concept: one part descending, another ascending, with a negated number.**

`reverse=True` flips the whole order, which would also flip the tie-break. The trick is to negate only the number:

```python
rows = [["cy", 80], ["ana", 95], ["ben", 95]]
sorted(rows, key=lambda r: (-r[1], r[0]))
# [['ana', 95], ['ben', 95], ['cy', 80]]
```

-95 is smaller than -80, so higher scores come first. Ties at 95 fall back to the name, in alphabetical order.

To combine two parallel lists first, use `zip`: `list(zip(names, scores))`.""",
       statement="""Given parallel lists `names` (all different) and `scores`, return the names ordered from highest score to lowest. Names with equal scores go in alphabetical order.""",
       fn="rank", params=[("names", "List[str]"), ("scores", "List[int]")], ret="List[str]",
       examples=[dict(args=[["cy", "ana", "ben"], [80, 95, 95]], explain="ana and ben tie at 95 and go alphabetically, then cy."),
                 dict(args=[["b", "a"], [1, 1]], explain="All tied, so alphabetical.")],
       constraints=["0 <= len(names) == len(scores) <= 1000", "Names are distinct."],
       hints=["Pair each name with its score using zip.", "Sort by a tuple key.", "Key `(-score, name)`, then keep only the names."],
       solution="""class Solution:
    def rank(self, names: List[str], scores: List[int]) -> List[str]:
        rows = list(zip(names, scores))
        rows.sort(key=lambda r: (-r[1], r[0]))
        return [name for name, score in rows]
""",
       walkthrough=[["rows = list(zip(names, scores))", "Pair each name with its score so they move together when sorted."],
                    ["rows.sort(key=lambda r: (-r[1], r[0]))", "Sort in place. -score puts high scores first; the name breaks ties alphabetically. Note we do not write rows = rows.sort(...), which would set rows to None."],
                    ["return [name for name, score in rows]", "Keep just the names, in the sorted order."]],
       approach="Zip into rows, sort by (-score, name), pull out the names.",
       complexity=["O(n log n)", "O(n)"],
       tests=[dict(args=[[], []], note="empty"), dict(args=[["x"], [5]], note="single player"),
              dict(args=[["c", "b", "a"], [1, 2, 3]], note="reverse of input order"), dict(args=[["d", "c", "b", "a"], [0, 0, 0, 0]], note="all tied"),
              dict(args=[["m", "n"], [-1, -2]], note="negative scores"), dict(args=[["zed", "amy", "bo"], [5, 5, 9]], note="tie below the leader")],
       gen=lambda r: (lambda n: [r.sample(["ana", "ben", "cy", "dee", "eli", "fay", "gus", "hal"], n), ints(r, n, 0, 5)])(r.randint(0, 8)),
       brute="""class Solution:
    def rank(self, names, scores):
        order = sorted(range(len(names)), key=lambda i: names[i])
        order = sorted(order, key=lambda i: scores[i], reverse=True)
        return [names[i] for i in order]
""",
       mistake_hints={"wrong": "reverse=True also reverses the name tie-break. Negate only the score: key=(-score, name).",
                      "TypeError": "list.sort() returns None. Sort on its own line, then use the list."},
       ),

    # ===================== Comprehensions =====================
    ex(C,
       id="py-odd-squares",
       title="Squares of the Odd Numbers",
       teach="""**Concept: a list comprehension with a filter.**

```python
nums = [1, 2, 3, 4]
[x * 10 for x in nums]              # [10, 20, 30, 40]
[x for x in nums if x > 2]          # [3, 4]
[x * 10 for x in nums if x > 2]     # [30, 40]
```

Read it as "x times 10, for each x in nums, if x > 2". It is the same as:

```python
out = []
for x in nums:
    if x > 2:
        out.append(x * 10)
```""",
       statement="""Given a list `nums`, return a list of the squares of the odd numbers, in their original order. Write it as one list comprehension.""",
       fn="odd_squares", params=[("nums", "List[int]")], ret="List[int]",
       examples=[dict(args=[[1, 2, 3, 4]], explain="1 and 3 are odd: [1, 9]."), dict(args=[[-3, 6]], explain="-3 is odd, (-3) * (-3) = 9.")],
       constraints=["0 <= len(nums) <= 1000"],
       hints=["The expression is `x * x`.", "The filter is `x % 2 != 0` (or `x % 2 == 1`, which also works for negatives in Python).",
              "`[x * x for x in nums if x % 2 != 0]`"],
       solution="""class Solution:
    def odd_squares(self, nums: List[int]) -> List[int]:
        return [x * x for x in nums if x % 2 != 0]
""",
       walkthrough=[["[x * x ...", "What goes into the new list: the square of x."],
                    ["for x in nums", "Where x comes from: each value of nums, in order."],
                    ["if x % 2 != 0]", "Keep only odd values. In Python -3 % 2 is 1, so negatives work."]],
       approach="One comprehension: square, loop, filter.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[[]], note="empty"), dict(args=[[2, 4]], note="no odd numbers"), dict(args=[[0]], note="zero is even"),
              dict(args=[[-1, -2, -5]], note="negative odds"), dict(args=[[1, 1]], note="duplicates"), dict(args=[[999]], note="large odd")],
       gen=lambda r: [ints(r, r.randint(0, 15), -20, 20)],
       brute="""class Solution:
    def odd_squares(self, nums):
        out = []
        for x in nums:
            if x % 2 == 1:
                out.append(x ** 2)
        return out
""",
       ),
    ex(C,
       id="py-length-map",
       title="Word to Length Map",
       teach="""**Concept: a dict comprehension.**

Same idea as a list comprehension, but with `key: value` and curly braces.

```python
names = ["ana", "bo"]
{n: n.upper() for n in names}   # {'ana': 'ANA', 'bo': 'BO'}
{n: len(n) for n in names}      # {'ana': 3, 'bo': 2}
```

If a key repeats, the later one simply overwrites the earlier one, so duplicates are harmless here.""",
       statement="""Given a list of words, return a dict mapping each word to its length.""",
       fn="length_map", params=[("words", "List[str]")], ret="Dict[str, int]",
       examples=[dict(args=[["ana", "bo"]], explain="ana has 3 letters, bo has 2."), dict(args=[["hi", "hi"]], explain="A repeated word appears once as a key.")],
       constraints=["0 <= len(words) <= 1000"],
       hints=["Use curly braces and `key: value`.", "The value is `len(w)`.", "`{w: len(w) for w in words}`"],
       solution="""class Solution:
    def length_map(self, words: List[str]) -> Dict[str, int]:
        return {w: len(w) for w in words}
""",
       walkthrough=[["{w: len(w) for w in words}", "For each word w, make the entry w -> len(w). A repeated word just sets the same key again to the same value."]],
       approach="Dict comprehension.",
       complexity=["O(total length)", "O(n)"],
       tests=[dict(args=[[]], note="empty list gives an empty dict"), dict(args=[[""]], note="empty word has length 0"),
              dict(args=[["a", "b", "c"]], note="all length 1"), dict(args=[["data", "science"]], note="two different lengths"),
              dict(args=[["x", "x", "y"]], note="duplicates"), dict(args=[["two words"]], note="space counts as a character")],
       gen=lambda r: [[word(r, r.randint(0, 5), "abc") for _ in range(r.randint(0, 8))]],
       brute="""class Solution:
    def length_map(self, words):
        d = {}
        for w in words:
            d[w] = len(w)
        return d
""",
       ),
    ex(C,
       id="py-flatten-grid",
       title="Flatten a Grid",
       teach="""**Concept: a nested comprehension.**

A grid is a list of rows, and each row is a list. To read every cell row by row, you loop twice. In a comprehension the loops go in the same order you would write them as normal loops, outer first:

```python
grid = [[1, 2], [3]]
[x for row in grid for x in row]    # [1, 2, 3]

# same as:
out = []
for row in grid:
    for x in row:
        out.append(x)
```""",
       statement="""Given a list of lists `grid` (rows can have different lengths, even 0), return one list with every value, row by row from left to right.""",
       fn="flatten", params=[("grid", "List[List[int]]")], ret="List[int]",
       examples=[dict(args=[[[1, 2], [3]]], explain="Row 0 gives 1, 2; row 1 gives 3."), dict(args=[[[], [4, 5]]], explain="An empty row adds nothing.")],
       constraints=["0 <= len(grid) <= 100", "0 <= len(grid[i]) <= 100"],
       hints=["You need a loop over rows and a loop over the values in each row.", "In a comprehension, write the outer loop first.",
              "`[x for row in grid for x in row]`"],
       solution="""class Solution:
    def flatten(self, grid: List[List[int]]) -> List[int]:
        return [x for row in grid for x in row]
""",
       walkthrough=[["[x", "Each value goes into the result as is."],
                    ["for row in grid", "Outer loop: take the rows in order."],
                    ["for x in row]", "Inner loop: the values of that row from left to right. Empty rows just contribute nothing."]],
       approach="Nested comprehension, outer loop over rows.",
       complexity=["O(total cells)", "O(total cells)"],
       tests=[dict(args=[[]], note="no rows"), dict(args=[[[]]], note="one empty row"), dict(args=[[[7]]], note="single cell"),
              dict(args=[[[1], [2], [3]]], note="one value per row"), dict(args=[[[1, 2, 3]]], note="single row"),
              dict(args=[[[3, 2], [], [1]]], note="empty row in the middle, order kept")],
       gen=lambda r: [[ints(r, r.randint(0, 4), 0, 9) for _ in range(r.randint(0, 5))]],
       brute="""class Solution:
    def flatten(self, grid):
        out = []
        for row in grid:
            out.extend(row)
        return out
""",
       mistake_hints={"wrong": "The loop order is `for row in grid for x in row` (outer first)."},
       ),

    # ===================== Functions and return =====================
    ex(F,
       id="py-return-not-print",
       title="Old Enough to Vote",
       teach="""**Concept: return a value, do not print it.**

```python
def check_print(age):
    print(age >= 18)        # shows True, but gives back None

def check_return(age):
    return age >= 18        # gives back True or False

x = check_print(20)         # screen: True, but x is None
y = check_return(20)        # y is True
```

The judge only looks at what your function **returns**. If your output shows `None`, look for a `print` that should be a `return`.

Also, a comparison like `age >= 18` is already `True` or `False`. You do not need `if age >= 18: return True else: return False`, though that works too.""",
       statement="""Given an age, return `True` if the person is 18 or older, otherwise `False`.""",
       fn="can_vote", params=[("age", "int")], ret="bool",
       examples=[dict(args=[20], explain="20 >= 18."), dict(args=[17], explain="17 is under 18.")],
       constraints=["0 <= age <= 130"],
       hints=["Return a bool, do not print.", "18 itself counts.", "`return age >= 18`"],
       solution="""class Solution:
    def can_vote(self, age: int) -> bool:
        return age >= 18
""",
       walkthrough=[["return age >= 18", "The comparison produces True or False, which is exactly the value we must give back. `>=` makes 18 itself count."]],
       approach="Return the comparison directly.",
       complexity=["O(1)", "O(1)"],
       tests=[dict(args=[18], note="exactly 18 counts"), dict(args=[0], note="age 0"), dict(args=[130], note="max age"),
              dict(args=[19], note="just above"), dict(args=[1], note="small age"), dict(args=[65], note="adult"),
              dict(args=[16], note="teen"), dict(args=[100], note="older adult")],
       mistake_hints={"wrong": "If your output is None, you printed instead of returning. Also check that 18 returns True (>=, not >)."},
       ),
    ex(F,
       id="py-helper-digit-sums",
       title="Digit Sums With a Helper",
       teach="""**Concept: writing a helper function and calling it.**

Breaking a problem into a small helper makes code easier to read and test. Inside `class Solution`, a helper is another method, and you call it with `self.`:

```python
class Solution:
    def count_letters(self, w):          # helper
        return len([c for c in w if c.isalpha()])

    def letters_each(self, words):       # main method
        return [self.count_letters(w) for w in words]
```

A digit sum adds the digits of a number. Two ways to get the digits of `n = 407`:

```python
sum(int(d) for d in str(407))   # "407" -> 4 + 0 + 7 = 11

total = 0
while n > 0:
    total += n % 10     # last digit
    n //= 10            # drop the last digit
```""",
       statement="""Given a list of non-negative integers `nums`, return a list where each number is replaced by the sum of its digits. Write a helper method `digit_sum(self, n)` and use it.""",
       fn="digit_sums", params=[("nums", "List[int]")], ret="List[int]",
       examples=[dict(args=[[407, 12, 5]], explain="4+0+7 = 11, 1+2 = 3, 5 = 5."), dict(args=[[0]], explain="The digit sum of 0 is 0.")],
       constraints=["0 <= len(nums) <= 1000", "0 <= nums[i] <= 10^9"],
       hints=["Write `def digit_sum(self, n):` that returns one number's digit sum.",
              "`n % 10` is the last digit and `n //= 10` removes it. Or loop over `str(n)`.",
              "The main method returns `[self.digit_sum(x) for x in nums]`."],
       solution="""class Solution:
    def digit_sum(self, n: int) -> int:
        total = 0
        while n > 0:
            total += n % 10
            n //= 10
        return total

    def digit_sums(self, nums: List[int]) -> List[int]:
        return [self.digit_sum(x) for x in nums]
""",
       walkthrough=[["def digit_sum(self, n: int) -> int:", "A helper that solves the small problem for one number. It must return its result so the caller can use it."],
                    ["total = 0", "Running sum of digits."],
                    ["while n > 0:", "Keep going while there are digits left. For n = 0 the loop does not run and we return 0, which is correct."],
                    ["total += n % 10", "n % 10 is the last digit (407 % 10 = 7)."],
                    ["n //= 10", "Integer division drops the last digit (407 // 10 = 40)."],
                    ["return total", "Hand the digit sum back."],
                    ["return [self.digit_sum(x) for x in nums]", "Call the helper on each number. self. is how one method calls another inside a class."]],
       approach="A helper computes one digit sum; the main method maps it over the list.",
       complexity=["O(n * d) for d digits", "O(n)"],
       tests=[dict(args=[[]], note="empty list"), dict(args=[[9]], note="single digit"), dict(args=[[10]], note="trailing zero"),
              dict(args=[[1000000000]], note="largest value"), dict(args=[[999999999]], note="many nines"),
              dict(args=[[0, 0, 1]], note="zeros")],
       gen=lambda r: [[r.randint(0, 10 ** 6) for _ in range(r.randint(0, 10))]],
       brute="""class Solution:
    def digit_sums(self, nums):
        return [sum(int(d) for d in str(x)) for x in nums]
""",
       mistake_hints={"NameError": "Inside the class, call the helper as self.digit_sum(x).",
                      "TypeError": "Does your helper return its total? A helper that prints returns None."},
       ),
    ex(F,
       id="py-early-exit",
       title="First Long Word",
       teach="""**Concept: `return` inside a loop stops early; "not found" goes after the loop.**

```python
def first_big(nums):
    for x in nums:
        if x > 100:
            return x       # stops the whole function right here
    return None            # only reached if nothing was big

first_big([5, 300, 900])   # 300 (900 is never even looked at)
first_big([1, 2])          # None
```

A very common bug is putting the "not found" return in an `else` inside the loop:

```python
for x in nums:
    if x > 100:
        return x
    else:
        return None        # BUG: gives up after the first item
```""",
       statement="""Given a list of words and a number `k`, return the first word whose length is greater than `k`. If no word is that long, return the empty string `""`.""",
       fn="first_long_word", params=[("words", "List[str]"), ("k", "int")], ret="str",
       examples=[dict(args=[["hi", "data", "science"], 3], explain="\"data\" has 4 letters, more than 3, and comes first."),
                 dict(args=[["a", "bb"], 5], explain="No word is longer than 5.")],
       constraints=["0 <= len(words) <= 1000", "0 <= k <= 20"],
       hints=["Loop over the words in order.", "Return the word as soon as `len(w) > k`.", "Put `return \"\"` after the loop, not inside it."],
       solution="""class Solution:
    def first_long_word(self, words: List[str], k: int) -> str:
        for w in words:
            if len(w) > k:
                return w
        return ""
""",
       walkthrough=[["for w in words:", "Check the words in order so the first match wins."],
                    ["if len(w) > k: return w", "Strictly longer than k. return ends the function at once, so later words are never checked."],
                    ["return \"\"", "After the loop: every word was checked and none qualified."]],
       approach="Linear scan with an early return; the default return sits after the loop.",
       complexity=["O(n)", "O(1)"],
       tests=[dict(args=[[], 0], note="no words"), dict(args=[["abc"], 3], note="length equal to k does not count"),
              dict(args=[["abcd"], 3], note="single word that qualifies"), dict(args=[["a", "b", "long"], 2], note="answer is not the first word (catches the else bug)"),
              dict(args=[["xx", "yy"], 1], note="two qualify, return the first"), dict(args=[["", ""], 0], note="empty words never qualify")],
       gen=lambda r: [[word(r, r.randint(0, 6), "ab") for _ in range(r.randint(0, 8))], r.randint(0, 5)],
       brute="""class Solution:
    def first_long_word(self, words, k):
        longs = [w for w in words if len(w) > k]
        return longs[0] if longs else ""
""",
       mistake_hints={"wrong": "Is your `return \"\"` inside the loop (maybe in an else)? Move it after the loop. Also use > k, not >= k."},
       ),

    # ===================== Simple classes =====================
    ex(CL,
       id="py-tally-class",
       title="Build a Tally Class",
       teach="""**Concept: a class keeps data between method calls on `self`.**

```python
class Wallet:
    def __init__(self):
        self.money = 0              # runs once, when Wallet() is created

    def add(self, amount):
        self.money += amount        # changes the stored value

    def balance(self):
        return self.money           # reads it back

w = Wallet()        # __init__ runs, money = 0
w.add(5)            # money = 5
w.add(3)            # money = 8
w.balance()         # 8
```

**How design problems are tested here:** the test lists the calls to make and the arguments for each, like
`["Wallet", "add", "balance"]` and `[[], [5], []]`. That means `w = Wallet()`, `w.add(5)`, `w.balance()`. The output lists what each call returned (`None` for the constructor and for methods that return nothing).""",
       statement="""Write a class `Tally` with:

- `Tally()` creates an empty tally.
- `add(x)` records the number `x` (returns nothing).
- `total()` returns the sum of all numbers added so far (0 if none).
- `how_many()` returns how many numbers have been added.""",
       design="Tally",
       starter="""class Tally:
    def __init__(self):
        pass  # set up your attributes on self here

    def add(self, x: int) -> None:
        pass

    def total(self) -> int:
        pass

    def how_many(self) -> int:
        pass
""",
       examples=[dict(args=[["Tally", "add", "add", "total", "how_many"], [[], [5], [3], [], []]],
                      explain="After adding 5 and 3, the total is 8 and 2 numbers were added."),
                 dict(args=[["Tally", "total", "how_many"], [[], [], []]], explain="Nothing added yet.")],
       constraints=["At most 1000 calls.", "-1000 <= x <= 1000"],
       hints=["Store two things on self in __init__: a running sum and a counter.", "add updates both.", "total and how_many just return them."],
       solution="""class Tally:
    def __init__(self):
        self.sum_so_far = 0
        self.count = 0

    def add(self, x: int) -> None:
        self.sum_so_far += x
        self.count += 1

    def total(self) -> int:
        return self.sum_so_far

    def how_many(self) -> int:
        return self.count
""",
       walkthrough=[["def __init__(self):", "The constructor. It runs once when Tally() is created and sets up the stored data."],
                    ["self.sum_so_far = 0", "The running sum lives on self so it survives between calls. A plain local `sum_so_far = 0` would vanish when __init__ ends."],
                    ["self.count = 0", "How many numbers have been added."],
                    ["def add(self, x): self.sum_so_far += x; self.count += 1", "Update both pieces of stored data. No return, so it returns None."],
                    ["def total(self): return self.sum_so_far", "Read the stored sum. Keeping a running sum makes this O(1) instead of re-adding everything."],
                    ["def how_many(self): return self.count", "Read the stored counter. Note the method name differs from the attribute name; naming both `count` would let the number hide the method."]],
       approach="Keep a running sum and a counter as attributes; methods update or read them.",
       complexity=["O(1) per call", "O(1)"],
       tests=[dict(args=[["Tally", "how_many"], [[], []]], note="new tally has 0 items"),
              dict(args=[["Tally", "add", "total"], [[], [-4], []]], note="negative number"),
              dict(args=[["Tally", "add", "add", "total"], [[], [5], [-5], []]], note="sum back to zero"),
              dict(args=[["Tally", "add", "how_many", "add", "how_many"], [[], [0], [], [0], []]], note="adding 0 still counts"),
              dict(args=[["Tally", "total", "add", "total"], [[], [], [7], []]], note="total before and after"),
              dict(args=[["Tally", "add", "add", "add", "total", "how_many"], [[], [1000], [1000], [1000], [], []]], note="large values"),
              dict(args=[["Tally", "add", "total", "add", "total", "add", "total"], [[], [1], [], [2], [], [3], []]], note="running totals"),
              dict(args=[["Tally", "add", "add", "how_many", "total"], [[], [2], [2], [], []]], note="duplicate values")],
       mistake_hints={"AttributeError": "Set every attribute in __init__ with self., like self.count = 0.",
                      "TypeError": "If a method has the same name as an attribute, the attribute hides it. Use different names.",
                      "wrong": "Store data on self, not in local variables, so it survives between calls."},
       ),
    ex(CL,
       id="py-linked-list-sum",
       title="Add Up a Linked List",
       teach="""**Concept: walking a linked list with `ListNode`.**

A linked list is a chain of nodes. Each node has `val` (its value) and `next` (the next node, or `None` at the end).

```python
# The judge turns head = [3, 1, 4] into: ListNode(3) -> ListNode(1) -> ListNode(4) -> None
cur = head              # start at the first node
while cur is not None:  # stop after the last node
    print(cur.val)      # 3, then 1, then 4
    cur = cur.next      # step forward
```

If the list is empty, `head` is `None` and the loop never runs. Reading `cur.val` when `cur` is `None` would raise `AttributeError`, which is why the loop checks first.""",
       statement="""Given the `head` of a linked list of integers, return the sum of all values. An empty list sums to 0.""",
       fn="sum_list", params=[("head", "Optional[ListNode]")], ret="int",
       examples=[dict(args=[[3, 1, 4]], explain="3 + 1 + 4 = 8."), dict(args=[[]], explain="Empty list, head is None.")],
       constraints=["0 <= number of nodes <= 1000"],
       hints=["Keep a pointer `cur` that starts at head.", "Loop while `cur is not None`.", "Add `cur.val`, then move with `cur = cur.next`."],
       solution="""class Solution:
    def sum_list(self, head: Optional[ListNode]) -> int:
        total = 0
        cur = head
        while cur is not None:
            total += cur.val
            cur = cur.next
        return total
""",
       walkthrough=[["total = 0", "Running sum."],
                    ["cur = head", "A pointer to the node we are looking at. Using a separate name keeps head pointing at the start."],
                    ["while cur is not None:", "None marks the end of the chain. For an empty list cur is None right away and we skip the loop."],
                    ["total += cur.val", "Add this node's value."],
                    ["cur = cur.next", "Step to the next node. Forgetting this line makes the loop run forever."],
                    ["return total", "Sum of every node."]],
       approach="Walk the chain with a pointer until None, adding values.",
       complexity=["O(n)", "O(1)"],
       tests=[dict(args=[[5]], note="single node"), dict(args=[[-1, -2]], note="negatives"), dict(args=[[0, 0, 0]], note="all zero"),
              dict(args=[[1, -1]], note="sum to zero"), dict(args=[[1000] * 10], note="ten equal nodes"), dict(args=[[2, 4, 6, 8]], note="even values")],
       gen=lambda r: [ints(r, r.randint(0, 20))],
       brute="""class Solution:
    def sum_list(self, head):
        if head is None:
            return 0
        return head.val + self.sum_list(head.next)
""",
       mistake_hints={"AttributeError": "You read .val or .next on None. Loop while cur is not None.",
                      "TLE": "Infinite loop: did you forget cur = cur.next?"},
       ),
    ex(CL,
       id="py-build-linked-list",
       title="Build a Linked List",
       teach="""**Concept: creating `ListNode` objects and linking them, with a dummy head.**

`ListNode(5)` makes one node with value 5 and `next = None`. To build a chain, keep a `tail` pointer to the last node and attach new nodes after it.

A **dummy** node is a fake starting node. It means you never need a special case for "the list is empty so far". At the end, the real list starts at `dummy.next`.

```python
dummy = ListNode(0)       # placeholder, not part of the answer
tail = dummy
for v in [7, 8]:
    tail.next = ListNode(v)   # hang a new node after the tail
    tail = tail.next          # the new node is now the tail
head = dummy.next             # 7 -> 8 -> None
```

The judge shows a returned linked list as a Python list, like `[7, 8]`.""",
       statement="""Given a list `values`, build a linked list with those values in the same order and return its head. For an empty list return `None`.""",
       fn="build", params=[("values", "List[int]")], ret="Optional[ListNode]",
       examples=[dict(args=[[7, 8, 9]], explain="Three nodes linked 7 -> 8 -> 9."), dict(args=[[]], explain="No nodes, so return None (shown as []).")],
       constraints=["0 <= len(values) <= 1000"],
       hints=["Make a dummy node and a tail pointer that starts at it.", "For each value: `tail.next = ListNode(v)` then `tail = tail.next`.",
              "Return `dummy.next`."],
       solution="""class Solution:
    def build(self, values: List[int]) -> Optional[ListNode]:
        dummy = ListNode(0)
        tail = dummy
        for v in values:
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next
""",
       walkthrough=[["dummy = ListNode(0)", "A placeholder node before the real list. Its value never matters."],
                    ["tail = dummy", "tail always points at the last node built so far."],
                    ["for v in values:", "One new node per value, in order."],
                    ["tail.next = ListNode(v)", "Create the node and attach it after the current last node."],
                    ["tail = tail.next", "Move tail forward so the next node attaches after this one."],
                    ["return dummy.next", "The real first node. For an empty input dummy.next is still None, which is the right answer."]],
       approach="Dummy head plus a tail pointer; append nodes one by one.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[[1]], note="single node"), dict(args=[[0, 0]], note="zeros"), dict(args=[[-5, 5]], note="negatives"),
              dict(args=[[3, 2, 1]], note="order is kept, not sorted"), dict(args=[[4, 4, 4, 4]], note="duplicates"),
              dict(args=[list(range(50))], note="fifty nodes")],
       gen=lambda r: [ints(r, r.randint(0, 20))],
       brute="""class Solution:
    def build(self, values):
        head = None
        for v in reversed(values):
            head = ListNode(v, head)
        return head
""",
       mistake_hints={"wrong": "Return dummy.next, not dummy (the dummy's 0 would show up first). And move tail after attaching.",
                      "AttributeError": "Start tail at a real node (the dummy) so tail.next is always valid."},
       ),
    ex(CL,
       id="py-tree-family-sum",
       title="Root Plus Its Children",
       teach="""**Concept: `TreeNode` with `left` and `right`, and checking for `None`.**

A tree node has `val`, `left` and `right`. A missing child is `None`.

The judge builds trees from a level-order list: `[1, 2, 3]` means root 1 with left child 2 and right child 3. `[1, None, 3]` means root 1 with no left child and right child 3.

```python
# root = [1, None, 3]
root.val            # 1
root.left           # None
root.right.val      # 3
root.left.val       # AttributeError! root.left is None
```

So always check a child before reading its value:

```python
s = root.val
if root.left is not None:
    s += root.left.val
```""",
       statement="""Given the `root` of a binary tree, return the root's value plus the values of its direct children (left and right, if they exist). Grandchildren do not count. An empty tree returns 0.""",
       fn="family_sum", params=[("root", "Optional[TreeNode]")], ret="int",
       examples=[dict(args=[[1, 2, 3, 10]], explain="1 + 2 + 3 = 6. The 10 is a grandchild (left child of 2), so it is ignored."),
                 dict(args=[[5, None, 4]], explain="No left child: 5 + 4 = 9.")],
       constraints=["0 <= number of nodes <= 100"],
       hints=["Handle `root is None` first.", "Start with root.val.", "Add root.left.val and root.right.val only when those children exist."],
       solution="""class Solution:
    def family_sum(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        total = root.val
        if root.left is not None:
            total += root.left.val
        if root.right is not None:
            total += root.right.val
        return total
""",
       walkthrough=[["if root is None: return 0", "An empty tree has no root, so there is nothing to read. Checking first avoids AttributeError."],
                    ["total = root.val", "Always count the root."],
                    ["if root.left is not None: total += root.left.val", "Only read the left child's value if it exists."],
                    ["if root.right is not None: total += root.right.val", "Same for the right child. Two separate ifs, because a node can have either, both, or neither."],
                    ["return total", "Root plus existing children."]],
       approach="Check for None before reading each node, add root and children.",
       complexity=["O(1)", "O(1)"],
       tests=[dict(args=[[]], note="empty tree"), dict(args=[[7]], note="root only"), dict(args=[[1, 2]], note="left child only"),
              dict(args=[[-1, -2, -3]], note="negatives"), dict(args=[[1, 2, 3, 4, 5, 6, 7]], note="grandchildren ignored"),
              dict(args=[[0, None, 0]], note="zeros with a missing left child"), dict(args=[[10, None, 20, None, 30]], note="deep right chain"),
              dict(args=[[4, 5, None, 6, 7]], note="right child missing, left has children")],
       gen=None,
       brute="""class Solution:
    def family_sum(self, root):
        if not root:
            return 0
        kids = [c.val for c in (root.left, root.right) if c]
        return root.val + sum(kids)
""",
       mistake_hints={"AttributeError": "A missing child is None. Check `root.left is not None` before reading root.left.val (and check root itself first)."},
       ),
    ex(CL,
       id="py-leftmost-value",
       title="Keep Going Left",
       teach="""**Concept: walking down a tree with a pointer.**

Just like `cur = cur.next` in a linked list, you can walk down a tree with `cur = cur.left` or `cur = cur.right`.

```python
# root = [8, 3, 10, 1]: 8 has left child 3, 3 has left child 1
cur = root
while cur.left is not None:   # can we still go left?
    cur = cur.left            # 8 -> 3 -> 1
print(cur.val)                # 1
```

Notice the loop checks `cur.left`, not `cur`. We want to stop **on** the last node, not fall off past it into `None`.""",
       statement="""Given the `root` of a non-empty binary tree, start at the root and keep moving to the left child until there is no left child. Return the value of the node where you stop.""",
       fn="leftmost", params=[("root", "Optional[TreeNode]")], ret="int",
       examples=[dict(args=[[8, 3, 10, 1]], explain="8, then 3, then 1, which has no left child."),
                 dict(args=[[4, None, 9]], explain="The root has no left child, so stop at 4 right away.")],
       constraints=["1 <= number of nodes <= 100"],
       hints=["Use a pointer `cur` starting at root.", "Loop while `cur.left is not None`.", "Return `cur.val` after the loop."],
       solution="""class Solution:
    def leftmost(self, root: Optional[TreeNode]) -> int:
        cur = root
        while cur.left is not None:
            cur = cur.left
        return cur.val
""",
       walkthrough=[["cur = root", "Start at the top. The tree is never empty, so cur is a real node."],
                    ["while cur.left is not None:", "Keep going as long as there is somewhere to go left. Checking cur.left (not cur) makes us stop on the last node instead of stepping into None."],
                    ["cur = cur.left", "Move down one level to the left."],
                    ["return cur.val", "The node with no left child."]],
       approach="Pointer walk down the left edge.",
       complexity=["O(h) for tree height h", "O(1)"],
       tests=[dict(args=[[5]], note="single node"), dict(args=[[1, 2, None, 3, None, 4]], note="long left chain"),
              dict(args=[[1, None, 2, None, 3]], note="only right children, answer is the root"),
              dict(args=[[1, 2, 3, None, 4, 5, 6]], note="left child has only a right child: stop there"),
              dict(args=[[-1, -2]], note="negatives"), dict(args=[[0, 0, 0]], note="all zeros"),
              dict(args=[[10, 5, 15, 2, 7, 12, 20, 1]], note="BST-shaped tree"),
              dict(args=[[3, 9, 20, None, None, 15, 7]], note="left child is a leaf")],
       brute="""class Solution:
    def leftmost(self, root):
        if root.left is None:
            return root.val
        return self.leftmost(root.left)
""",
       mistake_hints={"AttributeError": "You stepped into None. Loop on `cur.left is not None`, not `cur is not None`."},
       ),

    # ===================== Reading input and output =====================
    ex(IO,
       id="py-io-passing-positions",
       title="Positions of Passing Scores",
       teach="""**Concept: reading "Input / Output" in a problem.**

Suppose a problem shows:

```
Input: scores = [55, 90, 40, 70], cutoff = 60
Output: [1, 3]
```

Here is how to read it:

1. The starter code is `def passing_positions(self, scores: List[int], cutoff: int) -> List[int]:`. The names `scores` and `cutoff` in the Input line are those parameters. The judge calls your method with those values.
2. `-> List[int]` and `Output: [1, 3]` say you must **return** a list of ints. Printing it does not count.
3. `[1, 3]` are **positions** (indexes), not scores. Index 1 holds 90 and index 3 holds 70, the ones at or above 60.

Whenever an output surprises you, find which input items produce it. That is how you confirm you have understood the rule.""",
       statement="""Given a list `scores` and a number `cutoff`, return the list of indexes `i` where `scores[i] >= cutoff`, in increasing order.""",
       fn="passing_positions", params=[("scores", "List[int]"), ("cutoff", "int")], ret="List[int]",
       examples=[dict(args=[[55, 90, 40, 70], 60], explain="90 (index 1) and 70 (index 3) are at least 60."),
                 dict(args=[[60, 59], 60], explain="Exactly 60 passes (>=).")],
       constraints=["0 <= len(scores) <= 1000", "0 <= scores[i], cutoff <= 100"],
       hints=["The output holds indexes, not scores.", "Use enumerate to get both.", "Append i when `s >= cutoff`."],
       solution="""class Solution:
    def passing_positions(self, scores: List[int], cutoff: int) -> List[int]:
        out = []
        for i, s in enumerate(scores):
            if s >= cutoff:
                out.append(i)
        return out
""",
       walkthrough=[["out = []", "The indexes we will return."],
                    ["for i, s in enumerate(scores):", "We need the position i (that is what we return) and the score s (that is what we test)."],
                    ["if s >= cutoff: out.append(i)", "Passing includes the cutoff itself. Store the index, not the score."],
                    ["return out", "Indexes come out in increasing order automatically because we scanned left to right."]],
       approach="enumerate and collect indexes whose score meets the cutoff.",
       complexity=["O(n)", "O(n)"],
       tests=[dict(args=[[], 50], note="no scores"), dict(args=[[100], 0], note="cutoff 0 passes everyone"), dict(args=[[0, 0], 1], note="nobody passes"),
              dict(args=[[70, 70, 70], 70], note="all exactly at the cutoff"), dict(args=[[10, 90], 90], note="only the last passes"),
              dict(args=[[90, 10], 90], note="only the first passes")],
       gen=lambda r: [ints(r, r.randint(0, 15), 0, 100), r.randint(0, 100)],
       brute="""class Solution:
    def passing_positions(self, scores, cutoff):
        return [i for i in range(len(scores)) if scores[i] >= cutoff]
""",
       mistake_hints={"wrong": "Return indexes, not the scores themselves, and include scores equal to the cutoff."},
       ),
    ex(IO,
       id="py-io-zero-negatives",
       title="Clamp Negatives to Zero, In Place",
       teach="""**Concept: "modify in place, do not return anything".**

Some problems say "do this in place" and their starter code ends with `-> None`. For example:

```
Input: nums = [3, -1, 2]
Output: [3, 0, 2]
```

Here the Output is what `nums` must look like **after** your function finishes. Your function returns nothing; the judge looks at the list it handed you.

```python
def clamp(nums):
    for i in range(len(nums)):
        if nums[i] < 0:
            nums[i] = 0      # write into the given list
# returning a new list instead would leave the judge's nums unchanged
```""",
       statement="""Given a list `nums`, replace every negative number with 0 **in place**. Do not return anything.""",
       fn="zero_negatives", params=[("nums", "List[int]")], ret="None", inplace=0,
       examples=[dict(args=[[3, -1, 2]], explain="Only -1 changes."), dict(args=[[-5, -5]], explain="Both become 0.")],
       constraints=["0 <= len(nums) <= 1000"],
       hints=["You need to write into positions, so loop over indexes.", "If `nums[i] < 0`, set `nums[i] = 0`.", "No return statement needed."],
       solution="""class Solution:
    def zero_negatives(self, nums: List[int]) -> None:
        for i in range(len(nums)):
            if nums[i] < 0:
                nums[i] = 0
""",
       walkthrough=[["for i in range(len(nums)):", "Loop over positions because we must change the list itself."],
                    ["if nums[i] < 0:", "Only negative values change. Zero and positives stay."],
                    ["nums[i] = 0", "Overwrite in place. The judge reads nums after the call, so this is what it sees."]],
       approach="Index loop that overwrites negatives with 0.",
       complexity=["O(n)", "O(1)"],
       tests=[dict(args=[[]], note="empty"), dict(args=[[0]], note="zero stays"), dict(args=[[-1]], note="single negative"),
              dict(args=[[1, 2, 3]], note="nothing to change"), dict(args=[[-1000, 1000]], note="extreme values"),
              dict(args=[[-1, 0, -1, 0]], note="alternating")],
       gen=lambda r: [ints(r, r.randint(0, 15), -9, 9)],
       mistake_hints={"wrong": "Did you return a new list? The judge reads nums itself. Change nums[i] in place."},
       ),
    ex(IO,
       id="py-io-letter-and-digit",
       title="Has a Letter and a Digit",
       teach="""**Concept: "Output: true" means return the Python bool `True`.**

Many problem sites write outputs as `true` / `false` (lowercase, from other languages). In Python 3 that means returning `True` / `False`, and the return type in the starter code is `-> bool`.

Returning the string `"true"` or the number `1` is wrong: the judge compares the exact value.

A handy pattern for "does any character satisfy X?":

```python
s = "abc7"
any(ch.isdigit() for ch in s)    # True: at least one digit
any(ch.isupper() for ch in s)    # False
```

Or with plain flags:

```python
has_digit = False
for ch in s:
    if ch.isdigit():
        has_digit = True
```""",
       statement="""Given a string `s`, return `True` if it contains at least one letter **and** at least one digit, otherwise `False`.

```
Input: s = "neu2026"
Output: true
```""",
       fn="has_letter_and_digit", params=[("s", "str")], ret="bool",
       examples=[dict(args=["neu2026"], explain="Has letters and digits."), dict(args=["12345"], explain="No letter.")],
       constraints=["0 <= len(s) <= 1000", "`s` contains printable ASCII characters."],
       hints=["Track two flags, one for letters and one for digits.", "`ch.isalpha()` and `ch.isdigit()` test a character.",
              "Return `has_letter and has_digit` (a bool, not a string)."],
       solution="""class Solution:
    def has_letter_and_digit(self, s: str) -> bool:
        has_letter = False
        has_digit = False
        for ch in s:
            if ch.isalpha():
                has_letter = True
            elif ch.isdigit():
                has_digit = True
        return has_letter and has_digit
""",
       walkthrough=[["has_letter = False / has_digit = False", "Two flags. They start False because we have not seen anything yet."],
                    ["for ch in s:", "Check each character."],
                    ["if ch.isalpha(): has_letter = True", "Found a letter. Once True it stays True."],
                    ["elif ch.isdigit(): has_digit = True", "Found a digit. Spaces and punctuation set neither flag."],
                    ["return has_letter and has_digit", "and gives True only if both flags are True. The result is a real bool, which is what `-> bool` asks for."]],
       approach="Two boolean flags set during one scan.",
       complexity=["O(n)", "O(1)"],
       tests=[dict(args=[""], note="empty string"), dict(args=["a"], note="letter only"), dict(args=["1"], note="digit only"),
              dict(args=["a1"], note="smallest True case"), dict(args=["!!! ??"], note="punctuation only"),
              dict(args=["A-9"], note="uppercase letter and digit with a dash"), dict(args=["data science"], note="letters and a space, no digit")],
       gen=lambda r: [word(r, r.randint(0, 8), "ab12 !")],
       brute="""class Solution:
    def has_letter_and_digit(self, s):
        return any(c.isalpha() for c in s) and any(c.isdigit() for c in s)
""",
       mistake_hints={"wrong": "Return the bool True or False, not the string \"true\". Both conditions must hold (and, not or)."},
       ),
]

# Drop optional keys that were set to None so the build ignores them
for _p in PROBLEMS:
    for _k in [k for k, v in _p.items() if v is None]:
        del _p[_k]


# ---------- "Learn this problem" walkthroughs and guided steps (second pass) ----------
# chunks are given as (number_of_solution_lines, explanation); _attach_learn slices the reference solution so the
# chunks always join back into exactly the full solution.

def _hdr(fn_desc):
    return ("The method header from the starter code. `self` is just the object (ignore it). " + fn_desc +
            " The part after `->` is the type you must **return**.")


LEARN = {
    "py-sum-up-to-n": dict(
        restate="You get one whole number `n`. Add up every number from 1 to n and hand back that total. For n = 4 that is 1 + 2 + 3 + 4 = 10.",
        brute="""The simple loop IS the right approach here: visit each number once and add it. That is O(n) time, and with n at most 1000 that is 1000 tiny steps, instantly fast. (There is also a math shortcut, `n * (n + 1) // 2`, which is O(1), but the goal here is practicing loops.)

In code:

```python
class Solution:
    def sum_up_to(self, n: int) -> int:
        total = 0
        for i in range(1, n + 1):  # 1, 2, ..., n
            total += i
        return total
```""",
        insight="A running total: make a variable before the loop, add to it inside, return it after. The only trap is `range`: its stop value is excluded, so to include n you write `range(1, n + 1)`.",
        trace="""Example 1, n = 4. range(1, 5) gives 1, 2, 3, 4.

| step | i | total after the step |
| --- | --- | --- |
| start | - | 0 |
| 1 | 1 | 1 |
| 2 | 2 | 3 |
| 3 | 3 | 6 |
| 4 | 4 | 10 |

The range is used up, so we return 10.""",
        chunks=[(2, _hdr("`n` is the number we count up to.")),
                (1, "`total = 0` creates the running sum **before** the loop. If it were inside the loop it would reset to 0 every time."),
                (2, "`for i in range(1, n + 1):` hands out 1, 2, ..., n (the `+ 1` is needed because range stops before its stop value). `total += i` adds each one to the sum."),
                (1, "`return total` runs once, after the loop, and gives the answer back to the judge.")],
    ),
    "py-count-evens": dict(
        restate="You get a list of whole numbers. Count how many of them are even (divisible by 2) and return that count. For [3, 8, 5, 6] the even ones are 8 and 6, so the answer is 2.",
        brute="""Looking at every number once is already the best possible: you cannot know how many are even without checking each one. O(n) time, O(1) extra space. With 1000 numbers that is 1000 checks.

In code:

```python
class Solution:
    def count_evens(self, nums: List[int]) -> int:
        count = 0
        for x in nums:
            if x % 2 == 0:  # no remainder means even
                count += 1
        return count
```""",
        insight="A counter plus an `if` inside a loop. The test for even is the remainder operator: `x % 2 == 0`. It also works for 0 and negative numbers in Python.",
        trace="""Example 1, nums = [3, 8, 5, 6].

| x | x % 2 | even? | count |
| --- | --- | --- | --- |
| 3 | 1 | no | 0 |
| 8 | 0 | yes | 1 |
| 5 | 1 | no | 1 |
| 6 | 0 | yes | 2 |

Return 2.""",
        chunks=[(2, _hdr("`nums` is the list of numbers.")),
                (1, "`count = 0`: nothing counted yet. Made before the loop so it keeps its value across steps."),
                (3, "`for x in nums:` visits each value (we do not need positions). `if x % 2 == 0:` is True only for even numbers. `count += 1` records one more even number."),
                (1, "`return count` after the loop, once every number has been checked.")],
    ),
    "py-countdown": dict(
        restate="You get a number `n`. Build the list n, n - 1, ..., 1 and return it. For 5 that is [5, 4, 3, 2, 1]. For 0 it is an empty list.",
        brute="""One loop appending n numbers is already optimal: the answer itself has n items, so you cannot do less than O(n) work.

In code:

```python
class Solution:
    def countdown(self, n: int) -> List[int]:
        out = []
        i = n
        while i >= 1:
            out.append(i)
            i -= 1
        return out
```""",
        insight="`range` takes a third number, the step. A step of -1 counts down. Stop is still excluded, so to end at 1 you stop at 0: `range(n, 0, -1)`.",
        trace="""Example 1, n = 5. range(5, 0, -1) gives 5, 4, 3, 2, 1.

1. i = 5, out = [5]
2. i = 4, out = [5, 4]
3. i = 3, out = [5, 4, 3]
4. i = 2, out = [5, 4, 3, 2]
5. i = 1, out = [5, 4, 3, 2, 1]
6. next would be 0, which is the stop, so the loop ends. Return out.""",
        chunks=[(2, _hdr("`n` is where the countdown starts.")),
                (1, "`out = []` is the empty list we will fill."),
                (2, "`for i in range(n, 0, -1):` counts from n down to 1 (0 is the stop and is excluded). `out.append(i)` adds each number at the end, so they stay in countdown order."),
                (1, "`return out` hands back the finished list.")],
    ),
    "py-ends-of-list": dict(
        restate="You get a list with at least one item. Return a two-item list: the first item, then the last item. For [10, 20, 30] that is [10, 30].",
        brute="""No loop needed. Reading a position in a list is O(1), so this is already as fast as it gets.

In code:

```python
class Solution:
    def first_and_last(self, nums: List[int]) -> List[int]:
        first = nums[0]
        last = nums[len(nums) - 1]  # the last position is length minus 1
        return [first, last]
```""",
        insight="Index 0 is the first item and index -1 is the last item. Negative indexes count from the end, so you never have to compute `len(nums) - 1` yourself.",
        trace="""Example 1, nums = [10, 20, 30].

1. nums[0] is 10.
2. nums[-1] means index 3 - 1 = 2, which is 30.
3. Return [10, 30].""",
        chunks=[(2, _hdr("`nums` is the list.")),
                (1, "`return [nums[0], nums[-1]]` builds a brand new list from the two values. The constraints promise at least one item, so both indexes are safe; with one item they point at the same value.")],
    ),
    "py-reverse-text": dict(
        restate="You get a string. Return the same characters in backward order. \"data\" becomes \"atad\".",
        brute="""You could loop and put each character in front of a growing result, but that rebuilds the string every step (O(n^2) for long strings). The slice `s[::-1]` does it in one O(n) pass, which is the best possible since every character must be copied.

In code:

```python
class Solution:
    def reverse_text(self, s: str) -> str:
        out = ""
        for ch in s:
            out = ch + out
        return out
```""",
        insight="A slice has three parts, `[start:stop:step]`. Leaving out start and stop means the whole string; step -1 means walk backward.",
        trace="""Example 1, s = "data" (indexes 0 d, 1 a, 2 t, 3 a).

1. Step -1 starts at the last index, 3: "a".
2. Index 2: "t", result "at".
3. Index 1: "a", result "ata".
4. Index 0: "d", result "atad". Return it.""",
        chunks=[(2, _hdr("`s` is the text to reverse.")),
                (1, "`return s[::-1]` makes a new reversed string. Strings can't be changed in place, so we return the new one.")],
    ),
    "py-first-k-items": dict(
        restate="You get a list and a number k. Return the first k items. If the list is shorter than k, return the whole list. [4, 8, 15, 16] with k = 2 gives [4, 8].",
        brute="""A loop over `range(k)` reading `nums[i]` works only if you also guard against k being too big (or it crashes with IndexError). The slice does the same O(k) copy with no special case, so it is both simpler and as fast.

In code:

```python
class Solution:
    def first_k(self, nums: List[int], k: int) -> List[int]:
        out = []
        for i in range(min(k, len(nums))):
            out.append(nums[i])
        return out
```""",
        insight="`nums[:k]` means \"from the start up to index k, not including k\", which is exactly k items. Slices never raise IndexError: asking for more than exists just stops at the end.",
        trace="""Example 1, nums = [4, 8, 15, 16], k = 2.

1. Start at index 0: take 4.
2. Index 1: take 8.
3. Index 2 is the stop, so stop. Return [4, 8].""",
        chunks=[(2, _hdr("`nums` is the list and `k` how many items to keep.")),
                (1, "`return nums[:k]` slices the first k items. If k is bigger than the list, the slice simply ends at the end of the list.")],
    ),
    "py-word-count": dict(
        restate="You get a sentence that may have extra spaces between words or at the ends. Return how many words it has. \"the  quick fox \" has 3.",
        brute="""You could walk character by character and count where a word starts. That works and is O(n). `split()` does the same O(n) scan for you, so it is the cleaner choice, not a faster one.

In code:

```python
class Solution:
    def count_words(self, s: str) -> int:
        count, inside = 0, False
        for ch in s:
            if ch != " " and not inside:
                count += 1
            inside = ch != " "
        return count
```""",
        insight="`split()` with no argument splits on any run of whitespace and throws away empty pieces. Then the answer is just the length of that list.",
        trace="""Example 1, s = "the  quick fox ".

1. s.split() gives ["the", "quick", "fox"]. The double space and the trailing space create no empty pieces.
2. len of that list is 3. Return 3.""",
        chunks=[(2, _hdr("`s` is the sentence.")),
                (1, "`words = s.split()` turns the sentence into a list of words, ignoring extra spaces."),
                (1, "`return len(words)` counts the list items, which is the number of words.")],
    ),
    "py-tidy-text": dict(
        restate="You get some text. Remove spaces at the very start and end, and make every letter lowercase. Return the cleaned text. \"  Data Science \" becomes \"data science\".",
        brute="""There is nothing to optimize: each method makes one O(n) pass over the string. The only real trap is forgetting that strings can't change, so you must use the returned value.

In code:

```python
class Solution:
    def tidy(self, s: str) -> str:
        trimmed = s.strip()      # a new string with no spaces at the ends
        small = trimmed.lower()  # another new string, all lowercase
        return small
```""",
        insight="`strip()` removes outer whitespace, `lower()` lowercases, and both **return new strings**. You can chain them: `s.strip().lower()`.",
        trace="""Example 1, s = "  Data Science ".

1. s.strip() returns "Data Science" (outer spaces gone, the middle space stays).
2. .lower() on that returns "data science".
3. Return "data science".""",
        chunks=[(2, _hdr("`s` is the label to clean.")),
                (1, "`return s.strip().lower()` strips the ends, lowercases the result, and returns the final new string. Calling `s.lower()` alone on its own line would throw the new string away.")],
    ),
    "py-dash-join": dict(
        restate="You get a list of words. Glue them into one string with a dash between each neighbor. [\"2026\", \"01\", \"13\"] becomes \"2026-01-13\".",
        brute="""A loop that does `out += w + "-"` leaves an extra dash at the end and rebuilds the string each step. `join` puts separators only between items and builds the result once, in O(total length).

In code:

```python
class Solution:
    def join_with_dashes(self, words: List[str]) -> str:
        out = ""
        for i, w in enumerate(words):
            if i > 0:
                out += "-"
            out += w
        return out
```""",
        insight="`separator.join(list)` is called on the separator string. It never adds a separator before the first item or after the last.",
        trace="""Example 1, words = ["2026", "01", "13"].

1. Start with "2026".
2. Add "-" then "01": "2026-01".
3. Add "-" then "13": "2026-01-13". No more words, no trailing dash. Return it.""",
        chunks=[(2, _hdr("`words` is the list of strings.")),
                (1, "`return \"-\".join(words)` glues the words with a dash between neighbors. An empty list gives \"\".")],
    ),
    "py-keep-positives": dict(
        restate="You get a list of numbers. Return a new list with only the numbers bigger than 0, in the same order. [3, -1, 0, 5] gives [3, 5].",
        brute="""One pass with append is optimal: every number must be checked once, O(n).

In code:

```python
class Solution:
    def keep_positives(self, nums: List[int]) -> List[int]:
        out = []
        for x in nums:
            if x > 0:
                out.append(x)
        return out
```""",
        insight="The filter pattern: start an empty list, loop, `append` the items that pass the test. Zero is not positive, so the test is `x > 0`.",
        trace="""Example 1, nums = [3, -1, 0, 5].

| x | x > 0? | out |
| --- | --- | --- |
| 3 | yes | [3] |
| -1 | no | [3] |
| 0 | no | [3] |
| 5 | yes | [3, 5] |

Return [3, 5].""",
        chunks=[(2, _hdr("`nums` is the input list.")),
                (1, "`out = []` is a new list for the answer, so the input stays untouched."),
                (3, "`for x in nums:` visits values in order. `if x > 0:` keeps strictly positive values (zero fails). `out.append(x)` adds a kept value to the end."),
                (1, "`return out` after the loop.")],
    ),
    "py-remove-value": dict(
        restate="You get a list and a target value. Return a new list with every copy of the target removed, others in the same order. [2, 2, 3] without 2 is [3].",
        brute="""The tempting way is `nums.remove(x)` inside a loop over nums. It is buggy (removing shifts items so the loop skips the next one) and slow (each remove is O(n), so O(n^2) total). Building a new list is correct and O(n).

A slow version that is correct:

```python
class Solution:
    def without_value(self, nums: List[int], target: int) -> List[int]:
        out = list(nums)  # work on a copy
        while target in out:    # O(n) search
            out.remove(target)  # O(n) removal of the first match
        return out
```""",
        insight="Never change a list while looping over it. Instead, filter into a new list: keep everything that is **not** the target.",
        trace="""Example 1, nums = [2, 2, 3], target = 2.

| x | x != 2? | out |
| --- | --- | --- |
| 2 | no | [] |
| 2 | no | [] |
| 3 | yes | [3] |

Return [3]. Both 2s are gone, with no skipping.""",
        chunks=[(2, _hdr("`nums` is the list and `target` is the value to remove.")),
                (1, "`out = []`: a fresh list. We never modify nums, so the loop over it can't skip anything."),
                (3, "`for x in nums:` walks the original list. `if x != target:` keeps every other value. `out.append(x)` stores it in order."),
                (1, "`return out`: the list with no copies of target.")],
    ),
    "py-double-in-place": dict(
        restate="You get a list. Change that same list so every value is twice as big. Do not return anything; the judge looks at the list afterwards. [1, 2, 3] becomes [2, 4, 6].",
        brute="""Building a new doubled list is O(n) too, but it does not change the list the judge is looking at, so it fails. You must write into the original list, which is still one O(n) pass.

In code:

```python
class Solution:
    def double_all(self, nums: List[int]) -> None:
        doubled = []
        for x in nums:
            doubled.append(x * 2)
        nums[:] = doubled  # copy back into the original list, so the judge sees it
```""",
        insight="`for x in nums: x *= 2` only changes the name x, not the list. To change the list, loop over positions with `range(len(nums))` and assign `nums[i] = ...`.",
        trace="""Example 1, nums = [1, 2, 3].

1. i = 0: nums[0] = 1 * 2, list is [2, 2, 3].
2. i = 1: nums[1] = 2 * 2, list is [2, 4, 3].
3. i = 2: nums[2] = 3 * 2, list is [2, 4, 6].
4. The function ends with no return. The judge reads nums: [2, 4, 6].""",
        chunks=[(2, _hdr("`nums` is the list to change. `-> None` means you return nothing.")),
                (2, "`for i in range(len(nums)):` gives each position 0 to len - 1. `nums[i] *= 2` reads the value at i, doubles it, and stores it back at i, changing the list itself. There is no return line: the change to nums is the answer.")],
    ),
    "py-letter-tally": dict(
        restate="You get a string. Return a dict saying how many times each character appears. \"abca\" gives {'a': 2, 'b': 1, 'c': 1}.",
        brute="""For each distinct character you could call `s.count(ch)`, but each count scans the whole string: O(n * k) for k distinct characters. One loop that bumps a dict entry is O(n).

In code:

```python
class Solution:
    def letter_counts(self, s: str) -> Dict[str, int]:
        counts = {}
        for ch in s:
            if ch not in counts:
                counts[ch] = s.count(ch)  # scans the whole string again
        return counts
```""",
        insight="The counting pattern: `counts[ch] = counts.get(ch, 0) + 1`. `.get(ch, 0)` returns 0 for a key that is not there yet, which avoids KeyError.",
        trace="""Example 1, s = "abca".

| ch | counts.get(ch, 0) | counts after |
| --- | --- | --- |
| a | 0 | {a: 1} |
| b | 0 | {a: 1, b: 1} |
| c | 0 | {a: 1, b: 1, c: 1} |
| a | 1 | {a: 2, b: 1, c: 1} |

Return the dict.""",
        chunks=[(2, _hdr("`s` is the string to count.")),
                (1, "`counts = {}`: an empty dict. Keys will be characters and values their counts."),
                (2, "`for ch in s:` visits each character. `counts[ch] = counts.get(ch, 0) + 1` reads the count so far (0 if new), adds 1, and stores it back."),
                (1, "`return counts`: the finished dict.")],
    ),
    "py-price-lookup": dict(
        restate="You get product names, their prices (same positions), and a list of names someone asks about. Return the price for each asked name, or -1 if it is not sold. Asking for bagel, soup, tea from {tea: 3, bagel: 4} gives [4, -1, 3].",
        brute="""For each query, search the names list: `names.index(q)`. Each search is O(n), so q queries cost O(n * q). With 500 of each that is 250,000 steps; at real sizes like 10^5 each it would be 10^10, far too slow.

In code:

```python
class Solution:
    def prices_for(self, names: List[str], prices: List[int], queries: List[str]) -> List[int]:
        out = []
        for q in queries:
            price = -1  # the answer if the name is never found
            for i in range(len(names)):
                if names[i] == q:
                    price = prices[i]
                    break
            out.append(price)
        return out
```""",
        insight="When you look things up many times, build a dict once (O(n)), then each lookup is O(1). Total O(n + q). Use `.get(q, -1)` so a missing name gives -1 instead of KeyError.",
        trace="""Example 1.

1. Build menu: i = 0 adds tea: 3, i = 1 adds bagel: 4.
2. Query bagel: menu.get gives 4. out = [4].
3. Query soup: not in menu, .get gives -1. out = [4, -1].
4. Query tea: 3. out = [4, -1, 3]. Return it.""",
        chunks=[(2, _hdr("Three lists come in: `names`, `prices` (lined up with names), and `queries`.")),
                (3, "`menu = {}` starts the lookup table. The loop over `range(len(names))` uses position i to connect `names[i]` with `prices[i]` and stores `menu[name] = price`."),
                (3, "`out = []` collects answers. For each query `q`, `menu.get(q, -1)` returns the price, or -1 when the name is missing (no crash)."),
                (1, "`return out`: one price per query, in query order.")],
    ),
    "py-group-by-first-letter": dict(
        restate="You get a list of words. Put words with the same first letter into the same list, and return a dict from letter to that list. Keep input order inside each list. [ana, ben, abe] gives {a: [ana, abe], b: [ben]}.",
        brute="""For each distinct letter you could scan all words again to collect matches: O(n * k). One pass that drops each word into its group is O(n).

In code:

```python
class Solution:
    def group_by_initial(self, words: List[str]) -> Dict[str, List[str]]:
        groups = {}
        for w in words:
            letter = w[0]
            if letter not in groups:
                # scan every word again to collect this letter's group
                groups[letter] = [other for other in words if other[0] == letter]
        return groups
```""",
        insight="The grouping pattern: the first time you see a key, give it an empty list; then always append. Without creating the list first, `groups[key].append` raises KeyError.",
        trace="""Example 1, words = ["ana", "ben", "abe"].

| w | key | new key? | groups after |
| --- | --- | --- | --- |
| ana | a | yes | {a: [ana]} |
| ben | b | yes | {a: [ana], b: [ben]} |
| abe | a | no | {a: [ana, abe], b: [ben]} |""",
        chunks=[(2, _hdr("`words` is the list of words.")),
                (1, "`groups = {}` maps a letter to its list of words."),
                (2, "`for w in words:` goes in input order so groups keep that order. `key = w[0]` is the first letter (words are never empty, so w[0] is safe)."),
                (3, "`if key not in groups: groups[key] = []` creates the list the first time a letter appears. `groups[key].append(w)` then adds the word to its group."),
                (1, "`return groups`: the dict of groups.")],
    ),
    "py-distinct-count": dict(
        restate="You get a list of numbers. Return how many different values there are. [4, 4, 2, 4] has two different values, 2 and 4.",
        brute="""For each value, check if you have seen it in a list of seen values: `x not in seen_list` is O(n), so the whole thing is O(n^2). A set does the membership check in O(1), making it O(n).

In code:

```python
class Solution:
    def count_distinct(self, nums: List[int]) -> int:
        seen = []
        for x in nums:
            if x not in seen:
                seen.append(x)
        return len(seen)
```""",
        insight="A set keeps only one copy of each value. `len(set(nums))` is the number of distinct values.",
        trace="""Example 1, nums = [4, 4, 2, 4].

1. set(nums) adds 4, then 4 again (ignored), then 2, then 4 (ignored): {2, 4}.
2. len is 2. Return 2.""",
        chunks=[(2, _hdr("`nums` is the list.")),
                (1, "`return len(set(nums))`: `set(nums)` drops duplicates, `len` counts what is left. An empty list gives 0.")],
    ),
    "py-has-repeat": dict(
        restate="You get a list. Return True if any value shows up twice or more, otherwise False. [1, 2, 1] is True.",
        brute="""Compare every pair with two nested loops: O(n^2). For 1000 numbers that is about 500,000 comparisons, and for 10^5 it would be 5 billion.

In code:

```python
class Solution:
    def has_repeat(self, nums: List[int]) -> bool:
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] == nums[j]:
                    return True
        return False
```""",
        insight="Remember what you have seen in a set. For each value ask \"is it already in the set?\" (O(1)). Check first, then add. Total O(n).",
        trace="""Example 1, nums = [1, 2, 1].

| x | x in seen? | seen after |
| --- | --- | --- |
| 1 | no | {1} |
| 2 | no | {1, 2} |
| 1 | yes | return True |""",
        chunks=[(2, _hdr("`nums` is the list. `-> bool` means return True or False.")),
                (1, "`seen = set()` holds values met so far. Note `{}` would be an empty dict, not a set."),
                (4, "`for x in nums:` checks each value once. `if x in seen: return True` stops as soon as a repeat is found. `seen.add(x)` remembers x for later items; it comes after the check so x is not compared with itself."),
                (1, "`return False` after the loop: every value was new.")],
    ),
    "py-shared-values": dict(
        restate="You get two lists. Return the values that appear in both, each once, sorted smallest first. [1, 2, 2, 3] and [2, 3, 4] share [2, 3].",
        brute="""For each x in a, check `x in b` on the list: O(len(a) * len(b)). With 1000 each that is a million checks. Sets make each check O(1), and set intersection does it all at once in O(n).

In code:

```python
class Solution:
    def shared_values(self, a: List[int], b: List[int]) -> List[int]:
        out = []
        for x in a:
            if x in b and x not in out:
                out.append(x)
        out.sort()
        return out
```""",
        insight="Set operations: `set(a) & set(b)` keeps values in both. Sets have no order, so finish with `sorted(...)`, which returns a list.",
        trace="""Example 1.

1. set(a) = {1, 2, 3}, set(b) = {2, 3, 4}.
2. Intersection & gives {2, 3}.
3. sorted gives [2, 3]. Return it.""",
        chunks=[(2, _hdr("`a` and `b` are the two lists.")),
                (1, "`return sorted(set(a) & set(b))`: convert both to sets (duplicates vanish), keep the common values with `&`, and sort them into a list.")],
    ),
    "py-min-and-max": dict(
        restate="You get a non-empty list. Return the smallest and the largest value together, as a pair. [3, 9, 1] gives (1, 9).",
        brute="""Calling `min(nums)` and `max(nums)` is two O(n) passes, which is perfectly fine. Doing both in one loop is the same O(n), and it practices multiple assignment and returning a tuple.

In code:

```python
class Solution:
    def min_max(self, nums: List[int]) -> Tuple[int, int]:
        return (min(nums), max(nums))
```""",
        insight="Track two values in one loop. Start both at `nums[0]` (a real value), never at 0, or an all-negative list would give a wrong max.",
        trace="""Example 1, nums = [3, 9, 1].

| x | lo | hi |
| --- | --- | --- |
| start | 3 | 3 |
| 3 | 3 | 3 |
| 9 | 3 | 9 |
| 1 | 1 | 9 |

Return (1, 9), shown as [1, 9].""",
        chunks=[(2, _hdr("`nums` is the list. `Tuple[int, int]` means return two numbers together.")),
                (1, "`lo, hi = nums[0], nums[0]` sets both names in one line, starting from a real value in the list."),
                (5, "`for x in nums:` checks every value. `if x < lo: lo = x` updates the smallest. `if x > hi: hi = x` updates the largest. They are two separate ifs because one value could update either."),
                (1, "`return lo, hi` returns both as a tuple.")],
    ),
    "py-closest-point": dict(
        restate="You get a list of [x, y] points. Return the point nearest to (0, 0). On a tie, the earlier point wins. Among [3, 4], [1, 1], [-2, 0], the closest is [1, 1].",
        brute="""One pass computing each distance is already optimal, O(n). Sorting all points by distance would work too but costs O(n log n) for no reason.

In code:

```python
class Solution:
    def closest_to_origin(self, points: List[List[int]]) -> List[int]:
        by_distance = sorted(points, key=lambda p: p[0] ** 2 + p[1] ** 2)
        return by_distance[0]
```""",
        insight="Unpack each point as `for x, y in points`. Compare squared distances `x * x + y * y` (same order as real distances, no square root needed). Replace the best only when strictly smaller, so ties keep the earlier point.",
        trace="""Example 1, points = [[3, 4], [1, 1], [-2, 0]].

| point | d = x*x + y*y | best | best_d |
| --- | --- | --- | --- |
| start | - | [3, 4] | 25 |
| [3, 4] | 25 | [3, 4] | 25 |
| [1, 1] | 2 | [1, 1] | 2 |
| [-2, 0] | 4 | [1, 1] | 2 |

Return [1, 1].""",
        chunks=[(2, _hdr("`points` is a list of [x, y] pairs.")),
                (2, "`best = points[0]` assumes the first point is closest. `best_d` is its squared distance, computed from its two parts."),
                (4, "`for x, y in points:` unpacks each pair. `d = x * x + y * y` is this point's squared distance. `if d < best_d:` strictly smaller only (ties keep the earlier one), then update both best and best_d in one line."),
                (1, "`return best`.")],
    ),
    "py-first-negative-index": dict(
        restate="You get a list. Return the position of the first negative number, or -1 if there is none. In [5, -2, 7, -1] the first negative is at position 1.",
        brute="""A single scan that stops at the first negative is optimal, O(n). Building a list of all negative positions first would also work but does extra work.

In code:

```python
class Solution:
    def first_negative(self, nums: List[int]) -> int:
        negatives = []
        for i in range(len(nums)):
            if nums[i] < 0:
                negatives.append(i)
        if negatives:
            return negatives[0]
        return -1
```""",
        insight="`enumerate` gives (index, value) pairs. Return the index the moment the value is negative; put `return -1` after the loop.",
        trace="""Example 1, nums = [5, -2, 7, -1].

1. i = 0, x = 5: not negative.
2. i = 1, x = -2: negative, return 1. The loop stops; 7 and -1 are never looked at.""",
        chunks=[(2, _hdr("`nums` is the list.")),
                (3, "`for i, x in enumerate(nums):` gives each position i with its value x. `if x < 0: return i` hands back the position of the first negative and ends the function right there."),
                (1, "`return -1` after the loop: no negative was found.")],
    ),
    "py-add-lists": dict(
        restate="You get two lists of the same length. Return a list where each item is the sum of the items at the same position. [1, 2, 3] and [10, 20, 30] give [11, 22, 33].",
        brute="""A loop over `range(len(a))` reading `a[i] + b[i]` is fine and also O(n). `zip` is the same speed but cleaner and avoids index typos.

In code:

```python
class Solution:
    def add_lists(self, a: List[int], b: List[int]) -> List[int]:
        out = []
        for i in range(len(a)):
            out.append(a[i] + b[i])
        return out
```""",
        insight="`zip(a, b)` walks both lists side by side, giving pairs (a[0], b[0]), (a[1], b[1]), ... Unpack each pair and add.",
        trace="""Example 1.

1. Pair (1, 10): append 11.
2. Pair (2, 20): append 22.
3. Pair (3, 30): append 33. Return [11, 22, 33].""",
        chunks=[(2, _hdr("`a` and `b` are the two lists.")),
                (1, "`out = []` collects the sums."),
                (2, "`for x, y in zip(a, b):` gets matching items together. `out.append(x + y)` stores their sum. (Note `a + b` would join the lists end to end, which is not what we want.)"),
                (1, "`return out`.")],
    ),
    "py-top-scorer": dict(
        restate="You get names and scores lined up by position. Return the name with the highest score; on a tie, the earliest. With ana 70, ben 95, cy 95 the answer is ben.",
        brute="""`names[scores.index(max(scores))]` is two O(n) passes and also correct (index finds the first max). One zip loop is the same O(n) and shows the tie rule clearly.

In code:

```python
class Solution:
    def top_scorer(self, names: List[str], scores: List[int]) -> str:
        return names[scores.index(max(scores))]
```""",
        insight="Walk both lists together with `zip` and keep a best-so-far. Use strictly greater `>` so an equal score later does not replace the earlier leader.",
        trace="""Example 1.

| name, score | score > best_score? | leader |
| --- | --- | --- |
| start | - | ana (70) |
| ana, 70 | no | ana (70) |
| ben, 95 | yes | ben (95) |
| cy, 95 | no (equal) | ben (95) |

Return "ben".""",
        chunks=[(2, _hdr("`names` and `scores` are parallel lists: scores[i] belongs to names[i].")),
                (1, "`best_name, best_score = names[0], scores[0]` makes the first player the starting leader."),
                (3, "`for name, score in zip(names, scores):` pairs each name with its score. `if score > best_score:` only a strictly higher score takes the lead, so ties stay with the earlier player. Then update both leader values together."),
                (1, "`return best_name`: the name, not the score.")],
    ),
    "py-sort-by-length": dict(
        restate="You get a list of words. Return them ordered from shortest to longest. Words of the same length keep the order they had. [kiwi, fig, plum, banana] becomes [fig, kiwi, plum, banana].",
        brute="""You could write your own sort, but Python's built-in sort is O(n log n) and stable, which is the best a comparison sort can do. Use it.

In code:

```python
class Solution:
    def by_length(self, words: List[str]) -> List[str]:
        out = list(words)
        # bubble sort: swap neighbors that are in the wrong order, over and over
        for i in range(len(out)):
            for j in range(len(out) - 1 - i):
                if len(out[j]) > len(out[j + 1]):  # ">" and not ">=", so ties keep their order
                    out[j], out[j + 1] = out[j + 1], out[j]
        return out
```""",
        insight="`sorted(words, key=len)` compares words by their length. Python's sort is **stable**: equal keys keep their original order, which is exactly the tie rule.",
        trace="""Example 1. Keys (lengths): kiwi 4, fig 3, plum 4, banana 6.

1. Smallest key 3: fig.
2. Key 4: kiwi and plum, in their original order (kiwi came first).
3. Key 6: banana.
Result [fig, kiwi, plum, banana].""",
        chunks=[(2, _hdr("`words` is the list to sort.")),
                (1, "`return sorted(words, key=len)`: `sorted` returns a new list (unlike `.sort()`, which returns None). `key=len` means compare by length.")],
    ),
    "py-sort-pairs-by-second": dict(
        restate="You get a list of pairs [a, b]. Sort them by b from small to large; if b ties, smaller a first. [[1, 3], [2, 1], [0, 3]] becomes [[2, 1], [0, 3], [1, 3]].",
        brute="""Writing your own bubble sort is O(n^2). The built-in sort with a key is O(n log n).

In code:

```python
class Solution:
    def sort_by_second(self, pairs: List[List[int]]) -> List[List[int]]:
        out = list(pairs)
        # bubble sort: swap neighbors that are in the wrong order, over and over
        for i in range(len(out)):
            for j in range(len(out) - 1 - i):
                left, right = out[j], out[j + 1]
                if (left[1], left[0]) > (right[1], right[0]):
                    out[j], out[j + 1] = right, left
        return out
```""",
        insight="A tuple key sorts by several rules at once: `key=lambda p: (p[1], p[0])` compares b first and only looks at a when b ties.",
        trace="""Example 1. Keys: [1, 3] -> (3, 1), [2, 1] -> (1, 2), [0, 3] -> (3, 0).

1. Smallest key (1, 2): [2, 1].
2. Next (3, 0): [0, 3].
3. Then (3, 1): [1, 3].
Result [[2, 1], [0, 3], [1, 3]].""",
        chunks=[(2, _hdr("`pairs` is a list of two-number lists.")),
                (1, "`return sorted(pairs, key=lambda p: (p[1], p[0]))`: the lambda turns each pair into the tuple (b, a). Tuples compare item by item, so b decides and a breaks ties.")],
    ),
    "py-rank-players": dict(
        restate="You get player names and their scores. Return the names from highest score to lowest; equal scores go in alphabetical order. cy 80, ana 95, ben 95 gives [ana, ben, cy].",
        brute="""`reverse=True` looks tempting but also reverses the name tie-break (ben before ana). The fix is not a slower method, it is a better key. Sorting is O(n log n) either way.

In code:

```python
class Solution:
    def rank(self, names: List[str], scores: List[int]) -> List[str]:
        order = list(range(len(names)))  # positions 0, 1, 2, ...
        order.sort(key=lambda i: names[i])                 # first sort by the tie-break: name
        order.sort(key=lambda i: scores[i], reverse=True)  # then by score; ties keep the name order
        return [names[i] for i in order]
```""",
        insight="Negate the number in a tuple key: `(-score, name)`. Bigger scores become smaller keys, so they come first, and names still sort A to Z on ties.",
        trace="""Example 1. rows = [(cy, 80), (ana, 95), (ben, 95)]. Keys: (-80, cy), (-95, ana), (-95, ben).

1. Smallest key (-95, ana).
2. Then (-95, ben).
3. Then (-80, cy).
Names: [ana, ben, cy].""",
        chunks=[(2, _hdr("`names` and `scores` are parallel lists.")),
                (1, "`rows = list(zip(names, scores))` pairs each name with its score so they move together during the sort."),
                (1, "`rows.sort(key=lambda r: (-r[1], r[0]))` sorts in place: high score first (negated), then name. It returns None, so we do not assign its result."),
                (1, "`return [name for name, score in rows]` keeps only the names, in sorted order.")],
    ),
    "py-odd-squares": dict(
        restate="You get a list of numbers. Return the squares of only the odd ones, in order. [1, 2, 3, 4] gives [1, 9].",
        brute="""A loop with `if` and `append` is the same O(n) work. The comprehension is just a shorter way to write that loop.

In code:

```python
class Solution:
    def odd_squares(self, nums: List[int]) -> List[int]:
        out = []
        for x in nums:
            if x % 2 == 1:
                out.append(x ** 2)
        return out
```""",
        insight="Comprehension shape: `[expression for x in nums if condition]`. Here the expression is `x * x` and the condition is `x % 2 != 0`.",
        trace="""Example 1, nums = [1, 2, 3, 4].

1. x = 1: odd, add 1.
2. x = 2: even, skip.
3. x = 3: odd, add 9.
4. x = 4: even, skip. Result [1, 9].""",
        chunks=[(2, _hdr("`nums` is the input list.")),
                (1, "`return [x * x for x in nums if x % 2 != 0]`: for each x in nums, if x is odd, put x * x in the new list. In Python -3 % 2 is 1, so negative odds work.")],
    ),
    "py-length-map": dict(
        restate="You get a list of words. Return a dict from each word to its number of characters. [ana, bo] gives {ana: 3, bo: 2}.",
        brute="""A loop doing `d[w] = len(w)` is the same O(total length). The dict comprehension is the one-line version.

In code:

```python
class Solution:
    def length_map(self, words: List[str]) -> Dict[str, int]:
        d = {}
        for w in words:
            d[w] = len(w)
        return d
```""",
        insight="Dict comprehension: `{key: value for x in items}`. A repeated word just sets the same key again.",
        trace="""Example 1, words = ["ana", "bo"].

1. w = "ana": entry ana -> 3.
2. w = "bo": entry bo -> 2. Result {ana: 3, bo: 2}.""",
        chunks=[(2, _hdr("`words` is the list of words.")),
                (1, "`return {w: len(w) for w in words}`: build the dict in one line, one entry per word.")],
    ),
    "py-flatten-grid": dict(
        restate="You get a list of rows (each row is a list). Return one flat list of all values, row by row, left to right. [[1, 2], [3]] gives [1, 2, 3].",
        brute="""Two nested loops with append, or `out.extend(row)` per row, are the same O(total cells). Every value must be copied once, so you can't beat that.

In code:

```python
class Solution:
    def flatten(self, grid: List[List[int]]) -> List[int]:
        out = []
        for row in grid:
            out.extend(row)
        return out
```""",
        insight="In a nested comprehension, write the loops in the same order as normal nested loops, outer first: `[x for row in grid for x in row]`.",
        trace="""Example 1, grid = [[1, 2], [3]].

1. row = [1, 2]: x = 1, then x = 2.
2. row = [3]: x = 3.
Result [1, 2, 3].""",
        chunks=[(2, _hdr("`grid` is a list of lists.")),
                (1, "`return [x for row in grid for x in row]`: outer loop over rows, inner loop over each row's values, each value goes into the result as is.")],
    ),
    "py-return-not-print": dict(
        restate="You get an age. Return True if it is 18 or more, otherwise False. 20 gives True, 17 gives False.",
        brute="""An `if age >= 18: return True else: return False` works, it is just longer. Either way it is O(1). The real lesson is return vs print.

In code:

```python
class Solution:
    def can_vote(self, age: int) -> bool:
        if age >= 18:
            return True
        else:
            return False
```""",
        insight="A comparison like `age >= 18` already is True or False, so return it directly. The judge only sees **returned** values; a print gives back None.",
        trace="""Example 1, age = 20.

1. 20 >= 18 is True.
2. Return True.""",
        chunks=[(2, _hdr("`age` is a whole number. `-> bool` means return True or False.")),
                (1, "`return age >= 18`: the comparison produces the bool, and return hands it to the judge. `>=` makes exactly 18 count.")],
    ),
    "py-helper-digit-sums": dict(
        restate="You get a list of non-negative numbers. Replace each with the sum of its digits. 407 becomes 4 + 0 + 7 = 11. Write a helper for one number and use it for each.",
        brute="""Converting each number to a string and summing `int(d)` for each digit also works and is the same speed. The point is splitting the work into a helper that returns its result.

In code:

```python
class Solution:
    def digit_sums(self, nums: List[int]) -> List[int]:
        out = []
        for x in nums:
            total = 0
            for d in str(x):  # "407" gives "4", "0", "7"
                total += int(d)
            out.append(total)
        return out
```""",
        insight="A helper method solves the small problem (one number) and **returns** the result. The main method calls it with `self.digit_sum(x)` for every x. Digits come from `n % 10` (last digit) and `n //= 10` (drop it).",
        trace="""Example 1, nums = [407, 12, 5]. Inside digit_sum(407):

| n | n % 10 | total |
| --- | --- | --- |
| 407 | 7 | 7 |
| 40 | 0 | 7 |
| 4 | 4 | 11 |
| 0 | loop ends | 11 |

Same for 12 gives 3 and 5 gives 5. Result [11, 3, 5].""",
        chunks=[(2, "The helper's header. It is a method of the class, so it also takes `self`. It takes one number `n` and returns an int."),
                (5, "`total = 0` is the running digit sum. `while n > 0:` repeats while digits remain (n = 0 skips the loop and returns 0, which is right). `total += n % 10` adds the last digit. `n //= 10` removes that digit with integer division. `return total` hands the result back, so the caller can use it."),
                (3, "After a blank line, the main method. `[self.digit_sum(x) for x in nums]` calls the helper on each number. `self.` is how one method calls another inside the same class.")],
    ),
    "py-early-exit": dict(
        restate="You get a list of words and a number k. Return the first word with more than k letters, or \"\" if there is none. With k = 3 in [hi, data, science], the answer is data.",
        brute="""Building a list of every long word and taking the first also works but keeps scanning after the answer is known. An early return stops right away; worst case is still O(n).

In code:

```python
class Solution:
    def first_long_word(self, words: List[str], k: int) -> str:
        longs = []
        for w in words:
            if len(w) > k:
                longs.append(w)  # keeps going even after the first match
        if longs:
            return longs[0]
        return ""
```""",
        insight="`return` inside a loop ends the whole function immediately. The \"not found\" answer goes **after** the loop, never in an `else` inside it.",
        trace="""Example 1, k = 3.

1. "hi": length 2, not > 3.
2. "data": length 4 > 3, return "data". "science" is never checked.""",
        chunks=[(2, _hdr("`words` is the list and `k` the length to beat.")),
                (3, "`for w in words:` checks in order so the first match wins. `if len(w) > k: return w` returns as soon as a word is strictly longer than k."),
                (1, "`return \"\"` after the loop: we checked every word and none qualified.")],
    ),
    "py-tally-class": dict(
        restate="Write a small class. Each object starts empty, `add(x)` records a number, `total()` returns the sum so far, and `how_many()` returns how many numbers were added. Add 5 and 3, then total is 8 and how_many is 2.",
        brute="""You could store every number in a list and compute `sum(self.items)` each time total() is called, which is O(n) per call. Keeping a running sum makes every call O(1).

In code:

```python
class Tally:
    def __init__(self):
        self.items = []  # every number ever added

    def add(self, x: int) -> None:
        self.items.append(x)

    def total(self) -> int:
        return sum(self.items)  # adds everything up again on each call

    def how_many(self) -> int:
        return len(self.items)
```""",
        insight="Anything that must survive between method calls lives on `self`. Set it up in `__init__`, update it in `add`, read it in the getters.",
        trace="""Example 1: Tally(), add(5), add(3), total(), how_many().

| call | sum_so_far | count | returns |
| --- | --- | --- | --- |
| Tally() | 0 | 0 | None |
| add(5) | 5 | 1 | None |
| add(3) | 8 | 2 | None |
| total() | 8 | 2 | 8 |
| how_many() | 8 | 2 | 2 |""",
        chunks=[(5, "`class Tally:` starts the class. `__init__` runs once when you write `Tally()`. `self.sum_so_far = 0` and `self.count = 0` store the starting state on the object so later calls can see it. (A plain `sum_so_far = 0` would be a local that disappears.)"),
                (4, "`add` updates both stored values: add x to the sum and 1 to the count. It has no return, so it returns None, which matches the expected output."),
                (3, "`total` just reads the stored sum. Because we kept it up to date, this is O(1)."),
                (2, "`how_many` reads the counter. Its name differs from the attribute `count`; using the same name for both would make the number hide the method.")],
    ),
    "py-linked-list-sum": dict(
        restate="You get the first node of a linked list (a chain of nodes, each with a value and a link to the next). Add up all the values. 3 -> 1 -> 4 sums to 8. An empty list (head is None) sums to 0.",
        brute="""Visiting each node once is the only way to see every value, so one walk is optimal: O(n) time, O(1) space. (A recursive version also works but uses O(n) call stack.)

In code:

```python
class Solution:
    def sum_list(self, head: Optional[ListNode]) -> int:
        if head is None:
            return 0
        return head.val + self.sum_list(head.next)
```""",
        insight="Walk a linked list with a pointer: `cur = head`, then `while cur is not None:` use `cur.val` and step with `cur = cur.next`.",
        trace="""Example 1, head = 3 -> 1 -> 4.

| cur | total after |
| --- | --- |
| node 3 | 3 |
| node 1 | 4 |
| node 4 | 8 |
| None | loop ends |

Return 8.""",
        chunks=[(2, _hdr("`head` is the first node, or None for an empty list.")),
                (2, "`total = 0` is the running sum. `cur = head` is our moving pointer, so head itself stays pointing at the start."),
                (3, "`while cur is not None:` stops after the last node (its next is None). `total += cur.val` adds this node's value. `cur = cur.next` steps forward; without it the loop never ends."),
                (1, "`return total`.")],
    ),
    "py-build-linked-list": dict(
        restate="You get a normal Python list. Build a linked list with the same values in the same order and return its first node. [7, 8, 9] becomes 7 -> 8 -> 9. An empty list returns None.",
        brute="""You could build from the back with `head = ListNode(v, head)` over the reversed list, also O(n). The dummy plus tail method builds front to back and is the template you will reuse in linked list problems.

In code:

```python
class Solution:
    def build(self, values: List[int]) -> Optional[ListNode]:
        head = None
        for v in reversed(values):
            head = ListNode(v, head)
        return head
```""",
        insight="A **dummy** node is a fake first node, so attaching the first real node is not a special case. A `tail` pointer always sits on the last node; attach after it, then move it forward. The answer is `dummy.next`.",
        trace="""Example 1, values = [7, 8, 9].

1. dummy(0), tail = dummy.
2. v = 7: dummy -> 7, tail moves to 7.
3. v = 8: dummy -> 7 -> 8, tail moves to 8.
4. v = 9: dummy -> 7 -> 8 -> 9, tail moves to 9.
5. Return dummy.next, which is 7 -> 8 -> 9.""",
        chunks=[(2, _hdr("`values` is a plain list. `Optional[ListNode]` means return a node or None.")),
                (2, "`dummy = ListNode(0)` is a placeholder before the real list. `tail = dummy` means \"the last node so far\" is the dummy."),
                (3, "`for v in values:` makes one node per value. `tail.next = ListNode(v)` creates the node and hangs it after the current last node. `tail = tail.next` moves tail onto the new node so the next one attaches after it."),
                (1, "`return dummy.next` skips the placeholder. For an empty input it is still None, which is correct.")],
    ),
    "py-tree-family-sum": dict(
        restate="You get the root of a binary tree (each node has a value and up to two children, left and right). Return the root's value plus its direct children's values; deeper nodes do not count. Root 1 with children 2 and 3 gives 6.",
        brute="""No loop or recursion is needed: we only look at up to three nodes, so it is O(1). The only work is checking for missing children.

In code:

```python
class Solution:
    def family_sum(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        total = root.val
        if root.left is not None:
            total += root.left.val
        if root.right is not None:
            total += root.right.val
        return total
```""",
        insight="A missing child is `None`, and reading `.val` on None crashes with AttributeError. So check `root is None` first, then check each child before reading it.",
        trace="""Example 1, root = [1, 2, 3, 10] (root 1, left 2, right 3, and 10 under 2).

1. root is not None, total = 1.
2. root.left is node 2: total = 3.
3. root.right is node 3: total = 6.
4. Return 6. Node 10 is a grandchild and is never touched.""",
        chunks=[(2, _hdr("`root` is the top node of the tree, or None for an empty tree.")),
                (2, "`if root is None: return 0`: an empty tree has nothing to add, and checking first prevents reading `.val` on None."),
                (1, "`total = root.val` always counts the root."),
                (4, "Two separate ifs: add `root.left.val` only if the left child exists, and `root.right.val` only if the right child exists. A node can have either, both, or neither."),
                (1, "`return total`.")],
    ),
    "py-leftmost-value": dict(
        restate="You get the root of a non-empty tree. Starting at the root, keep moving to the left child until there is none. Return that node's value. Root 8 -> left 3 -> left 1 gives 1.",
        brute="""The walk is already optimal: it visits one node per level, O(h) for a tree of height h. Searching the whole tree would be O(n) for nothing.

In code:

```python
class Solution:
    def leftmost(self, root: Optional[TreeNode]) -> int:
        if root.left is None:
            return root.val
        return self.leftmost(root.left)
```""",
        insight="Same pointer walk as a linked list, but along `.left`. Loop on `cur.left is not None` (not `cur is not None`) so you stop **on** the last node rather than stepping into None.",
        trace="""Example 1, root = [8, 3, 10, 1].

| cur | cur.left | move? |
| --- | --- | --- |
| 8 | 3 | yes |
| 3 | 1 | yes |
| 1 | None | stop |

Return 1.""",
        chunks=[(2, _hdr("`root` is the top node; it is never None here.")),
                (1, "`cur = root` is our moving pointer."),
                (2, "`while cur.left is not None:` keeps going while there is a left child. `cur = cur.left` moves down one level."),
                (1, "`return cur.val`: the node that has no left child.")],
    ),
    "py-io-passing-positions": dict(
        restate="You get scores and a cutoff. Return the **positions** (indexes) of scores that are at least the cutoff. Scores [55, 90, 40, 70] with cutoff 60 give positions [1, 3].",
        brute="""One pass with enumerate is optimal, O(n). The trap is not speed but output format: returning scores instead of positions.

In code:

```python
class Solution:
    def passing_positions(self, scores: List[int], cutoff: int) -> List[int]:
        out = []
        for i in range(len(scores)):
            if scores[i] >= cutoff:
                out.append(i)  # the position, not the score
        return out
```""",
        insight="Read the Output line: [1, 3] are indexes, not scores. You need both the position and the value, which is exactly what `enumerate` gives.",
        trace="""Example 1, cutoff = 60.

| i | s | s >= 60? | out |
| --- | --- | --- | --- |
| 0 | 55 | no | [] |
| 1 | 90 | yes | [1] |
| 2 | 40 | no | [1] |
| 3 | 70 | yes | [1, 3] |""",
        chunks=[(2, _hdr("`scores` and `cutoff` are exactly the names in the Input line.")),
                (1, "`out = []` collects positions."),
                (3, "`for i, s in enumerate(scores):` gives each position with its score. `if s >= cutoff:` includes scores equal to the cutoff. `out.append(i)` stores the position, not the score."),
                (1, "`return out`: positions come out in increasing order because we scanned left to right.")],
    ),
    "py-io-zero-negatives": dict(
        restate="You get a list. Change that same list so every negative number becomes 0. Return nothing; the judge reads the list afterwards. [3, -1, 2] becomes [3, 0, 2].",
        brute="""Building a new list like `[max(x, 0) for x in nums]` is O(n) but leaves the judge's list unchanged unless you write it back. Writing into each position is the same O(n) and changes the real list.

In code:

```python
class Solution:
    def zero_negatives(self, nums: List[int]) -> None:
        fixed = []
        for x in nums:
            fixed.append(max(x, 0))
        nums[:] = fixed  # write it back into the original list
```""",
        insight="`-> None` plus \"in place\" means: the Output shown is what the input list must look like after your function runs. Loop over positions and assign `nums[i] = 0`.",
        trace="""Example 1, nums = [3, -1, 2].

1. i = 0: 3 is not negative.
2. i = 1: -1 is negative, nums becomes [3, 0, 2].
3. i = 2: 2 is not negative.
The judge reads nums: [3, 0, 2].""",
        chunks=[(2, _hdr("`nums` is the list to change; `-> None` means return nothing.")),
                (3, "`for i in range(len(nums)):` loops over positions so we can write back. `if nums[i] < 0:` only negatives change. `nums[i] = 0` overwrites in place, which is what the judge sees.")],
    ),
    "py-io-letter-and-digit": dict(
        restate="You get a string. Return True if it has at least one letter and at least one digit, otherwise False. \"neu2026\" gives True. \"12345\" gives False (no letter).",
        brute="""Two separate scans, one for a letter and one for a digit, are fine (two O(n) passes). One scan with two flags does both at once, still O(n).

In code:

```python
class Solution:
    def has_letter_and_digit(self, s: str) -> bool:
        has_letter = False
        for c in s:
            if c.isalpha():
                has_letter = True
        has_digit = False
        for c in s:  # a second scan
            if c.isdigit():
                has_digit = True
        return has_letter and has_digit
```""",
        insight="\"Output: true\" in a problem means return the Python bool `True` (not the string \"true\"). Two boolean flags that flip to True when you see a letter or a digit, combined with `and`.",
        trace="""Example 1, s = "neu2026".

1. n, e, u: letters, has_letter becomes True.
2. 2, 0, 2, 6: digits, has_digit becomes True.
3. Return True and True, which is True.""",
        chunks=[(2, _hdr("`s` is the string. `-> bool` means return True or False.")),
                (2, "Two flags start False: we have seen neither a letter nor a digit yet."),
                (5, "`for ch in s:` checks each character. `ch.isalpha()` is True for letters, so set has_letter. `elif ch.isdigit()` sets has_digit. Other characters (spaces, punctuation) set neither."),
                (1, "`return has_letter and has_digit`: True only if both flags are True. It is a real bool, as `-> bool` asks.")],
    ),
}


def _mcq(q, options, answer, explain):
    return dict(kind="mcq", q=q, options=options, answer=answer, explain=explain)


def _fill(q, code, blanks, explain):
    return dict(kind="fill", q=q, code=code, blanks=blanks, explain=explain)


GUIDED = {
    "py-ends-of-list": [
        _mcq("Which index always means the **last** item?", ["`len(nums)`", "`-1`", "`0`", "`len(nums) + 1`"], 1,
             "`-1` counts from the end. `len(nums)` is one past the last index and raises IndexError."),
        _fill("Fill in the two indexes.", "return [nums[___], nums[___]]", ["0", "-1"], "First is index 0, last is index -1.")],
    "py-reverse-text": [
        _mcq("Which slice reverses a string?", ["`s[:-1]`", "`s[::-1]`", "`s[-1]`", "`s[1:]`"], 1,
             "`s[:-1]` drops the last character, `s[-1]` is just the last character, `s[1:]` drops the first. Step -1 walks backward."),
        _fill("Fill in the slice.", "return s[___]", ["::-1"], "No start, no stop, step -1.")],
    "py-first-k-items": [
        _mcq("`nums = [1, 2]`, `k = 5`. What does `nums[:k]` do?", ["Raises IndexError", "Returns [1, 2]", "Returns []", "Returns [1, 2, None, None, None]"], 1,
             "Slices stop at the end of the list without an error."),
        _fill("Fill in the slice.", "return nums[___]", [":k"], "`[:k]` means from the start up to index k, not including k.")],
    "py-word-count": [
        _mcq("What does `\"a  b\".split(\" \")` give?", ["['a', 'b']", "['a', '', 'b']", "['a b']", "2"], 1,
             "Splitting on a single space makes an empty piece between two spaces. Plain `split()` would give ['a', 'b']."),
        _fill("Fill in the method and the count.", "words = s.___()\nreturn ___(words)", ["split", "len"], "split with no argument, then count the pieces.")],
    "py-tidy-text": [
        _mcq("`s = \"  Hi \"` then `s.strip()` on its own line. What is `s` now?", ["\"Hi\"", "\"  Hi \"", "None", "An error"], 1,
             "Strings can't be changed. strip returns a new string, which was thrown away."),
        _fill("Fill in the two methods.", "return s.___().___()", ["strip", "lower"], "Trim the ends, then lowercase (either order works here).")],
    "py-dash-join": [
        _mcq("Which line correctly joins words with dashes?", ["`words.join(\"-\")`", "`\"-\".join(words)`", "`join(words, \"-\")`", "`\"-\" + words`"], 1,
             "join is a method of the separator string."),
        _fill("Fill in the separator call.", "return \"-\".___(words)", ["join"], "`\"-\".join(words)` puts a dash between neighbors.")],
    "py-keep-positives": [
        _mcq("Should 0 be kept?", ["Yes, 0 is positive", "No, positive means greater than 0", "Only if it is the first item", "Only if the list is empty"], 1,
             "Zero is neither positive nor negative, so the test is `x > 0`."),
        _fill("Fill in the test and the add.", "for x in nums:\n    if x ___ 0:\n        out.___(x)", [">", "append"], "Keep values greater than 0 and append them.")],
    "py-remove-value": [
        _mcq("Why not call `nums.remove(x)` inside `for x in nums`?", ["remove does not exist", "The loop skips the item after each removal", "It sorts the list", "It is the fastest way"], 1,
             "Removing shifts the rest left, so the loop's next position jumps over one item."),
        _fill("Fill in the condition.", "for x in nums:\n    if x ___ target:\n        out.append(x)", ["!="], "Keep everything that is not the target.")],
    "py-double-in-place": [
        _mcq("Why does `for x in nums: x *= 2` leave nums unchanged?", ["Lists can't change", "x is a separate name for the value, not a slot in the list", "You need `x = x * 2` instead", "It needs a return"], 1,
             "Rebinding x does not touch the list. You have to assign into nums[i]."),
        _fill("Fill in the loop and the write-back.", "for i in range(___(nums)):\n    nums[___] *= 2", ["len", "i"], "Loop over positions and update each one.")],
    "py-letter-tally": [
        _mcq("`counts = {}`. What does `counts['a'] + 1` do?", ["Returns 1", "Raises KeyError", "Adds 'a' with value 1", "Returns None"], 1,
             "The key does not exist yet. `.get('a', 0) + 1` gives 1 instead."),
        _fill("Fill in the counting line.", "counts[ch] = counts.___(ch, ___) + 1", ["get", "0"], "Missing keys count as 0.")],
    "py-price-lookup": [
        _mcq("With q queries and n names, searching the names list for each query is:", ["O(1)", "O(n)", "O(n * q)", "O(log n)"], 2,
             "Each search is O(n) and there are q of them. A dict makes each lookup O(1)."),
        _mcq("Which lookup returns -1 for a missing name?", ["`menu[q]`", "`menu.get(q, -1)`", "`menu.get(q) or -1`", "`menu.pop(q)`"], 1,
             "`menu[q]` raises KeyError, and `or -1` wrongly turns a price of 0 into -1."),
        _fill("Fill in the lookup.", "out.append(menu.___(q, ___))", ["get", "-1"], "Default -1 for a missing name.")],
    "py-group-by-first-letter": [
        _mcq("What must happen the first time you see a letter?", ["Nothing", "Create an empty list for it", "Sort the words", "Delete the key"], 1,
             "Without the list, `groups[key].append(w)` raises KeyError."),
        _fill("Fill in the grouping lines.", "if key ___ in groups:\n    groups[key] = []\ngroups[key].___(w)", ["not", "append"], "Create on first sight, then append.")],
    "py-distinct-count": [
        _mcq("Which container keeps only one copy of each value?", ["list", "set", "tuple", "str"], 1, "A set drops duplicates automatically."),
        _fill("Fill in the expression.", "return ___(set(nums))", ["len"], "Count what is left after duplicates are removed.")],
    "py-has-repeat": [
        _mcq("For each value, in which order do you check and add?", ["Add, then check", "Check, then add", "Only add", "Only check"], 1,
             "If you add first, every value looks like a repeat of itself."),
        _fill("Fill in the check and the add.", "if x ___ seen:\n    return True\nseen.___(x)", ["in", "add"], "Membership test, then remember the value.")],
    "py-shared-values": [
        _mcq("Which operator keeps values that are in **both** sets?", ["`|`", "`&`", "`-`", "`+`"], 1, "`&` is intersection. `|` is union, `-` difference."),
        _fill("Fill in the answer.", "return ___(set(a) & set(b))", ["sorted"], "Sets have no order; sorted returns an ordered list.")],
    "py-min-and-max": [
        _mcq("What should `hi` start at?", ["0", "nums[0]", "-1", "None"], 1, "A real value from the list. Starting at 0 breaks all-negative lists."),
        _fill("Fill in the start and the return.", "lo, hi = nums[___], nums[0]\n...\nreturn lo, ___", ["0", "hi"], "Start from the first item, return both values.")],
    "py-closest-point": [
        _mcq("Two points have the same distance. Which comparison keeps the earlier one?", ["`d <= best_d`", "`d < best_d`", "`d == best_d`", "`d > best_d`"], 1,
             "Only replace when strictly smaller; equal distances keep the current best."),
        _fill("Fill in the unpacking and the distance.", "for ___, y in points:\n    d = x * x + y ___ y", ["x", "*"], "Unpack both parts, then squared distance x*x + y*y.")],
    "py-first-negative-index": [
        _mcq("Where does `return -1` go?", ["Inside the loop in an else", "After the loop", "Before the loop", "Nowhere"], 1,
             "Only after checking everything do we know there is no negative."),
        _fill("Fill in the loop header.", "for i, x in ___(nums):\n    if x < 0:\n        return ___", ["enumerate", "i"], "enumerate gives index and value; return the index.")],
    "py-add-lists": [
        _mcq("What does `a + b` do for two lists?", ["Adds them item by item", "Joins them end to end", "Raises an error", "Returns their sums"], 1,
             "`+` concatenates lists. To add pairs, zip them."),
        _fill("Fill in the loop.", "for x, y in ___(a, b):\n    out.append(x ___ y)", ["zip", "+"], "zip pairs matching items; add each pair.")],
    "py-top-scorer": [
        _mcq("Two players tie for the top score. Which comparison keeps the first one?", ["`score >= best_score`", "`score > best_score`", "`score == best_score`", "`score < best_score`"], 1,
             "Strictly greater only, so an equal score never replaces the leader."),
        _fill("Fill in the loop.", "for name, score in ___(names, scores):\n    if score ___ best_score:", ["zip", ">"], "Walk both lists together; replace on strictly higher.")],
    "py-sort-by-length": [
        _mcq("What does `words.sort()` return?", ["The sorted list", "None", "The length", "A copy"], 1, "`.sort()` sorts in place and returns None. `sorted()` returns a new list."),
        _fill("Fill in the call.", "return ___(words, key=___)", ["sorted", "len"], "sorted with a length key.")],
    "py-sort-pairs-by-second": [
        _mcq("Which key sorts by the second number, then the first?", ["`lambda p: p[1]`", "`lambda p: (p[1], p[0])`", "`lambda p: (p[0], p[1])`", "`lambda p: -p[1]`"], 1,
             "A tuple key compares the first item, then uses the second for ties."),
        _fill("Fill in the key.", "return sorted(pairs, key=lambda p: (p[___], p[___]))", ["1", "0"], "Second number first, first number as the tie-break.")],
    "py-rank-players": [
        _mcq("Why not `sorted(rows, key=lambda r: (r[1], r[0]), reverse=True)`?", ["It is slower", "reverse also flips the name tie-break to Z to A", "It does not compile", "It sorts by name only"], 1,
             "reverse applies to the whole key. Negate just the score instead."),
        _fill("Fill in the key.", "rows.sort(key=lambda r: (___r[1], r[0]))", ["-"], "A negated score puts high scores first.")],
    "py-odd-squares": [
        _mcq("In a comprehension, where does a filter `if` go?", ["At the very front", "At the end", "Between `for` and `in`", "It is not allowed"], 1,
             "`[expr for x in nums if condition]`. An if/else that chooses a value goes at the front instead."),
        _fill("Fill in the comprehension.", "return [x * x for x in nums ___ x % 2 != 0]", ["if"], "The trailing if keeps only odd values.")],
    "py-length-map": [
        _mcq("What kind of brackets make a dict comprehension?", ["`[ ]`", "`{ }` with `key: value`", "`( )`", "`< >`"], 1, "Curly braces with a colon make a dict."),
        _fill("Fill in the dict comprehension.", "return {w: ___(w) for w in words}", ["len"], "Each word maps to its length.")],
    "py-flatten-grid": [
        _mcq("Which comprehension flattens `grid`?", ["`[x for x in row for row in grid]`", "`[x for row in grid for x in row]`", "`[row for x in grid]`", "`[grid[x] for x in row]`"], 1,
             "Loops go in normal nested order: outer (rows) first."),
        _fill("Fill in the loops.", "return [x for row in ___ for x in ___]", ["grid", "row"], "Outer loop over grid, inner loop over each row.")],
    "py-return-not-print": [
        _mcq("Your function prints True but the judge shows None. Why?", ["The judge is wrong", "You printed instead of returning", "True is not a bool", "You need two returns"], 1,
             "The judge only sees returned values."),
        _fill("Fill in the line.", "___ age >= 18", ["return"], "Return the comparison result.")],
    "py-helper-digit-sums": [
        _mcq("Inside `class Solution`, how does `digit_sums` call the helper?", ["`digit_sum(x)`", "`self.digit_sum(x)`", "`Solution.digit_sum()`", "`helper(x)`"], 1,
             "Methods call each other through `self`."),
        _mcq("For n = 407, what is `n % 10`?", ["40", "7", "4", "0"], 1, "The remainder after dividing by 10 is the last digit."),
        _fill("Fill in the digit steps.", "total += n ___ 10\nn ___ 10", ["%", "//="], "Take the last digit, then drop it.")],
    "py-early-exit": [
        _mcq("Where should `return \"\"` go?", ["In an else inside the loop", "After the loop", "Before the loop", "In both places"], 1,
             "In an else it would give up after the first word."),
        _fill("Fill in the condition.", "if len(w) ___ k:\n    return w", [">"], "Strictly longer than k.")],
    "py-tally-class": [
        _mcq("Where must the running sum be stored so `total()` can read it later?", ["A local variable in add", "An attribute on self", "A global variable", "The return value of __init__"], 1,
             "Attributes on self live as long as the object."),
        _fill("Fill in the setup and the update.", "self.sum_so_far = ___\n...\nself.sum_so_far ___ x", ["0", "+="], "Start at 0 in __init__, add x in add.")],
    "py-linked-list-sum": [
        _mcq("What happens if you forget `cur = cur.next`?", ["The loop ends early", "The loop never ends", "It returns 0", "It raises KeyError"], 1,
             "cur never changes, so the while condition stays True forever."),
        _fill("Fill in the loop.", "while cur is not ___:\n    total += cur.val\n    cur = cur.___", ["None", "next"], "Walk until None, stepping with .next.")],
    "py-build-linked-list": [
        _mcq("Why return `dummy.next` instead of `dummy`?", ["dummy is None", "dummy is a placeholder whose 0 is not part of the answer", "It is faster", "dummy.next is the last node"], 1,
             "The real list starts right after the placeholder."),
        _fill("Fill in the attach and move.", "tail.next = ___(v)\ntail = tail.___", ["ListNode", "next"], "Create and attach a node, then move tail onto it.")],
    "py-tree-family-sum": [
        _mcq("`root = [5, None, 4]`. What is `root.left`?", ["0", "None", "4", "An error"], 1, "None in the level-order list means that child is missing."),
        _fill("Fill in the guarded add.", "if root.left is not ___:\n    total += root.left.___", ["None", "val"], "Check the child exists before reading its value.")],
    "py-leftmost-value": [
        _mcq("Which loop condition stops ON the last left node?", ["`while cur is not None`", "`while cur.left is not None`", "`while cur.right`", "`while True`"], 1,
             "`cur is not None` would step past the last node into None."),
        _fill("Fill in the walk.", "while cur.___ is not None:\n    cur = cur.___", ["left", "left"], "Keep moving left while a left child exists.")],
    "py-io-passing-positions": [
        _mcq("In `Output: [1, 3]`, what are 1 and 3?", ["Scores", "Indexes of passing scores", "Counts", "The cutoff"], 1,
             "Index 1 holds 90 and index 3 holds 70."),
        _fill("Fill in the loop and the append.", "for i, s in ___(scores):\n    if s >= cutoff:\n        out.append(___)", ["enumerate", "i"], "enumerate for positions; store i.")],
    "py-io-zero-negatives": [
        _mcq("The return type is `-> None` and the problem says in place. What does the judge check?", ["Your return value", "The nums list after your function runs", "What you print", "Nothing"], 1,
             "In-place problems are judged by the state of the input list."),
        _fill("Fill in the write.", "if nums[i] < 0:\n    nums[___] = ___", ["i", "0"], "Overwrite that position with 0.")],
    "py-io-letter-and-digit": [
        _mcq("A problem shows `Output: true`. What should Python return?", ["\"true\"", "True", "1", "\"True\""], 1, "Lowercase true is from other languages; Python's bool is True."),
        _fill("Fill in the return.", "return has_letter ___ has_digit", ["and"], "Both must be True.")],
}


def _attach_learn(problems, learn, guided):
    for p in problems:
        info = dict(learn[p["id"]])
        lines = p["solution"].rstrip("\n").split("\n")
        chunks, i = [], 0
        for n, explain in info["chunks"]:
            chunks.append(dict(code="\n".join(lines[i:i + n]), explain=explain))
            i += n
        assert i == len(lines), f"{p['id']}: chunks cover {i} of {len(lines)} lines"
        info["chunks"] = chunks
        p["learn"] = info
        if p["id"] in guided:
            p["guided"] = (p.get("guided") or []) + guided[p["id"]]


_attach_learn(PROBLEMS, LEARN, GUIDED)
