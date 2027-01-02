"""Patterns: 1-D Dynamic Programming."""
from lc_helpers import frame, array, stack, hashmap, text, ints, word

# ---------- Visualizer traces ----------

ROB_CODE = """def rob(nums):
    n = len(nums)
    dp = [0] * (n + 1)      # dp[i] = most money from the first i houses
    dp[1] = nums[0]         # one house: take it
    for i in range(2, n + 1):
        skip = dp[i - 1]                 # leave house i-1 alone
        take = dp[i - 2] + nums[i - 1]   # rob it, so house i-2 is off limits
        dp[i] = max(skip, take)
    return dp[n]"""


def trace_rob():
    nums = [3, 8, 4, 2, 9, 5]
    n = len(nums)
    dp = [0] * (n + 1)
    shown = ["?"] * (n + 1)
    frames = [frame("dp[i] means: the most money we can take from the FIRST i houses. dp has n + 1 slots so that dp[0] can mean 'no houses at all', which is worth 0.",
                    array(nums, "nums (house values)"), array(shown, "dp"), line=3, vars={"i": "-", "skip": "-", "take": "-", "dp[i]": "-"})]
    shown[0] = 0
    dp[1] = nums[0]
    shown[1] = dp[1]
    frames.append(frame(f"Base cases. dp[0] = 0 (no houses). dp[1] = nums[0] = {nums[0]} (one house: of course we rob it).",
                        array(nums, "nums (house values)", highlight=[0]), array(shown, "dp", highlight=[0, 1]),
                        line=4, vars={"i": 1, "skip": "-", "take": "-", "dp[i]": dp[1]}))
    for i in range(2, n + 1):
        skip = dp[i - 1]
        take = dp[i - 2] + nums[i - 1]
        frames.append(frame(f"i = {i}. Last choice: what happens to house {i - 1} (value {nums[i - 1]})? Skip it: keep dp[{i - 1}] = {skip}. "
                            f"Take it: house {i - 2} is off limits, so dp[{i - 2}] + {nums[i - 1]} = {dp[i - 2]} + {nums[i - 1]} = {take}.",
                            array(nums, "nums (house values)", {"house": i - 1}, highlight=[i - 1]),
                            array(shown, "dp", {"i": i}, highlight=[i - 1, i - 2]),
                            line=7, vars={"i": i, "skip": skip, "take": take, "dp[i]": "?"}))
        dp[i] = max(skip, take)
        shown[i] = dp[i]
        which = "taking" if take > skip else "skipping"
        frames.append(frame(f"dp[{i}] = max({skip}, {take}) = {dp[i]}. Here {which} house {i - 1} wins. Only the two cells to the left were needed.",
                            array(nums, "nums (house values)", {"house": i - 1}, done=list(range(i))),
                            array(shown, "dp", {"i": i}, highlight=[i]),
                            line=8, vars={"i": i, "skip": skip, "take": take, "dp[i]": dp[i]}))
    # Walk back through the table to see which houses were robbed
    picked, i = [], n
    while i >= 1:
        if i == 1 or dp[i] != dp[i - 1]:
            picked.append(i - 1)
            i -= 2
        else:
            i -= 1
    picked.reverse()
    frames.append(frame(f"Answer: dp[{n}] = {dp[n]}. Walking back through the table shows which houses: positions {picked} (values {[nums[k] for k in picked]}).",
                        array(nums, "nums (house values)", highlight=picked), array(shown, "dp", highlight=[n]),
                        text(dp[n], "return"), line=9, vars={"i": n, "skip": "-", "take": "-", "dp[i]": dp[n]}))
    return frames


MEMO_CODE = """memo = {}
def ways(n):
    if n in memo:            # solved this before? reuse it
        return memo[n]
    if n <= 2:               # base cases: 1 step -> 1 way, 2 steps -> 2 ways
        return n
    memo[n] = ways(n - 1) + ways(n - 2)   # last move was 1 step or 2 steps
    return memo[n]"""


def trace_memo():
    frames = []
    memo = {}
    calls = []

    def snap(note, line, n, result="-", hit=None):
        frames.append(frame(note, stack(calls, "call stack (top = running now)"), hashmap(memo, "memo", highlight=[hit] if hit is not None else []),
                            line=line, vars={"n": n, "result": result, "memo size": len(memo)}))

    def ways(n):
        calls.append(f"ways({n})")
        snap(f"Call ways({n}). It goes on top of the call stack.", 2, n)
        if n in memo:
            snap(f"{n} is already in the memo, so return {memo[n]} right away. No new calls. This is the whole point of memoization.", 4, n, memo[n], hit=n)
            calls.pop()
            return memo[n]
        if n <= 2:
            snap(f"Base case: ways({n}) = {n}. Return it.", 6, n, n)
            calls.pop()
            return n
        memo[n] = ways(n - 1) + ways(n - 2)
        snap(f"Both answers are back: ways({n}) = ways({n - 1}) + ways({n - 2}) = {memo[n]}. Save it in the memo before returning.", 7, n, memo[n], hit=n)
        calls.pop()
        return memo[n]

    ans = ways(5)
    frames.append(frame(f"Done: ways(5) = {ans}. Without the memo, ways(3) would be computed twice and ways(2) three times. With it, each n is solved once, so the work is O(n).",
                        stack([], "call stack (top = running now)"), hashmap(memo, "memo"), text(ans, "return"),
                        line=8, vars={"n": 5, "result": ans, "memo size": len(memo)}))
    return frames


COIN_CODE = """def fewest_coins(coins, amount):
    INF = float("inf")
    dp = [0] + [INF] * amount      # dp[a] = fewest coins that make a
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a:
                dp[a] = min(dp[a], dp[a - c] + 1)   # last coin was c
    return dp[amount] if dp[amount] != INF else -1"""


def trace_coins():
    coins, amount = [1, 4, 5], 8
    INF = float("inf")
    dp = [0] + [INF] * amount
    show = lambda: ["inf" if v == INF else v for v in dp]
    frames = [frame(f"Coins {coins}, amount {amount}. dp[a] = fewest coins that add up to exactly a. dp[0] = 0 (zero coins make 0). Everything else starts at infinity, meaning 'not possible yet'.",
                    array(show(), "dp (index = amount)", highlight=[0]), line=3, vars={"a": "-", "dp[a]": "-"})]
    for a in range(1, amount + 1):
        parts = []
        reads = []
        for c in coins:
            if c <= a:
                reads.append(a - c)
                cand = dp[a - c] + 1
                parts.append(f"last coin {c}: dp[{a - c}] + 1 = {'inf' if cand == INF else cand}")
                dp[a] = min(dp[a], cand)
        frames.append(frame(f"a = {a}. Ask: what was the LAST coin? " + "; ".join(parts) + f". Best: dp[{a}] = {'inf' if dp[a] == INF else dp[a]}.",
                            array(show(), "dp (index = amount)", {"a": a}, highlight=reads, done=[]),
                            line=7, vars={"a": a, "dp[a]": "inf" if dp[a] == INF else dp[a]}))
    frames.append(frame(f"dp[{amount}] = {dp[amount]} (4 + 4). A greedy 'biggest coin first' would take 5 + 1 + 1 + 1 = 4 coins. DP tries every last coin, so it cannot be fooled.",
                        array(show(), "dp (index = amount)", highlight=[amount]), text(dp[amount], "return"),
                        line=8, vars={"a": amount, "dp[a]": dp[amount]}))
    return frames


LESSON = dict(
    title="1-D Dynamic Programming",
    summary="Solve a big problem by solving smaller versions of the same problem once each, storing their answers in a list (or a memo dict), and building the final answer from them.",
    signals=[
        "The question asks for a **count** of ways, a **minimum**, a **maximum**, or **is it possible** (True/False).",
        "You make a sequence of choices (take or skip, 1 step or 2, which coin) and earlier choices limit later ones.",
        "A brute force recursion would solve the **same smaller problem many times** (draw the tree: repeated nodes).",
        "The answer for position i depends only on answers for a few earlier positions (i - 1, i - 2, i - coin).",
        "Greedy (always pick the biggest or best looking option) seems tempting, but you can find a small counterexample.",
        "Words like \"prefix\", \"first i items\", \"ending at index i\", \"subsequence\".",
    ],
    idea="""**Dynamic programming (DP)** is recursion with a memory. Many problems break into smaller versions of themselves, and the plain recursive solution keeps re-solving the same small pieces. DP solves each piece **once** and stores the answer.

Two words you will hear:

- **Subproblem:** a smaller version of the question, like "the best money from the first 3 houses" instead of "from all 6 houses".
- **Recurrence:** a formula that builds one subproblem's answer from smaller ones, like `dp[i] = max(dp[i - 1], dp[i - 2] + nums[i - 1])`.

### The 5-step recipe (use it on every DP problem)

1. **Define what `dp[i]` means, in words.** Write it as a comment before any code. Example: "`dp[i]` = the most money from the first `i` houses". If you cannot say it in one sentence you are not ready to code.
2. **Find the recurrence by asking: what was the LAST choice?** Look at the very last step. For houses: was the last house robbed or skipped? For coins: what was the last coin? For stairs: was the last move 1 step or 2? Each option points to a smaller subproblem. Combine them with `max`, `min`, `+` (counting) or `or` (possible?).
3. **Base cases.** The smallest inputs you can answer without the recurrence: `dp[0]`, sometimes `dp[1]`. Often `dp[0]` means "nothing at all" (0 houses, amount 0, empty string).
4. **Iteration order.** Fill the table so every cell you read is already filled. In 1-D that is almost always left to right.
5. **Where is the answer?** Usually `dp[n]`, the last cell. Sometimes it is `max(dp)` (when `dp[i]` means "ending exactly at i").

### Three ways to write the same DP

- **Top-down (memoization):** write the plain recursion, then add `@cache` (from `functools`) so each argument is solved once. Easiest to get right first.
- **Bottom-up (tabulation):** a list `dp`, filled left to right with a loop. No recursion, so no recursion depth limit.
- **Space optimized:** if `dp[i]` only reads `dp[i - 1]` and `dp[i - 2]`, keep just two variables instead of the whole list. O(1) space.

Start with top-down when you are unsure. Convert to bottom-up once the recurrence is clear.""",
    template="""from functools import cache

# 1) Top-down: the recursion, plus a cache
def solve_top_down(nums):
    @cache                                  # remember the answer for each i
    def best(i):                            # best(i) = answer using the first i items
        if i == 0:                          # base case: no items
            return 0
        if i == 1:                          # base case: one item
            return nums[0]
        skip = best(i - 1)                  # last choice: skip item i-1
        take = best(i - 2) + nums[i - 1]    # last choice: take item i-1
        return max(skip, take)              # combine the options
    return best(len(nums))                  # the answer is the full problem

# 2) Bottom-up: the same recurrence filled into a list
def solve_bottom_up(nums):
    n = len(nums)
    dp = [0] * (n + 1)                      # dp[i] = answer using the first i items
    if n >= 1:
        dp[1] = nums[0]                     # base case
    for i in range(2, n + 1):               # left to right: dp[i-1], dp[i-2] are ready
        dp[i] = max(dp[i - 1], dp[i - 2] + nums[i - 1])
    return dp[n]                            # answer lives in the last cell

# 3) Space optimized: only the last two cells are ever read
def solve_two_vars(nums):
    prev2, prev1 = 0, 0                     # dp[i-2], dp[i-1]
    for x in nums:
        prev2, prev1 = prev1, max(prev1, prev2 + x)   # slide the window forward
    return prev1""",
    example=dict(
        title="The street of houses, solved three ways",
        problem="Houses in a row hold `[3, 8, 4, 2, 9, 5]`. You cannot take from two neighbors. What is the most you can collect?",
        walkthrough="""**Step 1, define:** `dp[i]` = the most money from the first `i` houses.

**Step 2, last choice:** look at house `i - 1` (the last of the first `i`). Either skip it, and the best is `dp[i - 1]`; or take it, then its neighbor `i - 2` is off limits and the best is `dp[i - 2] + nums[i - 1]`. So `dp[i] = max(dp[i - 1], dp[i - 2] + nums[i - 1])`.

**Step 3, base cases:** `dp[0] = 0` (no houses), `dp[1] = 3` (just the first house).

**Step 4, order:** left to right, because `dp[i]` reads the two cells before it.

**Step 5, answer:** `dp[6]`.

Filling it in:

| i | skip = dp[i-1] | take = dp[i-2] + nums[i-1] | dp[i] |
| 2 | 3 | 0 + 8 = 8 | 8 |
| 3 | 8 | 3 + 4 = 7 | 8 |
| 4 | 8 | 8 + 2 = 10 | 10 |
| 5 | 10 | 8 + 9 = 17 | 17 |
| 6 | 17 | 10 + 5 = 15 | 17 |

The answer is 17 (houses with 8 and 9).

**Top-down version:**

```python
@cache
def best(i):
    if i == 0: return 0
    if i == 1: return nums[0]
    return max(best(i - 1), best(i - 2) + nums[i - 1])
```

**Bottom-up version:** the table above, as a `for` loop over `dp`.

**Space optimized:** each row only read the two cells before it, so keep two variables:

```python
prev2, prev1 = 0, 0
for x in nums:
    prev2, prev1 = prev1, max(prev1, prev2 + x)
```

All three give 17. They are the same idea written three ways.""",
        visual=0,
    ),
    visuals=[
        dict(title="House robbing: the dp list filling left to right", code=ROB_CODE, trace=trace_rob),
        dict(title="Top-down: memoized recursion for stair climbing", code=MEMO_CODE, trace=trace_memo),
        dict(title="Fewest coins: every cell tries every last coin", code=COIN_CODE, trace=trace_coins, given=dict(amount=8)),
    ],
    sections=[
        dict(heading="Why plain recursion is slow (and how the memo fixes it)",
             body="""Plain recursion for stairs, `ways(n) = ways(n - 1) + ways(n - 2)`, calls `ways(n - 2)` from two places, and each of those calls repeats more work below. The call tree doubles at every level, so the time is about O(2^n). For n = 45 that is over a billion calls.

The fix is a dict called a **memo**: before computing `ways(n)`, check whether it is already saved. Each distinct `n` is then computed once, so there are only n distinct calls: O(n).

In Python, `@cache` (from `functools`, already available in the judge) does this for you. Put it on the line above a function and Python stores every result keyed by the arguments. The arguments must be hashable (ints, strings, tuples; not lists).""", visual=1),
        dict(heading="How to pick the meaning of dp[i]",
             body="""Two shapes cover most 1-D problems:

- **"Using the first i items"** (prefix): houses, stairs, decoding a string, word splitting. The answer is `dp[n]`. Size the list `n + 1` so `dp[0]` can mean "nothing yet".
- **"Ending exactly at index i"**: longest increasing subsequence, best subarray sum. The best answer can end anywhere, so the final answer is `max(dp)`.

If your recurrence needs information you did not store (like "was the previous house taken?"), either add that to the meaning or split into cases (see the circular street problem).""", visual=2),
    ],
    complexity="""- **Time = (number of subproblems) x (work per subproblem).** Houses: n subproblems, O(1) each, O(n). Coins: `amount` subproblems, each tries every coin, O(amount x number of coins). Longest increasing subsequence: n subproblems, each looks back over i earlier cells, O(n^2).
- **Space = size of the table**, O(n), or O(1) when you only need the last one or two cells.
- Top-down also uses the call stack, O(n) deep. Python's default limit is about 1000 calls, and in recent Python versions a function wrapped in `@cache` can fail after only a few hundred nested calls. That is a reason to switch to bottom-up for large n (a `RecursionError` is the sign).""",
    interview="""1. "Brute force tries every sequence of choices, which is exponential. But the same subproblems repeat, so this is dynamic programming."
2. State it: "Let dp[i] be the most money from the first i houses." (Always say the meaning out loud.)
3. "The last choice is skip or take house i - 1, so dp[i] = max(dp[i - 1], dp[i - 2] + nums[i - 1]). Base cases dp[0] = 0, dp[1] = nums[0]."
4. "There are n states and each is O(1), so O(n) time and O(n) space. Since I only read the last two cells, I can drop to O(1) space."

Interviewers love hearing the space optimization as a follow-up, after the clear version works.""",
    mistakes=[
        "Coding before writing down what `dp[i]` means. Most DP bugs come from mixing two meanings (\"first i items\" vs \"ending at i\").",
        "Off by one between `dp` indexes and input indexes: with a size `n + 1` table, `dp[i]` is about `nums[i - 1]`.",
        "Forgetting base cases, or setting them wrong (for counting problems `dp[0]` is usually 1: one way to do nothing).",
        "Filling the table in an order where a cell reads something not computed yet.",
        "Returning `dp[n]` when the meaning is \"ending at i\" and the answer is really `max(dp)`.",
        "Using `@cache` on a function whose argument is a list (lists are not hashable). Pass indexes instead.",
        "Trying a greedy rule (biggest coin first) without checking a counterexample.",
    ],
    quiz=[
        dict(q="Plain recursion for stair climbing takes about O(2^n) time. What does adding `@cache` change it to?",
             options=["O(n^2)", "O(n)", "O(log n)", "Still O(2^n), just faster constants"],
             answer=1, explain="There are only n distinct arguments, and each is computed once with O(1) extra work, so O(n)."),
        dict(q="Coins are `[1, 4, 5]`. To fill `dp[a]` (fewest coins for amount a), which cells do you read?",
             options=["Only `dp[a - 1]`", "`dp[a - 1]`, `dp[a - 4]`, `dp[a - 5]` (the ones that exist)", "Every cell `dp[0..a-1]`", "`dp[a + 1]`"],
             answer=1, explain="Ask what the last coin was. If it was c, the rest makes `a - c`, so read `dp[a - c]` for each coin."),
        dict(q="When can you replace the whole `dp` list with two variables?",
             options=["Always", "When `dp[i]` only reads `dp[i - 1]` and `dp[i - 2]`", "When the input is sorted", "Never in Python"],
             answer=1, explain="If each cell looks back at most two cells, older cells are never read again, so you only need to keep two."),
        dict(q="`dp[i]` = length of the longest increasing subsequence that ENDS at index i. Where is the final answer?",
             options=["`dp[0]`", "`dp[n - 1]`", "`max(dp)`", "`sum(dp)`"],
             answer=2, explain="The best subsequence could end anywhere, not necessarily at the last index."),
        dict(q="What is the very first step of the DP recipe?",
             options=["Write the loop", "Pick the base cases", "Write in words what `dp[i]` means", "Draw the final answer"],
             answer=2, explain="The meaning drives everything else: the recurrence, the base cases, the order and where the answer is."),
    ],
    order=[
        "dp-stair-ways", "dp-cheapest-stairs", "dp-street-heist", "dp-best-run-sum", "dp-ring-heist",
        "dp-circular-best-run", "dp-max-product-run", "dp-fewest-coins", "dp-decode-ways", "dp-word-split",
        "dp-longest-rising", "dp-equal-halves", "dp-count-mirror-substrings", "dp-longest-mirror-substring",
    ],
)


