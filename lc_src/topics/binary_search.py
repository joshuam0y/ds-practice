"""Patterns: Binary Search."""
from lc_helpers import frame, array, text, hashmap, ints, distinct_ints, word

# ---------- Visualizer traces ----------

EXACT_CODE = """def binary_search(nums, target):
    lo, hi = 0, len(nums) - 1      # search range is nums[lo..hi]
    while lo <= hi:                # range still has at least one value
        mid = (lo + hi) // 2       # middle index, rounded down
        if nums[mid] == target:
            return mid             # found it
        if nums[mid] < target:
            lo = mid + 1           # target is to the right of mid
        else:
            hi = mid - 1           # target is to the left of mid
    return -1                      # range became empty: not there"""


def trace_exact():
    nums, target = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91], 23
    lo, hi = 0, len(nums) - 1
    frames = [frame(f"Sorted list, target {target}. The whole list is still possible, so the window covers lo = 0 to hi = {hi}.",
                    array(nums, "nums", {"lo": lo, "hi": hi}, window=[lo, hi]), line=2,
                    vars={"lo": lo, "hi": hi, "mid": "-", "nums[mid]": "-"})]
    while lo <= hi:
        mid = (lo + hi) // 2
        out = [i for i in range(len(nums)) if i < lo or i > hi]
        if nums[mid] == target:
            frames.append(frame(f"mid = ({lo} + {hi}) // 2 = {mid}. nums[{mid}] = {nums[mid]} equals the target. Return {mid}.",
                                array(nums, "nums", {"lo": lo, "mid": mid, "hi": hi}, highlight=[mid], window=[lo, hi], done=out),
                                text(str(mid), "return"), line=6, vars={"lo": lo, "hi": hi, "mid": mid, "nums[mid]": nums[mid]}))
            return frames
        if nums[mid] < target:
            frames.append(frame(f"mid = ({lo} + {hi}) // 2 = {mid}. nums[{mid}] = {nums[mid]} is smaller than {target}. Everything at or left of mid is too small too (the list is sorted), so throw that half away: lo = {mid + 1}.",
                                array(nums, "nums", {"lo": lo, "mid": mid, "hi": hi}, highlight=[mid], window=[lo, hi], done=out),
                                line=8, vars={"lo": lo, "hi": hi, "mid": mid, "nums[mid]": nums[mid]}))
            lo = mid + 1
        else:
            frames.append(frame(f"mid = ({lo} + {hi}) // 2 = {mid}. nums[{mid}] = {nums[mid]} is bigger than {target}. Everything at or right of mid is too big, so hi = {mid - 1}.",
                                array(nums, "nums", {"lo": lo, "mid": mid, "hi": hi}, highlight=[mid], window=[lo, hi], done=out),
                                line=10, vars={"lo": lo, "hi": hi, "mid": mid, "nums[mid]": nums[mid]}))
            hi = mid - 1
    return frames


LOWER_CODE = """def first_at_least(nums, target):
    lo, hi = 0, len(nums)          # answer is somewhere in 0..len(nums)
    while lo < hi:                 # stop when one candidate is left
        mid = (lo + hi) // 2
        if nums[mid] >= target:    # is mid a "true" position?
            hi = mid               # mid might be the answer: keep it
        else:
            lo = mid + 1           # mid is "false": answer is after it
    return lo                      # first index where nums[i] >= target"""


def trace_lower():
    nums, target = [1, 3, 3, 3, 5, 8, 9], 3
    lo, hi = 0, len(nums)
    frames = [frame(f"Find the FIRST index whose value is >= {target}. Picture each index as false (value too small) or true. "
                    f"The list goes false, false, ..., true, true, so we hunt for the first true. hi starts at len(nums) = {hi}, meaning 'no true at all'.",
                    array(nums, "nums", {"lo": lo}, window=[lo, hi - 1]), text("F T T T T T T", "nums[i] >= 3 ?"),
                    line=2, vars={"lo": lo, "hi": hi, "mid": "-", "nums[mid] >= target": "-"})]
    while lo < hi:
        mid = (lo + hi) // 2
        ok = nums[mid] >= target
        ptrs = {"lo": lo, "mid": mid}
        if hi < len(nums):
            ptrs["hi"] = hi
        if ok:
            frames.append(frame(f"mid = {mid}, nums[{mid}] = {nums[mid]} >= {target} is true. mid could be the first true, so keep it: hi = mid = {mid}. (Not mid - 1, or we might skip the answer.)",
                                array(nums, "nums", ptrs, highlight=[mid], window=[lo, max(lo, hi - 1)]),
                                line=6, vars={"lo": lo, "hi": hi, "mid": mid, "nums[mid] >= target": True}))
            hi = mid
        else:
            frames.append(frame(f"mid = {mid}, nums[{mid}] = {nums[mid]} >= {target} is false. The first true must be after mid: lo = {mid + 1}.",
                                array(nums, "nums", ptrs, highlight=[mid], window=[lo, max(lo, hi - 1)]),
                                line=8, vars={"lo": lo, "hi": hi, "mid": mid, "nums[mid] >= target": False}))
            lo = mid + 1
    frames.append(frame(f"lo == hi == {lo}, so one candidate is left and the loop stops. Return {lo}: the first {target} is at index {lo}. "
                        "Notice the range shrank every step, so the loop could never spin forever.",
                        array(nums, "nums", {"lo": lo}, highlight=[lo]), text(str(lo), "return"),
                        line=9, vars={"lo": lo, "hi": hi, "mid": "-", "nums[mid] >= target": "-"}))
    return frames


ANSWER_CODE = """def min_speed(piles, h):
    lo, hi = 1, max(piles)                 # every possible speed
    while lo < hi:
        mid = (lo + hi) // 2               # candidate speed
        hours = sum((p + mid - 1) // mid for p in piles)
        if hours <= h:                     # fast enough?
            hi = mid                       # yes: try slower (keep mid)
        else:
            lo = mid + 1                   # no: must go faster
    return lo                              # slowest speed that works"""


