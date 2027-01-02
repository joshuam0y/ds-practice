"""Patterns: Math & Geometry."""
from lc_helpers import frame, array, grid, text, ints

# ---------- Visualizer traces ----------

SPIRAL_CODE = """def spiral(matrix):
    out = []
    top, bottom = 0, len(matrix) - 1
    left, right = 0, len(matrix[0]) - 1
    while top <= bottom and left <= right:
        for c in range(left, right + 1):          # top row, left to right
            out.append(matrix[top][c])
        top += 1
        for r in range(top, bottom + 1):          # right column, downward
            out.append(matrix[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1):  # bottom row, right to left
                out.append(matrix[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1):  # left column, upward
                out.append(matrix[r][left])
            left += 1
    return out"""


def trace_spiral():
    m = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]
    out, seen = [], []
    top, bottom, left, right = 0, len(m) - 1, 0, len(m[0]) - 1

    def v():
        return {"top": top, "bottom": bottom, "left": left, "right": right, "out": len(out)}

    frames = [frame("Four walls mark the part of the grid we haven't read yet: top row 0, bottom row 2, left column 0, right column 3.",
                    grid(m, "matrix"), text(out, "out"), line=4, vars=v())]

    def side(cells, msg, line):
        for r, c in cells:
            out.append(m[r][c])
            seen.append([r, c])
        frames.append(frame(msg, grid(m, "matrix", highlight=seen, current=seen[-1] if seen else None), text(out, "out"),
                            line=line, vars=v()))

    while top <= bottom and left <= right:
        cells = [(top, c) for c in range(left, right + 1)]
        top += 1
        side(cells, f"Read the top row left to right, then move the top wall down to row {top}.", 8)
        cells = [(r, right) for r in range(top, bottom + 1)]
        right -= 1
        side(cells, f"Read the right column downward, then move the right wall left to column {right}.", 11)
        if top <= bottom:
            cells = [(bottom, c) for c in range(right, left - 1, -1)]
            bottom -= 1
            side(cells, f"Rows remain (top <= bottom), so read the bottom row right to left. Bottom wall moves up to row {bottom}.", 15)
        else:
            frames.append(frame("top > bottom: no rows left, so skip the bottom row.", grid(m, "matrix", highlight=seen),
                                text(out, "out"), line=12, vars=v()))
        if left <= right:
            cells = [(r, left) for r in range(bottom, top - 1, -1)]
            left += 1
            side(cells, f"Columns remain (left <= right), so read the left column upward. Left wall moves right to column {left}.", 19)
        else:
            frames.append(frame("left > right: no columns left, so skip the left column.", grid(m, "matrix", highlight=seen),
                                text(out, "out"), line=16, vars=v()))
    frames.append(frame("The walls crossed, so every cell was read exactly once. Return out.", grid(m, "matrix", highlight=seen),
                        text(out, "return"), line=20, vars=v()))
    return frames


ROTATE_CODE = """def rotate(matrix):
    n = len(matrix)
    for r in range(n):
        for c in range(r + 1, n):     # only above the diagonal
            matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]
    for row in matrix:
        row.reverse()                 # flip each row left-right"""


def trace_rotate():
    m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    n = len(m)
    frames = [frame("Rotate 90 degrees clockwise in place. Plan: transpose (swap across the main diagonal), then reverse every row.",
                    grid(m, "matrix", highlight=[[i, i] for i in range(n)]), line=2, vars={"r": "-", "c": "-"})]
    for r in range(n):
        for c in range(r + 1, n):
            a, b = m[r][c], m[c][r]
            m[r][c], m[c][r] = m[c][r], m[r][c]
            frames.append(frame(f"Transpose: swap matrix[{r}][{c}] = {a} with matrix[{c}][{r}] = {b}. Starting c at r + 1 means each pair is swapped once.",
                                grid(m, "matrix", highlight=[[r, c], [c, r]]), line=5, vars={"r": r, "c": c}))
    frames.append(frame("Transpose done: row i now holds what was column i.", grid(m, "matrix"), line=6, vars={"r": "-", "c": "-"}))
    for i in range(n):
        m[i].reverse()
        frames.append(frame(f"Reverse row {i}. It becomes {m[i]}.", grid(m, "matrix", highlight=[[i, c] for c in range(n)]),
                            line=7, vars={"r": i, "c": "-"}))
    frames.append(frame("Done. The old left column 1, 4, 7 is now the top row read right to left: 7, 4, 1. That's a clockwise turn.",
                        grid(m, "matrix"), line=7, vars={"r": "-", "c": "-"}))
    return frames


LESSON = dict(
    title="Math & Geometry",
    summary="A grab bag of small, reusable tricks: walking a matrix by boundaries or layers, peeling digits with % and //, spotting cycles, halving exponents, and describing lines with reduced fractions.",
    signals=[
        "A 2-D grid that must be read or changed in a special order (spiral, rotate, layer by layer).",
        "\"In place\" on a matrix: you need a way to remember old values while writing new ones.",
        "A number treated as a list of digits (reverse it, add one, multiply long numbers by hand).",
        "Repeat an operation and ask whether it ends or loops forever (a repeated value means a cycle).",
        "Huge exponents or factorials: you can't compute the full value, so find a shortcut (halving, counting factors).",
        "Points in the plane: lines, slopes, squares. Avoid floats by using integer pairs reduced with gcd.",
    ],
    idea="""Unlike sliding window or binary search, this topic isn't one pattern. It's a toolbox. The good news: each tool is small, and interviewers reuse them a lot.

**Matrix walking.** Keep four walls `top, bottom, left, right` for the part not processed yet. Read one side, move that wall inward, repeat until the walls cross. That gives spiral order.

**Matrix rotation.** A 90 degree clockwise turn equals **transpose** (swap `m[r][c]` with `m[c][r]`) followed by **reversing each row**. Both steps are in place.

**In-place with extra state.** When the new value of a cell depends on old neighbors (game of life), you can't overwrite cells as you go. Either use a copy, or stash the new value in spare bits of the same number (`cell |= new << 1`, later `cell >>= 1`).

**Digits.** `x % 10` is the last digit, `x // 10` drops it. Build a reversed number with `rev = rev * 10 + digit`. Adding or multiplying digit lists works exactly like grade-school math with a `carry`.

**Cycles.** If a process on numbers must either reach a target or repeat, store values you've seen in a set. A repeat means a loop.

**Fast power.** `x^n = (x^2)^(n/2)` when n is even. Halving n each step needs only O(log n) multiplications instead of n.

**Counting instead of computing.** Trailing zeros of n! come from factors of 10 = 2 x 5. Twos are plentiful, so count fives: `n//5 + n//25 + n//125 + ...`.

**Geometry with integers.** A slope `dy/dx` as a float can round badly. Use the pair `(dy // g, dx // g)` where `g = gcd(dy, dx)`, with a fixed sign, as a dict key.""",
    template="""def spiral(matrix):
    out = []                                   # cells in spiral order
    top, bottom = 0, len(matrix) - 1           # rows still unread
    left, right = 0, len(matrix[0]) - 1        # columns still unread
    while top <= bottom and left <= right:     # stop when walls cross
        for c in range(left, right + 1):       # top row, left to right
            out.append(matrix[top][c])
        top += 1                               # top row is done
        for r in range(top, bottom + 1):       # right column, downward
            out.append(matrix[r][right])
        right -= 1                             # right column is done
        if top <= bottom:                      # a row may be left
            for c in range(right, left - 1, -1):
                out.append(matrix[bottom][c])  # bottom row, right to left
            bottom -= 1
        if left <= right:                      # a column may be left
            for r in range(bottom, top - 1, -1):
                out.append(matrix[r][left])    # left column, upward
            left += 1
    return out


def digits_reversed(x):
    rev = 0                                    # the reversed number so far
    while x > 0:
        rev = rev * 10 + x % 10                # shift left, append last digit
        x //= 10                               # drop the last digit
    return rev


def fast_pow(x, n):
    if n < 0:                                  # x^-n = (1/x)^n
        x, n = 1 / x, -n
    result = 1.0
    while n:                                   # look at n's bits
        if n & 1:                              # odd: use one copy of x
            result *= x
        x *= x                                 # square the base
        n >>= 1                                # halve the exponent
    return result""",
    example=dict(
        title="Read a 3 by 4 grid in spiral order",
        problem="`matrix = [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]`. Return the values going clockwise from the top left, spiraling inward.",
        walkthrough="""Walls start at top 0, bottom 2, left 0, right 3.

1. Top row, columns 0 to 3: `1 2 3 4`. Top becomes 1.
2. Right column 3, rows 1 to 2: `8 12`. Right becomes 2.
3. top (1) <= bottom (2), so bottom row 2, columns 2 down to 0: `11 10 9`. Bottom becomes 1.
4. left (0) <= right (2), so left column 0, rows 1 up to 1: `5`. Left becomes 1.
5. Loop again: top row 1, columns 1 to 2: `6 7`. Top becomes 2.
6. Right column 2, rows 2 to 1: empty range. Right becomes 1.
7. top (2) > bottom (1): skip the bottom row. left (1) <= right (1) but the upward range from 1 to 2 is empty.
8. Walls crossed. Answer: `[1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]`.

The two `if` checks are what stop a single leftover row or column from being read twice.""",
        visual=0,
    ),
    visuals=[
        dict(title="Spiral order with four walls", code=SPIRAL_CODE, trace=trace_spiral),
        dict(title="Rotate 90 degrees: transpose, then reverse rows", code=ROTATE_CODE, trace=trace_rotate),
    ],
    complexity="""- Matrix walks touch each cell a constant number of times: **O(rows x cols)** time. In place means **O(1)** extra space.
- Digit loops run once per digit: **O(log10 x)** (a number with d digits has about log10 of it).
- Fast power halves n each step: **O(log n)** multiplications.
- Counting fives in n!: one division per power of 5, **O(log5 n)**.
- Max points on a line: for each point, look at every other point, **O(n^2)** with a dict of slopes.""",
    interview="""For matrix problems, say the plan before coding: "I'll keep four boundaries and shrink them after each side" or "Rotating is transpose plus reversing rows, both in place." Then trace a 2 by 2 or 3 by 3 example on paper, because off-by-one errors live here.

For number problems, name the trick: "I'll peel digits with mod 10 and integer division," "a repeated value means a cycle, so I'll keep a set," "I'll halve the exponent each step so it's O(log n)."

Always mention edge cases out loud: a single row or column, negative numbers, zero, and (in Python) that ints never overflow, so a 32-bit limit has to be checked by hand.""",
    mistakes=[
        "Spiral: forgetting the `if top <= bottom` / `if left <= right` checks, which reads a leftover row or column twice.",
        "Rotate: transposing with `c` starting at 0 instead of `r + 1`, which swaps every pair twice and undoes itself.",
        "Set zeroes / game of life: changing cells while you are still reading old values from them. Record first, then change.",
        "Using `/` instead of `//` for digits. In Python 3, `/` always gives a float.",
        "Fast power: forgetting negative exponents (`x^-n = 1 / x^n`).",
        "Slopes as floats: `1/3` and `2/6` can differ in the last bit, and vertical lines divide by zero. Use reduced integer pairs.",
    ],
    quiz=[
        dict(q="Which two steps rotate a square matrix 90 degrees clockwise in place?",
             options=["Reverse each row, then reverse each column", "Transpose, then reverse each row", "Transpose twice", "Reverse the list of rows only"],
             answer=1, explain="Transpose turns rows into columns; reversing each row then mirrors left-right, which together is a clockwise quarter turn."),
        dict(q="What is `9573 % 10` and `9573 // 10`?",
             options=["3 and 957", "957 and 3", "3 and 957.3", "9 and 573"],
             answer=0, explain="% 10 gives the last digit, // 10 drops it (integer division)."),
        dict(q="How many trailing zeros does 30! have?",
             options=["6", "7", "3", "10"],
             answer=1, explain="30 // 5 = 6 multiples of 5, plus 30 // 25 = 1 extra five from 25. Total 7 fives, and plenty of twos to pair with them."),
        dict(q="Why does fast power run in O(log n)?",
             options=["It uses a hash map", "It halves the exponent every step", "It skips odd exponents", "Python's floats are fast"],
             answer=1, explain="n becomes n // 2 each loop, so the loop runs about log2(n) times."),
    ],
    order=["mg-mirror-number", "mg-digit-plus-one", "mg-happy-chain", "mg-factorial-zeros", "mg-fast-power", "mg-string-multiply",
           "mg-rotate-grid", "mg-spiral-read", "mg-zero-cross", "mg-life-step", "mg-square-counter", "mg-most-collinear"],
)


# ---------- Test generators ----------

def _rand_matrix(r, rows, cols, lo=-9, hi=9):
    return [ints(r, cols, lo, hi) for _ in range(rows)]


def _gen_square(r):
    n = r.randint(1, 6)
    return [_rand_matrix(r, n, n)]


def _gen_rect(r):
    return [_rand_matrix(r, r.randint(1, 6), r.randint(1, 6))]


def _gen_zeroes(r):
    rows, cols = r.randint(1, 6), r.randint(1, 6)
    return [[[0 if r.random() < 0.15 else r.randint(-9, 9) for _ in range(cols)] for _ in range(rows)]]


def _gen_life(r):
    rows, cols = r.randint(1, 7), r.randint(1, 7)
    return [[[r.randint(0, 1) for _ in range(cols)] for _ in range(rows)]]