# ---------- Random case helpers ----------

def _palin_string(r, lo=1, hi=40):
    n = r.randint(lo, hi)
    s = word(r, n, "abc")
    if r.random() < 0.4 and n > 2:
        i = r.randrange(n)
        half = word(r, r.randint(1, 6), "abcd")
        s = s[:i] + half + half[::-1] + s[i:]
    return s


def _decode_case(r):
    n = r.randint(1, 30)
    alphabet = r.choice(["0123456789", "1122334567890", "12", "1260"])
    return ["".join(r.choice(alphabet) for _ in range(n))]


def _coin_case(r):
    k = r.randint(1, 5)
    coins = sorted(r.sample(range(1, 30), k))
    return [coins, r.randint(0, 300)]


def _word_case(r):
    words = list({word(r, r.randint(1, 4), "ab") for _ in range(r.randint(1, 6))})
    if r.random() < 0.6:
        s = "".join(r.choice(words) for _ in range(r.randint(0, 8)))
        if r.random() < 0.3 and s:
            i = r.randrange(len(s))
            s = s[:i] + r.choice("abc") + s[i + 1:]
    else:
        s = word(r, r.randint(1, 16), "ab")
    return [s, words]


def _partition_case(r):
    n = r.randint(1, 20)
    a = [r.randint(1, 30) for _ in range(n)]
    if r.random() < 0.5 and n >= 2:
        # Make a guaranteed split: add the difference to the lighter side
        a = a + [abs(sum(a[: n // 2]) - sum(a[n // 2:])) or 1]
    return [a]


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="dp-stair-ways",
        title="Ways Up the Staircase",
        difficulty="Easy",
        tags=["Dynamic Programming", "Math"],
        statement="""A staircase has `n` steps. Each move you climb either **1** step or **2** steps. Two climbs are different if their sequences of moves are different (so 1 then 2 is not the same as 2 then 1).

Return the number of different ways to reach the top, step `n`, starting from the ground.""",
        fn="count_ways",
        params=[("n", "int")],
        ret="int",
        examples=[
            dict(args=[3], explain="1+1+1, 1+2, 2+1. Three ways."),
            dict(args=[5], explain="Eight ways, for example 2+2+1, 1+2+2, 2+1+2, 1+1+1+2 and so on."),
        ],
        constraints=["1 <= n <= 45"],
        hints=[
            "Think about the very last move onto step n. What could it have been?",
            "If the last move was 1 step, you were on step n - 1 before it. If it was 2 steps, you were on step n - 2.",
            "So ways(n) = ways(n - 1) + ways(n - 2). Base cases: ways(1) = 1, ways(2) = 2.",
            "Plain recursion repeats work and is too slow for n = 45. Use `@cache`, a list, or two variables.",
        ],
        solution="""class Solution:
    def count_ways(self, n: int) -> int:
        if n <= 2:
            return n
        prev2, prev1 = 1, 2
        for _ in range(3, n + 1):
            prev2, prev1 = prev1, prev1 + prev2
        return prev1
""",
        walkthrough=[
            ["if n <= 2: return n", "Base cases: 1 step has 1 way, 2 steps have 2 ways (1+1 or 2). This also avoids starting the loop for tiny n."],
            ["prev2, prev1 = 1, 2", "These hold ways(i - 2) and ways(i - 1). Right before the loop, i = 3, so they are ways(1) and ways(2)."],
            ["for _ in range(3, n + 1):", "Compute ways(3), ways(4), ... up to ways(n), in order, so the two values we need are always ready. The loop variable is unused, so it is named `_`."],
            ["prev2, prev1 = prev1, prev1 + prev2", "The recurrence ways(i) = ways(i - 1) + ways(i - 2). Python evaluates the right side first, so both new values come from the old ones. The window slides forward by one."],
            ["return prev1", "After the last loop, prev1 holds ways(n)."],
        ],
        approach="""**Define:** `ways(i)` = number of ways to stand on step i. **Last choice:** the final move was 1 step (from i - 1) or 2 steps (from i - 2), and those two groups never overlap, so add them: `ways(i) = ways(i - 1) + ways(i - 2)`. **Base:** ways(1) = 1, ways(2) = 2. **Order:** small i to big i. **Answer:** ways(n).

Same problem three ways:

```python
@cache                                 # top-down
def ways(i):
    return i if i <= 2 else ways(i - 1) + ways(i - 2)

dp = [0, 1, 2] + [0] * (n - 2)         # bottom-up
for i in range(3, n + 1):
    dp[i] = dp[i - 1] + dp[i - 2]
```

and the two-variable loop in the solution (O(1) space). These are the Fibonacci numbers.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[1], note="one step, smallest input"),
            dict(args=[2], note="two steps, second base case"),
            dict(args=[4], note="small n just past the base cases"),
            dict(args=[6], note="small n"),
            dict(args=[10], note="medium n"),
            dict(args=[25], note="larger n"),
            dict(args=[38], note="large n: plain recursion without memo is too slow here"),
            dict(args=[45], note="largest n: needs DP, not plain recursion"),
        ],
        gen=lambda r: [r.randint(1, 45)],
        n_random=6,
        brute="""class Solution:
    def count_ways(self, n):
        # Choose how many 2-steps (k) and where they go among n - k moves
        return sum(comb(n - k, k) for k in range(n // 2 + 1))
""",
        guided=[
            dict(kind="mcq", q="You are standing on step n. What could your LAST move have been?",
                 options=["Only a 1-step move", "A 1-step move from n - 1, or a 2-step move from n - 2", "Any move from any lower step", "A 2-step move from n - 1"],
                 answer=1, explain="Moves are 1 or 2 steps, so the step before the top is n - 1 or n - 2. This 'last choice' question is step 2 of the DP recipe."),
            dict(kind="mcq", q="Every climb to step n ends with either a 1-step or a 2-step move, never both. How do you combine the counts?",
                 options=["Take the max", "Take the min", "Add them", "Multiply them"],
                 answer=2, explain="The two groups of climbs are separate and together cover every climb, so the total is the sum. Counting problems add; min/max problems take min or max."),
            dict(kind="mcq", q="`ways(n) = ways(n - 1) + ways(n - 2)` as plain recursion is very slow for n = 45. Why?",
                 options=["Addition is slow in Python", "The same ways(k) is recomputed many times", "Recursion is always O(n^2)", "The answer is too big for an int"],
                 answer=1, explain="ways(43) is called from ways(45) and from ways(44), and the repeats multiply going down, about 2^n calls. A memo or a loop computes each value once."),
            dict(kind="fill", q="Fill in the base values and the update.",
                 code="if n <= 2:\n    return n\nprev2, prev1 = 1, ___\nfor _ in range(3, n + 1):\n    prev2, prev1 = prev1, ___",
                 blanks=["2", "prev1+prev2|prev2+prev1"], explain="Start with ways(1) = 1 and ways(2) = 2. Each new count is the sum of the previous two."),
        ],
        mistake_hints={"TLE": "Plain recursion recomputes the same steps over and over (about 2^n calls). Add `@cache` above your helper, or fill a list from the bottom up.",
                       "RecursionError": "Deep recursion hit the limit. Write it as a loop instead (bottom-up).",
                       "wrong": "Check the base cases: 1 step has 1 way, 2 steps have 2 ways. And check that you add the two previous counts."},
    ),
    dict(
        id="dp-cheapest-stairs",
        title="Toll Stairs",
        difficulty="Easy",
        tags=["Dynamic Programming", "Array"],
        statement="""Each step of a staircase has a toll: `cost[i]` is what you pay when you leave step `i`. After paying you may climb 1 or 2 steps. You may start on step 0 or step 1 for free.

The top is just past the last step (position `len(cost)`). Return the smallest total toll to reach the top.""",
        fn="min_cost",
        params=[("cost", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[5, 20, 4]], explain="Start on step 0, pay 5, jump 2 to step 2, pay 4, climb to the top. Total 9. Starting on step 1 costs 20."),
            dict(args=[[2, 9, 2, 2, 50, 3, 1]], explain="0 -> 2 -> 3 -> 5 -> top pays 2 + 2 + 2 + 3 = 9. Skipping the 50 is the key."),
            dict(args=[[7, 3]], explain="Start on step 1, pay 3, jump to the top."),
        ],
        constraints=["2 <= len(cost) <= 300", "0 <= cost[i] <= 999"],
        hints=[
            "Let dp[i] be the cheapest way to STAND on position i (before paying its toll). The top is position n.",
            "You arrive at i either from i - 1 (paying cost[i - 1]) or from i - 2 (paying cost[i - 2]).",
            "dp[i] = min(dp[i - 1] + cost[i - 1], dp[i - 2] + cost[i - 2]). Base cases: dp[0] = dp[1] = 0 because you may start there for free.",
        ],
        solution="""class Solution:
    def min_cost(self, cost: List[int]) -> int:
        n = len(cost)
        dp = [0] * (n + 1)
        for i in range(2, n + 1):
            from_one_below = dp[i - 1] + cost[i - 1]
            from_two_below = dp[i - 2] + cost[i - 2]
            dp[i] = min(from_one_below, from_two_below)
        return dp[n]
""",
        walkthrough=[
            ["n = len(cost)", "Number of steps. Position n is the top."],
            ["dp = [0] * (n + 1)", "dp[i] = cheapest total paid to stand on position i. Size n + 1 to include the top. dp[0] and dp[1] stay 0: starting there is free (base cases)."],
            ["for i in range(2, n + 1):", "Left to right, so dp[i - 1] and dp[i - 2] are ready when we need them."],
            ["from_one_below = dp[i - 1] + cost[i - 1]", "Last move was 1 step: stand on i - 1, pay its toll, step up."],
            ["from_two_below = dp[i - 2] + cost[i - 2]", "Last move was 2 steps: stand on i - 2, pay its toll, jump."],
            ["dp[i] = min(from_one_below, from_two_below)", "We want the cheapest, so take the min of the two last choices."],
            ["return dp[n]", "The cheapest way to stand on the top."],
        ],
        approach="""Recipe: **define** dp[i] = cheapest cost to stand on position i. **Last choice:** came from i - 1 or i - 2, paying that step's toll. **Base:** dp[0] = dp[1] = 0. **Order:** left to right. **Answer:** dp[n].

Since dp[i] only reads the two cells before it, you can also keep two variables for O(1) space:

```python
a, b = 0, 0                     # dp[i-2], dp[i-1]
for i in range(2, len(cost) + 1):
    a, b = b, min(b + cost[i - 1], a + cost[i - 2])
return b
```""",
        complexity=["O(n)", "O(n), or O(1) with two variables"],
        tests=[
            dict(args=[[0, 0]], note="two free steps"),
            dict(args=[[1, 100]], note="two steps, start on the cheap one"),
            dict(args=[[100, 1]], note="two steps, start on step 1"),
            dict(args=[[5, 5, 5, 5, 5]], note="all the same toll"),
            dict(args=[[1, 999, 1, 999, 1, 999, 1]], note="alternate to skip every expensive step"),
            dict(args=[[999, 1, 999, 1, 999, 1]], note="start on step 1 and keep jumping by 2"),
            dict(args=[[0, 3, 0, 3, 0]], note="zeros mixed in"),
            dict(args=[[(i * 37) % 1000 for i in range(300)]], note="300 steps: needs O(n), not plain recursion"),
        ],
        gen=lambda r: [ints(r, r.randint(2, 30), 0, 50)],
        brute="""class Solution:
    def min_cost(self, cost):
        # finish[i] = cheapest way from standing on i to the top (pay to leave i), filled from the top down
        n = len(cost)
        finish = [0] * (n + 2)
        for i in range(n - 1, -1, -1):
            finish[i] = cost[i] + min(finish[i + 1], finish[i + 2])
        return min(finish[0], finish[1])
""",
        guided=[
            dict(kind="mcq", q="Which meaning of dp[i] makes the recurrence simplest?",
                 options=["dp[i] = toll of step i", "dp[i] = cheapest total paid to stand on position i", "dp[i] = number of ways to reach i", "dp[i] = cost of the most expensive step so far"],
                 answer=1, explain="A meaning that answers the question for a smaller input (reach position i instead of the top) is what DP needs. Then the answer is dp[n]."),
            dict(kind="mcq", q="What are dp[0] and dp[1]?",
                 options=["cost[0] and cost[1]", "0 and 0", "0 and cost[0]", "1 and 1"],
                 answer=1, explain="You may start on step 0 or step 1 for free, and you only pay when you LEAVE a step."),
            dict(kind="fill", q="Fill in the recurrence.",
                 code="dp[i] = ___(dp[i - 1] + cost[i - 1], dp[i - 2] + cost[___])",
                 blanks=["min", "i-2"], explain="Cheapest of: come from one below (pay its toll) or from two below (pay that toll)."),
        ],
        mistake_hints={"IndexError": "With a list of size n + 1, `cost[i - 1]` and `cost[i - 2]` are valid for i from 2 to n. Check your range.",
                       "wrong": "The top is position n (one past the last step), and you start free on step 0 OR step 1. Do not add cost[n].",
                       "TLE": "Plain recursion tries every path. Store results with `@cache` or a list.",
                       "RecursionError": "Recursion hundreds of levels deep is too much for `@cache` in this Python. Fill the dp list with a loop instead."},
    ),
    dict(
        id="dp-street-heist",
        title="Non-Adjacent Donation Pickup",
        difficulty="Medium",
        tags=["Dynamic Programming", "Array"],
        statement="""A volunteer collects donation boxes from houses along a street. House `i` has `nums[i]` dollars. Neighbors share a group chat, so if two **adjacent** houses are visited the volunteer gets reported.

Return the largest total the volunteer can collect without visiting two adjacent houses.""",
        fn="rob",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[3, 8, 4, 2, 9, 5]], explain="Visit the houses with 8 and 9 (positions 1 and 4). Total 17."),
            dict(args=[[6, 1, 1, 6]], explain="Visit the first and last house: 12."),
            dict(args=[[4]], explain="Only one house."),
        ],
        constraints=["1 <= len(nums) <= 100", "0 <= nums[i] <= 400"],
        hints=[
            "Greedy rules like 'take every other house' or 'take the biggest first' fail. Try them on [6, 1, 1, 6] and [2, 9, 8, 1].",
            "Look at the last house. Either you skip it or you take it.",
            "Let dp[i] be the best from the first i houses. Skip house i-1: dp[i - 1]. Take it: dp[i - 2] + nums[i - 1].",
            "Only two earlier cells are read, so two variables are enough.",
        ],
        solution="""class Solution:
    def rob(self, nums: List[int]) -> int:
        prev2, prev1 = 0, 0
        for x in nums:
            take = prev2 + x
            skip = prev1
            prev2, prev1 = prev1, max(take, skip)
        return prev1
""",
        walkthrough=[
            ["prev2, prev1 = 0, 0", "These are dp[i - 2] and dp[i - 1]: the best totals from the first i - 2 and first i - 1 houses. Before any house, both are 0 (base case: no houses, no money)."],
            ["for x in nums:", "Handle the houses left to right. x is the house we are deciding about."],
            ["take = prev2 + x", "Take this house: the neighbor before it is off limits, so add x to the best that ends two houses back."],
            ["skip = prev1", "Skip this house: the best is whatever we had from all earlier houses."],
            ["prev2, prev1 = prev1, max(take, skip)", "The new dp value is the better choice. Slide the window: old prev1 becomes prev2. Both are updated at once from the old values."],
            ["return prev1", "After the last house, prev1 is the best for the whole street."],
        ],
        approach="""This is the lesson's example. **Define** dp[i] = the most from the first i houses. **Last choice:** skip house i-1 (`dp[i - 1]`) or take it (`dp[i - 2] + nums[i - 1]`). **Base:** dp[0] = 0. **Order:** left to right. **Answer:** dp[n].

Top-down version first, if that is easier to think about:

```python
@cache
def best(i):                      # best from the first i houses
    if i <= 0:
        return 0
    return max(best(i - 1), best(i - 2) + nums[i - 1])
return best(len(nums))
```

The solution is the space-optimized bottom-up version.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[0]], note="single house with nothing"),
            dict(args=[[5, 9]], note="two houses, take the bigger"),
            dict(args=[[9, 5]], note="two houses, bigger first"),
            dict(args=[[2, 9, 8, 1]], note="greedy biggest-first fails here"),
            dict(args=[[0, 0, 0, 0]], note="all zeros"),
            dict(args=[[7, 7, 7, 7, 7]], note="all equal, odd length"),
            dict(args=[[1, 2, 3, 1]], note="classic alternating pick"),
            dict(args=[[400] * 100], note="largest input, all max values"),
            dict(args=[[(i * 53) % 401 for i in range(100)]], note="100 houses: plain recursion would time out"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 25), 0, 50)],
        brute="""class Solution:
    def rob(self, nums):
        n = len(nums)
        @cache
        def go(i):
            # best total from houses i..n-1
            if i >= n:
                return 0
            return max(go(i + 1), nums[i] + go(i + 2))
        return go(0)
""",
        guided=[
            dict(kind="mcq", q="Does 'take every other house, starting at 0' always work?",
                 options=["Yes, always", "No: for [6, 1, 1, 6] the best is 12 but positions 0 and 2 give 7", "Only when the length is even", "Only when all values are positive"],
                 answer=1, explain="Sometimes you skip two houses in a row. That is why we need to try both choices at each house, which DP does efficiently."),
            dict(kind="mcq", q="dp[i] = most money from the first i houses. If you TAKE house i-1, which earlier answer do you build on?",
                 options=["dp[i - 1]", "dp[i - 2]", "dp[i - 3]", "dp[0]"],
                 answer=1, explain="Taking house i-1 bans house i-2, so the best you can add to is the best from the first i - 2 houses."),
            dict(kind="fill", q="Fill in the two choices.",
                 code="for x in nums:\n    take = ___ + x\n    skip = ___\n    prev2, prev1 = prev1, max(take, skip)",
                 blanks=["prev2", "prev1"], explain="prev2 is dp[i - 2] (safe to add x to). prev1 is dp[i - 1] (skip this house)."),
        ],
        mistake_hints={"wrong": "Check the 'take' option: it must use the best from TWO houses back (prev2), not one back. And update both variables at once.",
                       "IndexError": "If you use a dp list, handle a single house: dp[1] = nums[0] needs at least one house, and nums[1] may not exist.",
                       "TLE": "Trying every subset is exponential. Use dp: each house is decided once from two stored values."},
    ),
    dict(
        id="dp-ring-heist",
        title="Donation Pickup on a Cul-de-sac",
        difficulty="Medium",
        tags=["Dynamic Programming", "Array"],
        statement="""Same rules as the street pickup (no two adjacent houses), but now the houses sit in a **circle**: the first house and the last house are neighbors too.

Given `nums`, where `nums[i]` is the money at house `i`, return the largest total you can collect.""",
        fn="rob_ring",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[4, 2, 5]], explain="Houses 0 and 2 are neighbors in a circle, so you can only take one house. Best: 5."),
            dict(args=[[2, 6, 3, 1, 7]], explain="Take 6 and 7 (positions 1 and 4). Total 13. 2 + 3 + 7 is not allowed since 7 and 2 are neighbors."),
            dict(args=[[8]], explain="One house: take it."),
        ],
        constraints=["1 <= len(nums) <= 100", "0 <= nums[i] <= 1000"],
        hints=[
            "The circle only adds one new rule: you cannot take both the first and the last house.",
            "So at least one of them is skipped. Split into two cases.",
            "Case A: ignore the last house (solve the straight street on nums[:-1]). Case B: ignore the first house (nums[1:]). Answer = max of the two. Watch out for a single house.",
        ],
        solution="""class Solution:
    def rob_ring(self, nums: List[int]) -> int:
        if len(nums) == 1:
            return nums[0]

        def line(houses):
            prev2, prev1 = 0, 0
            for x in houses:
                prev2, prev1 = prev1, max(prev1, prev2 + x)
            return prev1

        return max(line(nums[:-1]), line(nums[1:]))
""",
        walkthrough=[
            ["if len(nums) == 1: return nums[0]", "With one house, both slices below would be empty and give 0. A single house has no neighbor, so take it."],
            ["def line(houses):", "The straight street solution from the previous problem, as a helper."],
            ["prev2, prev1 = 0, 0", "dp[i - 2] and dp[i - 1], starting from 'no houses'."],
            ["prev2, prev1 = prev1, max(prev1, prev2 + x)", "Skip x (keep prev1) or take x (prev2 + x). Slide the window."],
            ["return max(line(nums[:-1]), line(nums[1:]))", "First and last can't both be taken. Case 1 drops the last house, case 2 drops the first. Every valid plan fits one of the cases, so the max is the answer."],
        ],
        approach="""A circle breaks the left-to-right order because the last choice depends on the first. Instead of adding that information to the state, **split into cases**: either the first house is not used (solve `nums[1:]` as a line) or the last house is not used (solve `nums[:-1]`). Each case is the plain line problem. Return the larger one.""",
        complexity=["O(n)", "O(n) for the slices (O(1) if you pass index ranges instead)"],
        tests=[
            dict(args=[[0]], note="single house, zero money"),
            dict(args=[[3, 9]], note="two houses are neighbors both ways"),
            dict(args=[[5, 5, 5]], note="three houses form a triangle, only one can be taken"),
            dict(args=[[10, 1, 1, 10]], note="first and last are the best but are neighbors"),
            dict(args=[[1, 2, 3, 1]], note="take the middle pair positions 0 and 2"),
            dict(args=[[0, 0, 0, 0, 0]], note="all zeros"),
            dict(args=[[9, 1, 1, 9, 1, 1, 9]], note="three big houses, first and last clash"),
            dict(args=[[(i * 97) % 1001 for i in range(100)]], note="largest size"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 20), 0, 40)],
        brute="""class Solution:
    def rob_ring(self, nums):
        n = len(nums)
        @cache
        def go(i, took_first):
            if i >= n:
                return 0
            best = go(i + 1, took_first)
            if not (took_first and i == n - 1):
                best = max(best, nums[i] + go(i + 2, took_first or i == 0))
            return best
        return go(0, False)
""",
        mistake_hints={"wrong": "Did you handle a single house? Both slices are empty then. Also make sure you drop the first house in one case and the last in the other.",
                       "IndexError": "Check the one-house case before slicing."},
    ),
    dict(
        id="dp-longest-mirror-substring",
        title="Longest Mirror Stretch",
        difficulty="Medium",
        tags=["Dynamic Programming", "String", "Two Pointers"],
        statement="""A **mirror stretch** of a string is a contiguous piece of it that reads the same forward and backward (a palindrome substring).

Given `s`, return its longest mirror stretch. If several have the same maximum length, return the one that **starts earliest**.""",
        fn="longest_mirror",
        params=[("s", "str")],
        ret="str",
        examples=[
            dict(args=["xabacdy"], explain="\"aba\" has length 3. No longer palindrome exists."),
            dict(args=["kayakz"], explain="\"kayak\" reads the same both ways."),
            dict(args=["abcd"], explain="Every single letter is a palindrome. All have length 1, so return the earliest: \"a\"."),
        ],
        constraints=["1 <= len(s) <= 1000", "`s` has lowercase letters and digits."],
        hints=[
            "Checking every substring is O(n^2) substrings times O(n) to check each: O(n^3).",
            "A palindrome grows from its middle. If s[l..r] is a palindrome and s[l-1] == s[r+1], then s[l-1..r+1] is too.",
            "Try every center: each character (odd length) and each gap between two characters (even length). Expand outward while the ends match.",
            "Only replace the best when you find something strictly longer, so ties keep the earliest start.",
        ],
        solution="""class Solution:
    def longest_mirror(self, s: str) -> str:
        n = len(s)
        best_start, best_len = 0, 0
        for center in range(n):
            for left, right in ((center, center), (center, center + 1)):
                while left >= 0 and right < n and s[left] == s[right]:
                    left -= 1
                    right += 1
                length = right - left - 1
                if length > best_len:
                    best_start, best_len = left + 1, length
        return s[best_start:best_start + best_len]
""",
        walkthrough=[
            ["best_start, best_len = 0, 0", "Where the best palindrome so far starts, and how long it is."],
            ["for center in range(n):", "Every palindrome has a middle. Try each position as the middle, left to right."],
            ["for left, right in ((center, center), (center, center + 1)):", "Two kinds of middle: one letter (odd length, like 'aba') or the gap between two letters (even length, like 'abba')."],
            ["while left >= 0 and right < n and s[left] == s[right]:", "Stay inside the string and keep going while the two ends match."],
            ["left -= 1; right += 1", "Grow the palindrome one letter on each side."],
            ["length = right - left - 1", "The loop stopped one step too far on each side, so the palindrome is s[left+1 .. right-1], which has right - left - 1 letters."],
            ["if length > best_len:", "Strictly longer only, so an equal length found later (which starts later) does not replace the earlier one."],
            ["return s[best_start:best_start + best_len]", "Slice out the winner."],
        ],
        approach="""**DP view:** let `pal[i][j]` be True when `s[i..j]` is a palindrome. Then `pal[i][j] = s[i] == s[j] and pal[i + 1][j - 1]`: a palindrome is a palindrome with matching letters wrapped around it. That table is O(n^2) time and O(n^2) space (see the next problem, which fills it).

**Expand around center** uses the same recurrence in the other direction: start from the smallest palindromes (one letter, or two equal letters) and wrap matching letters around them. There are 2n - 1 centers and each expands at most n times: O(n^2) time, but only O(1) space. This is the version interviewers expect.""",
        complexity=["O(n^2)", "O(1)"],
        tests=[
            dict(args=["a"], note="single character"),
            dict(args=["aa"], note="two equal letters: even length palindrome"),
            dict(args=["ab"], note="two different letters: tie, earliest wins"),
            dict(args=["aaaa"], note="all the same letter"),
            dict(args=["abba"], note="whole string, even length"),
            dict(args=["abcbaxyzzyx"], note="two candidates of length 5 and 6, longer wins"),
            dict(args=["abaxcdc"], note="two length-3 palindromes, earliest start wins"),
            dict(args=["12321abc"], note="digits"),
            dict(args=["ab" * 100], note="long alternating string"),
            dict(args=["q" * 150 + "w" + "q" * 149], note="long string with a big palindrome around one odd letter"),
        ],
        gen=lambda r: [_palin_string(r, 1, 40)],
        brute="""class Solution:
    def longest_mirror(self, s):
        n = len(s)
        for length in range(n, 0, -1):
            for i in range(n - length + 1):
                t = s[i:i + length]
                if t == t[::-1]:
                    return t
        return ""
""",
        mistake_hints={"wrong": "Remember both odd and even centers. For ties, only replace the best on a strictly longer palindrome. After the expand loop, the palindrome is s[left+1:right].",
                       "TLE": "Checking all substrings with slicing is O(n^3). Expand around each center instead (O(n^2))."},
    ),
    dict(
        id="dp-count-mirror-substrings",
        title="Count Mirror Stretches",
        difficulty="Medium",
        tags=["Dynamic Programming", "String"],
        statement="""Return how many contiguous pieces of `s` read the same forward and backward. Pieces at different positions count separately, even if they contain the same letters.""",
        fn="count_mirrors",
        params=[("s", "str")],
        ret="int",
        examples=[
            dict(args=["xyz"], explain="Only the single letters: 3."),
            dict(args=["aab"], explain="\"a\", \"a\", \"b\" and \"aa\": 4."),
            dict(args=["abab"], explain="Four single letters, plus \"aba\" and \"bab\": 6."),
        ],
        constraints=["1 <= len(s) <= 1000", "`s` has lowercase letters."],
        hints=[
            "Every single letter counts. What makes a longer piece a palindrome?",
            "s[i..j] is a palindrome exactly when s[i] == s[j] and the inside s[i+1..j-1] is a palindrome (or the inside is empty or one letter).",
            "Store pal[i][j] in a table. To read pal[i + 1][j - 1] first, loop i from right to left.",
        ],
        solution="""class Solution:
    def count_mirrors(self, s: str) -> int:
        n = len(s)
        pal = [[False] * n for _ in range(n)]
        count = 0
        for i in range(n - 1, -1, -1):
            for j in range(i, n):
                if s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1]):
                    pal[i][j] = True
                    count += 1
        return count
""",
        walkthrough=[
            ["pal = [[False] * n for _ in range(n)]", "pal[i][j] will be True when s[i..j] (both ends included) is a palindrome. Build rows with a comprehension so each row is a separate list."],
            ["for i in range(n - 1, -1, -1):", "Start positions from right to left. pal[i][j] reads row i + 1, so row i + 1 must already be done."],
            ["for j in range(i, n):", "End positions at or after the start."],
            ["if s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1]):", "The recurrence. Ends must match, and the inside must be a palindrome. If j - i < 2 the inside is empty or one letter, which always counts (these are the base cases)."],
            ["pal[i][j] = True; count += 1", "Record it for longer pieces that wrap around this one, and count it."],
            ["return count", "Every palindromic piece was counted exactly once, at its own (i, j)."],
        ],
        approach="""This is an interval DP: the state is a range `[i, j]`. **Define** pal[i][j] = is s[i..j] a palindrome. **Recurrence:** `s[i] == s[j] and pal[i + 1][j - 1]`. **Base:** length 1 and 2 (inside is empty). **Order:** i from right to left so the row below is ready. **Answer:** count the True cells.

Alternative with O(1) space: expand around each of the 2n - 1 centers and add 1 for every successful expansion.""",
        complexity=["O(n^2)", "O(n^2)"],
        tests=[
            dict(args=["a"], note="single letter"),
            dict(args=["aa"], note="two equal letters"),
            dict(args=["ab"], note="two different letters"),
            dict(args=["aaaa"], note="all the same: every piece counts (10)"),
            dict(args=["abcd"], note="no repeats: only single letters"),
            dict(args=["racecar"], note="odd palindrome"),
            dict(args=["abba"], note="even palindrome"),
            dict(args=["a" * 300], note="long run of one letter: 45150 pieces"),
        ],
        gen=lambda r: [_palin_string(r, 1, 40)],
        brute="""class Solution:
    def count_mirrors(self, s):
        n = len(s)
        total = 0
        for i in range(n):
            for j in range(i + 1, n + 1):
                t = s[i:j]
                if t == t[::-1]:
                    total += 1
        return total
""",
        mistake_hints={"wrong": "Fill the table so pal[i + 1][j - 1] is computed before pal[i][j] (i from right to left). Single letters and equal pairs are base cases.",
                       "IndexError": "Only read pal[i + 1][j - 1] when j - i >= 2. Put that check first so `or` short-circuits."},
    ),
    dict(
        id="dp-decode-ways",
        title="Decoding a Number Message",
        difficulty="Medium",
        tags=["Dynamic Programming", "String"],
        statement="""A message of capital letters was encoded by writing each letter as its position in the alphabet: A as `1`, B as `2`, ..., Z as `26`, with no separators. So `"BAZ"` becomes `"2126"`.

Given the digit string `s`, return how many different letter messages could have produced it. A piece like `"06"` is **not** valid (codes never start with 0). If no message works, return 0.""",
        fn="count_decodings",
        params=[("s", "str")],
        ret="int",
        examples=[
            dict(args=["124"], explain="1 2 4 (ABD), 12 4 (LD), 1 24 (AX). Three ways."),
            dict(args=["2101"], explain="Only 2 10 1 (BJA). The 0 must pair with the 1 before it."),
            dict(args=["30"], explain="\"30\" is not a letter and \"0\" alone is not either. Zero ways."),
        ],
        constraints=["1 <= len(s) <= 100", "`s` contains only digits and may start with 0."],
        hints=[
            "Look at the end of the string. The last letter used either one digit or two digits.",
            "Let dp[i] = number of ways to decode the first i characters. One-digit ending: allowed if that digit is not 0. Two-digit ending: allowed if the two digits form 10..26.",
            "dp[0] = 1: the empty prefix has exactly one decoding (do nothing). That makes the counts add up correctly.",
        ],
        solution="""class Solution:
    def count_decodings(self, s: str) -> int:
        n = len(s)
        dp = [0] * (n + 1)
        dp[0] = 1
        for i in range(1, n + 1):
            if s[i - 1] != "0":
                dp[i] += dp[i - 1]
            if i >= 2 and 10 <= int(s[i - 2:i]) <= 26:
                dp[i] += dp[i - 2]
        return dp[n]
""",
        walkthrough=[
            ["dp = [0] * (n + 1)", "dp[i] = number of ways to decode the first i digits, s[:i]."],
            ["dp[0] = 1", "Base case: there is one way to decode nothing. Without this, the first real count would be 0 and everything would stay 0."],
            ["for i in range(1, n + 1):", "Prefixes from short to long, so dp[i - 1] and dp[i - 2] are ready."],
            ["if s[i - 1] != \"0\": dp[i] += dp[i - 1]", "Last letter is the single digit s[i - 1]. Valid unless it is 0. Every decoding of the first i - 1 digits extends this way."],
            ["if i >= 2 and 10 <= int(s[i - 2:i]) <= 26:", "Last letter is the two digits s[i-2:i]. It must be 10..26. Values like '05' turn into 5, which fails the >= 10 check, so leading zeros are rejected automatically."],
            ["dp[i] += dp[i - 2]", "Every decoding of the first i - 2 digits extends with this two-digit letter. The two cases never overlap, so we add."],
            ["return dp[n]", "Ways to decode the whole string."],
        ],
        approach="""A counting DP shaped like stair climbing, with conditions on each step. **Define** dp[i] = ways to decode `s[:i]`. **Last choice:** the last letter used 1 digit (allowed if it is not 0) or 2 digits (allowed if 10..26). **Base:** dp[0] = 1. **Order:** left to right. **Answer:** dp[n].

Top-down version:

```python
@cache
def ways(i):                        # ways to decode s[i:]
    if i == len(s): return 1
    if s[i] == "0": return 0
    total = ways(i + 1)
    if i + 1 < len(s) and int(s[i:i + 2]) <= 26:
        total += ways(i + 2)
    return total
```""",
        complexity=["O(n)", "O(n), or O(1) with two variables"],
        tests=[
            dict(args=["0"], note="a lone zero has no decoding"),
            dict(args=["7"], note="single digit"),
            dict(args=["10"], note="zero must pair with the 1"),
            dict(args=["100"], note="second zero cannot be decoded"),
            dict(args=["27"], note="27 is too big for one letter"),
            dict(args=["2611055971756562"], note="mixed digits with a 10 inside"),
            dict(args=["1" * 40], note="many ones: Fibonacci-sized count"),
            dict(args=["1" * 100], note="longest input: plain recursion would time out"),
            dict(args=["01"], note="leading zero"),
            dict(args=["226"], note="three digits, two two-digit options"),
        ],
        gen=_decode_case,
        brute="""class Solution:
    def count_decodings(self, s):
        n = len(s)
        @cache
        def ways(i):
            if i == n:
                return 1
            if s[i] == "0":
                return 0
            total = ways(i + 1)
            if i + 1 < n and int(s[i:i + 2]) <= 26:
                total += ways(i + 2)
            return total
        return ways(0)
""",
        mistake_hints={"wrong": "Zeros are the trap: a 0 can never be a letter on its own, and '0X' is never a two-digit letter. Also check dp[0] = 1.",
                       "TLE": "Use dp (or `@cache`) so each prefix is counted once.",
                       "ValueError": "int('') fails: only slice two digits when i >= 2."},
    ),
    dict(
        id="dp-fewest-coins",
        title="Fewest Coins for Exact Change",
        difficulty="Medium",
        tags=["Dynamic Programming", "Array", "BFS"],
        statement="""A cashier has an unlimited supply of each coin value in `coins`. Return the **fewest** coins that add up to exactly `amount`. If it cannot be done, return `-1`.""",
        fn="fewest_coins",
        params=[("coins", "List[int]"), ("amount", "int")],
        ret="int",
        examples=[
            dict(args=[[1, 4, 5], 13], explain="5 + 4 + 4 = 13 with 3 coins. Greedy (5 + 5 + 1 + 1 + 1) uses 5."),
            dict(args=[[3, 5], 7], explain="No combination of 3s and 5s makes 7."),
            dict(args=[[2], 0], explain="Zero coins make 0."),
        ],
        constraints=["1 <= len(coins) <= 12", "1 <= coins[i] <= 10^4, all different", "0 <= amount <= 300"],
        hints=[
            "Greedy (largest coin first) fails. Try coins [1, 4, 5] and amount 8.",
            "Ask about the last coin. If the last coin was c, the rest of the coins make amount - c, and they should use as few coins as possible too.",
            "dp[a] = fewest coins for amount a. dp[a] = min over coins c <= a of dp[a - c] + 1. dp[0] = 0, and start the rest at infinity.",
        ],
        solution="""class Solution:
    def fewest_coins(self, coins: List[int], amount: int) -> int:
        INF = float("inf")
        dp = [0] + [INF] * amount
        for a in range(1, amount + 1):
            for c in coins:
                if c <= a and dp[a - c] + 1 < dp[a]:
                    dp[a] = dp[a - c] + 1
        return dp[amount] if dp[amount] != INF else -1
""",
        walkthrough=[
            ["INF = float(\"inf\")", "Infinity stands for 'impossible so far'. Any real count is smaller, and inf + 1 is still inf, so impossible amounts never win a min."],
            ["dp = [0] + [INF] * amount", "dp[a] = fewest coins that make exactly a. Base case dp[0] = 0. The list has amount + 1 cells."],
            ["for a in range(1, amount + 1):", "Small amounts first, so dp[a - c] is final when we read it."],
            ["for c in coins:", "Try each coin as the LAST coin."],
            ["if c <= a and dp[a - c] + 1 < dp[a]:", "The coin must fit. Using it costs 1 coin plus the best way to make the rest, a - c. Keep it if it beats what we have."],
            ["dp[a] = dp[a - c] + 1", "Record the better count."],
            ["return dp[amount] if dp[amount] != INF else -1", "Still infinity means no combination works, which the problem wants as -1."],
        ],
        approach="""**Define** dp[a] = fewest coins summing to a. **Last choice:** the last coin c, leaving `a - c`. **Recurrence:** `dp[a] = min(dp[a - c] + 1 for c in coins if c <= a)`. **Base:** dp[0] = 0, everything else infinity. **Order:** a from 1 up. **Answer:** dp[amount], or -1 if it stayed infinity.

Another way to see it: amounts are nodes, each coin is an edge, and you want the shortest path from 0 to amount. Breadth-first search gives the same answer.""",
        complexity=["O(amount x len(coins))", "O(amount)"],
        tests=[
            dict(args=[[1], 0], note="amount zero"),
            dict(args=[[2], 3], note="impossible with one coin"),
            dict(args=[[7], 7], note="one coin exactly"),
            dict(args=[[1, 4, 5], 8], note="greedy fails: 4 + 4 beats 5 + 1 + 1 + 1"),
            dict(args=[[5, 10], 3], note="amount smaller than every coin"),
            dict(args=[[3, 7], 11], note="impossible amount between possible ones"),
            dict(args=[[10000], 300], note="coin bigger than the amount"),
            dict(args=[[1, 6, 13, 29], 300], note="large amount: plain recursion without a memo times out"),
            dict(args=[[37, 11, 23, 5], 297], note="large amount with unsorted coins"),
        ],
        gen=_coin_case,
        brute="""class Solution:
    def fewest_coins(self, coins, amount):
        # Breadth-first search: level k holds the amounts reachable with k coins
        seen = {0}
        frontier = [0]
        steps = 0
        while frontier:
            if amount in seen:
                return steps
            nxt = []
            for a in frontier:
                for c in coins:
                    b = a + c
                    if b <= amount and b not in seen:
                        seen.add(b)
                        nxt.append(b)
            frontier = nxt
            steps += 1
            if amount in seen:
                return steps
        return 0 if amount == 0 else -1
""",
        mistake_hints={"wrong": "Greedy (biggest coin first) gives wrong answers. Try every coin as the last coin. Also return -1 when dp[amount] is still infinity, and 0 when amount is 0.",
                       "TLE": "Plain recursion over amounts repeats work. Fill dp from 0 up to amount.",
                       "RecursionError": "A recursive solution goes amount levels deep. Switch to the bottom-up loop."},
    ),
    dict(
        id="dp-max-product-run",
        title="Biggest Product of a Contiguous Run",
        difficulty="Medium",
        tags=["Dynamic Programming", "Array"],
        statement="""Given a list of integers `nums`, find the contiguous non-empty piece (subarray) whose product is as large as possible, and return that product.""",
        fn="max_product",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[3, -1, 4, 2]], explain="[4, 2] gives 8. Including -1 would make it negative."),
            dict(args=[[-2, 5, -3]], explain="The whole list: -2 x 5 x -3 = 30. Two negatives cancel."),
            dict(args=[[-4, 0, -1]], explain="0 is the best: every other run is negative."),
        ],
        constraints=["1 <= len(nums) <= 2000", "-10 <= nums[i] <= 10", "The answer fits in a normal integer (Python has no overflow anyway)."],
        hints=[
            "With sums, you keep 'the best sum ending here'. Why is that not enough for products?",
            "A very negative product can become the biggest after one more negative number.",
            "Track both the largest and the smallest product ending at each index. The new ones come from x, x * old_max, and x * old_min.",
        ],
        solution="""class Solution:
    def max_product(self, nums: List[int]) -> int:
        best = cur_max = cur_min = nums[0]
        for x in nums[1:]:
            options = (x, x * cur_max, x * cur_min)
            cur_max = max(options)
            cur_min = min(options)
            best = max(best, cur_max)
        return best
""",
        walkthrough=[
            ["best = cur_max = cur_min = nums[0]", "cur_max / cur_min = largest and smallest product of a run that ENDS at the current index. With one number both are that number."],
            ["for x in nums[1:]:", "Extend to each next index."],
            ["options = (x, x * cur_max, x * cur_min)", "A run ending at x either starts fresh at x, or extends the previous best run, or extends the previous worst run (worst times a negative can become the best)."],
            ["cur_max = max(options); cur_min = min(options)", "Both are computed from the same old values (stored in `options`), so updating cur_max first does not spoil cur_min."],
            ["best = max(best, cur_max)", "The answer can end anywhere, so keep the best seen at any index."],
            ["return best", "Largest product of any run."],
        ],
        approach="""A DP where each state needs **two** numbers. **Define** for each i: `hi[i]` = largest product of a run ending at i, `lo[i]` = smallest. **Recurrence:** both come from `nums[i]`, `nums[i] * hi[i - 1]`, `nums[i] * lo[i - 1]`. **Answer:** max of all `hi[i]`. Only the previous index is read, so keep two variables.

Why the min? Because a negative times a negative is positive: the smallest product so far is one negative number away from being the largest. A zero resets both, which the 'start fresh at x' option handles.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[-5]], note="single negative number"),
            dict(args=[[0]], note="single zero"),
            dict(args=[[-1, -1]], note="two negatives make a positive"),
            dict(args=[[2, 3, 0, 4]], note="zero splits the list"),
            dict(args=[[-2, 0, -1]], note="negatives separated by zero"),
            dict(args=[[2, -5, -2, -4, 3]], note="choose which negatives to include"),
            dict(args=[[1, 1, 1, 1]], note="all ones"),
            dict(args=[[-3, -3, -3]], note="odd count of negatives"),
            dict(args=[[2] * 30 + [-1] + [3] * 20], note="long run, the negative splits it"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 30), -5, 5)],
        brute="""class Solution:
    def max_product(self, nums):
        best = nums[0]
        for i in range(len(nums)):
            p = 1
            for j in range(i, len(nums)):
                p *= nums[j]
                best = max(best, p)
        return best
