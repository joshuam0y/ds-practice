"""Patterns: 2-D Dynamic Programming."""
from lc_helpers import frame, grid, array, text, ints, word

# ---------- Visualizer traces ----------

LCS_CODE = """def lcs_length(a, b):
    m, n = len(a), len(b)
    # dp[i][j] = LCS length of a[:i] and b[:j]
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1     # both last letters join the LCS
            else:
                dp[i][j] = max(dp[i - 1][j],        # drop a's last letter
                               dp[i][j - 1])        # or drop b's last letter
    return dp[m][n]"""


def trace_lcs():
    a, b = "dance", "cane"
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    shown = [[0] * (n + 1)] + [[0] + [""] * n for _ in range(m)]
    rl = ["''"] + list(a)
    cl = ["''"] + list(b)
    frames = [frame(f"a = '{a}' (rows), b = '{b}' (columns). dp[i][j] = length of the longest common subsequence of the first i letters of a and the first j letters of b. "
                    "Row 0 and column 0 are the empty prefix: nothing in common, so they are 0 (base cases).",
                    grid(shown, "dp", row_labels=rl, col_labels=cl, highlight=[[0, j] for j in range(n + 1)] + [[i, 0] for i in range(1, m + 1)]),
                    line=4, vars={"i": "-", "j": "-", "a[i-1]": "-", "b[j-1]": "-", "dp[i][j]": "-"})]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
                note = (f"'{a[i - 1]}' == '{b[j - 1]}': a match. Both letters can end the common subsequence, so take the diagonal cell "
                        f"(the answer without both letters) and add 1: {dp[i - 1][j - 1]} + 1 = {dp[i][j]}.")
                reads = [[i - 1, j - 1]]
                line = 8
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
                note = (f"'{a[i - 1]}' != '{b[j - 1]}'. They can't both be the last letter, so drop one: above (drop '{a[i - 1]}') = {dp[i - 1][j]}, "
                        f"left (drop '{b[j - 1]}') = {dp[i][j - 1]}. Take the max: {dp[i][j]}.")
                reads = [[i - 1, j], [i, j - 1]]
                line = 10
            shown[i][j] = dp[i][j]
            frames.append(frame(note, grid(shown, "dp", row_labels=rl, col_labels=cl, highlight=reads, current=[i, j]),
                                line=line, vars={"i": i, "j": j, "a[i-1]": a[i - 1], "b[j-1]": b[j - 1], "dp[i][j]": dp[i][j]}))
    frames.append(frame(f"Done row by row, so every cell read was already filled. The answer is the bottom-right cell: {dp[m][n]} (the subsequence 'ane').",
                        grid(shown, "dp", row_labels=rl, col_labels=cl, current=[m, n]), text(dp[m][n], "return"),
                        line=12, vars={"i": m, "j": n, "a[i-1]": "-", "b[j-1]": "-", "dp[i][j]": dp[m][n]}))
    return frames


EDIT_CODE = """def edit_distance(a, b):
    m, n = len(a), len(b)
    # dp[i][j] = fewest edits to turn a[:i] into b[:j]
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1): dp[i][0] = i      # delete all i letters
    for j in range(n + 1): dp[0][j] = j      # insert all j letters
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]          # last letters match: free
            else:
                dp[i][j] = 1 + min(dp[i - 1][j],     # delete a's last letter
                                   dp[i][j - 1],     # insert b's last letter
                                   dp[i - 1][j - 1]) # replace one with the other
    return dp[m][n]"""


def trace_edit():
    a, b = "sun", "snow"
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    shown = [[""] * (n + 1) for _ in range(m + 1)]
    rl = ["''"] + list(a)
    cl = ["''"] + list(b)
    frames = [frame(f"Turn '{a}' (rows) into '{b}' (columns). dp[i][j] = fewest single-letter edits (insert, delete, replace) to turn the first i letters of a into the first j letters of b.",
                    grid(shown, "dp", row_labels=rl, col_labels=cl), line=4, vars={"i": "-", "j": "-", "dp[i][j]": "-"})]
    for i in range(m + 1):
        dp[i][0] = i
        shown[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
        shown[0][j] = j
    frames.append(frame("Base cases. Column 0: turning i letters into nothing takes i deletes. Row 0: turning nothing into j letters takes j inserts.",
                        grid(shown, "dp", row_labels=rl, col_labels=cl, highlight=[[0, j] for j in range(n + 1)] + [[i, 0] for i in range(1, m + 1)]),
                        line=6, vars={"i": "-", "j": "-", "dp[i][j]": "-"}))
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
                note = f"'{a[i - 1]}' == '{b[j - 1]}'. The last letters already agree, so no edit: copy the diagonal, {dp[i][j]}."
                reads = [[i - 1, j - 1]]
                line = 10
            else:
                d, ins, rep = dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]
                dp[i][j] = 1 + min(d, ins, rep)
                note = (f"'{a[i - 1]}' != '{b[j - 1]}'. Last edit options: delete '{a[i - 1]}' (above, {d}), insert '{b[j - 1]}' (left, {ins}), "
                        f"replace (diagonal, {rep}). 1 + min = {dp[i][j]}.")
                reads = [[i - 1, j], [i, j - 1], [i - 1, j - 1]]
                line = 12
            shown[i][j] = dp[i][j]
            frames.append(frame(note, grid(shown, "dp", row_labels=rl, col_labels=cl, highlight=reads, current=[i, j]),
                                line=line, vars={"i": i, "j": j, "dp[i][j]": dp[i][j]}))
    frames.append(frame(f"Answer in the bottom-right cell: {dp[m][n]} edits. One plan with that many: keep 's', replace 'u' with 'n', replace 'n' with 'o', insert 'w'.",
                        grid(shown, "dp", row_labels=rl, col_labels=cl, current=[m, n]), text(dp[m][n], "return"),
                        line=15, vars={"i": m, "j": n, "dp[i][j]": dp[m][n]}))
    return frames


ROUTES_CODE = """def count_routes(m, n):
    dp = [[0] * n for _ in range(m)]
    for r in range(m):
        for c in range(n):
            if r == 0 or c == 0:
                dp[r][c] = 1                          # edge cells: one straight route
            else:
                dp[r][c] = dp[r - 1][c] + dp[r][c - 1]  # came from above or from the left
    return dp[m - 1][n - 1]"""


def trace_routes():
    m, n = 3, 4
    dp = [[""] * n for _ in range(m)]
    frames = [frame("dp[r][c] = number of routes from the top-left corner to cell (r, c), moving only right or down.",
                    grid(dp, "dp"), line=2, vars={"r": "-", "c": "-", "dp[r][c]": "-"})]
    for r in range(m):
        for c in range(n):
            if r == 0 or c == 0:
                dp[r][c] = 1
                frames.append(frame(f"({r}, {c}) is on the top row or left column. The only way there is a straight line, so 1 route.",
                                    grid(dp, "dp", current=[r, c]), line=6, vars={"r": r, "c": c, "dp[r][c]": 1}))
            else:
                dp[r][c] = dp[r - 1][c] + dp[r][c - 1]
                frames.append(frame(f"Last move into ({r}, {c}) was down from ({r - 1}, {c}) or right from ({r}, {c - 1}). Add them: {dp[r - 1][c]} + {dp[r][c - 1]} = {dp[r][c]}.",
                                    grid(dp, "dp", highlight=[[r - 1, c], [r, c - 1]], current=[r, c]), line=8,
                                    vars={"r": r, "c": c, "dp[r][c]": dp[r][c]}))
    frames.append(frame(f"Answer: dp[{m - 1}][{n - 1}] = {dp[m - 1][n - 1]} routes.", grid(dp, "dp", current=[m - 1, n - 1]),
                        text(dp[m - 1][n - 1], "return"), line=9, vars={"r": m - 1, "c": n - 1, "dp[r][c]": dp[m - 1][n - 1]}))
    return frames


LESSON = dict(
    title="2-D Dynamic Programming",
    summary="The same DP recipe as 1-D, but each subproblem is described by TWO numbers (a cell in a grid, a prefix of each of two strings, a range l..r), so the answers live in a table instead of a list.",
    signals=[
        "A grid where you move only right/down (or down a triangle) and want a count, a min or a max.",
        "**Two strings** compared letter by letter: common subsequence, edit distance, interleaving, matching a pattern.",
        "One list plus a second quantity that changes: an amount or target sum (coins, knapsack), or a state (holding a stock or not).",
        "An answer for a range `l..r` built from smaller ranges inside it (palindromes, popping balloons): **interval DP**.",
        "Plain recursion with two arguments, like `solve(i, j)`, that keeps getting called with the same pair.",
    ],
    idea="""2-D DP is not a new idea. It is the 1-D recipe where the state needs two numbers. Ask yourself: "to describe a smaller version of this problem, what do I need to know?" If the answer is two things, the table is 2-D.

Common state shapes:

| Problem shape | State | Meaning |
| grid | `dp[r][c]` | answer for reaching cell (r, c) |
| two strings | `dp[i][j]` | answer for the first i letters of a and the first j letters of b |
| items + capacity | `dp[i][s]` | answer using the first i items with total s |
| range | `dp[l][r]` | answer for the piece from l to r |

### The 5-step recipe, 2-D edition

1. **Define `dp[i][j]` in words.** For strings, almost always "using the first i letters of a and the first j letters of b". Make the table `(m + 1) x (n + 1)` so row 0 and column 0 can mean "empty prefix".
2. **Last choice.** For two strings: look at the last letters `a[i - 1]` and `b[j - 1]`. Do they match? If not, which one do you drop or edit? For a grid: did you arrive from above or from the left?
3. **Base cases.** Row 0 and column 0 (empty prefix, top edge, left edge).
4. **Order.** Fill so every cell you read is ready. Reading up, left and up-left means row by row, left to right. Interval DP reads smaller ranges, so go by length.
5. **Answer location.** Usually the bottom-right cell `dp[m][n]`.

### Space optimization

If row `i` only reads row `i - 1` (and itself), keep one or two rows instead of the whole table: O(n) space instead of O(m x n). Do it **after** the full table works.""",
    template="""from functools import cache

# Top-down: recursion on two indexes, plus a cache
def solve_top_down(a, b):
    @cache
    def go(i, j):                       # answer for a[:i] and b[:j]
        if i == 0 or j == 0:            # base case: an empty prefix
            return 0
        if a[i - 1] == b[j - 1]:        # last letters match
            return go(i - 1, j - 1) + 1
        return max(go(i - 1, j), go(i, j - 1))   # drop one last letter
    return go(len(a), len(b))

# Bottom-up: the same recurrence in a table
def solve_bottom_up(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]   # (m+1) x (n+1), row/col 0 = empty
    for i in range(1, m + 1):                    # row by row
        for j in range(1, n + 1):                # left to right
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1  # up-left
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])   # up, left
    return dp[m][n]                              # bottom-right cell

# Space optimized: keep only the previous row
def solve_two_rows(a, b):
    prev = [0] * (len(b) + 1)                    # row i - 1
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)                 # row i
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = max(prev[j], cur[j - 1])
        prev = cur                               # row i becomes the previous row
    return prev[-1]""",
    example=dict(
        title="Longest common subsequence of 'dance' and 'cane'",
        problem="What is the longest sequence of letters that appears, in order (not necessarily next to each other), in both `dance` and `cane`?",
        walkthrough="""**Step 1, define:** `dp[i][j]` = LCS length of the first i letters of "dance" and the first j letters of "cane".

**Step 2, last choice:** compare the last letters `a[i - 1]` and `b[j - 1]`.
- If they are equal, they can both be the last letter of the common subsequence: `dp[i][j] = dp[i - 1][j - 1] + 1` (the diagonal cell, plus 1).
- If not, at least one of them is not in the LCS. Drop a's letter (the cell above) or b's letter (the cell to the left), whichever is better: `max(dp[i - 1][j], dp[i][j - 1])`.

**Step 3, base:** row 0 and column 0 are 0 (an empty string has nothing in common with anything).

**Step 4, order:** each cell reads above, left and up-left, so fill row by row, left to right.

**Step 5, answer:** `dp[5][4]`.

The finished table (rows are d, a, n, c, e; columns are c, a, n, e):

| | '' | c | a | n | e |
| '' | 0 | 0 | 0 | 0 | 0 |
| d | 0 | 0 | 0 | 0 | 0 |
| a | 0 | 0 | 1 | 1 | 1 |
| n | 0 | 0 | 1 | 2 | 2 |
| c | 0 | 1 | 1 | 2 | 2 |
| e | 0 | 1 | 1 | 2 | 3 |

The answer is 3 ("ane"). Step through the visual to watch each cell read its neighbors.""",
        visual=0,
    ),
    visuals=[
        dict(title="Longest common subsequence: the table filling cell by cell", code=LCS_CODE, trace=trace_lcs),
        dict(title="Edit distance: three neighbors, three kinds of edit", code=EDIT_CODE, trace=trace_edit),
        dict(title="Grid routes: each cell adds the cell above and the cell to the left", code=ROUTES_CODE, trace=trace_routes),
    ],
    sections=[
        dict(heading="One problem, three ways: counting grid routes",
             body="""Count routes from the top-left to the bottom-right of an `m x n` grid, moving only right or down.

**Define:** `routes(r, c)` = number of routes to cell (r, c). **Last move:** from above or from the left, so `routes(r, c) = routes(r - 1, c) + routes(r, c - 1)`. **Base:** the top row and left column have 1 route each.

Top-down (memoized recursion):

```python
@cache
def routes(r, c):
    if r == 0 or c == 0:
        return 1
    return routes(r - 1, c) + routes(r, c - 1)
return routes(m - 1, n - 1)
```

Bottom-up (full table): see the visual. Each cell is the sum of the cell above and the cell to the left.

Space optimized (one row): when you move down a row, `row[c]` still holds the value from the row above, and `row[c - 1]` was just updated to this row's value. So one list is enough:

```python
row = [1] * n                 # the top row
for _ in range(1, m):         # every other row
    for c in range(1, n):
        row[c] += row[c - 1]  # above (old row[c]) + left (new row[c-1])
return row[-1]
```

All three return the same number. O(m x n) time; space goes from O(m x n) to O(n).""", visual=2),
        dict(heading="Reading the neighbors: what each direction means",
             body="""In a two-string table, every direction means a different 'last choice':

- **Up-left (diagonal), `dp[i - 1][j - 1]`:** use both last letters (a match in LCS, a replace in edit distance).
- **Up, `dp[i - 1][j]`:** use up or drop a's last letter (a delete in edit distance).
- **Left, `dp[i][j - 1]`:** use up or drop b's last letter (an insert in edit distance).

Once you can say what each arrow means in your problem, the recurrence writes itself.""", visual=1),
    ],
    complexity="""- **Time = number of cells x work per cell.** Two strings of lengths m and n: O(m x n). Burst balloons and other interval DPs try every split point inside a range: O(n^3).
- **Space:** O(m x n) for the full table. If a row only reads the row above, keep one or two rows: O(n).
- Top-down with `@cache` has the same time, but the recursion can go m + n levels deep. Python limits that, so large inputs favor bottom-up.""",
    interview="""1. "This compares two strings, so I'll use dp[i][j] for the first i letters of one and the first j of the other." (Say the meaning first.)
2. "If the last letters match, I take dp[i - 1][j - 1] + 1. Otherwise I drop one of them and take the max of dp[i - 1][j] and dp[i][j - 1]."
3. "Row 0 and column 0 are the empty-prefix base cases. I fill row by row and the answer is dp[m][n]."
4. "There are m x n cells and each is O(1), so O(mn) time and space. Since each row only needs the previous row, I can cut space to O(n)."

Drawing a small table on the whiteboard (or in comments) is the fastest way to convince both you and the interviewer.""",
    mistakes=[
        "Building rows with `[[0] * n] * m`. That makes m references to the SAME row, so writing one cell changes a whole column. Use `[[0] * n for _ in range(m)]`.",
        "Mixing table indexes and string indexes: with an (m + 1) x (n + 1) table, cell (i, j) is about `a[i - 1]` and `b[j - 1]`.",
        "Forgetting the base row and column (empty prefix), or filling them with the wrong value (edit distance needs 0, 1, 2, ..., not all zeros).",
        "Filling in an order where a cell reads something not computed yet (interval DP must go by increasing length, not by row).",
        "Space-optimizing too early and overwriting a value you still needed (the diagonal). Get the full table right first.",
        "Mutating the input grid when the problem did not allow it. Copy it or use a separate table.",
    ],
    quiz=[
        dict(q="Why is `dp = [[0] * n] * m` a bug?",
             options=["It makes an n x m table instead of m x n", "Every row is the same list object, so changing one cell changes that column in every row", "Lists cannot be multiplied", "It is fine, just slower"],
             answer=1, explain="`* m` copies the reference, not the row. Use a list comprehension so each row is a new list."),
        dict(q="LCS table, `a[i - 1] == b[j - 1]`. Which cell do you build on?",
             options=["`dp[i - 1][j]`", "`dp[i][j - 1]`", "`dp[i - 1][j - 1]`", "`dp[i][j]`"],
             answer=2, explain="Both matching letters are used, so step back in both strings: the diagonal, plus 1."),
        dict(q="In edit distance, what is `dp[0][j]`?",
             options=["0", "j, because you must insert j letters", "1", "i"],
             answer=1, explain="Turning an empty string into j letters takes exactly j inserts."),
        dict(q="A cell reads the cell above and the cell to the left. Which fill order works?",
             options=["Bottom row first", "Row by row from the top, left to right in each row", "Right to left in each row", "Any order"],
             answer=1, explain="Top to bottom and left to right guarantees above and left are ready."),
        dict(q="When can a 2-D table be shrunk to one row?",
             options=["Never", "When each row only reads the row above it (and itself)", "When the grid is square", "When the answer is in the first row"],
             answer=1, explain="Older rows are never read again, so you only keep the latest one or two."),
    ],
    order=[
        "dp2-grid-routes", "dp2-grid-routes-blocked", "dp2-cheapest-grid-path", "dp2-triangle-descent", "dp2-shared-subsequence",
        "dp2-biggest-square", "dp2-coin-combos", "dp2-sign-assignments", "dp2-trade-with-cooldown", "dp2-edit-steps",
        "dp2-weave-strings", "dp2-longest-climb-in-grid", "dp2-count-hidden-copies", "dp2-pop-balloons", "dp2-wildcard-pattern",
    ],
)