def _gen_plus_one(r):
    n = r.randint(1, 10)
    d = [r.randint(0, 9) for _ in range(n)]
    if r.random() < 0.4:
        k = r.randint(0, n)
        d = d[: n - k] + [9] * k
    if d[0] == 0:
        d[0] = r.randint(1, 9)
    return [d]


def _gen_power(r):
    x = round(r.uniform(-3, 3), 2)
    if x == 0:
        x = 1.5
    return [x, r.randint(-12, 12)]


def _gen_mult(r):
    def num():
        if r.random() < 0.1:
            return "0"
        n = r.randint(1, 25)
        return str(r.randint(1, 9)) + "".join(str(r.randint(0, 9)) for _ in range(n - 1))
    return [num(), num()]


def _gen_points(r):
    pts = set()
    n = r.randint(1, 12)
    while len(pts) < n:
        if r.random() < 0.5 and pts:
            # put some points on a common line
            x = r.randint(-5, 5)
            pts.add((x, 2 * x - 1))
        else:
            pts.add((r.randint(-6, 6), r.randint(-6, 6)))
    return [[list(p) for p in pts]]


def _gen_squares(r):
    ops, args = ["SquareCounter"], [[]]
    for _ in range(r.randint(4, 25)):
        p = [r.randint(0, 4), r.randint(0, 4)]
        if r.random() < 0.65:
            ops.append("add")
        else:
            ops.append("count")
        args.append([p])
    return [ops, args]


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="mg-mirror-number",
        title="Mirror Number Check",
        difficulty="Easy",
        tags=["Math"],
        statement="""Return `True` if the integer `x` reads the same from left to right as from right to left, and `False` otherwise.

Try to solve it **without converting `x` to a string**.""",
        fn="is_mirror",
        params=[("x", "int")],
        ret="bool",
        examples=[
            dict(args=[2442], explain="Reversed, 2442 is still 2442."),
            dict(args=[-55], explain="Reading backward gives 55-, which is not a number, so negatives are never mirrors."),
            dict(args=[30], explain="Reversed it would be 03, which is not 30."),
        ],
        constraints=["-2^31 <= x <= 2^31 - 1"],
        hints=[
            "Negative numbers can't be mirrors because of the minus sign.",
            "`x % 10` gives the last digit and `x // 10` removes it. Use them to build the reversed number.",
            "Compare the reversed number with the original (keep a copy, since the loop destroys x).",
        ],
        solution="""class Solution:
    def is_mirror(self, x: int) -> bool:
        if x < 0:
            return False
        original = x
        rev = 0
        while x > 0:
            rev = rev * 10 + x % 10
            x //= 10
        return rev == original
""",
        walkthrough=[
            ["if x < 0: return False", "The '-' only appears on the left, so a negative number never reads the same backward."],
            ["original = x", "Save the value. The loop below chops digits off x until it is 0."],
            ["rev = 0", "The reversed number, built one digit at a time."],
            ["while x > 0:", "Repeat while there are digits left. For x = 0 the loop doesn't run and rev stays 0, which is correct."],
            ["rev = rev * 10 + x % 10", "`rev * 10` shifts the digits left to make room, then `x % 10` (the last digit of x) goes in the ones place. For x = 123: rev goes 3, 32, 321."],
            ["x //= 10", "Drop the last digit. `//` is integer division, so 123 // 10 is 12, not 12.3."],
            ["return rev == original", "A mirror number equals its own reversal. Trailing zeros fail naturally: 30 reversed is 3."],
        ],
        approach="""Negatives are never mirrors. Otherwise reverse the number arithmetically: repeatedly take the last digit with `% 10`, append it to `rev` with `rev * 10 + digit`, and drop it with `// 10`. Compare `rev` with the original.

(Converting to a string and checking `s == s[::-1]` also works and is fine in real code, but interviewers often ask for the arithmetic version.)""",
        complexity=["O(d), d = number of digits", "O(1)"],
        tests=[
            dict(args=[0], note="zero is a mirror"),
            dict(args=[7], note="single digit"),
            dict(args=[-7], note="negative single digit"),
            dict(args=[10], note="trailing zero"),
            dict(args=[11], note="two equal digits"),
            dict(args=[12321], note="odd length mirror"),
            dict(args=[123321], note="even length mirror"),
            dict(args=[1000021], note="almost a mirror"),
            dict(args=[2147447412], note="large 10 digit mirror"),
            dict(args=[2147483647], note="largest 32-bit value"),
        ],
        gen=lambda r: [r.choice([lambda: r.randint(-1000, 10**9), lambda: int((lambda s: s + s[::-1][r.randint(0, 1):])(str(r.randint(1, 99999))))])()],
        brute="""class Solution:
    def is_mirror(self, x):
        return str(x) == str(x)[::-1]
""",
        guided=[
            dict(kind="mcq", q="What do `x % 10` and `x // 10` give for x = 482?",
                 options=["2 and 48", "48 and 2", "2 and 48.2", "4 and 82"],
                 answer=0, explain="% 10 is the remainder after dividing by 10, which is the last digit. // 10 is whole-number division, which drops the last digit."),
            dict(kind="mcq", q="rev = 32 and the next digit is 1. What is the new rev?",
                 options=["33", "132", "321", "3201"],
                 answer=2, explain="rev * 10 + digit = 320 + 1 = 321. Multiplying by 10 shifts every digit one place left."),
            dict(kind="fill", q="Fill in the loop that builds the reversed number.",
                 code="while x > 0:\n    rev = rev * 10 + x ___ 10\n    x ___ 10",
                 blanks=["%", "//="], explain="Take the last digit with %, then drop it with //=."),
        ],
        mistake_hints={"wrong": "Did you handle negatives (always False) and keep a copy of x before the loop changes it?",
                       "TLE": "Use x //= 10, not x /= 10. With / the value becomes a float and never reaches exactly 0 quickly."},
    ),
    dict(
        id="mg-digit-plus-one",
        title="Add One to a Digit List",
        difficulty="Easy",
        tags=["Math", "Array"],
        statement="""A non-negative integer is stored as a list `digits`, most significant digit first (so 407 is `[4, 0, 7]`). There are no leading zeros except for the number 0 itself.

Return the digit list of that number **plus one**.""",
        fn="plus_one",
        params=[("digits", "List[int]")],
        ret="List[int]",
        examples=[
            dict(args=[[4, 0, 7]], explain="407 + 1 = 408."),
            dict(args=[[2, 9, 9]], explain="299 + 1 = 300: the two 9s roll over to 0 and the 2 becomes 3."),
            dict(args=[[9, 9]], explain="99 + 1 = 100, which needs one more digit."),
        ],
        constraints=["1 <= len(digits) <= 100", "0 <= digits[i] <= 9", "No leading zeros unless the number is 0."],
        hints=[
            "Do it the way you would on paper: start at the last digit.",
            "A digit below 9 just goes up by one and you're done. A 9 becomes 0 and the 1 carries left.",
            "If every digit was 9, you need a new 1 in front.",
        ],
        solution="""class Solution:
    def plus_one(self, digits: List[int]) -> List[int]:
        for i in range(len(digits) - 1, -1, -1):
            if digits[i] < 9:
                digits[i] += 1
                return digits
            digits[i] = 0
        return [1] + digits
""",
        walkthrough=[
            ["for i in range(len(digits) - 1, -1, -1):", "Walk from the last digit to the first. range(start, stop, step) with step -1 counts down; stop is -1 so index 0 is included."],
            ["if digits[i] < 9:", "Is there room in this digit?"],
            ["digits[i] += 1", "Add the 1 (either the original +1 or a carry)."],
            ["return digits", "No carry left, so every digit to the left stays the same. Stop early."],
            ["digits[i] = 0", "It was 9: 9 + 1 = 10, so write 0 and carry 1 to the next digit left (the loop continues)."],
            ["return [1] + digits", "We only get here if every digit was 9 (now all 0), like 999 -> 000. The carry needs a new leading 1: 1000."],
        ],
        approach="""Grade-school addition from the right. Turn trailing 9s into 0s while carrying; the first digit under 9 absorbs the carry and you return. If the carry falls off the left end, put a 1 in front.""",
        complexity=["O(n)", "O(1) extra, or O(n) when a new digit is added"],
        tests=[
            dict(args=[[0]], note="zero"),
            dict(args=[[9]], note="single nine"),
            dict(args=[[8]], note="single digit under nine"),
            dict(args=[[1, 0]], note="ends in zero"),
            dict(args=[[1, 9]], note="one carry"),
            dict(args=[[9, 9, 9, 9]], note="all nines grow by one digit"),
            dict(args=[[9, 0, 9]], note="nine at the front is untouched"),
            dict(args=[[1, 2, 3, 4, 5, 6, 7, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9]], note="long number, bigger than 64 bits"),
        ],
        gen=_gen_plus_one,
        brute="""class Solution:
    def plus_one(self, digits):
        return [int(c) for c in str(int(''.join(map(str, digits))) + 1)]
""",
        guided=[
            dict(kind="mcq", q="The last digit is 6. What happens?",
                 options=["It becomes 7 and we're done", "It becomes 0 and we carry", "We add a new digit in front", "We reverse the list"],
                 answer=0, explain="No carry, so nothing else changes. Return right away."),
            dict(kind="mcq", q="The digits are [9, 9, 9]. After the loop they are [0, 0, 0]. What should we return?",
                 options=["[0, 0, 0]", "[1, 0, 0]", "[1, 0, 0, 0]", "[1]"],
                 answer=2, explain="999 + 1 = 1000. The carry fell off the left, so prepend a 1."),
            dict(kind="fill", q="Fill in the loop body.",
                 code="for i in range(len(digits) - 1, -1, -1):\n    if digits[i] < ___:\n        digits[i] += 1\n        return digits\n    digits[i] = ___",
                 blanks=["9", "0"], explain="Below 9 absorbs the +1. A 9 rolls over to 0 and the carry continues left."),
        ],
        mistake_hints={"wrong": "Check the all-nines case: [9, 9] must become [1, 0, 0]. And return as soon as a digit absorbs the carry.",
                       "IndexError": "Count down with range(len(digits) - 1, -1, -1)."},
    ),
    dict(
        id="mg-happy-chain",
        title="Digit-Square Chain Reaches One",
        difficulty="Easy",
        tags=["Math", "Hash Set", "Cycle Detection"],
        statement="""Start with a positive integer `n`. Repeatedly replace it with the **sum of the squares of its digits** (for 23 that's 2^2 + 3^2 = 13).

If the chain eventually hits 1, return `True`. If it loops forever without hitting 1, return `False`.""",
        fn="reaches_one",
        params=[("n", "int")],
        ret="bool",
        examples=[
            dict(args=[23], explain="23 -> 4 + 9 = 13 -> 1 + 9 = 10 -> 1 + 0 = 1."),
            dict(args=[4], explain="4 -> 16 -> 37 -> 58 -> 89 -> 145 -> 42 -> 20 -> 4, a loop that never contains 1."),
        ],
        constraints=["1 <= n <= 2^31 - 1"],
        hints=[
            "The values get small fast (a 10 digit number goes to at most 810). So the chain must eventually repeat a value or hit 1.",
            "How do you notice that you've seen a value before?",
            "Keep a set of values seen. Stop when you hit 1 (True) or a value already in the set (False).",
        ],
        solution="""class Solution:
    def reaches_one(self, n: int) -> bool:
        seen = set()
        while n != 1 and n not in seen:
            seen.add(n)
            total = 0
            while n > 0:
                digit = n % 10
                total += digit * digit
                n //= 10
            n = total
        return n == 1
""",
        walkthrough=[
            ["seen = set()", "Every value we've visited. A set gives O(1) membership checks."],
            ["while n != 1 and n not in seen:", "Keep going until we either win (n is 1) or notice a repeat (a loop)."],
            ["seen.add(n)", "Remember the current value before moving on."],
            ["total = 0", "Sum of squared digits of n."],
            ["while n > 0:", "Peel digits off n one at a time."],
            ["digit = n % 10", "The last digit."],
            ["total += digit * digit", "Add its square."],
            ["n //= 10", "Drop that digit."],
            ["n = total", "The next value in the chain."],
            ["return n == 1", "The loop stopped either at 1 (happy) or at a repeat (stuck in a cycle)."],
        ],
        approach="""Follow the chain, storing each value in a set. The chain can't grow forever (big numbers shrink quickly), so it either reaches 1 or repeats. A repeat means a cycle without 1.

Bonus: you can avoid the set with Floyd's slow/fast pointers, the same trick as cycle detection in a linked list.""",
        complexity=["O(log n) per step, few steps", "O(number of distinct values seen)"],
        tests=[
            dict(args=[1], note="already one"),
            dict(args=[2], note="small unhappy number"),
            dict(args=[7], note="single digit that is happy"),
            dict(args=[10], note="trailing zero, one step to 1"),
            dict(args=[100000], note="power of ten"),
            dict(args=[89], note="starts inside the cycle"),
            dict(args=[2147483646], note="large input"),
            dict(args=[1111111], note="happy after a few steps"),
            dict(args=[3], note="small unhappy number 3"),
        ],
        gen=lambda r: [r.randint(1, 10**r.randint(1, 9))],
        brute="""class Solution:
    def reaches_one(self, n):
        for _ in range(1000):
            if n == 1:
                return True
            n = sum(int(c) ** 2 for c in str(n))
        return False
""",
        guided=[
            dict(kind="mcq", q="Why can't the chain grow forever?",
                 options=["Squares are always small", "A number with d digits maps to at most 81 * d, which is much smaller for big numbers",
                          "Python limits integer size", "It always reaches 1"],
                 answer=1, explain="Each digit contributes at most 9^2 = 81. A 10 digit number maps to at most 810. So values fall into a small range and must repeat or reach 1."),
            dict(kind="mcq", q="You compute the next value and it's one you already saw. What does that mean?",
                 options=["The answer is True", "The chain is in a loop that doesn't include 1 (or you'd have stopped at 1)", "Compute one more step", "Nothing"],
                 answer=1, explain="Same value means same future: the chain repeats forever. Since you stop as soon as you hit 1, a repeat means 1 is not in the loop."),
            dict(kind="fill", q="Fill in the digit loop.",
                 code="while n > 0:\n    digit = n ___ 10\n    total += digit * digit\n    n ___ 10",
                 blanks=["%", "//="], explain="Take the last digit with %, square and add it, then drop it with //=."),
        ],
        mistake_hints={"TLE": "Without a set of seen values (or slow/fast pointers), an unhappy number loops forever.",
                       "wrong": "Make sure you add n to `seen` before computing the next value, and return whether n ended at 1."},
    ),
    dict(
        id="mg-factorial-zeros",
        title="Zeros at the End of a Factorial",
        difficulty="Medium",
        tags=["Math"],
        statement="""`n!` (n factorial) is `1 x 2 x 3 x ... x n`, and `0! = 1`.

Return how many **zeros the decimal number n! ends with**. Aim for a solution that never computes n! itself.""",
        fn="factorial_zeros",
        params=[("n", "int")],
        ret="int",
        examples=[
            dict(args=[7], explain="7! = 5040, which ends with one zero."),
            dict(args=[26], explain="26 // 5 = 5 and 26 // 25 = 1, so 6 trailing zeros."),
            dict(args=[3], explain="3! = 6, no zeros."),
        ],
        constraints=["0 <= n <= 10^4"],
        hints=[
            "Each trailing zero comes from a factor of 10, and 10 = 2 x 5.",
            "There are far more factors of 2 than 5 in n!, so count the fives.",
            "Multiples of 5 give one five each, multiples of 25 give an extra one, multiples of 125 another, and so on.",
        ],
        solution="""class Solution:
    def factorial_zeros(self, n: int) -> int:
        count = 0
        power = 5
        while power <= n:
            count += n // power
            power *= 5
        return count
""",
        walkthrough=[
            ["count = 0", "Total factors of 5 in n!."],
            ["power = 5", "We look at multiples of 5, then 25, then 125, ..."],
            ["while power <= n:", "Once the power of 5 is bigger than n, no number from 1 to n is a multiple of it."],
            ["count += n // power", "How many numbers in 1..n are multiples of this power. Each contributes one more five (25 was counted once as a multiple of 5, and once more here)."],
            ["power *= 5", "Next power: 5, 25, 125, ..."],
            ["return count", "Each five pairs with one of the many twos to make a 10, so this is the number of trailing zeros."],
        ],
        approach="""Trailing zeros = number of times 10 divides n! = number of (2, 5) pairs. Twos are plentiful, so count fives: `n//5 + n//25 + n//125 + ...`. No big multiplication needed.""",
        complexity=["O(log n)", "O(1)"],
        tests=[
            dict(args=[0], note="0! = 1, no zeros"),
            dict(args=[1], note="smallest positive"),
            dict(args=[4], note="just below the first five"),
            dict(args=[5], note="exactly one five"),
            dict(args=[24], note="just below 25"),
            dict(args=[25], note="25 adds two fives"),
            dict(args=[125], note="125 adds three fives"),
            dict(args=[624], note="just below 625"),
            dict(args=[10000], note="upper limit"),
        ],
        gen=lambda r: [r.randint(0, 2000)],
        brute="""class Solution:
    def factorial_zeros(self, n):
        import math
        f, c = math.factorial(n), 0
        while f % 10 == 0:
            f //= 10
            c += 1
        return c
""",
        mistake_hints={"TLE": "Don't compute n! and count zeros. Count factors of 5 with repeated division.",
                       "wrong": "Remember the extra fives from 25, 125, 625: loop over powers of 5, not just n // 5."},
    ),
    dict(
        id="mg-fast-power",
        title="Raise to a Power Quickly",
        difficulty="Medium",
        tags=["Math", "Recursion", "Bit Manipulation"],
        statement="""Return `x` raised to the integer power `n` as a float, without using `**`, `pow`, or `math.pow`.

`n` may be negative (then the answer is `1 / x^(-n)`) and may be very large, so multiplying `x` by itself `n` times is too slow. Answers within 1e-5 of the true value are accepted.""",
        fn="power",
        params=[("x", "float"), ("n", "int")],
        ret="float",
        compare="float",
        examples=[
            dict(args=[3.0, 4], explain="3 x 3 x 3 x 3 = 81."),
            dict(args=[2.0, -3], explain="2^-3 = 1 / 8 = 0.125."),
            dict(args=[1.5, 0], explain="Anything to the power 0 is 1."),
        ],
        constraints=["-100.0 < x < 100.0", "-2^31 <= n <= 2^31 - 1", "x is not 0 when n is negative.", "The answer is between -10^4 and 10^4."],
        hints=[
            "x^10 = (x^5)^2. Halving the exponent and squaring saves a lot of work.",
            "If n is odd, x^n = x * x^(n - 1). If n is even, x^n = (x^2)^(n / 2).",
            "Loop: while n > 0, if n is odd multiply the result by x; then square x and halve n. Handle negative n first by flipping x to 1 / x.",
        ],
        solution="""class Solution:
    def power(self, x: float, n: int) -> float:
        if n < 0:
            x = 1 / x
            n = -n
        result = 1.0
        while n > 0:
            if n % 2 == 1:
                result *= x
            x *= x
            n //= 2
        return result
""",
        walkthrough=[
            ["if n < 0:", "Negative exponent."],
            ["x = 1 / x; n = -n", "x^-n is (1/x)^n, so flip the base and make the exponent positive. Python ints don't overflow, so -n is safe even for -2^31."],
            ["result = 1.0", "The product so far. x^0 = 1."],
            ["while n > 0:", "Each loop handles one binary digit of n."],
            ["if n % 2 == 1: result *= x", "n is odd: set one copy of the current x aside into the result, so the remaining exponent is even."],
            ["x *= x", "Square the base: x becomes x^2, x^4, x^8, ..."],
            ["n //= 2", "Halve the exponent to match. (x^2)^(n // 2) is what remains."],
            ["return result", "After about log2(n) loops, n is 0 and result holds x^n."],
        ],
        approach="""Exponentiation by squaring. Write n in binary; x^n is the product of x^(2^k) for each 1 bit. The loop squares x each step and multiplies it into the result whenever the current lowest bit of n is 1. For negative n, use 1/x and -n.""",
        complexity=["O(log n)", "O(1)"],
        tests=[
            dict(args=[2.0, 0], note="exponent zero"),
            dict(args=[0.0, 5], note="zero base"),
            dict(args=[1.0, 2147483647], note="huge exponent with base one"),
            dict(args=[-1.0, 2147483647], note="negative one, odd huge exponent"),
            dict(args=[-1.0, -2147483648], note="most negative exponent"),
            dict(args=[-2.0, 3], note="negative base, odd exponent"),
            dict(args=[-2.0, 4], note="negative base, even exponent"),
            dict(args=[0.5, -4], note="fraction with negative exponent"),
            dict(args=[1.0001, 50000], note="many squarings"),
            dict(args=[10.0, -4], note="small result"),
        ],
        gen=_gen_power,
        brute="""class Solution:
    def power(self, x, n):
        if abs(n) > 100000:
            return x ** n
        r = 1.0
        for _ in range(abs(n)):
            r *= x
        return r if n >= 0 else 1 / r
""",
        mistake_hints={"TLE": "A loop that multiplies n times is O(n). Halve n each step (exponentiation by squaring).",
                       "wrong": "Handle negative n by using 1 / x and -n. And multiply into result only when n is odd."},
    ),
    dict(
        id="mg-string-multiply",
        title="Multiply Numbers Written as Strings",
        difficulty="Medium",
        tags=["Math", "String", "Simulation"],
        statement="""Two non-negative integers are given as decimal strings `a` and `b`. Return their product, also as a decimal string with no leading zeros (the product 0 is `"0"`).

Do **not** convert the whole strings to `int` (pretend the numbers are too long for any built-in type). Converting a single character to a digit is fine.""",
        fn="multiply_strings",
        params=[("a", "str"), ("b", "str")],
        ret="str",
        examples=[
            dict(args=["12", "34"], explain="12 x 34 = 408."),
            dict(args=["999", "0"], explain="Anything times 0 is \"0\"."),
            dict(args=["25", "25"], explain="625."),
        ],
        constraints=["1 <= len(a), len(b) <= 200", "Digits only, no leading zeros unless the number is 0."],
        hints=[
            "Do grade-school multiplication: every digit of a times every digit of b.",
            "The product of a[i] and b[j] lands in position i + j + 1 of a result array of length len(a) + len(b).",
            "Add each product into that slot, then push the carry into slot i + j. Finally strip leading zeros.",
        ],
        solution="""class Solution:
    def multiply_strings(self, a: str, b: str) -> str:
        res = [0] * (len(a) + len(b))
        for i in range(len(a) - 1, -1, -1):
            for j in range(len(b) - 1, -1, -1):
                prod = int(a[i]) * int(b[j])
                total = res[i + j + 1] + prod
                res[i + j + 1] = total % 10
                res[i + j] += total // 10
        out = ''.join(map(str, res)).lstrip('0')
        return out or '0'
""",
        walkthrough=[
            ["res = [0] * (len(a) + len(b))", "A product of an m digit and an n digit number has at most m + n digits. res[k] is one digit slot, most significant first."],
            ["for i in range(len(a) - 1, -1, -1):", "Digits of a from right to left (ones place first)."],
            ["for j in range(len(b) - 1, -1, -1):", "Each digit of b, right to left."],
            ["prod = int(a[i]) * int(b[j])", "One digit times one digit, at most 81. int() on a single character is allowed."],
            ["total = res[i + j + 1] + prod", "Positions add: digit i of a and digit j of b land in slot i + j + 1. Add what's already there."],
            ["res[i + j + 1] = total % 10", "Keep the ones digit in this slot."],
            ["res[i + j] += total // 10", "Carry the tens into the slot to the left. It will be normalized when that slot is processed later (or it's already a single digit at the end)."],
            ["out = ''.join(map(str, res)).lstrip('0')", "Turn digits into a string and remove leading zeros (res often starts with a 0)."],
            ["return out or '0'", "If everything was stripped, the product was 0."],
        ],
        approach="""Simulate long multiplication with an array of `len(a) + len(b)` digit slots. For digits `a[i]` and `b[j]` (both counted from the left), the product goes into slot `i + j + 1` and its carry into slot `i + j`. Processing right to left keeps every slot a single digit at the end. Strip leading zeros.""",
        complexity=["O(m x n)", "O(m + n)"],
        tests=[
            dict(args=["0", "0"], note="both zero"),
            dict(args=["0", "123"], note="zero first"),
            dict(args=["1", "1"], note="one times one"),
            dict(args=["9", "9"], note="single digits with a carry"),
            dict(args=["99", "99"], note="carries chain"),
            dict(args=["100", "1000"], note="trailing zeros"),
            dict(args=["123456789", "987654321"], note="bigger than 64 bits combined"),
            dict(args=["5", "20"], note="result has fewer digits than the slot array"),
        ],
        gen=_gen_mult,
        brute="""class Solution:
    def multiply_strings(self, a, b):
        return str(int(a) * int(b))
""",
        mistake_hints={"wrong": "The product of a[i] and b[j] goes into slot i + j + 1, with the carry in slot i + j. Strip leading zeros, and return \"0\" if nothing is left.",
                       "IndexError": "Make the result array len(a) + len(b) long."},
    ),
    dict(
        id="mg-rotate-grid",
        title="Turn a Square Image Clockwise",
        difficulty="Medium",
        tags=["Matrix", "Math", "In Place"],
        statement="""`matrix` is an `n x n` grid (a square image). Rotate it **90 degrees clockwise, in place**: change `matrix` itself instead of building a new grid. Return nothing.""",
        fn="rotate",
        params=[("matrix", "List[List[int]]")],
        ret="None",
        inplace=0,
        examples=[
            dict(args=[[[1, 2], [3, 4]]], explain="The left column 1, 3 becomes the top row 3, 1."),
            dict(args=[[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], explain="Becomes [[7, 4, 1], [8, 5, 2], [9, 6, 3]]."),
        ],
        constraints=["1 <= n <= 20", "-1000 <= matrix[r][c] <= 1000"],
        hints=[
            "Where does the cell at row r, column c end up after a clockwise turn? Try a 3 by 3 on paper.",
            "It lands at row c, column n - 1 - r. That's two simpler moves combined.",
            "Transpose (swap matrix[r][c] and matrix[c][r] above the diagonal), then reverse each row.",
        ],
        solution="""class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)
        for r in range(n):
            for c in range(r + 1, n):
                matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]
        for row in matrix:
            row.reverse()
""",
        walkthrough=[
            ["n = len(matrix)", "Side length."],
            ["for r in range(n):", "Every row..."],
            ["for c in range(r + 1, n):", "...but only columns to the right of the diagonal. Starting at r + 1 swaps each pair exactly once; starting at 0 would swap it back."],
            ["matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]", "Python's tuple swap exchanges two cells with no temp variable. After this loop, the matrix is transposed: rows became columns."],
            ["for row in matrix:", "Each row is a list object inside matrix."],
            ["row.reverse()", "Reverse it in place. Transpose sends (r, c) to (c, r); reversing rows sends (c, r) to (c, n - 1 - r), which is exactly the clockwise turn."],
        ],
        approach="""A clockwise turn moves cell `(r, c)` to `(c, n - 1 - r)`. Split that into a transpose `(r, c) -> (c, r)` and a left-right mirror `(c, r) -> (c, n - 1 - r)`. Both are easy to do in place.""",
        complexity=["O(n^2)", "O(1)"],
        tests=[
            dict(args=[[[5]]], note="1 by 1 grid"),
            dict(args=[[[0, 0], [0, 0]]], note="all equal"),
            dict(args=[[[1, -1], [-1, 1]]], note="negatives, symmetric"),
            dict(args=[[[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]]], note="even size 4"),
            dict(args=[[[1, 1, 2], [1, 1, 2], [3, 3, 3]]], note="duplicates"),
            dict(args=[[[1000, -1000, 0], [7, 8, 9], [-5, 4, 3]]], note="boundary values"),
            dict(args=[[[i * 5 + j for j in range(5)] for i in range(5)]], note="odd size 5"),
            dict(args=[[[2, 1], [4, 3]]], note="2 by 2 different order"),
        ],
        gen=_gen_square,
        brute="""class Solution:
    def rotate(self, matrix):
        turned = [list(row) for row in zip(*matrix[::-1])]
        matrix[:] = turned
""",
        mistake_hints={"wrong": "Transpose with c starting at r + 1 (not 0), and reverse rows (not columns) for a clockwise turn. Change matrix itself; returning a new grid doesn't count.",
                       "IndexError": "The matrix is square: both loops go up to n."},
    ),
    dict(
        id="mg-spiral-read",
        title="Read a Grid in a Spiral",
        difficulty="Medium",
        tags=["Matrix", "Simulation"],
        statement="""Given an `m x n` grid `matrix`, return all its values in **spiral order**: start at the top left, go right along the top row, down the right column, left along the bottom row, up the left column, then repeat on the smaller grid inside until every cell is read once.""",
        fn="spiral_order",
        params=[("matrix", "List[List[int]]")],
        ret="List[int]",
        examples=[
            dict(args=[[[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]]], explain="Outer ring 1 2 3 4 8 12 11 10 9 5, then the inside 6 7."),
            dict(args=[[[1, 2], [3, 4], [5, 6]]], explain="1 2, then down 4 6, then left 5, then up 3."),
            dict(args=[[[7, 8, 9]]], explain="A single row is read left to right."),
        ],
        constraints=["1 <= m, n <= 10", "-100 <= matrix[r][c] <= 100"],
        hints=[
            "Keep track of the unread rectangle with four numbers.",
            "top, bottom, left, right. After reading the top row, top moves down by one; after the right column, right moves left; and so on.",
            "Before reading the bottom row and the left column, check that the walls haven't crossed, or a single leftover row/column is read twice.",
        ],
        solution="""class Solution:
    def spiral_order(self, matrix: List[List[int]]) -> List[int]:
        out = []
        top, bottom = 0, len(matrix) - 1
        left, right = 0, len(matrix[0]) - 1
        while top <= bottom and left <= right:
            for c in range(left, right + 1):
                out.append(matrix[top][c])
            top += 1
            for r in range(top, bottom + 1):
                out.append(matrix[r][right])
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    out.append(matrix[bottom][c])
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    out.append(matrix[r][left])
                left += 1
        return out
""",
        walkthrough=[
            ["out = []", "Values in spiral order."],
            ["top, bottom = 0, len(matrix) - 1", "First and last unread rows."],
            ["left, right = 0, len(matrix[0]) - 1", "First and last unread columns."],
            ["while top <= bottom and left <= right:", "There is still an unread rectangle."],
            ["for c in range(left, right + 1): out.append(matrix[top][c])", "Read the top row left to right. `right + 1` because range stops before its end."],
            ["top += 1", "That row is done; the top wall moves down."],
            ["for r in range(top, bottom + 1): out.append(matrix[r][right])", "Read the right column top to bottom."],
            ["right -= 1", "Right wall moves left."],
            ["if top <= bottom:", "Is there still a row? If the grid had one row left, we just read it as the top row."],
            ["for c in range(right, left - 1, -1): out.append(matrix[bottom][c])", "Bottom row, right to left. Step -1 counts down; stop at left - 1 so left is included."],
            ["bottom -= 1", "Bottom wall moves up."],
            ["if left <= right:", "Is there still a column?"],
            ["for r in range(bottom, top - 1, -1): out.append(matrix[r][left])", "Left column, bottom to top."],
            ["left += 1", "Left wall moves right. Next loop handles the inner rectangle."],
            ["return out", "Every cell was appended exactly once."],
        ],
        approach="""Simulate with four walls. Read the top row, right column, bottom row, and left column of the current rectangle, moving each wall inward after reading it. Guard the bottom and left reads with `top <= bottom` and `left <= right` so a single remaining row or column isn't read twice.""",
        complexity=["O(m x n)", "O(1) extra (besides the output)"],
        tests=[
            dict(args=[[[1]]], note="single cell"),
            dict(args=[[[1], [2], [3]]], note="single column"),
            dict(args=[[[1, 2, 3, 4]]], note="single row"),
            dict(args=[[[1, 2], [3, 4]]], note="2 by 2"),
            dict(args=[[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], note="3 by 3 with a center cell"),
            dict(args=[[[1, 2, 3], [4, 5, 6]]], note="wide 2 by 3"),
            dict(args=[[[1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11, 12]]], note="tall 4 by 3, leftover column"),
            dict(args=[[[0, 0], [0, 0], [0, 0], [0, 0]]], note="all zeros, tall"),
        ],
        gen=_gen_rect,
        brute="""class Solution:
    def spiral_order(self, matrix):
        m, n = len(matrix), len(matrix[0])
        seen = [[False] * n for _ in range(m)]
        dirs = [(0, 1), (1, 0), (0, -1), (-1, 0)]
        r = c = d = 0
        out = []
        for _ in range(m * n):
            out.append(matrix[r][c])
            seen[r][c] = True
            nr, nc = r + dirs[d][0], c + dirs[d][1]
            if not (0 <= nr < m and 0 <= nc < n) or seen[nr][nc]:
                d = (d + 1) % 4
                nr, nc = r + dirs[d][0], c + dirs[d][1]
            r, c = nr, nc
        return out
""",
        mistake_hints={"wrong": "Most spiral bugs are a leftover row or column read twice. Check `top <= bottom` before the bottom row and `left <= right` before the left column.",
                       "IndexError": "Look at the range ends: range(left, right + 1) going right, range(right, left - 1, -1) going left."},
    ),
    dict(
        id="mg-zero-cross",
        title="Spread Zeros Across Rows and Columns",
        difficulty="Medium",
        tags=["Matrix", "Hash Set", "In Place"],
        statement="""In the grid `matrix`, every cell that holds 0 "infects" its whole row and whole column: all of them must become 0. Only zeros that were in the **original** grid spread (new zeros don't spread further).

Update `matrix` **in place** and return nothing.""",
        fn="spread_zeros",
        params=[("matrix", "List[List[int]]")],
        ret="None",
        inplace=0,
        examples=[
            dict(args=[[[1, 2, 3], [4, 0, 6], [7, 8, 9]]], explain="Row 1 and column 1 become zeros: [[1, 0, 3], [0, 0, 0], [7, 0, 9]]."),
            dict(args=[[[0, 5], [3, 4]]], explain="Row 0 and column 0 become zeros: [[0, 0], [0, 4]]."),
        ],
        constraints=["1 <= rows, cols <= 200", "-2^31 <= matrix[r][c] <= 2^31 - 1"],
        hints=[
            "If you zero out a row the moment you see a 0, the new zeros will look like original ones. What should you do first?",
            "First pass: only record which rows and which columns contain a 0.",
            "Second pass: set a cell to 0 if its row or its column was recorded.",
        ],
        solution="""class Solution:
    def spread_zeros(self, matrix: List[List[int]]) -> None:
        rows, cols = len(matrix), len(matrix[0])
        zero_rows = set()
        zero_cols = set()
        for r in range(rows):
            for c in range(cols):
                if matrix[r][c] == 0:
                    zero_rows.add(r)
                    zero_cols.add(c)
        for r in range(rows):
            for c in range(cols):
                if r in zero_rows or c in zero_cols:
                    matrix[r][c] = 0
""",
        walkthrough=[
            ["rows, cols = len(matrix), len(matrix[0])", "Grid size."],
            ["zero_rows = set(); zero_cols = set()", "Which rows and columns had an original zero. Sets avoid duplicates and give O(1) lookups."],
            ["for r in range(rows): for c in range(cols):", "First pass: read only, don't change anything yet."],
            ["if matrix[r][c] == 0: zero_rows.add(r); zero_cols.add(c)", "Record the row and column of each original zero."],
            ["for r in range(rows): for c in range(cols):", "Second pass: now write."],
            ["if r in zero_rows or c in zero_cols: matrix[r][c] = 0", "A cell becomes 0 if its row or column was infected. Because we recorded first, new zeros never spread."],
        ],
        approach="""Two passes: record the rows and columns that contain an original 0, then zero every cell in those rows or columns. Separating reading from writing is the key in-place lesson.

Follow-up for O(1) extra space: use the first row and first column of the matrix itself as the markers, plus two booleans for whether the first row and column originally had a zero.""",
        complexity=["O(rows x cols)", "O(rows + cols)"],
        tests=[
            dict(args=[[[0]]], note="single zero"),
            dict(args=[[[5]]], note="single nonzero"),
            dict(args=[[[1, 2, 3]]], note="one row, no zeros"),
            dict(args=[[[1, 0, 3]]], note="one row with a zero"),
            dict(args=[[[1], [0], [2]]], note="one column with a zero"),
            dict(args=[[[0, 0], [0, 0]]], note="all zeros"),
            dict(args=[[[0, 1, 2], [3, 4, 5], [6, 7, 0]]], note="zeros in opposite corners"),
            dict(args=[[[1, 2, 3, 4], [5, 0, 7, 8], [9, 10, 11, 0], [-1, -2, -3, -4]]], note="negatives and two zeros"),
        ],
        gen=_gen_zeroes,
        brute="""class Solution:
    def spread_zeros(self, matrix):
        old = [row[:] for row in matrix]
        for r in range(len(old)):
            for c in range(len(old[0])):
                if old[r][c] == 0:
                    for k in range(len(old[0])):
                        matrix[r][k] = 0
                    for k in range(len(old)):
                        matrix[k][c] = 0
""",
        mistake_hints={"wrong": "Did you change cells while still scanning for zeros? New zeros then spread too. Record rows and columns first, then write."},
    ),
    dict(
        id="mg-life-step",
        title="One Tick of a Cell Colony",
        difficulty="Medium",
        tags=["Matrix", "Simulation", "In Place", "Bit Manipulation"],
        statement="""`board` is a grid of cells, 1 for alive and 0 for dead. Each cell has up to 8 neighbors (horizontal, vertical and diagonal). All cells update **at the same time** using these rules:

- A live cell with 2 or 3 live neighbors stays alive; otherwise it dies.
- A dead cell with exactly 3 live neighbors becomes alive; otherwise it stays dead.

Update `board` **in place** to the next state and return nothing.""",
        fn="next_tick",
        params=[("board", "List[List[int]]")],
        ret="None",
        inplace=0,
        examples=[
            dict(args=[[[0, 1, 0], [0, 1, 0], [0, 1, 0]]], explain="A vertical bar of three turns into a horizontal bar: [[0, 0, 0], [1, 1, 1], [0, 0, 0]]."),
            dict(args=[[[1, 1], [1, 1]]], explain="Each live cell has 3 live neighbors, so the block stays the same."),
        ],
        constraints=["1 <= rows, cols <= 25", "board[r][c] is 0 or 1"],
        hints=[
            "If you write a cell's new value immediately, its neighbors will count the wrong (new) value. You need both old and new states.",
            "A cell holds 0 or 1, which uses only bit 0. Bit 1 is free storage.",
            "First pass: count neighbors using `cell & 1` (the old state) and store the new state with `cell |= new << 1`. Second pass: `cell >>= 1`.",
        ],
        solution="""class Solution:
    def next_tick(self, board: List[List[int]]) -> None:
        rows, cols = len(board), len(board[0])
        for r in range(rows):
            for c in range(cols):
                live = 0
                for dr in (-1, 0, 1):
                    for dc in (-1, 0, 1):
                        if (dr or dc) and 0 <= r + dr < rows and 0 <= c + dc < cols:
                            live += board[r + dr][c + dc] & 1
                alive = board[r][c] & 1
                if (alive and live in (2, 3)) or (not alive and live == 3):
                    board[r][c] |= 2
        for r in range(rows):
            for c in range(cols):
                board[r][c] >>= 1
""",
        walkthrough=[
            ["rows, cols = len(board), len(board[0])", "Grid size."],
            ["for r in range(rows): for c in range(cols):", "Visit every cell."],
            ["live = 0", "Count of live neighbors in the OLD board."],
            ["for dr in (-1, 0, 1): for dc in (-1, 0, 1):", "All 9 offsets around the cell (including itself, skipped below)."],
            ["if (dr or dc) and 0 <= r + dr < rows and 0 <= c + dc < cols:", "Skip (0, 0), which is the cell itself, and skip neighbors outside the grid. Python allows chained comparisons like 0 <= x < rows."],
            ["live += board[r + dr][c + dc] & 1", "`& 1` keeps only bit 0, the old state, even if we've already stored a new state in bit 1 of that neighbor."],
            ["alive = board[r][c] & 1", "This cell's old state."],
            ["if (alive and live in (2, 3)) or (not alive and live == 3):", "The rules: survive with 2 or 3, be born with exactly 3."],
            ["board[r][c] |= 2", "Set bit 1 to mark 'alive next tick'. `|=` is bitwise OR, so bit 0 (the old state) is untouched."],
            ["for r ...: for c ...: board[r][c] >>= 1", "Second pass: shift right by one. Bit 1 (new state) moves into bit 0 and the old state falls off. Each cell is 0 or 1 again."],
        ],
        approach="""Every cell needs the old states of its neighbors, so don't overwrite them in the first pass. Store the new state in a spare bit: bit 0 = now, bit 1 = next. Count neighbors with `& 1`, set bit 1 with `|= 2` when the cell lives next, then shift every cell right by one.

(A copy of the board also works and is easier to explain; it costs O(rows x cols) extra space.)""",
        complexity=["O(rows x cols)", "O(1)"],
        tests=[
            dict(args=[[[1]]], note="single live cell dies"),
            dict(args=[[[0]]], note="single dead cell stays dead"),
            dict(args=[[[1, 1, 1]]], note="one row, middle survives"),
            dict(args=[[[1], [1], [1]]], note="one column"),
            dict(args=[[[0, 0, 0], [0, 0, 0]]], note="all dead"),
            dict(args=[[[1, 1, 1], [1, 1, 1], [1, 1, 1]]], note="all alive, overcrowding"),
            dict(args=[[[0, 1, 0, 0], [0, 0, 1, 0], [1, 1, 1, 0], [0, 0, 0, 0]]], note="moving shape"),
            dict(args=[[[1, 0, 1], [0, 0, 0], [1, 0, 1]]], note="four corners: the center has 4 live neighbors, so it is not born"),
            dict(args=[[[1, 1, 0], [1, 0, 0], [0, 0, 0]]], note="corner shape, a birth fills the gap"),
        ],
        gen=_gen_life,
        brute="""class Solution:
    def next_tick(self, board):
        old = [row[:] for row in board]
        R, C = len(old), len(old[0])
        for r in range(R):
            for c in range(C):
                n = sum(old[i][j] for i in range(max(0, r - 1), min(R, r + 2))
                        for j in range(max(0, c - 1), min(C, c + 2))) - old[r][c]
                board[r][c] = 1 if n == 3 or (old[r][c] and n == 2) else 0
""",
        mistake_hints={"wrong": "Cells must update at the same time. If you write new values directly, later cells count the new values. Keep the old state (a copy, or bit 0) while counting.",
                       "IndexError": "Check bounds for each neighbor: 0 <= r + dr < rows and 0 <= c + dc < cols."},
    ),
    dict(
        id="mg-square-counter",
        title="Count Squares From a Query Point",
        difficulty="Medium",
        tags=["Design", "Hash Map", "Geometry"],
        statement="""Design a class `SquareCounter` that stores points on a grid and answers square questions.

- `SquareCounter()` starts with no points.
- `add(point)` stores `point = [x, y]`. The same point may be added several times; each copy counts separately.
- `count(point)` returns how many ways you can pick **three stored points** that, together with the query `point`, form the corners of a square with **positive area** whose sides are parallel to the x and y axes. The query point is not stored.

Tests list the operations and their arguments; the judge collects every return value (`None` for the constructor and `add`).""",
        design="SquareCounter",
        starter="""class SquareCounter:

    def __init__(self):


    def add(self, point: List[int]) -> None:


    def count(self, point: List[int]) -> int:

""",
        examples=[
            dict(args=[["SquareCounter", "add", "add", "add", "count", "count"], [[], [[1, 1]], [[1, 4]], [[4, 1]], [[4, 4]], [[2, 2]]]],
                 explain="Points (1,1), (1,4), (4,1) and query (4,4) make a 3 by 3 square: 1 way. Query (2,2) makes none."),
            dict(args=[["SquareCounter", "add", "add", "add", "add", "count"], [[], [[0, 0]], [[0, 2]], [[2, 0]], [[2, 0]], [[2, 2]]]],
                 explain="(2,0) was added twice, so there are 2 ways to pick the three corners."),
        ],
        constraints=["point has 2 values, each 0 <= value <= 1000", "At most 3000 calls in total."],
        hints=[
            "Store how many times each point was added: a dict from (x, y) to count.",
            "For a query (qx, qy), any square is determined by its diagonal corner (x, y) with |x - qx| == |y - qy| != 0.",
            "Loop over stored distinct points as the diagonal corner. The other two corners are (qx, y) and (x, qy). Multiply their counts.",
        ],
        solution="""class SquareCounter:

    def __init__(self):
        self.counts = defaultdict(int)

    def add(self, point: List[int]) -> None:
        self.counts[(point[0], point[1])] += 1

    def count(self, point: List[int]) -> int:
        qx, qy = point
        total = 0
        for (x, y), k in self.counts.items():
            if abs(x - qx) != abs(y - qy) or x == qx:
                continue
            total += k * self.counts.get((qx, y), 0) * self.counts.get((x, qy), 0)
        return total
""",
        walkthrough=[
            ["self.counts = defaultdict(int)", "Point -> how many copies were added. defaultdict(int) starts every new key at 0."],
            ["self.counts[(point[0], point[1])] += 1", "Lists can't be dict keys (they're mutable), so convert the point to a tuple."],
            ["qx, qy = point", "Unpack the query point."],
            ["for (x, y), k in self.counts.items():", "Try each distinct stored point as the corner diagonally across from the query. k is how many copies of it exist."],
            ["if abs(x - qx) != abs(y - qy) or x == qx: continue", "A diagonal corner of a square is the same distance away in x and in y, and not zero (positive area). Otherwise skip."],
            ["total += k * self.counts.get((qx, y), 0) * self.counts.get((x, qy), 0)", "The other two corners are fixed: (qx, y) and (x, qy). Each copy combination is a separate way, so multiply the counts. .get(..., 0) avoids adding keys while we iterate."],
            ["return total", "Ways summed over every possible diagonal corner."],
        ],
        approach="""Keep a count per point. For a query, a square is fixed by its diagonal corner: any stored `(x, y)` with `|x - qx| == |y - qy| > 0`. The two remaining corners must be `(qx, y)` and `(x, qy)`. Multiply the three counts and sum.""",
        complexity=["add O(1), count O(number of distinct points)", "O(number of distinct points)"],
        tests=[
            dict(args=[["SquareCounter", "count"], [[], [[0, 0]]]], note="count with no points"),
            dict(args=[["SquareCounter", "add", "count"], [[], [[1, 1]], [[1, 1]]]], note="query equals a stored point, zero area"),
            dict(args=[["SquareCounter", "add", "add", "add", "count"], [[], [[0, 0]], [[0, 3]], [[3, 0]], [[3, 3]]]], note="basic square"),
            dict(args=[["SquareCounter", "add", "add", "add", "count"], [[], [[0, 0]], [[0, 3]], [[2, 0]], [[2, 3]]]], note="rectangle is not a square"),
            dict(args=[["SquareCounter", "add", "add", "add", "add", "add", "count"], [[], [[5, 5]], [[5, 5]], [[5, 7]], [[7, 5]], [[7, 5]], [[7, 7]]]], note="duplicate points multiply"),
            dict(args=[["SquareCounter", "add", "add", "add", "add", "add", "add", "count"],
                       [[], [[2, 2]], [[2, 0]], [[0, 2]], [[2, 4]], [[4, 2]], [[4, 4]], [[2, 2]]]], note="query in the middle of a plus shape, no square uses it as a corner"),
            dict(args=[["SquareCounter", "add", "add", "add", "add", "add", "add", "count"],
                       [[], [[0, 0]], [[0, 2]], [[2, 0]], [[4, 0]], [[4, 2]], [[2, 4]], [[2, 2]]]], note="query is a corner of several squares"),
            dict(args=[["SquareCounter", "add", "add", "add", "count", "add", "count"], [[], [[0, 0]], [[0, 1]], [[1, 0]], [[1, 1]], [[1, 1]], [[1, 1]]]], note="adding the query point does not change its own count"),
        ],
        gen=_gen_squares,
        brute="""class SquareCounter:
    def __init__(self):
        self.pts = []

    def add(self, point):
        self.pts.append(tuple(point))

    def count(self, point):
        qx, qy = point
        total = 0
        for (x, y) in self.pts:
            if x != qx and abs(x - qx) == abs(y - qy):
                total += self.pts.count((qx, y)) * self.pts.count((x, qy))
        return total
""",
        mistake_hints={"wrong": "Count duplicates by multiplying counts, skip zero-size squares (x == qx), and require |dx| == |dy|.",
                       "TypeError": "Lists can't be dict keys. Convert points to tuples."},
    ),
    dict(
        id="mg-most-collinear",
        title="Most Points on One Straight Line",
        difficulty="Hard",
        tags=["Geometry", "Hash Map", "Math"],
        statement="""Given a list of **distinct** points `points` where `points[i] = [x, y]`, return the largest number of them that lie on one straight line.""",
        fn="most_on_a_line",
        params=[("points", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[0, 0], [1, 2], [2, 4], [3, 1]]], explain="(0,0), (1,2), (2,4) all lie on y = 2x."),
            dict(args=[[[1, 1], [1, 5], [1, -2], [4, 4], [0, 0]]], explain="Three points share x = 1 (a vertical line). (0,0), (1,1), (4,4) on y = x also make 3, and no line has 4."),
            dict(args=[[[3, 3]]], explain="One point is on a line by itself."),
        ],
        constraints=["1 <= len(points) <= 300", "-10^4 <= x, y <= 10^4", "All points are distinct."],
        hints=[
            "Fix one point as an anchor. Every other point defines a line through the anchor. Points on the same line through the anchor share a slope.",
            "Group the other points by slope with a dict. The biggest group plus the anchor is the best line through that anchor.",
            "Floats can round badly and vertical lines divide by zero. Store the slope as a reduced pair (dy // g, dx // g) with g = gcd and a fixed sign.",
        ],
        solution="""class Solution:
    def most_on_a_line(self, points: List[List[int]]) -> int:
        n = len(points)
        if n <= 2:
            return n
        best = 0
        for i in range(n):
            slopes = defaultdict(int)
            x1, y1 = points[i]
            for j in range(i + 1, n):
                dx = points[j][0] - x1
                dy = points[j][1] - y1
                g = gcd(dx, dy)
                dx, dy = dx // g, dy // g
                if dx < 0 or (dx == 0 and dy < 0):
                    dx, dy = -dx, -dy
                slopes[(dx, dy)] += 1
            if slopes:
                best = max(best, max(slopes.values()) + 1)
        return best
""",
        walkthrough=[
            ["n = len(points)", "Number of points."],
            ["if n <= 2: return n", "One or two points are always on a single line."],
            ["best = 0", "Largest group found so far."],
            ["for i in range(n):", "Use each point as the anchor."],
            ["slopes = defaultdict(int)", "Direction from the anchor -> how many points lie in that direction. Reset per anchor, since the same slope from different anchors means parallel lines, not the same line."],
            ["x1, y1 = points[i]", "Anchor coordinates."],
            ["for j in range(i + 1, n):", "Only points after i. Lines through earlier points were already counted when those points were anchors."],
            ["dx = points[j][0] - x1; dy = points[j][1] - y1", "The step from the anchor to point j."],
            ["g = gcd(dx, dy)", "Greatest common divisor. Points are distinct so g > 0. Python's gcd ignores signs."],
            ["dx, dy = dx // g, dy // g", "Reduce the fraction: (2, 4) and (1, 2) are the same direction."],
            ["if dx < 0 or (dx == 0 and dy < 0): dx, dy = -dx, -dy", "(1, 2) and (-1, -2) are the same line. Force one standard sign: dx positive, or for vertical lines dy positive."],
            ["slopes[(dx, dy)] += 1", "One more point in that direction. Tuples are exact integers, so no rounding errors and no divide by zero."],
            ["if slopes: best = max(best, max(slopes.values()) + 1)", "Biggest group plus the anchor itself. (The last anchor has no later points, hence the check.)"],
            ["return best", "Largest count over all anchors."],
        ],
        approach="""For each anchor point, group every later point by its direction from the anchor, stored as a reduced integer pair with a normalized sign. The largest group plus one is the best line through that anchor. Take the max over anchors. Using integer pairs instead of float slopes avoids rounding and vertical-line division by zero.""",
        complexity=["O(n^2 log M) (gcd on coordinates up to M)", "O(n)"],
        tests=[
            dict(args=[[[0, 0], [5, 5]]], note="two points"),
            dict(args=[[[0, 0], [1, 1], [2, 2], [3, 3]]], note="all on one diagonal"),
            dict(args=[[[2, 0], [2, 1], [2, 2], [3, 5]]], note="vertical line"),
            dict(args=[[[0, 7], [1, 7], [5, 7], [1, 1]]], note="horizontal line"),
            dict(args=[[[0, 0], [1, 3], [2, 6], [-1, -3], [5, 0]]], note="negative coordinates on the line"),
            dict(args=[[[0, 0], [3, 1], [6, 2], [1, 1], [2, 2], [9, 3]]], note="slope 1/3 needs reduction"),
            dict(args=[[[0, 0], [1, 2], [2, 1], [3, 5]]], note="no three in a line"),
            dict(args=[[[-10000, -10000], [0, 0], [10000, 10000], [10000, -10000]]], note="extreme coordinates"),
            dict(args=[[[1, 0], [0, 1], [2, -1], [4, 0], [3, 0]]], note="two lines of three"),
        ],
        gen=_gen_points,
        brute="""class Solution:
    def most_on_a_line(self, points):
        n = len(points)
        if n <= 2:
            return n
        best = 2
        for i in range(n):
            for j in range(i + 1, n):
                (x1, y1), (x2, y2) = points[i], points[j]
                cnt = 0
                for x, y in points:
                    if (x2 - x1) * (y - y1) == (y2 - y1) * (x - x1):
                        cnt += 1
                best = max(best, cnt)
        return best
""",
        mistake_hints={"wrong": "Float slopes lose precision and vertical lines break them. Use a reduced (dx, dy) pair with one sign convention, and remember to add 1 for the anchor.",
                       "ZeroDivisionError": "A vertical line has dx = 0. Don't divide; store the pair instead."},
    ),
]