""",
        mistake_hints={"wrong": "Track the minimum product too: a negative times the most negative product can become the maximum. Compute both new values from the OLD max and min.",
                       "TLE": "Trying all subarrays is O(n^2). Keep the max and min product ending at each index."},
    ),
    dict(
        id="dp-word-split",
        title="Split Text into Dictionary Words",
        difficulty="Medium",
        tags=["Dynamic Programming", "String", "Hash Set"],
        statement="""Given a string `s` with no spaces and a list of dictionary `words`, return `True` if `s` can be cut into pieces where every piece is a word from the list. Words can be used more than once.""",
        fn="can_split",
        params=[("s", "str"), ("words", "List[str]")],
        ret="bool",
        examples=[
            dict(args=["datascience", ["data", "science", "sci"]], explain="\"data\" + \"science\"."),
            dict(args=["pineapplepen", ["pine", "apple", "pen", "pineapple"]], explain="\"pine\" + \"apple\" + \"pen\" works (so does \"pineapple\" + \"pen\")."),
            dict(args=["catsandog", ["cats", "dog", "sand", "and", "cat"]], explain="Every way to start runs into the leftover \"og\", which is not a word."),
        ],
        constraints=["0 <= len(s) <= 300", "1 <= len(words) <= 100", "1 <= len(words[i]) <= 20", "Only lowercase letters."],
        hints=[
            "Look at the last word in a valid split. It is some suffix of s, and what is before it must also be splittable.",
            "Let dp[i] = True when the first i letters can be split. dp[0] = True (empty string).",
            "dp[i] is True if some j < i has dp[j] True and s[j:i] in the word set.",
        ],
        solution="""class Solution:
    def can_split(self, s: str, words: List[str]) -> bool:
        word_set = set(words)
        n = len(s)
        dp = [False] * (n + 1)
        dp[0] = True
        for i in range(1, n + 1):
            for j in range(i):
                if dp[j] and s[j:i] in word_set:
                    dp[i] = True
                    break
        return dp[n]
