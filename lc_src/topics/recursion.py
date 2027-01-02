"""Foundations: Recursion and the Call Stack."""
from functools import cache

from lc_helpers import frame, stack, text, hashmap

# ---------- Visualizer traces ----------

FACT_CODE = """def factorial(n):
    if n <= 1:                    # base case: stop here
        return 1
    rest = factorial(n - 1)       # recursive case: smaller problem
    return n * rest               # combine on the way back up"""


def trace_factorial():
    frames = []
    calls = []  # visible call stack, bottom first

    def fact(n):
        calls.append(f"factorial({n})")
        frames.append(frame(f"Call factorial({n}). A new frame is pushed on the call stack with its own n = {n}.",
                            stack(calls, "call stack (top is running)"), line=1, vars={"n": n, "depth": len(calls), "returns": "-"}))
        if n <= 1:
            frames.append(frame(f"n = {n} hits the base case. Return 1 without calling again. This is where the stack stops growing.",
                                stack(calls, "call stack (top is running)"), text("1", "returning"), line=3,
                                vars={"n": n, "depth": len(calls), "returns": 1}))
            calls.pop()
            return 1
        frames.append(frame(f"n = {n} is not a base case. factorial({n}) pauses at this line and waits for factorial({n - 1}).",
                            stack(calls, "call stack (top is running)"), line=4, vars={"n": n, "depth": len(calls), "returns": "-"}))
        rest = fact(n - 1)
        result = n * rest
        frames.append(frame(f"Back in factorial({n}): the call below returned {rest}. Compute {n} * {rest} = {result}, then pop this frame.",
                            stack(calls, "call stack (top is running)"), text(result, "returning"), line=5,
                            vars={"n": n, "depth": len(calls), "returns": result}))
        calls.pop()
        return result

    answer = fact(4)
    frames.append(frame(f"The stack is empty again. factorial(4) = {answer}. The stack grew to depth 4, so this uses O(n) space.",
                        stack(calls, "call stack (top is running)"), text(answer, "answer"), line=5,
                        vars={"n": "-", "depth": 0, "returns": answer}))
    return frames


FIB_CODE = """def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)"""


def trace_fib_naive():
    frames = []
    calls = []
    counts = {}

    def fib(n):
        calls.append(f"fib({n})")
        counts[f"fib({n})"] = counts.get(f"fib({n})", 0) + 1
        total = sum(counts.values())
        frames.append(frame(f"Call fib({n}). Total calls so far: {total}." +
                            (f" fib({n}) has now been computed {counts[f'fib({n})']} times, all repeated work." if counts[f"fib({n})"] > 1 else ""),
                            stack(calls, "call stack"), hashmap(counts, "times each call happened", highlight=[f"fib({n})"]),
                            line=1 if n >= 2 else 3, vars={"n": n, "total calls": total}))
        r = n if n < 2 else fib(n - 1) + fib(n - 2)
        calls.pop()
        return r

    ans = fib(5)
    frames.append(frame(f"fib(5) = {ans}, but it took {sum(counts.values())} calls. The recursion tree branches twice per call, so naive fib is about O(2^n). "
                        f"fib(2) alone ran {counts['fib(2)']} times.",
                        stack(calls, "call stack"), hashmap(counts, "times each call happened"), text(ans, "answer"),
                        line=4, vars={"n": 5, "total calls": sum(counts.values())}))
    return frames


MEMO_CODE = """from functools import cache

@cache
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)"""


def trace_fib_memo():
    frames = []
    calls = []
    memo = {}
    total = [0]

    def fib(n):
        total[0] += 1
        if n in memo:
            frames.append(frame(f"fib({n}) is already in the cache. Return {memo[n]} immediately, no further calls.",
                                stack(calls + [f"fib({n})"], "call stack"), hashmap(memo, "cache", highlight=[n]),
                                line=4, vars={"n": n, "total calls": total[0]}))
            return memo[n]
        calls.append(f"fib({n})")
        frames.append(frame(f"Call fib({n}). Not cached yet, so compute it.", stack(calls, "call stack"), hashmap(memo, "cache"),
                            line=4, vars={"n": n, "total calls": total[0]}))
        r = n if n < 2 else fib(n - 1) + fib(n - 2)
        memo[n] = r
        frames.append(frame(f"fib({n}) = {r}. Store it in the cache before returning.", stack(calls, "call stack"),
                            hashmap(memo, "cache", highlight=[n]), line=7 if n >= 2 else 6, vars={"n": n, "total calls": total[0]}))
        calls.pop()
        return r

    ans = fib(5)
    frames.append(frame(f"fib(5) = {ans} with only {total[0]} calls instead of 15. Each n is computed once: O(n) time, O(n) space.",
                        stack(calls, "call stack"), hashmap(memo, "cache"), text(ans, "answer"), line=7,
                        vars={"n": 5, "total calls": total[0]}))
    return frames