# ---------- Learn walkthroughs and guided steps (second pass) ----------

def _chunks(solution, parts):
    """Split the reference solution into consecutive chunks: parts = [(number_of_lines, explain), ...]."""
    lines = solution.rstrip("\n").split("\n")
    out, i = [], 0
    for n, explain in parts:
        out.append(dict(code="\n".join(lines[i:i + n]), explain=explain))
        i += n
    assert i == len(lines), f"chunks cover {i} of {len(lines)} lines"
    return out


LEARN = {
    "mg-mirror-number": dict(
        restate="""Is the number the same when you read its digits backward? **In:** an integer (maybe negative). **Out:** True or False.

Tiny example: 121 backward is 121, so True. 12 backward is 21, so False.""",
        brute="""`return str(x) == str(x)[::-1]`. Turn it into text and compare with its reverse.

This is already O(number of digits), which is optimal. The catch is the follow-up "without converting to a string", which tests whether you can pull digits out with math. That skill is reused in many problems (reverse an integer, add digits, happy numbers).

In code:

```python
class Solution:
    def is_mirror(self, x: int) -> bool:
        return str(x) == str(x)[::-1]
```""",
        insight="""The digit tools from the lesson: `x % 10` is the last digit, `x // 10` removes it, and `rev = rev * 10 + digit` appends a digit to a number being built. Reversing a number is just a loop of those three. Negative numbers are never mirrors because of the minus sign.""",
        trace="""Example 1: x = 2442, original = 2442.

| step | x % 10 | rev | x after // 10 |
| --- | --- | --- | --- |
| 1 | 2 | 2 | 244 |
| 2 | 4 | 24 | 24 |
| 3 | 4 | 244 | 2 |
| 4 | 2 | 2442 | 0 |

rev == original, return True.""",
    ),
    "mg-digit-plus-one": dict(
        restate="""A number is stored as a list of its digits. Add 1 to it. **In:** the digit list. **Out:** the digit list of the result.

Tiny example: [1, 9] is 19; plus one is 20, so [2, 0].""",
        brute="""Glue the digits into an int, add 1, split it back:

```python
class Solution:
    def plus_one(self, digits: List[int]) -> List[int]:
        number = int("".join(map(str, digits)))  # [1, 2, 9] -> "129" -> 129
        number += 1
        return [int(ch) for ch in str(number)]   # 130 -> "130" -> [1, 3, 0]
```

In Python that works (ints are unbounded), but in most languages 100 digits overflows any integer type, which is why the problem stores digits in a list. Interviewers want the digit-by-digit version, which is O(n) anyway.""",
        insight="""Do what you'd do on paper: start at the right. A digit below 9 just goes up by one and you stop. A 9 turns into 0 and the 1 carries left. If you carry past the front (all 9s), put a new 1 in front. That's the lesson's "digits" tool with a carry.""",
        trace="""Example 2: digits = [2, 9, 9].

1. i = 2: digit 9, becomes 0, carry continues. [2, 9, 0]
2. i = 1: digit 9, becomes 0, carry continues. [2, 0, 0]
3. i = 0: digit 2 < 9, becomes 3. Return [3, 0, 0].""",
    ),
    "mg-happy-chain": dict(
        restate="""Take a number, replace it with the sum of its digits squared, and repeat. **In:** a positive integer. **Out:** True if you eventually reach 1, False if you loop forever.

Tiny example: 10 -> 1 + 0 = 1, so True.""",
        brute="""Just follow the chain for, say, 1000 steps and hope it reached 1.

That guesses a cutoff instead of knowing when to stop. It happens to work here, but an interviewer will ask "how do you know 1000 is enough?". We want a stopping rule that is always correct.

In code:

```python
class Solution:
    def reaches_one(self, n: int) -> bool:
        for _ in range(1000):  # a guess: surely 1000 steps is enough
            if n == 1:
                return True
            total = 0
            for ch in str(n):
                total += int(ch) ** 2
            n = total
        return False
```""",
        insight="""Values drop fast (each digit adds at most 81), so the chain lives among small numbers and must either reach 1 or **repeat a value**. A repeat means a loop forever. "Have I seen this before?" is a set lookup, the cycle tool from the lesson.""",
        trace="""Example 1: n = 23.

| n | seen before? | digits squared | next |
| --- | --- | --- | --- |
| 23 | no | 4 + 9 | 13 |
| 13 | no | 1 + 9 | 10 |
| 10 | no | 1 + 0 | 1 |
| 1 | stop | | |

Loop ends with n == 1, return True.""",
    ),
    "mg-factorial-zeros": dict(
        restate="""n! means 1 x 2 x ... x n. **In:** n. **Out:** how many zeros are at the end of that number.

Tiny example: 5! = 120, one zero.""",
        brute="""Compute n! and count trailing zeros.

```python
class Solution:
    def factorial_zeros(self, n: int) -> int:
        f = 1
        for i in range(2, n + 1):  # compute n!
            f *= i
        count = 0
        while f % 10 == 0:  # strip zeros off the end
            f //= 10
            count += 1
        return count
```

10000! has about 35,000 digits. Multiplying numbers that size is slow, and in most languages it overflows instantly. There's a far smarter way.""",
        insight="""Each trailing zero is a factor 10 = 2 x 5. Even numbers supply plenty of 2s, so the count of **5s** decides. Every multiple of 5 gives one 5, every multiple of 25 gives one more, every multiple of 125 another. That's the lesson's "count instead of compute" tool: `n//5 + n//25 + n//125 + ...`.""",
        trace="""Example 2: n = 26.

| power | n // power | count |
| --- | --- | --- |
| 5 | 5 | 5 |
| 25 | 1 | 6 |
| 125 | stop (125 > 26) | |

Return 6.""",
    ),
    "mg-fast-power": dict(
        restate="""Compute x to the power n yourself. **In:** a float x and an integer n (could be negative or huge). **Out:** x^n as a float.

Tiny example: 2^3 = 8, and 2^-1 = 0.5.""",
        brute="""Multiply x by itself n times.

```python
class Solution:
    def power(self, x: float, n: int) -> float:
        r = 1.0
        for _ in range(abs(n)):
            r *= x
        if n < 0:  # a negative power is 1 divided by the positive one
            return 1 / r
        return r
```

O(n). With n up to 2^31 (about 2 x 10^9) that's billions of multiplications.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Halve the exponent: x^10 = (x^2)^5, and x^5 = x * x^4. So square the base and halve n each step, and whenever n is odd, set one copy of x aside into the result. n shrinks by half each time, so only about log2(n) steps: 31 for the largest input. Negative n: use 1/x and -n. This is `fast_pow` from the lesson template.""",
        trace="""Example 1: x = 3.0, n = 4.

| n | odd? | result | x after squaring |
| --- | --- | --- | --- |
| 4 | no | 1 | 9 |
| 2 | no | 1 | 81 |
| 1 | yes, result *= 81 | 81 | 6561 |
| 0 | stop | | |

Return 81.0.""",
    ),
    "mg-string-multiply": dict(
        restate="""Two big numbers come as strings of digits. **In:** two digit strings. **Out:** their product as a string, without converting whole strings to int.

Tiny example: "12" x "3" = "36".""",
        brute="""`str(int(a) * int(b))` is not allowed (the point is to pretend the numbers are too big for built-in types).

A "manual" brute force: add `a` to itself `b` times as strings. With b up to 10^200, that's never finishing.

The shortcut in code (correct, but it breaks the rule):

```python
class Solution:
    def multiply_strings(self, a: str, b: str) -> str:
        return str(int(a) * int(b))
```""",
        insight="""Do grade-school long multiplication. Every digit of `a` times every digit of `b`: that's O(m x n) single-digit products, at most 200 x 200 = 40,000. Where does each product go? If `a` has digit i and `b` has digit j (counting from the left), their product lands in slot `i + j + 1` of an array of `m + n` digits, and the carry goes to slot `i + j`. The lesson's digit tools: `% 10` keeps the digit, `// 10` is the carry.""",
        trace="""Example 1: a = "12", b = "34". res has 4 slots: [0, 0, 0, 0].

| i, j | digits | product | slot i+j+1 total | res after |
| --- | --- | --- | --- | --- |
| 1, 1 | 2 x 4 | 8 | 0 + 8 = 8 | [0, 0, 0, 8] |
| 1, 0 | 2 x 3 | 6 | 0 + 6 = 6 | [0, 0, 6, 8] |
| 0, 1 | 1 x 4 | 4 | 6 + 4 = 10 | [0, 1, 0, 8] |
| 0, 0 | 1 x 3 | 3 | 1 + 3 = 4 | [0, 4, 0, 8] |

Join "0408", strip the leading zero: "408".""",
    ),
    "mg-rotate-grid": dict(
        restate="""Turn a square grid a quarter turn clockwise, changing the grid itself. **In:** an n x n list of lists. **Out:** nothing returned; the judge looks at the grid afterward.

Tiny example: [[1, 2], [3, 4]] becomes [[3, 1], [4, 2]].""",
        brute="""Build a new grid: `new[c][n - 1 - r] = matrix[r][c]` for every cell, then copy it back.

That's O(n^2) time, which is already optimal, but it uses O(n^2) extra memory. The problem asks for in place (O(1) extra), so we need a smarter order of swaps.

In code:

```python
class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)
        new = [[0] * n for _ in range(n)]
        for r in range(n):
            for c in range(n):
                new[c][n - 1 - r] = matrix[r][c]
        for r in range(n):  # copy it back into the original grid
            for c in range(n):
                matrix[r][c] = new[r][c]
```""",
        insight="""A clockwise turn sends (r, c) to (c, n - 1 - r). Break it into two in-place moves from the lesson:

1. **Transpose:** (r, c) -> (c, r). Swap across the main diagonal.
2. **Reverse each row:** (c, r) -> (c, n - 1 - r).

Both are just swaps, so no second grid is needed.""",
        trace="""Example 2: [[1, 2, 3], [4, 5, 6], [7, 8, 9]].

1. Swap (0,1) and (1,0): 2 and 4.
2. Swap (0,2) and (2,0): 3 and 7.
3. Swap (1,2) and (2,1): 6 and 8. Grid is now [[1, 4, 7], [2, 5, 8], [3, 6, 9]].
4. Reverse each row: [[7, 4, 1], [8, 5, 2], [9, 6, 3]]. Done.""",
    ),
    "mg-spiral-read": dict(
        restate="""Read a grid like peeling an onion: across the top, down the right side, back along the bottom, up the left side, then the next ring inside. **In:** a grid. **Out:** a flat list of values in that order.

Tiny example: [[1, 2], [3, 4]] gives [1, 2, 4, 3].""",
        brute="""Simulate walking: keep a direction, turn right whenever you'd hit the edge or a visited cell, and remember visited cells in a second grid.

That's O(m x n), already optimal, but it needs an extra visited grid and fiddly turning logic. The boundary version is cleaner and uses no extra grid.

In code:

```python
class Solution:
    def spiral_order(self, matrix: List[List[int]]) -> List[int]:
        m, n = len(matrix), len(matrix[0])
        seen = [[False] * n for _ in range(m)]
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # right, down, left, up
        r, c, d = 0, 0, 0
        out = []
        for _ in range(m * n):
            out.append(matrix[r][c])
            seen[r][c] = True
            nr, nc = r + directions[d][0], c + directions[d][1]
            if not (0 <= nr < m and 0 <= nc < n) or seen[nr][nc]:
                d = (d + 1) % 4  # blocked, so turn right
                nr, nc = r + directions[d][0], c + directions[d][1]
            r, c = nr, nc
        return out
```""",
        insight="""Keep four walls for the part you haven't read: `top`, `bottom`, `left`, `right` (the lesson's spiral template). Read one side, then move that wall inward. When walls cross, you're done. The only trap: after the top row and right column, re-check that a row (`top <= bottom`) and a column (`left <= right`) still exist before reading the bottom and left sides.""",
        trace="""Example 1: 3 x 4 grid [[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]].

| side | read | walls after (top, bottom, left, right) |
| --- | --- | --- |
| top row | 1 2 3 4 | 1, 2, 0, 3 |
| right col | 8 12 | 1, 2, 0, 2 |
| bottom row | 11 10 9 | 1, 1, 0, 2 |
| left col | 5 | 1, 1, 1, 2 |
| top row | 6 7 | 2, 1, 1, 2 |
| right col | (empty) | 2, 1, 1, 1 |
| bottom: skipped, top > bottom | | |
| left col | (empty range) | 2, 1, 2, 1 |

Walls crossed. Result [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7].""",
    ),
    "mg-zero-cross": dict(
        restate="""Wherever the grid has a 0, wipe that cell's whole row and column to 0. Only the original zeros count. **In:** a grid. **Out:** nothing returned; change the grid itself.

Tiny example: [[1, 0], [2, 3]] becomes [[0, 0], [2, 0]].""",
        brute="""Copy the grid. For every 0 in the copy, zero its row and column in the original.

The copy costs O(rows x cols) extra space, and if a row and column each have many zeros you redo work: O(rows x cols x (rows + cols)) time in the worst case.

In code:

```python
class Solution:
    def spread_zeros(self, matrix: List[List[int]]) -> None:
        rows, cols = len(matrix), len(matrix[0])
        old = [row[:] for row in matrix]  # a copy, so new zeros don't spread
        for r in range(rows):
            for c in range(cols):
                if old[r][c] == 0:
                    for k in range(cols):  # clear the row
                        matrix[r][k] = 0
                    for k in range(rows):  # clear the column
                        matrix[k][c] = 0
```""",
        insight="""The danger when changing in place is that new zeros look like original ones. The fix from the lesson: **record first, write later**. Pass 1 only notes which rows and columns have a 0 (two sets). Pass 2 zeros any cell whose row or column is in a set. O(rows x cols) time, O(rows + cols) space.""",
        trace="""Example 1: [[1, 2, 3], [4, 0, 6], [7, 8, 9]].

1. Pass 1: only (1, 1) is 0. zero_rows = {1}, zero_cols = {1}.
2. Pass 2, row 0: only column 1 is in zero_cols -> [1, 0, 3].
3. Row 1 is in zero_rows -> [0, 0, 0].
4. Row 2: column 1 -> [7, 0, 9].

Result [[1, 0, 3], [0, 0, 0], [7, 0, 9]].""",
    ),
    "mg-life-step": dict(
        restate="""A grid of live (1) and dead (0) cells moves forward one tick. Each cell looks at its 8 neighbors: a live cell survives with 2 or 3 live neighbors, a dead cell comes alive with exactly 3. All cells change at once. **In:** the grid. **Out:** nothing; update the grid itself.

Tiny example: a lone live cell has 0 live neighbors, so it dies.""",
        brute="""Copy the board, then compute every new cell from the copy.

That's O(rows x cols) time, which is optimal, and O(rows x cols) extra space for the copy. Fine in practice, but the follow-up asks for O(1) extra space.

In code:

```python
class Solution:
    def next_tick(self, board: List[List[int]]) -> None:
        rows, cols = len(board), len(board[0])
        old = [row[:] for row in board]  # read from the copy, write to the board
        for r in range(rows):
            for c in range(cols):
                live = 0
                for nr in range(r - 1, r + 2):
                    for nc in range(c - 1, c + 2):
                        if (nr, nc) != (r, c) and 0 <= nr < rows and 0 <= nc < cols:
                            live += old[nr][nc]
                if live == 3 or (live == 2 and old[r][c] == 1):
                    board[r][c] = 1
                else:
                    board[r][c] = 0
```""",
        insight="""Cells only use the value 0 or 1, which is bit 0. **Bit 1 is free storage.** So, in one pass, count neighbors using `cell & 1` (the old state, even if bit 1 was already set), and store the next state in bit 1 with `cell |= 2`. In a second pass, `cell >>= 1` moves the next state into place. This is the lesson's "in place with extra state" tool.""",
        trace="""Example 1: a vertical bar [[0, 1, 0], [0, 1, 0], [0, 1, 0]].

1. (0, 1) is alive with 1 live neighbor: dies, bit 1 stays 0.
2. (1, 0) is dead with 3 live neighbors: born, becomes 0 | 2 = 2.
3. (1, 1) is alive with 2 live neighbors: survives, becomes 1 | 2 = 3.
4. (1, 2) is dead with 3 live neighbors: born, becomes 2.
5. (2, 1) is alive with 1 live neighbor: dies. Corners have 2 or fewer: stay dead.
6. After the first pass the middle row is [2, 3, 2]. Shift every cell right: the middle row becomes [1, 1, 1] and the old bar's top and bottom become 0.

Result [[0, 0, 0], [1, 1, 1], [0, 0, 0]].""",
    ),
    "mg-square-counter": dict(
        restate="""Build an object that stores points (duplicates allowed). When asked about a query point, it counts how many ways three stored points plus the query make an axis-aligned square (sides horizontal and vertical, positive size). **In:** a sequence of `add` and `count` calls. **Out:** each `count` returns a number.

Tiny example: stored (0,0), (0,1), (1,0); query (1,1) -> 1 square.""",
        brute="""For each `count`, try every triple of stored points and check whether they and the query form a square.

With p stored points that's O(p^3) per query. With 3000 points, about 2.7 x 10^10 checks per query. Far too slow.

In code:

```python
class SquareCounter:
    def __init__(self):
        self.points = []

    def add(self, point: List[int]) -> None:
        self.points.append(point)

    def count(self, point: List[int]) -> int:
        x, y = point
        total = 0
        for ax, ay in self.points:          # a: straight above or below the query
            for bx, by in self.points:      # b: straight left or right of it
                for cx, cy in self.points:  # c: the corner across from it
                    lines_up = ax == x and by == y and cx == bx and cy == ay
                    if lines_up and ay != y and abs(ay - y) == abs(bx - x):
                        total += 1
        return total
```""",
        insight="""A square with the query as one corner is fixed by its **diagonal** corner (x, y): it must be the same distance away in x and y (`|x - qx| == |y - qy|`, not 0). Then the other two corners are forced: (qx, y) and (x, qy). So loop over stored points as the diagonal and multiply the counts of the two forced corners. A dict of point -> count makes those lookups O(1). This uses the lesson's "geometry with integers" idea: exact integer keys, no floats.""",
        trace="""Example 1: add (1,1), (1,4), (4,1); count (4,4).

| diagonal candidate | dx, dy | square? | (qx, y) count | (x, qy) count | ways |
| --- | --- | --- | --- | --- | --- |
| (1, 1) | 3, 3 | yes | (4, 1): 1 | (1, 4): 1 | 1 |
| (1, 4) | 3, 0 | no | | | |
| (4, 1) | 0, 3 | no | | | |

count returns 1. Then count (2,2): (1,1) has dx = dy = 1, but (2,1) and (1,2) aren't stored, so 0.""",
    ),
    "mg-most-collinear": dict(
        restate="""Given distinct points, find the biggest group that all lie on one straight line. **In:** a list of [x, y] points. **Out:** the size of that group.

Tiny example: (0,0), (1,1), (2,2), (0,5): three points on y = x, so 3.""",
        brute="""Every pair of points defines a line; for each pair, count how many points are on it.

```python
class Solution:
    def most_on_a_line(self, points: List[List[int]]) -> int:
        n = len(points)
        if n <= 2:
            return n
        best = 2
        for i in range(n):
            for j in range(i + 1, n):  # every pair makes a line
                x1, y1 = points[i]
                x2, y2 = points[j]
                count = 0
                for x, y in points:
                    # cross product 0 means this point is on the line
                    if (x2 - x1) * (y - y1) == (y2 - y1) * (x - x1):
                        count += 1
                best = max(best, count)
        return best
```

O(n^3). With 300 points that's 2.7 x 10^7 steps, slow in Python, and it does a lot of repeated work.""",
        insight="""Fix one point as an **anchor**. Every other point defines a direction from the anchor, and points on the same line through the anchor share the same direction. Group them with a dict: the biggest group + 1 (the anchor) is the best line through that anchor. That's O(n^2).

The trap is the key: float slopes round badly and vertical lines divide by zero. Use the lesson's integer trick: store `(dx // g, dy // g)` with `g = gcd(dx, dy)` and a fixed sign, so (2, 4), (1, 2) and (-1, -2) all become (1, 2).""",
        trace="""Example 1: points (0,0), (1,2), (2,4), (3,1).

Anchor (0,0):

| other | dx, dy | gcd | key |
| --- | --- | --- | --- |
| (1, 2) | 1, 2 | 1 | (1, 2) |
| (2, 4) | 2, 4 | 2 | (1, 2) |
| (3, 1) | 3, 1 | 1 | (3, 1) |

Biggest group (1, 2) has 2 points, plus the anchor = 3. Later anchors can't beat 3. Return 3.""",
    ),
}