# ---------- Random case helpers ----------

def _blocked_grid(r):
    rows, cols = r.randint(1, 8), r.randint(1, 8)
    g = [[1 if r.random() < 0.2 else 0 for _ in range(cols)] for _ in range(rows)]
    if r.random() < 0.7:
        g[0][0] = 0
        g[-1][-1] = 0
    return [g]


def _num_grid(r, lo=0, hi=9, max_side=8):
    rows, cols = r.randint(1, max_side), r.randint(1, max_side)
    return [[r.randint(lo, hi) for _ in range(cols)] for _ in range(rows)]


def _two_words(r, hi=12, alphabet="abc"):
    return [word(r, r.randint(0, hi), alphabet), word(r, r.randint(0, hi), alphabet)]


def _weave_case(r):
    s1, s2 = word(r, r.randint(0, 7), "ab"), word(r, r.randint(0, 7), "ab")
    if r.random() < 0.6:
        a, b, out = list(s1), list(s2), []
        while a or b:
            if a and (not b or r.random() < 0.5):
                out.append(a.pop(0))
            else:
                out.append(b.pop(0))
        s3 = "".join(out)
        if r.random() < 0.3 and s3:
            i = r.randrange(len(s3))
            s3 = s3[:i] + ("a" if s3[i] == "b" else "b") + s3[i + 1:]
    else:
        s3 = word(r, len(s1) + len(s2) + r.choice([0, 0, 1]), "ab")
    return [s1, s2, s3]


def _pattern_case(r):
    s = word(r, r.randint(0, 6), "ab")
    tokens = [r.choice(["a", "b", ".", "a*", "b*", ".*"]) for _ in range(r.randint(0, 5))]
    return [s, "".join(tokens)]


def _triangle(r, rows=None):
    rows = rows or r.randint(1, 10)
    return [[r.randint(-9, 9) for _ in range(k + 1)] for k in range(rows)]