LESSON = dict(
    title="Recursion and the Call Stack",
    summary="A recursive function solves a problem by calling itself on a smaller piece of the same problem. Understanding the call stack is the key to trees, backtracking, graphs and dynamic programming.",
    sections=[
        dict(
            heading="The two parts of every recursive function",
            body="""1. **Base case:** an input small enough to answer directly, with no further calls. Without it the function never stops.
2. **Recursive case:** shrink the problem, call yourself on the smaller version, and combine the result.

```python
def total(nums, i=0):
    if i == len(nums):            # base case: no items left, the sum is 0
        return 0
    return nums[i] + total(nums, i + 1)   # this item plus the sum of the rest
```

The **leap of faith**: when writing the recursive case, assume the call on the smaller input already returns the right answer. Your only job is to use that answer correctly. Then check that the base case is right and that every call moves toward it.""",
        ),
        dict(
            heading="How the call stack grows and unwinds",
            body="""Every function call gets a **frame**: its own copy of its parameters and local variables. Frames sit on the **call stack**. When a function calls another, the caller pauses and the new frame goes on top. When a function returns, its frame is popped and the caller resumes where it left off, with the return value.

Step through `factorial(4)`:

- On the way **down**, frames are pushed: factorial(4), factorial(3), factorial(2), factorial(1).
- factorial(1) hits the base case and returns 1.
- On the way **up**, each paused frame multiplies and returns: 2 * 1, 3 * 2, 4 * 6 = 24.

The maximum depth of the stack is the **space** cost of recursion. Here it is n frames, so O(n) space.""",
            visual=0,
        ),
        dict(
            heading="Recursion trees and repeated work",
            body="""When a function calls itself more than once, the calls form a **recursion tree**. Naive Fibonacci calls itself twice:

```
                 fib(5)
              /         \\
          fib(4)         fib(3)
         /     \\        /     \\
      fib(3)  fib(2)  fib(2)  fib(1)
      /   \\
  fib(2) fib(1)   ...
```

The tree roughly doubles at every level, so the number of calls grows like 2^n. Worse, most of those calls are **the same question asked again**: fib(3) is computed twice, fib(2) three times. Step through the visual and watch the counts.

Time for a recursion tree = (number of calls) x (work per call). Space = the **depth** of the tree (the longest path), not its size, because only one path is on the stack at a time.""",
            visual=1,
        ),
        dict(
            heading="Memoization with functools.cache",
            body="""If a recursive function is called with the same arguments many times, **cache** each answer the first time and reuse it. That is memoization, and it is the top-down form of dynamic programming.

```python
from functools import cache

@cache                        # remembers fib(n) for every n it has seen
def fib(n):
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)
```

Now each `fib(k)` is computed once, so there are about 2n calls total: **O(n) time**, O(n) space for the cache and stack.

Doing it by hand with a dict (useful when the arguments are not hashable, or inside a class):

```python
def fib(n, memo={}):          # in real code pass memo explicitly or use a nested function
    if n < 2:
        return n
    if n in memo:             # already solved? reuse it
        return memo[n]
    memo[n] = fib(n - 1, memo) + fib(n - 2, memo)
    return memo[n]
```

Inside `class Solution`, the cleanest pattern is a nested function with `@cache`:

```python
class Solution:
    def count(self, n: int) -> int:
        @cache
        def go(i):
            ...
        return go(0)
```

Arguments to a cached function must be hashable: ints, strings, tuples. Not lists.""",
            visual=2,
        ),
        dict(
            heading="Recursion depth limits",
            body="""Python limits how deep the call stack can go, about 1000 frames by default. Going past it raises `RecursionError: maximum recursion depth exceeded`.

- Recursion that shrinks by 1 each call (a linked list, a skewed tree, `total(nums, i + 1)`) goes n deep. With n = 10^5 that fails.
- Recursion that halves (binary search, balanced trees, fast power) goes only log n deep, which is always safe.
- `sys.setrecursionlimit(10**6)` raises the limit, and LeetCode style judges often set it higher, but very deep recursion can still crash the process. When depth can be huge, prefer iteration.

Also watch out for **slicing in recursion**: `total(nums[1:])` copies the list every call, turning O(n) into O(n^2). Pass an index instead.""",
        ),
        dict(
            heading="Converting recursion to iteration",
            body="""Every recursive function can be rewritten with a loop and, if needed, your own stack.

**Tail-style recursion becomes a simple loop:**

```python
def total(nums):
    s = 0
    for x in nums:     # each "call" becomes one loop step
        s += x
    return s
```

**Branching recursion uses an explicit stack** (this is how iterative DFS works):

```python
def count_nodes(root):
    if not root:
        return 0
    stack, count = [root], 0
    while stack:                 # the stack holds work still to do
        node = stack.pop()
        count += 1
        if node.left:
            stack.append(node.left)
        if node.right:
            stack.append(node.right)
    return count
```

**Memoized recursion becomes a table** (bottom-up DP): fill answers from the base cases upward.

```python
def fib(n):
    if n < 2:
        return n
    prev, cur = 0, 1
    for _ in range(n - 1):
        prev, cur = cur, prev + cur
    return cur                   # O(n) time, O(1) space
```""",
        ),
        dict(
            heading="A recipe for writing recursive functions",
            body="""1. **Define the function in words.** "`paths(r, c)` returns the number of routes from cell (r, c) to the bottom right."
2. **Find the base case(s).** The smallest inputs you can answer directly. Also handle invalid inputs (out of bounds).
3. **Write the recursive case** using the leap of faith: how does the answer for this input follow from answers on smaller inputs?
4. **Check progress:** every call must move closer to a base case.
5. **Check for repeated calls.** If the same arguments come up again and again, add `@cache`.
6. **State complexity:** (number of distinct calls) x (work per call) for time; maximum depth (plus cache size) for space.""",
        ),
        dict(
            heading="Common mistakes",
            body="""- Missing or wrong base case, causing infinite recursion or a `RecursionError`.
- Forgetting to `return` the recursive call's result (the function then returns `None`).
- Slicing (`s[1:]`, `nums[1:]`) every call, which adds hidden O(n) copies.
- Using a mutable default argument (`memo={}`) that leaks between separate test cases.
- Putting a list in a `@cache` function's arguments (lists are not hashable).
- Forgetting recursion stack space when stating space complexity.""",
        ),
    ],
    visuals=[
        dict(title="Call stack for factorial(4)", code=FACT_CODE, trace=trace_factorial),
        dict(title="Naive Fibonacci: repeated calls", code=FIB_CODE, trace=trace_fib_naive),
        dict(title="Memoized Fibonacci: each value once", code=MEMO_CODE, trace=trace_fib_memo),
    ],
    quiz=[
        dict(q="What happens if a recursive function has no reachable base case?",
             options=["It returns None", "It runs forever or raises RecursionError", "Python adds a base case automatically", "It returns 0"],
             answer=1, explain="Each call pushes a new frame. Without a base case the stack grows until Python stops it with RecursionError."),
        dict(q="Naive `fib(n)` calls `fib(n - 1)` and `fib(n - 2)`. What is its time complexity, and what does `@cache` change it to?",
             options=["O(n), then O(1)", "O(2^n), then O(n)", "O(n^2), then O(n log n)", "O(log n), then O(1)"],
             answer=1, explain="The recursion tree roughly doubles each level: O(2^n). With caching, each of the n distinct values is computed once: O(n)."),
        dict(q="What is the space complexity of `factorial(n)` written recursively?",
             options=["O(1)", "O(log n)", "O(n)", "O(n!)"], answer=2,
             explain="n frames are on the call stack at the deepest point."),
        dict(q="Why is `def total(nums): return 0 if not nums else nums[0] + total(nums[1:])` O(n^2)?",
             options=["Because of the + operator", "Each `nums[1:]` copies the rest of the list", "Because recursion is always O(n^2)", "It is actually O(n)"],
             answer=1, explain="The slices copy n - 1, n - 2, ... items, which adds up to about n^2 / 2. Pass an index instead."),
    ],
)