CHUNK_PARTS = {
    "mg-mirror-number": [
        (2, "Method signature: takes an int, returns a bool."),
        (2, "A negative number has a '-' only at the front, so it can never read the same backward."),
        (2, "Save the original value because the loop will destroy `x`, and start the reversed number at 0."),
        (3, "While digits remain: shift `rev` left one decimal place (`* 10`) and drop in `x`'s last digit (`% 10`), then remove that digit from `x` with integer division `//`."),
        (1, "A mirror number equals its own reversal."),
    ],
    "mg-digit-plus-one": [
        (3, "Signature, then walk the digits from right to left: `range(len - 1, -1, -1)` counts down and includes index 0."),
        (3, "If this digit is below 9, adding 1 doesn't carry. Add it and return immediately; nothing to the left changes."),
        (1, "The digit was 9: it becomes 0 and the carry moves to the next digit left (the loop continues)."),
        (1, "Only reached when every digit was 9. The carry falls off the front, so prepend a 1 (999 -> 1000)."),
    ],
    "mg-happy-chain": [
        (3, "Signature, and a set to remember every value seen (O(1) membership checks)."),
        (2, "Continue until we win (n is 1) or loop (n repeats). Record the current value first."),
        (5, "Compute the sum of squared digits: take the last digit with `% 10`, add its square, drop it with `//= 10`, until no digits remain."),
        (1, "Move to the next value in the chain."),
        (1, "The loop stopped either at 1 (True) or at a repeated value (a cycle, False)."),
    ],
    "mg-factorial-zeros": [
        (4, "Signature, a running count of factors of 5, and the first power to check (5). Loop while that power is at most n; bigger powers have no multiples in 1..n."),
        (3, "`n // power` is how many numbers in 1..n are multiples of this power; each adds one more 5. Move to the next power (25, 125, ...)."),
        (1, "Each 5 pairs with a 2 to make a 10, so this is the number of trailing zeros."),
    ],
    "mg-fast-power": [
        (2, "Signature: float base, int exponent, float result."),
        (3, "Negative exponent: x^-n equals (1/x)^n, so flip the base and make n positive. Python ints never overflow, so `-n` is safe even for -2^31."),
        (1, "The answer so far. Anything to the power 0 is 1."),
        (1, "Each loop handles one binary digit of n."),
        (2, "If n is odd, set one copy of the current base aside into the result, leaving an even exponent."),
        (2, "Square the base and halve the exponent: x^n = (x^2)^(n // 2) for the even part."),
        (1, "When n hits 0, all the needed pieces are multiplied into the result."),
    ],
    "mg-string-multiply": [
        (3, "Signature, then an array of `len(a) + len(b)` digit slots, enough for any product."),
        (2, "Two nested loops over digit positions, both right to left (ones place first)."),
        (4, "Multiply one digit by one digit (`int()` on a single character is allowed). It belongs in slot `i + j + 1`. Add what's already there, keep the ones digit (`% 10`) in that slot, and push the tens (`// 10`) into the slot to its left."),
        (2, "Turn the digit slots into a string, strip leading zeros, and return \"0\" if nothing is left (the product was 0)."),
    ],
    "mg-rotate-grid": [
        (3, "Signature (returns None, the grid is changed in place), the side length, and a loop over rows."),
        (3, "For each cell above the diagonal (`c` from `r + 1`, so each pair is swapped once), swap it with its mirror across the diagonal using Python's tuple swap. That's the transpose."),
        (2, "Reverse every row in place. Transpose followed by reversing rows equals a clockwise quarter turn."),
    ],
    "mg-spiral-read": [
        (5, "Signature, the output list, and four walls around the unread part: first/last row (`top`, `bottom`) and first/last column (`left`, `right`)."),
        (1, "Keep going while the unread rectangle is non-empty."),
        (3, "Top row from left to right (`right + 1` because range stops early), then move the top wall down."),
        (3, "Right column from top to bottom, then move the right wall left."),
        (4, "If a row is still left, read the bottom row right to left (step -1, stop at `left - 1` to include `left`) and move the bottom wall up."),
        (4, "If a column is still left, read the left column bottom to top and move the left wall right."),
        (1, "Every cell was appended exactly once."),
    ],
    "mg-zero-cross": [
        (5, "Signature, grid size, and two sets that will record which rows and columns contain an original 0."),
        (5, "Pass 1, read only: for every 0, record its row and its column. Nothing is changed yet, so new zeros can't confuse us."),
        (4, "Pass 2, write: any cell in a recorded row or column becomes 0."),
    ],
    "mg-life-step": [
        (3, "Signature, grid size, and a loop over rows."),
        (3, "For each cell, start a live-neighbor count, and loop over row offsets -1, 0, 1."),
        (4, "Loop over column offsets too. Skip (0, 0), the cell itself, and any neighbor outside the grid. Add the neighbor's OLD state with `& 1`, which ignores the new state we may have stored in bit 1."),
        (3, "Read this cell's old state. If it lives next tick (survive with 2 or 3, born with exactly 3), set bit 1 with `|= 2` without touching bit 0."),
        (3, "Second pass: shift every cell right by one. The new state moves into bit 0 and the old one disappears."),
    ],
    "mg-square-counter": [
        (4, "Class header and constructor. `counts` maps a point (as a tuple) to how many copies were added; `defaultdict(int)` starts new keys at 0."),
        (3, "`add` bumps the count for that point. Lists can't be dict keys, so convert to a tuple."),
        (4, "`count` unpacks the query and loops over each distinct stored point as the possible diagonal corner, with `k` copies of it."),
        (3, "A diagonal corner must be equally far in x and y and not on the same column (positive area). Otherwise skip it."),
        (2, "The other two corners are forced: (qx, y) and (x, qy). Each combination of copies is a separate way, so multiply the three counts. `.get(..., 0)` avoids creating keys while iterating."),
    ],
    "mg-most-collinear": [
        (5, "Signature and the easy case: one or two points always lie on one line."),
        (1, "The best line size found so far."),
        (3, "Each point takes a turn as the anchor, with a fresh dict of directions (directions from different anchors describe different, parallel lines)."),
        (3, "For every later point, find the step from the anchor. (Earlier points were already paired with this one when they were the anchor.)"),
        (4, "Reduce the step by the gcd so (2, 4) and (1, 2) match, then force one sign so (-1, -2) and (1, 2) match too. Points are distinct, so the gcd is never 0."),
        (3, "Count this direction. Then the biggest group plus the anchor is the best line through this anchor."),
        (1, "The best over all anchors."),
    ],
}