""",
        walkthrough=[
            ["word_set = set(words)", "A set makes `piece in word_set` an O(1) average check instead of scanning the list."],
            ["dp = [False] * (n + 1)", "dp[i] = can the first i letters, s[:i], be split into words?"],
            ["dp[0] = True", "Base case: the empty prefix is trivially split (zero words)."],
            ["for i in range(1, n + 1):", "Prefixes from short to long."],
            ["for j in range(i):", "j is where the LAST word starts. The last word is s[j:i]."],
            ["if dp[j] and s[j:i] in word_set:", "The part before must be splittable, and the last piece must be a word. Checking dp[j] first skips the slice when it can't help."],
            ["dp[i] = True; break", "One valid split is enough, stop looking."],
            ["return dp[n]", "Can the whole string be split?"],
        ],
        approach="""A boolean DP. **Define** dp[i] = s[:i] can be split. **Last choice:** where the last word starts (j). **Recurrence:** `dp[i] = any(dp[j] and s[j:i] in words for j < i)`. **Base:** dp[0] = True. **Answer:** dp[n].

Plain recursion ("try each word at the front, recurse on the rest") is exponential on inputs like `"aaaa...ab"` with words `a, aa, aaa`, because the same suffix is retried many times. A memo on the start index or this table fixes it.""",
        complexity=["O(n^2 x L) where L is the slice length (O(n^3) worst case)", "O(n + total size of the words)"],
        tests=[
            dict(args=["", ["a"]], note="empty string can always be split"),
            dict(args=["a", ["a"]], note="single letter word"),
            dict(args=["a", ["b"]], note="single letter, no match"),
            dict(args=["aaaa", ["aa"]], note="same word repeated"),
            dict(args=["aaa", ["aa"]], note="odd length cannot be made of 'aa'"),
            dict(args=["abcd", ["a", "abc", "b", "cd"]], note="needs the right cut, not the longest word"),
            dict(args=["a" * 150 + "b", ["a", "aa", "aaa", "aaaa"]], note="no split exists: plain recursion explodes here"),
            dict(args=["ab" * 100, ["ab", "aba", "b"]], note="long string with overlapping words"),
        ],
        gen=_word_case,
        brute="""class Solution:
    def can_split(self, s, words):
        @cache
        def ok(i):
            if i == len(s):
                return True
            return any(s.startswith(w, i) and ok(i + len(w)) for w in words)
        return ok(0)