# ---------- Problems ----------

MOD = 1_000_000_007

PROBLEMS = [
    dict(
        id="rec-reverse-text",
        title="Reverse Text Recursively",
        difficulty="Easy",
        tags=["Recursion", "Two Pointers", "String"],
        statement="""Given a string `s`, return it reversed. Solve it **with recursion** (no `s[::-1]` and no `reversed`), as practice for thinking in base cases and smaller subproblems.""",
        fn="reverse_text",
        params=[("s", "str")],
        ret="str",
        examples=[
            dict(args=["stack"], explain="Read backward: \"kcats\"."),
            dict(args=["a"], explain="A single character is its own reverse."),
            dict(args=["level up"], explain="Spaces move too: \"pu level\"."),
        ],
        constraints=["0 <= len(s) <= 800", "`s` contains printable ASCII characters."],
        hints=[
            "What is the reverse of an empty string, or a single character? Those are your base cases.",
            "Reversing is swapping the first and last characters, then reversing everything in between.",
            "Turn the string into a list, write a helper `go(left, right)` that swaps `chars[left]` and `chars[right]` and recurses on `left + 1, right - 1`. Stop when `left >= right`.",
        ],
        solution="""class Solution:
    def reverse_text(self, s: str) -> str:
        chars = list(s)

        def go(left, right):
            if left >= right:
                return
            chars[left], chars[right] = chars[right], chars[left]
            go(left + 1, right - 1)

        go(0, len(chars) - 1)
        return "".join(chars)
""",
        walkthrough=[
            ["chars = list(s)", "Strings cannot be changed in place, so copy the characters into a list we can swap."],
            ["def go(left, right):", "A helper that reverses the part of chars between positions left and right, inclusive."],
            ["if left >= right: return", "Base case: zero or one character in the range is already reversed."],
            ["chars[left], chars[right] = chars[right], chars[left]", "Swap the two outer characters. Python's tuple assignment swaps without a temp variable."],
            ["go(left + 1, right - 1)", "Recursive case: the outer pair is done, so reverse the inside. Each call shrinks the range by 2, so the depth is about n / 2."],
            ["go(0, len(chars) - 1)", "Start with the whole string. For an empty string this is go(0, -1), which stops at once."],
            ["return \"\".join(chars)", "Glue the list back into a string in O(n)."],
        ],
        approach="""Reverse = swap the outer pair, then reverse the middle. Passing two indexes instead of slicing keeps each call O(1), so the whole thing is O(n) time with O(n) stack depth.

A shorter version, `return self.reverse_text(s[1:]) + s[0]`, is correct but slices and concatenates every call, which costs O(n^2).""",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[""], note="empty string"),
            dict(args=["z"], note="single character"),
            dict(args=["ab"], note="two characters"),
            dict(args=["abc"], note="odd length, middle stays"),
            dict(args=["aaaa"], note="all the same"),
            dict(args=["racecar"], note="palindrome"),
            dict(args=["  x "], note="spaces"),
            dict(args=["Hello, World!"], note="punctuation and case kept"),
            dict(args=["ab" * 400], note="longest allowed input, deep recursion"),
        ],
        gen=lambda r: ["".join(r.choice("abcXYZ 12!") for _ in range(r.randint(0, 60)))],
        brute="""class Solution:
    def reverse_text(self, s):
        return s[::-1]
""",
        guided=[
            dict(kind="mcq", q="Which input is the best base case for reversing?",
                 options=["A string of length 10", "A string of length 0 or 1", "Any palindrome", "A string with no spaces"],
                 answer=1, explain="An empty string or one character is already its own reverse, so you can return it without another call."),
            dict(kind="mcq", q="With indexes `left` and `right` on the outer characters, what is the recursive step?",
                 options=["Swap them, then recurse on left + 1 and right - 1", "Recurse first on the whole string", "Swap them and stop", "Move only left"],
                 answer=0, explain="After swapping the outer pair, the rest of the work is reversing the smaller middle range."),
            dict(kind="fill", q="Fill in the base case and the recursive call.",
                 code="def go(left, right):\n    if left ___ right:\n        return\n    chars[left], chars[right] = chars[right], chars[left]\n    go(___, ___)",
                 blanks=[">=", "left + 1|left+1", "right - 1|right-1"],
                 explain="Stop when the range has 0 or 1 characters. Otherwise shrink the range from both sides."),
        ],
        mistake_hints={"RecursionError": "Your base case is never reached. Make sure each call moves left and right toward each other and you stop when left >= right.",
                       "wrong": "Check odd lengths (the middle character stays) and the empty string.",
                       "TypeError": "Strings are immutable. Convert to a list before swapping characters."},
    ),
    dict(
        id="rec-fast-power",
        title="Fast Power by Halving",
        difficulty="Easy",
        tags=["Recursion", "Math", "Divide and Conquer"],
        statement="""Compute `base` raised to the power `exp`, then return the result modulo `1_000_000_007` (the remainder after dividing by 1,000,000,007, a common way to keep answers small).

`exp` can be as large as a billion, so multiplying `base` by itself `exp` times is far too slow. Do it in O(log exp) steps with recursion. Do not use `pow` or `**` with the full exponent.""",
        fn="fast_power",
        params=[("base", "int"), ("exp", "int")],
        ret="int",
        examples=[
            dict(args=[2, 10], explain="2^10 = 1024."),
            dict(args=[3, 0], explain="Anything to the power 0 is 1."),
            dict(args=[2, 100], explain="2^100 is huge; its remainder mod 1,000,000,007 is 976371285."),
        ],
        constraints=["0 <= base <= 10^9", "0 <= exp <= 10^9", "Treat 0^0 as 1."],
        hints=[
            "x^10 = x^5 * x^5. If you know x^5, how many multiplications do you need for x^10?",
            "For an even exponent, x^n = (x^(n/2))^2. For an odd one, x^n = (x^(n//2))^2 * x.",
            "Recurse on exp // 2, compute it once, square it, multiply by base if exp is odd, and take `% MOD` after each multiplication. Base case: exp == 0 returns 1.",
        ],
        solution="""class Solution:
    def fast_power(self, base: int, exp: int) -> int:
        MOD = 1_000_000_007
        if exp == 0:
            return 1
        half = self.fast_power(base, exp // 2)
        result = half * half % MOD
        if exp % 2 == 1:
            result = result * base % MOD
        return result
""",
        walkthrough=[
            ["MOD = 1_000_000_007", "The modulus. Underscores in a number are just for readability."],
            ["if exp == 0: return 1", "Base case: x^0 = 1 for every x (including 0, by the problem's rule)."],
            ["half = self.fast_power(base, exp // 2)", "Leap of faith: assume this returns base^(exp // 2) mod MOD. Call it once and store it; calling it twice would bring back the exponential blowup."],
            ["result = half * half % MOD", "Squaring gives base^(2 * (exp // 2)). Take the remainder so numbers stay small."],
            ["if exp % 2 == 1: result = result * base % MOD", "If exp is odd, 2 * (exp // 2) is one short, so multiply by one more base."],
            ["return result", "Each call halves exp, so there are about log2(exp) calls, around 30 for a billion."],
        ],
        approach="""Divide and conquer: x^n = (x^(n//2))^2, times x if n is odd. Halving the exponent each call gives O(log n) calls and O(log n) stack depth. Taking `% MOD` after every multiplication keeps each number below about 10^18.""",
        complexity=["O(log exp)", "O(log exp)"],
        tests=[
            dict(args=[0, 0], note="0^0 treated as 1"),
            dict(args=[0, 5], note="zero base"),
            dict(args=[1, 1000000000], note="base 1 with huge exponent"),
            dict(args=[5, 1], note="exponent 1"),
            dict(args=[2, 31], note="odd exponent"),
            dict(args=[1000000007, 3], note="base equal to the modulus"),
            dict(args=[1000000000, 1000000000], note="max base and exponent"),
            dict(args=[7, 2], note="small even exponent"),
            dict(args=[123456789, 987654321], note="large odd exponent"),
        ],
        gen=lambda r: [r.randint(0, 10 ** 9), r.randint(0, 10 ** 9)],
        brute="""class Solution:
    def fast_power(self, base, exp):
        return pow(base, exp, 1_000_000_007)
""",
        guided=[
            dict(kind="mcq", q="Multiplying base by itself exp times is O(exp). Which identity lets you halve the work?",
                 options=["x^n = x^(n-1) * x", "x^n = (x^(n//2))^2, times x if n is odd", "x^n = n * x", "x^n = x^(n+1) / x"],
                 answer=1, explain="One recursive call on n // 2 plus a square replaces n // 2 multiplications. Halving each call gives O(log n)."),
            dict(kind="mcq", q="Why store the recursive result in `half` instead of writing `self.fast_power(base, exp // 2) * self.fast_power(base, exp // 2)`?",
                 options=["It is just style", "Two calls per level doubles the work every level, giving O(exp) calls again", "Python cannot multiply two calls", "To avoid overflow"],
                 answer=1, explain="Two calls per level makes a recursion tree with about exp leaves. One call per level keeps it a single path of length log exp."),
            dict(kind="fill", q="Fill in the recursive call and the odd case.",
                 code="half = self.fast_power(base, ___)\nresult = half * half % MOD\nif exp % 2 == 1:\n    result = result * ___ % MOD",
                 blanks=["exp // 2|exp//2", "base"],
                 explain="Recurse on half the exponent. An odd exponent needs one extra factor of base."),
        ],
        mistake_hints={"TLE": "A loop or a recursion that subtracts 1 from exp is O(exp). Halve exp each call and call the recursion only once per level.",
                       "RecursionError": "Recursing on exp - 1 goes a billion deep. Recurse on exp // 2.",
                       "wrong": "Take % MOD after every multiplication, handle odd exponents, and return 1 when exp is 0."},
    ),
    dict(
        id="rec-grid-routes",
        title="Routes Through a Parking Grid",
        difficulty="Easy",
        tags=["Recursion", "Memoization", "Dynamic Programming"],
        statement="""A delivery robot starts at the top-left cell of a grid with `rows` rows and `cols` columns. Each move goes one cell **right** or one cell **down**. Return how many different routes reach the bottom-right cell.""",
        fn="count_routes",
        params=[("rows", "int"), ("cols", "int")],
        ret="int",
        examples=[
            dict(args=[2, 3], explain="Routes: RRD, RDR, DRR. That is 3."),
            dict(args=[3, 3], explain="6 routes in a 3 by 3 grid."),
            dict(args=[1, 5], explain="A single row has only one route: keep going right."),
        ],
        constraints=["1 <= rows, cols <= 18"],
        hints=[
            "Define `go(r, c)` = number of routes from cell (r, c) to the goal. What is it at the goal itself?",
            "From (r, c) the first move is right or down, so `go(r, c) = go(r, c + 1) + go(r + 1, c)`. Moving off the grid gives 0 routes.",
            "Plain recursion repeats the same cells many times. Add `@cache` so each cell is solved once.",
        ],
        solution="""class Solution:
    def count_routes(self, rows: int, cols: int) -> int:
        @cache
        def go(r, c):
            if r >= rows or c >= cols:
                return 0
            if r == rows - 1 and c == cols - 1:
                return 1
            return go(r, c + 1) + go(r + 1, c)

        return go(0, 0)
""",
        walkthrough=[
            ["@cache", "Remember go(r, c) for every cell. Without it, the same cells are recomputed exponentially many times."],
            ["def go(r, c):", "go(r, c) means: how many routes lead from cell (r, c) to the bottom-right cell?"],
            ["if r >= rows or c >= cols: return 0", "Base case: we walked off the grid, which is not a valid route."],
            ["if r == rows - 1 and c == cols - 1: return 1", "Base case: we are at the goal. Standing still is exactly one route."],
            ["return go(r, c + 1) + go(r + 1, c)", "Every route from here starts with either a right move or a down move, and those two sets never overlap, so add them."],
            ["return go(0, 0)", "Ask for the start cell. With the cache there are rows * cols distinct calls, each O(1)."],
        ],
        approach="""Recursion with memoization. Each cell's count is the sum of the counts of the cell to its right and the cell below. Without the cache the recursion tree is exponential; with it each of the rows * cols cells is solved once. (The math shortcut is comb(rows + cols - 2, rows - 1).)""",
        complexity=["O(rows * cols)", "O(rows * cols)"],
        tests=[
            dict(args=[1, 1], note="single cell: one route (stay put)"),
            dict(args=[1, 18], note="single row"),
            dict(args=[18, 1], note="single column"),
            dict(args=[2, 2], note="smallest square bigger than 1"),
            dict(args=[3, 7], note="rectangle"),
            dict(args=[7, 3], note="same rectangle turned, same answer"),
            dict(args=[10, 10], note="medium square"),
            dict(args=[18, 18], note="largest grid, needs memoization"),
        ],
        gen=lambda r: [r.randint(1, 18), r.randint(1, 18)],
        brute="""class Solution:
    def count_routes(self, rows, cols):
        from math import comb
        return comb(rows + cols - 2, rows - 1)
""",
        mistake_hints={"TLE": "Plain recursion repeats the same cells many times. Add @cache on the helper, or fill a table.",
                       "wrong": "Check the base cases: off the grid is 0 routes, the goal cell is 1 route, and a 1 by 1 grid is 1."},
    ),
    dict(
        id="rec-flatten-nested",
        title="Flatten Nested Folders",
        difficulty="Easy",
        tags=["Recursion", "DFS"],
        statement="""A file system export stores file sizes in nested lists: each item is either an integer (a file size) or another list (a subfolder), and subfolders can be nested to any depth.

Return a flat list of all the integers, in the order you meet them reading left to right.""",
        fn="flatten",
        params=[("items", "list")],
        ret="List[int]",
        examples=[
            dict(args=[[1, [2, 3], 4]], explain="The inner list [2, 3] is opened in place."),
            dict(args=[[[1, [2, [3]]], [], 4]], explain="Folders inside folders, plus an empty folder that adds nothing."),
        ],
        constraints=["The total number of integers and lists is at most 2000.", "Nesting depth is at most 50.", "-10^6 <= each integer <= 10^6"],
        hints=[
            "Look at one item at a time. There are only two kinds of item. What do you do with each?",
            "An integer goes straight into the answer. A list needs to be flattened too, which is the same problem on a smaller input.",
            "Write a helper `walk(lst)` that loops over items: `isinstance(x, list)` means call `walk(x)`, otherwise append `x` to a shared output list.",
        ],
        solution="""class Solution:
    def flatten(self, items: list) -> List[int]:
        out = []

        def walk(lst):
            for x in lst:
                if isinstance(x, list):
                    walk(x)
                else:
                    out.append(x)

        walk(items)
        return out
""",
        walkthrough=[
            ["out = []", "One shared output list. Appending to it avoids building and concatenating many small lists."],
            ["def walk(lst):", "Visit every item inside lst, in order, adding integers to out."],
            ["for x in lst:", "Left to right through this level. An empty list simply does nothing: that is the base case."],
            ["if isinstance(x, list): walk(x)", "A subfolder. Trust walk to handle everything inside it, at any depth, before we continue with the next item at this level."],
            ["else: out.append(x)", "An integer: record it now, which keeps left-to-right order."],
            ["walk(items)", "Start at the top level."],
            ["return out", "Every integer was appended exactly once, so this is O(total items) time. The stack is as deep as the nesting."],
        ],
        approach="""Depth-first recursion over a tree-shaped structure. Each list is a node, integers are leaves. A list with no lists inside is the base case (the loop ends without recursing). Collect into one shared list so the total work stays linear.""",
        complexity=["O(n)", "O(n + d) where d is the nesting depth"],
        tests=[
            dict(args=[[]], note="empty top level list"),
            dict(args=[[[]]], note="only an empty folder"),
            dict(args=[[5]], note="single integer"),
            dict(args=[[1, 2, 3]], note="already flat"),
            dict(args=[[[[[[7]]]]]], note="deep nesting of one value"),
            dict(args=[[[], [[]], [1], []]], note="many empty folders"),
            dict(args=[[-1, [-2, [0]], 1000000]], note="negatives, zero and max values"),
            dict(args=[[3, [3, [3]], 3]], note="duplicates kept"),
        ],
        gen=lambda r: [_random_nested(r, 3)],
        brute="""class Solution:
    def flatten(self, items):
        result = []
        stack = [iter(items)]
        while stack:
            try:
                x = next(stack[-1])
            except StopIteration:
                stack.pop()
                continue
            if isinstance(x, list):
                stack.append(iter(x))
            else:
                result.append(x)
        return result
""",
        mistake_hints={"wrong": "Keep left-to-right order and do not drop values from inner lists. Append integers to one shared list.",
                       "TypeError": "Check each item with isinstance(x, list) before looping over it; integers are not iterable."},
    ),
]