def _square_grid(r):
    rows, cols = r.randint(1, 7), r.randint(1, 7)
    p = r.choice([0.5, 0.75, 0.9])
    return [[[1 if r.random() < p else 0 for _ in range(cols)] for _ in range(rows)]]


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="dp2-grid-routes",
        title="Delivery Routes Across a City Grid",
        difficulty="Medium",
        tags=["Dynamic Programming", "Math", "Grid"],
        statement="""A delivery robot starts at the top-left corner of a city grid with `m` rows and `n` columns and must reach the bottom-right corner. It can only move **right** or **down**, one block at a time.

Return the number of different routes.""",
        fn="count_routes",
        params=[("m", "int"), ("n", "int")],
        ret="int",
        examples=[
            dict(args=[3, 4], explain="10 routes. Each one is 2 downs and 3 rights in some order."),
            dict(args=[2, 2], explain="Right then down, or down then right."),
            dict(args=[1, 5], explain="A single row: only one straight route."),
        ],
        constraints=["1 <= m, n <= 100", "The answer can be large; Python integers handle it."],
        hints=[
            "Think about the last move into the bottom-right cell.",
            "It came from the cell above or the cell to the left. Routes through those two never overlap.",
            "routes(r, c) = routes(r - 1, c) + routes(r, c - 1). Cells on the top row or left column have exactly 1 route.",
            "You only need the previous row, so one list of length n is enough.",
        ],
        solution="""class Solution:
    def count_routes(self, m: int, n: int) -> int:
        row = [1] * n
        for _ in range(1, m):
            for c in range(1, n):
                row[c] += row[c - 1]
        return row[-1]
""",
        walkthrough=[
            ["row = [1] * n", "The top row: every cell there has exactly one route (keep moving right). This is the base case row."],
            ["for _ in range(1, m):", "Compute each of the remaining m - 1 rows, reusing the same list."],
            ["for c in range(1, n):", "Column 0 stays 1 (only straight down reaches it), so start at column 1."],
            ["row[c] += row[c - 1]", "Before this line row[c] still holds the value from the row ABOVE. row[c - 1] was already updated to THIS row's value (the cell to the left). Their sum is the recurrence: from above + from the left."],
            ["return row[-1]", "The last cell of the last row is the bottom-right corner."],
        ],
        approach="""**Define:** `dp[r][c]` = routes to (r, c). **Last move:** from above or from the left, so add them. **Base:** top row and left column are 1. **Order:** row by row. **Answer:** `dp[m - 1][n - 1]`.

The lesson shows all three versions (memoized recursion, full table, one row). The solution uses one row because each row only reads the row above.

Math shortcut: every route is `m - 1` downs and `n - 1` rights in some order, so the answer is `comb(m + n - 2, m - 1)`. Good to mention, but interviewers usually want the DP.""",
        complexity=["O(m x n)", "O(n)"],
        tests=[
            dict(args=[1, 1], note="single cell: one route (do nothing)"),
            dict(args=[1, 7], note="single row"),
            dict(args=[7, 1], note="single column"),
            dict(args=[2, 3], note="small rectangle"),
            dict(args=[5, 5], note="square"),
            dict(args=[10, 3], note="tall and thin"),
            dict(args=[18, 18], note="larger square: plain recursion times out"),
            dict(args=[100, 100], note="largest grid, huge answer"),
        ],
        gen=lambda r: [r.randint(1, 30), r.randint(1, 30)],
        n_random=6,
        brute="""class Solution:
    def count_routes(self, m, n):
        return comb(m + n - 2, m - 1)
""",
        guided=[
            dict(kind="mcq", q="The robot just arrived at cell (r, c), not on an edge. Where could it have been one move earlier?",
                 options=["Only (r - 1, c)", "(r - 1, c) or (r, c - 1)", "(r + 1, c) or (r, c + 1)", "Any cell in row r"],
                 answer=1, explain="Moves are right or down, so the previous cell is above or to the left. That is the 'last choice'."),
            dict(kind="mcq", q="How many routes reach a cell on the top row?",
                 options=["0", "1", "c", "It depends on m"],
                 answer=1, explain="On the top row you can never have moved down, so the only route is straight right. These are base cases."),
            dict(kind="fill", q="Fill in the full-table recurrence.",
                 code="dp = [[1] * n for _ in range(m)]\nfor r in range(1, m):\n    for c in range(1, n):\n        dp[r][c] = dp[___][c] + dp[r][___]\nreturn dp[m - 1][n - 1]",
                 blanks=["r-1", "c-1"], explain="From above (r - 1, c) plus from the left (r, c - 1). Starting the table at all 1s sets the top row and left column."),
        ],
        mistake_hints={"TLE": "Plain recursion makes the same calls over and over. Use `@cache` or fill the table row by row.",
                       "wrong": "Check the base cases: the whole top row and left column are 1. A 1 x 1 grid has 1 route.",
                       "IndexError": "If you build a table, it is m rows of n columns: `[[0] * n for _ in range(m)]`, indexed dp[r][c]."},
    ),
    dict(
        id="dp2-grid-routes-blocked",
        title="Delivery Routes Around Road Work",
        difficulty="Medium",
        tags=["Dynamic Programming", "Grid"],
        statement="""Same robot, same rules (start top-left, end bottom-right, move only right or down), but some blocks are closed for road work. `grid[r][c]` is `1` if the block is closed and `0` if it is open. The robot can never enter a closed block, including the start or the end.

Return the number of routes.""",
        fn="count_open_routes",
        params=[("grid", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[0, 0, 0], [0, 1, 0], [0, 0, 0]]], explain="The middle is closed. Go around the top or around the bottom: 2 routes."),
            dict(args=[[[0, 1], [0, 0]]], explain="Only down then right."),
            dict(args=[[[1, 0], [0, 0]]], explain="The start itself is closed: 0 routes."),
        ],
        constraints=["1 <= rows, cols <= 50", "grid[r][c] is 0 or 1", "The answer fits in a 64-bit integer for these sizes (Python does not care)."],
        hints=[
            "Same recurrence as the open grid. What changes at a closed block?",
            "No route can end on a closed block, so its count is 0. That 0 then flows into its neighbors automatically.",
            "Careful with the edges: a closed block on the top row blocks every cell to its right on that row.",
        ],
        solution="""class Solution:
    def count_open_routes(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        dp = [[0] * cols for _ in range(rows)]
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 1:
                    dp[r][c] = 0
                elif r == 0 and c == 0:
                    dp[r][c] = 1
                else:
                    from_above = dp[r - 1][c] if r > 0 else 0
                    from_left = dp[r][c - 1] if c > 0 else 0
                    dp[r][c] = from_above + from_left
        return dp[rows - 1][cols - 1]
""",
        walkthrough=[
            ["dp = [[0] * cols for _ in range(rows)]", "dp[r][c] = routes from the start to (r, c). A comprehension so every row is its own list."],
            ["for r in range(rows): for c in range(cols):", "Row by row, left to right, so the cell above and the cell to the left are always done."],
            ["if grid[r][c] == 1: dp[r][c] = 0", "Closed block: no route can stand here. The 0 automatically stops routes from passing through."],
            ["elif r == 0 and c == 0: dp[r][c] = 1", "Base case: the open start has one route (stand still)."],
            ["from_above = dp[r - 1][c] if r > 0 else 0", "Routes whose last move was down. On the top row there is no cell above, so 0."],
            ["from_left = dp[r][c - 1] if c > 0 else 0", "Routes whose last move was right. In the left column there is no cell to the left."],
            ["dp[r][c] = from_above + from_left", "The two groups never overlap, so add them."],
            ["return dp[rows - 1][cols - 1]", "Routes to the bottom-right (0 if it is closed)."],
        ],
        approach="""Same 5 steps as the open grid. The only change: a closed block gets 0. Handling the edges with "if r > 0 else 0" instead of pre-filling the first row with 1s is what makes this correct, because on the top row a closed block must cut off everything to its right.

Space optimization: one list `row` where `row[c] = 0 if closed else row[c] + row[c - 1]`.""",
        complexity=["O(rows x cols)", "O(rows x cols), or O(cols) with one row"],
        tests=[
            dict(args=[[[0]]], note="single open cell"),
            dict(args=[[[1]]], note="single closed cell"),
            dict(args=[[[0, 0, 0, 0]]], note="one open row"),
            dict(args=[[[0, 1, 0]]], note="one row with a block: no route"),
            dict(args=[[[0], [0], [1]]], note="end is closed"),
            dict(args=[[[0, 0], [1, 1], [0, 0]]], note="a full wall across the grid"),
            dict(args=[[[0, 0, 1], [0, 0, 0], [1, 0, 0]]], note="corners blocked off the main paths"),
            dict(args=[[[0] * 30 for _ in range(30)]], note="large open grid"),
            dict(args=[[[1 if (r * 7 + c * 3) % 11 == 0 and (r, c) not in ((0, 0), (39, 39)) else 0 for c in range(40)] for r in range(40)]], note="large grid with scattered blocks"),
        ],
        gen=_blocked_grid,
        brute="""class Solution:
    def count_open_routes(self, grid):
        rows, cols = len(grid), len(grid[0])
        @cache
        def go(r, c):
            # routes from (r, c) to the bottom-right
            if r >= rows or c >= cols or grid[r][c] == 1:
                return 0
            if (r, c) == (rows - 1, cols - 1):
                return 1
            return go(r + 1, c) + go(r, c + 1)
        return go(0, 0)
""",
        guided=[
            dict(kind="mcq", q="What should dp[r][c] be for a closed block?",
                 options=["1", "0", "The same as the cell above", "Skip it and leave whatever is there"],
                 answer=1, explain="No route can end on a closed block. Setting it to 0 also means it contributes nothing to its neighbors."),
            dict(kind="mcq", q="The top row is `[0, 1, 0, 0]`. How many routes reach the last cell of that row?",
                 options=["1", "0", "2", "3"],
                 answer=1, explain="On the top row the only route is straight right, and the block cuts it. Pre-filling the whole first row with 1 would be a bug."),
            dict(kind="fill", q="Fill in the edge-safe neighbor reads.",
                 code="from_above = dp[r - 1][c] if r > ___ else 0\nfrom_left = dp[r][c - 1] if ___ > 0 else 0\ndp[r][c] = from_above + from_left",
                 blanks=["0", "c"], explain="Only read a neighbor that exists. Missing neighbors contribute 0."),
        ],
        mistake_hints={"wrong": "Check a closed start or end (answer 0) and a closed block on the first row or column: it must block every cell after it on that edge.",
                       "IndexError": "Reading dp[r - 1][c] on row 0 gives dp[-1][c] in Python (the LAST row), which is a silent bug, not an error. Guard with `if r > 0`."},
    ),
    dict(
        id="dp2-cheapest-grid-path",
        title="Cheapest Path Through a Toll Grid",
        difficulty="Medium",
        tags=["Dynamic Programming", "Grid"],
        statement="""Every cell of a grid has a non-negative toll `grid[r][c]`. You start at the top-left and end at the bottom-right, moving only right or down. You pay the toll of every cell you visit, including the first and the last.

Return the smallest possible total toll.""",
        fn="min_path_cost",
        params=[("grid", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[1, 4, 2], [1, 7, 1], [5, 1, 1]]], explain="1 -> 1 -> 5 -> 1 -> 1 = 9 or 1 -> 4 -> 2 -> 1 -> 1 = 9. Both cost 9."),
            dict(args=[[[3, 2, 9]]], explain="One row: you must pay all of it, 14."),
        ],
        constraints=["1 <= rows, cols <= 100", "0 <= grid[r][c] <= 100"],
        hints=[
            "Same shape as counting routes, but now you want a minimum instead of a count.",
            "The cheapest way to (r, c) came from the cheaper of (r - 1, c) and (r, c - 1), plus this cell's toll.",
            "Edges have only one neighbor: the top row only from the left, the left column only from above.",
        ],
        solution="""class Solution:
    def min_path_cost(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        dp = [[0] * cols for _ in range(rows)]
        for r in range(rows):
            for c in range(cols):
                if r == 0 and c == 0:
                    dp[r][c] = grid[0][0]
                elif r == 0:
                    dp[r][c] = dp[r][c - 1] + grid[r][c]
                elif c == 0:
                    dp[r][c] = dp[r - 1][c] + grid[r][c]
                else:
                    dp[r][c] = min(dp[r - 1][c], dp[r][c - 1]) + grid[r][c]
        return dp[rows - 1][cols - 1]
""",
        walkthrough=[
            ["dp = [[0] * cols for _ in range(rows)]", "dp[r][c] = cheapest total toll to reach (r, c), including its own toll."],
            ["if r == 0 and c == 0: dp[r][c] = grid[0][0]", "Base case: you start here and pay its toll."],
            ["elif r == 0: dp[r][c] = dp[r][c - 1] + grid[r][c]", "Top row: the only way in is from the left."],
            ["elif c == 0: dp[r][c] = dp[r - 1][c] + grid[r][c]", "Left column: the only way in is from above."],
            ["else: dp[r][c] = min(dp[r - 1][c], dp[r][c - 1]) + grid[r][c]", "Last move came from above or from the left. Take the cheaper one and pay this cell."],
            ["return dp[rows - 1][cols - 1]", "Cheapest total to the bottom-right."],
        ],
        approach="""Grid DP with `min` instead of `+`. **Define** dp[r][c] = cheapest cost to reach (r, c). **Last move:** from above or left. **Recurrence:** `min(above, left) + grid[r][c]`. **Base:** start cell, then the edges. **Answer:** bottom-right.

You may update `grid` in place to save memory, but say so in an interview: changing the caller's input is a side effect.""",
        complexity=["O(rows x cols)", "O(rows x cols), or O(cols) with one row"],
        tests=[
            dict(args=[[[0]]], note="single zero cell"),
            dict(args=[[[7]]], note="single cell, pay it"),
            dict(args=[[[1], [2], [3]]], note="single column"),
            dict(args=[[[0, 0], [0, 0]]], note="all zeros"),
            dict(args=[[[1, 100, 100], [1, 100, 100], [1, 1, 1]]], note="go down then right"),
            dict(args=[[[1, 1, 1], [100, 100, 1], [100, 100, 1]]], note="go right then down"),
            dict(args=[[[5, 5, 5], [5, 5, 5]]], note="all equal tolls"),
            dict(args=[[[(r * 31 + c * 17) % 101 for c in range(60)] for r in range(60)]], note="large grid"),
        ],
        gen=lambda r: [_num_grid(r)],
        brute="""class Solution:
    def min_path_cost(self, grid):
        # Dijkstra over cells: a completely different method that also finds the cheapest path
        rows, cols = len(grid), len(grid[0])
        best = {(0, 0): grid[0][0]}
        heap = [(grid[0][0], 0, 0)]
        while heap:
            d, r, c = heappop(heap)
            if (r, c) == (rows - 1, cols - 1):
                return d
            if d > best[(r, c)]:
                continue
            for nr, nc in ((r + 1, c), (r, c + 1)):
                if nr < rows and nc < cols:
                    nd = d + grid[nr][nc]
                    if nd < best.get((nr, nc), float("inf")):
                        best[(nr, nc)] = nd
                        heappush(heap, (nd, nr, nc))
""",
        guided=[
            dict(kind="mcq", q="Counting routes ADDS the two neighbors. What do you do with them here?",
                 options=["Add them", "Take the min, then add this cell's toll", "Take the max", "Multiply them"],
                 answer=1, explain="We want the single cheapest way in, so pick the cheaper neighbor, then pay for the current cell."),
            dict(kind="mcq", q="What is dp for a cell on the top row (not the corner)?",
                 options=["Its own toll", "dp of the cell to its left plus its own toll", "0", "min of left and above"],
                 answer=1, explain="There is no cell above, so the only way in is from the left. Using min with a missing neighbor is the usual bug here."),
            dict(kind="fill", q="Fill in the inside-cell recurrence.",
                 code="dp[r][c] = ___(dp[r - 1][c], dp[r][c - 1]) + ___",
                 blanks=["min", "grid[r][c]"], explain="Cheaper of above and left, plus the toll of this cell."),
        ],
        mistake_hints={"wrong": "The start cell's toll counts. Edges have only one neighbor. And watch out for dp[-1][c] on row 0: in Python that silently reads the last row.",
                       "TLE": "Trying every path is exponential. Each cell only needs the cheapest cost of its two neighbors."},
    ),
    dict(
        id="dp2-triangle-descent",
        title="Cheapest Descent Down a Number Pyramid",
        difficulty="Medium",
        tags=["Dynamic Programming", "Array"],
        statement="""A pyramid of numbers has `triangle[k]` with `k + 1` numbers on row `k`. You start at the top and move down one row at a time. From position `i` on a row you may step to position `i` or `i + 1` on the next row.

Return the smallest possible sum of the numbers on a path from the top to the bottom row. Do not change `triangle`.""",
        fn="min_descent",
        params=[("triangle", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[3], [6, 2], [1, 9, 8], [5, 4, 7, 2]]], explain="3 + 6 + 1 + 4 = 14 beats 3 + 2 + 8 + 2 = 15."),
            dict(args=[[[-4]]], explain="Only the top."),
        ],
        constraints=["1 <= rows <= 200", "-10^4 <= triangle[k][i] <= 10^4"],
        hints=[
            "Going top-down, the bottom row has many end points. What if you go bottom-up instead?",
            "Let best[i] on row k be the cheapest sum from (k, i) down to the bottom. On the bottom row it is just the number.",
            "best on row k at i = triangle[k][i] + min(best below at i, best below at i + 1). Reuse one list.",
        ],
        solution="""class Solution:
    def min_descent(self, triangle: List[List[int]]) -> int:
        best = triangle[-1][:]
        for k in range(len(triangle) - 2, -1, -1):
            for i in range(k + 1):
                best[i] = triangle[k][i] + min(best[i], best[i + 1])
        return best[0]
""",
        walkthrough=[
            ["best = triangle[-1][:]", "best[i] = cheapest sum from position i of the current row to the bottom. For the bottom row that is the number itself (base case). `[:]` copies so we never change the input."],
            ["for k in range(len(triangle) - 2, -1, -1):", "Go from the second-to-last row up to the top row. Each row reads the row below, which is already done."],
            ["for i in range(k + 1):", "Row k has k + 1 positions."],
            ["best[i] = triangle[k][i] + min(best[i], best[i + 1])", "Next step is down to i or i + 1: take the cheaper. Left to right is safe: best[i + 1] still holds the row below because we have not overwritten it yet."],
            ["return best[0]", "The top has one position; best[0] is its cheapest descent."],
        ],
        approach="""**Define** best(k, i) = cheapest sum from (k, i) to the bottom. **Choice:** step to (k + 1, i) or (k + 1, i + 1). **Base:** the bottom row. **Order:** bottom row up. **Answer:** best(0, 0).

Bottom-up direction is the trick: top-down would end at many bottom cells and need a `min` at the end, while bottom-up ends at the single top cell. One list of length n is enough (O(n) space).""",
        complexity=["O(n^2) for n rows (that is the number of cells)", "O(n)"],
        tests=[
            dict(args=[[[0]]], note="single zero"),
            dict(args=[[[1], [2, 3]]], note="two rows"),
            dict(args=[[[-1], [2, 3], [1, -1, -3]]], note="negatives: greedy picking the smaller child fails"),
            dict(args=[[[1], [1, 1], [1, 1, 1]]], note="all ones"),
            dict(args=[[[5], [9, 1], [1, 9, 9]]], note="greedy goes right but left is better"),
            dict(args=[[[-10000], [-10000, -10000], [-10000, -10000, -10000]]], note="extreme negative values"),
            dict(args=[[[((k * 13 + i * 7) % 41) - 20 for i in range(k + 1)] for k in range(150)]], note="150 rows"),
            dict(args=[[[2], [3, 4], [6, 5, 7], [4, 1, 8, 3]]], note="four rows"),
        ],
        gen=lambda r: [_triangle(r)],
        brute="""class Solution:
    def min_descent(self, triangle):
        @cache
        def go(k, i):
            if k == len(triangle) - 1:
                return triangle[k][i]
            return triangle[k][i] + min(go(k + 1, i), go(k + 1, i + 1))
        return go(0, 0)
""",
        mistake_hints={"wrong": "Greedy (always step to the smaller child) fails. Also copy the bottom row so you don't modify the input.",
                       "IndexError": "Row k has k + 1 entries, and from i you may go to i or i + 1 on the next row."},
    ),
    dict(
        id="dp2-shared-subsequence",
        title="Longest Shared Subsequence of Two Logs",
        difficulty="Medium",
        tags=["Dynamic Programming", "String"],
        statement="""Two event logs are written as strings `a` and `b`, one letter per event. A **subsequence** keeps some letters in order, possibly with gaps.

Return the length of the longest string that is a subsequence of both `a` and `b`.""",
        fn="lcs_length",
        params=[("a", "str"), ("b", "str")],
        ret="int",
        examples=[
            dict(args=["dance", "cane"], explain="\"ane\" appears in order in both. Length 3."),
            dict(args=["xyz", "zyx"], explain="Any single letter works, but no two letters appear in the same order in both. Length 1."),
            dict(args=["data", "math"], explain="\"at\" appears in both. Length 2."),
        ],
        constraints=["0 <= len(a), len(b) <= 150", "Lowercase letters."],
        hints=[
            "Compare the LAST letters of a and b.",
            "If they are equal, use both and solve the rest. If not, one of them is not used: drop a's last letter or b's last letter.",
            "dp[i][j] for the first i letters of a and first j of b. Match: dp[i - 1][j - 1] + 1. Else: max(dp[i - 1][j], dp[i][j - 1]). Row 0 and column 0 are 0.",
        ],
        solution="""class Solution:
    def lcs_length(self, a: str, b: str) -> int:
        m, n = len(a), len(b)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if a[i - 1] == b[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1] + 1
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
        return dp[m][n]
""",
        walkthrough=[
            ["dp = [[0] * (n + 1) for _ in range(m + 1)]", "dp[i][j] = LCS length of a[:i] and b[:j]. One extra row and column for the empty prefix, which are all 0 (base cases)."],
            ["for i in range(1, m + 1): for j in range(1, n + 1):", "Row by row, left to right: up, left and up-left are ready."],
            ["if a[i - 1] == b[j - 1]:", "Table cell (i, j) talks about letters a[i - 1] and b[j - 1] (the off-by-one from the extra row/column)."],
            ["dp[i][j] = dp[i - 1][j - 1] + 1", "Equal last letters: use them as the last letter of the common subsequence, plus the best for both shorter prefixes."],
            ["dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])", "Different: at least one of them is unused. Drop a's last (above) or b's last (left), whichever keeps more."],
            ["return dp[m][n]", "Both full strings."],
        ],
        approach="""This is the lesson's example; step through the visual. **Define** dp[i][j] for prefixes. **Last choice:** match the last letters, or drop one. **Base:** empty prefix = 0. **Order:** row by row. **Answer:** dp[m][n]. Each row only reads the row above, so two rows (O(n) space) also work.""",
        complexity=["O(m x n)", "O(m x n), or O(n) with two rows"],
        tests=[
            dict(args=["", ""], note="both empty"),
            dict(args=["abc", ""], note="one empty"),
            dict(args=["a", "a"], note="single equal letter"),
            dict(args=["a", "b"], note="single different letter"),
            dict(args=["abcd", "abcd"], note="identical strings"),
            dict(args=["aaaa", "aa"], note="repeated letters"),
            dict(args=["abcde", "edcba"], note="reversed"),
            dict(args=["ab" * 75, "ba" * 75], note="long strings, offset pattern"),
            dict(args=["abcdefghij" * 15, "acegi" * 30], note="long strings"),
        ],
        gen=lambda r: _two_words(r),
        brute="""class Solution:
    def lcs_length(self, a, b):
        @cache
        def go(i, j):
            # LCS of a[i:] and b[j:]
            if i == len(a) or j == len(b):
                return 0
            if a[i] == b[j]:
                return 1 + go(i + 1, j + 1)
            return max(go(i + 1, j), go(i, j + 1))
        return go(0, 0)
""",
        mistake_hints={"wrong": "Cell (i, j) compares a[i - 1] and b[j - 1]. On a match use the DIAGONAL plus 1, not max(...) + 1.",
                       "IndexError": "The table is (len(a) + 1) x (len(b) + 1). Loop i to m and j to n inclusive.",
                       "TLE": "Plain recursion on (i, j) repeats pairs. Add `@cache` or fill a table."},
    ),
    dict(
        id="dp2-biggest-square",
        title="Largest Solid Square in a Field",
        difficulty="Medium",
        tags=["Dynamic Programming", "Grid", "Matrix"],
        statement="""A field map is a grid of `0` (rock) and `1` (grass). Return the **area** of the largest square made only of grass cells.""",
        fn="largest_square_area",
        params=[("grid", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[1, 1, 0], [1, 1, 1], [0, 1, 1]]], explain="Two 2 x 2 squares of grass exist. Area 4."),
            dict(args=[[[0, 1], [1, 0]]], explain="Only single cells: area 1."),
            dict(args=[[[0]]], explain="No grass at all: 0."),
        ],
        constraints=["1 <= rows, cols <= 150", "grid[r][c] is 0 or 1"],
        hints=[
            "Let dp[r][c] be the side of the biggest grass square whose BOTTOM-RIGHT corner is (r, c).",
            "A square of side k ending at (r, c) needs squares of side k - 1 ending above, to the left, and up-left.",
            "dp[r][c] = 1 + min(above, left, up-left) when the cell is grass, else 0. Answer: (max side) squared.",
        ],
        solution="""class Solution:
    def largest_square_area(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])
        dp = [[0] * (cols + 1) for _ in range(rows + 1)]
        side = 0
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] == 1:
                    dp[r + 1][c + 1] = 1 + min(dp[r][c + 1], dp[r + 1][c], dp[r][c])
                    side = max(side, dp[r + 1][c + 1])
        return side * side
""",
        walkthrough=[
            ["dp = [[0] * (cols + 1) for _ in range(rows + 1)]", "dp[r + 1][c + 1] = side of the biggest grass square with bottom-right corner at grid cell (r, c). The extra row and column of zeros mean we never need edge checks."],
            ["side = 0", "Biggest side seen anywhere. 0 if there is no grass."],
            ["if grid[r][c] == 1:", "Rock cells stay 0: no square can end on rock."],
            ["dp[r + 1][c + 1] = 1 + min(dp[r][c + 1], dp[r + 1][c], dp[r][c])", "Above, left and up-left. The square can only grow as far as the SMALLEST of the three allows; any gap in one of them blocks a bigger square."],
            ["side = max(side, dp[r + 1][c + 1])", "The best square can end anywhere ('ending at' DP), so track the max."],
            ["return side * side", "The problem asks for area, not side."],
        ],
        approach="""An **'ending at'** grid DP. **Define** dp at (r, c) = side of the largest square with its bottom-right corner there. **Recurrence:** `1 + min(up, left, up-left)` for grass. **Base:** padding of zeros. **Answer:** max side, squared.

Why min? Draw a 3 x 3 square ending at (r, c): it contains a 2 x 2 square ending above, one ending to the left and one ending up-left. If any of those is smaller, the 3 x 3 is impossible.""",
        complexity=["O(rows x cols)", "O(rows x cols), or O(cols) with one row plus a saved diagonal"],
        tests=[
            dict(args=[[[1]]], note="single grass cell"),
            dict(args=[[[0, 0], [0, 0]]], note="no grass"),
            dict(args=[[[1, 1], [1, 1]]], note="the whole grid"),
            dict(args=[[[1, 1, 1, 1]]], note="one row: squares are 1 x 1 only"),
            dict(args=[[[1, 1, 1], [1, 0, 1], [1, 1, 1]]], note="hole in the middle"),
            dict(args=[[[0, 1, 1, 1], [1, 1, 1, 1], [0, 1, 1, 1]]], note="3 x 3 not at the top-left"),
            dict(args=[[[1, 1, 0, 1, 1], [1, 1, 0, 1, 1]]], note="two 2 x 2 squares split by rock"),
            dict(args=[[[1] * 40 for _ in range(40)]], note="large all-grass grid"),
            dict(args=[[[0 if (r + c) % 9 == 0 else 1 for c in range(40)] for r in range(30)]], note="large grid with diagonal rock lines"),
        ],
        gen=_square_grid,
        brute="""class Solution:
    def largest_square_area(self, grid):
        rows, cols = len(grid), len(grid[0])
        best = 0
        for r in range(rows):
            for c in range(cols):
                k = 1
                while r + k <= rows and c + k <= cols and all(grid[x][y] == 1 for x in range(r, r + k) for y in range(c, c + k)):
                    best = max(best, k)
                    k += 1
        return best * best
""",
        mistake_hints={"wrong": "Return the AREA (side squared). The recurrence uses min of all THREE neighbors, including up-left.",
                       "IndexError": "Pad the table with an extra row and column of zeros, or guard r > 0 and c > 0."},
    ),
    dict(
        id="dp2-coin-combos",
        title="Ways to Make Change",
        difficulty="Medium",
        tags=["Dynamic Programming", "Knapsack"],
        statement="""A vending machine accepts coins with the values in `coins` (all different, unlimited supply). Return how many different **combinations** of coins add up to exactly `amount`. Order does not matter: 1 + 2 and 2 + 1 are the same combination.""",
        fn="count_combos",
        params=[("amount", "int"), ("coins", "List[int]")],
        ret="int",
        examples=[
            dict(args=[5, [1, 2, 5]], explain="5, 2+2+1, 2+1+1+1, 1+1+1+1+1. Four combinations."),
            dict(args=[3, [2]], explain="No way to make 3 from 2s."),
            dict(args=[0, [7]], explain="One way to make 0: use no coins."),
        ],
        constraints=["0 <= amount <= 300", "1 <= len(coins) <= 30", "1 <= coins[i] <= 500, all different"],
        hints=[
            "The 'last coin' idea from the fewest-coins problem counts 1+2 and 2+1 separately. You need to avoid that.",
            "Decide coin types one at a time: 'using only the first i coin types, how many ways make amount a?'",
            "dp[i][a] = dp[i - 1][a] (use none of coin i) + dp[i][a - coin] (use at least one more coin i).",
            "As one list: loop over coins OUTSIDE, amounts inside going up: ways[a] += ways[a - c].",
        ],
        solution="""class Solution:
    def count_combos(self, amount: int, coins: List[int]) -> int:
        ways = [0] * (amount + 1)
        ways[0] = 1
        for c in coins:
            for a in range(c, amount + 1):
                ways[a] += ways[a - c]
        return ways[amount]
""",
        walkthrough=[
            ["ways = [0] * (amount + 1)", "ways[a] = number of combinations making a, using the coin types handled so far."],
            ["ways[0] = 1", "Base case: one way to make 0, the empty combination. Every combination is built on top of it."],
            ["for c in coins:", "Coin types in the OUTER loop. Each combination is then built in one fixed coin order, so it is counted once."],
            ["for a in range(c, amount + 1):", "Amounts going UP. Going up means ways[a - c] already includes coin c, so c can be used again (unlimited supply)."],
            ["ways[a] += ways[a - c]", "Before the add, ways[a] counts combinations without any more c (old value). Adding ways[a - c] counts the ones that use at least one more c."],
            ["return ways[amount]", "All coin types considered."],
        ],
        approach="""The 2-D state is **(which coin types are allowed, amount)**. `dp[i][a] = dp[i - 1][a] + dp[i][a - coins[i - 1]]`: skip this coin type entirely, or use one more of it. Squeeze to one row.

Loop order matters and is a classic interview question:
- **coins outside, amounts inside** counts combinations (this problem).
- **amounts outside, coins inside** counts ordered sequences (1+2 and 2+1 are different), like the stair problem.

Compare with 0/1 knapsack (equal piles problem), where the amount loop goes DOWN so each item is used at most once. Here it goes UP because coins are unlimited.""",
        complexity=["O(len(coins) x amount)", "O(amount)"],
        tests=[
            dict(args=[0, [1, 2]], note="amount zero: one empty combination"),
            dict(args=[1, [2]], note="impossible"),
            dict(args=[10, [10]], note="one coin exactly"),
            dict(args=[4, [1, 2, 3]], note="order must not matter (4 combinations, not 7)"),
            dict(args=[7, [2, 4]], note="odd amount with even coins"),
            dict(args=[100, [500]], note="coin bigger than the amount"),
            dict(args=[300, [1, 2, 5, 10, 20, 50, 100, 200]], note="large amount, many coins"),
            dict(args=[250, [3, 7, 11]], note="large amount, few coins"),
        ],
        gen=lambda r: [r.randint(0, 80), sorted(r.sample(range(1, 25), r.randint(1, 5)))],
        brute="""class Solution:
    def count_combos(self, amount, coins):
        @cache
        def go(i, rest):
            # ways to make rest using coins[i:]
            if rest == 0:
                return 1
            if i == len(coins) or rest < 0:
                return 0
            return go(i, rest - coins[i]) + go(i + 1, rest)
        return go(0, amount)
""",
        mistake_hints={"wrong": "If your answer is too big, you counted orders (1+2 and 2+1). Put the coin loop OUTSIDE the amount loop. And ways[0] = 1.",
                       "TLE": "Use the one-list DP: O(len(coins) x amount)."},
    ),
    dict(
        id="dp2-sign-assignments",
        title="Plus or Minus to Hit a Target",
        difficulty="Medium",
        tags=["Dynamic Programming", "Hash Map", "Backtracking"],
        statement="""Put a `+` or a `-` in front of every number in `nums` (all numbers must be used, in order), then add everything up. Return how many sign choices give exactly `target`.""",
        fn="count_sign_ways",
        params=[("nums", "List[int]"), ("target", "int")],
        ret="int",
        examples=[
            dict(args=[[2, 3, 1], 0], explain="+2 -3 +1 = 0 and -2 +3 -1 = 0. Two ways."),
            dict(args=[[1, 1, 1], 1], explain="Pick which one of the three gets the minus: 3 ways."),
            dict(args=[[5], 3], explain="+5 or -5, neither is 3."),
        ],
        constraints=["1 <= len(nums) <= 20", "0 <= nums[i] <= 1000", "-1000 <= target <= 1000"],
        hints=[
            "Brute force tries all 2^n sign choices. Which partial results repeat?",
            "After the first i numbers, only the running total matters, not which signs produced it.",
            "Keep a dict: running total -> number of sign choices reaching it. For each number, every total t splits into t + x and t - x.",
        ],
        solution="""class Solution:
    def count_sign_ways(self, nums: List[int], target: int) -> int:
        counts = {0: 1}
        for x in nums:
            nxt = defaultdict(int)
            for total, ways in counts.items():
                nxt[total + x] += ways
                nxt[total - x] += ways
            counts = nxt
        return counts.get(target, 0)
""",
        walkthrough=[
            ["counts = {0: 1}", "State after zero numbers: total 0, reached in exactly one way. (dp row 0.)"],
            ["for x in nums:", "Process numbers in order; each step builds the next row of the table."],
            ["nxt = defaultdict(int)", "The next row. defaultdict(int) starts every missing key at 0 so we can add to it."],
            ["for total, ways in counts.items():", "Every reachable total so far and how many sign choices reach it."],
            ["nxt[total + x] += ways; nxt[total - x] += ways", "Last choice for x: plus or minus. Each existing way splits into two."],
            ["counts = nxt", "Move to the next row (we only ever need the latest one)."],
            ["return counts.get(target, 0)", "Ways to land exactly on target; 0 if it was never reached."],
        ],
        approach="""**State:** (how many numbers used, running total). Many sign patterns share the same running total, so counting them together turns 2^n into (n x number of distinct totals). A dict is the natural 'row' because totals can be negative.

Math trick (good to mention): if P is the set with plus signs, then `sum(P) - (S - sum(P)) = target`, so `sum(P) = (S + target) / 2`. That turns it into 'count subsets with a given sum', a 0/1 knapsack. Note the zero edge case: a 0 can take either sign, doubling the count.""",
        complexity=["O(n x S) where S = sum(nums)", "O(S)"],
        tests=[
            dict(args=[[0], 0], note="a single zero: +0 and -0 both count"),
            dict(args=[[0, 0, 0], 0], note="all zeros: 2^3 ways"),
            dict(args=[[7], -7], note="negative target"),
            dict(args=[[1, 2], 4], note="target out of reach"),
            dict(args=[[1, 2, 3, 4, 5], 3], note="several ways"),
            dict(args=[[2, 2, 2, 2], 1], note="parity makes it impossible"),
            dict(args=[[1000, 1000], 0], note="large values"),
            dict(args=[[1] * 16, 0], note="many equal numbers"),
            dict(args=[[3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8, 9, 7, 9, 3], 11], note="16 numbers"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 12), 0, 6), r.randint(-10, 10)],
        brute="""class Solution:
    def count_sign_ways(self, nums, target):
        # Plain recursion: try both signs for every number (2^n)
        def go(i, total):
            if i == len(nums):
                return 1 if total == target else 0
            return go(i + 1, total + nums[i]) + go(i + 1, total - nums[i])
        return go(0, 0)
""",
        mistake_hints={"wrong": "Zeros count twice (+0 and -0). Start with {0: 1}, and build a NEW dict each step instead of changing the one you are looping over.",
                       "RuntimeError": "You changed a dict while looping over it. Build the next row in a new dict.",
                       "TLE": "2^20 sign choices is about a million; merge choices with the same running total in a dict."},
    ),
    dict(
        id="dp2-trade-with-cooldown",
        title="Stock Trading with a Rest Day",
        difficulty="Medium",
        tags=["Dynamic Programming", "State Machine"],
        statement="""`prices[i]` is a stock's price on day `i`. You can buy and sell as many times as you like, but:

- you can hold at most one share at a time (sell before you buy again), and
- the day **after** you sell, you must rest: no buying that day.

Return the largest total profit.""",
        fn="max_profit",
        params=[("prices", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[2, 5, 1, 4, 6]], explain="Buy at 2, sell at 5 (+3), rest on the day priced 1, buy at 4, sell at 6 (+2): 5. Buying at 1 and selling at 6 also gives 5."),
            dict(args=[[1, 3, 2, 8]], explain="Buy at 1, sell at 8: 7. Selling at 3 first forces a rest on the day priced 2, and buying at 8 on the last day earns nothing."),
            dict(args=[[9, 7, 4]], explain="Prices only fall. Do nothing: 0."),
        ],
        constraints=["1 <= len(prices) <= 300", "0 <= prices[i] <= 1000"],
        hints=[
            "On each day you are in one of a few situations: holding a share, just sold (resting tomorrow), or free with no share.",
            "Keep the best profit for each situation at the end of every day. That is a table with 3 columns: dp[day][state].",
            "hold = max(hold, free - price), sold = hold + price, free = max(free, sold). Use yesterday's values on the right side.",
        ],
        solution="""class Solution:
    def max_profit(self, prices: List[int]) -> int:
        hold = float("-inf")
        sold = 0
        free = 0
        for p in prices:
            hold, sold, free = max(hold, free - p), hold + p, max(free, sold)
        return max(sold, free)
""",
        walkthrough=[
            ["hold = float(\"-inf\")", "Best profit while holding a share. Before day 0 you cannot hold anything, so -infinity (never chosen by max)."],
            ["sold = 0", "Best profit if you sold TODAY (so tomorrow is a rest day)."],
            ["free = 0", "Best profit with no share and free to buy tomorrow."],
            ["for p in prices:", "One row of the table per day."],
            ["hold = max(hold, free - p)", "Holding at the end of today: kept yesterday's share, or bought today. Buying needs yesterday's FREE state, which is what enforces the rest day (yesterday's 'sold' can't buy)."],
            ["sold = hold + p", "Sold today: must have held yesterday."],
            ["free = max(free, sold)", "Free today: stayed free, or yesterday was a sale and today is the rest day."],
            ["(one tuple assignment)", "All three right sides use YESTERDAY's values, because Python evaluates the whole right side before assigning. Updating them one by one would mix today and yesterday."],
            ["return max(sold, free)", "Ending while holding a share is never best (you paid for it), so the answer is one of the no-share states."],
        ],
        approach="""A **state machine DP**. The table is `dp[day][state]` with states hold / sold / free, so it is 2-D, but each day only reads the previous day, so three variables are enough.

Draw the transitions: free -> hold (buy), hold -> sold (sell), sold -> free (rest), and each state can also stay as it is (except sold, which lasts one day). Each arrow becomes one term in a `max`.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[5]], note="single day: no trade possible"),
            dict(args=[[1, 2]], note="two days, one trade"),
            dict(args=[[2, 1]], note="two days falling"),
            dict(args=[[3, 3, 3]], note="flat prices"),
            dict(args=[[1, 2, 3, 4, 5]], note="steady rise: one long trade"),
            dict(args=[[1, 4, 2, 5]], note="rest day blocks buying at 2"),
            dict(args=[[1, 4, 0, 0, 5]], note="rest day then buy at 0"),
            dict(args=[[(i * 37) % 101 for i in range(300)]], note="300 days"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 18), 0, 20)],
        brute="""class Solution:
    def max_profit(self, prices):
        n = len(prices)
        @cache
        def go(i, holding):
            if i >= n:
                return 0
            if holding:
                return max(go(i + 1, True), prices[i] + go(i + 2, False))
            return max(go(i + 1, False), -prices[i] + go(i + 1, True))
        return go(0, False)