def trace_answer():
    piles, h = [3, 6, 7, 11], 8
    lo, hi = 1, max(piles)
    speeds = list(range(1, hi + 1))
    frames = [frame(f"We do not search the piles. We search the ANSWER: speeds 1 to {hi}. A speed is 'feasible' if every pile is finished within {h} hours. "
                    "Slow speeds fail, fast speeds pass, so feasibility goes false ... false, true ... true. Find the first true.",
                    array(piles, "piles"), array(speeds, "candidate speeds", {"lo": lo - 1, "hi": hi - 1}, window=[lo - 1, hi - 1]),
                    line=2, vars={"lo": lo, "hi": hi, "speed": "-", "hours": "-", "feasible": "-"})]
    while lo < hi:
        mid = (lo + hi) // 2
        per = [(p + mid - 1) // mid for p in piles]
        hours = sum(per)
        ok = hours <= h
        detail = " + ".join(str(x) for x in per)
        panels = [array(piles, "piles"),
                  array(speeds, "candidate speeds", {"lo": lo - 1, "mid": mid - 1, "hi": hi - 1}, highlight=[mid - 1], window=[lo - 1, hi - 1]),
                  text(f"hours at speed {mid}: {detail} = {hours}", "feasibility check")]
        if ok:
            frames.append(frame(f"Try speed {mid}: {hours} hours <= {h}. Feasible. Maybe a slower speed also works, so keep {mid} and search left: hi = {mid}.",
                                *panels, line=7, vars={"lo": lo, "hi": hi, "speed": mid, "hours": hours, "feasible": True}))
            hi = mid
        else:
            frames.append(frame(f"Try speed {mid}: {hours} hours > {h}. Too slow, and every slower speed is too slow as well. lo = {mid + 1}.",
                                *panels, line=9, vars={"lo": lo, "hi": hi, "speed": mid, "hours": hours, "feasible": False}))
            lo = mid + 1
    frames.append(frame(f"lo == hi == {lo}. Speed {lo} is the slowest feasible speed. We checked only a handful of speeds instead of all {max(piles)}.",
                        array(piles, "piles"), array(speeds, "candidate speeds", {"lo": lo - 1}, highlight=[lo - 1]),
                        text(str(lo), "return"), line=10, vars={"lo": lo, "hi": hi, "speed": "-", "hours": "-", "feasible": "-"}))
    return frames


LESSON = dict(
    title="Binary Search",
    summary="Cut the search space in half with every question you ask. Works on sorted data, and on any yes/no question whose answers flip from 'no' to 'yes' exactly once.",
    signals=[
        "The input is **sorted** (or sorted and then rotated) and you must find a value or a position.",
        "The problem asks for **O(log n)** time. That almost always means binary search.",
        "You are asked for the **minimum** value that works or the **maximum** value that works (smallest speed, least capacity, largest size). That is binary search on the answer.",
        "There is a check `can_do(x)` that is easy to compute, and if it is true for x it is also true for every bigger x (or every smaller x).",
        "A first or last position: 'the first index where...', 'the last time before...', 'where would this be inserted?'.",
    ],
    idea="""Picture guessing a number from 1 to 100. If you ask "is it 50?" and hear "higher", you throw away 1 to 50 in one go. Each question halves what is left, so 100 numbers take at most 7 guesses, and a million take about 20.

Binary search keeps a **range** of positions that could still hold the answer, `lo` to `hi`. Each step looks at the middle position `mid` and asks one question. The answer tells you which half cannot contain the answer, and you throw that half away by moving `lo` or `hi` past `mid`.

**Why sorted matters.** If `nums[mid]` is smaller than the target in a sorted list, every value to the left of `mid` is also smaller. That is what lets you throw away a whole half without looking at it.

**The bigger idea: monotonic yes/no.** "Monotonic" means it only goes one direction. If you can write a function `ok(i)` whose answers look like `False, False, False, True, True, True` across the range, binary search finds the first `True` in O(log n) checks. The range does not have to be an array. It can be "every possible speed from 1 to 10^9". That is called **binary search on the answer**.

### The two templates

**Template 1, exact match.** Use it when you look for a specific value and can stop as soon as you see it. The range is inclusive, `lo..hi`, so the loop runs `while lo <= hi`, and both moves skip `mid` (`lo = mid + 1`, `hi = mid - 1`) because `mid` was already checked.

**Template 2, find the first true (lower bound).** Use it for "first position where...", "smallest value that works", insert positions, and binary search on the answer. The loop runs `while lo < hi`. When `ok(mid)` is true, `mid` might be the answer, so you **keep** it with `hi = mid`. When it is false, `mid` is not the answer, so `lo = mid + 1`. When the loop ends, `lo == hi` is the answer.

### Avoiding infinite loops

An infinite loop happens when a step does not shrink the range. Check this rule: **every branch must make the range smaller.**

- `mid = (lo + hi) // 2` rounds down, so `lo <= mid < hi` whenever `lo < hi`. Then `hi = mid` shrinks the range and `lo = mid + 1` shrinks it too. Safe.
- Danger: writing `lo = mid` with a rounded-down `mid`. With `lo = 3, hi = 4`, `mid = 3`, and `lo = mid` leaves the range unchanged forever. If you need `lo = mid` (searching for the LAST true), round up instead: `mid = (lo + hi + 1) // 2`.
- In Template 1, using `lo = mid` or `hi = mid` (instead of +1/-1) together with `while lo <= hi` also loops forever once `lo == hi`.""",
    template="""# Template 1: exact match. Stop as soon as you find it.
def exact(nums, target):
    lo, hi = 0, len(nums) - 1          # inclusive range: every index is possible
    while lo <= hi:                    # range is not empty yet
        mid = (lo + hi) // 2           # middle, rounded down
        if nums[mid] == target:
            return mid                 # done
        elif nums[mid] < target:
            lo = mid + 1               # mid and everything left of it are too small
        else:
            hi = mid - 1               # mid and everything right of it are too big
    return -1                          # lo passed hi: the value is not in the list


# Template 2: find the first index (or value) where ok(x) is True.
# Requires ok to look like False, False, ..., True, True across the range.
def first_true(lo, hi, ok):
    # lo..hi must contain the answer. Use hi = len(nums) when "none" is possible.
    while lo < hi:                     # more than one candidate left
        mid = (lo + hi) // 2           # rounded down, so lo <= mid < hi
        if ok(mid):
            hi = mid                   # mid works: answer is mid or to its left
        else:
            lo = mid + 1               # mid fails: answer is strictly to its right
    return lo                          # lo == hi: the first True""",
    example=dict(
        title="Slowest eating speed that still finishes in time",
        problem="Piles of `[3, 6, 7, 11]` snacks, `h = 8` hours. Each hour you eat up to `speed` snacks from one pile. What is the smallest speed that finishes everything in 8 hours?",
        walkthrough="""1. **What are we searching?** Not the piles. The answer is a speed between 1 and `max(piles) = 11` (eating faster than the biggest pile never helps).
2. **Is the check monotonic?** If speed `s` finishes in time, any faster speed does too. So `ok(s)` looks like False...False, True...True. Template 2 applies.
3. `lo = 1, hi = 11`. `mid = 6`: hours = 1 + 1 + 2 + 2 = 6 <= 8. Feasible, so keep 6: `hi = 6`.
4. `lo = 1, hi = 6`. `mid = 3`: hours = 1 + 2 + 3 + 4 = 10 > 8. Too slow: `lo = 4`.
5. `lo = 4, hi = 6`. `mid = 5`: hours = 1 + 2 + 2 + 3 = 8 <= 8. Feasible: `hi = 5`.
6. `lo = 4, hi = 5`. `mid = 4`: hours = 1 + 2 + 2 + 3 = 8 <= 8. Feasible: `hi = 4`.
7. `lo == hi == 4`. Answer: **4**.

Four checks instead of eleven. With speeds up to a billion it would be about 30 checks instead of a billion.""",
        visual=2,
    ),
    visuals=[
        dict(title="Template 1: exact match, the window shrinks", code=EXACT_CODE, trace=trace_exact, given=dict(target=23)),
        dict(title="Template 2: first position that is >= target", code=LOWER_CODE, trace=trace_lower, given=dict(target=3)),
        dict(title="Binary search on the answer", code=ANSWER_CODE, trace=trace_answer, given=dict(h=8)),
    ],
    complexity="""- **Time O(log n):** each step halves the range. After k steps there are n / 2^k candidates left, which hits 1 when k = log2(n). For n = 1,000,000 that is about 20 steps.
- **Binary search on the answer:** O(log(range) * cost of one check). For the eating speed problem that is O(n log m), where m is the biggest pile.
- **Space O(1):** just `lo`, `hi` and `mid` (the loop version, not the recursive one).""",
    interview="""Say four things:

1. "The input is sorted (or the check is monotonic), so I can throw away half the range each step."
2. "My range is `lo` to `hi`, and the invariant is that the answer is always inside it." (An **invariant** is a fact that stays true every loop iteration.)
3. "If `mid` works I keep it with `hi = mid`, otherwise `lo = mid + 1`. Both shrink the range, so it terminates."
4. "That's O(log n) time and O(1) space." For search on the answer: "O(n) per check times log of the range."

Then trace a two-element case out loud. Two elements is where off-by-one bugs hide.""",
    mistakes=[
        "Mixing the templates: `while lo < hi` with `hi = mid - 1`, or `while lo <= hi` with `hi = mid`. Pick one template and keep its three lines together.",
        "Writing `lo = mid` with `mid = (lo + hi) // 2`. When `hi = lo + 1` the range never shrinks: infinite loop.",
        "Starting `hi` at `len(nums) - 1` when the answer can be 'after the last element' (insert position). Use `hi = len(nums)`.",
        "On binary search on the answer, picking a range that does not contain the answer (for example `lo = 0` when a speed of 0 would divide by zero).",
        "Forgetting that the check must be monotonic. If `ok` goes True, False, True, binary search gives garbage.",
        "Returning `mid` after a Template 2 loop. The answer is `lo`.",
    ],
    quiz=[
        dict(q="A sorted list has 1,000,000 values. About how many steps does binary search need in the worst case?",
             options=["About 20", "About 1,000", "About 500,000", "About 1,000,000"], answer=0,
             explain="Each step halves the range. 2^20 is about a million, so about 20 halvings get you to one value."),
        dict(q="You use `while lo < hi`, `mid = (lo + hi) // 2`, and `lo = mid` in one branch. What can go wrong?",
             options=["Nothing", "When hi = lo + 1, mid = lo and the range never shrinks: infinite loop", "It skips the answer", "IndexError on the first step"], answer=1,
             explain="Rounding down makes mid equal lo when they are neighbors, so `lo = mid` changes nothing. Use `lo = mid + 1`, or round mid up if you truly need `lo = mid`."),
        dict(q="Which problem is binary search on the answer?",
             options=["Count the vowels in a string", "Find the smallest ship capacity that moves all boxes within d days", "Check if a list has duplicates", "Reverse a linked list"], answer=1,
             explain="'Smallest capacity that works' plus a monotonic check (bigger capacity always works if a smaller one does) is the signal."),
        dict(q="In Template 2 (find first true), `ok(mid)` is True. What do you do?",
             options=["return mid", "lo = mid + 1", "hi = mid", "hi = mid - 1"], answer=2,
             explain="mid works, but an earlier index might work too. Keep mid in the range with `hi = mid` and keep looking left."),
        dict(q="Why do we need `hi = len(nums)` (not `len(nums) - 1`) when finding an insert position?",
             options=["To avoid IndexError", "Because the target might belong after every element, at index len(nums)", "It makes the loop faster", "It does not matter"], answer=1,
             explain="The range must contain every possible answer. If all values are smaller than the target, the answer is len(nums)."),
    ],
    order=["bs-exact-lookup", "bs-insert-slot", "bs-floor-root", "bs-first-last", "bs-grid-lookup", "bs-any-peak",
           "bs-rotated-min", "bs-rotated-find", "bs-snack-speed", "bs-cargo-capacity", "bs-versioned-store", "bs-two-list-median"],
)


# ---------- Generators and helpers ----------

def _gen_exact(r):
    nums = sorted(distinct_ints(r, r.randint(1, 30), -200, 200))
    target = r.choice(nums) if r.random() < 0.6 else r.randint(-210, 210)
    return [nums, target]


def _gen_insert(r):
    nums = sorted(distinct_ints(r, r.randint(1, 30), -100, 100))
    return [nums, r.randint(-110, 110)]


def _gen_range(r):
    nums = sorted(ints(r, r.randint(0, 30), -8, 8))
    return [nums, r.randint(-9, 9)]


def _gen_matrix(r):
    rows, cols = r.randint(1, 5), r.randint(1, 5)
    vals = sorted(distinct_ints(r, rows * cols, -300, 300))
    matrix = [vals[i * cols:(i + 1) * cols] for i in range(rows)]
    target = r.choice(vals) if r.random() < 0.5 else r.randint(-310, 310)
    return [matrix, target]


def _gen_peak(r):
    n = r.randint(1, 25)
    nums = [r.randint(-50, 50)]
    while len(nums) < n:
        x = r.randint(-50, 50)
        if x != nums[-1]:
            nums.append(x)
    return [nums]


def _gen_rot_min(r):
    nums = sorted(distinct_ints(r, r.randint(1, 30), -500, 500))
    k = r.randrange(len(nums))
    return [nums[k:] + nums[:k]]


def _gen_rot_find(r):
    nums = sorted(distinct_ints(r, r.randint(1, 30), -500, 500))
    k = r.randrange(len(nums))
    rot = nums[k:] + nums[:k]
    target = r.choice(rot) if r.random() < 0.6 else r.randint(-510, 510)
    return [rot, target]


def _gen_speed(r):
    piles = [r.randint(1, 60) for _ in range(r.randint(1, 10))]
    return [piles, r.randint(len(piles), len(piles) + 25)]


def _gen_cargo(r):
    w = [r.randint(1, 30) for _ in range(r.randint(1, 15))]
    return [w, r.randint(1, len(w))]


def _gen_timemap(r):
    ops, args = ["VersionStore"], [[]]
    t = 0
    keys = ["a", "b", "cat"]
    for _ in range(r.randint(6, 20)):
        if r.random() < 0.5:
            t += r.randint(1, 4)
            ops.append("set")
            args.append([r.choice(keys), word(r, r.randint(1, 4)), t])
        else:
            ops.append("get")
            args.append([r.choice(keys), r.randint(0, t + 3)])
    return [ops, args]


def _gen_median(r):
    a = sorted(ints(r, r.randint(0, 12), -50, 50))
    b = sorted(ints(r, r.randint(0 if a else 1, 12), -50, 50))
    return [a, b]


PEAK_CHECKER = """def check(args, got, expected):
    nums = args[0]
    if isinstance(got, bool) or not isinstance(got, int):
        return f"Return an index (an int), got {got!r}."
    if not 0 <= got < len(nums):
        return f"{got} is not a valid index for a list of length {len(nums)}."
    left = nums[got - 1] if got > 0 else float('-inf')
    right = nums[got + 1] if got + 1 < len(nums) else float('-inf')
    if nums[got] > left and nums[got] > right:
        return True
    return f"Index {got} holds {nums[got]}, which is not bigger than both neighbors ({left} and {right})."
"""


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="bs-exact-lookup",
        title="Find a Badge Number",
        difficulty="Easy",
        tags=["Binary Search", "Array"],
        statement="""An office keeps its badge numbers in a list `nums`, sorted from smallest to largest, with no repeats. Given a badge number `target`, return the index where it appears, or `-1` if it is not in the list.

Your solution must run in O(log n) time.""",
        fn="find_badge",
        params=[("nums", "List[int]"), ("target", "int")],
        ret="int",
        examples=[
            dict(args=[[-4, 0, 3, 7, 10, 15], 7], explain="7 is at index 3."),
            dict(args=[[-4, 0, 3, 7, 10, 15], 5], explain="5 is not in the list."),
            dict(args=[[9], 9], explain="A one-value list that holds the target."),
        ],
        constraints=["1 <= len(nums) <= 10^4", "-10^4 <= nums[i], target <= 10^4", "All values are distinct and sorted ascending."],
        hints=[
            "A plain loop is O(n). The list is sorted. What can one comparison tell you?",
            "Compare the target with the middle value. Which half can you throw away?",
            "Keep `lo` and `hi`. Loop while `lo <= hi`, and move past `mid` with `mid + 1` or `mid - 1`.",
        ],
        solution="""class Solution:
    def find_badge(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return -1
""",
        walkthrough=[
            ["lo, hi = 0, len(nums) - 1", "The range of indexes that might hold the target. At the start that is the whole list. Both ends are included."],
            ["while lo <= hi:", "While the range has at least one index. When `lo` passes `hi` the range is empty and the target is not there."],
            ["mid = (lo + hi) // 2", "The middle index. `//` is integer division, so it rounds down to a whole index."],
            ["if nums[mid] == target: return mid", "Lucky hit: return the index right away."],
            ["if nums[mid] < target: lo = mid + 1", "The middle value is too small. Because the list is sorted, everything to its left is smaller still, so the target can only be right of `mid`. The `+ 1` skips `mid`, which we already checked."],
            ["else: hi = mid - 1", "The middle value is too big, so the target can only be left of `mid`."],
            ["return -1", "The range became empty without a match."],
        ],
        approach="Template 1 (exact match). Keep an inclusive range `lo..hi`, look at the middle, and discard the half that cannot contain the target. Each step halves the range.",
        complexity=["O(log n)", "O(1)"],
        tests=[
            dict(args=[[5], 3], note="single element, target missing"),
            dict(args=[[1, 2], 2], note="two elements, target is the last one"),
            dict(args=[[1, 2], 1], note="two elements, target is the first one"),
            dict(args=[[1, 3, 5, 7], 0], note="target smaller than everything"),
            dict(args=[[1, 3, 5, 7], 8], note="target bigger than everything"),
            dict(args=[[1, 3, 5, 7], 4], note="target falls in a gap"),
            dict(args=[[-10000, -5, 0, 10000], -10000], note="negative boundary value"),
            dict(args=[list(range(-1000, 1000, 2)), 998], note="long list, target at the end"),
        ],
        gen=_gen_exact,
        brute="""class Solution:
    def find_badge(self, nums, target):
        return nums.index(target) if target in nums else -1
""",
        guided=[
            dict(kind="mcq", q="You check the middle value and it is **smaller** than the target. The list is sorted. What do you know?",
                 options=["The target is left of mid", "The target can only be right of mid", "The target is not in the list", "Nothing yet"],
                 answer=1, explain="Every value left of mid is smaller than nums[mid], which is already too small. So the whole left half (and mid) can be thrown away."),
            dict(kind="mcq", q="Why `lo = mid + 1` instead of `lo = mid`?",
                 options=["It is faster to type", "mid was already checked and is not the target, so skip it. Also `lo = mid` can loop forever", "To avoid negative indexes", "Python requires it"],
                 answer=1, explain="In Template 1 the range is inclusive and mid has been ruled out. Leaving it in means that when lo == hi == mid the range never shrinks."),
            dict(kind="fill", q="Fill in the loop condition and the move when the middle value is too big.",
                 code="while lo ___ hi:\n    mid = (lo + hi) // 2\n    if nums[mid] == target:\n        return mid\n    if nums[mid] < target:\n        lo = mid + 1\n    else:\n        hi = ___",
                 blanks=["<=", "mid-1|mid - 1"], explain="`<=` because a range with one index (lo == hi) still needs checking. `hi = mid - 1` because mid is too big and already ruled out."),
        ],
        mistake_hints={"TLE": "Your loop does not shrink the range. Use `lo = mid + 1` and `hi = mid - 1` with `while lo <= hi`.",
                       "wrong": "Check the loop condition: `while lo < hi` skips the last remaining index. Template 1 needs `lo <= hi`.",
                       "IndexError": "Start with `hi = len(nums) - 1` in Template 1. `len(nums)` is one past the last valid index."},
    ),
    dict(
        id="bs-insert-slot",
        title="Where Does the New Book Go?",
        difficulty="Easy",
        tags=["Binary Search", "Array"],
        statement="""A shelf of books is labeled with distinct numbers in `nums`, sorted ascending. A new book with label `target` arrives.

If `target` is already on the shelf, return its index. Otherwise return the index where it should be inserted so the shelf stays sorted. Run in O(log n) time.""",
        fn="insert_slot",
        params=[("nums", "List[int]"), ("target", "int")],
        ret="int",
        examples=[
            dict(args=[[2, 4, 9, 13], 9], explain="9 is already at index 2."),
            dict(args=[[2, 4, 9, 13], 5], explain="5 belongs between 4 and 9, at index 2."),
            dict(args=[[2, 4, 9, 13], 20], explain="20 is bigger than everything, so it goes at the end, index 4."),
        ],
        constraints=["1 <= len(nums) <= 10^4", "-10^4 <= nums[i], target <= 10^4", "Values are distinct and sorted ascending."],
        hints=[
            "Both cases (found, not found) ask the same question: what is the first index whose value is at least `target`?",
            "That is a 'find the first true' question. Which template fits?",
            "The answer can be `len(nums)`, so start `hi` at `len(nums)`, not `len(nums) - 1`.",
        ],
        solution="""class Solution:
    def insert_slot(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums)
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] >= target:
                hi = mid
            else:
                lo = mid + 1
        return lo
""",
        walkthrough=[
            ["lo, hi = 0, len(nums)", "The answer is somewhere from 0 to len(nums). `len(nums)` is a real possibility: it means 'after the last book'."],
            ["while lo < hi:", "Stop when one candidate is left (lo == hi). That candidate is the answer."],
            ["mid = (lo + hi) // 2", "Rounded down, so mid is always a valid index while lo < hi."],
            ["if nums[mid] >= target: hi = mid", "nums[mid] is big enough. mid could be the first such index, so keep it in the range."],
            ["else: lo = mid + 1", "nums[mid] is too small, so the slot is strictly to the right of mid."],
            ["return lo", "lo == hi: the first index whose value is >= target. That is both 'where it is' and 'where it would go'."],
        ],
        approach="Template 2 (lower bound). The positions where `nums[i] >= target` form a block at the end of the list. Find where that block starts. Python's `bisect_left` does the same thing.",
        complexity=["O(log n)", "O(1)"],
        tests=[
            dict(args=[[5], 5], note="single element equal to target"),
            dict(args=[[5], 1], note="single element, insert before"),
            dict(args=[[5], 9], note="single element, insert after"),
            dict(args=[[1, 3, 5, 6], 0], note="insert at the very front"),
            dict(args=[[1, 3, 5, 6], 7], note="insert at the very end"),
            dict(args=[[-9, -3, 0], -4], note="negatives, insert in the middle"),
            dict(args=[[1, 3], 2], note="two elements, insert between"),
            dict(args=[list(range(0, 2000, 2)), 1001], note="long list, odd target among even values"),
        ],
        gen=_gen_insert,
        brute="""class Solution:
    def insert_slot(self, nums, target):
        for i, x in enumerate(nums):
            if x >= target:
                return i
        return len(nums)
""",
        guided=[
            dict(kind="mcq", q="For `nums = [2, 4, 9, 13]` and `target = 5`, write `nums[i] >= 5` for each index. What pattern do you get?",
                 options=["True, True, False, False", "False, False, True, True", "False, True, False, True", "All False"],
                 answer=1, explain="Sorted data makes the condition flip from False to True exactly once. The answer is where the first True is, index 2."),
            dict(kind="mcq", q="`nums[mid] >= target` is True. Should you set `hi = mid` or `hi = mid - 1`?",
                 options=["`hi = mid`, because mid itself might be the first True", "`hi = mid - 1`, because mid was checked", "Return mid immediately", "Either is fine"],
                 answer=0, explain="We want the FIRST True. mid is True, so it is a candidate. Throwing it away with mid - 1 could lose the answer."),
            dict(kind="fill", q="Fill in the starting `hi` and the loop condition for Template 2.",
                 code="lo, hi = 0, ___\nwhile lo ___ hi:\n    mid = (lo + hi) // 2\n    if nums[mid] >= target:\n        hi = mid\n    else:\n        lo = mid + 1\nreturn lo",
                 blanks=["len(nums)", "<"], explain="hi starts at len(nums) because the answer can be 'after everything'. The loop stops when lo == hi, a single candidate."),
        ],
        mistake_hints={"wrong": "If the target is bigger than everything, the answer is len(nums). Did you start hi at len(nums) - 1?",
                       "TLE": "With `while lo <= hi` and `hi = mid` the loop never ends when lo == hi. Template 2 uses `while lo < hi`."},
    ),
    dict(
        id="bs-floor-root",
        title="Whole-Number Square Root",
        difficulty="Easy",
        tags=["Binary Search", "Math"],
        statement="""Given a non-negative integer `x`, return the largest integer `r` such that `r * r <= x`. In other words, the square root of `x` rounded down.

Do not use `**`, `math.sqrt`, `math.isqrt` or any other built-in root function.""",
        fn="floor_root",
        params=[("x", "int")],
        ret="int",
        examples=[
            dict(args=[16], explain="4 * 4 = 16 exactly."),
            dict(args=[20], explain="4 * 4 = 16 <= 20 but 5 * 5 = 25 > 20, so the answer is 4."),
            dict(args=[1]),
        ],
        constraints=["0 <= x <= 2^31 - 1"],
        hints=[
            "Trying r = 0, 1, 2, ... works but takes about 46,000 steps for big x. The candidates are sorted numbers though.",
            "Ask a yes/no question about a candidate r: is `r * r > x`? How does the answer change as r grows?",
            "Find the first r where `r * r > x`, then subtract 1. Search r in the range 0 to x + 1.",
        ],
        solution="""class Solution:
    def floor_root(self, x: int) -> int:
        lo, hi = 0, x + 1
        while lo < hi:
            mid = (lo + hi) // 2
            if mid * mid > x:
                hi = mid
            else:
                lo = mid + 1
        return lo - 1
""",
        walkthrough=[
            ["lo, hi = 0, x + 1", "We search for the first r with r * r > x. That r is somewhere from 0 to x + 1 (since (x + 1)^2 > x always), so the range contains the answer."],
            ["while lo < hi:", "Template 2: shrink until one candidate is left."],
            ["mid = (lo + hi) // 2", "A candidate root."],
            ["if mid * mid > x: hi = mid", "mid is too big to be the root. It might be the FIRST too-big number, so keep it."],
            ["else: lo = mid + 1", "mid squared still fits, so the first too-big number is after mid."],
            ["return lo - 1", "lo is the first r whose square is too big. The number just before it is the largest r that fits."],
        ],
        approach="Binary search on the answer. `mid * mid > x` is False for small mid and True for big mid, so find the first True with Template 2 and step back one.",
        complexity=["O(log x)", "O(1)"],
        tests=[
            dict(args=[0], note="zero"),
            dict(args=[2], note="smallest non-square above 1"),
            dict(args=[3], note="just below a perfect square"),
            dict(args=[4], note="small perfect square"),
            dict(args=[99], note="just below 100"),
            dict(args=[2147395600], note="46340 squared, a perfect square near the limit"),
            dict(args=[2147395599], note="one below 46340 squared"),
            dict(args=[2147483647], note="largest allowed input"),
        ],
        gen=lambda r: [r.choice([r.randint(0, 200), r.randint(0, 2 ** 31 - 1)])],
        brute="""class Solution:
    def floor_root(self, x):
        import math
        return math.isqrt(x)
""",
        guided=[
            dict(kind="mcq", q="For x = 20, list `r * r > 20` for r = 0, 1, 2, 3, 4, 5, 6. What do you see?",
                 options=["F F F F F T T", "T T T T T F F", "F T F T F T F", "All True"],
                 answer=0, explain="It flips once, at r = 5. That is a 'first true' search. The answer is the one before it, 4."),
            dict(kind="mcq", q="Which range is guaranteed to contain the first r with r * r > x?",
                 options=["1 to x - 1", "0 to x + 1", "0 to x // 2 only", "x to 2x"],
                 answer=1, explain="r = x + 1 always has a square bigger than x, and r = 0 is the smallest candidate. Smaller ranges break for x = 0 or x = 1."),
            dict(kind="fill", q="Fill in the comparison and the return value.",
                 code="lo, hi = 0, x + 1\nwhile lo < hi:\n    mid = (lo + hi) // 2\n    if mid * mid ___ x:\n        hi = mid\n    else:\n        lo = mid + 1\nreturn ___",
                 blanks=[">", "lo-1|lo - 1"], explain="We find the first r that is too big, so the root is the one just before it."),
        ],
        mistake_hints={"TLE": "A loop from 0 upward is too slow for x near 2^31. Binary search the candidate root instead.",
                       "wrong": "Check x = 0 and x = 1. A range like 1..x//2 misses them."},
    ),
    dict(
        id="bs-first-last",
        title="First and Last Sighting",
        difficulty="Medium",
        tags=["Binary Search", "Array"],
        statement="""A bird watcher logs species codes in `nums`, sorted ascending (codes can repeat). Given a code `target`, return `[first, last]`: the first and last index where `target` appears. If it never appears, return `[-1, -1]`.

Run in O(log n) time.""",
        fn="sighting_range",
        params=[("nums", "List[int]"), ("target", "int")],
        ret="List[int]",
        examples=[
            dict(args=[[1, 2, 2, 2, 5, 7], 2], explain="2 appears at indexes 1, 2 and 3."),
            dict(args=[[1, 2, 2, 2, 5, 7], 4], explain="4 never appears."),
            dict(args=[[], 3], explain="An empty log."),
        ],
        constraints=["0 <= len(nums) <= 10^5", "-10^9 <= nums[i], target <= 10^9", "`nums` is sorted ascending."],
        hints=[
            "Finding any copy of the target and walking outward is O(n) in the worst case (every value the same).",
            "Use two separate binary searches.",
            "The first copy is the first index with `nums[i] >= target`. The last copy is one before the first index with `nums[i] > target`.",
        ],
        solution="""class Solution:
    def sighting_range(self, nums: List[int], target: int) -> List[int]:
        def first_index(pred):
            lo, hi = 0, len(nums)
            while lo < hi:
                mid = (lo + hi) // 2
                if pred(nums[mid]):
                    hi = mid
                else:
                    lo = mid + 1
            return lo

        start = first_index(lambda v: v >= target)
        if start == len(nums) or nums[start] != target:
            return [-1, -1]
        end = first_index(lambda v: v > target) - 1
        return [start, end]
""",
        walkthrough=[
            ["def first_index(pred):", "A reusable Template 2: returns the first index where `pred(nums[i])` is True (or len(nums) if none). `pred` is a function we pass in."],
            ["lo, hi = 0, len(nums) / while lo < hi / mid = ...", "The standard lower bound loop."],
            ["if pred(nums[mid]): hi = mid else: lo = mid + 1", "Keep mid when it satisfies the condition, skip past it when it does not."],
            ["start = first_index(lambda v: v >= target)", "The first index whose value is at least target. If target exists, its first copy is here."],
            ["if start == len(nums) or nums[start] != target: return [-1, -1]", "Either every value is smaller, or the first big-enough value is not the target. Either way target is missing."],
            ["end = first_index(lambda v: v > target) - 1", "The first value strictly bigger than target comes right after the last copy, so step back one."],
            ["return [start, end]", "Both ends, found with two O(log n) searches."],
        ],
        approach="Two lower bound searches: one for the first value `>= target`, one for the first value `> target`. The target occupies exactly the indexes between them.",
        complexity=["O(log n)", "O(1)"],
        tests=[
            dict(args=[[4], 4], note="single element that matches"),
            dict(args=[[4], 5], note="single element that does not match"),
            dict(args=[[3, 3, 3, 3], 3], note="every value is the target"),
            dict(args=[[1, 2, 3], 0], note="target below everything"),
            dict(args=[[1, 2, 3], 9], note="target above everything"),
            dict(args=[[1, 1, 2, 2], 1], note="target at the front"),
            dict(args=[[1, 1, 2, 2], 2], note="target at the back"),
            dict(args=[[-5, -5, 0, 0, 0, 8], 0], note="negatives and a middle run"),
            dict(args=[[7] * 1000 + [8] * 1000, 7], note="long run, would be slow for a linear walk"),
        ],
        gen=_gen_range,
        brute="""class Solution:
    def sighting_range(self, nums, target):
        idx = [i for i, v in enumerate(nums) if v == target]
        return [idx[0], idx[-1]] if idx else [-1, -1]
""",
        mistake_hints={"wrong": "Check an empty list and a target that is missing but falls between values. Confirm nums[start] really equals target.",
                       "IndexError": "When the lower bound returns len(nums), do not read nums[start]. Check `start == len(nums)` first."},
    ),
    dict(
        id="bs-grid-lookup",
        title="Look Up a Seat in a Sorted Grid",
        difficulty="Medium",
        tags=["Binary Search", "Matrix"],
        statement="""A stadium stores seat codes in a grid `matrix` with these properties:

- Each row is sorted ascending from left to right.
- The first code of each row is bigger than the last code of the row above.

Return `True` if `target` is in the grid and `False` otherwise, in O(log(rows * cols)) time.""",
        fn="seat_exists",
        params=[("matrix", "List[List[int]]"), ("target", "int")],
        ret="bool",
        examples=[
            dict(args=[[[1, 4, 6], [10, 12, 15], [20, 31, 40]], 12], explain="12 is in the middle row."),
            dict(args=[[[1, 4, 6], [10, 12, 15], [20, 31, 40]], 7], explain="7 would sit between 6 and 10, but it is not there."),
        ],
        constraints=["1 <= rows, cols <= 100", "-10^4 <= matrix[i][j], target <= 10^4"],
        hints=[
            "Read the grid row by row. What does the whole sequence look like?",
            "It is one long sorted list of length rows * cols, just folded into rows.",
            "Binary search an index `k` in 0..rows*cols - 1 and turn it into a cell with `divmod(k, cols)`.",
        ],
        solution="""class Solution:
    def seat_exists(self, matrix: List[List[int]], target: int) -> bool:
        rows, cols = len(matrix), len(matrix[0])
        lo, hi = 0, rows * cols - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            r, c = divmod(mid, cols)
            value = matrix[r][c]
            if value == target:
                return True
            if value < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return False
""",
        walkthrough=[
            ["rows, cols = len(matrix), len(matrix[0])", "Grid size."],
            ["lo, hi = 0, rows * cols - 1", "Pretend the grid is one flat sorted list. These are its first and last positions."],
            ["while lo <= hi: mid = (lo + hi) // 2", "Template 1, since we look for an exact value."],
            ["r, c = divmod(mid, cols)", "Turn the flat position into a row and column. `divmod(a, b)` returns `(a // b, a % b)`. Position 7 in a 3-column grid is row 2, column 1."],
            ["if value == target: return True", "Found it."],
            ["if value < target: lo = mid + 1 else: hi = mid - 1", "Same moves as a normal list search."],
            ["return False", "Range is empty."],
        ],
        approach="Because each row starts after the previous row ends, reading the grid row by row gives one sorted list. Binary search over flat positions and convert each one to (row, col) with divmod.",
        complexity=["O(log(m * n))", "O(1)"],
        tests=[
            dict(args=[[[5]], 5], note="1x1 grid, found"),
            dict(args=[[[5]], 6], note="1x1 grid, missing"),
            dict(args=[[[1, 3, 5, 7]], 7], note="single row, last value"),
            dict(args=[[[1], [3], [5]], 3], note="single column"),
            dict(args=[[[1, 2], [4, 5]], 3], note="missing value between rows"),
            dict(args=[[[1, 2], [4, 5]], 0], note="below the smallest"),
            dict(args=[[[1, 2], [4, 5]], 9], note="above the largest"),
            dict(args=[[[-9, -7], [-3, 0]], -9], note="negatives, first cell"),
        ],
        gen=_gen_matrix,
        brute="""class Solution:
    def seat_exists(self, matrix, target):
        return any(target in row for row in matrix)
""",
        mistake_hints={"IndexError": "Convert with r = k // cols and c = k % cols (divide by the number of COLUMNS).",
                       "wrong": "The last flat index is rows * cols - 1."},
    ),
    dict(
        id="bs-any-peak",
        title="Find Any Summit",
        difficulty="Medium",
        tags=["Binary Search", "Array"],
        statement="""A hiking trail records altitudes in `nums`. Neighboring altitudes are never equal. A **summit** is an index whose altitude is strictly bigger than its neighbors. Pretend there is a bottomless drop (negative infinity) before index 0 and after the last index, so the ends can be summits too.

Return the index of **any** summit. Run in O(log n) time. If several summits exist, any one of them is accepted.""",
        fn="any_summit",
        params=[("nums", "List[int]")],
        ret="int",
        compare="checker",
        checker=PEAK_CHECKER,
        examples=[
            dict(args=[[1, 3, 2, 1]], explain="Index 1 (altitude 3) is a summit."),
            dict(args=[[1, 4, 2, 6, 5]], explain="Index 1 and index 3 are both summits. Either is accepted."),
            dict(args=[[2, 1]], explain="Index 0 is a summit because the drop on its left counts as negative infinity."),
        ],
        constraints=["1 <= len(nums) <= 1000", "-2^31 <= nums[i] <= 2^31 - 1", "nums[i] != nums[i + 1] for every valid i"],
        hints=[
            "The list is not sorted, but you can still throw half away. Look at `nums[mid]` and `nums[mid + 1]`.",
            "If the trail goes UP from mid to mid + 1, keep walking right: you must hit a summit eventually (the right end drops to negative infinity).",
            "Find the first index where `nums[i] > nums[i + 1]` (the trail goes down). Template 2 with `hi = len(nums) - 1`.",
        ],
        solution="""class Solution:
    def any_summit(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] > nums[mid + 1]:
                hi = mid
            else:
                lo = mid + 1
        return lo
""",
        walkthrough=[
            ["lo, hi = 0, len(nums) - 1", "A summit is guaranteed somewhere in the whole list."],
            ["while lo < hi:", "Template 2: keep going until one index is left. Since lo < hi, mid + 1 is always a valid index."],
            ["if nums[mid] > nums[mid + 1]: hi = mid", "The trail goes down after mid. Walking left from mid + 1 keeps climbing until a summit, and mid itself might be one. A summit exists in lo..mid, so keep mid."],
            ["else: lo = mid + 1", "The trail goes up after mid, so mid is not a summit. Walking right from mid + 1 must reach a summit before the drop at the end."],
            ["return lo", "One index left, and the invariant says the range always holds a summit."],
        ],
        approach="Binary search on the slope. If the trail rises after `mid`, a summit is to the right; if it falls, a summit is at `mid` or to the left. The range always contains a summit and halves each step.",
        complexity=["O(log n)", "O(1)"],
        tests=[
            dict(args=[[7]], note="single element is a summit"),
            dict(args=[[1, 2]], note="two elements rising: summit at the end"),
            dict(args=[[2, 1]], note="two elements falling: summit at the start"),
            dict(args=[[1, 2, 3, 4, 5]], note="strictly rising"),
            dict(args=[[5, 4, 3, 2, 1]], note="strictly falling"),
            dict(args=[[-3, -1, -2]], note="negative values"),
            dict(args=[[1, 5, 1, 5, 1, 5, 1]], note="many summits, any is fine"),
            dict(args=[[-2147483648, 2147483647]], note="extreme values"),
        ],
        gen=_gen_peak,
        brute="""class Solution:
    def any_summit(self, nums):
        return nums.index(max(nums))
""",
        mistake_hints={"IndexError": "Only read nums[mid + 1] while lo < hi; then mid < hi, so mid + 1 is valid.",
                       "wrong": "Any summit is accepted, but it must be bigger than BOTH neighbors (the ends count as negative infinity)."},
    ),
    dict(
        id="bs-rotated-min",
        title="Lowest Reading on a Shifted Dial",
        difficulty="Medium",
        tags=["Binary Search", "Array"],
        statement="""A sorted list of distinct readings was **rotated**: some number of values were moved from the front to the back, in order. For example `[1, 3, 5, 8, 9]` rotated by 2 becomes `[5, 8, 9, 1, 3]`. It may also be rotated by 0 (unchanged).

Given the rotated list `nums`, return its smallest value in O(log n) time.""",
        fn="lowest_reading",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[5, 8, 9, 1, 3]], explain="The smallest value is 1, where the rotation 'wraps'."),
            dict(args=[[2, 4, 6, 7]], explain="Not rotated at all, so the first value is the smallest."),
            dict(args=[[3, 1, 2]]),
        ],
        constraints=["1 <= len(nums) <= 5000", "-5000 <= nums[i] <= 5000", "All values are distinct."],
        hints=[
            "The list is two sorted runs. Every value of the first run is bigger than every value of the second run.",
            "Compare `nums[mid]` with the LAST value `nums[-1]`. What does it tell you about which run mid is in?",
            "Find the first index where `nums[i] <= nums[-1]`. That is the start of the second run: the minimum.",
        ],
        solution="""class Solution:
    def lowest_reading(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] > nums[hi]:
                lo = mid + 1
            else:
                hi = mid
        return nums[lo]
""",
        walkthrough=[
            ["lo, hi = 0, len(nums) - 1", "The minimum is somewhere in the whole list."],
            ["while lo < hi:", "Template 2: shrink to a single index."],
            ["mid = (lo + hi) // 2", "Middle of the current range."],
            ["if nums[mid] > nums[hi]: lo = mid + 1", "mid is bigger than the right end, so a 'drop' (the wrap) happens somewhere after mid. The minimum is strictly to the right."],
            ["else: hi = mid", "nums[mid] <= nums[hi] means mid..hi is one sorted piece, so nothing right of mid is smaller than nums[mid]. The minimum is mid or to its left."],
            ["return nums[lo]", "One index left: the minimum. Return the value, not the index."],
        ],
        approach="Compare the middle with the right end of the range. If the middle is bigger, the wrap point (and the minimum) is to its right; otherwise the right part is sorted and the minimum is at mid or left of it.",
        complexity=["O(log n)", "O(1)"],
        tests=[
            dict(args=[[4]], note="single element"),
            dict(args=[[2, 1]], note="two elements, rotated"),
            dict(args=[[1, 2]], note="two elements, not rotated"),
            dict(args=[[1, 2, 3, 4, 5]], note="not rotated"),
            dict(args=[[2, 3, 4, 5, 1]], note="minimum is the last value"),
            dict(args=[[5, 1, 2, 3, 4]], note="minimum is the second value"),
            dict(args=[[-1, -5000, -4000, -10]], note="negative values"),
            dict(args=[list(range(1000, 2000)) + list(range(0, 1000))], note="long list rotated in the middle"),
        ],
        gen=_gen_rot_min,
        brute="""class Solution:
    def lowest_reading(self, nums):
        return min(nums)
""",
        mistake_hints={"wrong": "Compare nums[mid] with nums[hi] (the right end), not nums[lo]. Comparing with the left end fails on a list that is not rotated.",
                       "TLE": "When nums[mid] > nums[hi], use lo = mid + 1, not lo = mid."},
    ),
    dict(
        id="bs-rotated-find",
        title="Search a Shifted Playlist",
        difficulty="Medium",
        tags=["Binary Search", "Array"],
        statement="""A playlist of distinct track ids was sorted ascending and then rotated (some tracks from the front moved to the back, in order). Given the rotated list `nums` and a track id `target`, return the index of `target`, or `-1` if it is not there.

Run in O(log n) time.""",
        fn="find_track",
        params=[("nums", "List[int]"), ("target", "int")],
        ret="int",
        examples=[
            dict(args=[[6, 7, 9, 0, 2, 4], 2], explain="2 is at index 4."),
            dict(args=[[6, 7, 9, 0, 2, 4], 5], explain="5 is not in the playlist."),
            dict(args=[[3], 3]),
        ],
        constraints=["1 <= len(nums) <= 5000", "-10^4 <= nums[i], target <= 10^4", "All values are distinct."],
        hints=[
            "Cut the list at mid. At least one of the two halves is fully sorted. Can you tell which one?",
            "If `nums[lo] <= nums[mid]`, the left half `lo..mid` is sorted. Otherwise the right half is.",
            "For the sorted half you can check in O(1) whether target lies inside its range. If it does, search there; otherwise search the other half.",
        ],
        solution="""class Solution:
    def find_track(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[lo] <= nums[mid]:
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1
                else:
                    lo = mid + 1
            else:
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1
                else:
                    hi = mid - 1
        return -1
""",
        walkthrough=[
            ["lo, hi = 0, len(nums) - 1 / while lo <= hi", "Template 1, because we look for one exact value."],
            ["if nums[mid] == target: return mid", "Found it."],
            ["if nums[lo] <= nums[mid]:", "The left half lo..mid has no wrap inside it, so it is sorted. (`<=` matters when lo == mid.)"],
            ["if nums[lo] <= target < nums[mid]: hi = mid - 1", "Target fits inside the sorted left half's range, so it can only be there."],
            ["else: lo = mid + 1", "Target is outside the left half's range, so it can only be on the right."],
            ["else: (right half mid..hi is sorted)", "The wrap is in the left half, which means mid..hi is sorted."],
            ["if nums[mid] < target <= nums[hi]: lo = mid + 1 else: hi = mid - 1", "Same reasoning with the sorted right half."],
            ["return -1", "Range emptied without a match."],
        ],
        approach="At every step one half of the range is sorted. Check whether the target falls inside that sorted half's value range: if yes, search it, otherwise search the other half. Each step still halves the range.",
        complexity=["O(log n)", "O(1)"],
        tests=[
            dict(args=[[1], 0], note="single element, missing"),
            dict(args=[[3, 1], 1], note="two elements rotated, target second"),
            dict(args=[[3, 1], 3], note="two elements rotated, target first"),
            dict(args=[[1, 3], 3], note="two elements not rotated"),
            dict(args=[[1, 2, 3, 4, 5], 4], note="not rotated at all"),
            dict(args=[[5, 1, 2, 3, 4], 5], note="target is the only value before the wrap"),
            dict(args=[[4, 5, 6, 7, 0, 1, 2], 3], note="missing value inside the range"),
            dict(args=[[-2, -1, -9, -5], -9], note="negatives, target right after the wrap"),
        ],
        gen=_gen_rot_find,
        brute="""class Solution:
    def find_track(self, nums, target):
        return nums.index(target) if target in nums else -1
""",
        mistake_hints={"wrong": "Use `nums[lo] <= nums[mid]` (with <=) to decide the left half is sorted. With < it fails when lo == mid.",
                       "TLE": "Every branch must move lo past mid or hi before mid."},
    ),
    dict(
        id="bs-snack-speed",
        title="Slowest Snacking Speed",
        difficulty="Medium",
        tags=["Binary Search", "Binary Search on Answer"],
        statement="""A panda has piles of snacks, `piles[i]` snacks in pile `i`, and `hours` hours before the zookeeper returns. The panda picks a fixed eating speed `k` (snacks per hour). Each hour it picks one pile and eats `k` snacks from it; if the pile has fewer than `k`, it finishes that pile and waits out the rest of the hour.

Return the smallest integer `k` that lets the panda finish every pile within `hours` hours.""",
        fn="slowest_speed",
        params=[("piles", "List[int]"), ("hours", "int")],
        ret="int",
        examples=[
            dict(args=[[3, 6, 7, 11], 8], explain="At speed 4: 1 + 2 + 2 + 3 = 8 hours. Speed 3 needs 10 hours."),
            dict(args=[[30, 11, 23, 4, 20], 5], explain="Only 5 hours for 5 piles, so each pile must take 1 hour: speed 30."),
            dict(args=[[30, 11, 23, 4, 20], 6]),
        ],
        constraints=["1 <= len(piles) <= hours <= 10^9", "1 <= piles[i] <= 10^9", "len(piles) is at most 10^4"],
        hints=[
            "Given a speed k, can you compute how many hours it takes? A pile of p snacks takes ceil(p / k) hours.",
            "If speed k is fast enough, is k + 1 fast enough? What does that say about the yes/no answers across all speeds?",
            "Binary search the speed between 1 and max(piles) for the first speed that is fast enough.",
        ],
        solution="""class Solution:
    def slowest_speed(self, piles: List[int], hours: int) -> int:
        def hours_needed(k):
            return sum((p + k - 1) // k for p in piles)

        lo, hi = 1, max(piles)
        while lo < hi:
            mid = (lo + hi) // 2
            if hours_needed(mid) <= hours:
                hi = mid
            else:
                lo = mid + 1
        return lo
""",
        walkthrough=[
            ["def hours_needed(k):", "The feasibility check: total hours at speed k."],
            ["return sum((p + k - 1) // k for p in piles)", "`(p + k - 1) // k` is ceil(p / k) using only integers (no float rounding issues). A pile of 7 at speed 3 takes (7 + 2) // 3 = 3 hours."],
            ["lo, hi = 1, max(piles)", "Speed 1 is the slowest possible. Speed max(piles) always works (one hour per pile, and hours >= number of piles). So the answer is in this range."],
            ["while lo < hi: mid = (lo + hi) // 2", "Template 2 over speeds."],
            ["if hours_needed(mid) <= hours: hi = mid", "Fast enough. A slower speed might also work, so keep mid and look left."],
            ["else: lo = mid + 1", "Too slow, and every slower speed is too slow too."],
            ["return lo", "The slowest speed that is fast enough."],
        ],
        approach="Binary search on the answer. Feasibility (hours at speed k <= hours) is False for slow speeds and True for fast ones, so search speeds 1..max(piles) for the first True. Each check costs O(n).",
        complexity=["O(n log m)", "O(1)"],
        tests=[
            dict(args=[[1], 1], note="one tiny pile"),
            dict(args=[[10], 1], note="one pile, one hour"),
            dict(args=[[10], 10], note="one pile, plenty of time: speed 1"),
            dict(args=[[5, 5, 5], 3], note="hours equals number of piles"),
            dict(args=[[5, 5, 5], 100], note="lots of spare time"),
            dict(args=[[1000000000], 2], note="huge pile"),
            dict(args=[[1000000000, 1000000000], 3], note="huge piles, odd split"),
            dict(args=[[2, 2], 3], note="answer is exactly a pile size"),
        ],
        gen=_gen_speed,
        brute="""class Solution:
    def slowest_speed(self, piles, hours):
        # The answer always equals ceil(p / t) for some pile p and some hour count t,
        # so try those candidates from smallest to largest.
        cands = sorted({1} | {-(-p // t) for p in piles for t in range(1, min(hours, p) + 1)})
        for k in cands:
            if sum(-(-p // k) for p in piles) <= hours:
                return k
""",
        mistake_hints={"TLE": "Trying every speed from 1 upward is too slow for piles up to 10^9. Binary search the speed.",
                       "ZeroDivisionError": "Start lo at 1. A speed of 0 divides by zero.",
                       "wrong": "Round hours UP per pile: (p + k - 1) // k. Plain p // k undercounts."},
    ),
    dict(
        id="bs-cargo-capacity",
        title="Smallest Truck for the Week",
        difficulty="Medium",
        tags=["Binary Search", "Binary Search on Answer", "Greedy"],
        statement="""Crates must ship in the given order. `weights[i]` is the weight of crate `i`. Every day one truck takes the next crates in line, as many as fit without going over its capacity (crates cannot be split or reordered).

Return the smallest truck capacity that ships every crate within `days` days.""",
        fn="smallest_capacity",
        params=[("weights", "List[int]"), ("days", "int")],
        ret="int",
        examples=[
            dict(args=[[4, 2, 7, 3, 5, 1], 3], explain="Capacity 9: [4, 2] [7] [3, 5, 1]. Capacity 8 would need 4 days."),
            dict(args=[[5, 5, 5], 1], explain="One day means one truck takes all 15."),
            dict(args=[[1, 2, 3, 1, 1], 4]),
        ],
        constraints=["1 <= days <= len(weights) <= 5 * 10^4", "1 <= weights[i] <= 500"],
        hints=[
            "For a fixed capacity, count the days by loading crates greedily until the next one does not fit.",
            "A bigger truck never needs more days. That is a monotonic check.",
            "The answer is between max(weights) (the heaviest crate must fit) and sum(weights) (everything in one day).",
        ],
        solution="""class Solution:
    def smallest_capacity(self, weights: List[int], days: int) -> int:
        def days_needed(cap):
            used, load = 1, 0
            for w in weights:
                if load + w > cap:
                    used += 1
                    load = 0
                load += w
            return used

        lo, hi = max(weights), sum(weights)
        while lo < hi:
            mid = (lo + hi) // 2
            if days_needed(mid) <= days:
                hi = mid
            else:
                lo = mid + 1
        return lo
""",
        walkthrough=[
            ["def days_needed(cap):", "Feasibility check: how many days does a truck of size `cap` need?"],
            ["used, load = 1, 0", "We are on day 1 with an empty truck."],
            ["if load + w > cap: used += 1; load = 0", "The next crate does not fit, so that truck leaves and a new day starts empty."],
            ["load += w", "Put the crate on today's truck."],
            ["lo, hi = max(weights), sum(weights)", "Below max(weights) the heaviest crate never fits. sum(weights) ships everything in one day. The answer is in between."],
            ["if days_needed(mid) <= days: hi = mid", "Capacity mid is enough. Keep it and try smaller."],
            ["else: lo = mid + 1", "Not enough, and any smaller truck is worse."],
            ["return lo", "The smallest capacity that is enough."],
        ],
        approach="Binary search on the capacity. For a candidate capacity, a greedy pass counts the days. Fewer days as capacity grows makes the check monotonic.",
        complexity=["O(n log(sum))", "O(1)"],
        tests=[
            dict(args=[[7], 1], note="single crate"),
            dict(args=[[3, 3, 3], 3], note="one crate per day"),
            dict(args=[[3, 3, 3], 1], note="everything in one day"),
            dict(args=[[1, 1, 1, 1, 10], 2], note="heavy last crate"),
            dict(args=[[10, 1, 1, 1, 1], 2], note="heavy first crate"),
            dict(args=[[500] * 50, 7], note="all the same, max weights"),
            dict(args=[[2, 9, 2, 9, 2], 3], note="alternating weights"),
            dict(args=[[1] * 2000, 3], note="many light crates"),
        ],
        gen=_gen_cargo,
        brute="""class Solution:
    def smallest_capacity(self, weights, days):
        cap = max(weights)
        while True:
            d, load = 1, 0
            for w in weights:
                if load + w > cap:
                    d += 1
                    load = 0
                load += w
            if d <= days:
                return cap
            cap += 1
""",
        mistake_hints={"wrong": "Start lo at max(weights). With a smaller capacity the heaviest crate never fits and your day count is wrong.",
                       "TLE": "Do not try every capacity one at a time; binary search between max(weights) and sum(weights)."},
    ),
    dict(
        id="bs-versioned-store",
        title="Versioned Settings Store",
        difficulty="Medium",
        tags=["Binary Search", "Design", "Hash Map"],
        statement="""Design a class `VersionStore` that remembers every value a key has had over time.

- `VersionStore()` creates an empty store.
- `set(key, value, timestamp)` records that `key` had `value` starting at `timestamp`. Returns nothing.
- `get(key, timestamp)` returns the value of `key` at time `timestamp`: the value from the latest `set` whose timestamp is `<= timestamp`. If there is none, return the empty string `""`.

Timestamps passed to `set` are strictly increasing across all calls. Make `get` run in O(log n).

Input format: the first list holds method names, the second their arguments. The output lists each call's return value (`None` for the constructor and for `set`).""",
        design="VersionStore",
        starter="""class VersionStore:

    def __init__(self):


    def set(self, key: str, value: str, timestamp: int) -> None:


    def get(self, key: str, timestamp: int) -> str:

""",
        examples=[
            dict(args=[["VersionStore", "set", "get", "get", "set", "get", "get"],
                       [[], ["theme", "dark", 2], ["theme", 1], ["theme", 3], ["theme", "light", 5], ["theme", 4], ["theme", 9]]],
                 explain="Before time 2 there is no value (\"\"). At time 3 and 4 the value is \"dark\". At 9 the latest set (time 5) gives \"light\"."),
            dict(args=[["VersionStore", "get", "set", "get"], [[], ["font", 10], ["font", "serif", 10], ["font", 10]]],
                 explain="A timestamp equal to a set's timestamp counts."),
        ],
        constraints=["1 <= len(key), len(value) <= 100", "1 <= timestamp <= 10^7", "Timestamps in `set` calls are strictly increasing.", "At most 2 * 10^5 calls."],
        hints=[
            "Store each key's history as a list of (timestamp, value). Because timestamps only increase, appending keeps the list sorted.",
            "`get` asks for the LAST entry with time <= timestamp. Turn that into a 'first true' question.",
            "Find the first entry with time > timestamp. The entry right before it is the answer (if it exists).",
        ],
        solution="""class VersionStore:

    def __init__(self):
        self.history = defaultdict(list)

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.history[key].append((timestamp, value))

    def get(self, key: str, timestamp: int) -> str:
        entries = self.history.get(key, [])
        lo, hi = 0, len(entries)
        while lo < hi:
            mid = (lo + hi) // 2
            if entries[mid][0] > timestamp:
                hi = mid
            else:
                lo = mid + 1
        return entries[lo - 1][1] if lo > 0 else ""
""",
        walkthrough=[
            ["self.history = defaultdict(list)", "key -> list of (timestamp, value). `defaultdict(list)` creates an empty list the first time a key is used."],
            ["self.history[key].append((timestamp, value))", "Timestamps only grow, so appending keeps each list sorted by time. No sorting needed."],
            ["entries = self.history.get(key, [])", "`.get` with a default does not create a new entry for an unknown key."],
            ["lo, hi = 0, len(entries)", "Template 2 over positions 0..len(entries)."],
            ["if entries[mid][0] > timestamp: hi = mid", "This entry is in the future, so it might be the first future one. Keep it."],
            ["else: lo = mid + 1", "This entry is at or before the query time, so the first future one is after it."],
            ["return entries[lo - 1][1] if lo > 0 else \"\"", "lo is the first future entry. The one just before it is the latest value at the query time. If lo is 0, nothing was set yet."],
        ],
        approach="A dictionary maps each key to its history, a list of (timestamp, value) that stays sorted because timestamps only grow. `get` binary searches for the first entry later than the query time and returns the one before it.",
        complexity=["O(1) set, O(log n) get", "O(total sets)"],
        tests=[
            dict(args=[["VersionStore", "get"], [[], ["x", 5]]], note="get on an unknown key"),
            dict(args=[["VersionStore", "set", "get"], [[], ["x", "a", 5], ["x", 4]]], note="query before the first set"),
            dict(args=[["VersionStore", "set", "get"], [[], ["x", "a", 5], ["x", 5]]], note="query exactly at the set time"),
            dict(args=[["VersionStore", "set", "set", "get", "get"], [[], ["x", "a", 1], ["y", "b", 2], ["x", 9], ["y", 1]]], note="two keys do not mix"),
            dict(args=[["VersionStore", "set", "set", "set", "get", "get", "get"],
                       [[], ["k", "v1", 1], ["k", "v2", 4], ["k", "v3", 7], ["k", 3], ["k", 4], ["k", 100]]], note="several versions, boundaries"),
            dict(args=[["VersionStore", "set", "set", "get"], [[], ["k", "same", 1], ["k", "same", 2], ["k", 2]]], note="same value set twice"),
        ],
        gen=_gen_timemap,
        brute="""class VersionStore:
    def __init__(self):
        self.log = []

    def set(self, key, value, timestamp):
        self.log.append((key, value, timestamp))

    def get(self, key, timestamp):
        best = ""
        for k, v, t in self.log:
            if k == key and t <= timestamp:
                best = v
        return best
""",
        mistake_hints={"wrong": "Return the LAST entry with time <= query. Check a query exactly equal to a set time and a query before any set.",
                       "KeyError": "Use self.history.get(key, []) so unknown keys return \"\"."},
    ),
    dict(
        id="bs-two-list-median",
        title="Middle Value of Two Sorted Lists",
        difficulty="Hard",
        tags=["Binary Search", "Array", "Divide and Conquer"],
        statement="""Two sorted lists `first` and `second` hold test scores from two classes. Return the median of all the scores together, as a float.

The median of an odd count of values is the middle value after sorting. For an even count it is the average of the two middle values.

Your solution must run in O(log(min(m, n))) time, where m and n are the list lengths.""",
        fn="combined_median",
        params=[("first", "List[int]"), ("second", "List[int]")],
        ret="float",
        compare="float",
        examples=[
            dict(args=[[1, 4], [2]], explain="All scores: [1, 2, 4]. The middle is 2."),
            dict(args=[[1, 3], [2, 8]], explain="All scores: [1, 2, 3, 8]. Middle two are 2 and 3, average 2.5."),
            dict(args=[[], [5, 6, 7]]),
        ],
        constraints=["0 <= m, n <= 1000", "1 <= m + n", "-10^6 <= values <= 10^6", "Both lists are sorted ascending."],
        hints=[
            "Merging both lists is O(m + n). To go faster, think about what the 'left half' of the combined list looks like.",
            "The left half of the combined list is some prefix of `first` plus some prefix of `second`. If you take i values from `first`, you must take half - i from `second`.",
            "A split is correct when the biggest value on the left of each cut is <= the smallest value on the right of the other cut. Binary search i in the shorter list.",
            "Use -inf and inf for cuts at the very start or end of a list.",
        ],
        solution="""class Solution:
    def combined_median(self, first: List[int], second: List[int]) -> float:
        a, b = first, second
        if len(a) > len(b):
            a, b = b, a
        m, n = len(a), len(b)
        half = (m + n + 1) // 2
        lo, hi = 0, m
        while lo <= hi:
            i = (lo + hi) // 2
            j = half - i
            a_left = a[i - 1] if i > 0 else -inf
            a_right = a[i] if i < m else inf
            b_left = b[j - 1] if j > 0 else -inf
            b_right = b[j] if j < n else inf
            if a_left <= b_right and b_left <= a_right:
                if (m + n) % 2 == 1:
                    return float(max(a_left, b_left))
                return (max(a_left, b_left) + min(a_right, b_right)) / 2
            if a_left > b_right:
                hi = i - 1
            else:
                lo = i + 1
        return 0.0
""",
        walkthrough=[
            ["if len(a) > len(b): a, b = b, a", "Search the shorter list. That keeps j = half - i inside b's bounds and gives O(log(min(m, n)))."],
            ["half = (m + n + 1) // 2", "How many values belong in the left half. The + 1 puts the extra value on the left when the total is odd, so the median is the max of the left side."],
            ["lo, hi = 0, m", "i is how many values of `a` go to the left half. It can be anything from 0 to m."],
            ["i = (lo + hi) // 2; j = half - i", "Try a cut in a. The cut in b is forced, because the left half must have exactly `half` values."],
            ["a_left, a_right, b_left, b_right = ...", "The values on each side of both cuts. A cut at the edge has nothing on one side, so use -inf or inf, which never break a comparison."],
            ["if a_left <= b_right and b_left <= a_right:", "Each left side is <= the other right side. Since each list is sorted on its own, this means every left value is <= every right value: a correct split."],
            ["if (m + n) % 2 == 1: return float(max(a_left, b_left))", "Odd total: the median is the biggest value in the left half."],
            ["return (max(a_left, b_left) + min(a_right, b_right)) / 2", "Even total: average the biggest left value and the smallest right value."],
            ["if a_left > b_right: hi = i - 1", "Too many values taken from a (its left side is too big). Take fewer: move the cut left."],
            ["else: lo = i + 1", "b_left > a_right: too few values from a. Move the cut right."],
        ],
        approach="Binary search where to cut the shorter list. The cut in the other list is then fixed so both left parts together hold half the values. Adjust the cut until every left value is <= every right value, then read the median from the four values next to the cuts.",
        complexity=["O(log(min(m, n)))", "O(1)"],
        tests=[
            dict(args=[[], [1]], note="one list empty, single value"),
            dict(args=[[2], []], note="other list empty"),
            dict(args=[[1], [2]], note="one value each, even total"),
            dict(args=[[1, 2], [3, 4]], note="all of first before second"),
            dict(args=[[3, 4], [1, 2]], note="all of second before first"),
            dict(args=[[1, 1, 1], [1, 1]], note="all the same"),
            dict(args=[[-5, -3, -1], [-4, -2]], note="negatives interleaved"),
            dict(args=[[1, 2, 3, 4, 5, 6, 7, 8], [100]], note="very different lengths"),
            dict(args=[[0, 0], [0, 0]], note="zeros, even total"),
        ],
        gen=_gen_median,
        brute="""class Solution:
    def combined_median(self, first, second):
        v = sorted(first + second)
        n = len(v)
        if n % 2:
            return float(v[n // 2])
        return (v[n // 2 - 1] + v[n // 2]) / 2
""",
        mistake_hints={"IndexError": "Binary search the SHORTER list, and use -inf / inf when a cut is at index 0 or at the end.",
                       "wrong": "For an even total, average max(left values) and min(right values). For odd, with half = (m + n + 1) // 2, the median is max(left values)."},
    ),
]