def _random_nested(r, depth):
    out = []
    for _ in range(r.randint(0, 4)):
        if depth > 0 and r.random() < 0.4:
            out.append(_random_nested(r, depth - 1))
        else:
            out.append(r.randint(-20, 20))
    return out


# ---------- Learn walkthroughs and guided steps (attached to problems by id) ----------

LEARN = {}
GUIDED = {}

LEARN["rec-reverse-text"] = dict(
    restate="""Return the string backward, but build the answer with **recursion** (a function that calls itself) instead of slicing.

Tiny example: `"abc"` becomes `"cba"`.""",
    brute="""The most obvious recursive version peels off the first character and puts it at the end:

```python
class Solution:
    def reverse_text(self, s: str) -> str:
        if s == "":
            return ""
        return self.reverse_text(s[1:]) + s[0]  # s[1:] copies the rest of the string
```

It is correct, but every call makes a new slice `s[1:]` and a new joined string, each O(n). Over n calls that is **O(n^2)** time and memory copying. For a string of 10^4 characters that is about 10^8 character copies.""",
    insight="""Reversing works like a palindrome check in reverse: it means **swapping the outer pair, then reversing what is inside**. That is a smaller version of the same problem, which is exactly the recursive case from the lesson.

- **Base case:** the two ends meet or cross (`left >= right`), so there is nothing left to swap.
- **Recursive case:** swap `chars[left]` and `chars[right]`, then recurse on `left + 1, right - 1`.

Strings are immutable in Python, so work on a **list** of characters and swap in place. Each call is O(1), so the total is O(n), with a call stack about n / 2 deep.""",
    trace="""Example 1: `s = "stack"`, `chars = ['s', 't', 'a', 'c', 'k']`.

| call | left | right | action | chars after |
| --- | --- | --- | --- | --- |
| go(0, 4) | 0 | 4 | swap s and k | k t a c s |
| go(1, 3) | 1 | 3 | swap t and c | k c a t s |
| go(2, 2) | 2 | 2 | left >= right: base case, return | k c a t s |

The calls return in reverse order (2, then 1, then 0), and `"".join(chars)` gives **"kcats"**.""",
    chunks=[
        dict(code="""class Solution:
    def reverse_text(self, s: str) -> str:
        chars = list(s)""",
             explain="""- The method the judge calls.
- `list(s)` copies the characters into a list. Strings can't be changed in place, but list items can be swapped."""),
        dict(code="""
        def go(left, right):
            if left >= right:
                return""",
             explain="""- A helper defined inside the method, so it can see `chars` without passing it around.
- **Base case first:** when the pointers meet (odd length) or cross (even length) there is no pair left to swap. Returning here is what stops the recursion. Without it, the calls would go on until Python raises `RecursionError`."""),
        dict(code="""            chars[left], chars[right] = chars[right], chars[left]
            go(left + 1, right - 1)""",
             explain="""- Swap the outer pair in one line (Python evaluates the right side fully before assigning).
- Then solve the smaller problem: the part strictly inside. Each call moves both pointers one step inward, so we always get closer to the base case."""),
        dict(code="""
        go(0, len(chars) - 1)
        return "".join(chars)""",
             explain="""- Start the recursion on the whole list: first index 0, last index `len - 1`. For an empty string this is `go(0, -1)`, which hits the base case right away.
- `"".join(chars)` glues the list back into one string in O(n)."""),
    ],
)