""",
        mistake_hints={"TLE": "Recursion that retries the same suffix is exponential. Memoize on the start index, or fill dp[i] for prefixes.",
                       "wrong": "dp[0] must be True. And the last word is s[j:i] where dp[j] is True, not just any substring that is a word."},
    ),
    dict(
        id="dp-longest-rising",
        title="Longest Rising Subsequence",
        difficulty="Medium",
        tags=["Dynamic Programming", "Array", "Binary Search"],
        statement="""A **subsequence** keeps some elements of a list in their original order (they don't have to be next to each other). It is **strictly rising** if each kept element is bigger than the one before.

Return the length of the longest strictly rising subsequence of `nums`.""",
        fn="longest_rising",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[5, 1, 6, 2, 3, 9, 4]], explain="1, 2, 3, 4 (or 1, 2, 3, 9) has length 4."),
            dict(args=[[4, 4, 4]], explain="Equal values don't count as rising. Length 1."),
            dict(args=[[1, 3, 2, 4]], explain="1, 3, 4 or 1, 2, 4: length 3."),
        ],
        constraints=["1 <= len(nums) <= 300", "-10^4 <= nums[i] <= 10^4"],
        hints=[
            "'Using the first i items' does not work well here, because you need to know the last value taken. Try 'ending at i' instead.",
            "Let dp[i] = length of the longest rising subsequence that ENDS with nums[i].",
            "dp[i] = 1 + max(dp[j] for j < i with nums[j] < nums[i]), or 1 if there is no such j. The answer is max(dp).",
            "Follow-up: an O(n log n) method keeps a list of the smallest possible tail for each length and uses binary search.",
        ],
        solution="""class Solution:
    def longest_rising(self, nums: List[int]) -> int:
        n = len(nums)
        dp = [1] * n
        for i in range(n):
            for j in range(i):
                if nums[j] < nums[i]:
                    dp[i] = max(dp[i], dp[j] + 1)
        return max(dp)
""",
        walkthrough=[
            ["dp = [1] * n", "dp[i] = longest rising subsequence that ends exactly at index i. Base case: nums[i] alone has length 1."],
            ["for i in range(n):", "Left to right: every dp[j] with j < i is finished before we need it."],
            ["for j in range(i):", "Last choice: which element came just before nums[i]? Try every earlier index."],
            ["if nums[j] < nums[i]:", "Only a smaller value can come right before nums[i] in a strictly rising sequence."],
            ["dp[i] = max(dp[i], dp[j] + 1)", "Extend the best sequence ending at j with nums[i]."],
            ["return max(dp)", "The longest sequence can end at any index, so the answer is the max of the table, not dp[n - 1]."],
        ],
        approach="""This is the classic **'ending at i'** DP. **Define** dp[i] = longest rising subsequence ending at i. **Last choice:** the previous element j. **Recurrence:** `dp[i] = 1 + max(dp[j] for j < i if nums[j] < nums[i])`. **Base:** 1. **Answer:** `max(dp)`.

O(n log n) follow-up: keep `tails`, where `tails[k]` is the smallest possible last value of a rising subsequence of length k + 1. For each x, replace the first tail >= x (found with `bisect_left`) or append x. The length of `tails` is the answer.""",
        complexity=["O(n^2)", "O(n)"],
        tests=[
            dict(args=[[7]], note="single element"),
            dict(args=[[2, 2, 2, 2]], note="all equal: strictly rising means length 1"),
            dict(args=[[5, 4, 3, 2, 1]], note="strictly falling"),
            dict(args=[[1, 2, 3, 4, 5]], note="already rising"),
            dict(args=[[-3, -1, -2, 0]], note="negative values"),
            dict(args=[[3, 10, 2, 1, 20]], note="best sequence skips the middle"),
            dict(args=[[1, 5, 2, 6, 3, 7, 4, 8]], note="two interleaved rising runs"),
            dict(args=[list(range(150, 0, -1)) + list(range(1, 151))], note="300 elements: falling then rising"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 30), -20, 20)],
        brute="""class Solution:
    def longest_rising(self, nums):
        # Patience method: tails[k] = smallest last value of a rising subsequence of length k + 1
        tails = []
        for x in nums:
            k = bisect_left(tails, x)
            if k == len(tails):
                tails.append(x)
            else:
                tails[k] = x
        return len(tails)
""",
        mistake_hints={"wrong": "The answer is max(dp), not dp[-1]: the best sequence may end early. Also use strict `<` (equal values do not count).",
                       "TLE": "Generating all subsequences is 2^n. Use dp over 'ending at i', O(n^2).",
                       "RecursionError": "A recursive (index, previous) search goes n levels deep. Use the bottom-up dp list instead."},
    ),
    dict(
        id="dp-equal-halves",
        title="Split Into Two Equal Piles",
        difficulty="Medium",
        tags=["Dynamic Programming", "Array", "Knapsack"],
        statement="""You have a list of positive weights `nums`. Return `True` if the weights can be divided into two piles with exactly the same total weight (every weight goes into exactly one pile).""",
        fn="can_partition",
        params=[("nums", "List[int]")],
        ret="bool",
        examples=[
            dict(args=[[3, 1, 4, 2]], explain="3 + 2 = 1 + 4 = 5."),
            dict(args=[[2, 3, 6]], explain="Total 11 is odd, so equal piles are impossible."),
            dict(args=[[1, 1, 1, 7]], explain="Total 10, but no subset adds to 5."),
        ],
        constraints=["1 <= len(nums) <= 200", "1 <= nums[i] <= 100"],
        hints=[
            "If the total is odd, the answer is False. Otherwise you need ONE pile that sums to total / 2 (the rest is automatically the other half).",
            "So the question becomes: does some subset sum to target = total // 2? This is the 0/1 knapsack shape.",
            "Keep reachable[s] = True if some subset of the weights seen so far sums to s. For each weight x, mark s as reachable if s - x was.",
            "Loop s from high to low so each weight is used at most once.",
        ],
        solution="""class Solution:
    def can_partition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2 == 1:
            return False
        target = total // 2
        reachable = [False] * (target + 1)
        reachable[0] = True
        for x in nums:
            for s in range(target, x - 1, -1):
                if reachable[s - x]:
                    reachable[s] = True
        return reachable[target]
""",
        walkthrough=[
            ["if total % 2 == 1: return False", "Two equal integer piles need an even total."],
            ["target = total // 2", "Find one pile with this sum. The leftover weights make the other half."],
            ["reachable = [False] * (target + 1)", "reachable[s] = can some subset of the weights processed so far add up to s? Sums above target never matter."],
            ["reachable[0] = True", "Base case: the empty subset sums to 0."],
            ["for x in nums:", "Add the weights one at a time. Each weight is a take-or-skip choice."],
            ["for s in range(target, x - 1, -1):", "Go DOWN from target to x. Going down means reachable[s - x] still describes the subsets WITHOUT x, so x is used at most once."],
            ["if reachable[s - x]: reachable[s] = True", "Take x: a subset reaching s - x plus x reaches s. Skip x: reachable[s] stays as it was."],
            ["return reachable[target]", "Is half the total reachable?"],
        ],
        approach="""This is the **0/1 knapsack** pattern: each item is used at most once. The full 2-D table is `dp[i][s]` = can the first i weights reach sum s, with `dp[i][s] = dp[i - 1][s] or dp[i - 1][s - x]` (skip x or take x). Each row only reads the previous row, so one 1-D list is enough, as long as `s` goes from high to low (otherwise `reachable[s - x]` might already include x and x would be used twice).""",
        complexity=["O(n x total)", "O(total)"],
        tests=[
            dict(args=[[1]], note="single weight cannot split"),
            dict(args=[[5, 5]], note="two equal weights"),
            dict(args=[[1, 2]], note="odd total"),
            dict(args=[[2, 2, 2, 2]], note="all the same, even count"),
            dict(args=[[2, 2, 2]], note="all the same, odd count"),
            dict(args=[[100, 1, 1, 1, 1]], note="one huge weight"),
            dict(args=[[1, 5, 11, 5]], note="one pile is a single weight"),
            dict(args=[[1, 2, 3, 4, 5, 6, 7]], note="consecutive numbers"),
            dict(args=[[(i % 100) + 1 for i in range(200)]], note="200 weights: large knapsack"),
            dict(args=[[3] * 199 + [1]], note="199 threes and a one: odd total"),
        ],
        gen=_partition_case,
        brute="""class Solution:
    def can_partition(self, nums):
        total = sum(nums)
        sums = {0}
        for x in nums:
            sums = sums | {s + x for s in sums}
        return total % 2 == 0 and total // 2 in sums
""",
        mistake_hints={"wrong": "Loop the sums from high to low. Going low to high lets one weight be used several times. And return False right away for an odd total.",
                       "TLE": "Trying every subset is 2^n. Track which sums are reachable instead (at most total / 2 of them)."},
    ),
    dict(
        id="dp-best-run-sum",
        title="Best Streak of Daily Gains",
        difficulty="Medium",
        tags=["Dynamic Programming", "Array", "Kadane"],
        statement="""`nums[i]` is a stock's gain (or loss, if negative) on day `i`. Find the stretch of **consecutive** days (at least one day) with the largest total gain, and return that total.""",
        fn="max_run_sum",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[2, -5, 3, 4, -1, 2, -6]], explain="Days 2 to 5: 3 + 4 - 1 + 2 = 8."),
            dict(args=[[-3, -1, -2]], explain="Every day loses. The best stretch is the single day -1."),
            dict(args=[[5]], explain="One day."),
        ],
        constraints=["1 <= len(nums) <= 2000", "-10^4 <= nums[i] <= 10^4"],
        hints=[
            "Let best_ending_here be the best total of a stretch that ends TODAY. How does it relate to yesterday's?",
            "A stretch ending today either starts today, or extends the best stretch ending yesterday.",
            "best_ending_here = max(x, best_ending_here + x). If yesterday's total is negative, starting fresh is better. Track the max over all days.",
        ],
        solution="""class Solution:
    def max_run_sum(self, nums: List[int]) -> int:
        best = cur = nums[0]
        for x in nums[1:]:
            cur = max(x, cur + x)
            best = max(best, cur)
        return best
""",
        walkthrough=[
            ["best = cur = nums[0]", "cur = best total of a stretch ending at the current day. best = the best stretch found anywhere. Both start with day 0, so an all-negative list still works."],
            ["for x in nums[1:]:", "Each next day."],
            ["cur = max(x, cur + x)", "The recurrence. Extend yesterday's stretch (cur + x) or start fresh today (x). Starting fresh wins exactly when cur is negative: a losing history only drags x down."],
            ["best = max(best, cur)", "The best stretch can end on any day, so remember the max."],
            ["return best", "Largest stretch total."],
        ],
        approach="""This is **Kadane's algorithm**, which is just DP with the table squeezed into one variable. **Define** dp[i] = best sum of a stretch that ENDS at i. **Last choice:** does the stretch include day i - 1 or not? **Recurrence:** `dp[i] = max(nums[i], dp[i - 1] + nums[i])`. **Base:** dp[0] = nums[0]. **Answer:** `max(dp)` (an 'ending at i' DP). Since dp[i] only reads dp[i - 1], one variable is enough.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[-7]], note="single negative"),
            dict(args=[[0]], note="single zero"),
            dict(args=[[-2, -3, -1, -4]], note="all negative: return the largest single value"),
            dict(args=[[1, 2, 3]], note="all positive: take everything"),
            dict(args=[[4, -10, 4]], note="the dip is too deep to bridge"),
            dict(args=[[4, -1, 4]], note="small dip is worth bridging"),
            dict(args=[[0, 0, 0]], note="all zeros"),
            dict(args=[[10000] * 1000 + [-10000] + [10000] * 999], note="large input with one dip"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 40), -30, 30)],
        brute="""class Solution:
    def max_run_sum(self, nums):
        best = nums[0]
        for i in range(len(nums)):
            s = 0
            for j in range(i, len(nums)):
                s += nums[j]
                best = max(best, s)
        return best
""",
        mistake_hints={"wrong": "Start best at nums[0], not 0: if every value is negative, the answer is the largest negative.",
                       "TLE": "Checking every subarray is O(n^2). Keep the best sum ending at each index (Kadane)."},
    ),
    dict(
        id="dp-circular-best-run",
        title="Best Streak on a Circular Track",
        difficulty="Medium",
        tags=["Dynamic Programming", "Array", "Kadane"],
        statement="""Points are written on checkpoints around a circular track: `nums[i]` for checkpoint `i`, and after the last checkpoint comes checkpoint 0 again.

Choose a run of consecutive checkpoints (at least one, and each checkpoint at most once) going around the track, possibly wrapping past the end. Return the largest possible total.""",
        fn="max_circular_sum",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[6, -4, -9, 2, 5]], explain="Wrap around: 2 + 5 + 6 = 13."),
            dict(args=[[-1, 4, 3, -2]], explain="No wrap needed: 4 + 3 = 7."),
            dict(args=[[-6, -2, -8]], explain="All negative: the single best checkpoint, -2."),
        ],
        constraints=["1 <= len(nums) <= 2000", "-3 x 10^4 <= nums[i] <= 3 x 10^4"],
        hints=[
            "The best run either does not wrap (plain best-streak problem) or it wraps around the end.",
            "If a run wraps, the checkpoints NOT in it form a normal contiguous run in the middle.",
            "Wrapping total = total sum - (smallest contiguous run). Find the max run and the min run with Kadane in one pass.",
            "Careful: if every number is negative, 'total - min run' would mean choosing nothing. Return the max run then.",
        ],
        solution="""class Solution:
    def max_circular_sum(self, nums: List[int]) -> int:
        total = 0
        cur_max = cur_min = 0
        best_max = best_min = nums[0]
        for x in nums:
            cur_max = max(x, cur_max + x)
            best_max = max(best_max, cur_max)
            cur_min = min(x, cur_min + x)
            best_min = min(best_min, cur_min)
            total += x
        if best_max < 0:
            return best_max
        return max(best_max, total - best_min)
""",
        walkthrough=[
            ["cur_max = cur_min = 0", "Best and worst sums of a run ending at the current index. Starting at 0 makes the first update equal to x."],
            ["best_max = best_min = nums[0]", "The best and worst run seen anywhere. Seeded with a real value so they are never empty."],
            ["cur_max = max(x, cur_max + x)", "Kadane for the maximum: extend or start fresh."],
            ["cur_min = min(x, cur_min + x)", "The same idea for the minimum: the most negative run ending here."],
            ["total += x", "Sum of everything, for the wrap case."],
            ["if best_max < 0: return best_max", "All numbers are negative. total - best_min would then be 0, which means an empty run, and that is not allowed."],
            ["return max(best_max, total - best_min)", "Best of: a normal run, or a wrapping run (everything except the worst middle run)."],
        ],
        approach="""Split into cases, like the circular house problem. **No wrap:** Kadane gives the best run. **Wrap:** the chosen run is everything except one contiguous middle piece, so to maximize it, remove the most negative middle piece: `total - min_run`. Both Kadanes run in the same loop. The only trap is when all numbers are negative: the min run is the whole array and `total - min_run = 0` would mean choosing nothing.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[5]], note="single checkpoint"),
            dict(args=[[-5]], note="single negative checkpoint"),
            dict(args=[[-3, -2, -3]], note="all negative: no empty run allowed"),
            dict(args=[[3, -1, 2]], note="whole circle is best"),
            dict(args=[[5, -3, 5]], note="wrap around skipping the middle"),
            dict(args=[[1, 2, 3, 4]], note="all positive"),
            dict(args=[[0, -1, 0]], note="zeros and a negative"),
            dict(args=[[-2, 4, -5, 4, -5, 9, 4]], note="wrap beats the middle run"),
            dict(args=[[30000] * 999 + [-30000] * 2 + [30000] * 999], note="large input, wrap skips the negatives"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 30), -20, 20)],
        brute="""class Solution:
    def max_circular_sum(self, nums):
        n = len(nums)
        best = nums[0]
        for start in range(n):
            s = 0
            for length in range(1, n + 1):
                s += nums[(start + length - 1) % n]
                best = max(best, s)
        return best
""",
        mistake_hints={"wrong": "Handle the all-negative case: total - min_run is 0 there, which would mean taking no checkpoints. Return the plain max run instead.",
                       "TLE": "Trying every start and length is O(n^2). Use max run and (total - min run)."},
    ),
]