# ---------- Second pass: "Learn this problem" walkthroughs and guided steps for every problem ----------

LEARN = {
    "bs-exact-lookup": dict(
        restate="""You get a sorted list of different numbers and one number to look for. Give back the position (index) where it sits, or -1 if it is not there.

Tiny example: in `[-4, 0, 3, 7, 10, 15]`, the number 7 is at index 3, so the answer is 3.""",
        brute="""Check every position from left to right:

```python
class Solution:
    def find_badge(self, nums: List[int], target: int) -> int:
        for i, x in enumerate(nums):
            if x == target:
                return i
        return -1
```

This is **O(n)**: up to 10^4 checks for the biggest list. That is actually fast enough to pass here, but the problem demands O(log n), and it ignores the most useful fact we were given: the list is **sorted**. Interviewers ask this problem to see whether you use that fact.""",
        insight="""The word **sorted** plus **O(log n)** is the signal. In a sorted list, one comparison with the middle value tells you which half the target must be in, so you can throw the other half away. 10^4 values need at most 14 halvings.

This is exactly **Template 1 (exact match)** from the lesson: inclusive range `lo..hi`, `while lo <= hi`, and move past `mid` with `mid + 1` or `mid - 1`.""",
        trace="""Example 1: `nums = [-4, 0, 3, 7, 10, 15]`, `target = 7`.

| step | lo | hi | mid | nums[mid] | decision |
|---|---|---|---|---|---|
| 1 | 0 | 5 | 2 | 3 | 3 < 7, so the target is right of mid: lo = 3 |
| 2 | 3 | 5 | 4 | 10 | 10 > 7, so the target is left of mid: hi = 3 |
| 3 | 3 | 3 | 3 | 7 | equal: return 3 |""",
        chunks=[
            dict(code="""class Solution:
    def find_badge(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1""",
                 explain="""**Set up the search range.** `lo` and `hi` are the first and last index that could still hold the target. At the start, every index could, so `lo = 0` and `hi = len(nums) - 1` (the last valid index). Both ends are included."""),
            dict(code="""        while lo <= hi:
            mid = (lo + hi) // 2""",
                 explain="""**The loop.** While the range still has at least one index (`lo <= hi`), look at its middle. `//` is integer division, so `mid` is a whole number (rounded down). When `lo` passes `hi`, the range is empty."""),
            dict(code="""            if nums[mid] == target:
                return mid""",
                 explain="""**Found it.** If the middle value is the target, we are done. Return the index, not the value."""),
            dict(code="""            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1""",
                 explain="""**Throw away half.** If the middle value is too small, everything left of it is even smaller (sorted!), so the target can only be to the right: `lo = mid + 1`. Otherwise it is too big and the target can only be to the left: `hi = mid - 1`. The `+ 1` / `- 1` skip `mid` because we already know it is not the target; this also guarantees the range shrinks every loop."""),
            dict(code="""        return -1""",
                 explain="""**Not found.** The range became empty without a match, so the target is not in the list."""),
        ],
    ),
    "bs-insert-slot": dict(
        restate="""Sorted list of different numbers and a new number. If the number is already there, give its index. If not, give the index where you would insert it to keep the list sorted.

Tiny example: `[2, 4, 9, 13]` with 5. It belongs between 4 and 9, so the answer is 2.""",
        brute="""Walk from the left and stop at the first value that is at least the target:

```python
class Solution:
    def insert_slot(self, nums: List[int], target: int) -> int:
        for i, x in enumerate(nums):
            if x >= target:
                return i
        return len(nums)
```

**O(n)**, up to 10^4 steps. Fine in speed for this size, but the problem asks for O(log n), and the list is sorted, which we are wasting.""",
        insight="""Both cases ask the same question: **what is the first index whose value is >= target?** Write `nums[i] >= target` for every i and you get `False, False, ..., True, True`. Finding the first True is **Template 2 (find the first true / lower bound)** from the lesson.

The answer can be `len(nums)` (insert at the end), so the range must include it: `hi = len(nums)`.""",
        trace="""Example 1: `nums = [2, 4, 9, 13]`, `target = 9`.

| step | lo | hi | mid | nums[mid] >= 9? | move |
|---|---|---|---|---|---|
| 1 | 0 | 4 | 2 | 9 >= 9 True | hi = 2 (keep mid) |
| 2 | 0 | 2 | 1 | 4 >= 9 False | lo = 2 |
| 3 | 2 | 2 | - | loop stops (lo == hi) | return 2 |""",
        chunks=[
            dict(code="""class Solution:
    def insert_slot(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums)""",
                 explain="""**Range of possible answers.** The answer can be any index from 0 up to and including `len(nums)` (that last one means 'after every book'). So `hi = len(nums)`, not `len(nums) - 1`."""),
            dict(code="""        while lo < hi:
            mid = (lo + hi) // 2""",
                 explain="""**Loop until one candidate is left.** Template 2 uses `lo < hi`. Because `mid` rounds down, `mid < hi`, so `nums[mid]` is always a valid index."""),
            dict(code="""            if nums[mid] >= target:
                hi = mid
            else:
                lo = mid + 1""",
                 explain="""**Keep or skip mid.** If `nums[mid]` is big enough, mid could be the first such index, so keep it: `hi = mid`. If it is too small, the answer is strictly to the right: `lo = mid + 1`. Both lines shrink the range, so no infinite loop."""),
            dict(code="""        return lo""",
                 explain="""**The answer.** When `lo == hi`, that single index is the first position with a value >= target: where the target is, or where it would go."""),
        ],
    ),
    "bs-floor-root": dict(
        restate="""Given a whole number x (0 or more), find the biggest whole number r with r * r <= x. That is the square root rounded down. No built-in root functions.

Tiny example: x = 20. 4 * 4 = 16 fits, 5 * 5 = 25 is too big, so the answer is 4.""",
        brute="""Try r = 0, 1, 2, ... until the square is too big:

```python
class Solution:
    def floor_root(self, x: int) -> int:
        r = 0
        while (r + 1) * (r + 1) <= x:  # is the next number still small enough?
            r += 1
        return r
```

This takes about sqrt(x) steps. For x near 2^31 that is about 46,000 steps per call: okay-ish, but it is **O(sqrt x)** and does not scale. Binary search needs about 32 steps.""",
        insight="""There is no list here, but the candidates 0, 1, 2, ..., x are in order, and the question `r * r > x` answers `False, False, ..., True, True` as r grows. That is **binary search on the answer** with **Template 2**: find the first r whose square is too big, then step back one.""",
        trace="""Example 2: `x = 20`. Search the first r with r * r > 20 in the range 0..21.

| step | lo | hi | mid | mid * mid > 20? | move |
|---|---|---|---|---|---|
| 1 | 0 | 21 | 10 | 100 > 20 True | hi = 10 |
| 2 | 0 | 10 | 5 | 25 > 20 True | hi = 5 |
| 3 | 0 | 5 | 2 | 4 > 20 False | lo = 3 |
| 4 | 3 | 5 | 4 | 16 > 20 False | lo = 5 |
| 5 | 5 | 5 | - | stop | return 5 - 1 = 4 |""",
        chunks=[
            dict(code="""class Solution:
    def floor_root(self, x: int) -> int:
        lo, hi = 0, x + 1""",
                 explain="""**Range that surely contains the answer.** We look for the first r with `r * r > x`. `r = x + 1` always qualifies (its square is bigger than x), and 0 is the smallest candidate. Using `x + 1` also makes x = 0 and x = 1 work without special cases."""),
            dict(code="""        while lo < hi:
            mid = (lo + hi) // 2""",
                 explain="""**Template 2 loop.** Shrink until one candidate is left. `mid` is a candidate root."""),
            dict(code="""            if mid * mid > x:
                hi = mid
            else:
                lo = mid + 1""",
                 explain="""**The yes/no check.** If mid squared is too big, mid might be the FIRST too-big number, so keep it (`hi = mid`). If it still fits, the first too-big number is after mid (`lo = mid + 1`). Python ints never overflow, so `mid * mid` is safe."""),
            dict(code="""        return lo - 1""",
                 explain="""**Step back one.** `lo` is the first number whose square is too big, so the number just before it is the largest that fits."""),
        ],
    ),
    "bs-first-last": dict(
        restate="""A sorted list where values can repeat, and a target. Return the first and last index where the target appears, or `[-1, -1]` if it is not there.

Tiny example: `[1, 2, 2, 2, 5, 7]` with target 2. The 2s sit at indexes 1, 2, 3, so the answer is `[1, 3]`.""",
        brute="""Scan the whole list and record the first and last match:

```python
class Solution:
    def sighting_range(self, nums: List[int], target: int) -> List[int]:
        idx = []
        for i, v in enumerate(nums):
            if v == target:
                idx.append(i)
        if not idx:
            return [-1, -1]
        return [idx[0], idx[-1]]
```

**O(n)**. A smarter-looking version, 'binary search for any copy, then walk left and right', is still O(n) when every value is the target (10^5 steps of walking).""",
        insight="""Ask two 'first true' questions, each with **Template 2**:

- first index with `nums[i] >= target` (start of the target's block),
- first index with `nums[i] > target` (just after the block).

The last copy is one before the second answer. Writing one helper that takes the condition as a function avoids writing the loop twice.""",
        trace="""Example 1: `nums = [1, 2, 2, 2, 5, 7]`, `target = 2`.

First search (`v >= 2`): lo=0, hi=6 -> mid=3 (2, True) hi=3 -> mid=1 (2, True) hi=1 -> mid=0 (1, False) lo=1 -> stop. **start = 1**, and nums[1] == 2 so the target exists.

Second search (`v > 2`): lo=0, hi=6 -> mid=3 (2, False) lo=4 -> mid=5 (7, True) hi=5 -> mid=4 (5, True) hi=4 -> stop at 4. **end = 4 - 1 = 3**.

Answer `[1, 3]`.""",
        chunks=[
            dict(code="""class Solution:
    def sighting_range(self, nums: List[int], target: int) -> List[int]:
        def first_index(pred):
            lo, hi = 0, len(nums)""",
                 explain="""**A reusable helper.** `first_index(pred)` returns the first index where `pred(nums[i])` is True. `pred` (short for predicate, a function that returns True or False) is passed in, so one loop serves both searches. The range goes up to `len(nums)` meaning 'no such index'."""),
            dict(code="""            while lo < hi:
                mid = (lo + hi) // 2
                if pred(nums[mid]):
                    hi = mid
                else:
                    lo = mid + 1
            return lo""",
                 explain="""**Template 2 inside the helper.** Keep mid when the condition holds, skip past it when it does not. Return `lo` once one candidate is left."""),
            dict(code="""        start = first_index(lambda v: v >= target)
        if start == len(nums) or nums[start] != target:
            return [-1, -1]""",
                 explain="""**Find the first copy.** `lambda v: v >= target` is a tiny inline function. If `start` is `len(nums)` (every value is smaller) or the value there is not the target, the target is missing. Check `start == len(nums)` FIRST so we never read past the end."""),
            dict(code="""        end = first_index(lambda v: v > target) - 1
        return [start, end]""",
                 explain="""**Find the last copy.** The first value strictly bigger than target sits right after the last copy, so subtract 1."""),
        ],
    ),
    "bs-grid-lookup": dict(
        restate="""A grid of numbers where each row is sorted and each row starts after the previous row ends. Is the target in the grid? Answer True or False.

Tiny example: `[[1, 4, 6], [10, 12, 15], [20, 31, 40]]` with 12: yes, it is in the middle row.""",
        brute="""Check every cell:

```python
class Solution:
    def seat_exists(self, matrix: List[List[int]], target: int) -> bool:
        for row in matrix:
            for value in row:
                if value == target:
                    return True
        return False
```

**O(rows * cols)**: up to 100 * 100 = 10^4 checks. A middle ground (binary search for the row, then within the row) is O(log rows + log cols), already optimal, but there is a simpler way to see it.""",
        insight="""Read the grid row by row and you get **one long sorted list** of length rows * cols. So run **Template 1 (exact match)** over flat positions 0..rows*cols - 1 and convert each position to a cell with `divmod(k, cols)`: row = k // cols, column = k % cols.""",
        trace="""Example 1: 3 x 3 grid, target 12. Flat list: `1 4 6 10 12 15 20 31 40`.

| step | lo | hi | mid | (r, c) | value | decision |
|---|---|---|---|---|---|---|
| 1 | 0 | 8 | 4 | (1, 1) | 12 | equal: return True |

Try target 7 for a longer trace: mid 4 (12 > 7) hi = 3; mid 1 (4 < 7) lo = 2; mid 2 (6 < 7) lo = 3; mid 3 (10 > 7) hi = 2; lo > hi, return False.""",
        chunks=[
            dict(code="""class Solution:
    def seat_exists(self, matrix: List[List[int]], target: int) -> bool:
        rows, cols = len(matrix), len(matrix[0])
        lo, hi = 0, rows * cols - 1""",
                 explain="""**Pretend it is flat.** There are `rows * cols` cells; their flat positions are 0 to `rows * cols - 1`. That is our inclusive search range."""),
            dict(code="""        while lo <= hi:
            mid = (lo + hi) // 2
            r, c = divmod(mid, cols)
            value = matrix[r][c]""",
                 explain="""**Middle cell.** `divmod(mid, cols)` returns `(mid // cols, mid % cols)`: how many full rows come before it, and how far into its row it is. Example: position 7 in a 3-column grid is row 2, column 1."""),
            dict(code="""            if value == target:
                return True
            if value < target:
                lo = mid + 1
            else:
                hi = mid - 1""",
                 explain="""**Same moves as a normal list search.** Found, too small (go right), or too big (go left)."""),
            dict(code="""        return False""",
                 explain="""**Range is empty**, so the target is not in the grid."""),
        ],
    ),
    "bs-any-peak": dict(
        restate="""A list of altitudes where neighbors are never equal. Find the index of any 'summit': a value bigger than both neighbors. The spots before the start and after the end count as minus infinity, so an end can be a summit.

Tiny example: `[1, 3, 2, 1]`. Index 1 (value 3) is bigger than 1 and 2, so return 1.""",
        brute="""Check each index against its neighbors, or just return the index of the maximum (the highest point is always a summit):

```python
class Solution:
    def any_summit(self, nums: List[int]) -> int:
        return nums.index(max(nums))
```

**O(n)**, at most 1000 steps here, so it would pass, but the problem asks for O(log n).""",
        insight="""The list is not sorted, but you can still throw half away. Look at the **slope** at mid: compare `nums[mid]` with `nums[mid + 1]`.

- Going **down** (`nums[mid] > nums[mid + 1]`): walking left from mid you either keep climbing to a summit or mid itself is one. A summit exists in `lo..mid`.
- Going **up**: walk right; the trail must come down before the minus-infinity drop at the end, so a summit exists in `mid + 1..hi`.

Phrase it as 'first index where the trail goes down', which is **Template 2**.""",
        trace="""Example 1: `nums = [1, 3, 2, 1]`.

| step | lo | hi | mid | nums[mid] vs nums[mid+1] | move |
|---|---|---|---|---|---|
| 1 | 0 | 3 | 1 | 3 > 2, going down | hi = 1 |
| 2 | 0 | 1 | 0 | 1 < 3, going up | lo = 1 |
| 3 | 1 | 1 | - | stop | return 1 |""",
        chunks=[
            dict(code="""class Solution:
    def any_summit(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1""",
                 explain="""**Range.** Some summit is guaranteed somewhere in the whole list (the maximum is one). The answer is an index, so `hi = len(nums) - 1`."""),
            dict(code="""        while lo < hi:
            mid = (lo + hi) // 2""",
                 explain="""**Template 2 loop.** Because `lo < hi` and mid rounds down, `mid < hi`, so `mid + 1` is always a valid index in the next line."""),
            dict(code="""            if nums[mid] > nums[mid + 1]:
                hi = mid
            else:
                lo = mid + 1""",
                 explain="""**Follow the slope uphill.** Going down after mid: mid might be the summit, keep it. Going up after mid: mid is not a summit, and climbing right is guaranteed to reach one."""),
            dict(code="""        return lo""",
                 explain="""**One index left.** The range always contained a summit, so this index is one."""),
        ],
    ),
    "bs-rotated-min": dict(
        restate="""A sorted list of different numbers was 'rotated': some values from the front were moved to the back. Find the smallest value.

Tiny example: `[5, 8, 9, 1, 3]` was `[1, 3, 5, 8, 9]` rotated. The smallest is 1.""",
        brute="""```python
class Solution:
    def lowest_reading(self, nums: List[int]) -> int:
        best = nums[0]
        for x in nums:
            if x < best:
                best = x
        return best
```

**O(n)**: it looks at every value. It works, but the problem wants O(log n), and the data is almost sorted, which we should use.""",
        insight="""A rotated list is two sorted runs, and every value in the first run is bigger than every value in the second. The minimum is the start of the second run.

Compare `nums[mid]` with the right end `nums[hi]`:
- `nums[mid] > nums[hi]`: the drop is after mid, so the minimum is right of mid.
- otherwise `mid..hi` is sorted, so the minimum is mid or to its left.

That is **Template 2**: `hi = mid` when the minimum could be mid, `lo = mid + 1` otherwise.""",
        trace="""Example 1: `nums = [5, 8, 9, 1, 3]`.

| step | lo | hi | mid | nums[mid] vs nums[hi] | move |
|---|---|---|---|---|---|
| 1 | 0 | 4 | 2 | 9 > 3 | lo = 3 |
| 2 | 3 | 4 | 3 | 1 <= 3 | hi = 3 |
| 3 | 3 | 3 | - | stop | return nums[3] = 1 |""",
        chunks=[
            dict(code="""class Solution:
    def lowest_reading(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1""",
                 explain="""**Range.** The minimum sits at some valid index."""),
            dict(code="""        while lo < hi:
            mid = (lo + hi) // 2""",
                 explain="""**Template 2 loop**, until one index is left."""),
            dict(code="""            if nums[mid] > nums[hi]:
                lo = mid + 1
            else:
                hi = mid""",
                 explain="""**Where is the drop?** If mid is bigger than the right end, the values must 'wrap around' (drop) somewhere after mid, so the minimum is strictly right of mid. Otherwise mid..hi is increasing, so nothing right of mid is smaller than `nums[mid]`; keep mid. We compare with `nums[hi]` (not `nums[lo]`) because that works even when the list is not rotated at all."""),
            dict(code="""        return nums[lo]""",
                 explain="""**Return the value**, not the index."""),
        ],
    ),
    "bs-rotated-find": dict(
        restate="""A sorted list of different numbers was rotated (front part moved to the back). Find the index of a target, or -1.

Tiny example: `[6, 7, 9, 0, 2, 4]` with 2: it is at index 4.""",
        brute="""```python
class Solution:
    def find_track(self, nums: List[int], target: int) -> int:
        for i in range(len(nums)):
            if nums[i] == target:
                return i
        return -1
```

**O(n)**, a full scan. The problem demands O(log n).

Another valid but longer plan: find the rotation point with the 'lowest reading' trick, then do a normal binary search on the correct side. That is O(log n) but two searches.""",
        insight="""Cut the range at mid. **At least one half is fully sorted**, and you can tell which: if `nums[lo] <= nums[mid]`, the left half has no drop in it. For the sorted half you can check in O(1) whether the target's value fits between its ends. If it fits, search there; if not, search the other half.

This is **Template 1 (exact match)** with a smarter 'which half?' decision.""",
        trace="""Example 1: `nums = [6, 7, 9, 0, 2, 4]`, `target = 2`.

| step | lo | hi | mid | nums[mid] | sorted half | target inside it? | move |
|---|---|---|---|---|---|---|---|
| 1 | 0 | 5 | 2 | 9 | left (6 <= 9): 6..9 | 2 not in 6..9 | lo = 3 |
| 2 | 3 | 5 | 4 | 2 | | equal | return 4 |""",
        chunks=[
            dict(code="""class Solution:
    def find_track(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid""",
                 explain="""**Template 1 skeleton.** Inclusive range, look at the middle, return if it matches."""),
            dict(code="""            if nums[lo] <= nums[mid]:
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1
                else:
                    lo = mid + 1""",
                 explain="""**Left half is sorted.** `nums[lo] <= nums[mid]` means there is no drop between lo and mid (the `<=` matters when lo == mid). If the target's value lies in `nums[lo]..nums[mid]` (mid excluded, we already checked it), it can only be on the left. Otherwise it can only be on the right."""),
            dict(code="""            else:
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1
                else:
                    hi = mid - 1""",
                 explain="""**Otherwise the right half is sorted.** The drop is on the left, so mid..hi increases. Same test with its ends."""),
            dict(code="""        return -1""",
                 explain="""**Range is empty:** not found."""),
        ],
    ),
    "bs-snack-speed": dict(
        restate="""Piles of snacks and a number of hours. Pick one eating speed k (snacks per hour); each hour you eat from one pile only. Find the smallest k that finishes all piles in time.

Tiny example: piles `[3, 6, 7, 11]`, 8 hours. Speed 4 takes 1 + 2 + 2 + 3 = 8 hours (fits); speed 3 takes 10 (too slow). Answer 4.""",
        brute="""Try every speed from 1 up and return the first that fits:

```python
class Solution:
    def slowest_speed(self, piles: List[int], hours: int) -> int:
        k = 1
        while True:
            total = 0
            for p in piles:
                total += ceil(p / k)  # hours needed for this pile at speed k
            if total <= hours:
                return k
            k += 1
```

Each check is O(n), and there can be up to 10^9 speeds, so this is **O(n * max(piles))**: 10^4 * 10^9 = 10^13 steps. Far too slow.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""The phrase **'smallest speed that works'** is the signal for **binary search on the answer**. Feasibility is monotonic: if speed k finishes in time, any faster speed does too, so the answers look like False...False, True...True. Use **Template 2** over speeds 1..max(piles) (eating faster than the biggest pile never helps). Each check costs O(n), and we need only about 30 checks.""",
        trace="""Example 1: `piles = [3, 6, 7, 11]`, `hours = 8`.

| step | lo | hi | speed (mid) | hours needed | fits? | move |
|---|---|---|---|---|---|---|
| 1 | 1 | 11 | 6 | 1+1+2+2 = 6 | yes | hi = 6 |
| 2 | 1 | 6 | 3 | 1+2+3+4 = 10 | no | lo = 4 |
| 3 | 4 | 6 | 5 | 1+2+2+3 = 8 | yes | hi = 5 |
| 4 | 4 | 5 | 4 | 1+2+2+3 = 8 | yes | hi = 4 |
| 5 | 4 | 4 | - | - | - | return 4 |""",
        chunks=[
            dict(code="""class Solution:
    def slowest_speed(self, piles: List[int], hours: int) -> int:
        def hours_needed(k):
            return sum((p + k - 1) // k for p in piles)""",
                 explain="""**The feasibility check.** A pile of p snacks at speed k takes ceil(p / k) hours. `(p + k - 1) // k` computes that ceiling with integers only, avoiding float rounding. Example: p = 7, k = 3 gives 9 // 3 = 3 hours."""),
            dict(code="""        lo, hi = 1, max(piles)""",
                 explain="""**Range of possible answers.** Speed 1 is the slowest. Speed `max(piles)` finishes each pile in one hour, which always fits because hours >= number of piles. Starting at 1 (not 0) also avoids dividing by zero."""),
            dict(code="""        while lo < hi:
            mid = (lo + hi) // 2
            if hours_needed(mid) <= hours:
                hi = mid
            else:
                lo = mid + 1""",
                 explain="""**Template 2 over speeds.** Fast enough: keep mid and try slower (`hi = mid`). Too slow: every slower speed is too slow as well (`lo = mid + 1`)."""),
            dict(code="""        return lo""",
                 explain="""**The slowest speed that fits.**"""),
        ],
    ),
    "bs-cargo-capacity": dict(
        restate="""Crates with weights must ship in order. Each day one truck takes the next crates while they fit. Find the smallest truck capacity that ships everything within the given number of days.

Tiny example: `[4, 2, 7, 3, 5, 1]` in 3 days. Capacity 9 works: [4, 2], [7], [3, 5, 1]. Capacity 8 needs 4 days. Answer 9.""",
        brute="""Try capacities from `max(weights)` upward, simulating the days each time:

```python
class Solution:
    def smallest_capacity(self, weights: List[int], days: int) -> int:
        def days_needed(cap):
            used, load = 1, 0
            for w in weights:
                if load + w > cap:  # doesn't fit today, so start a new day
                    used += 1
                    load = 0
                load += w
            return used

        cap = max(weights)  # must at least fit the heaviest item
        while days_needed(cap) > days:
            cap += 1
        return cap
```

Capacities can range up to sum(weights), about 2.5 * 10^7, and each check is O(n) with n up to 5 * 10^4: around 10^12 steps. Too slow.""",
        insight="""**'Smallest capacity that works'** means **binary search on the answer**. A bigger truck never needs more days, so feasibility is monotonic. The answer lies between `max(weights)` (the heaviest crate must fit) and `sum(weights)` (one day for everything). For each candidate, a quick greedy pass counts the days. Use **Template 2**.""",
        trace="""Example 1: `weights = [4, 2, 7, 3, 5, 1]`, `days = 3`. Range 7..22.

| step | lo | hi | cap (mid) | days needed | fits? | move |
|---|---|---|---|---|---|---|
| 1 | 7 | 22 | 14 | [4,2,7] [3,5,1] = 2 | yes | hi = 14 |
| 2 | 7 | 14 | 10 | [4,2] [7,3] [5,1] = 3 | yes | hi = 10 |
| 3 | 7 | 10 | 8 | [4,2] [7] [3,5] [1] = 4 | no | lo = 9 |
| 4 | 9 | 10 | 9 | [4,2] [7] [3,5,1] = 3 | yes | hi = 9 |
| 5 | 9 | 9 | - | - | - | return 9 |""",
        chunks=[
            dict(code="""class Solution:
    def smallest_capacity(self, weights: List[int], days: int) -> int:
        def days_needed(cap):
            used, load = 1, 0""",
                 explain="""**Start the greedy check.** We are on day 1 (`used = 1`) with an empty truck (`load = 0`)."""),
            dict(code="""            for w in weights:
                if load + w > cap:
                    used += 1
                    load = 0
                load += w
            return used""",
                 explain="""**Load crates in order.** If the next crate would overflow today's truck, start a new day with an empty truck. Then put the crate on. Greedy (filling each day as much as possible) is optimal here because crates cannot be reordered."""),
            dict(code="""        lo, hi = max(weights), sum(weights)""",
                 explain="""**Range of answers.** Smaller than the heaviest crate never works; the full sum always works in one day."""),
            dict(code="""        while lo < hi:
            mid = (lo + hi) // 2
            if days_needed(mid) <= days:
                hi = mid
            else:
                lo = mid + 1
        return lo""",
                 explain="""**Template 2 over capacities.** Enough: keep mid and try smaller. Not enough: go bigger. Return the first capacity that is enough."""),
        ],
    ),
    "bs-versioned-store": dict(
        restate="""Build a store where each key keeps a history of values with timestamps. `set` adds a new value at a time; `get(key, t)` returns the value that was current at time t (the latest one set at or before t), or `""` if none.

Tiny example: set theme = dark at time 2, then get theme at time 3 gives "dark"; at time 1 it gives "".""",
        brute="""Store every set in one big list and scan it on each get:

```python
class VersionStore:
    def __init__(self):
        self.log = []  # every set ever made, oldest first

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.log.append((key, value, timestamp))

    def get(self, key: str, timestamp: int) -> str:
        best = ""
        for k, v, t in self.log:  # scans everything
            if k == key and t <= timestamp:
                best = v  # later entries are newer, so keep the last match
        return best
```

Each get is **O(total sets)**. With 2 * 10^5 calls that is up to about 10^10 steps in the worst case. Too slow.""",
        insight="""Timestamps in `set` are **strictly increasing**, so if each key keeps its own list of (timestamp, value), appending keeps the list **sorted by time** for free. Then `get` is a sorted search: the **last** entry with time <= t. Turn 'last' into 'first' with **Template 2**: find the first entry with time > t, and take the one before it.""",
        trace="""Example 1. After `set(theme, dark, 2)` and `set(theme, light, 5)`, history is `[(2, dark), (5, light)]`.

`get(theme, 4)`: lo = 0, hi = 2. mid = 1: time 5 > 4, hi = 1. mid = 0: time 2 <= 4, lo = 1. Stop at lo = 1, return entry 0: **"dark"**.

`get(theme, 9)`: mid = 1: 5 <= 9, lo = 2. Stop at 2, return entry 1: **"light"**.

`get(theme, 1)` (before any set in the example): mid = 0: 2 > 1, hi = 0. lo = 0, so return **""**.""",
        chunks=[
            dict(code="""class VersionStore:

    def __init__(self):
        self.history = defaultdict(list)""",
                 explain="""**State.** A dictionary from key to its list of `(timestamp, value)` pairs. `defaultdict(list)` creates an empty list automatically the first time a key is used."""),
            dict(code="""    def set(self, key: str, value: str, timestamp: int) -> None:
        self.history[key].append((timestamp, value))""",
                 explain="""**set is O(1).** Timestamps only grow, so appending keeps each list sorted by time. No sorting needed."""),
            dict(code="""    def get(self, key: str, timestamp: int) -> str:
        entries = self.history.get(key, [])
        lo, hi = 0, len(entries)""",
                 explain="""**Look up the history.** `.get(key, [])` returns an empty list for unknown keys without adding them. The search range is 0..len(entries), where len(entries) means 'no future entry'."""),
            dict(code="""        while lo < hi:
            mid = (lo + hi) // 2
            if entries[mid][0] > timestamp:
                hi = mid
            else:
                lo = mid + 1""",
                 explain="""**Template 2: first entry in the future.** `entries[mid][0]` is that entry's timestamp. Later than the query: keep it as a candidate. At or before the query: the first future entry is after it."""),
            dict(code="""        return entries[lo - 1][1] if lo > 0 else \"\"""",
                 explain="""**Step back one.** The entry right before the first future one is the latest value at that time. If `lo == 0`, everything is in the future (or the list is empty), so return the empty string."""),
        ],
    ),
    "bs-two-list-median": dict(
        restate="""Two sorted lists. Find the median of all their numbers together (middle value, or the average of the two middle values when the total count is even), as a float.

Tiny example: `[1, 4]` and `[2]` together are `[1, 2, 4]`, so the median is 2.0.""",
        brute="""Merge (or just sort) everything and pick the middle:

```python
class Solution:
    def combined_median(self, first: List[int], second: List[int]) -> float:
        v = sorted(first + second)
        n = len(v)
        if n % 2 == 1:
            return float(v[n // 2])  # odd count: one middle value
        return (v[n // 2 - 1] + v[n // 2]) / 2  # even count: average of the two middle values
```

This is **O((m + n) log(m + n))**, or O(m + n) with a two-pointer merge. That is fast in practice for 2000 values, but the problem asks for **O(log(min(m, n)))**, which needs a different idea.""",
        insight="""The median splits all values into a left half and a right half. The left half is **some prefix of `a`** (say i values) **plus some prefix of `b`** (then it must be `half - i` values, so the halves have the right size). Only i is free, and it can be binary searched:

- the split is right when `a_left <= b_right` and `b_left <= a_right` (each left side is not bigger than the other list's right side);
- if `a_left > b_right`, we took too many from a: move i left; otherwise move i right.

Search i in the **shorter** list. This is a **Template 1** style search (stop when the split is exactly right).""",
        trace="""Example 2: `first = [1, 3]`, `second = [2, 8]`. m = n = 2, half = (4 + 1) // 2 = 2.

| step | lo | hi | i | j | a_left | a_right | b_left | b_right | check |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 2 | 1 | 1 | 1 | 3 | 2 | 8 | 1 <= 8 and 2 <= 3: correct split |

Total is even, so median = (max(1, 2) + min(3, 8)) / 2 = (2 + 3) / 2 = **2.5**.""",
        chunks=[
            dict(code="""class Solution:
    def combined_median(self, first: List[int], second: List[int]) -> float:
        a, b = first, second
        if len(a) > len(b):
            a, b = b, a
        m, n = len(a), len(b)""",
                 explain="""**Search the shorter list.** Swapping makes `a` the shorter one. That keeps `j = half - i` inside b's bounds and makes the search O(log(min(m, n)))."""),
            dict(code="""        half = (m + n + 1) // 2
        lo, hi = 0, m""",
                 explain="""**Size of the left half.** `(m + n + 1) // 2` puts the extra value on the left when the total is odd, so the median is then simply the biggest left value. `i`, the number of values taken from a, can be 0..m."""),
            dict(code="""        while lo <= hi:
            i = (lo + hi) // 2
            j = half - i
            a_left = a[i - 1] if i > 0 else -inf
            a_right = a[i] if i < m else inf
            b_left = b[j - 1] if j > 0 else -inf
            b_right = b[j] if j < n else inf""",
                 explain="""**Try a cut.** i values from a and j from b go left. The four values next to the cuts decide everything. A cut at the very start has nothing on its left, so use minus infinity; a cut at the end uses infinity. Those never break a comparison."""),
            dict(code="""            if a_left <= b_right and b_left <= a_right:
                if (m + n) % 2 == 1:
                    return float(max(a_left, b_left))
                return (max(a_left, b_left) + min(a_right, b_right)) / 2""",
                 explain="""**Correct split.** Each list is sorted on its own, so these two checks mean every left value is <= every right value. Odd total: the median is the biggest left value. Even total: average the biggest left and the smallest right value."""),
            dict(code="""            if a_left > b_right:
                hi = i - 1
            else:
                lo = i + 1
        return 0.0""",
                 explain="""**Fix the cut.** a's left part is too big: take fewer from a. Otherwise b's left part is too big: take more from a. The final `return 0.0` is never reached for valid input; it just keeps the function's return type consistent."""),
        ],
    ),
}