LEARN["rec-fast-power"] = dict(
    restate="""Compute `base` to the power `exp`, and return the remainder after dividing by 1,000,000,007. `exp` can be as big as a billion.

Tiny example: base 3, exp 4: 3 * 3 * 3 * 3 = 81, and 81 mod 1,000,000,007 is 81.""",
    brute="""Multiply `exp` times:

```python
class Solution:
    def fast_power(self, base: int, exp: int) -> int:
        MOD = 1_000_000_007
        result = 1
        for _ in range(exp):
            result = result * base % MOD
        return result
```

That is **O(exp)**. With exp = 10^9, Python would need a billion multiplications, roughly a minute or more. Way too slow.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
    insight="""Use the halving trick from the Big-O lesson. Powers split in half:

- If exp is even: `base^exp = (base^(exp/2))^2`.
- If exp is odd: `base^exp = (base^(exp//2))^2 * base`.

So computing `base^exp` only needs **one** recursive call on `exp // 2`, then a square (and maybe one extra multiply). Halving 10^9 down to 0 takes about 30 calls: **O(log exp)**. The base case is `exp == 0`, where the answer is 1.

Taking `% MOD` after every multiplication keeps the numbers small, and it is allowed because `(a * b) % m == ((a % m) * (b % m)) % m`.""",
    trace="""Example 1: `base = 2`, `exp = 10`. The calls go down, then the answers come back up.

Going down: fast_power(2, 10) calls (2, 5), which calls (2, 2), which calls (2, 1), which calls (2, 0).

| call | half (from the call below) | half * half | odd? times base | returns |
| --- | --- | --- | --- | --- |
| (2, 0) | base case | | | 1 |
| (2, 1) | 1 | 1 | yes: 1 * 2 | 2 |
| (2, 2) | 2 | 4 | no | 4 |
| (2, 5) | 4 | 16 | yes: 16 * 2 | 32 |
| (2, 10) | 32 | 1024 | no | **1024** |

Five calls instead of ten multiplications; for exp = 10^9 it is about 31 calls instead of a billion.""",
    chunks=[
        dict(code="""class Solution:
    def fast_power(self, base: int, exp: int) -> int:
        MOD = 1_000_000_007""",
             explain="""- The method the judge calls, and it calls itself below with `self.fast_power`.
- `MOD` is the modulus. Underscores in number literals are just for readability: `1_000_000_007` is 1000000007."""),
        dict(code="""        if exp == 0:
            return 1""",
             explain="""- **Base case:** anything to the power 0 is 1. Every chain of calls ends here because `exp // 2` keeps shrinking until it reaches 0."""),
        dict(code="""        half = self.fast_power(base, exp // 2)""",
             explain="""- **Recursive case:** solve the half-size problem once and save it in a variable.
- Calling it twice (`self.fast_power(...) * self.fast_power(...)`) would double the work at every level and bring back O(exp) time. Storing it is the whole trick."""),
        dict(code="""        result = half * half % MOD""",
             explain="""- `base^(exp // 2)` squared is `base^(2 * (exp // 2))`, which is `base^exp` when exp is even. `% MOD` keeps the number small (both factors are below MOD, so the product fits easily)."""),
        dict(code="""        if exp % 2 == 1:
            result = result * base % MOD
        return result""",
             explain="""- If exp is odd, `2 * (exp // 2)` is one short of exp, so multiply by one more `base`.
- Return the answer for this exp; the caller one level up will square it."""),
    ],
)