GUIDED = {
    "mg-factorial-zeros": [
        dict(kind="mcq", q="A trailing zero of n! comes from which factor?",
             options=["A factor of 10, which is 2 x 5", "Any even number", "A factor of 3", "The number 0"],
             answer=0, explain="Each trailing zero means one more factor of 10 in the product, and 10 = 2 x 5."),
        dict(kind="mcq", q="Why count 5s and not 2s?",
             options=["2s are rarer", "There are many more 2s than 5s, so 5s limit the number of 10s", "5 is prime", "It doesn't matter"],
             answer=1, explain="Every even number gives a 2; only every fifth number gives a 5. The 5s run out first."),
        dict(kind="mcq", q="How many 5s does 25 contribute to 30!?",
             options=["0", "1", "2", "5"],
             answer=2, explain="25 = 5 x 5. It is counted once by n // 5 and again by n // 25."),
        dict(kind="fill", q="Fill in the loop.",
             code="power = 5\nwhile power <= n:\n    count += n ___ power\n    power ___ 5",
             blanks=["//", "*="], explain="Count multiples of each power with integer division, then move to the next power of 5."),
    ],
    "mg-fast-power": [
        dict(kind="mcq", q="How can x^10 be computed with fewer multiplications?",
             options=["x^10 = (x^5)^2, and x^5 = x * (x^2)^2", "x^10 = 10 * x", "x^10 = x^5 + x^5", "It can't"],
             answer=0, explain="Halving the exponent and squaring cuts the work to about log2(n) steps."),
        dict(kind="mcq", q="n is negative, say -3. What do you do first?",
             options=["Return 0", "Replace x with 1 / x and n with 3", "Take abs(x)", "Return -x^3"],
             answer=1, explain="x^-3 = 1 / x^3 = (1/x)^3."),
        dict(kind="fill", q="Fill in the loop body.",
             code="while n > 0:\n    if n % 2 == 1:\n        result *= ___\n    x *= x\n    n ___ 2",
             blanks=["x", "//="], explain="Odd exponent: multiply one copy of x into the result. Then square the base and halve the exponent."),
    ],
    "mg-string-multiply": [
        dict(kind="mcq", q="How many digits can the product of a 3 digit number and a 2 digit number have, at most?",
             options=["3", "5", "6", "2"],
             answer=1, explain="At most m + n digits (999 x 99 = 98901 has 5). So a result array of len(a) + len(b) slots is always enough."),
        dict(kind="mcq", q="Digit a[i] times digit b[j] (indexes from the left) lands in which slot of the result array?",
             options=["i + j", "i + j + 1", "i * j", "len(a) - i"],
             answer=1, explain="Slot i + j + 1 holds that product's ones digit, and the carry goes to slot i + j."),
        dict(kind="fill", q="Fill in the digit and carry updates.",
             code="total = res[i + j + 1] + prod\nres[i + j + 1] = total ___ 10\nres[i + j] += total ___ 10",
             blanks=["%", "//"], explain="Keep the ones digit in place and carry the tens to the left."),
    ],
    "mg-rotate-grid": [
        dict(kind="mcq", q="After a clockwise quarter turn of an n x n grid, where does the cell at (r, c) go?",
             options=["(c, r)", "(c, n - 1 - r)", "(n - 1 - r, c)", "(r, n - 1 - c)"],
             answer=1, explain="Example: in a 3 x 3 grid the top-left (0, 0) goes to the top-right (0, 2) = (c, n - 1 - r)."),
        dict(kind="mcq", q="Which two in-place steps make that move?",
             options=["Reverse rows, then reverse columns", "Transpose, then reverse each row", "Reverse each row twice", "Transpose twice"],
             answer=1, explain="Transpose: (r, c) -> (c, r). Reverse rows: (c, r) -> (c, n - 1 - r)."),
        dict(kind="mcq", q="Why does the inner transpose loop start at `c = r + 1` instead of 0?",
             options=["To skip the diagonal and swap each pair once; starting at 0 swaps pairs twice and undoes the transpose", "It's faster but gives the same result", "To avoid an IndexError", "No reason"],
             answer=0, explain="Swapping (r, c) and then later (c, r) again puts both cells back."),
        dict(kind="fill", q="Fill in the transpose swap and the row reversal.",
             code="for r in range(n):\n    for c in range(___, n):\n        matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]\nfor row in matrix:\n    row.___()",
             blanks=["r + 1|r+1", "reverse"], explain="Only swap above the diagonal, then reverse each row in place."),
    ],
    "mg-spiral-read": [
        dict(kind="mcq", q="What do `top, bottom, left, right` describe?",
             options=["The corners of the original grid", "The edges of the part of the grid not yet read", "The current cell", "The output size"],
             answer=1, explain="They are walls around the unread rectangle. Each side you read moves one wall inward."),
        dict(kind="mcq", q="You just read the top row. Which wall moves, and how?",
             options=["top += 1", "bottom -= 1", "left += 1", "right -= 1"],
             answer=0, explain="That row is done, so the top of the unread area moves down by one."),
        dict(kind="mcq", q="Grid [[1, 2, 3]] (one row). After reading the top row and the (empty) right column, why must you check `top <= bottom` before reading the bottom row?",
             options=["Otherwise the only row is read a second time backward", "To avoid an infinite loop", "Python requires it", "It's not needed"],
             answer=0, explain="The top row and the bottom row were the same row. The check sees top > bottom and skips it."),
        dict(kind="fill", q="Fill in the bottom row read.",
             code="if top <= bottom:\n    for c in range(right, ___, -1):\n        out.append(matrix[bottom][c])\n    bottom ___ 1",
             blanks=["left - 1|left-1", "-="], explain="Go right to left down to and including `left`, then move the bottom wall up."),
    ],
    "mg-zero-cross": [
        dict(kind="mcq", q="You zero out a row as soon as you find a 0 in it, then keep scanning. What goes wrong?",
             options=["Nothing", "The new zeros look like original zeros, so they spread too", "It's too slow", "IndexError"],
             answer=1, explain="Later in the scan you can't tell new zeros from old ones, so whole extra rows and columns get wiped."),
        dict(kind="mcq", q="What should the first pass do?",
             options=["Zero everything", "Only record which rows and columns contain a 0", "Count all zeros", "Copy the grid twice"],
             answer=1, explain="Record first, write later. Two sets of indexes are enough."),
        dict(kind="fill", q="Fill in the second pass condition.",
             code="for r in range(rows):\n    for c in range(cols):\n        if r in zero_rows ___ c in zero_cols:\n            matrix[r][c] = 0",
             blanks=["or"], explain="A cell is wiped if its row OR its column had an original 0."),
    ],
    "mg-life-step": [
        dict(kind="mcq", q="Why can't you write each cell's new state as soon as you compute it?",
             options=["Python lists are immutable", "Neighbors computed later would count the new state instead of the old one", "It's slower", "You can"],
             answer=1, explain="All cells must change at once, based on the old board."),
        dict(kind="mcq", q="A cell holds 1 (alive now) and will be alive next tick. Using the spare bit trick, what is stored after the first pass?",
             options=["1", "2", "3", "0"],
             answer=2, explain="Bit 0 = now (1), bit 1 = next (1), so 1 | 2 = 3. Later `>> 1` turns 3 into 1."),
        dict(kind="mcq", q="How do you read a neighbor's OLD state if its bit 1 might already be set?",
             options=["cell % 3", "cell & 1", "cell >> 1", "cell | 1"],
             answer=1, explain="& 1 keeps only bit 0, the current state."),
        dict(kind="fill", q="Fill in the storage and the final shift.",
             code="if (alive and live in (2, 3)) or (not alive and live == 3):\n    board[r][c] ___ 2\n...\nboard[r][c] ___ 1",
             blanks=["|=", ">>="], explain="Set bit 1 to mark the next state, then shift right so it becomes the real value."),
    ],
    "mg-square-counter": [
        dict(kind="mcq", q="Query (5, 5). Which stored point could be the corner diagonally across in an axis-aligned square?",
             options=["(5, 8)", "(7, 8)", "(8, 8)", "(5, 5)"],
             answer=2, explain="A diagonal corner is the same nonzero distance away in x and y: |8 - 5| = |8 - 5| = 3."),
        dict(kind="mcq", q="With query (5, 5) and diagonal (8, 8), where must the other two corners be?",
             options=["(5, 8) and (8, 5)", "(6, 6) and (7, 7)", "(0, 0) and (8, 8)", "Anywhere"],
             answer=0, explain="They share one coordinate with each: (qx, y) and (x, qy)."),
        dict(kind="mcq", q="(5, 8) was added twice and (8, 5) three times; (8, 8) once. How many ways?",
             options=["3", "5", "6", "1"],
             answer=2, explain="Each copy combination is different: 1 x 2 x 3 = 6."),
        dict(kind="fill", q="Fill in the check and the count.",
             code="for (x, y), k in self.counts.items():\n    if abs(x - qx) != abs(y - qy) or x == qx:\n        continue\n    total += k * self.counts.get((qx, ___), 0) * self.counts.get((___, qy), 0)",
             blanks=["y", "x"], explain="The forced corners are (qx, y) and (x, qy)."),
    ],
    "mg-most-collinear": [
        dict(kind="mcq", q="Fix an anchor point A. When are points B and C on the same line through A?",
             options=["When they are the same distance from A", "When the direction from A to B equals the direction from A to C", "When B and C have the same x", "Always"],
             answer=1, explain="Same direction (slope) from the same point means the same line."),
        dict(kind="mcq", q="Why not store the slope as `dy / dx`?",
             options=["Floats can round differently for equal slopes, and dx = 0 divides by zero", "It's slower", "Python doesn't allow it", "It is fine"],
             answer=0, explain="Use the reduced integer pair (dx // g, dy // g) instead: exact and works for vertical lines."),
        dict(kind="mcq", q="(2, 4) and (-1, -2) are the same direction. How do you make their keys equal?",
             options=["Take abs of both", "Divide by the gcd, then flip signs so dx > 0 (or dy > 0 when dx is 0)", "Sort the pair", "Add them"],
             answer=1, explain="gcd turns (2, 4) into (1, 2) and (-1, -2) stays (-1, -2); the sign rule flips it to (1, 2)."),
        dict(kind="fill", q="Fill in the reduction.",
             code="g = ___(dx, dy)\ndx, dy = dx // g, dy // g\nif dx < 0 or (dx == 0 and dy < 0):\n    dx, dy = ___, -dy",
             blanks=["gcd", "-dx"], explain="Reduce by the gcd and normalize the sign so one direction has exactly one key."),
    ],
}

for _p in PROBLEMS:
    _p["learn"] = dict(LEARN[_p["id"]], chunks=_chunks(_p["solution"], CHUNK_PARTS[_p["id"]]))
    if not _p.get("guided"):
        _p["guided"] = GUIDED[_p["id"]]