""",
        mistake_hints={"wrong": "Update all states at once from yesterday's values (one tuple assignment). Buying must come from the free state, not from sold.",
                       "TLE": "Trying every buy/sell pair is exponential. Track the best profit for each state per day."},
    ),
    dict(
        id="dp2-edit-steps",
        title="Fewest Edits Between Two Words",
        difficulty="Medium",
        tags=["Dynamic Programming", "String"],
        statement="""A spell checker can change a word with three kinds of single-letter edits: **insert** a letter, **delete** a letter, or **replace** a letter with another.

Return the fewest edits that turn `a` into `b`.""",
        fn="edit_distance",
        params=[("a", "str"), ("b", "str")],
        ret="int",
        examples=[
            dict(args=["sun", "snow"], explain="Replace u with n, replace n with o, insert w: 3 edits. No 2-edit plan exists."),
            dict(args=["table", "able"], explain="Delete the t: 1 edit."),
            dict(args=["", "abc"], explain="Insert 3 letters."),
        ],
        constraints=["0 <= len(a), len(b) <= 150", "Lowercase letters."],
        hints=[
            "Look at the last letters of the two prefixes. If they match, no edit is needed for them.",
            "If they differ, the last edit was delete (a's letter), insert (b's letter) or replace. Each points to a neighbor cell.",
            "dp[i][j] = dp[i - 1][j - 1] on a match, else 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]). Base: dp[i][0] = i, dp[0][j] = j.",
        ],
        solution="""class Solution:
    def edit_distance(self, a: str, b: str) -> int:
        m, n = len(a), len(b)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m + 1):
            dp[i][0] = i
        for j in range(n + 1):
            dp[0][j] = j
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if a[i - 1] == b[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1]
                else:
                    dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
        return dp[m][n]
""",
        walkthrough=[
            ["dp = [[0] * (n + 1) for _ in range(m + 1)]", "dp[i][j] = fewest edits turning a[:i] into b[:j]."],
            ["for i in range(m + 1): dp[i][0] = i", "Base: turning i letters into the empty string takes i deletes."],
            ["for j in range(n + 1): dp[0][j] = j", "Base: turning the empty string into j letters takes j inserts."],
            ["if a[i - 1] == b[j - 1]: dp[i][j] = dp[i - 1][j - 1]", "Last letters already match: no edit for them, solve the shorter prefixes."],
            ["dp[i - 1][j]", "Delete a's last letter, then turn a[:i-1] into b[:j]."],
            ["dp[i][j - 1]", "Turn a[:i] into b[:j-1], then insert b's last letter."],
            ["dp[i - 1][j - 1]", "Replace a's last letter with b's last letter, then fix both shorter prefixes."],
            ["1 + min(...)", "Pay 1 for whichever last edit leaves the cheapest remaining problem."],
            ["return dp[m][n]", "Full words."],
        ],
        approach="""Step through the lesson's second visual. **Define** dp[i][j] for prefixes. **Last choice:** match (free), or delete / insert / replace (cost 1), which map to up / left / diagonal. **Base:** row 0 = 0..n, column 0 = 0..m. **Order:** row by row. **Answer:** dp[m][n].

A common bug is filling the base row and column with zeros like LCS. Here they are counts of inserts or deletes.""",
        complexity=["O(m x n)", "O(m x n), or O(n) with two rows"],
        tests=[
            dict(args=["", ""], note="both empty"),
            dict(args=["abc", ""], note="delete everything"),
            dict(args=["a", "a"], note="identical single letters"),
            dict(args=["a", "b"], note="one replace"),
            dict(args=["abc", "abc"], note="identical"),
            dict(args=["abc", "cab"], note="rotation"),
            dict(args=["kitten", "sitting"], note="mix of replaces and an insert"),
            dict(args=["intention", "execution"], note="many edits"),
            dict(args=["ab" * 70, "ba" * 70], note="long strings, offset by one"),
        ],
        gen=lambda r: _two_words(r, 9),
        brute="""class Solution:
    def edit_distance(self, a, b):
        @cache
        def go(i, j):
            # edits to turn a[i:] into b[j:]
            if i == len(a):
                return len(b) - j
            if j == len(b):
                return len(a) - i
            if a[i] == b[j]:
                return go(i + 1, j + 1)
            return 1 + min(go(i + 1, j), go(i, j + 1), go(i + 1, j + 1))
        return go(0, 0)
""",
        mistake_hints={"wrong": "Base row and column are 0, 1, 2, ... (inserts / deletes), not zeros. On a match copy the diagonal without adding 1.",
                       "TLE": "Plain recursion with three branches explodes. Use the table (or `@cache`)."},
    ),
    dict(
        id="dp2-weave-strings",
        title="Is It a Weave of Two Strings?",
        difficulty="Medium",
        tags=["Dynamic Programming", "String"],
        statement="""Two people typed `s1` and `s2` into the same chat box at the same time, and their keystrokes got mixed into `s3`. Each person's letters keep their own order, but the two can be interleaved any way.

Return `True` if `s3` can be formed by interleaving all of `s1` and all of `s2` this way.""",
        fn="can_weave",
        params=[("s1", "str"), ("s2", "str"), ("s3", "str")],
        ret="bool",
        examples=[
            dict(args=["abc", "xy", "axbyc"], explain="a (s1), x (s2), b (s1), y (s2), c (s1)."),
            dict(args=["ab", "ab", "abba"], explain="The last letter of s3 is an a. Whichever string supplies it still has its own b left to type after it, so no weave works."),
            dict(args=["aab", "ac", "aacab"], explain="a (s1), a (s2), c (s2), a (s1), b (s1)."),
        ],
        constraints=["0 <= len(s1), len(s2) <= 100", "0 <= len(s3) <= 200", "Lowercase letters."],
        hints=[
            "If the lengths don't add up, the answer is False.",
            "After using i letters of s1 and j of s2, you have built exactly s3[:i + j]. So the state is (i, j).",
            "dp[i][j] is True if (dp[i - 1][j] and s1[i - 1] == s3[i + j - 1]) or (dp[i][j - 1] and s2[j - 1] == s3[i + j - 1]).",
        ],
        solution="""class Solution:
    def can_weave(self, s1: str, s2: str, s3: str) -> bool:
        m, n = len(s1), len(s2)
        if m + n != len(s3):
            return False
        dp = [[False] * (n + 1) for _ in range(m + 1)]
        dp[0][0] = True
        for i in range(m + 1):
            for j in range(n + 1):
                if i > 0 and dp[i - 1][j] and s1[i - 1] == s3[i + j - 1]:
                    dp[i][j] = True
                if j > 0 and dp[i][j - 1] and s2[j - 1] == s3[i + j - 1]:
                    dp[i][j] = True
        return dp[m][n]
""",
        walkthrough=[
            ["if m + n != len(s3): return False", "Every letter must be used exactly once, so lengths must match. This also keeps the index s3[i + j - 1] in range."],
            ["dp = [[False] * (n + 1) for _ in range(m + 1)]", "dp[i][j] = can the first i letters of s1 and the first j of s2 weave into s3[:i + j]?"],
            ["dp[0][0] = True", "Base case: nothing from either builds the empty prefix."],
            ["for i in range(m + 1): for j in range(n + 1):", "Start at 0 (not 1) so row 0 and column 0 (only one string used) get filled by the same rules."],
            ["if i > 0 and dp[i - 1][j] and s1[i - 1] == s3[i + j - 1]:", "Last letter typed came from s1: the state before was (i - 1, j), and s1's letter must equal the next letter of s3."],
            ["if j > 0 and dp[i][j - 1] and s2[j - 1] == s3[i + j - 1]:", "Or the last letter came from s2."],
            ["return dp[m][n]", "All of both strings used."],
        ],
        approach="""**Define** dp[i][j] = s1[:i] and s2[:j] can form s3[:i + j]. **Last choice:** the last letter of s3[:i + j] came from s1 or from s2. **Base:** dp[0][0] = True. **Order:** row by row. **Answer:** dp[m][n].

Greedy (take from s1 whenever it matches) fails when both strings offer the same letter: you must try both, which is exactly what the two `if`s do.""",
        complexity=["O(m x n)", "O(m x n), or O(n) with one row"],
        tests=[
            dict(args=["", "", ""], note="all empty"),
            dict(args=["", "abc", "abc"], note="s1 empty"),
            dict(args=["abc", "", "abd"], note="s2 empty, mismatch"),
            dict(args=["a", "b", "ab"], note="tiny weave"),
            dict(args=["a", "b", "abc"], note="length mismatch"),
            dict(args=["aa", "ab", "aaba"], note="both strings offer 'a': greedy fails"),
            dict(args=["abc", "abc", "aabbcc"], note="perfect alternation"),
            dict(args=["ab" * 40, "ba" * 40, "abba" * 40], note="long strings"),
            dict(args=["a" * 60, "a" * 60 + "b", "a" * 121], note="long, almost matching"),
        ],
        gen=_weave_case,
        brute="""class Solution:
    def can_weave(self, s1, s2, s3):
        if len(s1) + len(s2) != len(s3):
            return False
        @cache
        def go(i, j):
            if i == len(s1) and j == len(s2):
                return True
            k = i + j
            if i < len(s1) and s1[i] == s3[k] and go(i + 1, j):
                return True
            return j < len(s2) and s2[j] == s3[k] and go(i, j + 1)
        return go(0, 0)
""",
        mistake_hints={"wrong": "Check the total length first. When both strings could supply the next letter, you must try both (that is what the table does).",
                       "IndexError": "Return False early when len(s1) + len(s2) != len(s3); then s3[i + j - 1] is always valid."},
    ),
    dict(
        id="dp2-longest-climb-in-grid",
        title="Longest Uphill Hike on a Height Map",
        difficulty="Hard",
        tags=["Dynamic Programming", "DFS", "Memoization", "Grid"],
        statement="""`heights` is a grid of elevations. A hike moves from a cell to one of its 4 neighbors (up, down, left, right), and every step must go **strictly uphill** (to a higher number). No diagonal moves and no leaving the grid.