GUIDED = {
    "bs-first-last": [
        dict(kind="mcq", q="You binary search and find SOME index holding the target, then walk left and right to the ends of the block. What is the worst case?",
             options=["O(log n)", "O(n), when almost every value is the target", "O(1)", "O(n log n)"], answer=1,
             explain="The walk can cover the whole list. Two separate binary searches keep it O(log n)."),
        dict(kind="mcq", q="Which question finds the index of the FIRST copy of the target?",
             options=["First index with nums[i] > target", "First index with nums[i] >= target", "Last index with nums[i] < target", "Index of max(nums)"], answer=1,
             explain="Everything before the first copy is smaller, so the first index with a value >= target is the first copy (if the target exists)."),
        dict(kind="mcq", q="The first index with `nums[i] > target` is 4. Where is the last copy of the target?",
             options=["4", "3", "5", "Cannot tell"], answer=1,
             explain="Index 4 is the first value bigger than the target, so the block of copies ends right before it, at 3."),
        dict(kind="fill", q="Fill in the two searches.",
             code="start = first_index(lambda v: v ___ target)\n...\nend = first_index(lambda v: v ___ target) - 1",
             blanks=[">=", ">"], explain="`>=` finds the start of the block, `>` finds the position just after it."),
    ],
    "bs-grid-lookup": [
        dict(kind="mcq", q="If you read the grid row by row, left to right, what do you get?",
             options=["Random order", "One long sorted list", "Sorted rows but no overall order", "A reversed list"], answer=1,
             explain="Each row is sorted and starts after the previous row ends, so the whole reading is sorted."),
        dict(kind="mcq", q="The grid has 4 columns. Which cell is flat position 9?",
             options=["row 1, col 2", "row 2, col 1", "row 9 // 3, col 0", "row 3, col 1"], answer=1,
             explain="row = 9 // 4 = 2 and col = 9 % 4 = 1. Divide by the number of COLUMNS."),
        dict(kind="fill", q="Fill in the range end and the cell conversion.",
             code="lo, hi = 0, rows * cols ___\nwhile lo <= hi:\n    mid = (lo + hi) // 2\n    r, c = divmod(mid, ___)",
             blanks=["-1|- 1", "cols"], explain="The last flat position is rows * cols - 1, and positions convert with divmod by the column count."),
    ],
    "bs-any-peak": [
        dict(kind="mcq", q="nums[mid] < nums[mid + 1] (the trail goes UP after mid). Where is a summit guaranteed?",
             options=["At mid", "Somewhere right of mid", "Somewhere left of mid", "Nowhere"], answer=1,
             explain="Keep climbing right. The trail must come down before the minus infinity at the end, and the turning point is a summit."),
        dict(kind="mcq", q="nums[mid] > nums[mid + 1] (going DOWN after mid). What should the range become?",
             options=["lo = mid + 1", "hi = mid - 1", "hi = mid", "return mid"], answer=2,
             explain="mid itself might be the summit (if its left neighbor is smaller), so keep it with hi = mid."),
        dict(kind="fill", q="Fill in the comparison and the two moves.",
             code="while lo < hi:\n    mid = (lo + hi) // 2\n    if nums[mid] > nums[___]:\n        hi = ___\n    else:\n        lo = mid + 1",
             blanks=["mid+1|mid + 1", "mid"], explain="Compare with the right neighbor. Going down: keep mid. Going up: move past it."),
    ],
    "bs-rotated-min": [
        dict(kind="mcq", q="A rotated sorted list like [5, 8, 9, 1, 3] is made of what?",
             options=["Random values", "Two sorted runs, and every value of the first run is bigger than every value of the second", "One sorted run", "A reversed list"], answer=1,
             explain="The minimum is where the second run starts."),
        dict(kind="mcq", q="nums[mid] = 9 and nums[hi] = 3. Where is the minimum?",
             options=["At mid", "Left of mid", "Strictly right of mid", "At hi only"], answer=2,
             explain="mid is bigger than the right end, so the drop happens after mid."),
        dict(kind="mcq", q="Why compare nums[mid] with nums[hi] instead of nums[lo]?",
             options=["It is faster", "Comparing with the right end also works when the list is not rotated", "nums[lo] might be None", "No reason"], answer=1,
             explain="On [1, 2, 3, 4], nums[lo] <= nums[mid] would push you right, away from the minimum 1. The right-end comparison handles both cases."),
        dict(kind="fill", q="Fill in the condition and the return.",
             code="while lo < hi:\n    mid = (lo + hi) // 2\n    if nums[mid] > nums[___]:\n        lo = mid + 1\n    else:\n        hi = mid\nreturn ___",
             blanks=["hi", "nums[lo]"], explain="Compare with the right end of the range, and return the value at the final index."),
    ],
    "bs-rotated-find": [
        dict(kind="mcq", q="You cut a rotated range at mid. What is always true?",
             options=["Both halves are sorted", "At least one of the two halves is sorted", "Neither half is sorted", "The left half is always sorted"], answer=1,
             explain="There is only one drop point, so it lies in at most one half. The other half is sorted."),
        dict(kind="mcq", q="nums[lo] = 6, nums[mid] = 9, target = 2. What do you do?",
             options=["Search left, since the left half is sorted", "Search right: the left half 6..9 is sorted and 2 is not inside it", "Return -1", "Search both halves"], answer=1,
             explain="6 <= 9 means the left half is sorted and spans 6..9. 2 is outside, so it can only be on the right."),
        dict(kind="fill", q="Fill in the test for 'the left half is sorted' and the range check.",
             code="if nums[lo] ___ nums[mid]:\n    if nums[lo] <= target ___ nums[mid]:\n        hi = mid - 1\n    else:\n        lo = mid + 1",
             blanks=["<=", "<"], explain="`<=` handles lo == mid. The target must be strictly less than nums[mid] because mid was already checked."),
    ],
    "bs-snack-speed": [
        dict(kind="mcq", q="Speed 5 finishes in time. What do you know about speed 6?",
             options=["It might be too slow", "It also finishes in time", "Nothing", "It is the answer"], answer=1,
             explain="Eating faster never takes more hours. So 'fits' goes False...False, True...True as speed grows: binary search on the answer."),
        dict(kind="mcq", q="What range of speeds must you search?",
             options=["0 to sum(piles)", "1 to max(piles)", "1 to hours", "min(piles) to max(piles)"], answer=1,
             explain="0 would divide by zero. max(piles) always works (one hour per pile). Starting at min(piles) can miss answers smaller than the smallest pile."),
        dict(kind="mcq", q="How many hours does a pile of 7 take at speed 3?",
             options=["2", "2.33", "3", "7"], answer=2,
             explain="3 + 3 + 1: three hours. That is ceil(7 / 3) = (7 + 3 - 1) // 3 = 3."),
        dict(kind="fill", q="Fill in the hours formula and the move when the speed fits.",
             code="def hours_needed(k):\n    return sum((p + k - 1) ___ k for p in piles)\n...\nif hours_needed(mid) <= hours:\n    hi = ___\nelse:\n    lo = mid + 1",
             blanks=["//", "mid"], explain="Integer division of (p + k - 1) rounds p / k up. A speed that fits might be the answer, so keep it."),
    ],
    "bs-cargo-capacity": [
        dict(kind="mcq", q="What is the smallest capacity worth trying?",
             options=["1", "max(weights)", "sum(weights) // days", "min(weights)"], answer=1,
             explain="A truck smaller than the heaviest crate can never ship it."),
        dict(kind="mcq", q="For a fixed capacity, how do you count the days?",
             options=["Sort the crates first", "Load crates in order; when the next one does not fit, start a new day", "Divide the total weight by the capacity", "Try every split"], answer=1,
             explain="Crates keep their order, and filling each day as full as possible never hurts. Dividing totals ignores that crates cannot be split."),
        dict(kind="fill", q="Fill in the range and the day counter step.",
             code="lo, hi = max(weights), ___(weights)\n...\nif load + w > cap:\n    used ___ 1\n    load = 0",
             blanks=["sum", "+="], explain="sum(weights) ships everything in one day. A crate that does not fit starts a new day."),
    ],
    "bs-versioned-store": [
        dict(kind="mcq", q="Why is each key's history list always sorted by time without calling sort?",
             options=["Python sorts lists automatically", "Timestamps passed to set strictly increase, so appending keeps the order", "defaultdict sorts its lists", "It is not sorted"], answer=1,
             explain="The statement promises increasing timestamps. Spot those guarantees: they often unlock binary search."),
        dict(kind="mcq", q="get needs the LAST entry with time <= t. How do you phrase that as 'find the first true'?",
             options=["First entry with time >= t", "First entry with time > t, then step back one", "Last entry overall", "First entry with value != \"\""], answer=1,
             explain="Entries with time > t form a block at the end. The entry just before that block is the latest one at or before t."),
        dict(kind="fill", q="Fill in the comparison and the final lookup.",
             code="if entries[mid][0] ___ timestamp:\n    hi = mid\nelse:\n    lo = mid + 1\n...\nreturn entries[___][1] if lo > 0 else \"\"",
             blanks=[">", "lo-1|lo - 1"], explain="Find the first future entry, then use the one right before it."),
    ],
    "bs-two-list-median": [
        dict(kind="mcq", q="The left half of all values (size `half`) takes i values from `a`. How many must it take from `b`?",
             options=["i", "half - i", "n - i", "half + i"], answer=1,
             explain="The two prefixes together must have exactly half values. So once i is chosen, j = half - i is forced."),
        dict(kind="mcq", q="a_left = 9 and b_right = 4. What does that tell you?",
             options=["The split is correct", "Too many values were taken from a: move the cut in a to the left", "Too few values from a: move right", "Swap the lists"], answer=1,
             explain="A left value (9) is bigger than a right value (4), so a contributes too much to the left half. Decrease i."),
        dict(kind="mcq", q="Why binary search over the SHORTER list?",
             options=["It is required by Python", "It keeps j = half - i within the other list's bounds and makes it O(log(min(m, n)))", "Shorter lists are sorted", "To avoid floats"], answer=1,
             explain="If i ranges over a longer list, half - i can go negative."),
        dict(kind="fill", q="Fill in the check for a correct split.",
             code="if a_left <= ___ and b_left <= ___:",
             blanks=["b_right", "a_right"], explain="Each left side must not be bigger than the other list's right side."),
    ],
}

for _p in PROBLEMS:
    _p["learn"] = LEARN[_p["id"]]
    if _p["id"] in GUIDED:
        _p["guided"] = GUIDED[_p["id"]]