# ---------- Second pass: "Learn this problem" walkthroughs and guided steps ----------

def _table(headers, rows):
    """Markdown table from a header list and rows of values."""
    out = ["| " + " | ".join(str(h) for h in headers) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(v) for v in r) + " |")
    return "\n".join(out)


def _chunks(solution, parts):
    """Split the reference solution into chunks. parts: [(text that starts the chunk, explain), ...].
    Each chunk runs from the first line containing its start text up to the next chunk's start."""
    lines = solution.rstrip("\n").split("\n")
    starts, pos = [], 0
    for start, _ in parts:
        while start not in lines[pos]:
            pos += 1
        starts.append(pos)
        pos += 1
    starts[0] = 0
    out = []
    for k, (_, explain) in enumerate(parts):
        end = starts[k + 1] if k + 1 < len(parts) else len(lines)
        out.append(dict(code="\n".join(lines[starts[k]:end]), explain=explain))
    return out


def _fmt(v):
    return "inf" if v == float("inf") else ("-inf" if v == float("-inf") else v)


# ----- traces computed from real code on Example 1 -----

def _trace_stairs(n):
    rows = []
    prev2, prev1 = 1, 2
    for i in range(3, n + 1):
        new = prev1 + prev2
        rows.append([i, prev2, prev1, f"{prev1} + {prev2} = {new}"])
        prev2, prev1 = prev1, new
    return ("Example 1 is n = 3. Base cases: ways(1) = 1, ways(2) = 2, so `prev2 = 1`, `prev1 = 2`.\n\n"
            + _table(["i", "prev2 = ways(i-2)", "prev1 = ways(i-1)", "ways(i)"], rows)
            + f"\n\nThe loop ends and `prev1` = {prev1} is returned. The three climbs are 1+1+1, 1+2, 2+1. "
            "Continuing the same way gives 5, 8, 13, ... (each number is the sum of the two before it).")


def _trace_cheap(cost):
    n = len(cost)
    dp = [0] * (n + 1)
    rows = []
    for i in range(2, n + 1):
        a = dp[i - 1] + cost[i - 1]
        b = dp[i - 2] + cost[i - 2]
        dp[i] = min(a, b)
        rows.append([i, f"dp[{i-1}] + cost[{i-1}] = {dp[i-1]} + {cost[i-1]} = {a}", f"dp[{i-2}] + cost[{i-2}] = {dp[i-2]} + {cost[i-2]} = {b}", dp[i]])
    return (f"`cost = {cost}`, so the top is position {n}. Start: `dp = {[0] * (n + 1)}` (dp[0] = dp[1] = 0, free starts).\n\n"
            + _table(["i", "from one below", "from two below", "dp[i]"], rows)
            + f"\n\nReturn dp[{n}] = {dp[n]}.")


def _trace_rob(nums):
    prev2 = prev1 = 0
    rows = []
    for x in nums:
        take, skip = prev2 + x, prev1
        prev2, prev1 = prev1, max(take, skip)
        rows.append([x, f"{take - x} + {x} = {take}", skip, prev2, prev1])
    return (f"`nums = {nums}`. Start with `prev2 = prev1 = 0`.\n\n"
            + _table(["x", "take = prev2 + x", "skip = prev1", "new prev2", "new prev1"], rows)
            + f"\n\nReturn `prev1` = {prev1} (houses with 8 and 9). Notice the row for x = 4: skipping (8) beats taking (3 + 4 = 7).")


def _trace_ring(nums):
    def line(houses):
        prev2 = prev1 = 0
        rows = []
        for x in houses:
            prev2, prev1 = prev1, max(prev1, prev2 + x)
            rows.append([x, prev2, prev1])
        return prev1, rows
    a, ra = line(nums[:-1])
    b, rb = line(nums[1:])
    return (f"`nums = {nums}`.\n\n**Case 1, drop the last house:** line({nums[:-1]})\n\n" + _table(["x", "prev2", "prev1"], ra)
            + f"\n\nResult {a}.\n\n**Case 2, drop the first house:** line({nums[1:]})\n\n" + _table(["x", "prev2", "prev1"], rb)
            + f"\n\nResult {b}.\n\nReturn max({a}, {b}) = {max(a, b)}.")


def _trace_longest_pal(s):
    n = len(s)
    best_start, best_len = 0, 0
    rows = []
    for center in range(n):
        for kind, (left, right) in (("odd", (center, center)), ("even", (center, center + 1))):
            while left >= 0 and right < n and s[left] == s[right]:
                left -= 1
                right += 1
            length = right - left - 1
            found = s[left + 1:right] if length else "(none)"
            upd = ""
            if length > best_len:
                best_start, best_len = left + 1, length
                upd = "new best"
            rows.append([center, kind, f"'{found}'", length, f"'{s[best_start:best_start + best_len]}' {upd}".strip()])
    return (f"`s = \"{s}\"`. For each center, expand while the ends match.\n\n"
            + _table(["center", "kind", "palindrome found", "length", "best so far"], rows)
            + f"\n\nReturn '{s[best_start:best_start + best_len]}'.")


def _trace_count_pal(s):
    n = len(s)
    pal = [[False] * n for _ in range(n)]
    rows, count = [], 0
    for i in range(n - 1, -1, -1):
        for j in range(i, n):
            ok = s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1])
            if ok:
                pal[i][j] = True
                count += 1
            why = "ends differ" if s[i] != s[j] else ("short, ends match" if j - i < 2 else f"inside pal[{i+1}][{j-1}] = {pal[i+1][j-1]}")
            rows.append([i, j, f"'{s[i:j + 1]}'", why, ok, count])
    return (f"`s = \"{s}\"`. i goes right to left, j from i to the end.\n\n"
            + _table(["i", "j", "s[i..j]", "check", "palindrome?", "count"], rows)
            + f"\n\nReturn {count}.")


def _trace_decode(s):
    n = len(s)
    dp = [0] * (n + 1)
    dp[0] = 1
    rows = []
    for i in range(1, n + 1):
        one = two = "no"
        if s[i - 1] != "0":
            dp[i] += dp[i - 1]
            one = f"'{s[i-1]}' ok: +dp[{i-1}] = {dp[i-1]}"
        else:
            one = "'0' alone: no"
        if i >= 2:
            if 10 <= int(s[i - 2:i]) <= 26:
                dp[i] += dp[i - 2]
                two = f"'{s[i-2:i]}' ok: +dp[{i-2}] = {dp[i-2]}"
            else:
                two = f"'{s[i-2:i]}' not 10..26"
        else:
            two = "(needs 2 digits)"
        rows.append([i, f"'{s[:i]}'", one, two, dp[i]])
    return (f"`s = \"{s}\"`, dp[0] = 1.\n\n" + _table(["i", "prefix", "last piece one digit", "last piece two digits", "dp[i]"], rows)
            + f"\n\nReturn dp[{n}] = {dp[n]}.")


def _trace_coins(coins, amount):
    INF = float("inf")
    dp = [0] + [INF] * amount
    rows = []
    for a in range(1, amount + 1):
        parts = []
        for c in coins:
            if c <= a:
                parts.append(f"{c}: dp[{a-c}]+1 = {_fmt(dp[a-c] + 1)}")
                if dp[a - c] + 1 < dp[a]:
                    dp[a] = dp[a - c] + 1
        rows.append([a, "; ".join(parts), _fmt(dp[a])])
    return (f"`coins = {coins}`, `amount = {amount}`. dp[0] = 0, the rest start at inf.\n\n"
            + _table(["a", "last coin: candidate", "dp[a]"], rows)
            + f"\n\nReturn dp[{amount}] = {dp[amount]} (5 + 4 + 4). Look at a = 8: the last coin 4 gives dp[4] + 1 = 2, beating the greedy choice 5.")


def _trace_maxprod(nums):
    best = cur_max = cur_min = nums[0]
    rows = [["(start)", "-", cur_max, cur_min, best]]
    for x in nums[1:]:
        opts = (x, x * cur_max, x * cur_min)
        cur_max, cur_min = max(opts), min(opts)
        best = max(best, cur_max)
        rows.append([x, opts, cur_max, cur_min, best])
    return (f"`nums = {nums}`. Start all three at nums[0] = {nums[0]}.\n\n"
            + _table(["x", "options (x, x*max, x*min)", "cur_max", "cur_min", "best"], rows)
            + f"\n\nReturn {best}. After -1, cur_min = -3 remembers a negative run; it would become the max if another negative came later.")


def _trace_wordbreak(s, words):
    ws = set(words)
    n = len(s)
    dp = [False] * (n + 1)
    dp[0] = True
    rows = []
    for i in range(1, n + 1):
        how = "no j works"
        for j in range(i):
            if dp[j] and s[j:i] in ws:
                dp[i] = True
                how = f"dp[{j}] True and '{s[j:i]}' is a word"
                break
        rows.append([i, f"'{s[:i]}'", dp[i], how])
    return (f"`s = \"{s}\"`, words {words}. dp[0] = True.\n\n" + _table(["i", "prefix", "dp[i]", "why"], rows)
            + f"\n\nReturn dp[{n}] = {dp[n]}.")


def _trace_lis(nums):
    n = len(nums)
    dp = [1] * n
    rows = []
    for i in range(n):
        from_ = []
        for j in range(i):
            if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                dp[i] = dp[j] + 1
            if nums[j] < nums[i]:
                from_.append(f"{nums[j]}(dp {dp[j]})")
        rows.append([i, nums[i], ", ".join(from_) or "none", dp[i]])
    return (f"`nums = {nums}`. Every dp starts at 1.\n\n" + _table(["i", "nums[i]", "smaller earlier values (their dp)", "dp[i]"], rows)
            + f"\n\nReturn max(dp) = {max(dp)}. Here dp[5] and dp[6] are both 4, but in general the largest value can sit at any index, which is why we take the max.")


def _trace_partition(nums):
    total = sum(nums)
    target = total // 2
    reach = [False] * (target + 1)
    reach[0] = True
    rows = []
    for x in nums:
        for s in range(target, x - 1, -1):
            if reach[s - x]:
                reach[s] = True
        rows.append([x, sorted(i for i in range(target + 1) if reach[i])])
    return (f"`nums = {nums}`, total {total}, target {target}. Start: reachable sums {{0}}.\n\n"
            + _table(["weight x", "reachable sums after x (up to target)"], rows)
            + f"\n\nreachable[{target}] = {reach[target]}, so return {reach[target]} (3 + 2 = 5 = 1 + 4).")


def _trace_kadane(nums):
    best = cur = nums[0]
    rows = [[nums[0], "(start)", cur, best]]
    for x in nums[1:]:
        choice = "start fresh" if x > cur + x else "extend"
        cur = max(x, cur + x)
        best = max(best, cur)
        rows.append([x, choice, cur, best])
    return (f"`nums = {nums}`.\n\n" + _table(["x", "choice", "cur", "best"], rows)
            + f"\n\nReturn {best}. At x = 3, cur was -3, so starting fresh at 3 beat -3 + 3 = 0.")


def _trace_circular(nums):
    total = cur_max = cur_min = 0
    best_max = best_min = nums[0]
    rows = []
    for x in nums:
        cur_max = max(x, cur_max + x)
        best_max = max(best_max, cur_max)
        cur_min = min(x, cur_min + x)
        best_min = min(best_min, cur_min)
        total += x
        rows.append([x, cur_max, best_max, cur_min, best_min, total])
    ans = best_max if best_max < 0 else max(best_max, total - best_min)
    return (f"`nums = {nums}`.\n\n" + _table(["x", "cur_max", "best_max", "cur_min", "best_min", "total"], rows)
            + f"\n\nbest_max = {best_max} is not negative, so return max({best_max}, {total} - ({best_min})) = {ans}. "
            "The worst middle run [-4, -9] is skipped by wrapping.")


def _sol(pid):
    return next(p for p in PROBLEMS if p["id"] == pid)["solution"]