Return the number of cells in the longest possible hike.""",
        fn="longest_climb",
        params=[("heights", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[1, 2, 3], [6, 5, 4], [7, 8, 9]]], explain="1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7 -> 8 -> 9 snakes through every cell: 9."),
            dict(args=[[[4, 4], [4, 4]]], explain="No step is strictly uphill. Any single cell: 1."),
            dict(args=[[[3, 1], [2, 5]]], explain="Diagonals do not count, so every hike is 2 cells, like 1 -> 3 or 2 -> 5."),
        ],
        constraints=["1 <= rows, cols <= 15", "0 <= heights[r][c] <= 1000"],
        hints=[
            "There is no left-to-right order here. But can a hike ever loop back to a cell?",
            "No: every step goes strictly up, so there are no cycles. That means 'longest hike starting at (r, c)' is a well defined subproblem.",
            "longest(r, c) = 1 + max(longest(neighbor)) over higher neighbors, or 1 if there are none. Memoize it with @cache.",
            "The answer is the max over all starting cells.",
        ],
        solution="""class Solution:
    def longest_climb(self, heights: List[List[int]]) -> int:
        rows, cols = len(heights), len(heights[0])

        @cache
        def climb(r, c):
            best = 1
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and heights[nr][nc] > heights[r][c]:
                    best = max(best, 1 + climb(nr, nc))
            return best

        return max(climb(r, c) for r in range(rows) for c in range(cols))
""",
        walkthrough=[
            ["@cache", "Remember climb(r, c) after the first time. Without it, the same cell is re-explored from every lower neighbor and the time blows up."],
            ["def climb(r, c):", "climb(r, c) = number of cells in the longest uphill hike that STARTS at (r, c)."],
            ["best = 1", "Base case: the hike can be just this cell."],
            ["for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):", "The four neighbor directions."],
            ["if 0 <= nr < rows and 0 <= nc < cols and heights[nr][nc] > heights[r][c]:", "Inside the grid and strictly higher. The bounds check comes first so we never index outside."],
            ["best = max(best, 1 + climb(nr, nc))", "Last choice turned into first choice: which neighbor to step to next. 1 for this cell plus the best hike from there."],
            ["return max(climb(r, c) for r in range(rows) for c in range(cols))", "A hike can start anywhere, so try every cell. Thanks to the cache the total work is still O(rows x cols)."],
        ],
        approach="""This is DP on a grid with **no natural fill order**, which is exactly when top-down memoization shines. The recursion is safe because strictly increasing moves cannot loop (the dependency graph has no cycles), so `climb(r, c)` never calls itself.

Each cell is computed once and checks 4 neighbors: O(rows x cols). Bottom-up alternative: sort cells by height from high to low and fill `best[r][c]` in that order, since a cell only depends on higher cells. (The brute force check for this problem uses that method.)

Note: recursion depth can reach the length of the longest hike. Python with `@cache` can only go a few hundred levels deep, which is why the grid here is at most 15 x 15.""",
        complexity=["O(rows x cols)", "O(rows x cols)"],
        tests=[
            dict(args=[[[5]]], note="single cell"),
            dict(args=[[[1, 2, 3, 4]]], note="one row, increasing"),
            dict(args=[[[4], [3], [2], [1]]], note="one column, decreasing (hike goes up the column)"),
            dict(args=[[[7, 7, 7], [7, 7, 7]]], note="flat: equal heights are not uphill"),
            dict(args=[[[1, 2], [4, 3]]], note="spiral through all cells"),
            dict(args=[[[9, 9, 4], [6, 6, 8], [2, 1, 1]]], note="best path does not start at the smallest number's row"),
            dict(args=[[[(r * 15 + (c if r % 2 == 0 else 14 - c)) for c in range(15)] for r in range(15)]], note="15 x 15 snake: the hike visits all 225 cells"),
            dict(args=[[[(r * 7 + c * 11) % 23 for c in range(15)] for r in range(15)]], note="15 x 15 mixed heights"),
        ],
        gen=lambda r: [_num_grid(r, 0, 9, 6)],
        brute="""class Solution:
    def longest_climb(self, heights):
        # Bottom-up: highest cells first, since each cell depends only on higher neighbors
        rows, cols = len(heights), len(heights[0])
        cells = sorted(((heights[r][c], r, c) for r in range(rows) for c in range(cols)), reverse=True)
        best = [[1] * cols for _ in range(rows)]
        for h, r, c in cells:
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and heights[nr][nc] > h:
                    best[r][c] = max(best[r][c], 1 + best[nr][nc])
        return max(max(row) for row in best)
""",
        mistake_hints={"TLE": "Without a memo, each cell is re-explored many times. Put `@cache` on the helper that takes (r, c).",
                       "wrong": "Steps must be STRICTLY higher, the hike length counts cells (a single cell is 1), and the hike can start at any cell.",
                       "RecursionError": "A very long hike makes deep recursion. Here the grid is small enough for `@cache`; for bigger grids, sort cells by height and fill bottom-up."},
    ),
    dict(
        id="dp2-count-hidden-copies",
        title="Count Hidden Copies of a Code Word",
        difficulty="Hard",
        tags=["Dynamic Programming", "String"],
        statement="""A long noisy string `s` may contain a code word `t` hidden as a **subsequence** (letters of `t` in order, possibly with other letters between them).

Return the number of different ways to pick positions in `s` that spell `t`. Two ways are different if they use a different set of positions.""",
        fn="count_copies",
        params=[("s", "str"), ("t", "str")],
        ret="int",
        examples=[
            dict(args=["bagbag", "bag"], explain="Positions (0,1,2), (0,1,5), (0,4,5), (3,4,5). Four ways."),
            dict(args=["aaa", "aa"], explain="Choose any 2 of the 3 a's: 3 ways."),
            dict(args=["abc", "abcd"], explain="t is longer than s: 0."),
        ],
        constraints=["0 <= len(s) <= 200", "0 <= len(t) <= 200", "Lowercase letters. The answer can be large; Python handles it."],
        hints=[
            "Look at the last letter of s. Either it is not used, or it is used as the last letter of t.",
            "dp[i][j] = number of ways the first i letters of s contain the first j letters of t.",
            "dp[i][j] = dp[i - 1][j] (skip s[i - 1]) + (dp[i - 1][j - 1] if s[i - 1] == t[j - 1]). Base: dp[i][0] = 1 (an empty t can be picked one way), dp[0][j > 0] = 0.",
        ],
        solution="""class Solution:
    def count_copies(self, s: str, t: str) -> int:
        m, n = len(s), len(t)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m + 1):
            dp[i][0] = 1
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                dp[i][j] = dp[i - 1][j]
                if s[i - 1] == t[j - 1]:
                    dp[i][j] += dp[i - 1][j - 1]
        return dp[m][n]
""",
        walkthrough=[
            ["dp = [[0] * (n + 1) for _ in range(m + 1)]", "dp[i][j] = number of ways to pick t[:j] as a subsequence of s[:i]."],
            ["for i in range(m + 1): dp[i][0] = 1", "Base case: picking the empty word takes no positions, which is exactly one way. Row 0 stays 0 for j > 0: an empty s cannot contain letters."],
            ["dp[i][j] = dp[i - 1][j]", "Option 1: s's last letter s[i - 1] is not used. All the ways inside s[:i - 1] still count."],
            ["if s[i - 1] == t[j - 1]: dp[i][j] += dp[i - 1][j - 1]", "Option 2: if it matches, use it as t's last letter, and pick the rest of t from the shorter s. The two options are different sets of positions, so add."],
            ["return dp[m][n]", "Whole s, whole t."],
        ],
        approach="""A counting version of LCS. **Define** dp[i][j] on prefixes. **Last choice:** is `s[i - 1]` used as `t[j - 1]` or not? Not used: `dp[i - 1][j]`. Used (only if equal): `dp[i - 1][j - 1]`. Counting problems add the options. **Base:** empty t = 1 way. **Answer:** dp[m][n].

Notice that unlike LCS, a mismatch does not let you drop a letter of t: every letter of t must be matched.""",
        complexity=["O(m x n)", "O(m x n), or O(n) with one row updated right to left"],
        tests=[
            dict(args=["", ""], note="both empty: one way to pick nothing"),
            dict(args=["abc", ""], note="empty t"),
            dict(args=["", "a"], note="empty s, non-empty t"),
            dict(args=["a", "a"], note="single letter match"),
            dict(args=["ab", "ba"], note="letters present but in the wrong order"),
            dict(args=["aaaa", "aa"], note="choose 2 of 4: 6"),
            dict(args=["abab", "ab"], note="overlapping picks"),
            dict(args=["a" * 40, "a" * 20], note="huge count: 40 choose 20"),
            dict(args=["abc" * 60, "abcabc"], note="long s"),
        ],
        gen=lambda r: [word(r, r.randint(0, 14), "ab"), word(r, r.randint(0, 4), "ab")],
        brute="""class Solution:
    def count_copies(self, s, t):
        @cache
        def go(i, j):
            # ways to pick t[j:] from s[i:]
            if j == len(t):
                return 1
            if len(s) - i < len(t) - j:
                return 0
            ways = go(i + 1, j)
            if s[i] == t[j]:
                ways += go(i + 1, j + 1)
            return ways
        return go(0, 0)
""",
        mistake_hints={"wrong": "Column 0 (empty t) must be 1 for every row, including row 0. On a match ADD the diagonal to the skip option; do not replace it.",
                       "TLE": "Enumerating position sets is exponential. Count with the (i, j) table."},
    ),
    dict(
        id="dp2-pop-balloons",
        title="Pop the Balloons for the Most Points",
        difficulty="Hard",
        tags=["Dynamic Programming", "Interval DP"],
        statement="""Balloons in a row have numbers `nums[i]`. When you pop a balloon you earn (number of its current left neighbor) x (its number) x (number of its current right neighbor). A missing neighbor (past either end) counts as `1`. After a pop, the balloons on either side become neighbors.

Pop all the balloons in the best order and return the most points you can earn.""",
        fn="max_coins",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[2, 4, 3]], explain="Pop 4 (2x4x3 = 24), then 2 (1x2x3 = 6), then 3 (1x3x1 = 3): 33. No order does better."),
            dict(args=[[5]], explain="1 x 5 x 1 = 5."),
            dict(args=[[1, 5]], explain="Pop 1 first (1x1x5 = 5), then 5 (1x5x1 = 5): 10."),
        ],
        constraints=["1 <= len(nums) <= 12", "0 <= nums[i] <= 100"],
        hints=[
            "Choosing the FIRST balloon to pop is hard: afterwards the neighbors change and the two sides are no longer independent.",
            "Choose the LAST balloon to pop in a range instead. While everything else in the range is being popped, it stays put and separates the left part from the right part.",
            "Pad with 1 at both ends. dp[l][r] = best points from popping everything strictly between l and r. If k is popped last: dp[l][k] + vals[l] * vals[k] * vals[r] + dp[k][r].",
            "Fill by increasing gap r - l, because a range depends on shorter ranges inside it.",
        ],
        solution="""class Solution:
    def max_coins(self, nums: List[int]) -> int:
        vals = [1] + nums + [1]
        n = len(vals)
        dp = [[0] * n for _ in range(n)]
        for gap in range(2, n):
            for left in range(0, n - gap):
                right = left + gap
                for k in range(left + 1, right):
                    gain = dp[left][k] + vals[left] * vals[k] * vals[right] + dp[k][right]
                    if gain > dp[left][right]:
                        dp[left][right] = gain
        return dp[0][n - 1]