LEARN["rec-grid-routes"] = dict(
    restate="""A robot starts in the top-left cell of a grid and must reach the bottom-right cell. Each move is one step right or one step down. Count how many different routes exist.

Tiny example: a 2 by 2 grid has 2 routes: right then down, or down then right.""",
    brute="""Plain recursion: from cell `(r, c)`, the routes are "routes after moving right" plus "routes after moving down".

```python
class Solution:
    def count_routes(self, rows: int, cols: int) -> int:
        def go(r, c):
            if r >= rows or c >= cols:  # walked off the grid
                return 0
            if (r, c) == (rows - 1, cols - 1):  # reached the goal: one route
                return 1
            return go(r, c + 1) + go(r + 1, c)

        return go(0, 0)
```

It is correct, but the same cells get recomputed over and over (like naive Fibonacci in the lesson). The number of calls grows roughly like the answer itself, which is **exponential**: a 17 by 17 grid has over 600 million routes, so this would make hundreds of millions of calls.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
    insight="""Notice that `go(r, c)` only depends on `r` and `c`, and there are only `rows * cols` different cells. The slowness comes from **overlapping subproblems**: `go(1, 1)` is reached from both `(0, 1)` and `(1, 0)`.

Fix it with **memoization** from the lesson: decorate the helper with `@cache` so each `(r, c)` is computed once and then looked up. Now there are at most `rows * cols` real computations, each O(1): **O(rows * cols)** time and space.""",
    trace="""Example 1: `rows = 2`, `cols = 3`. Cells are `(row, col)`; the target is (1, 2).

| call | result | why |
| --- | --- | --- |
| go(0, 3) | 0 | off the grid |
| go(1, 2) | 1 | target cell |
| go(0, 2) | 0 + 1 = 1 | right is off the grid, down is the target |
| go(2, 1) | 0 | off the grid |
| go(1, 1) | go(1, 2) + go(2, 1) = 1 + 0 = 1 | |
| go(0, 1) | go(0, 2) + go(1, 1) = 1 + 1 = 2 | |
| go(2, 0) | 0 | off the grid |
| go(1, 0) | go(1, 1) + go(2, 0) = 1 (cached) + 0 = 1 | go(1, 1) is **looked up**, not recomputed |
| go(0, 0) | go(0, 1) + go(1, 0) = 2 + 1 = **3** | |

The three routes are RRD, RDR, DRR.""",
    chunks=[
        dict(code="""class Solution:
    def count_routes(self, rows: int, cols: int) -> int:""",
             explain="""- The method the judge calls with the grid size."""),
        dict(code="""        @cache
        def go(r, c):""",
             explain="""- `go(r, c)` will return the number of routes from cell `(r, c)` to the bottom-right cell.
- `@cache` (from `functools`, preloaded here) remembers every result by its arguments. The second time `go(1, 1)` is called, the stored answer comes back instantly. This one line turns exponential time into O(rows * cols)."""),
        dict(code="""            if r >= rows or c >= cols:
                return 0""",
             explain="""- **Base case 1:** the robot walked off the bottom or right edge. No route from there, so 0."""),
        dict(code="""            if r == rows - 1 and c == cols - 1:
                return 1""",
             explain="""- **Base case 2:** we are on the target cell. Standing here counts as exactly one finished route."""),
        dict(code="""            return go(r, c + 1) + go(r + 1, c)""",
             explain="""- **Recursive case:** every route from here starts with either a right move or a down move, and those two groups never overlap. So add the counts from the right neighbor and the down neighbor."""),
        dict(code="""
        return go(0, 0)""",
             explain="""- Start from the top-left cell. A fresh `go` (and fresh cache) is created on each call to `count_routes`, so different grid sizes never share stale results."""),
    ],
)

GUIDED["rec-grid-routes"] = [
    dict(kind="mcq", q="Every route from cell `(r, c)` starts with one move. How do the counts combine?",
         options=["routes(r, c) = routes(r, c + 1) * routes(r + 1, c)", "routes(r, c) = routes(r, c + 1) + routes(r + 1, c)", "routes(r, c) = max of the two neighbors", "routes(r, c) = r + c"],
         answer=1, explain="Routes that start by going right and routes that start by going down are separate groups, so you add them."),
    dict(kind="mcq", q="Without a cache, why is the plain recursion slow?",
         options=["Recursion is always slow in Python", "The same cells, like (1, 1), are recomputed many times through different paths", "Addition is O(n)", "The base cases are wrong"],
         answer=1, explain="This is the same overlapping-subproblem problem as naive Fibonacci. The number of calls grows exponentially."),
    dict(kind="mcq", q="With `@cache`, how many different `go(r, c)` results are actually computed?",
         options=["About 2^(rows + cols)", "At most about rows * cols (one per cell, plus a few off-grid cells)", "rows + cols", "Just 1"],
         answer=1, explain="Each distinct `(r, c)` is computed once and then looked up, so the work is proportional to the number of cells."),
    dict(kind="fill", q="Fill in the target-cell base case and the recursive step.",
         code="if r == rows - 1 and c == cols - 1:\n    return ___\nreturn go(r, c + 1) ___ go(r + 1, c)",
         blanks=["1", "+"], explain="Reaching the target is one route. Routes going right plus routes going down give the total."),
]

LEARN["rec-flatten-nested"] = dict(
    restate="""You get a list where each item is either a number or another list, and those inner lists can contain more lists, any number of levels deep. Return all the numbers in one flat list, in reading order (left to right).

Tiny example: `[1, [2, [3]], 4]` becomes `[1, 2, 3, 4]`.""",
    brute="""A loop that only goes one level deep does not work:

```python
out = []
for x in items:
    if isinstance(x, list):
        out.extend(x)   # but x might contain more lists!
    else:
        out.append(x)
```

You would need one extra loop for every level of nesting, and the depth is unknown. That is the sign that a fixed number of loops cannot solve it. (The efficient answer is O(total items), so the problem is about correctness, not speed.)

A version that does work repeats that one-level loop until nothing is nested. It copies the whole list once per level, so very deep nesting makes it slow:

```python
class Solution:
    def flatten(self, items: list) -> List[int]:
        out = items
        while any(isinstance(x, list) for x in out):  # still something nested?
            flatter = []
            for x in out:
                if isinstance(x, list):
                    flatter.extend(x)  # opens one level only
                else:
                    flatter.append(x)
            out = flatter
        return out
```""",
    insight="""The words **"nested to any depth"** are the classic signal for **recursion**: an inner list is a smaller version of the whole problem.

- **Base case:** the item is a number, so append it.
- **Recursive case:** the item is a list, so flatten it with the same function.

Write a helper `walk(lst)` that appends into one shared `out` list. Each number and each list is visited once: O(total items) time, and the call stack is as deep as the nesting.""",
    trace="""Example 1: `items = [1, [2, 3], 4]`.

| step | call | x | action | out |
| --- | --- | --- | --- | --- |
| 1 | walk([1, [2, 3], 4]) | 1 | number: append | [1] |
| 2 | walk([1, [2, 3], 4]) | [2, 3] | list: call walk([2, 3]) | [1] |
| 3 | walk([2, 3]) | 2 | number: append | [1, 2] |
| 4 | walk([2, 3]) | 3 | number: append | [1, 2, 3] |
| 5 | walk([2, 3]) returns | | back to the outer loop | [1, 2, 3] |
| 6 | walk([1, [2, 3], 4]) | 4 | number: append | [1, 2, 3, 4] |

Return **[1, 2, 3, 4]**.""",
    chunks=[
        dict(code="""class Solution:
    def flatten(self, items: list) -> List[int]:
        out = []""",
             explain="""- The method the judge calls.
- `out` is the single result list. Every recursive call appends into this same list, which avoids building and gluing many small lists."""),
        dict(code="""
        def walk(lst):
            for x in lst:""",
             explain="""- `walk` handles one list at any depth. Defining it inside `flatten` lets it see `out` directly.
- Visit the items left to right, which keeps the required reading order."""),
        dict(code="""                if isinstance(x, list):
                    walk(x)""",
             explain="""- `isinstance(x, list)` asks "is this item a list?".
- **Recursive case:** a sublist is the same problem, smaller. Flatten it fully right now, before moving on, so its numbers land in `out` in the right spot. An empty sublist simply loops zero times and adds nothing."""),
        dict(code="""                else:
                    out.append(x)""",
             explain="""- **Base case:** a plain number. Add it to the result. No further calls happen for it, which is what lets the recursion stop."""),
        dict(code="""
        walk(items)
        return out""",
             explain="""- Start at the top-level list, then return the filled result list."""),
    ],
)

GUIDED["rec-flatten-nested"] = [
    dict(kind="mcq", q="Why can't a fixed number of nested `for` loops solve this?",
         options=["Loops are slower than recursion", "The nesting depth is unknown, so you can't know how many loops to write", "Lists can't be looped over twice", "Python limits loops to 3 levels"],
         answer=1, explain="Each loop handles one level. Unknown depth needs a function that can call itself as deep as needed."),
    dict(kind="mcq", q="In `walk(lst)`, what is the base case?",
         options=["The list is empty", "An item is a plain number: append it", "The list has one item", "The depth reaches 10"],
         answer=1, explain="Numbers need no further work, so that is where the recursion bottoms out. Empty lists are handled naturally because the loop runs zero times."),
    dict(kind="mcq", q="The item `x` is itself a list. What should happen?",
         options=["`out.append(x)`", "`out.extend(x)`", "Call `walk(x)` right away", "Skip it"],
         answer=2, explain="`append` would add the whole list as one item, and `extend` only opens one level. Recursing flattens it at every depth and keeps the order."),
    dict(kind="fill", q="Fill in the type check and the recursive call.",
         code="def walk(lst):\n    for x in lst:\n        if isinstance(x, ___):\n            ___(x)\n        else:\n            out.append(x)",
         blanks=["list", "walk"], explain="If the item is a list, flatten it with the same function; otherwise it is a number."),
]

for _p in PROBLEMS:
    _p["learn"] = LEARN[_p["id"]]
    if _p["id"] in GUIDED:
        _p["guided"] = GUIDED[_p["id"]]