_LEARN = {
    "dp-stair-ways": dict(
        restate="You climb a staircase with `n` steps, 1 or 2 steps per move. Count how many different move sequences get you exactly to the top. In: an integer n. Out: a count. Tiny example: n = 2 has 2 ways (1+1, or 2).",
        brute="""List every sequence with recursion:

```python
class Solution:
    def count_ways(self, n: int) -> int:
        if n <= 2:
            return n
        return self.count_ways(n - 1) + self.count_ways(n - 2)
```

This is correct but each call makes two more calls, so the call tree roughly doubles per level: about O(2^n). For n = 45 that is over a billion calls, far beyond the time limit. The waste: ways(40) is computed from many different branches again and again.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Ask "what was the **last move**?" It was 1 step (from n - 1) or 2 steps (from n - 2). So ways(n) = ways(n - 1) + ways(n - 2). The words "how many ways" plus "choices at each step" are the DP signal. Each value depends only on the two before it, so this is the lesson template's **space optimized** form: two variables sliding left to right.""",
        trace=_trace_stairs(3),
        chunks=_chunks(_sol("dp-stair-ways"), [
            ("class Solution", "The judge calls `count_ways(n)` on a `Solution` object. `-> int` is a type hint: the function returns an integer."),
            ("if n <= 2", "**Base cases.** 1 step: 1 way. 2 steps: 2 ways. Returning n handles both. It also keeps the loop below from needing special cases."),
            ("prev2, prev1 = 1, 2", "Two variables instead of a whole list. `prev2` is ways(i - 2), `prev1` is ways(i - 1). We start with ways(1) and ways(2)."),
            ("for _ in range", "**The loop and the recurrence.** For i = 3..n, the new count is prev1 + prev2. The tuple assignment computes the right side from the OLD values first, then shifts the window: old prev1 becomes prev2, the new sum becomes prev1. `_` means we don't need the loop counter."),
            ("return prev1", "**Answer location.** After the last iteration prev1 holds ways(n)."),
        ]),
    ),
    "dp-cheapest-stairs": dict(
        restate="Each step has a toll you pay when leaving it. You may start on step 0 or 1 for free and climb 1 or 2 steps at a time. Find the cheapest way to get past the last step. In: list of tolls. Out: smallest total. Tiny example: `[7, 3]`: start on step 1, pay 3, jump to the top.",
        brute="""Try every path recursively: from each step, pay and branch to +1 or +2.

```python
class Solution:
    def min_cost(self, cost: List[int]) -> int:
        n = len(cost)

        def go(i):  # cheapest way from step i to the top
            if i >= n:
                return 0
            return cost[i] + min(go(i + 1), go(i + 2))

        return min(go(0), go(1))  # you may start on either of the first two steps
```

Two branches per step means about O(2^n) calls. With 300 steps that is astronomically many; the same go(i) is recomputed in countless branches.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""The cheapest way to **stand on** position i only depends on the cheapest ways to stand on i - 1 and i - 2 (the last move came from one of them). "Smallest total" over a sequence of choices is the DP signal. This is the lesson's **bottom-up** template with `min` instead of `max`.""",
        trace=_trace_cheap([5, 20, 4]),
        chunks=_chunks(_sol("dp-cheapest-stairs"), [
            ("class Solution", "Method signature: a list of ints in, an int out."),
            ("n = len(cost)", "**Define the table.** n steps means the top is position n. `dp[i]` = cheapest total paid to stand on position i, so we need n + 1 cells. All zeros covers the base cases dp[0] = dp[1] = 0 (free starts)."),
            ("for i in range", "**Order:** left to right from 2, so dp[i - 1] and dp[i - 2] are already final."),
            ("from_one_below", "**Last choice.** Either we stood on i - 1 and paid its toll, or stood on i - 2 and paid that toll. We keep the cheaper. Naming the two options makes the recurrence easy to read."),
            ("return dp[n]", "**Answer location:** the top, position n."),
        ]),
    ),
    "dp-street-heist": dict(
        restate="Houses in a row each hold some money. You can take from any houses you like, except never two neighbors. Find the most money. In: list of amounts. Out: best total. Tiny example: `[6, 1, 1, 6]` gives 12 (first and last).",
        brute="""Try every subset of houses, skip the ones with neighbors, keep the best:

```python
class Solution:
    def rob(self, nums: List[int]) -> int:
        def go(i):  # best total from house i onward
            if i >= len(nums):
                return 0
            skip = go(i + 1)
            take = nums[i] + go(i + 2)  # taking i means skipping i + 1
            return max(skip, take)

        return go(0)
```

Without a memo that is O(2^n) calls. With 100 houses, 2^100 is unthinkable. Simple rules like "every other house" are fast but wrong.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""At each house there are only two choices: **take** it (then the previous house is off limits) or **skip** it. "Most money" + "can't pick neighbors" = take-or-skip DP. `dp[i] = max(dp[i - 1], dp[i - 2] + nums[i - 1])`. This is exactly the lesson's worked example; the solution uses the **two-variable** template.""",
        trace=_trace_rob([3, 8, 4, 2, 9, 5]),
        chunks=_chunks(_sol("dp-street-heist"), [
            ("class Solution", "Signature: list of amounts in, best total out."),
            ("prev2, prev1 = 0, 0", "**Base case.** prev2 = dp[i - 2] and prev1 = dp[i - 1]. Before any house both are 0."),
            ("for x in nums", "**Order:** houses left to right. x is the current house."),
            ("take = prev2 + x", "**Last choice: take.** Robbing x forbids the previous house, so build on the best from two back."),
            ("skip = prev1", "**Last choice: skip.** The best stays what it was through the previous house."),
            ("prev2, prev1 = prev1", "Keep the better choice and slide the window forward by one house. Both variables update at once from the old values."),
            ("return prev1", "**Answer:** the best after the last house."),
        ]),
    ),
    "dp-ring-heist": dict(
        restate="Same as the street pickup (no two neighbors), but the houses form a circle, so the first and last are neighbors too. In: list of amounts. Out: best total. Tiny example: `[4, 2, 5]` gives 5, because 4 and 5 are now neighbors.",
        brute="""Try every subset, reject ones with neighbors (including first + last), keep the best: O(2^n) subsets times O(n) to check each. At n = 100 that is impossible.

In code:

```python
class Solution:
    def rob_ring(self, nums: List[int]) -> int:
        n = len(nums)
        best = 0
        for mask in range(1 << n):  # every subset of houses
            chosen = [i for i in range(n) if mask >> i & 1]
            ok = True
            for i in chosen:
                neighbor = (i + 1) % n  # after the last house comes the first
                if neighbor != i and neighbor in chosen:
                    ok = False
                    break
            if ok:
                best = max(best, sum(nums[i] for i in chosen))
        return best
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""The circle only adds ONE rule: not both the first and the last house. So **split into two straight-line cases**: solve `nums[1:]` (first house unused) and `nums[:-1]` (last house unused) with the line solution, then take the max. Every valid plan fits at least one case. Reuse the lesson's **two-variable** template as a helper.""",
        trace=_trace_ring([4, 2, 5]),
        chunks=_chunks(_sol("dp-ring-heist"), [
            ("class Solution", "Signature."),
            ("if len(nums) == 1", "**Edge case.** With one house, both slices below are empty and would return 0. A lone house has no neighbor, so take it."),
            ("def line(houses)", "**Helper: the straight street.** This is the previous problem's solution, unchanged. prev2/prev1 are dp[i - 2]/dp[i - 1]; each house is take (prev2 + x) or skip (prev1)."),
            ("return max(line", "**Two cases.** `nums[:-1]` drops the last house, `nums[1:]` drops the first. The best overall is the better case."),
        ]),
    ),
    "dp-longest-mirror-substring": dict(
        restate="Find the longest contiguous piece of the string that reads the same forward and backward. If there is a tie, return the one that starts first. In: a string. Out: that substring. Tiny example: `\"kayakz\"` gives `\"kayak\"`.",
        brute="""Check every substring:

```python
class Solution:
    def longest_mirror(self, s: str) -> str:
        n = len(s)
        for length in range(n, 0, -1):  # longest first, so the first hit is the answer
            for i in range(n - length + 1):
                piece = s[i:i + length]
                if piece == piece[::-1]:
                    return piece
        return ""
```

There are about n^2 / 2 substrings, and checking one costs O(n): O(n^3). At n = 1000 that is around 10^9 / 6 character comparisons, too slow.""",
        insight="""A palindrome is a smaller palindrome with **matching letters wrapped around it**: `pal[i][j] = s[i] == s[j] and pal[i + 1][j - 1]`. That recurrence is DP. Running it outward from each middle ("expand around center") finds every palindrome without storing a table. There are 2n - 1 middles (each letter, and each gap for even lengths). The word "palindromic substring" is the signal.""",
        trace=_trace_longest_pal("xabacdy"),
        chunks=_chunks(_sol("dp-longest-mirror-substring"), [
            ("class Solution", "Signature: string in, string out."),
            ("n = len(s)", "**State to remember:** where the best palindrome starts and how long it is. Storing a start and a length (instead of the substring) avoids slicing in the loop."),
            ("for center in range", "**Every middle.** Each index is an odd-length middle `(center, center)`, and each gap `(center, center + 1)` is an even-length middle. Looping a small tuple handles both with the same code."),
            ("while left >= 0", "**Expand** while both ends are inside the string and the letters match. Each successful step is the recurrence: matching letters wrapped around a palindrome."),
            ("length = right - left - 1", "The loop stops one step too far on both sides, so the palindrome is s[left + 1 .. right - 1], with right - left - 1 letters. Update only on **strictly** longer, so ties keep the earlier start."),
            ("return s[best_start", "Slice out the answer once, at the end."),
        ]),
    ),
    "dp-count-mirror-substrings": dict(
        restate="Count all contiguous pieces of the string that are palindromes. Pieces at different positions count separately. In: a string. Out: a count. Tiny example: `\"aab\"` has 4 (a, a, b, aa).",
        brute="""Check every substring with slicing: O(n^2) substrings times O(n) per check = O(n^3). At n = 1000 that is roughly 1.7 x 10^8 character comparisons, too slow in Python.

In code:

```python
class Solution:
    def count_mirrors(self, s: str) -> int:
        n = len(s)
        total = 0
        for i in range(n):
            for j in range(i + 1, n + 1):
                t = s[i:j]
                if t == t[::-1]:
                    total += 1
        return total
```""",
        insight="""Whether s[i..j] is a palindrome reuses the answer for the inside s[i+1..j-1]. Store `pal[i][j]` in a table so each check is O(1). This is **interval DP**: the state is a range, and a range reads a smaller range inside it. To make sure the inside is ready, fill i from right to left.""",
        trace=_trace_count_pal("xyz"),
        chunks=_chunks(_sol("dp-count-mirror-substrings"), [
            ("class Solution", "Signature."),
            ("n = len(s)", "**Define the table.** pal[i][j] = True when s[i..j] is a palindrome. The list comprehension makes n separate rows (never `[[False] * n] * n`). `count` collects the answer."),
            ("for i in range(n - 1, -1, -1)", "**Order.** i from right to left, j from i to the end. pal[i][j] reads row i + 1, which is already finished."),
            ("if s[i] == s[j]", "**Recurrence and base cases together.** Ends must match, and the inside must be a palindrome. When j - i < 2 the inside is empty or a single letter, which always counts, and `or` skips reading the table there."),
            ("pal[i][j] = True", "Record it (longer pieces will read it) and count it."),
            ("return count", "Every palindromic (i, j) was counted once."),
        ]),
    ),
    "dp-decode-ways": dict(
        restate="Letters were written as numbers 1..26 with no separators. Count how many letter messages could produce the digit string. In: a string of digits. Out: a count (0 if impossible). Tiny example: `\"12\"` is AB or L, so 2.",
        brute="""Recursively try a one-digit piece or a two-digit piece at the front:

```python
class Solution:
    def count_decodings(self, s: str) -> int:
        def ways(i):  # ways to decode s[i:]
            if i == len(s):
                return 1
            if s[i] == "0":  # no letter starts with 0
                return 0
            total = ways(i + 1)  # use one digit
            if i + 1 < len(s) and int(s[i:i + 2]) <= 26:
                total += ways(i + 2)  # use two digits
            return total

        return ways(0)
```

Without a memo this branches twice per digit: O(2^n). A string of 100 ones would need about 10^20 calls.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""It is the stair problem with rules on the steps: the **last letter** used either 1 digit or 2 digits. dp[i] = ways for the first i digits. Add dp[i - 1] if the last digit is not 0, add dp[i - 2] if the last two digits are 10..26. "How many ways" + a string read left to right = prefix DP (lesson template, bottom-up).""",
        trace=_trace_decode("124"),
        chunks=_chunks(_sol("dp-decode-ways"), [
            ("class Solution", "Signature."),
            ("n = len(s)", "**Define:** dp[i] = number of ways to decode the first i digits. **Base:** dp[0] = 1, one way to decode nothing. This seed is what lets the counts add up; with 0 here everything stays 0."),
            ("for i in range(1, n + 1)", "**Order:** prefixes from short to long."),
            ('if s[i - 1] != "0"', "**Last letter is one digit.** Allowed unless it is 0 (no letter is 0). Every decoding of the shorter prefix extends this way."),
            ("if i >= 2", "**Last letter is two digits.** Needs at least 2 digits, and the number must be 10..26. Using `int` also rejects '05' (it becomes 5, below 10)."),
            ("return dp[n]", "**Answer:** the full string."),
        ]),
    ),
    "dp-fewest-coins": dict(
        restate="With unlimited coins of the given values, make an exact amount using as few coins as possible. Return -1 if it can't be done. In: coin values and an amount. Out: a count. Tiny example: coins [1, 4, 5], amount 8: 4 + 4 = 2 coins.",
        brute="""Recursively try every coin as the next coin:

```python
class Solution:
    def fewest_coins(self, coins: List[int], amount: int) -> int:
        def best(a):  # fewest coins that make a, or inf if impossible
            if a == 0:
                return 0
            fewest = inf
            for c in coins:
                if c <= a:
                    fewest = min(fewest, 1 + best(a - c))
            return fewest

        answer = best(amount)
        return answer if answer < inf else -1
```

The branching makes this exponential, roughly (number of coins)^(amount / smallest coin). Even amount 300 with 4 coins is hopeless. Greedy (biggest coin first) is fast but wrong: 5 + 1 + 1 + 1 for 8.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Ask "what was the **last coin**?" If it was c, the rest makes `a - c` and should itself use the fewest coins. So `dp[a] = 1 + min(dp[a - c])` over coins c. Only `amount + 1` different subproblems exist, so a table fills them once each. "Fewest" + "unlimited supply" + "exact amount" = this classic 1-D DP.""",
        trace=_trace_coins([1, 4, 5], 13),
        chunks=_chunks(_sol("dp-fewest-coins"), [
            ("class Solution", "Signature: coins and amount in, a count out."),
            ('INF = float("inf")', "**Define and base case.** dp[a] = fewest coins that make a. dp[0] = 0. Everything else starts at infinity, meaning 'impossible so far', and `inf + 1` stays inf so impossible amounts never win a `min`."),
            ("for a in range(1, amount + 1)", "**Order:** small amounts first, so dp[a - c] is final when read."),
            ("for c in coins", "**Last choice:** try each coin as the last coin. It must fit (c <= a), and using it costs 1 plus the best for the rest. Keep it when it is better."),
            ("return dp[amount]", "**Answer**, translating 'still infinity' into -1 as the problem asks."),
        ]),
    ),
    "dp-max-product-run": dict(
        restate="Find the contiguous piece of the list whose numbers multiply to the biggest value. In: list of ints (may be negative or zero). Out: that product. Tiny example: `[-2, 5, -3]` gives 30 (all three).",
        brute="""Try every start and extend to every end, keeping a running product: O(n^2). With 2000 numbers that is 2 million steps, which passes here but fails at the usual interview limit of 2 x 10^4 (4 x 10^8 steps). Interviewers expect O(n).

In code:

```python
class Solution:
    def max_product(self, nums: List[int]) -> int:
        best = nums[0]
        for i in range(len(nums)):         # every start
            p = 1
            for j in range(i, len(nums)):  # every end
                p *= nums[j]
                best = max(best, p)
        return best
```""",
        insight="""For sums, "best ending here" is enough (Kadane). For products a **negative flips** big and small: the most negative product so far becomes the biggest after one more negative. So keep **two** values per index: the largest and the smallest product ending here. Each new pair comes from x, x * old max, x * old min. This is an 'ending at i' DP with two numbers in the state.""",
        trace=_trace_maxprod([3, -1, 4, 2]),
        chunks=_chunks(_sol("dp-max-product-run"), [
            ("class Solution", "Signature."),
            ("best = cur_max", "**Base case.** A run ending at index 0 is just nums[0]: that is the largest, the smallest and the best so far."),
            ("for x in nums[1:]", "**Order:** extend to each next index."),
            ("options = ", "**Last choice:** the run ending at x starts fresh at x, or extends the previous largest run, or extends the previous smallest run. Saving the three options first means both updates use the OLD max and min."),
            ("best = max(best, cur_max)", "The best run can end anywhere, so keep the max across all indexes."),
            ("return best", "Answer."),
        ]),
    ),
    "dp-word-split": dict(
        restate="Can the string be cut into pieces so that every piece is a dictionary word (words may repeat)? In: a string and a word list. Out: True or False. Tiny example: `\"datascience\"` with [data, science] is True.",
        brute="""Try each word that matches the front, then recurse on the rest:

```python
class Solution:
    def can_split(self, s: str, words: List[str]) -> bool:
        def ok(i):  # can s[i:] be split into words?
            if i == len(s):
                return True
            for w in words:
                if s.startswith(w, i) and ok(i + len(w)):
                    return True
            return False

        return ok(0)
```

On `"aaaa...ab"` with words a, aa, aaa this retries the same suffixes exponentially many times (no split exists, so it explores everything). 150 letters would never finish.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""The only thing that matters after placing some words is **how much of s is covered** (an index). So `dp[i]` = can the first i letters be split. The **last word** is some `s[j:i]`: dp[i] is True if any j has dp[j] True and s[j:i] in the set. "Can it be split / segmented" = boolean prefix DP.""",
        trace=_trace_wordbreak("datascience", ["data", "science", "sci"]),
        chunks=_chunks(_sol("dp-word-split"), [
            ("class Solution", "Signature: a string and a list of words in, a bool out."),
            ("word_set = set(words)", "A set gives O(1) average lookups for `piece in word_set` (a list would scan every word)."),
            ("n = len(s)", "**Define and base.** dp[i] = can s[:i] be split. dp[0] = True: the empty prefix needs zero words."),
            ("for i in range(1, n + 1)", "**Order:** prefixes from short to long. **Last choice:** j is where the last word starts."),
            ("if dp[j] and s[j:i] in word_set", "The part before must be splittable AND the last piece must be a word. One valid j is enough, so `break`."),
            ("return dp[n]", "Answer for the whole string."),
        ]),
    ),
    "dp-longest-rising": dict(
        restate="Pick numbers from the list, keeping their order, so each picked number is bigger than the previous one. How many can you pick at most? In: list of ints. Out: a length. Tiny example: `[1, 3, 2, 4]` gives 3 (1, 3, 4).",
        brute="""Try all 2^n subsequences and keep the longest rising one. At n = 300, 2^300 is far beyond anything. Even n = 40 is about 10^12.

In code:

```python
class Solution:
    def longest_rising(self, nums: List[int]) -> int:
        n = len(nums)
        best = 0
        for mask in range(1 << n):  # every subsequence
            picked = [nums[i] for i in range(n) if mask >> i & 1]
            rising = True
            for i in range(1, len(picked)):
                if picked[i] <= picked[i - 1]:
                    rising = False
                    break
            if rising:
                best = max(best, len(picked))
        return best
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Let `dp[i]` be the longest rising subsequence that **ends at i**. Its **previous element** is some j < i with nums[j] < nums[i], so `dp[i] = 1 + max(dp[j])`. Because it can end anywhere, the answer is `max(dp)` (the 'ending at i' shape from the lesson). "Subsequence" in a statement is a strong DP hint.""",
        trace=_trace_lis([5, 1, 6, 2, 3, 9, 4]),
        chunks=_chunks(_sol("dp-longest-rising"), [
            ("class Solution", "Signature."),
            ("n = len(nums)", "**Define and base.** dp[i] = longest rising subsequence ending at index i. Every number alone has length 1."),
            ("for i in range(n)", "**Order:** left to right, so every dp[j] with j < i is final."),
            ("for j in range(i)", "**Last choice:** which earlier element comes right before nums[i]? It must be strictly smaller. Extend its best by 1 and keep the max."),
            ("return max(dp)", "**Answer location:** the best can end anywhere, so take the max, not dp[-1]."),
        ]),
    ),
    "dp-equal-halves": dict(
        restate="Can the weights be split into two piles with the same total? Every weight goes into one pile. In: list of positive ints. Out: True or False. Tiny example: `[3, 1, 4, 2]`: 3 + 2 = 1 + 4, so True.",
        brute="""Try every subset as pile one: O(2^n). With 200 weights that is 2^200 subsets, impossible.

In code:

```python
class Solution:
    def can_partition(self, nums: List[int]) -> bool:
        n = len(nums)
        total = sum(nums)
        for mask in range(1 << n):  # every choice for pile one
            pile = sum(nums[i] for i in range(n) if mask >> i & 1)
            if pile * 2 == total:
                return True
        return False
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""If one pile sums to total / 2, the other pile automatically does too. So the question is **"can some subset hit a target sum?"** The sums are small (at most 100 x 200 / 2 = 10,000), so track which sums are reachable. Each weight is take-or-skip and used once: the **0/1 knapsack** pattern. Loop sums downward so a weight is not reused.""",
        trace=_trace_partition([3, 1, 4, 2]),
        chunks=_chunks(_sol("dp-equal-halves"), [
            ("class Solution", "Signature."),
            ("total = sum(nums)", "An odd total can never split into two equal integer halves, so stop early."),
            ("target = total // 2", "**Define and base.** reachable[s] = some subset of the weights seen so far sums to s. Only sums up to target matter. reachable[0] = True (the empty subset)."),
            ("for x in nums", "**Take or skip each weight.** For each sum s from target down to x: if s - x was reachable without x, then s is reachable with x. Going DOWN means reachable[s - x] has not been updated with x yet, so x is used at most once."),
            ("return reachable[target]", "Is half the total reachable?"),
        ]),
    ),
    "dp-best-run-sum": dict(
        restate="Daily gains (some negative). Find the consecutive stretch of days with the biggest total. At least one day. In: list of ints. Out: the best total. Tiny example: `[-3, -1, -2]` gives -1.",
        brute="""Try every start and every end with a running sum: O(n^2). At 2000 days that is 2 million steps (fine here), but at 10^5 days it is 10^10 steps, far too slow. Interviews expect O(n).

In code:

```python
class Solution:
    def max_run_sum(self, nums: List[int]) -> int:
        best = nums[0]
        for i in range(len(nums)):
            s = 0
            for j in range(i, len(nums)):
                s += nums[j]
                best = max(best, s)
        return best
```""",
        insight="""A stretch ending today either **starts today** or **extends** the best stretch ending yesterday. If yesterday's best is negative, it only drags today down, so start fresh. `cur = max(x, cur + x)`. This is Kadane's algorithm: an 'ending at i' DP squeezed into one variable.""",
        trace=_trace_kadane([2, -5, 3, 4, -1, 2, -6]),
        chunks=_chunks(_sol("dp-best-run-sum"), [
            ("class Solution", "Signature."),
            ("best = cur = nums[0]", "**Base.** cur = best sum of a stretch ending at the current day. Starting from nums[0] (not 0) makes all-negative lists work."),
            ("for x in nums[1:]", "**Order:** each next day."),
            ("cur = max(x, cur + x)", "**Last choice:** extend yesterday's stretch or start fresh at x."),
            ("best = max(best, cur)", "The best stretch can end on any day, so track the max."),
            ("return best", "Answer."),
        ]),
    ),
    "dp-circular-best-run": dict(
        restate="Like the best streak, but the list is a circle: a stretch may wrap from the end back to the start (each element used once). In: list of ints. Out: best total. Tiny example: `[5, -3, 5]` gives 10 by wrapping around the -3.",
        brute="""For every start and every length 1..n, add up the elements with `% n` for wrapping: O(n^2). At 2000 that is 4 million steps, okay here but not at interview sizes (3 x 10^4 squared is 9 x 10^8).

In code:

```python
class Solution:
    def max_circular_sum(self, nums: List[int]) -> int:
        n = len(nums)
        best = nums[0]
        for start in range(n):
            s = 0
            for length in range(1, n + 1):
                s += nums[(start + length - 1) % n]
                best = max(best, s)
        return best
```""",
        insight="""Two cases. **No wrap:** plain Kadane. **Wrap:** the stretch is everything except a contiguous middle piece, so maximize it by removing the most negative middle piece: `total - min_run`. Run a min-Kadane next to the max-Kadane. Watch the trap: if all numbers are negative, `total - min_run` = 0 means an empty stretch, which is not allowed.""",
        trace=_trace_circular([6, -4, -9, 2, 5]),
        chunks=_chunks(_sol("dp-circular-best-run"), [
            ("class Solution", "Signature."),
            ("total = 0", "**Setup.** cur_max / cur_min = best and worst sums ending at the current index (0 so the first update equals x). best_max / best_min start with a real element so they are never empty. total collects the sum for the wrap case."),
            ("for x in nums", "**One pass, two Kadanes.** Max version: extend or restart, track the best. Min version: same with min, track the worst. Add x to total."),
            ("if best_max < 0", "**Trap:** all numbers are negative. The wrap formula would mean taking nothing, so return the largest single number."),
            ("return max(best_max", "**Answer:** the better of no-wrap and wrap."),
        ]),
    ),
}