""",
        walkthrough=[
            ["vals = [1] + nums + [1]", "Add the imaginary 1s at both ends so every balloon always has two neighbors. They are never popped."],
            ["dp = [[0] * n for _ in range(n)]", "dp[left][right] = most points from popping every balloon strictly between left and right (the walls left and right stay). A range with nothing inside is worth 0 (base case)."],
            ["for gap in range(2, n):", "Interval DP order: short ranges first. gap = right - left; gap 2 has exactly one balloon inside."],
            ["for left in range(0, n - gap): right = left + gap", "Every range of this width."],
            ["for k in range(left + 1, right):", "Last choice: k is the LAST balloon popped inside (left, right)."],
            ["gain = dp[left][k] + vals[left] * vals[k] * vals[right] + dp[k][right]", "Before k pops, the left side (left, k) and right side (k, right) are popped independently, because k stands between them. When k finally pops, its neighbors are the walls left and right."],
            ["if gain > dp[left][right]: dp[left][right] = gain", "Keep the best choice of last balloon."],
            ["return dp[0][n - 1]", "Everything between the two padded walls: all real balloons."],
        ],
        approach="""**Interval DP.** The state is a range. The key trick is the 'last choice': instead of asking which balloon pops first (which changes everyone's neighbors), ask which pops **last** inside a range. That balloon splits the range into two independent halves whose walls never change.

**Define** dp[l][r] = best for the open range (l, r). **Recurrence:** max over k of `dp[l][k] + vals[l] * vals[k] * vals[r] + dp[k][r]`. **Base:** empty range = 0. **Order:** by increasing length. **Answer:** dp[0][n + 1].

There are O(n^2) ranges and each tries O(n) values of k: O(n^3).""",
        complexity=["O(n^3)", "O(n^2)"],
        tests=[
            dict(args=[[0]], note="single zero"),
            dict(args=[[7]], note="single balloon"),
            dict(args=[[0, 0, 0]], note="all zeros"),
            dict(args=[[1, 1, 1]], note="all ones"),
            dict(args=[[9, 1]], note="two balloons"),
            dict(args=[[3, 1, 5, 8]], note="four balloons"),
            dict(args=[[100] * 6], note="large equal values"),
            dict(args=[[8, 2, 6, 0, 7, 3, 9, 1, 4, 5, 2, 6]], note="12 balloons with a zero"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 8), 0, 9)],
        brute="""class Solution:
    def max_coins(self, nums):
        # Try every pop order, memoized on which balloons are still there (a tuple of indexes)
        @cache
        def go(alive):
            if not alive:
                return 0
            best = 0
            for p in range(len(alive)):
                left = nums[alive[p - 1]] if p > 0 else 1
                right = nums[alive[p + 1]] if p + 1 < len(alive) else 1
                rest = alive[:p] + alive[p + 1:]
                best = max(best, left * nums[alive[p]] * right + go(rest))
            return best
        return go(tuple(range(len(nums))))
""",
        mistake_hints={"wrong": "Think of k as the LAST balloon popped in the range, so its neighbors at pop time are the range's walls. Fill ranges by increasing length.",
                       "TLE": "Trying every pop order is n! (or 2^n with a memo). Use the interval table, O(n^3)."},
    ),
    dict(
        id="dp2-wildcard-pattern",
        title="Pattern Matching with Dot and Star",
        difficulty="Hard",
        tags=["Dynamic Programming", "String", "Recursion"],
        statement="""A tiny pattern language has three kinds of tokens:

- a letter matches exactly that letter,
- `.` matches any single letter,
- `x*` (any letter or `.` followed by a star) matches **zero or more** copies of `x`.

Return `True` if the pattern `p` matches the **whole** string `s` (not just part of it).""",
        fn="is_match",
        params=[("s", "str"), ("p", "str")],
        ret="bool",
        examples=[
            dict(args=["aab", "c*a*b"], explain="c* matches zero c's, a* matches \"aa\", b matches b."),
            dict(args=["ab", ".*"], explain=".* matches any string, including \"ab\"."),
            dict(args=["abc", "a.b"], explain="a matches a and the dot matches b, but the pattern's last letter b meets c. False."),
        ],
        constraints=["0 <= len(s) <= 20", "0 <= len(p) <= 20", "s has lowercase letters; p has lowercase letters, '.' and '*'.", "Every '*' follows a letter or '.' (never at the start, never two in a row)."],
        hints=[
            "dp[i][j] = does s[:i] match p[:j]? Look at the last token of p[:j].",
            "If p[j - 1] is a letter or '.', it must match s[i - 1], and then the rest is dp[i - 1][j - 1].",
            "If p[j - 1] is '*', the token is 'x*'. Either use it zero times (dp[i][j - 2]) or, if x matches s[i - 1], let it eat that letter and stay on the same token (dp[i - 1][j]).",
            "Base: dp[0][0] = True. An empty s can still match patterns like 'a*b*' (dp[0][j] = dp[0][j - 2] when p[j - 1] is '*').",
        ],
        solution="""class Solution:
    def is_match(self, s: str, p: str) -> bool:
        m, n = len(s), len(p)
        dp = [[False] * (n + 1) for _ in range(m + 1)]
        dp[0][0] = True
        for j in range(2, n + 1):
            if p[j - 1] == "*":
                dp[0][j] = dp[0][j - 2]
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if p[j - 1] == "*":
                    dp[i][j] = dp[i][j - 2]
                    if p[j - 2] == "." or p[j - 2] == s[i - 1]:
                        dp[i][j] = dp[i][j] or dp[i - 1][j]
                elif p[j - 1] == "." or p[j - 1] == s[i - 1]:
                    dp[i][j] = dp[i - 1][j - 1]
        return dp[m][n]
""",
        walkthrough=[
            ["dp = [[False] * (n + 1) for _ in range(m + 1)]", "dp[i][j] = does the first i letters of s match the first j characters of p?"],
            ["dp[0][0] = True", "Empty pattern matches empty string."],
            ["for j in range(2, n + 1): if p[j - 1] == \"*\": dp[0][j] = dp[0][j - 2]", "Empty s against a pattern: only works if every token is an 'x*' used zero times. Skipping 'x*' means jumping back two characters."],
            ["if p[j - 1] == \"*\":", "The last token is 'x*' where x = p[j - 2]."],
            ["dp[i][j] = dp[i][j - 2]", "Option 1: use 'x*' zero times. Drop both characters of the token."],
            ["if p[j - 2] == \".\" or p[j - 2] == s[i - 1]: dp[i][j] = dp[i][j] or dp[i - 1][j]", "Option 2: x matches s's last letter, so let the star eat it. We stay at j (the star may eat more letters) and step back in s only."],
            ["elif p[j - 1] == \".\" or p[j - 1] == s[i - 1]: dp[i][j] = dp[i - 1][j - 1]", "A plain letter or dot must match s's last letter exactly once; both step back."],
            ["return dp[m][n]", "Whole string against the whole pattern. Any other cell left False means no match."],
        ],
        approach="""**Define** dp[i][j] on prefixes of s and p. **Last choice** depends on p's last token:
- plain letter or `.`: must match `s[i - 1]`, then `dp[i - 1][j - 1]`.
- `x*`: zero copies (`dp[i][j - 2]`) or one more copy eating `s[i - 1]` (`dp[i - 1][j]`, staying on the same token).

**Base:** dp[0][0] = True, and row 0 for star-only prefixes. **Order:** row by row. **Answer:** dp[m][n].

Top-down is just as common in interviews: `match(i, j)` on suffixes with `@cache`, checking whether `p[j + 1] == "*"`.""",
        complexity=["O(m x n)", "O(m x n)"],
        tests=[
            dict(args=["", ""], note="both empty"),
            dict(args=["", "a*"], note="empty string, star used zero times"),
            dict(args=["", "a*b*.*"], note="empty string, several stars"),
            dict(args=["", "a"], note="empty string, plain letter"),
            dict(args=["a", ""], note="empty pattern"),
            dict(args=["aaa", "a*"], note="star eats everything"),
            dict(args=["aaa", "a*a"], note="star must leave one letter"),
            dict(args=["ab", ".*c"], note="dot star then a letter that is missing"),
            dict(args=["mississippi", "mis*is*p*."], note="classic tricky mismatch"),
            dict(args=["aaaaaaaaaaaaaaaaaaab", "a*a*a*a*a*a*a*a*a*c"], note="many stars: plain recursion is very slow"),
        ],
        gen=_pattern_case,
        brute="""class Solution:
    def is_match(self, s, p):
        # Python's own regular expression engine supports the same . and * rules
        return re.fullmatch(p, s) is not None
""",
        mistake_hints={"wrong": "A star applies to the character BEFORE it. Zero copies means dp[i][j - 2]. Don't forget that an empty s can match 'a*b*'.",
                       "IndexError": "Only look at p[j - 2] when p[j - 1] is '*' (a star is never first, so j >= 2 there).",
                       "TLE": "Backtracking over star choices can be exponential. Memoize on (i, j) or fill the table."},
    ),
]


# ---------- Second pass: "Learn this problem" walkthroughs and guided steps ----------

def _table(headers, rows):
    out = ["| " + " | ".join(str(h) for h in headers) + " |"]
    for r in rows:
        out.append("| " + " | ".join(str(v) for v in r) + " |")
    return "\n".join(out)


def _grid_md(dp, row_labels=None, col_labels=None, fmt=str):
    """A 2-D table as markdown. Labels are wrapped in backticks so symbols render safely."""
    rows = len(dp)
    cols = len(dp[0]) if rows else 0
    rl = row_labels or [f"r{r}" for r in range(rows)]
    cl = col_labels or [f"c{c}" for c in range(cols)]
    head = [" "] + [f"`{c}`" for c in cl]
    return _table(head, [[f"`{rl[r]}`"] + [fmt(v) for v in dp[r]] for r in range(rows)])


def _chunks(solution, parts):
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


def _sol(pid):
    return next(p for p in PROBLEMS if p["id"] == pid)["solution"]


def _tf(v):
    return "T" if v else "."


# ----- traces computed from real code on Example 1 -----

def _trace_routes(m, n):
    row = [1] * n
    rows = [["0 (base)", row[:]]]
    for r in range(1, m):
        for c in range(1, n):
            row[c] += row[c - 1]
        rows.append([r, row[:]])
    full = []
    row = [1] * n
    full.append(row[:])
    for r in range(1, m):
        for c in range(1, n):
            row[c] += row[c - 1]
        full.append(row[:])
    return (f"m = {m}, n = {n}. One list `row`, updated in place row by row:\n\n" + _table(["grid row", "row after it"], rows)
            + "\n\nSeen as the full table (each cell = above + left):\n\n" + _grid_md(full)
            + f"\n\nReturn row[-1] = {row[-1]}.")


def _trace_blocked(grid):
    rows, cols = len(grid), len(grid[0])
    dp = [[0] * cols for _ in range(rows)]
    steps = []
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                dp[r][c] = 0
                why = "closed: 0"
            elif r == 0 and c == 0:
                dp[r][c] = 1
                why = "start: 1"
            else:
                a = dp[r - 1][c] if r > 0 else 0
                b = dp[r][c - 1] if c > 0 else 0
                dp[r][c] = a + b
                why = f"above {a} + left {b} = {dp[r][c]}"
            steps.append([f"({r}, {c})", why])
    return (f"`grid = {grid}` (1 = closed).\n\n" + _table(["cell", "dp value"], steps)
            + "\n\nFinished table:\n\n" + _grid_md(dp) + f"\n\nReturn dp[{rows-1}][{cols-1}] = {dp[-1][-1]}.")


def _trace_minpath(grid):
    rows, cols = len(grid), len(grid[0])
    dp = [[0] * cols for _ in range(rows)]
    steps = []
    for r in range(rows):
        for c in range(cols):
            g = grid[r][c]
            if r == 0 and c == 0:
                dp[r][c] = g
                why = f"start: {g}"
            elif r == 0:
                dp[r][c] = dp[r][c - 1] + g
                why = f"left {dp[r][c-1]} + {g}"
            elif c == 0:
                dp[r][c] = dp[r - 1][c] + g
                why = f"above {dp[r-1][c]} + {g}"
            else:
                dp[r][c] = min(dp[r - 1][c], dp[r][c - 1]) + g
                why = f"min(above {dp[r-1][c]}, left {dp[r][c-1]}) + {g}"
            steps.append([f"({r}, {c})", why, dp[r][c]])
    return (f"`grid = {grid}`.\n\n" + _table(["cell", "computation", "dp"], steps)
            + "\n\nFinished table:\n\n" + _grid_md(dp) + f"\n\nReturn {dp[-1][-1]}.")


def _trace_triangle(tri):
    best = tri[-1][:]
    rows = [[len(tri) - 1, "(bottom row copied)", best[:]]]
    for k in range(len(tri) - 2, -1, -1):
        parts = []
        for i in range(k + 1):
            parts.append(f"{tri[k][i]} + min({best[i]}, {best[i+1]})")
            best[i] = tri[k][i] + min(best[i], best[i + 1])
        rows.append([k, "; ".join(parts), best[:k + 1]])
    return (f"`triangle = {tri}`. Work from the bottom up.\n\n" + _table(["row k", "computation", "best[0..k]"], rows)
            + f"\n\nReturn best[0] = {best[0]}.")


def _lcs_table(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            dp[i][j] = dp[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else max(dp[i - 1][j], dp[i][j - 1])
    return dp


def _trace_lcs(a, b):
    dp = _lcs_table(a, b)
    m, n = len(a), len(b)
    notes = []
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                notes.append(f"({i}, {j}): '{a[i-1]}' matches, diagonal {dp[i-1][j-1]} + 1 = {dp[i][j]}")
    return (f"a = '{a}' (rows), b = '{b}' (columns). Row and column '' are the empty prefix (0).\n\n"
            + _grid_md(dp, ["''"] + list(a), ["''"] + list(b))
            + "\n\nThe cells where the letters match (every other cell is the max of above and left):\n\n"
            + "\n".join(f"- {x}" for x in notes) + f"\n\nReturn dp[{m}][{n}] = {dp[m][n]} ('ane').")


def _trace_square(grid):
    rows, cols = len(grid), len(grid[0])
    dp = [[0] * (cols + 1) for _ in range(rows + 1)]
    steps, side = [], 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                up, left, diag = dp[r][c + 1], dp[r + 1][c], dp[r][c]
                dp[r + 1][c + 1] = 1 + min(up, left, diag)
                side = max(side, dp[r + 1][c + 1])
                steps.append([f"({r}, {c})", f"1 + min(up {up}, left {left}, up-left {diag}) = {dp[r+1][c+1]}", side])
            else:
                steps.append([f"({r}, {c})", "rock: 0", side])
    inner = [row[1:] for row in dp[1:]]
    return (f"`grid = {grid}`.\n\n" + _table(["cell", "side of square ending here", "best side"], steps)
            + "\n\nSides table (without the zero padding):\n\n" + _grid_md(inner) + f"\n\nReturn {side} x {side} = {side * side}.")


def _trace_combos(amount, coins):
    ways = [0] * (amount + 1)
    ways[0] = 1
    rows = [["(start)", ways[:]]]
    for c in coins:
        for a in range(c, amount + 1):
            ways[a] += ways[a - c]
        rows.append([f"after coin {c}", ways[:]])
    return (f"amount = {amount}, coins = {coins}. `ways[a]` for a = 0..{amount}:\n\n" + _table(["step", "ways[0..amount]"], rows)
            + f"\n\nReturn ways[{amount}] = {ways[amount]}. Each row is one row of the 2-D table dp[coins allowed][amount].")


def _trace_signs(nums, target):
    counts = {0: 1}
    rows = [["(start)", dict(counts)]]
    for x in nums:
        nxt = {}
        for t, w in counts.items():
            nxt[t + x] = nxt.get(t + x, 0) + w
            nxt[t - x] = nxt.get(t - x, 0) + w
        counts = dict(sorted(nxt.items()))
        rows.append([f"x = {x}", counts])
    return (f"nums = {nums}, target = {target}. The dict maps running total -> number of sign choices.\n\n"
            + _table(["step", "counts"], rows) + f"\n\nReturn counts.get({target}, 0) = {counts.get(target, 0)}.")


def _trace_cooldown(prices):
    hold, sold, free = float("-inf"), 0, 0
    f = lambda v: "-inf" if v == float("-inf") else v
    rows = [["(start)", "-inf", 0, 0]]
    for p in prices:
        hold, sold, free = max(hold, free - p), hold + p, max(free, sold)
        rows.append([p, f(hold), f(sold), f(free)])
    return (f"`prices = {prices}`. Each row uses the previous row's values.\n\n" + _table(["price", "hold", "sold", "free"], rows)
            + f"\n\nReturn max(sold, free) = {max(sold, free)}. On the price-1 day, hold becomes free - 1 = 0 - 1 = -1 (buy at 1; free was still 0 because the sale at 5 only shows up in free one day later, which is the rest day rule). On the last day, sold = hold + 6 = -1 + 6 = 5.")


def _trace_edit(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    steps = []
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
                steps.append([f"({i}, {j})", f"'{a[i-1]}' = '{b[j-1]}': copy diagonal {dp[i][j]}", dp[i][j]])
            else:
                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
                steps.append([f"({i}, {j})", f"'{a[i-1]}' vs '{b[j-1]}': 1 + min(del {dp[i-1][j]}, ins {dp[i][j-1]}, rep {dp[i-1][j-1]})", dp[i][j]])
    return (f"a = '{a}' (rows), b = '{b}' (columns). Base row 0..{n}, base column 0..{m}.\n\n"
            + _table(["cell", "computation", "dp"], steps) + "\n\nFinished table:\n\n"
            + _grid_md(dp, ["''"] + list(a), ["''"] + list(b)) + f"\n\nReturn {dp[m][n]}.")


def _trace_weave(s1, s2, s3):
    m, n = len(s1), len(s2)
    dp = [[False] * (n + 1) for _ in range(m + 1)]
    dp[0][0] = True
    for i in range(m + 1):
        for j in range(n + 1):
            if i > 0 and dp[i - 1][j] and s1[i - 1] == s3[i + j - 1]:
                dp[i][j] = True
            if j > 0 and dp[i][j - 1] and s2[j - 1] == s3[i + j - 1]:
                dp[i][j] = True
    return (f"s1 = '{s1}' (rows), s2 = '{s2}' (columns), s3 = '{s3}'. T means s1[:i] and s2[:j] can form s3[:i + j].\n\n"
            + _grid_md(dp, ["''"] + list(s1), ["''"] + list(s2), _tf)
            + "\n\nThe T cells trace the weave: (0,0) -> a from s1 (1,0) -> x from s2 (1,1) -> b from s1 (2,1) -> y from s2 (2,2) -> c from s1 (3,2)."
            + f"\n\nReturn dp[{m}][{n}] = {dp[m][n]}.")


def _trace_climb(h):
    rows, cols = len(h), len(h[0])
    memo = {}
    order = []

    def climb(r, c):
        if (r, c) in memo:
            return memo[(r, c)]
        best = 1
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and h[nr][nc] > h[r][c]:
                best = max(best, 1 + climb(nr, nc))
        memo[(r, c)] = best
        order.append([f"({r}, {c})", h[r][c], best])
        return best

    for r in range(rows):
        for c in range(cols):
            climb(r, c)
    table = [[memo[(r, c)] for c in range(cols)] for r in range(rows)]
    return (f"`heights = {h}`. climb(0, 0) starts at height 1, which calls its higher neighbor, and so on. "
            "The calls finish (and are cached) from the top of the hike back down:\n\n"
            + _table(["cell finished", "height", "climb(cell)"], order)
            + "\n\nAll climb values:\n\n" + _grid_md(table) + f"\n\nReturn the max, {max(max(r) for r in table)}. Later starting cells reuse the cache instantly.")


def _trace_copies(s, t):
    m, n = len(s), len(t)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = 1
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            dp[i][j] = dp[i - 1][j] + (dp[i - 1][j - 1] if s[i - 1] == t[j - 1] else 0)
    return (f"s = '{s}' (rows), t = '{t}' (columns). Column '' is all 1s (empty t).\n\n"
            + _grid_md(dp, ["''"] + list(s), ["''"] + list(t))
            + "\n\nExample cell: row 6 ('g'), column 'g': skip it = dp[5][3] = 1, use it = dp[5][2] = 3 (ways to pick 'ba' from 'bagba'), total 4."
            + f"\n\nReturn dp[{m}][{n}] = {dp[m][n]}.")


def _trace_balloons(nums):
    vals = [1] + nums + [1]
    n = len(vals)
    dp = [[0] * n for _ in range(n)]
    rows = []
    for gap in range(2, n):
        for left in range(0, n - gap):
            right = left + gap
            opts = []
            for k in range(left + 1, right):
                gain = dp[left][k] + vals[left] * vals[k] * vals[right] + dp[k][right]
                opts.append(f"k={k} ({vals[k]} last): {dp[left][k]} + {vals[left]}x{vals[k]}x{vals[right]} + {dp[k][right]} = {gain}")
                dp[left][right] = max(dp[left][right], gain)
            rows.append([f"({left}, {right})", vals[left + 1:right], "; ".join(opts), dp[left][right]])
    return (f"vals = {vals} (padded). dp[l][r] = best for the balloons strictly between l and r.\n\n"
            + _table(["range (l, r)", "balloons inside", "k popped last: points", "dp[l][r]"], rows)
            + f"\n\nReturn dp[0][{n - 1}] = {dp[0][n - 1]}. The last row says 3 is popped LAST, and range (0, 3) says 2 is popped last among [2, 4]. Read forward, the plan is: pop 4 (2x4x3 = 24), then 2 (1x2x3 = 6), then 3 (1x3x1 = 3).")


def _trace_regex(s, p):
    m, n = len(s), len(p)
    dp = [[False] * (n + 1) for _ in range(m + 1)]
    dp[0][0] = True
    for j in range(2, n + 1):
        if p[j - 1] == "*":
            dp[0][j] = dp[0][j - 2]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if p[j - 1] == "*":
                dp[i][j] = dp[i][j - 2]
                if p[j - 2] == "." or p[j - 2] == s[i - 1]:
                    dp[i][j] = dp[i][j] or dp[i - 1][j]
            elif p[j - 1] == "." or p[j - 1] == s[i - 1]:
                dp[i][j] = dp[i - 1][j - 1]
    return (f"s = '{s}' (rows), p = '{p}' (columns). T means s[:i] matches p[:j].\n\n"
            + _grid_md(dp, ["''"] + list(s), ["''"] + list(p), _tf)
            + "\n\nHow to read it:\n\n"
            "- Row '': `c*` can be empty, so (0, 2) is T; `c*a*` too, so (0, 4) is T.\n"
            "- Row 'a', column `*` after `a`: use `a*` once, reading the row above in the same column (0, 4) = T.\n"
            "- Row 'a' (second), same column: `a*` eats another a, reading (1, 4) = T.\n"
            "- Row 'b', column 'b': plain letter match, reading the diagonal (2, 4) = T.\n\n"
            f"Return dp[{m}][{n}] = {dp[m][n]}.")


_LEARN = {
    "dp2-grid-routes": dict(
        restate="A robot goes from the top-left to the bottom-right of an m x n grid, moving only right or down. Count the routes. In: m and n. Out: a count. Tiny example: 2 x 2 has 2 routes.",
        brute="""Recursively try right and down from every cell:

```python
class Solution:
    def count_routes(self, m: int, n: int) -> int:
        def go(r, c):
            if r == m - 1 and c == n - 1:  # reached the goal: one route
                return 1
            if r >= m or c >= n:  # walked off the grid
                return 0
            return go(r + 1, c) + go(r, c + 1)

        return go(0, 0)
```

The number of calls is about the number of routes itself, which for 18 x 18 is over 2 billion. Exponential.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""The **last move** into a cell came from above or from the left, and those two groups of routes never overlap, so `routes(r, c) = routes(r - 1, c) + routes(r, c - 1)`. Only m x n different cells exist, so a table computes each once. A grid + "only right or down" + "how many" is the classic 2-D DP signal. The lesson's "three ways" section uses this exact problem.""",
        trace=_trace_routes(3, 4),
        chunks=_chunks(_sol("dp2-grid-routes"), [
            ("class Solution", "Signature: two ints in, a count out."),
            ("row = [1] * n", "**Base case row.** Every top-row cell has exactly 1 route (straight right). We keep just ONE row, which is the lesson's space-optimized form."),
            ("for _ in range(1, m)", "**Order:** each remaining row, top to bottom, and columns left to right. Column 0 stays 1 (straight down), so start at column 1."),
            ("row[c] += row[c - 1]", "**Recurrence in one line.** Before this line, row[c] still holds the value from the row above; row[c - 1] already holds this row's value for the cell to the left. Above + left."),
            ("return row[-1]", "**Answer:** bottom-right cell."),
        ]),
    ),
    "dp2-grid-routes-blocked": dict(
        restate="Same robot and moves, but some cells are closed (1). Count the routes that never touch a closed cell. In: a 0/1 grid. Out: a count. Tiny example: `[[0, 1], [0, 0]]` has 1 route (down, right).",
        brute="""Recursively explore right and down, stopping at closed cells. In an open 40 x 40 grid that is about 10^22 routes to walk one by one: exponential and hopeless.

In code:

```python
class Solution:
    def count_open_routes(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])

        def go(r, c):
            if r >= rows or c >= cols or grid[r][c] == 1:  # off the grid, or closed
                return 0
            if r == rows - 1 and c == cols - 1:
                return 1
            return go(r + 1, c) + go(r, c + 1)

        return go(0, 0)
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Same recurrence as the open grid, plus one rule: a closed cell has **0 routes**. The 0 then flows into its neighbors automatically, so walls block everything behind them. Read neighbors only if they exist (on the edges one of them is missing).""",
        trace=_trace_blocked([[0, 0, 0], [0, 1, 0], [0, 0, 0]]),
        chunks=_chunks(_sol("dp2-grid-routes-blocked"), [
            ("class Solution", "Signature."),
            ("rows, cols", "**Define the table.** dp[r][c] = routes from the start to (r, c). Built with a comprehension so rows are separate lists."),
            ("for r in range(rows)", "**Order:** row by row, left to right, so above and left are ready."),
            ("if grid[r][c] == 1", "**Closed cell:** 0 routes can end here."),
            ("elif r == 0 and c == 0", "**Base case:** the open start has one route."),
            ("else:", "**Recurrence:** routes from above plus routes from the left, using 0 for a neighbor outside the grid."),
            ("return dp[rows - 1]", "**Answer:** bottom-right (0 if it is closed)."),
        ]),
    ),
    "dp2-cheapest-grid-path": dict(
        restate="Each cell has a toll. Go from top-left to bottom-right moving right or down, paying every cell you visit. Find the cheapest total. In: a grid of tolls. Out: a number. Tiny example: one row `[3, 2, 9]` costs 14.",
        brute="""Try every right/down path and add up tolls. A 60 x 60 grid has around 10^34 paths: exponential.

In code:

```python
class Solution:
    def min_path_cost(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])

        def go(r, c):  # cheapest way from (r, c) to the bottom-right
            if r >= rows or c >= cols:  # off the grid: never the cheapest
                return inf
            if r == rows - 1 and c == cols - 1:
                return grid[r][c]
            return grid[r][c] + min(go(r + 1, c), go(r, c + 1))

        return go(0, 0)
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""The cheapest way into (r, c) came from the **cheaper** of above and left, so `dp[r][c] = min(above, left) + grid[r][c]`. Same table as counting routes, with `min` and `+ toll` instead of `+`. "Minimum cost path" + "right or down" = grid DP.""",
        trace=_trace_minpath([[1, 4, 2], [1, 7, 1], [5, 1, 1]]),
        chunks=_chunks(_sol("dp2-cheapest-grid-path"), [
            ("class Solution", "Signature."),
            ("rows, cols", "**Define:** dp[r][c] = cheapest total to reach (r, c), including its own toll."),
            ("for r in range(rows)", "**Order:** row by row, left to right."),
            ("if r == 0 and c == 0", "**Base:** the start costs its own toll."),
            ("elif r == 0", "**Edges:** on the top row the only way in is from the left; in the left column, from above."),
            ("else:", "**Recurrence:** cheaper neighbor plus this toll."),
            ("return dp[rows - 1]", "**Answer:** bottom-right."),
        ]),
    ),
    "dp2-triangle-descent": dict(
        restate="A number pyramid: walk from the top to the bottom row, each step moving to the same position or one to the right on the next row. Minimize the sum. In: list of rows. Out: smallest sum. Tiny example: `[[1], [2, 3]]` gives 3.",
        brute="""Try every path: each step branches 2 ways, so 2^(rows - 1) paths. With 200 rows that is 2^199 paths, impossible.

In code:

```python
class Solution:
    def min_descent(self, triangle: List[List[int]]) -> int:
        def go(k, i):  # cheapest way down from row k, position i
            if k == len(triangle) - 1:  # last row
                return triangle[k][i]
            return triangle[k][i] + min(go(k + 1, i), go(k + 1, i + 1))

        return go(0, 0)
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Let best(k, i) = cheapest sum from (k, i) **down to the bottom**. It is the number itself plus the cheaper of the two cells below. Going **bottom-up** means the answer ends in a single cell at the top, and one list (the row below) is enough. "Minimum path" + "adjacent choices on the next row" = DP.""",
        trace=_trace_triangle([[3], [6, 2], [1, 9, 8], [5, 4, 7, 2]]),
        chunks=_chunks(_sol("dp2-triangle-descent"), [
            ("class Solution", "Signature."),
            ("best = triangle[-1][:]", "**Base case:** from the bottom row, the cheapest descent is the number itself. `[:]` makes a copy so the input is not changed."),
            ("for k in range", "**Order:** rows from second-to-last up to the top. Within a row, left to right is safe: best[i + 1] is not overwritten until after best[i] uses it."),
            ("best[i] = ", "**Recurrence:** this number plus the cheaper of the two cells below."),
            ("return best[0]", "**Answer:** the top."),
        ]),
    ),
    "dp2-shared-subsequence": dict(
        restate="Find the longest sequence of letters that appears in order (gaps allowed) in both strings. Return its length. Tiny example: 'data' and 'math' share 'at', length 2.",
        brute="""List every subsequence of `a` (2^m of them) and check whether each is a subsequence of `b`. At 150 letters, 2^150 is astronomically large.

In code:

```python
class Solution:
    def lcs_length(self, a: str, b: str) -> int:
        def is_subsequence(small, big):
            i = 0
            for ch in big:
                if i < len(small) and ch == small[i]:
                    i += 1
            return i == len(small)

        best = 0
        for mask in range(1 << len(a)):  # every subsequence of a
            picked = [a[i] for i in range(len(a)) if mask >> i & 1]
            if is_subsequence(picked, b):
                best = max(best, len(picked))
        return best
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Look at the **last letters** of the two prefixes. If they match, both join the answer (diagonal + 1). If not, one of them is unused: drop a's (above) or b's (left), take the max. Two strings + "subsequence" = the classic two-string table from the lesson's template.""",
        trace=_trace_lcs("dance", "cane"),
        chunks=_chunks(_sol("dp2-shared-subsequence"), [
            ("class Solution", "Signature."),
            ("m, n = len(a), len(b)", "**Define:** dp[i][j] = LCS of a[:i] and b[:j]. One extra row and column for the empty prefix, all 0 (base cases)."),
            ("for i in range(1, m + 1)", "**Order:** row by row, left to right."),
            ("if a[i - 1] == b[j - 1]", "**Match:** cell (i, j) talks about letters a[i - 1] and b[j - 1]. Equal letters extend the diagonal by 1."),
            ("else:", "**No match:** drop one last letter, keep the better result."),
            ("return dp[m][n]", "**Answer:** bottom-right."),
        ]),
    ),
    "dp2-biggest-square": dict(
        restate="In a grid of 0 (rock) and 1 (grass), find the biggest all-grass square and return its area. Tiny example: `[[1, 1], [1, 1]]` gives 4.",
        brute="""For every top-left corner and every size, check every cell inside: about O((rows x cols) x side^3). At 150 x 150 that is far beyond 10^9 steps.

In code:

```python
class Solution:
    def largest_square_area(self, grid: List[List[int]]) -> int:
        rows, cols = len(grid), len(grid[0])

        def all_ones(r, c, size):  # check every cell of this square
            for x in range(r, r + size):
                for y in range(c, c + size):
                    if grid[x][y] != 1:
                        return False
            return True

        best = 0
        for r in range(rows):  # every top-left corner
            for c in range(cols):
                for size in range(1, min(rows - r, cols - c) + 1):  # every size that fits
                    if all_ones(r, c, size):
                        best = max(best, size)
        return best * best
```""",
        insight="""Let dp at (r, c) be the side of the biggest square whose **bottom-right corner** is (r, c). A k x k square there needs (k - 1)-squares ending above, left and up-left, so `side = 1 + min(up, left, up-left)`. "Largest square" = an 'ending at' grid DP.""",
        trace=_trace_square([[1, 1, 0], [1, 1, 1], [0, 1, 1]]),
        chunks=_chunks(_sol("dp2-biggest-square"), [
            ("class Solution", "Signature."),
            ("rows, cols", "**Define:** dp[r + 1][c + 1] = side of the biggest square ending at (r, c). The extra zero row and column mean we never check edges. `side` tracks the best."),
            ("for r in range(rows)", "**Order:** row by row, left to right."),
            ("if grid[r][c] == 1", "**Recurrence:** grass extends the smallest of the three neighbor squares by 1. Rock stays 0. Update the best side."),
            ("return side * side", "**Answer:** the area."),
        ]),
    ),
    "dp2-coin-combos": dict(
        restate="Count how many different combinations of coins (unlimited supply, order does not matter) add up to the amount. Tiny example: amount 3, coins [1, 2]: 1+1+1 and 1+2, so 2.",
        brute="""Recursively decide how many of each coin to use:

```python
class Solution:
    def count_combos(self, amount: int, coins: List[int]) -> int:
        def go(i, rest):  # ways to make rest using coins[i:]
            if rest == 0:
                return 1
            if i == len(coins) or rest < 0:
                return 0
            use_it = go(i, rest - coins[i])  # use this coin, and maybe again
            move_on = go(i + 1, rest)        # never use this coin again
            return use_it + move_on

        return go(0, amount)
```

Without a memo the same (i, rest) pairs repeat exponentially often.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""The state is **(which coin types are allowed, amount left)**: dp[i][a] = dp[i - 1][a] (none of coin i) + dp[i][a - coin] (one more of coin i). Squeeze it into one list by putting the **coin loop outside**, so each combination is built in one fixed coin order and counted once. Amounts go up because coins are unlimited.""",
        trace=_trace_combos(5, [1, 2, 5]),
        chunks=_chunks(_sol("dp2-coin-combos"), [
            ("class Solution", "Signature."),
            ("ways = [0] * (amount + 1)", "**Define and base.** ways[a] = combinations that make a with the coins handled so far. ways[0] = 1: the empty combination."),
            ("for c in coins", "**Coin loop outside**, amounts inside going up from c. Each new ways[a] adds the combinations that use at least one more c, which end at a - c."),
            ("return ways[amount]", "**Answer.**"),
        ]),
    ),
    "dp2-sign-assignments": dict(
        restate="Put + or - in front of each number and add them up. Count the sign choices that hit the target. Tiny example: [1, 1, 1] with target 1 has 3 ways (which one gets the minus).",
        brute="""Try all sign combinations with recursion: 2^n leaves. For n = 20 that is about a million, borderline in Python, and it doubles with every extra number.

In code:

```python
class Solution:
    def count_sign_ways(self, nums: List[int], target: int) -> int:
        def go(i, total):  # try both signs for every number
            if i == len(nums):
                return 1 if total == target else 0
            return go(i + 1, total + nums[i]) + go(i + 1, total - nums[i])

        return go(0, 0)
```""",
        insight="""After the first i numbers, only the **running total** matters, not which signs made it. Many sign patterns share a total, so count them together: a dict from total to number of ways, updated one number at a time. This is a 2-D state (index, total) kept one row at a time.""",
        trace=_trace_signs([2, 3, 1], 0),
        chunks=_chunks(_sol("dp2-sign-assignments"), [
            ("class Solution", "Signature."),
            ("counts = {0: 1}", "**Base row:** before any numbers, total 0 is reached in one way."),
            ("for x in nums", "**Next row.** A fresh `defaultdict(int)` (missing keys start at 0). Every existing total splits into total + x and total - x, carrying its count of ways."),
            ("counts = nxt", "Move to the new row; the old one is no longer needed."),
            ("return counts.get", "**Answer:** ways to land on target, or 0 if never reached."),
        ]),
    ),
    "dp2-trade-with-cooldown": dict(
        restate="Buy and sell a stock as often as you like, holding at most one share, but you must rest the day after a sale (no buying). Maximize profit. Tiny example: `[1, 2]`: buy at 1, sell at 2, profit 1.",
        brute="""Each day choose buy / sell / wait recursively. Three branches per day: up to 3^n paths. With 300 days that is impossible.

In code:

```python
class Solution:
    def max_profit(self, prices: List[int]) -> int:
        n = len(prices)

        def go(day, holding):  # best profit from this day on
            if day >= n:
                return 0
            wait = go(day + 1, holding)
            if holding:
                sell = prices[day] + go(day + 2, False)  # skip a day after selling
                return max(wait, sell)
            buy = -prices[day] + go(day + 1, True)
            return max(wait, buy)

        return go(0, False)
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""At the end of each day you are in one of **three states**: holding, just sold (resting tomorrow), or free. The best profit for each state only depends on yesterday's three values. That is a table dp[day][state]; keeping just yesterday's row gives three variables. Draw the state arrows: free -> hold (buy), hold -> sold (sell), sold -> free (rest).""",
        trace=_trace_cooldown([2, 5, 1, 4, 6]),
        chunks=_chunks(_sol("dp2-trade-with-cooldown"), [
            ("class Solution", "Signature."),
            ('hold = float("-inf")', "**Base:** before day 0 you cannot be holding (-infinity, never picked by max). Sold and free start at 0 profit."),
            ("for p in prices", "**One row per day.** hold: keep holding, or buy today from FREE (the rest day rule). sold: sell today from hold. free: stay free, or yesterday's sale becomes today's rest. The single tuple assignment uses only yesterday's values."),
            ("return max(sold, free)", "**Answer:** ending with a share is never best, so compare the two no-share states."),
        ]),
    ),
    "dp2-edit-steps": dict(
        restate="Fewest single-letter inserts, deletes or replaces to turn word a into word b. Tiny example: 'table' -> 'able' is 1 (delete t).",
        brute="""Recursively try all three edits whenever letters differ: three branches per step, O(3^(m + n)). For 140-letter words that never finishes.

In code:

```python
class Solution:
    def edit_distance(self, a: str, b: str) -> int:
        def go(i, j):  # edits to turn a[i:] into b[j:]
            if i == len(a):
                return len(b) - j  # insert the rest of b
            if j == len(b):
                return len(a) - i  # delete the rest of a
            if a[i] == b[j]:
                return go(i + 1, j + 1)
            delete = go(i + 1, j)
            insert = go(i, j + 1)
            replace = go(i + 1, j + 1)
            return 1 + min(delete, insert, replace)

        return go(0, 0)
```""",
        insight="""Compare the **last letters** of the two prefixes. Equal: free, copy the diagonal. Different: the last edit was delete (above), insert (left) or replace (diagonal); pay 1 plus the cheapest. The base row and column count pure inserts and deletes. This is the lesson's second visual.""",
        trace=_trace_edit("sun", "snow"),
        chunks=_chunks(_sol("dp2-edit-steps"), [
            ("class Solution", "Signature."),
            ("m, n = len(a), len(b)", "**Define:** dp[i][j] = fewest edits turning a[:i] into b[:j]."),
            ("for i in range(m + 1)", "**Base cases:** column 0 is i (delete everything), row 0 is j (insert everything)."),
            ("for i in range(1, m + 1)", "**Order:** row by row, left to right."),
            ("if a[i - 1] == b[j - 1]", "**Match:** no edit for these letters, copy the diagonal."),
            ("else:", "**Mismatch:** 1 + the cheapest of delete (above), insert (left), replace (diagonal)."),
            ("return dp[m][n]", "**Answer.**"),
        ]),
    ),
    "dp2-weave-strings": dict(
        restate="Can s3 be formed by mixing all letters of s1 and s2, keeping each one's internal order? Tiny example: 'a' and 'b' weave into 'ab' or 'ba', but not 'aa'.",
        brute="""At each letter of s3, try taking it from s1 or from s2 (when both match): up to 2^(m + n) choices. With 100-letter strings that is far too many.

In code:

```python
class Solution:
    def can_weave(self, s1: str, s2: str, s3: str) -> bool:
        if len(s1) + len(s2) != len(s3):
            return False

        def go(i, j):  # s1[:i] and s2[:j] are used up
            k = i + j  # next position in s3
            if k == len(s3):
                return True
            if i < len(s1) and s1[i] == s3[k] and go(i + 1, j):  # take it from s1
                return True
            if j < len(s2) and s2[j] == s3[k] and go(i, j + 1):  # take it from s2
                return True
            return False

        return go(0, 0)
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""After using i letters of s1 and j of s2, you have built exactly s3[:i + j], so **(i, j)** is the whole state. The last letter came from s1 or s2: `dp[i][j] = (dp[i-1][j] and s1[i-1] == s3[i+j-1]) or (dp[i][j-1] and s2[j-1] == s3[i+j-1])`. Two strings consumed in order = two-string table.""",
        trace=_trace_weave("abc", "xy", "axbyc"),
        chunks=_chunks(_sol("dp2-weave-strings"), [
            ("class Solution", "Signature."),
            ("m, n = len(s1), len(s2)", "Lengths must add up, otherwise some letter is missing or extra. This also keeps indexes into s3 valid."),
            ("dp = [[False]", "**Define and base.** dp[i][j] = s1[:i] and s2[:j] can form s3[:i + j]. dp[0][0] = True."),
            ("for i in range(m + 1)", "**Order:** start at 0 so the first row and column use the same rules."),
            ("if i > 0 and dp[i - 1][j]", "**Last letter from s1** or **from s2**; either one makes the cell True."),
            ("return dp[m][n]", "**Answer.**"),
        ]),
    ),
    "dp2-longest-climb-in-grid": dict(
        restate="In a grid of heights, find the longest path of cells where each step goes to an up/down/left/right neighbor that is strictly higher. Count cells. Tiny example: `[[4, 4], [4, 4]]` gives 1.",
        brute="""Start a depth-first search from every cell and explore every uphill path. Paths share huge overlapping tails, so the work can grow exponentially with the grid size.

In code:

```python
class Solution:
    def longest_climb(self, heights: List[List[int]]) -> int:
        rows, cols = len(heights), len(heights[0])

        def climb(r, c):  # longest uphill path starting at (r, c)
            best = 1
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and heights[nr][nc] > heights[r][c]:
                    best = max(best, 1 + climb(nr, nc))
            return best

        answer = 0
        for r in range(rows):
            for c in range(cols):
                answer = max(answer, climb(r, c))  # recomputes the same tails
        return answer
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Because every step goes **strictly up**, a hike can never loop. So "longest hike starting at (r, c)" is a clean subproblem: 1 + the best of its higher neighbors. There is no simple row order, so use **top-down memoization** (`@cache`), the first form in the lesson template.""",
        trace=_trace_climb([[1, 2, 3], [6, 5, 4], [7, 8, 9]]),
        chunks=_chunks(_sol("dp2-longest-climb-in-grid"), [
            ("class Solution", "Signature."),
            ("rows, cols", "Grid size, used for bounds checks."),
            ("@cache", "**Define:** climb(r, c) = cells in the longest uphill hike starting at (r, c). `@cache` stores each answer, so each cell is solved once. **Base:** just this cell, 1."),
            ("for dr, dc", "**Choice:** each of the 4 neighbors that is inside the grid and strictly higher. The bounds check comes first so we never index outside."),
            ("best = max(best, 1 + climb", "1 for this cell plus the best hike from that neighbor."),
            ("return best", "Return (and cache) the best."),
            ("return max(climb", "**Answer:** a hike may start anywhere, so take the max over all cells."),
        ]),
    ),
    "dp2-count-hidden-copies": dict(
        restate="Count the ways to pick positions in s that spell t in order. Tiny example: s = 'aaa', t = 'aa': pick any 2 of 3 positions, 3 ways.",
        brute="""Try every set of len(t) positions in s: C(m, n) sets. For s of length 40 and t of length 20 that is 137 billion sets.

In code:

```python
class Solution:
    def count_copies(self, s: str, t: str) -> int:
        count = 0
        for positions in combinations(range(len(s)), len(t)):  # every set of len(t) positions
            picked = "".join(s[p] for p in positions)
            if picked == t:
                count += 1
        return count
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Look at s's **last letter**: either it is not used (dp[i - 1][j]) or, if it equals t's last letter, it is used for it (dp[i - 1][j - 1]). Counting problems **add** the options. Base: an empty t can be picked in exactly 1 way. Two strings + "number of distinct subsequences" = two-string table.""",
        trace=_trace_copies("bagbag", "bag"),
        chunks=_chunks(_sol("dp2-count-hidden-copies"), [
            ("class Solution", "Signature."),
            ("m, n = len(s), len(t)", "**Define:** dp[i][j] = ways to pick t[:j] from s[:i]."),
            ("for i in range(m + 1):", "**Base:** column 0 is 1 (picking nothing). Row 0 stays 0 for j > 0."),
            ("for i in range(1, m + 1)", "**Order:** row by row."),
            ("dp[i][j] = dp[i - 1][j]", "**Skip** s's last letter, plus **use** it when it matches t's last letter."),
            ("return dp[m][n]", "**Answer.**"),
        ]),
    ),
    "dp2-pop-balloons": dict(
        restate="Pop balloons one by one; each pop earns left neighbor x itself x right neighbor (1 past the ends). Choose the order that earns the most. Tiny example: [5] earns 1 x 5 x 1 = 5.",
        brute="""Try every pop order: n! orders. For 12 balloons that is 479 million orders, each costing O(n) to score.

In code:

```python
class Solution:
    def max_coins(self, nums: List[int]) -> int:
        best = 0
        for order in permutations(range(len(nums))):  # every pop order
            alive = list(range(len(nums)))
            coins = 0
            for balloon in order:
                p = alive.index(balloon)
                left = nums[alive[p - 1]] if p > 0 else 1
                right = nums[alive[p + 1]] if p + 1 < len(alive) else 1
                coins += left * nums[balloon] * right
                alive.pop(p)
            best = max(best, coins)
        return best
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Choosing the **first** balloon to pop changes everyone's neighbors. Choosing the **last** balloon k in a range does not: while the rest pop, k separates the left part from the right part, and when k finally pops its neighbors are the range's walls. So `dp[l][r] = max over k of dp[l][k] + vals[l] * vals[k] * vals[r] + dp[k][r]`. This is **interval DP**: fill by range length.""",
        trace=_trace_balloons([2, 4, 3]),
        chunks=_chunks(_sol("dp2-pop-balloons"), [
            ("class Solution", "Signature."),
            ("vals = [1] + nums + [1]", "Pad with the imaginary 1s so every balloon always has two neighbors."),
            ("dp = [[0] * n", "**Define:** dp[left][right] = best points for popping everything strictly between left and right. Empty ranges are 0 (base)."),
            ("for gap in range(2, n)", "**Order:** short ranges first (gap 2 has one balloon inside), then every range of that width."),
            ("for k in range(left + 1, right)", "**Last choice:** k is popped last. Left side + k's pop with the walls as neighbors + right side. Keep the best."),
            ("return dp[0][n - 1]", "**Answer:** everything between the two padded walls."),
        ]),
    ),
    "dp2-wildcard-pattern": dict(
        restate="Does the pattern match the whole string? '.' is any one letter, and 'x*' means zero or more x's. Tiny example: 'aaa' matches 'a*', but 'ab' does not match 'a'.",
        brute="""Backtrack: at each 'x*' try using it 0, 1, 2, ... times. Patterns like 'a*a*a*a*c' against 'aaaa...b' make the number of tries explode exponentially.

In code:

```python
class Solution:
    def is_match(self, s: str, p: str) -> bool:
        def go(i, j):  # does s[i:] match p[j:]?
            if j == len(p):
                return i == len(s)
            if j + 1 < len(p) and p[j + 1] == "*":
                while True:
                    if go(i, j + 2):  # stop using "x*" here and match the rest
                        return True
                    if i < len(s) and p[j] in (s[i], "."):  # let "x*" use one more character
                        i += 1
                    else:
                        return False
            if i < len(s) and p[j] in (s[i], "."):
                return go(i + 1, j + 1)
            return False

        return go(0, 0)
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""The answer for (i letters of s, j characters of p) depends only on smaller prefixes. Look at p's **last token**: a plain letter or '.' must match s's last letter (diagonal). A star token 'x*' is either used **zero** times (two columns left) or eats s's last letter and **stays** on the same token (the row above). Two strings compared by prefixes = two-string table.""",
        trace=_trace_regex("aab", "c*a*b"),
        chunks=_chunks(_sol("dp2-wildcard-pattern"), [
            ("class Solution", "Signature."),
            ("m, n = len(s), len(p)", "**Define and base:** dp[i][j] = s[:i] matches p[:j]. Empty matches empty."),
            ("for j in range(2, n + 1)", "**Base row:** an empty string matches a pattern only if every 'x*' is used zero times, so copy from two columns left."),
            ("for i in range(1, m + 1)", "**Order:** row by row."),
            ('if p[j - 1] == "*"', "**Star token:** zero copies (dp[i][j - 2]), or if x matches s's last letter, eat it and stay on the token (dp[i - 1][j])."),
            ("elif p[j - 1]", "**Plain letter or dot:** must match s's last letter, then both step back (diagonal)."),
            ("return dp[m][n]", "**Answer:** whole string, whole pattern."),
        ]),
    ),
}