_GUIDED_EXTRA = {
    "dp-ring-heist": [
        dict(kind="mcq", q="Compared with the straight street, what is the ONE new rule in the circle?",
             options=["You may not take more than half the houses", "The first and last house cannot both be taken", "You must take the first house", "Neighbors may be taken if they are equal"],
             answer=1, explain="Every other pair of neighbors already existed in the line. Only first and last are new neighbors."),
        dict(kind="mcq", q="How can you handle that rule without changing the line algorithm?",
             options=["Sort the houses", "Run the line solution twice: once without the first house, once without the last, and take the max", "Run it on nums + nums", "Remove the smallest house"],
             answer=1, explain="In any valid plan at least one of first/last is unused, so the plan fits one of the two line problems."),
        dict(kind="fill", q="Fill in the two cases.",
             code="return max(line(nums[___]), line(nums[___]))",
             blanks=[":-1", "1:"], explain="`nums[:-1]` drops the last house, `nums[1:]` drops the first."),
    ],
    "dp-longest-mirror-substring": [
        dict(kind="mcq", q="If `s[l..r]` is a palindrome, when is `s[l-1..r+1]` also one?",
             options=["Always", "When s[l - 1] == s[r + 1]", "When r - l is even", "Never"],
             answer=1, explain="Wrapping two matching letters around a palindrome gives a longer palindrome. That is the recurrence the expansion uses."),
        dict(kind="mcq", q="Why try two kinds of centers?",
             options=["To handle uppercase letters", "Odd-length palindromes have a middle letter, even-length ones have a middle gap", "To make it faster", "To handle digits"],
             answer=1, explain="'aba' grows from 'b'; 'abba' grows from the gap between the two b's."),
        dict(kind="fill", q="After the expand loop stops, fill in the palindrome's length and start.",
             code="length = right - left - ___\nif length > best_len:\n    best_start, best_len = left + ___, length",
             blanks=["1", "1"], explain="The loop went one step past each end, so the palindrome is s[left + 1 .. right - 1]."),
    ],
    "dp-count-mirror-substrings": [
        dict(kind="mcq", q="`pal[i][j]` is True when s[i..j] is a palindrome. Which formula is right (for j - i >= 2)?",
             options=["`s[i] == s[j]`", "`s[i] == s[j] and pal[i + 1][j - 1]`", "`pal[i][j - 1] and pal[i + 1][j]`", "`s[i] == s[i + 1]`"],
             answer=1, explain="Matching ends AND a palindrome inside."),
        dict(kind="mcq", q="pal[i][j] reads pal[i + 1][j - 1]. In which order should i go?",
             options=["Left to right", "Right to left", "Any order", "From the middle out"],
             answer=1, explain="Row i + 1 must be finished before row i, so i goes from n - 1 down to 0."),
        dict(kind="fill", q="Fill in the condition, including the short-piece base case.",
             code="if s[i] == s[j] and (j - i < ___ or pal[i + 1][j - ___]):",
             blanks=["2", "1"], explain="Pieces of length 1 or 2 with matching ends are palindromes; longer ones need the inside s[i+1..j-1]."),
    ],
    "dp-decode-ways": [
        dict(kind="mcq", q="The last letter of a decoding of `s[:i]` used how many digits?",
             options=["Always 1", "Always 2", "1 or 2", "Any number"],
             answer=2, explain="Codes are 1..26, so a letter is 1 or 2 digits. Two cases, like 1 or 2 stairs."),
        dict(kind="mcq", q="Which of these single digits can NOT be a letter on its own?",
             options=["1", "0", "9", "2"],
             answer=1, explain="No letter has code 0. A 0 must be the second digit of 10 or 20."),
        dict(kind="mcq", q="What should dp[0] (ways to decode the empty prefix) be?",
             options=["0", "1", "-1", "len(s)"],
             answer=1, explain="One way to decode nothing. It is the seed every count builds on."),
        dict(kind="fill", q="Fill in the two-digit case.",
             code="if i >= 2 and ___ <= int(s[i - 2:i]) <= ___:\n    dp[i] += dp[i - 2]",
             blanks=["10", "26"], explain="Two-digit codes are 10..26; '05' turns into 5 and is rejected."),
    ],
    "dp-fewest-coins": [
        dict(kind="mcq", q="Coins [1, 4, 5], amount 8. What does 'biggest coin first' give, and what is optimal?",
             options=["2 and 2", "4 coins (5+1+1+1) vs 2 coins (4+4)", "3 and 2", "It always matches"],
             answer=1, explain="Greedy fails, so we need to try every last coin."),
        dict(kind="mcq", q="dp[a] = fewest coins making a. If the last coin is c, which cell do you read?",
             options=["dp[c]", "dp[a - c]", "dp[a - 1]", "dp[a + c]"],
             answer=1, explain="The other coins make a - c."),
        dict(kind="fill", q="Fill in the update and the final answer.",
             code="if c <= a and dp[a - c] + ___ < dp[a]:\n    dp[a] = dp[a - c] + 1\n...\nreturn dp[amount] if dp[amount] != INF else ___",
             blanks=["1", "-1"], explain="Using coin c adds one coin. Still-infinite means impossible, reported as -1."),
    ],
    "dp-max-product-run": [
        dict(kind="mcq", q="Why is 'largest product ending here' not enough on its own?",
             options=["Products can overflow", "A very negative product can become the largest after multiplying by a negative", "Zeros cannot be handled", "It is enough"],
             answer=1, explain="-6 x -3 = 18. The smallest product is one negative away from the largest."),
        dict(kind="mcq", q="The new largest product ending at x is the max of which values?",
             options=["x and x * cur_max", "x, x * cur_max, x * cur_min", "cur_max and cur_min", "x * best"],
             answer=1, explain="Start fresh, extend the biggest, or extend the smallest (a negative x flips them)."),
        dict(kind="fill", q="Fill in the updates (from the same old values).",
             code="options = (x, x * cur_max, x * ___)\ncur_max = max(options)\ncur_min = ___(options)",
             blanks=["cur_min", "min"], explain="Saving the options first keeps both updates based on the old max and min."),
    ],
    "dp-word-split": [
        dict(kind="mcq", q="After placing some words at the front, what is the only thing that matters for the rest?",
             options=["Which words were used", "How many letters are covered so far (an index)", "The longest word used", "Nothing"],
             answer=1, explain="Different word choices that cover the same prefix lead to the same remaining problem: that is the subproblem."),
        dict(kind="mcq", q="What is dp[0]?",
             options=["False", "True", "Depends on the words", "1"],
             answer=1, explain="The empty prefix is split into zero words."),
        dict(kind="fill", q="Fill in the check for a last word starting at j.",
             code="for j in range(i):\n    if dp[___] and s[j:___] in word_set:\n        dp[i] = True\n        break",
             blanks=["j", "i"], explain="The part before (s[:j]) must be splittable and the last piece s[j:i] must be a word."),
    ],
    "dp-longest-rising": [
        dict(kind="mcq", q="Which definition makes the recurrence work?",
             options=["dp[i] = longest rising subsequence in the first i elements", "dp[i] = longest rising subsequence that ENDS at index i", "dp[i] = nums[i] + dp[i - 1]", "dp[i] = number of smaller elements"],
             answer=1, explain="Knowing the last element (nums[i]) tells you which earlier elements may come before it."),
        dict(kind="mcq", q="With that definition, where is the final answer?",
             options=["dp[0]", "dp[n - 1]", "max(dp)", "sum(dp)"],
             answer=2, explain="The best subsequence may end anywhere."),
        dict(kind="fill", q="Fill in the inner loop.",
             code="for j in range(i):\n    if nums[j] ___ nums[i]:\n        dp[i] = max(dp[i], dp[j] + ___)",
             blanks=["<", "1"], explain="Strictly smaller earlier values can precede nums[i]; extend their best by one."),
    ],
    "dp-equal-halves": [
        dict(kind="mcq", q="Total weight is 10. What do you actually need to find?",
             options=["Two subsets with sum 10", "One subset with sum 5", "The median weight", "A sorted order"],
             answer=1, explain="If one pile is 5, the rest is automatically 5."),
        dict(kind="mcq", q="Why loop the sums from high to low in `reachable`?",
             options=["It is faster", "So `reachable[s - x]` still means 'without x', and each weight is used at most once", "To find the largest sum first", "No reason"],
             answer=1, explain="Going up would let x be added again on top of a sum that already used x."),
        dict(kind="fill", q="Fill in the knapsack loop.",
             code="for x in nums:\n    for s in range(target, x - 1, ___):\n        if reachable[s - ___]:\n            reachable[s] = True",
             blanks=["-1", "x"], explain="Step down by 1; s is reachable if s - x was reachable before adding x."),
    ],
    "dp-best-run-sum": [
        dict(kind="mcq", q="cur = best sum of a stretch ending yesterday is -4. Today's gain is 3. What is the best stretch ending today?",
             options=["-1 (extend)", "3 (start fresh)", "-4", "0"],
             answer=1, explain="A negative history only drags you down: start fresh."),
        dict(kind="mcq", q="Why start `best` at nums[0] instead of 0?",
             options=["Style only", "If every number is negative, the answer is negative, and 0 would be wrong (an empty stretch is not allowed)", "To avoid an IndexError", "Because nums is sorted"],
             answer=1, explain="At least one day must be chosen."),
        dict(kind="fill", q="Fill in Kadane's update.",
             code="for x in nums[1:]:\n    cur = max(___, cur + x)\n    best = max(best, ___)",
             blanks=["x", "cur"], explain="Extend or restart, then remember the best seen."),
    ],
    "dp-circular-best-run": [
        dict(kind="mcq", q="A wrapping stretch leaves out which part of the array?",
             options=["Nothing", "A contiguous piece in the middle", "The first element", "Every other element"],
             answer=1, explain="So its sum is total minus that middle piece. To maximize, remove the most negative middle piece."),
        dict(kind="mcq", q="All numbers are negative, like [-3, -2, -3]. What does `total - min_run` give, and why is it wrong?",
             options=["-2, correct", "0: it removes everything, meaning an empty stretch, which is not allowed", "-8", "It raises an error"],
             answer=1, explain="Return the plain best run (-2) in that case."),
        dict(kind="fill", q="Fill in the final return.",
             code="if best_max < 0:\n    return best_max\nreturn max(best_max, total - ___)",
             blanks=["best_min"], explain="Wrap case: everything except the worst middle run."),
    ],
}


for _p in PROBLEMS:
    _p["learn"] = _LEARN[_p["id"]]
    if _p["id"] in _GUIDED_EXTRA:
        _p["guided"] = _GUIDED_EXTRA[_p["id"]]