_GUIDED_EXTRA = {
    "dp2-triangle-descent": [
        dict(kind="mcq", q="From position i on row k, which positions can you step to on row k + 1?",
             options=["i - 1 and i", "i and i + 1", "Any position", "Only i"],
             answer=1, explain="So best(k, i) reads best(k + 1, i) and best(k + 1, i + 1)."),
        dict(kind="mcq", q="Why go bottom-up instead of top-down?",
             options=["It is the only correct way", "The answer then ends in the single top cell, and one list of the row below is enough", "Top-down needs sorting", "Negative numbers"],
             answer=1, explain="Top-down works too but ends at many bottom cells and needs a final min."),
        dict(kind="fill", q="Fill in the update.",
             code="for i in range(k + 1):\n    best[i] = triangle[k][i] + min(best[___], best[___])",
             blanks=["i", "i+1"], explain="The two cells below position i."),
    ],
    "dp2-shared-subsequence": [
        dict(kind="mcq", q="The last letters a[i - 1] and b[j - 1] are equal. What is dp[i][j]?",
             options=["max(dp[i - 1][j], dp[i][j - 1])", "dp[i - 1][j - 1] + 1", "dp[i - 1][j] + 1", "0"],
             answer=1, explain="Both letters join the common subsequence; the rest is the diagonal."),
        dict(kind="mcq", q="They differ. What is dp[i][j]?",
             options=["dp[i - 1][j - 1]", "max(dp[i - 1][j], dp[i][j - 1])", "dp[i - 1][j - 1] + 1", "min(dp[i - 1][j], dp[i][j - 1])"],
             answer=1, explain="At least one of them is unused, so drop a's (above) or b's (left), keeping the better."),
        dict(kind="fill", q="Fill in both branches.",
             code="if a[i - 1] == b[j - 1]:\n    dp[i][j] = dp[i - 1][___] + 1\nelse:\n    dp[i][j] = ___(dp[i - 1][j], dp[i][j - 1])",
             blanks=["j-1", "max"], explain="Diagonal plus one on a match, else the better of above and left."),
    ],
    "dp2-biggest-square": [
        dict(kind="mcq", q="What does dp at (r, c) mean?",
             options=["Area of the biggest square anywhere in the first r rows", "Side of the biggest all-grass square whose bottom-right corner is (r, c)", "Number of grass cells", "Side of a square whose top-left is (r, c)"],
             answer=1, explain="Fixing the bottom-right corner makes the neighbors (up, left, up-left) the subproblems."),
        dict(kind="mcq", q="Up = 2, left = 3, up-left = 2, and (r, c) is grass. What is the side here?",
             options=["4", "3", "2", "1"],
             answer=1, explain="1 + min(2, 3, 2) = 3. The smallest neighbor limits the square."),
        dict(kind="fill", q="Fill in the recurrence and the return.",
             code="dp[r + 1][c + 1] = 1 + ___(dp[r][c + 1], dp[r + 1][c], dp[r][c])\n...\nreturn side * ___",
             blanks=["min", "side"], explain="The smallest of the three neighbors plus one; return the area."),
    ],
    "dp2-coin-combos": [
        dict(kind="mcq", q="With `for a ...: for c in coins: ways[a] += ways[a - c]` (amount loop outside), what do you count for amount 3, coins [1, 2]?",
             options=["2 combinations", "3: 1+1+1, 1+2 and 2+1 counted separately", "1", "0"],
             answer=1, explain="Amount outside counts ordered sequences. Put the coin loop outside to count combinations."),
        dict(kind="mcq", q="Why does the inner amount loop go UP here (unlike the equal-piles knapsack)?",
             options=["Speed", "Coins are unlimited, so ways[a - c] may already include coin c", "To sort the coins", "It must go down"],
             answer=1, explain="Going up lets a coin be reused; going down would allow each coin at most once."),
        dict(kind="fill", q="Fill in the loops.",
             code="ways[0] = ___\nfor c in coins:\n    for a in range(c, amount + 1):\n        ways[a] += ways[a - ___]",
             blanks=["1", "c"], explain="One way to make 0; add the combinations that end with one more coin c."),
    ],
    "dp2-sign-assignments": [
        dict(kind="mcq", q="After deciding signs for the first i numbers, what information do you need to finish?",
             options=["The exact signs used", "Only the running total", "The largest number", "Nothing"],
             answer=1, explain="Different sign patterns with the same total behave the same from here on, so count them together."),
        dict(kind="mcq", q="nums = [0], target 0. What is the answer?",
             options=["0", "1", "2", "It is undefined"],
             answer=2, explain="+0 and -0 are two different sign choices."),
        dict(kind="fill", q="Fill in the split of each total.",
             code="for total, ways in counts.items():\n    nxt[total + x] += ___\n    nxt[total ___ x] += ways",
             blanks=["ways", "-"], explain="Each way splits into a plus and a minus version."),
    ],
    "dp2-trade-with-cooldown": [
        dict(kind="mcq", q="Which state can you BUY from today?",
             options=["sold (you sold yesterday)", "free (no share and not resting)", "hold", "Any state"],
             answer=1, explain="The day after a sale is a rest day, so buying must come from free."),
        dict(kind="mcq", q="Why update all three with one tuple assignment?",
             options=["It is faster", "Every right side must use YESTERDAY's values; updating one at a time would mix in today's", "Python requires it", "To save memory"],
             answer=1, explain="The whole right side is evaluated before any variable changes."),
        dict(kind="fill", q="Fill in the transitions.",
             code="hold, sold, free = max(hold, ___ - p), hold + ___, max(free, sold)",
             blanks=["free", "p"], explain="Buy from free; selling adds today's price to the holding profit."),
    ],
    "dp2-edit-steps": [
        dict(kind="mcq", q="In edit distance, what does moving from dp[i - 1][j] to dp[i][j] mean?",
             options=["Insert b's letter", "Delete a's last letter", "Replace", "A free match"],
             answer=1, explain="Up = delete, left = insert, diagonal = replace (or a free match)."),
        dict(kind="mcq", q="What is dp[3][0]?",
             options=["0", "3", "1", "It depends on b"],
             answer=1, explain="Turning 3 letters into an empty string takes 3 deletes."),
        dict(kind="fill", q="Fill in the mismatch case.",
             code="dp[i][j] = ___ + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][___])",
             blanks=["1", "j-1"], explain="Pay one edit plus the cheapest of delete, insert, replace."),
    ],
    "dp2-weave-strings": [
        dict(kind="mcq", q="After using i letters of s1 and j letters of s2, which part of s3 have you built?",
             options=["s3[:i]", "s3[:i + j]", "s3[:j]", "All of s3"],
             answer=1, explain="Each used letter is one letter of s3, so (i, j) fully describes the state."),
        dict(kind="mcq", q="s1 = 'aa', s2 = 'ab', s3 = 'aaba'. Does 'take from s1 whenever it matches' work?",
             options=["Yes", "No: you need to try both strings when both offer the same letter", "Only if s1 is shorter", "Only for even lengths"],
             answer=1, explain="Greedy gets stuck; the table tries both options."),
        dict(kind="fill", q="Fill in the s1 case.",
             code="if i > 0 and dp[i - 1][___] and s1[i - 1] == s3[i + j - ___]:\n    dp[i][j] = True",
             blanks=["j", "1"], explain="The previous state used one fewer letter of s1; s1's letter must equal the newest letter of s3."),
    ],
    "dp2-longest-climb-in-grid": [
        dict(kind="mcq", q="Why can memoized recursion work here without getting stuck in a loop?",
             options=["The grid is small", "Every step goes strictly uphill, so a path can never return to a cell", "Python prevents loops", "Because of the cache"],
             answer=1, explain="No cycles means climb(r, c) never depends on itself."),
        dict(kind="mcq", q="Why is top-down (memo) a natural choice instead of a row-by-row table?",
             options=["Tables cannot store ints", "There is no simple row order: a cell depends on higher neighbors in any direction", "It uses less memory", "It is required by Python"],
             answer=1, explain="The recursion discovers the right order for you. (Sorting cells by height also works.)"),
        dict(kind="fill", q="Fill in the neighbor check and update.",
             code="if 0 <= nr < rows and 0 <= nc < cols and heights[nr][nc] ___ heights[r][c]:\n    best = max(best, ___ + climb(nr, nc))",
             blanks=[">", "1"], explain="Strictly higher neighbors only; add 1 for the current cell."),
    ],
    "dp2-count-hidden-copies": [
        dict(kind="mcq", q="What is dp[i][0] (ways to pick an empty t from s[:i])?",
             options=["0", "1", "i", "It depends"],
             answer=1, explain="Picking nothing is exactly one way."),
        dict(kind="mcq", q="s[i - 1] == t[j - 1]. What is dp[i][j]?",
             options=["dp[i - 1][j - 1]", "dp[i - 1][j] + dp[i - 1][j - 1]", "max(dp[i - 1][j], dp[i - 1][j - 1])", "dp[i][j - 1] + 1"],
             answer=1, explain="Either skip s's letter or use it for t's last letter; counting adds both."),
        dict(kind="fill", q="Fill in the recurrence.",
             code="dp[i][j] = dp[i - 1][___]\nif s[i - 1] == t[j - 1]:\n    dp[i][j] += dp[i - 1][___]",
             blanks=["j", "j-1"], explain="Skip option, plus the use option on a match."),
    ],
    "dp2-pop-balloons": [
        dict(kind="mcq", q="Why think about the LAST balloon popped in a range instead of the first?",
             options=["It is shorter to code", "The last one keeps the left and right parts independent, and its neighbors at pop time are the range's walls", "The first one always earns 0", "No reason"],
             answer=1, explain="Popping first changes neighbors on both sides; popping last does not."),
        dict(kind="mcq", q="In what order must the dp[l][r] cells be filled?",
             options=["Row by row", "By increasing range length", "Right to left", "Any order"],
             answer=1, explain="A range reads strictly shorter ranges inside it."),
        dict(kind="fill", q="Fill in the gain for popping k last.",
             code="gain = dp[left][___] + vals[left] * vals[k] * vals[___] + dp[k][right]",
             blanks=["k", "right"], explain="Left part, k's pop between the walls, right part."),
    ],
    "dp2-wildcard-pattern": [
        dict(kind="mcq", q="p's last token is `a*`. Which option means 'use it zero times'?",
             options=["dp[i - 1][j - 1]", "dp[i][j - 2]", "dp[i - 1][j]", "dp[i][j - 1]"],
             answer=1, explain="Drop both characters 'a' and '*' from the pattern."),
        dict(kind="mcq", q="Same token, and s's last letter is 'a'. Which option lets the star eat it?",
             options=["dp[i][j - 2]", "dp[i - 1][j]: step back in s, stay on the token", "dp[i - 1][j - 2]", "dp[i][j - 1]"],
             answer=1, explain="Staying on the same token lets the star eat more letters later."),
        dict(kind="fill", q="Fill in the star case.",
             code="dp[i][j] = dp[i][j - ___]\nif p[j - 2] == \".\" or p[j - 2] == s[i - 1]:\n    dp[i][j] = dp[i][j] or dp[i - ___][j]",
             blanks=["2", "1"], explain="Zero copies, or one more copy eating s's last letter."),
    ],
}


for _p in PROBLEMS:
    _p["learn"] = _LEARN[_p["id"]]
    if _p["id"] in _GUIDED_EXTRA:
        _p["guided"] = _GUIDED_EXTRA[_p["id"]]
