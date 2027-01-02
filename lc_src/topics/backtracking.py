from lc_helpers import frame, array, stack, text, grid, ints, distinct_ints, word

# ---------- Visualizer traces ----------

SUBSETS_CODE = """def subsets(nums):
    result, path = [], []
    def backtrack(start):
        result.append(path[:])          # every path is a subset: save a copy
        for i in range(start, len(nums)):
            path.append(nums[i])        # choose
            backtrack(i + 1)            # explore (only later numbers)
            path.pop()                  # un-choose
    backtrack(0)
    return result"""


def trace_subsets():
    nums = [1, 2, 3]
    result, path, frames = [], [], []

    def snap(note, line, start, i=None):
        ptr = {"start": start} if start < len(nums) else {}
        if i is not None:
            ptr["i"] = i
        frames.append(frame(note, array(nums, "nums", ptr, highlight=[i] if i is not None else []),
                            stack(path, "path (current choices)"), text(", ".join(str(r) for r in result) or "(none yet)", "result"),
                            line=line, vars={"start": start, "i": "-" if i is None else i, "path": str(path), "found": len(result)}))

    def backtrack(start):
        result.append(path[:])
        snap(f"Save a copy of the current path {path} as a subset.", 4, start)
        for i in range(start, len(nums)):
            path.append(nums[i])
            snap(f"Choose nums[{i}] = {nums[i]}. Path grows to {path}. Explore with start = {i + 1}.", 6, start, i)
            backtrack(i + 1)
            path.pop()
            snap(f"Back from exploring. Un-choose {nums[i]}, path shrinks to {path}.", 8, start, i)

    snap("Start with an empty path. backtrack(0) may use any number.", 2, 0)
    backtrack(0)
    frames.append(frame(f"Done: {len(result)} subsets, which is 2^3 = 8.", array(nums, "nums"), stack(path, "path (current choices)"),
                        text(", ".join(str(r) for r in result), "result"), line=10,
                        vars={"start": "-", "i": "-", "path": str(path), "found": len(result)}))
    return frames


COMBO_CODE = """def combo_sum(candidates, target):
    candidates.sort()                       # sorted, so we can stop early
    result, path = [], []
    def backtrack(start, remain):
        if remain == 0:
            result.append(path[:])          # exact hit: save it
            return
        for i in range(start, len(candidates)):
            if candidates[i] > remain:
                break                       # prune: the rest are bigger too
            path.append(candidates[i])      # choose
            backtrack(i, remain - candidates[i])   # explore (i, not i + 1: reuse allowed)
            path.pop()                      # un-choose
    backtrack(0, target)
    return result"""


def trace_combo():
    cands, target = [2, 3, 6, 7], 7
    result, path, frames = [], [], []

    def snap(note, line, start, remain, i=None):
        ptr = {"i": i} if i is not None else {}
        frames.append(frame(note, array(cands, "candidates (sorted)", ptr, highlight=[i] if i is not None else [],
                                        done=list(range(start))),
                            stack(path, "path"), text(", ".join(str(r) for r in result) or "(none yet)", "result"),
                            line=line, vars={"start": start, "remain": remain, "i": "-" if i is None else i, "path": str(path)}))

    def backtrack(start, remain):
        if remain == 0:
            result.append(path[:])
            snap(f"remain is 0: {path} adds up to {target}. Save it and return.", 6, start, remain)
            return
        for i in range(start, len(cands)):
            if cands[i] > remain:
                snap(f"{cands[i]} > remain {remain}. Every later candidate is bigger too, so break (prune this whole branch).", 10, start, remain, i)
                break
            path.append(cands[i])
            snap(f"Choose {cands[i]}. Path {path}, remain {remain - cands[i]}.", 11, start, remain - cands[i], i)
            backtrack(i, remain - cands[i])
            path.pop()
            snap(f"Un-choose {cands[i]}. Path back to {path}.", 13, start, remain, i)

    snap(f"Sorted candidates, target {target}. Gray cells are ones this call may not use (to avoid repeats in a different order).", 2, 0, target)
    backtrack(0, target)
    frames.append(frame(f"Done. Combinations: {result}.", array(cands, "candidates (sorted)"), stack(path, "path"),
                        text(", ".join(str(r) for r in result), "result"), line=15,
                        vars={"start": "-", "remain": "-", "i": "-", "path": str(path)}))
    return frames


LESSON = dict(
    title="Backtracking",
    summary="Build answers one choice at a time, explore what follows each choice, then undo it and try the next. It is a systematic way to list every subset, permutation, or arrangement that fits the rules.",
    signals=[
        "The statement says **all** possible subsets, combinations, permutations, partitions, or arrangements.",
        "Return **every** way to do something (not just how many, and not just the best).",
        "Input sizes are tiny (n <= 10 to 20), which hints that exponential time is expected.",
        "Placing items under constraints: queens on a board, a word traced through a grid, a sudoku.",
        "You would naturally solve it by hand with 'try this, and if it fails, go back and try something else'.",
    ],
    idea="""Picture every answer as a sequence of **choices**. All the possible choice sequences form a **decision tree**: the root is "nothing chosen yet", each edge is one choice, and each leaf is a complete candidate.

Backtracking walks that tree with depth-first search (go as deep as possible first) using one shared list called `path`:

1. **Choose**: append an option to `path`.
2. **Explore**: recurse to make the remaining choices.
3. **Un-choose**: pop it off `path`, so the next option starts from a clean state.

Because the same `path` list is reused, when you find a complete answer you must save a **copy** (`path[:]`), not `path` itself.

### Pruning

**Pruning** means stopping early when the current path can't possibly lead to a valid answer (the sum is already too big, two queens attack each other). It skips whole subtrees and is what makes backtracking fast enough.

### Avoiding duplicates

- To make **combinations** (order doesn't matter), pass a `start` index and only pick from `start` onward. Then `[1, 2]` and `[2, 1]` can't both appear.
- When the input has **repeated values**, sort it first and skip a value equal to the one just before it at the same level: `if i > start and nums[i] == nums[i - 1]: continue`.
- For **permutations** (order matters), loop over everything and keep a `used` set instead of a start index.""",
    template="""def backtracking_template(nums):
    result = []                         # all complete answers
    path = []                           # the choices made so far (shared, reused)

    def backtrack(start):               # start: first index we may still choose
        if is_complete(path):           # base case: a full answer
            result.append(path[:])      # save a COPY; path keeps changing
            return
        for i in range(start, len(nums)):
            if not is_valid(nums[i], path):
                continue                # prune: this choice can't work
            path.append(nums[i])        # 1. choose
            backtrack(i + 1)            # 2. explore the rest (i + 1: no reuse)
            path.pop()                  # 3. un-choose, restore the state

    backtrack(0)
    return result""",
    example=dict(
        title="All subsets of [1, 2, 3]",
        problem="List every subset of `[1, 2, 3]` (8 of them, including the empty set).",
        walkthrough="""1. `path = []`. Save `[]`. Loop from index 0.
2. Choose 1: `path = [1]`. Recurse with start 1. Save `[1]`.
3. Choose 2: `path = [1, 2]`. Save `[1, 2]`. Choose 3: save `[1, 2, 3]`. No numbers left, return. Pop 3, back to `[1, 2]`. Loop ends, pop 2.
4. Back at `[1]`, try 3: save `[1, 3]`. Pop 3, loop ends, pop 1.
5. Back at `[]`, choose 2: save `[2]`, then `[2, 3]`. Pop, pop.
6. Choose 3: save `[3]`. Pop.
7. Result: `[], [1], [1,2], [1,2,3], [1,3], [2], [2,3], [3]`.

Notice that `start` means we never pick a number that comes before one we already picked. That is why `[2, 1]` never shows up as a second copy of `[1, 2]`.""",
        visual=0,
    ),
    visuals=[
        dict(title="Subsets: the path grows and shrinks", code=SUBSETS_CODE, trace=trace_subsets),
        dict(title="Combination sum with pruning", code=COMBO_CODE, trace=trace_combo, given=dict(target=7)),
    ],
    complexity="""Backtracking is exponential because the answers themselves are exponential in number:

| Problem | Number of answers | Time |
| --- | --- | --- |
| Subsets of n items | 2^n | O(n * 2^n) |
| Permutations of n items | n! | O(n * n!) |
| Combinations of k from n | C(n, k) | O(k * C(n, k)) |

The extra factor n (or k) is the cost of copying each answer. Space is O(n) for the path and the recursion depth, not counting the output.

Pruning does not change the worst case on paper, but in practice it removes most of the tree.""",
    interview="""1. "The problem asks for all X, so I'll use backtracking: build each answer choice by choice."
2. Describe the tree: "At each step I choose the next number from index start onward."
3. State the base case and pruning: "When the sum hits the target I save a copy; if a candidate is bigger than what's left I stop, since the list is sorted."
4. Complexity: "There are up to 2^n subsets and copying each is O(n), so O(n * 2^n). The recursion depth is n."

Draw the first two levels of the decision tree on the whiteboard before coding.""",
    mistakes=[
        "Appending `path` instead of `path[:]` (or `list(path)`). Every saved answer then points at the same list, which ends up empty.",
        "Forgetting to `pop()` after the recursive call, so choices leak into other branches.",
        "Using `i + 1` when the same element may be reused (or `i` when it may not).",
        "Skipping duplicates with `i > 0` instead of `i > start`, which wrongly skips the first copy at a deeper level.",
        "Forgetting to sort before the duplicate skip or the `break` prune. Both only work on sorted input.",
        "Using `start` for permutations. Permutations need every unused element at each level, so track `used` instead.",
    ],
    quiz=[
        dict(q="Why do we save `path[:]` instead of `path`?",
             options=["It is faster", "path is a shared list that keeps changing; we need a snapshot", "Lists can't be appended to lists", "To sort the answer"],
             answer=1, explain="All recursive calls share one list. Appending it stores a reference, so later pops would change the saved answer."),
        dict(q="In subsets/combinations, what does passing `start = i + 1` prevent?",
             options=["Infinite recursion only", "The same set appearing twice in a different order", "Using negative numbers", "Stack overflow"],
             answer=1, explain="Only picking later indexes means every set is built in index order exactly once."),
        dict(q="Input `[1, 2, 2]`, subsets without duplicates. After sorting, which skip rule is right?",
             options=["`if i > 0 and nums[i] == nums[i - 1]: continue`", "`if i > start and nums[i] == nums[i - 1]: continue`", "`if nums[i] in path: continue`", "No skip, use a set of results"],
             answer=1, explain="We only skip a repeated value at the same level of the tree (same start). With i > 0 you'd never build [2, 2]."),
        dict(q="How many permutations does `[1, 2, 3, 4]` have?",
             options=["16", "24", "10", "4"], answer=1, explain="4! = 4 * 3 * 2 * 1 = 24."),
    ],
    order=["bt-all-subsets", "bt-choose-k", "bt-all-orderings", "bt-phone-words", "bt-coin-combos", "bt-subsets-dupes",
           "bt-combo-once", "bt-grid-word", "bt-palindrome-cuts", "bt-queens-count", "bt-queens-boards"],
)


# ---------- Generators ----------

def _gen_combo(r):
    c = sorted(r.sample(range(2, 15), r.randint(1, 5)))
    return [c, r.randint(1, 20)]


def _gen_grid_word(r):
    rows, cols = r.randint(1, 4), r.randint(1, 4)
    board = [[r.choice("ABC") for _ in range(cols)] for _ in range(rows)]
    if r.random() < 0.6:
        # walk a random path to make a word that exists
        rr, cc = r.randrange(rows), r.randrange(cols)
        seen, w = {(rr, cc)}, board[rr][cc]
        for _ in range(r.randint(0, 5)):
            nb = [(rr + a, cc + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if 0 <= rr + a < rows and 0 <= cc + b < cols and (rr + a, cc + b) not in seen]
            if not nb:
                break
            rr, cc = r.choice(nb)
            seen.add((rr, cc))
            w += board[rr][cc]
    else:
        w = word(r, r.randint(1, 6), "ABC")
    return [board, w]


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="bt-all-subsets",
        title="Every Possible Pizza Topping Set",
        difficulty="Medium",
        tags=["Backtracking", "Array"],
        statement="""A pizza shop labels its toppings with distinct integers in `toppings`. Return **every** possible set of toppings (including no toppings at all). Each set is a list.

Return the sets in any order, and the toppings inside a set in any order. No set may appear twice.""",
        fn="all_sets",
        params=[("toppings", "List[int]")],
        ret="List[List[int]]",
        compare="unordered_nested",
        examples=[
            dict(args=[[1, 2, 3]], explain="8 sets: [], [1], [2], [3], [1,2], [1,3], [2,3], [1,2,3]."),
            dict(args=[[5]], explain="Either no topping or just 5."),
        ],
        constraints=["1 <= len(toppings) <= 10", "-10 <= toppings[i] <= 10", "All values are distinct."],
        hints=[
            "For each topping there are two possibilities: in the set or not. How many sets is that?",
            "Build sets one topping at a time. After choosing a topping, only consider toppings that come after it in the list.",
            "Every path you build is a valid set, so save a copy at the start of every call, then loop from `start`, choose, recurse with `i + 1`, and pop.",
        ],
        solution="""class Solution:
    def all_sets(self, toppings: List[int]) -> List[List[int]]:
        result, path = [], []

        def backtrack(start):
            result.append(path[:])
            for i in range(start, len(toppings)):
                path.append(toppings[i])
                backtrack(i + 1)
                path.pop()

        backtrack(0)
        return result
""",
        walkthrough=[
            ["result, path = [], []", "`result` collects every set. `path` is the set we are building right now, shared by all calls."],
            ["def backtrack(start):", "A nested function so it can see `result`, `path` and `toppings` without passing them. `start` is the first index we may still pick."],
            ["result.append(path[:])", "Every partial path is already a valid set, so save it right away. `path[:]` makes a copy; without it, later pops would empty the saved set."],
            ["for i in range(start, len(toppings)):", "Try each remaining topping as the next one. Starting at `start` means we only add toppings that come later, so [1, 2] can't reappear as [2, 1]."],
            ["path.append(toppings[i])", "Choose this topping."],
            ["backtrack(i + 1)", "Explore every set that contains the current path plus later toppings."],
            ["path.pop()", "Un-choose it, so the next loop iteration starts from the same path as before."],
            ["backtrack(0); return result", "Kick off with nothing chosen. After it returns, `result` holds all 2^n sets."],
        ],
        approach="Backtracking where every node of the decision tree is an answer: save the path at the top of each call, then extend it with each later element.",
        complexity=["O(n * 2^n)", "O(n) besides the output"],
        tests=[
            dict(args=[[0]], note="single element zero"),
            dict(args=[[-1, 1]], note="two elements, one negative"),
            dict(args=[[3, 1, 2]], note="unsorted input"),
            dict(args=[[4, 5, 6, 7]], note="four elements, 16 sets"),
            dict(args=[[-10, 10]], note="boundary values"),
            dict(args=[[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]], note="largest size, 1024 sets"),
            dict(args=[[9, -3, 0]], note="mixed signs with zero"),
            dict(args=[[2, 4, 6, 8, 10]], note="five elements"),
        ],
        gen=lambda r: [distinct_ints(r, r.randint(1, 7), -10, 10)],
        brute="""class Solution:
    def all_sets(self, toppings):
        n = len(toppings)
        return [[toppings[i] for i in range(n) if mask >> i & 1] for mask in range(1 << n)]
""",
        guided=[
            dict(kind="mcq", q="How many sets does a list of n distinct toppings have?",
                 options=["n", "n^2", "2^n", "n!"], answer=2,
                 explain="Each topping is either in or out: 2 choices, n times. That is why the time is exponential no matter what."),
            dict(kind="mcq", q="You have chosen `[1]` from `[1, 2, 3]`. Which toppings should the next call be allowed to pick?",
                 options=["1, 2 and 3", "2 and 3 only", "Only 2", "None"], answer=1,
                 explain="Only toppings after the last chosen index. Allowing earlier ones would build [2, 1] as a repeat of [1, 2]."),
            dict(kind="fill", q="Fill in the choose, explore, un-choose steps.",
                 code="for i in range(start, len(toppings)):\n    path.___(toppings[i])\n    backtrack(___)\n    path.___()",
                 blanks=["append", "i + 1|i+1", "pop"],
                 explain="Append the choice, recurse on later indexes, then pop to restore the path."),
        ],
        mistake_hints={"wrong": "If your sets come out empty, you appended `path` instead of a copy `path[:]`. If you get repeats, recurse with i + 1, not start + 1.",
                       "RecursionError": "Recurse with i + 1 so each call has fewer choices, and make sure the loop starts at `start`."},
    ),
    dict(
        id="bt-choose-k",
        title="Pick a Study Group of K",
        difficulty="Medium",
        tags=["Backtracking", "Combinatorics"],
        statement="""Students are numbered `1` to `n`. Return every way to choose a study group of exactly `k` students. A group is a list of student numbers; order inside a group doesn't matter, so `[1, 2]` and `[2, 1]` are the same group and must appear only once.

Return the groups in any order.""",
        fn="study_groups",
        params=[("n", "int"), ("k", "int")],
        ret="List[List[int]]",
        compare="unordered_nested",
        examples=[
            dict(args=[4, 2], explain="C(4, 2) = 6 groups: [1,2], [1,3], [1,4], [2,3], [2,4], [3,4]."),
            dict(args=[3, 3], explain="Only one group: everyone."),
        ],
        constraints=["1 <= n <= 12", "1 <= k <= n"],
        hints=[
            "This is like the subsets problem, but you only keep sets of one size.",
            "Stop and save when the path has k numbers. Don't go deeper than that.",
            "Pruning: if fewer numbers remain than you still need, stop the loop early. The loop can end at `n - (k - len(path)) + 1`.",
        ],
        solution="""class Solution:
    def study_groups(self, n: int, k: int) -> List[List[int]]:
        result, path = [], []

        def backtrack(start):
            if len(path) == k:
                result.append(path[:])
                return
            need = k - len(path)
            for x in range(start, n - need + 2):
                path.append(x)
                backtrack(x + 1)
                path.pop()

        backtrack(1)
        return result
""",
        walkthrough=[
            ["result, path = [], []", "All groups found, and the group being built."],
            ["if len(path) == k: result.append(path[:]); return", "Base case: the group is full. Save a copy and stop going deeper."],
            ["need = k - len(path)", "How many more students we still have to pick."],
            ["for x in range(start, n - need + 2):", "Try each student from `start` on. Pruning: if we pick x, the students x..n must still hold `need` people, so x can be at most n - need + 1. `range` stops before its end, hence + 2."],
            ["path.append(x)", "Choose student x."],
            ["backtrack(x + 1)", "Pick the rest from students after x, so each group is built in increasing order exactly once."],
            ["path.pop()", "Un-choose x before trying the next student."],
            ["backtrack(1)", "Students are numbered from 1."],
        ],
        approach="Backtracking with a start index and a size-k base case, plus a prune that stops the loop when not enough numbers remain.",
        complexity=["O(k * C(n, k))", "O(k) besides the output"],
        tests=[
            dict(args=[1, 1], note="smallest input"),
            dict(args=[5, 1], note="k = 1, every single student"),
            dict(args=[5, 5], note="k = n, one group"),
            dict(args=[5, 4], note="k = n - 1"),
            dict(args=[6, 3], note="middle k"),
            dict(args=[2, 1], note="two students, groups of one"),
            dict(args=[10, 2], note="pairs from ten"),
            dict(args=[12, 6], note="largest case, 924 groups"),
        ],
        gen=lambda r: (lambda n: [n, r.randint(1, n)])(r.randint(1, 9)),
        brute="""class Solution:
    def study_groups(self, n, k):
        return [list(c) for c in itertools.combinations(range(1, n + 1), k)]
""",
        guided=[
            dict(kind="mcq", q="When should a call save its path?",
                 options=["At the start of every call", "When len(path) == k", "When start == n", "When the loop finishes"],
                 answer=1, explain="Only full groups count. Once the path has k students, save a copy and return; going deeper would only make bigger groups."),
            dict(kind="mcq", q="n = 5, k = 3, path = [] and we are choosing the first student. What is the largest first student that can still lead to a full group?",
                 options=["5", "4", "3", "1"], answer=2,
                 explain="If the first pick is 3, students 4 and 5 can complete the group. Picking 4 leaves only 5, not enough. That is the pruning rule n - need + 1."),
            dict(kind="fill", q="Fill in the base case and the recursive call.",
                 code="if len(path) == ___:\n    result.append(path[:])\n    return\nfor x in range(start, n - need + 2):\n    path.append(x)\n    backtrack(___)\n    path.pop()",
                 blanks=["k", "x + 1|x+1"],
                 explain="A full group has k students. The next pick must come after x."),
        ],
        mistake_hints={"wrong": "Students are 1 to n (not 0 to n - 1), and save a copy with path[:].",
                       "TLE": "Return right after saving a full group, and stop the loop once too few students remain."},
    ),
    dict(
        id="bt-all-orderings",
        title="Every Presentation Order",
        difficulty="Medium",
        tags=["Backtracking", "Array"],
        statement="""Teams in a class are labeled with distinct integers in `teams`. Return **every** order in which they could present. Each order is a list containing every team exactly once.

Return the orders in any order (but within one order, the sequence matters).""",
        fn="all_orders",
        params=[("teams", "List[int]")],
        ret="List[List[int]]",
        compare="unordered",
        examples=[
            dict(args=[[1, 2, 3]], explain="3! = 6 orders: [1,2,3], [1,3,2], [2,1,3], [2,3,1], [3,1,2], [3,2,1]."),
            dict(args=[[7, -7]], explain="[7, -7] and [-7, 7]."),
        ],
        constraints=["1 <= len(teams) <= 7", "-10 <= teams[i] <= 10", "All values are distinct."],
        hints=[
            "Unlike subsets, [1, 2] and [2, 1] are different answers here. Should you still use a start index?",
            "At every position, any team not used yet can go next.",
            "Keep a `used` set (or boolean list). Base case: the path has every team.",
        ],
        solution="""class Solution:
    def all_orders(self, teams: List[int]) -> List[List[int]]:
        result, path = [], []
        used = [False] * len(teams)

        def backtrack():
            if len(path) == len(teams):
                result.append(path[:])
                return
            for i in range(len(teams)):
                if used[i]:
                    continue
                used[i] = True
                path.append(teams[i])
                backtrack()
                path.pop()
                used[i] = False

        backtrack()
        return result
""",
        walkthrough=[
            ["used = [False] * len(teams)", "used[i] is True while team i is somewhere in the current path. This replaces the start index, because order matters now."],
            ["if len(path) == len(teams): result.append(path[:]); return", "Every team is placed: one complete order. Save a copy."],
            ["for i in range(len(teams)):", "Any team can take the next slot, including ones that appear earlier in the input."],
            ["if used[i]: continue", "Skip teams already in the path; each team presents once."],
            ["used[i] = True; path.append(teams[i])", "Choose: mark it used and put it in the next slot."],
            ["backtrack()", "Fill the remaining slots."],
            ["path.pop(); used[i] = False", "Un-choose both pieces of state. Forgetting to reset `used` would make the team unavailable in other branches."],
        ],
        approach="Backtracking over positions: at each level try every unused element, marking it used before recursing and unmarking after.",
        complexity=["O(n * n!)", "O(n) besides the output"],
        tests=[
            dict(args=[[1]], note="single team"),
            dict(args=[[0, 1]], note="two teams"),
            dict(args=[[-1, -2, -3]], note="all negative"),
            dict(args=[[3, 1, 2]], note="unsorted input"),
            dict(args=[[1, 2, 3, 4]], note="24 orders"),
            dict(args=[[10, -10, 0]], note="boundary values"),
            dict(args=[[5, 4, 3, 2, 1]], note="120 orders"),
            dict(args=[[1, 2, 3, 4, 5, 6, 7]], note="largest case, 5040 orders"),
        ],
        gen=lambda r: [distinct_ints(r, r.randint(1, 5), -10, 10)],
        brute="""class Solution:
    def all_orders(self, teams):
        return [list(p) for p in itertools.permutations(teams)]
""",
        guided=[
            dict(kind="mcq", q="For subsets we used `start` so each pick comes after the previous one. Why doesn't that work for orders?",
                 options=["It is too slow", "Orders like [2, 1] need to pick an earlier element after a later one", "Recursion depth", "It produces duplicates"],
                 answer=1, explain="With start, 2 could never be followed by 1, so you'd miss half the orders. Permutations let any unused element come next."),
            dict(kind="mcq", q="How do you know which teams are still available at each level?",
                 options=["Check `teams[i] in path` or keep a used list", "Sort the input", "Use the start index", "Count the path length"],
                 answer=0, explain="Both work. A boolean `used` list is O(1) per check; `in path` is O(n) but fine for n <= 7."),
            dict(kind="fill", q="Fill in the choose and un-choose lines.",
                 code="used[i] = ___\npath.append(teams[i])\nbacktrack()\npath.pop()\nused[i] = ___",
                 blanks=["True", "False"],
                 explain="Mark before exploring and unmark after, so the team is free again for sibling branches."),
        ],
        mistake_hints={"wrong": "Did you reset used[i] = False after the recursive call? Without it some orders go missing.",
                       "RecursionError": "Skip used teams, and stop when the path is as long as the input."},
    ),
    dict(
        id="bt-phone-words",
        title="Keypad Text Codes",
        difficulty="Medium",
        tags=["Backtracking", "String", "Hash Map"],
        statement="""On an old phone keypad, each digit from 2 to 9 stands for some letters:

| 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| abc | def | ghi | jkl | mno | pqrs | tuv | wxyz |

Given a string `digits` of keys pressed, return every letter string the presses could spell (one letter per digit), in any order. If `digits` is empty, return an empty list.""",
        fn="keypad_codes",
        params=[("digits", "str")],
        ret="List[str]",
        compare="unordered",
        examples=[
            dict(args=["29"], explain="3 letters times 4 letters = 12 strings: aw, ax, ay, az, bw, ..., cz."),
            dict(args=["7"], explain="p, q, r, s."),
            dict(args=[""], explain="No presses, no strings."),
        ],
        constraints=["0 <= len(digits) <= 4", "Each character is a digit from 2 to 9."],
        hints=[
            "Each digit is one level of the decision tree. How many branches does each level have?",
            "Recurse on the index of the next digit; for each letter of that digit, add it and go deeper.",
            "Watch the empty input: it should give [], not [\"\"].",
        ],
        solution="""class Solution:
    def keypad_codes(self, digits: str) -> List[str]:
        if not digits:
            return []
        keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
                "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        result, path = [], []

        def backtrack(i):
            if i == len(digits):
                result.append("".join(path))
                return
            for ch in keys[digits[i]]:
                path.append(ch)
                backtrack(i + 1)
                path.pop()

        backtrack(0)
        return result
""",
        walkthrough=[
            ["if not digits: return []", "Special case: without it the base case would fire immediately and return [\"\"]."],
            ["keys = {...}", "A dict from digit to its letters."],
            ["def backtrack(i):", "`i` is the index of the digit we are choosing a letter for."],
            ["if i == len(digits): result.append(\"\".join(path)); return", "One letter per digit is chosen. Join the letter list into a string (a new string, so no copy issue)."],
            ["for ch in keys[digits[i]]:", "Branch on each letter of the current digit."],
            ["path.append(ch); backtrack(i + 1); path.pop()", "Choose the letter, fill the remaining digits, then undo."],
        ],
        approach="One level of the decision tree per digit, one branch per letter on that key. Join the path at depth len(digits).",
        complexity=["O(n * 4^n)", "O(n) besides the output"],
        tests=[
            dict(args=["2"], note="single digit"),
            dict(args=["9"], note="four-letter key"),
            dict(args=["22"], note="repeated digit"),
            dict(args=["79"], note="two four-letter keys"),
            dict(args=["234"], note="three digits"),
            dict(args=["7777"], note="largest output, 256 strings"),
            dict(args=["5678"], note="four different digits"),
            dict(args=["8"], note="single three-letter key"),
        ],
        gen=lambda r: [word(r, r.randint(0, 4), "23456789")],
        brute="""class Solution:
    def keypad_codes(self, digits):
        if not digits:
            return []
        k = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        return ["".join(p) for p in itertools.product(*(k[d] for d in digits))]
""",
        mistake_hints={"wrong": "Empty input should return [] (not [\"\"]). Check 7 and 9 have four letters."},
    ),
    dict(
        id="bt-coin-combos",
        title="Bundles That Hit the Budget",
        difficulty="Medium",
        tags=["Backtracking", "Array"],
        statement="""A snack shop sells bundles at the distinct prices in `prices`. You may buy any bundle **any number of times**. Return every different multiset of bundles whose prices add up to exactly `budget`.

Two answers are the same if they use the same prices the same number of times, regardless of order. Return them in any order.""",
        fn="budget_bundles",
        params=[("prices", "List[int]"), ("budget", "int")],
        ret="List[List[int]]",
        compare="unordered_nested",
        examples=[
            dict(args=[[2, 3, 6, 7], 7], explain="[2, 2, 3] and [7]."),
            dict(args=[[3, 5], 11], explain="[3, 3, 5] is the only way."),
            dict(args=[[4], 2], explain="Nothing works, so []."),
        ],
        constraints=["1 <= len(prices) <= 20", "2 <= prices[i] <= 30, all distinct", "1 <= budget <= 30"],
        hints=[
            "This is subsets with a twist: an element can be picked again. What changes in the recursive call?",
            "Recurse with `i` (not `i + 1`) so the same price may be picked again, but never an earlier one.",
            "Sort the prices. If a price is bigger than what's left of the budget, so is every price after it: break.",
        ],
        solution="""class Solution:
    def budget_bundles(self, prices: List[int], budget: int) -> List[List[int]]:
        prices = sorted(prices)
        result, path = [], []

        def backtrack(start, remain):
            if remain == 0:
                result.append(path[:])
                return
            for i in range(start, len(prices)):
                if prices[i] > remain:
                    break
                path.append(prices[i])
                backtrack(i, remain - prices[i])
                path.pop()

        backtrack(0, budget)
        return result
""",
        walkthrough=[
            ["prices = sorted(prices)", "Sorted order makes the prune below valid. We sort a copy, so the caller's list is untouched."],
            ["def backtrack(start, remain):", "`remain` is how much budget is left to fill. Passing it down avoids summing the path every time."],
            ["if remain == 0: result.append(path[:]); return", "Exact hit. Save a copy."],
            ["for i in range(start, len(prices)):", "Only prices from `start` on, so each multiset is built in sorted order exactly once."],
            ["if prices[i] > remain: break", "Pruning: this price overshoots, and every later price is bigger, so the whole rest of the loop is useless."],
            ["path.append(prices[i]); backtrack(i, remain - prices[i]); path.pop()", "Choose the price, recurse with the same `i` because it may be reused, then undo."],
        ],
        approach="Backtracking with a start index and a running remainder. Recurse on i (reuse allowed). Sort first so you can break as soon as a price exceeds the remainder.",
        complexity=["Exponential, roughly O(n^(budget / min price))", "O(budget / min price) recursion depth"],
        tests=[
            dict(args=[[2], 1], note="budget smaller than every price"),
            dict(args=[[2], 2], note="single price, exact"),
            dict(args=[[2], 8], note="single price used many times"),
            dict(args=[[7, 3, 2], 7], note="unsorted input"),
            dict(args=[[5, 10], 3], note="no solution"),
            dict(args=[[2, 3, 5], 8], note="several answers"),
            dict(args=[[30], 30], note="boundary values"),
            dict(args=[[2, 3, 4, 5, 6], 12], note="many answers"),
        ],
        gen=_gen_combo,
        brute="""class Solution:
    def budget_bundles(self, prices, budget):
        out = []
        for size in range(1, budget // min(prices) + 1):
            for c in itertools.combinations_with_replacement(sorted(prices), size):
                if sum(c) == budget:
                    out.append(list(c))
        return out
""",
        mistake_hints={"wrong": "Recurse with i, not i + 1, so a price can be reused. Recursing with 0 would create the same bundle in different orders.",
                       "RecursionError": "Stop when remain hits 0 and break when a price exceeds remain; otherwise remain goes negative forever."},
    ),
    dict(
        id="bt-subsets-dupes",
        title="Distinct Snack Bags",
        difficulty="Medium",
        tags=["Backtracking", "Array", "Sorting"],
        statement="""A vending machine contains snacks labeled by the integers in `snacks`, and some labels repeat. A bag is any selection of snacks (possibly empty). Two bags are the same if they contain the same labels the same number of times.

Return every **distinct** bag, in any order.""",
        fn="distinct_bags",
        params=[("snacks", "List[int]")],
        ret="List[List[int]]",
        compare="unordered_nested",
        examples=[
            dict(args=[[1, 2, 2]], explain="[], [1], [2], [1,2], [2,2], [1,2,2]. Picking 'the first 2' or 'the second 2' gives the same bag."),
            dict(args=[[3, 3, 3]], explain="[], [3], [3,3], [3,3,3]."),
        ],
        constraints=["1 <= len(snacks) <= 10", "-10 <= snacks[i] <= 10"],
        hints=[
            "Plain subsets would give [2] twice for [1, 2, 2]. Where in the decision tree do the duplicates come from?",
            "Sort first so equal values sit next to each other.",
            "At one level of the tree (one value of `start`), only try the first of several equal values: skip `i > start and snacks[i] == snacks[i - 1]`.",
        ],
        solution="""class Solution:
    def distinct_bags(self, snacks: List[int]) -> List[List[int]]:
        snacks = sorted(snacks)
        result, path = [], []

        def backtrack(start):
            result.append(path[:])
            for i in range(start, len(snacks)):
                if i > start and snacks[i] == snacks[i - 1]:
                    continue
                path.append(snacks[i])
                backtrack(i + 1)
                path.pop()

        backtrack(0)
        return result
""",
        walkthrough=[
            ["snacks = sorted(snacks)", "Group equal values together so the duplicate check only has to look one step back."],
            ["result.append(path[:])", "Like plain subsets, every node is a valid bag."],
            ["for i in range(start, len(snacks)):", "Try each remaining snack as the next one."],
            ["if i > start and snacks[i] == snacks[i - 1]: continue",
             "At this level we already tried a snack with this value (at i - 1), and that branch built every bag starting with it. Trying the copy would build the same bags again. `i > start` (not `i > 0`) still lets a deeper level use the second copy, which is how [2, 2] gets built."],
            ["path.append(snacks[i]); backtrack(i + 1); path.pop()", "Normal choose, explore, un-choose."],
        ],
        approach="Subsets backtracking on the sorted input, skipping an element equal to its left neighbor at the same tree level.",
        complexity=["O(n * 2^n)", "O(n) besides the output"],
        tests=[
            dict(args=[[0]], note="single element"),
            dict(args=[[5, 5]], note="two equal elements"),
            dict(args=[[1, 2, 3]], note="no duplicates at all"),
            dict(args=[[2, 1, 2]], note="duplicates not adjacent before sorting"),
            dict(args=[[4, 4, 4, 4]], note="all the same"),
            dict(args=[[-1, -1, 2, 2]], note="two pairs"),
            dict(args=[[1, 1, 2, 2, 3, 3]], note="three pairs"),
            dict(args=[[10, -10, 10, -10, 0]], note="boundary values with zero"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 8), -3, 3)],
        brute="""class Solution:
    def distinct_bags(self, snacks):
        n = len(snacks)
        seen = set()
        for mask in range(1 << n):
            seen.add(tuple(sorted(snacks[i] for i in range(n) if mask >> i & 1)))
        return [list(t) for t in seen]
""",
        mistake_hints={"wrong": "Sort before backtracking, and skip with `i > start` (not `i > 0`). With i > 0 you never build bags that use two equal snacks."},
    ),
    dict(
        id="bt-combo-once",
        title="Gift Cards That Exactly Cover the Bill",
        difficulty="Medium",
        tags=["Backtracking", "Array", "Sorting"],
        statement="""You hold gift cards with the values in `cards` (values may repeat). Return every distinct multiset of cards that adds up to exactly `bill`. Each card can be used **at most once**.

Two answers are the same if they use the same values the same number of times. Return them in any order.""",
        fn="cover_bill",
        params=[("cards", "List[int]"), ("bill", "int")],
        ret="List[List[int]]",
        compare="unordered_nested",
        examples=[
            dict(args=[[10, 1, 2, 7, 6, 1, 5], 8], explain="[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]."),
            dict(args=[[2, 5, 2, 1, 2], 5], explain="[1, 2, 2] and [5]."),
        ],
        constraints=["1 <= len(cards) <= 30", "1 <= cards[i] <= 50", "1 <= bill <= 30"],
        hints=[
            "Combine two ideas: 'each card once' (recurse with i + 1) and 'skip duplicates at the same level'.",
            "Sort first. That enables both the duplicate skip and an early break.",
            "In the loop: skip `i > start and cards[i] == cards[i - 1]`; break when `cards[i] > remain`.",
        ],
        solution="""class Solution:
    def cover_bill(self, cards: List[int], bill: int) -> List[List[int]]:
        cards = sorted(cards)
        result, path = [], []

        def backtrack(start, remain):
            if remain == 0:
                result.append(path[:])
                return
            for i in range(start, len(cards)):
                if i > start and cards[i] == cards[i - 1]:
                    continue
                if cards[i] > remain:
                    break
                path.append(cards[i])
                backtrack(i + 1, remain - cards[i])
                path.pop()

        backtrack(0, bill)
        return result
""",
        walkthrough=[
            ["cards = sorted(cards)", "Needed for the duplicate skip and for the break."],
            ["if remain == 0: result.append(path[:]); return", "The chosen cards cover the bill exactly."],
            ["if i > start and cards[i] == cards[i - 1]: continue", "Same value already tried at this level, which would only rebuild the same answers."],
            ["if cards[i] > remain: break", "Too big, and every later card is at least as big. Stop the loop."],
            ["path.append(cards[i]); backtrack(i + 1, remain - cards[i]); path.pop()", "Use the card, continue with later cards only (i + 1, since each card is used once), then undo."],
        ],
        approach="Sorted input, start index with i + 1 (no reuse), skip equal neighbors at the same level, and break when a card exceeds the remainder.",
        complexity=["O(n * 2^n) worst case", "O(n) besides the output"],
        tests=[
            dict(args=[[1], 1], note="single card that fits"),
            dict(args=[[2], 1], note="single card that is too big"),
            dict(args=[[1, 1, 1, 1], 2], note="all the same, only one answer"),
            dict(args=[[1, 1, 1, 1], 5], note="not enough cards"),
            dict(args=[[5, 3, 2], 5], note="unsorted input with two answers"),
            dict(args=[[3, 3, 3, 3, 3], 9], note="exactly three of the same card"),
            dict(args=[[1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 10], note="many answers"),
            dict(args=[[50, 30], 30], note="boundary values"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 12), 1, 8), r.randint(1, 15)],
        brute="""class Solution:
    def cover_bill(self, cards, bill):
        n = len(cards)
        seen = set()
        for mask in range(1 << n):
            pick = [cards[i] for i in range(n) if mask >> i & 1]
            if sum(pick) == bill:
                seen.add(tuple(sorted(pick)))
        return [list(t) for t in seen]
""",
        mistake_hints={"wrong": "Use i + 1 (each card once), sort first, and skip duplicates with i > start.",
                       "TLE": "Break as soon as a card is bigger than what's left; the input is sorted so nothing later can fit."},
    ),
    dict(
        id="bt-grid-word",
        title="Trace a Word on the Letter Board",
        difficulty="Medium",
        tags=["Backtracking", "Matrix", "DFS"],
        statement="""A puzzle board is a grid of uppercase letters. You may trace a word by starting on any cell and moving one step **up, down, left, or right** for each next letter. A cell may be used **at most once** in the same word.

Return `True` if `target` can be traced on `board`, otherwise `False`.""",
        fn="can_trace",
        params=[("board", "List[List[str]]"), ("target", "str")],
        ret="bool",
        examples=[
            dict(args=[[["C", "A", "T"], ["X", "R", "S"], ["Y", "E", "D"]], "CARE"], explain="C(0,0) right to A(0,1), down to R(1,1), down to E(2,1)."),
            dict(args=[[["A", "B"], ["C", "D"]], "ABA"], explain="The only A would have to be used twice."),
            dict(args=[[["A", "B"], ["C", "D"]], "ABDC"], explain="A right to B, down to D, left to C."),
        ],
        constraints=["1 <= rows, cols <= 6", "1 <= len(target) <= 15", "Board and target use uppercase letters."],
        hints=[
            "Try every cell as a starting point.",
            "From a cell matching target[i], explore its four neighbors looking for target[i + 1]. That is depth-first search.",
            "Mark the current cell as used (for example overwrite it with '#') before exploring, and restore it afterwards. That restore is the backtracking step.",
        ],
        solution="""class Solution:
    def can_trace(self, board: List[List[str]], target: str) -> bool:
        rows, cols = len(board), len(board[0])

        def dfs(r, c, i):
            if i == len(target):
                return True
            if r < 0 or r >= rows or c < 0 or c >= cols or board[r][c] != target[i]:
                return False
            saved = board[r][c]
            board[r][c] = "#"
            found = (dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or
                     dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1))
            board[r][c] = saved
            return found

        for r in range(rows):
            for c in range(cols):
                if dfs(r, c, 0):
                    return True
        return False
""",
        walkthrough=[
            ["rows, cols = len(board), len(board[0])", "Grid size, for bounds checks."],
            ["def dfs(r, c, i):", "Can we finish the word if letter target[i] goes on cell (r, c)?"],
            ["if i == len(target): return True", "Every letter has been matched."],
            ["if r < 0 or r >= rows or c < 0 or c >= cols or board[r][c] != target[i]: return False", "Off the board, or the wrong letter (a '#' never matches, so used cells are rejected here too). This is the prune."],
            ["saved = board[r][c]; board[r][c] = \"#\"", "Choose: mark the cell as used for the rest of this path. Overwriting is cheaper than a separate visited set."],
            ["found = (dfs(r + 1, c, i + 1) or ...)", "Explore the four neighbors for the next letter. `or` stops at the first success."],
            ["board[r][c] = saved", "Un-choose: restore the letter so other paths (from other starts) can use this cell."],
            ["for r in range(rows): for c in range(cols): if dfs(r, c, 0): return True", "Try every starting cell."],
        ],
        approach="DFS from every cell with backtracking: mark the cell used before exploring neighbors, unmark after. Prune on bounds, mismatched letters and used cells.",
        complexity=["O(rows * cols * 3^len(target))", "O(len(target)) recursion depth"],
        tests=[
            dict(args=[[["A"]], "A"], note="single cell, match"),
            dict(args=[[["A"]], "B"], note="single cell, no match"),
            dict(args=[[["A"]], "AA"], note="can't reuse the only cell"),
            dict(args=[[["A", "A"], ["A", "A"]], "AAAA"], note="all same, uses every cell"),
            dict(args=[[["A", "A"], ["A", "A"]], "AAAAA"], note="all same, word too long"),
            dict(args=[[["A", "B", "C"]], "CBA"], note="single row, backwards"),
            dict(args=[[["A", "B"], ["D", "C"]], "AC"], note="diagonal moves are not allowed"),
            dict(args=[[["A", "B", "C", "E"], ["S", "F", "E", "S"], ["A", "D", "E", "E"]], "ESEEEFS"], note="needs to backtrack out of a wrong turn"),
        ],
        gen=_gen_grid_word,
        mistake_hints={"wrong": "Restore the cell after exploring (the un-choose step). Without it, a failed path blocks cells that another path needs.",
                       "IndexError": "Check the bounds before reading board[r][c].",
                       "TLE": "Return as soon as any direction succeeds, and reject mismatched letters before marking."},
    ),
    dict(
        id="bt-palindrome-cuts",
        title="Cut a Tag Into Mirror Pieces",
        difficulty="Medium",
        tags=["Backtracking", "String"],
        statement="""A palindrome reads the same forward and backward. Given a lowercase string `s`, return every way to cut it into consecutive pieces such that **every piece is a palindrome**. Each way is a list of the pieces in order.

Return the ways in any order.""",
        fn="mirror_cuts",
        params=[("s", "str")],
        ret="List[List[str]]",
        compare="unordered",
        examples=[
            dict(args=["noon"], explain="[n, o, o, n], [n, oo, n], [noon]."),
            dict(args=["abc"], explain="Only single letters work: [a, b, c]."),
        ],
        constraints=["1 <= len(s) <= 12", "`s` contains lowercase letters."],
        hints=[
            "Choose the first piece, then solve the same problem for what's left.",
            "The first piece is s[start:end] for every end. Only continue if that piece is a palindrome (prune).",
            "When start reaches len(s), the path is a complete partition.",
        ],
        solution="""class Solution:
    def mirror_cuts(self, s: str) -> List[List[str]]:
        result, path = [], []

        def backtrack(start):
            if start == len(s):
                result.append(path[:])
                return
            for end in range(start + 1, len(s) + 1):
                piece = s[start:end]
                if piece != piece[::-1]:
                    continue
                path.append(piece)
                backtrack(end)
                path.pop()

        backtrack(0)
        return result
""",
        walkthrough=[
            ["def backtrack(start):", "Everything before `start` is already cut into palindromes stored in `path`."],
            ["if start == len(s): result.append(path[:]); return", "The whole string is used up: one complete way."],
            ["for end in range(start + 1, len(s) + 1):", "The next piece is s[start:end]. end goes up to len(s) inclusive because slices stop before end."],
            ["piece = s[start:end]", "The candidate piece."],
            ["if piece != piece[::-1]: continue", "Prune: s[::-1] reverses a string, so this skips pieces that are not palindromes."],
            ["path.append(piece); backtrack(end); path.pop()", "Choose the piece, cut the rest starting at `end`, then undo."],
        ],
        approach="Backtracking over cut positions: pick each palindromic prefix of the remaining string as the next piece, recurse on the rest, undo.",
        complexity=["O(n * 2^n)", "O(n) besides the output"],
        tests=[
            dict(args=["a"], note="single letter"),
            dict(args=["aa"], note="two equal letters"),
            dict(args=["ab"], note="two different letters"),
            dict(args=["aaa"], note="all the same"),
            dict(args=["racecar"], note="whole string is a palindrome"),
            dict(args=["abba"], note="even palindrome"),
            dict(args=["aabbaa"], note="nested palindromes"),
            dict(args=["aaaaaaaaaaaa"], note="largest case, every cut works"),
        ],
        gen=lambda r: [word(r, r.randint(1, 9), "ab")],
        brute="""class Solution:
    def mirror_cuts(self, s):
        n = len(s)
        out = []
        for mask in range(1 << (n - 1)):
            pieces, last = [], 0
            for i in range(n - 1):
                if mask >> i & 1:
                    pieces.append(s[last:i + 1])
                    last = i + 1
            pieces.append(s[last:])
            if all(p == p[::-1] for p in pieces):
                out.append(pieces)
        return out
""",
        mistake_hints={"wrong": "Let end go all the way to len(s) (range(start + 1, len(s) + 1)), or you'll miss the piece that runs to the end.",
                       "RecursionError": "Recurse with end (the next start), which is always bigger than start."},
    ),
    dict(
        id="bt-queens-count",
        title="Count Peaceful Queen Layouts",
        difficulty="Hard",
        tags=["Backtracking"],
        statement="""A chess queen attacks along its row, its column, and both diagonals. On an `n x n` board, count the number of ways to place `n` queens so that **no two attack each other**.""",
        fn="count_layouts",
        params=[("n", "int")],
        ret="int",
        examples=[
            dict(args=[4], explain="There are 2 layouts on a 4 x 4 board."),
            dict(args=[1], explain="A single queen on a single square."),
        ],
        constraints=["1 <= n <= 10"],
        hints=[
            "Each row must hold exactly one queen. So decide row by row: which column does this row's queen go in?",
            "A new queen is safe if its column and both diagonals are free. How can you name a diagonal with one number?",
            "Cells on the same '\\' diagonal share r - c; on the same '/' diagonal they share r + c. Keep three sets.",
        ],
        solution="""class Solution:
    def count_layouts(self, n: int) -> int:
        cols, diag, anti = set(), set(), set()

        def backtrack(r):
            if r == n:
                return 1
            total = 0
            for c in range(n):
                if c in cols or r - c in diag or r + c in anti:
                    continue
                cols.add(c); diag.add(r - c); anti.add(r + c)
                total += backtrack(r + 1)
                cols.remove(c); diag.remove(r - c); anti.remove(r + c)
            return total

        return backtrack(0)
""",
        walkthrough=[
            ["cols, diag, anti = set(), set(), set()", "Columns already taken, '\\' diagonals taken (named by r - c), and '/' diagonals taken (named by r + c)."],
            ["def backtrack(r):", "Rows 0..r-1 already have safe queens. Return how many ways to finish."],
            ["if r == n: return 1", "Every row has a queen: one complete layout."],
            ["for c in range(n):", "Try each column for the queen in row r."],
            ["if c in cols or r - c in diag or r + c in anti: continue", "Prune: an earlier queen attacks this square. Rows need no check because we place exactly one queen per row."],
            ["cols.add(c); diag.add(r - c); anti.add(r + c)", "Choose: claim the column and both diagonals."],
            ["total += backtrack(r + 1)", "Count the layouts that complete this choice."],
            ["cols.remove(c); diag.remove(r - c); anti.remove(r + c)", "Un-choose: free them for the next column."],
        ],
        approach="Place one queen per row. Track taken columns and diagonals (r - c and r + c) in sets for O(1) safety checks, and count completions.",
        complexity=["O(n!)", "O(n)"],
        tests=[
            dict(args=[2], note="no solution on 2 x 2"),
            dict(args=[5], note="5 x 5"),
            dict(args=[6], note="6 x 6, only 4 layouts"),
            dict(args=[7], note="7 x 7"),
            dict(args=[8], note="the classic 8 x 8"),
            dict(args=[9], note="9 x 9"),
            dict(args=[10], note="largest case"),
            dict(args=[1], note="trivial board (also an example)"),
            dict(args=[3], note="no solution on 3 x 3"),
        ],
        brute="""class Solution:
    def count_layouts(self, n):
        # bitmask search, independent of the set-based reference
        full = (1 << n) - 1
        def go(cols, d1, d2):
            if cols == full:
                return 1
            total = 0
            free = full & ~(cols | d1 | d2)
            while free:
                bit = free & -free
                free -= bit
                total += go(cols | bit, ((d1 | bit) << 1) & full, (d2 | bit) >> 1)
            return total
        return go(0, 0, 0)
""",
        mistake_hints={"wrong": "Diagonals: same '\\' diagonal means equal r - c, same '/' diagonal means equal r + c. Remove all three marks when backtracking.",
                       "TLE": "Place exactly one queen per row and check safety with sets, instead of trying every square."},
    ),
    dict(
        id="bt-queens-boards",
        title="Draw Every Safe Queen Layout",
        difficulty="Hard",
        tags=["Backtracking"],
        statement="""Place `n` queens on an `n x n` board so that no two attack each other (no shared row, column, or diagonal). Return **every** such layout.

Draw each layout as a list of `n` strings, one per row from top to bottom, where `'Q'` is a queen and `'.'` is an empty square. Return the layouts in any order.""",
        fn="all_layouts",
        params=[("n", "int")],
        ret="List[List[str]]",
        compare="unordered",
        examples=[
            dict(args=[4], explain="Two layouts: [\".Q..\", \"...Q\", \"Q...\", \"..Q.\"] and its mirror image."),
            dict(args=[1], explain="[[\"Q\"]]."),
        ],
        constraints=["1 <= n <= 10"],
        hints=[
            "Solve the counting version first; this one only adds the drawing.",
            "Keep `queen_col[r]` = column of the queen in row r while you backtrack.",
            "At the base case, build each row string as '.' * c + 'Q' + '.' * (n - c - 1).",
        ],
        solution="""class Solution:
    def all_layouts(self, n: int) -> List[List[str]]:
        result, queen_col = [], []
        cols, diag, anti = set(), set(), set()

        def backtrack(r):
            if r == n:
                result.append(["." * c + "Q" + "." * (n - c - 1) for c in queen_col])
                return
            for c in range(n):
                if c in cols or r - c in diag or r + c in anti:
                    continue
                cols.add(c); diag.add(r - c); anti.add(r + c)
                queen_col.append(c)
                backtrack(r + 1)
                queen_col.pop()
                cols.remove(c); diag.remove(r - c); anti.remove(r + c)

        backtrack(0)
        return result
""",
        walkthrough=[
            ["result, queen_col = [], []", "queen_col is the path: queen_col[r] is the column of row r's queen."],
            ["cols, diag, anti = set(), set(), set()", "Attacked columns and diagonals, as in the counting version."],
            ["if r == n: result.append([...])", "All rows filled. Draw each row: c dots, a Q, and the remaining dots. The list comprehension builds new strings, so no copy issue."],
            ["if c in cols or r - c in diag or r + c in anti: continue", "Prune unsafe squares."],
            ["cols.add(c); ...; queen_col.append(c)", "Choose: place the queen and mark what it attacks."],
            ["backtrack(r + 1)", "Fill the next row."],
            ["queen_col.pop(); cols.remove(c); ...", "Un-choose every piece of state in reverse."],
        ],
        approach="Row-by-row backtracking with sets for columns and both diagonals; record the column per row and draw the board at the base case.",
        complexity=["O(n * n!)", "O(n^2) besides the output"],
        tests=[
            dict(args=[2], note="no layouts, return []"),
            dict(args=[3], note="no layouts on 3 x 3"),
            dict(args=[5], note="10 layouts"),
            dict(args=[6], note="4 layouts"),
            dict(args=[7], note="40 layouts"),
            dict(args=[8], note="92 layouts, the classic board"),
            dict(args=[9], note="352 layouts"),
            dict(args=[10], note="largest case, 724 layouts"),
            dict(args=[1], note="single square (also an example)"),
            dict(args=[4], note="two mirror layouts (also an example)"),
        ],
        brute="""class Solution:
    def all_layouts(self, n):
        # place queens square by square on a real board, checking attacks by scanning
        board = [["."] * n for _ in range(n)]
        out = []
        def safe(r, c):
            for rr in range(r):
                for cc in range(n):
                    if board[rr][cc] == "Q" and (cc == c or abs(cc - c) == r - rr):
                        return False
            return True
        def go(r):
            if r == n:
                out.append(["".join(row) for row in board])
                return
            for c in range(n):
                if safe(r, c):
                    board[r][c] = "Q"
                    go(r + 1)
                    board[r][c] = "."
        go(0)
        return out
""",
        mistake_hints={"wrong": "Each row string must have length n with exactly one 'Q'. For n = 2 and 3 return an empty list."},
    ),
]


# ---------- Learn walkthroughs and extra guided steps (second pass) ----------

_LEARN = {
    "bt-all-subsets": dict(
        restate="""You get a list of different numbers. Return every possible group you can form from them, from the empty group up to the whole list. Order inside a group doesn't matter, and no group may repeat.

Tiny example: `[5]` gives two groups: `[]` and `[5]`.""",
        brute="""A non-recursive way: count from 0 to 2^n - 1 and use the bits of the counter to decide which items are in (bit i set means item i is in).

```python
class Solution:
    def all_sets(self, toppings: List[int]) -> List[List[int]]:
        n = len(toppings)
        result = []
        for mask in range(1 << n):  # 0 to 2^n - 1
            subset = []
            for i in range(n):
                if mask >> i & 1:  # bit i is 1, so item i is in
                    subset.append(toppings[i])
            result.append(subset)
        return result
```

This is already **optimal**: there are 2^n subsets and writing each one costs up to n, so **O(n * 2^n)** is unavoidable. We still learn backtracking here because the same template solves every harder problem in this topic, where bit tricks don't work.""",
        insight=""""Return **every** set" plus a tiny n (at most 10) is the backtracking signal. Each subset is a sequence of choices, and the lesson's **choose, explore, un-choose** template walks every sequence.

Two details make it subsets specifically:
- **Every node of the decision tree is an answer**, so save the path at the top of every call (not only at leaves).
- A **start index** means you only pick items after the last one you picked. That stops `[2, 1]` from showing up as a copy of `[1, 2]`.""",
        trace="""Example 1: `[1, 2, 3]`. Each line is one call; indentation shows depth.

1. `backtrack(0)`, path `[]`: save `[]`.
2. choose 1, `backtrack(1)`, path `[1]`: save `[1]`.
3. choose 2, `backtrack(2)`, path `[1, 2]`: save `[1, 2]`.
4. choose 3, `backtrack(3)`, path `[1, 2, 3]`: save. Loop is empty. Return, pop 3.
5. Back in step 3's call: loop done, pop 2. Path `[1]`.
6. choose 3, path `[1, 3]`: save. Pop 3, pop 1. Path `[]`.
7. choose 2, path `[2]`: save. choose 3, `[2, 3]`: save. Pop, pop.
8. choose 3, path `[3]`: save. Pop.

Result: `[], [1], [1,2], [1,2,3], [1,3], [2], [2,3], [3]`, 8 = 2^3 subsets.""",
        chunks=[
            dict(code="""class Solution:
    def all_sets(self, toppings: List[int]) -> List[List[int]]:
        result, path = [], []""",
                 explain="""**State shared by every call.** `result` collects answers. `path` is the subset currently being built; all recursive calls change this one list."""),
            dict(code="""        def backtrack(start):
            result.append(path[:])""",
                 explain="""**Save the current subset.** A nested function can read `result`, `path` and `toppings` from the outer function. `path[:]` is a slice of the whole list, which makes a **copy**. Saving `path` itself would save a reference to the list we keep changing, and every saved answer would end up empty."""),
            dict(code="""            for i in range(start, len(toppings)):
                path.append(toppings[i])
                backtrack(i + 1)
                path.pop()""",
                 explain="""**Choose, explore, un-choose.**
- Only indexes from `start` on: items before it were already decided.
- `append` chooses the topping.
- `backtrack(i + 1)` builds every subset that extends this path with later toppings.
- `pop` undoes the choice so the next loop iteration starts from the same path."""),
            dict(code="""        backtrack(0)
        return result""",
                 explain="""**Start the search** with nothing chosen and every index available. When the first call returns, the whole tree has been explored."""),
        ],
    ),
    "bt-choose-k": dict(
        restate="""Students are numbered 1 to n. List every group of exactly k students. A group is a set, so [1, 2] and [2, 1] are the same group.

Tiny example: n = 3, k = 3 has just one group: [1, 2, 3].""",
        brute="""Generate every subset of 1..n (2^n of them) and keep those of size k:

```python
class Solution:
    def study_groups(self, n: int, k: int) -> List[List[int]]:
        result = []
        for mask in range(1 << n):  # every subset of 1..n
            if bin(mask).count("1") == k:  # keep only the ones with k members
                group = []
                for i in range(n):
                    if mask >> i & 1:
                        group.append(i + 1)
                result.append(group)
        return result
```

That always costs 2^n (4096 for n = 12) even when the answer is small, like k = 1 with only 12 groups. Python's `itertools.combinations(range(1, n + 1), k)` does it directly, but an interviewer will want you to write it.""",
        insight="""This is the **subsets template with a size limit**. Two changes:
1. Save only when `len(path) == k`, and **return** right away (going deeper would only make bigger groups).
2. **Prune**: if fewer students remain than you still need, stop. With `need = k - len(path)` students left to pick, the next pick can be at most `n - need + 1`.

The words "every way to choose k" are the hint for combinations backtracking with a start index.""",
        trace="""Example 1: n = 4, k = 2.

| Path | need | Loop range for x | Action |
| --- | --- | --- | --- |
| [] | 2 | 1..3 | choose 1 |
| [1] | 1 | 2..4 | choose 2: [1,2] saved, pop; 3: [1,3] saved; 4: [1,4] saved |
| [] | 2 | | pop 1, choose 2 |
| [2] | 1 | 3..4 | [2,3], [2,4] saved |
| [] | | | pop 2, choose 3 |
| [3] | 1 | 4..4 | [3,4] saved |
| [] | | | loop ends at 3 (x = 4 is pruned: only 1 student left but 2 needed) |

6 groups = C(4, 2).""",
        chunks=[
            dict(code="""class Solution:
    def study_groups(self, n: int, k: int) -> List[List[int]]:
        result, path = [], []""",
                 explain="""**State.** `result` holds finished groups, `path` the group being built."""),
            dict(code="""        def backtrack(start):
            if len(path) == k:
                result.append(path[:])
                return""",
                 explain="""**Base case.** A full group of k: save a copy (`path[:]`) and return, since adding more students can't produce a valid group."""),
            dict(code="""            need = k - len(path)
            for x in range(start, n - need + 2):""",
                 explain="""**Loop with pruning.** `need` is how many students we still must pick. If we pick x, the students x through n must contain all `need` of them, so x can be at most `n - need + 1`. `range` stops before its end value, which is why the end is `n - need + 2`."""),
            dict(code="""                path.append(x)
                backtrack(x + 1)
                path.pop()""",
                 explain="""**Choose, explore, un-choose.** Recursing with `x + 1` means the next student is always larger, so each group is built in increasing order exactly once."""),
            dict(code="""        backtrack(1)
        return result""",
                 explain="""**Start at student 1** (the numbering starts at 1, not 0)."""),
        ],
    ),
    "bt-all-orderings": dict(
        restate="""Return every possible ordering (arrangement) of a list of different numbers. Here order matters: [1, 2] and [2, 1] are both answers.

Tiny example: `[7, -7]` gives `[7, -7]` and `[-7, 7]`.""",
        brute="""`itertools.permutations(teams)` produces them directly. Writing it yourself is the exercise. There are n! orderings (5040 for n = 7), and each takes n steps to write out, so **O(n * n!)** is unavoidable: any correct solution is this slow because the output itself is that big.

In code:

```python
class Solution:
    def all_orders(self, teams: List[int]) -> List[List[int]]:
        result = []
        for order in permutations(teams):
            result.append(list(order))  # permutations gives tuples
        return result
```""",
        insight=""""Every order" means **permutations**. The template changes in one way: at each position **any unused element** can go next, including ones that appear earlier in the input. So we drop the start index and keep a **used** marker instead.

Choose = mark used and append; explore = fill the next position; un-choose = pop and unmark. Both pieces of state must be undone.""",
        trace="""Example 1: `[1, 2, 3]`.

1. Path `[]`. Try 1: path `[1]`, used {1}.
2. Try 2: `[1, 2]`. Try 3: `[1, 2, 3]` full, save. Undo 3, undo 2.
3. Try 3: `[1, 3]`. Try 2: `[1, 3, 2]` save. Undo back to `[]`, unmark 1.
4. Try 2: `[2]`. Then `[2, 1, 3]` and `[2, 3, 1]` saved.
5. Try 3: `[3]`. Then `[3, 1, 2]` and `[3, 2, 1]` saved.

6 = 3! orderings.""",
        chunks=[
            dict(code="""class Solution:
    def all_orders(self, teams: List[int]) -> List[List[int]]:
        result, path = [], []
        used = [False] * len(teams)""",
                 explain="""**State.** `used[i]` is True while `teams[i]` sits somewhere in the current path. `[False] * n` builds a list of n Falses."""),
            dict(code="""        def backtrack():
            if len(path) == len(teams):
                result.append(path[:])
                return""",
                 explain="""**Base case.** Every team is placed, so this is one complete ordering. Save a copy and return."""),
            dict(code="""            for i in range(len(teams)):
                if used[i]:
                    continue""",
                 explain="""**Every unused team is a candidate.** The loop always starts at 0, because an earlier team may come after a later one in an ordering. `continue` skips teams already placed."""),
            dict(code="""                used[i] = True
                path.append(teams[i])
                backtrack()
                path.pop()
                used[i] = False""",
                 explain="""**Choose, explore, un-choose**, for both pieces of state. If you forget `used[i] = False`, team i stays blocked for all sibling branches and answers go missing."""),
            dict(code="""        backtrack()
        return result""",
                 explain="""**Start** with an empty path and nothing used."""),
        ],
    ),
    "bt-phone-words": dict(
        restate="""Each phone key 2 to 9 has 3 or 4 letters. Given the keys pressed, list every string you could spell by picking one letter per key, in order.

Tiny example: "7" gives "p", "q", "r", "s".""",
        brute="""`itertools.product` of the letter groups does it in one line. Any correct method must produce up to 4^n strings of length n, so **O(n * 4^n)** is the best possible; with n at most 4 that is at most 256 strings. The point is to build the product yourself with backtracking.

In code:

```python
class Solution:
    def keypad_codes(self, digits: str) -> List[str]:
        if not digits:
            return []
        keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
                "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        groups = [keys[d] for d in digits]
        result = []
        for combo in product(*groups):  # one letter from each group
            result.append("".join(combo))
        return result
```""",
        insight="""Each digit is **one level** of the decision tree, and each letter on that key is **one branch**. The recursion parameter is the index of the digit you are filling. When the index reaches the end, the path is a full string.

Note the difference from subsets: here every answer has exactly one choice per level, so we save only at the bottom.""",
        trace="""Example 1: digits "29". Key 2 = abc, key 9 = wxyz.

1. i = 0: choose 'a'. i = 1: choose 'w', i = 2 is the end: save "aw". Undo. Then "ax", "ay", "az".
2. Undo 'a', choose 'b': "bw", "bx", "by", "bz".
3. Choose 'c': "cw", "cx", "cy", "cz".

12 strings = 3 * 4.""",
        chunks=[
            dict(code="""class Solution:
    def keypad_codes(self, digits: str) -> List[str]:
        if not digits:
            return []""",
                 explain="""**Edge case first.** With no digits the base case would fire immediately and save the empty string, giving `[""]`. The statement wants `[]`."""),
            dict(code="""        keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
                "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        result, path = [], []""",
                 explain="""**Lookup table and state.** A dict maps each digit character to its letters. `path` holds the letters chosen so far."""),
            dict(code="""        def backtrack(i):
            if i == len(digits):
                result.append("".join(path))
                return""",
                 explain="""**Base case.** One letter chosen per digit. `"".join(path)` glues the list of letters into a new string (strings are immutable, so no copy problem)."""),
            dict(code="""            for ch in keys[digits[i]]:
                path.append(ch)
                backtrack(i + 1)
                path.pop()""",
                 explain="""**Branch on each letter of the current digit**: choose it, fill the remaining digits, then undo."""),
            dict(code="""        backtrack(0)
        return result""",
                 explain="""**Start** at digit 0."""),
        ],
    ),
    "bt-coin-combos": dict(
        restate="""Some distinct prices; you may buy each as many times as you like. List every different multiset (collection where order doesn't matter but repeats do) that totals exactly the budget.

Tiny example: prices [3, 5], budget 11: only 3 + 3 + 5.""",
        brute="""Try every multiset size from 1 up to budget / smallest price, and every multiset of that size with `combinations_with_replacement`, keeping those with the right sum. That explores many hopeless multisets (like ones whose first few items already exceed the budget) because it never stops early.

In code:

```python
class Solution:
    def budget_bundles(self, prices: List[int], budget: int) -> List[List[int]]:
        result = []
        most = budget // min(prices)  # the most items we could ever buy
        for size in range(1, most + 1):
            for combo in itertools.combinations_with_replacement(sorted(prices), size):
                if sum(combo) == budget:
                    result.append(list(combo))
        return result
```""",
        insight="""Same as subsets with two changes:
1. **Reuse allowed**: recurse with `i`, not `i + 1`, so the same price can be chosen again. Still never go back to an earlier index, or you would build [3, 2, 2] as a copy of [2, 2, 3].
2. **Pruning by sorting**: carry `remain` (budget left). If the prices are sorted and `prices[i] > remain`, every later price is too big too, so `break` out of the whole loop.

"Every combination that sums to a target" is the signal for this template.""",
        trace="""Example 1: prices [2, 3, 6, 7], budget 7 (already sorted).

| Path | remain | What happens |
| --- | --- | --- |
| [2] | 5 | go deeper with i = 0 |
| [2, 2] | 3 | go deeper |
| [2, 2, 2] | 1 | 2 > 1: break. Pop. |
| [2, 2, 3] | 0 | **save**. Pop. Next is 6 > 3: break. |
| [2, 3] | 2 | 3 > 2: break. Pop. 6 > 5: break. |
| [3] | 4 | [3, 3] remain 1: break. 6 > 4: break. |
| [6] | 1 | 6 > 1: break. |
| [7] | 0 | **save**. |

Answer: `[[2, 2, 3], [7]]`.""",
        chunks=[
            dict(code="""class Solution:
    def budget_bundles(self, prices: List[int], budget: int) -> List[List[int]]:
        prices = sorted(prices)
        result, path = [], []""",
                 explain="""**Sort first.** The early `break` below is only correct on sorted prices. `sorted` returns a new list, so the caller's list is untouched."""),
            dict(code="""        def backtrack(start, remain):
            if remain == 0:
                result.append(path[:])
                return""",
                 explain="""**Base case.** `remain` is the budget still to fill. Zero means an exact hit: save a copy and stop."""),
            dict(code="""            for i in range(start, len(prices)):
                if prices[i] > remain:
                    break""",
                 explain="""**Loop and prune.** Start at `start` so multisets come out in sorted order once each. If this price overshoots, all later prices overshoot too, so leave the loop entirely."""),
            dict(code="""                path.append(prices[i])
                backtrack(i, remain - prices[i])
                path.pop()""",
                 explain="""**Choose, explore, un-choose.** Passing `i` (not `i + 1`) lets the same price be picked again. Subtracting from `remain` avoids re-summing the path."""),
            dict(code="""        backtrack(0, budget)
        return result""",
                 explain="""**Start** with the full budget to fill."""),
        ],
    ),
    "bt-subsets-dupes": dict(
        restate="""Like listing every subset, but the input has repeated values, and two bags with the same values (same counts) count as the same bag. List each distinct bag once.

Tiny example: `[3, 3, 3]` gives `[]`, `[3]`, `[3, 3]`, `[3, 3, 3]`.""",
        brute="""Generate all 2^n subsets, sort each, and put them in a set of tuples to remove duplicates. It works but wastes time building duplicates (for `[3, 3, 3]` it builds 8 subsets to keep 4) and needs extra memory for the set.

In code:

```python
class Solution:
    def distinct_bags(self, snacks: List[int]) -> List[List[int]]:
        n = len(snacks)
        seen = set()
        for mask in range(1 << n):  # every subset
            subset = []
            for i in range(n):
                if mask >> i & 1:
                    subset.append(snacks[i])
            seen.add(tuple(sorted(subset)))  # sorted, so repeats look identical
        return [list(t) for t in seen]
```""",
        insight="""Duplicates come from one place: at the **same level** of the decision tree, picking the first `2` and picking the second `2` start identical branches. So:
1. **Sort** so equal values sit side by side.
2. In the loop, skip `nums[i]` when `i > start and nums[i] == nums[i - 1]`: that value was already tried at this level.

It must be `i > start`, not `i > 0`: at a deeper level (a new start), the first copy is allowed, which is how `[2, 2]` gets built. This is the lesson's "sorting to skip duplicates" rule.""",
        trace="""Example 1: `[1, 2, 2]` (sorted).

1. Save `[]`. Level start 0 tries i = 0 (1), i = 1 (2), and skips i = 2 (2 again).
2. Path `[1]`: save. Level start 1 tries i = 1 (2): `[1, 2]` save, then deeper `[1, 2, 2]` save. Back at start 1, i = 2 is a repeat: skip.
3. Path `[2]` (from i = 1): save. Level start 2 tries i = 2 (allowed, since i == start): `[2, 2]` save.

Result: `[], [1], [1,2], [1,2,2], [2], [2,2]`.""",
        chunks=[
            dict(code="""class Solution:
    def distinct_bags(self, snacks: List[int]) -> List[List[int]]:
        snacks = sorted(snacks)
        result, path = [], []""",
                 explain="""**Sort** so duplicates are neighbors. Then checking `snacks[i - 1]` is enough to spot a repeat."""),
            dict(code="""        def backtrack(start):
            result.append(path[:])""",
                 explain="""**Every node is a bag**, as in plain subsets. Save a copy."""),
            dict(code="""            for i in range(start, len(snacks)):
                if i > start and snacks[i] == snacks[i - 1]:
                    continue""",
                 explain="""**Skip repeats at this level.** If the previous index at this same level had the same value, its branch already produced every bag that this branch would. `i > start` keeps the first copy at each level available."""),
            dict(code="""                path.append(snacks[i])
                backtrack(i + 1)
                path.pop()""",
                 explain="""**Choose, explore, un-choose.** `i + 1` because each snack is used at most once."""),
            dict(code="""        backtrack(0)
        return result""",
                 explain="""**Start** at index 0 with an empty bag."""),
        ],
    ),
    "bt-combo-once": dict(
        restate="""Gift card values (some repeated). List every distinct collection of cards that adds up exactly to the bill, using each physical card at most once.

Tiny example: cards [2, 5, 2, 1, 2], bill 5: [1, 2, 2] and [5].""",
        brute="""Try all 2^n subsets of cards (n up to 30, so about 10^9 subsets), keep those summing to the bill, and dedupe with a set. Far too slow at n = 30.

In code:

```python
class Solution:
    def cover_bill(self, cards: List[int], bill: int) -> List[List[int]]:
        n = len(cards)
        seen = set()
        for mask in range(1 << n):  # every subset
            subset = []
            for i in range(n):
                if mask >> i & 1:
                    subset.append(cards[i])
            if sum(subset) == bill:
                seen.add(tuple(sorted(subset)))  # sorted, so repeats look identical
        return [list(t) for t in seen]
```""",
        insight="""Combine three tools from the lesson:
1. **Each card once**: recurse with `i + 1`.
2. **Skip duplicates at the same level**: sort, then `if i > start and cards[i] == cards[i - 1]: continue`.
3. **Prune**: with sorted cards, `if cards[i] > remain: break`.

The pruning is what makes n = 30 fast: most branches die after a few cards because the bill is at most 30.""",
        trace="""Example 1: cards sorted `[1, 1, 2, 5, 6, 7, 10]`, bill 8.

1. Choose 1 (remain 7). Choose the second 1 (remain 6): then 2 gives remain 4 and dead ends; 5 gives 1, dead; 6 gives 0: **save [1, 1, 6]**.
2. Back at remain 7 after the first 1: choose 2 (remain 5), then 5 gives 0: **save [1, 2, 5]**.
3. Still at remain 7: 5 leaves 2, dead. 6 leaves 1, dead. 7 leaves 0: **save [1, 7]**. 10 > 7: break.
4. Back at the top level: the second 1 is a repeat of the first at this level: skip.
5. Choose 2 (remain 6): 5 leaves 1, dead. 6 leaves 0: **save [2, 6]**. 7 > 6: break.
6. Choose 5 (remain 3): 6 > 3, break. Choose 6, 7: nothing fits. 10 > 8: break.

Answer: `[[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]`.""",
        chunks=[
            dict(code="""class Solution:
    def cover_bill(self, cards: List[int], bill: int) -> List[List[int]]:
        cards = sorted(cards)
        result, path = [], []""",
                 explain="""**Sort**: both the duplicate skip and the early break depend on it."""),
            dict(code="""        def backtrack(start, remain):
            if remain == 0:
                result.append(path[:])
                return""",
                 explain="""**Base case**: the bill is exactly covered. Save a copy."""),
            dict(code="""            for i in range(start, len(cards)):
                if i > start and cards[i] == cards[i - 1]:
                    continue
                if cards[i] > remain:
                    break""",
                 explain="""**Two filters.**
- Same value as the previous card at this level: its answers were already produced, skip.
- Card bigger than what is left: so is every later card (sorted), stop the loop."""),
            dict(code="""                path.append(cards[i])
                backtrack(i + 1, remain - cards[i])
                path.pop()""",
                 explain="""**Choose, explore, un-choose.** `i + 1` because this physical card can't be used again."""),
            dict(code="""        backtrack(0, bill)
        return result""",
                 explain="""**Start** with the whole bill remaining."""),
        ],
    ),
    "bt-grid-word": dict(
        restate="""A grid of letters. Can you spell the target word by starting on some cell and stepping up, down, left or right for each next letter, never reusing a cell?

Tiny example: grid [[A, B], [C, D]], word "ABA": after A and B, the only A is already used, so False.""",
        brute="""Generate every path of length len(word) from every cell and compare its letters to the word. From each cell a path has up to 4 directions at each step, so roughly rows * cols * 4^L paths. Without stopping early on a wrong letter, almost all of that work is wasted.

In code:

```python
class Solution:
    def can_trace(self, board: List[List[str]], target: str) -> bool:
        rows, cols = len(board), len(board[0])

        def walk(r, c, path):  # try every path of the right length, with no early stop
            if r < 0 or r >= rows or c < 0 or c >= cols or (r, c) in path:
                return False
            path = path + [(r, c)]
            if len(path) == len(target):  # only now look at the letters
                letters = "".join(board[a][b] for a, b in path)
                return letters == target
            return (walk(r + 1, c, path) or walk(r - 1, c, path) or
                    walk(r, c + 1, path) or walk(r, c - 1, path))

        for r in range(rows):
            for c in range(cols):
                if walk(r, c, []):
                    return True
        return False
```""",
        insight="""This is backtracking on a grid (also called DFS, depth-first search). The choice at each step is "which neighbor holds the next letter".
- **Prune** the moment a cell is off the board, already used, or the wrong letter.
- **Choose** = mark the cell used (overwrite with '#'), **explore** the 4 neighbors for the next letter, **un-choose** = restore the letter.

"A cell may be used at most once in the same word" is the hint that you need the mark and restore steps: the cell is only blocked for the current path, not forever.""",
        trace="""Example 1: board rows `C A T / X R S / Y E D`, word "CARE".

| Call | Cell | Letter vs needed | Result |
| --- | --- | --- | --- |
| dfs(0,0,0) | C | C == C | mark, try neighbors |
| dfs(1,0,1) | X | X != A | False |
| dfs(0,1,1) | A | A == A | mark, try neighbors |
| dfs(1,1,2) | R | R == R | mark |
| dfs(2,1,3) | E | E == E | mark |
| dfs(3,1,4) | | i == 4 == len | **True** |

True bubbles up through the `or`, each cell is restored on the way out, and `can_trace` returns True.""",
        chunks=[
            dict(code="""class Solution:
    def can_trace(self, board: List[List[str]], target: str) -> bool:
        rows, cols = len(board), len(board[0])""",
                 explain="""**Grid size**, needed for the bounds checks."""),
            dict(code="""        def dfs(r, c, i):
            if i == len(target):
                return True
            if r < 0 or r >= rows or c < 0 or c >= cols or board[r][c] != target[i]:
                return False""",
                 explain="""**Base case and pruning.**
- `i == len(target)`: every letter was matched on the way down.
- Otherwise reject a cell that is off the board, or doesn't hold `target[i]`. The bounds checks come first so `board[r][c]` is never read out of range. A used cell holds '#', which never matches, so this one check also blocks reuse."""),
            dict(code="""            saved = board[r][c]
            board[r][c] = "#"
            found = (dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or
                     dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1))""",
                 explain="""**Choose and explore.** Remember the letter, mark the cell as used, then look for `target[i + 1]` in the four neighbors. `or` stops as soon as one direction succeeds."""),
            dict(code="""            board[r][c] = saved
            return found""",
                 explain="""**Un-choose.** Put the letter back so other paths (including ones from other starting cells) can use this cell."""),
            dict(code="""        for r in range(rows):
            for c in range(cols):
                if dfs(r, c, 0):
                    return True
        return False""",
                 explain="""**Try every starting cell.** The word may start anywhere. If no start works, the answer is False."""),
        ],
    ),
    "bt-palindrome-cuts": dict(
        restate="""Cut a string into consecutive pieces so that every piece reads the same forwards and backwards. List every way to do it.

Tiny example: "abc" can only be cut into single letters: [a, b, c].""",
        brute="""A string of length n has n - 1 gaps, and each gap is cut or not: 2^(n-1) ways. Check each way's pieces. With n = 12 that is 2048 splits, fine, but it builds many splits whose first piece already fails. Backtracking checks the first piece before going further.

In code:

```python
class Solution:
    def mirror_cuts(self, s: str) -> List[List[str]]:
        n = len(s)
        out = []
        for mask in range(1 << (n - 1)):  # bit i is 1 when we cut after position i
            pieces = []
            last = 0  # where the current piece starts
            for i in range(n - 1):
                if mask >> i & 1:
                    pieces.append(s[last:i + 1])
                    last = i + 1
            pieces.append(s[last:])
            if all(p == p[::-1] for p in pieces):
                out.append(pieces)
        return out
```""",
        insight="""Think of the choice as "**where does the next piece end?**". From position `start`, the next piece is `s[start:end]` for each `end`. If that piece is not a palindrome, **prune** (skip it). If it is, choose it and solve the rest from `end`. When `start` reaches the end of the string, the path is a complete partition.

"Every way to split/partition" with a small n is a classic backtracking signal.""",
        trace="""Example 1: "noon".

1. start 0: piece "n" is a palindrome. start 1: "o" ok. start 2: "o" ok. start 3: "n" ok. start 4 = end: **save [n, o, o, n]**.
2. Back at start 3: no longer pieces. Back at start 2: "on" is not a palindrome, skip.
3. Back at start 1: "oo" ok, then start 3: "n": **save [n, oo, n]**. "oon" is not a palindrome.
4. Back at start 0: "no" no, "noo" no, "noon" yes: **save [noon]**.""",
        chunks=[
            dict(code="""class Solution:
    def mirror_cuts(self, s: str) -> List[List[str]]:
        result, path = [], []""",
                 explain="""**State.** `path` is the list of pieces cut so far."""),
            dict(code="""        def backtrack(start):
            if start == len(s):
                result.append(path[:])
                return""",
                 explain="""**Base case.** Everything before `start` is already cut. When `start` is the length of the string, nothing remains, so the path is a full partition. Save a copy."""),
            dict(code="""            for end in range(start + 1, len(s) + 1):
                piece = s[start:end]
                if piece != piece[::-1]:
                    continue""",
                 explain="""**Choose where the next piece ends, and prune.** `s[start:end]` stops before `end`, so `end` must go up to `len(s)` to allow the last piece. `piece[::-1]` is the piece reversed; if they differ it is not a palindrome, so skip it."""),
            dict(code="""                path.append(piece)
                backtrack(end)
                path.pop()""",
                 explain="""**Choose, explore, un-choose.** The rest of the string begins at `end`."""),
            dict(code="""        backtrack(0)
        return result""",
                 explain="""**Start** at the beginning of the string."""),
        ],
    ),
    "bt-queens-count": dict(
        restate="""Place n queens on an n by n chessboard so no two share a row, a column, or a diagonal. Count how many such placements exist.

Tiny example: n = 1 has 1 placement; n = 2 and n = 3 have none.""",
        brute="""Choose n squares out of n^2 and check them: C(64, 8) is about 4.4 * 10^9 for n = 8. Even "one queen per row, any column" is n^n = 16.7 million for n = 8 and 10^10 for n = 10, mostly invalid.

In code:

```python
class Solution:
    def count_layouts(self, n: int) -> int:
        def safe(layout):  # layout[r] is the column of the queen in row r
            for r1 in range(n):
                for r2 in range(r1 + 1, n):
                    if layout[r1] == layout[r2]:  # same column
                        return False
                    if abs(layout[r1] - layout[r2]) == r2 - r1:  # same diagonal
                        return False
            return True

        count = 0
        for layout in product(range(n), repeat=n):  # one queen per row, any column
            if safe(layout):
                count += 1
        return count
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Two observations shrink the search:
1. Every row has **exactly one** queen, so decide **row by row**: the choice at level r is the column for row r.
2. A square (r, c) is attacked if its column is taken, or its diagonal is taken. All squares on one '\\' diagonal share the value `r - c`, and on one '/' diagonal they share `r + c`. Keep three **sets** for O(1) checks, and **prune** any attacked square.

Choose = add to the three sets; un-choose = remove from them.""",
        trace="""Example 1: n = 4 (row: column choices).

1. Row 0, col 0. Row 1: cols 0, 1 attacked; col 2 ok. Row 2: every column attacked. Undo row 1, try col 3. Row 2: col 1 ok. Row 3: all attacked. Dead end, back up to row 0.
2. Row 0, col 1. Row 1: col 3. Row 2: col 0. Row 3: col 2. **Count 1.**
3. Row 0, col 2. Row 1: col 0. Row 2: col 3. Row 3: col 1. **Count 2.**
4. Row 0, col 3: no completions.

Answer **2**.""",
        chunks=[
            dict(code="""class Solution:
    def count_layouts(self, n: int) -> int:
        cols, diag, anti = set(), set(), set()""",
                 explain="""**What is attacked.** Taken columns; taken '\\' diagonals named by `r - c`; taken '/' diagonals named by `r + c`."""),
            dict(code="""        def backtrack(r):
            if r == n:
                return 1
            total = 0""",
                 explain="""**Return a count.** Rows 0 to r - 1 hold safe queens. If r == n every row is filled: that is 1 layout. Otherwise we add up the layouts from each choice in this row."""),
            dict(code="""            for c in range(n):
                if c in cols or r - c in diag or r + c in anti:
                    continue""",
                 explain="""**Try each column, prune attacked squares.** No row check is needed because we put exactly one queen in each row."""),
            dict(code="""                cols.add(c); diag.add(r - c); anti.add(r + c)
                total += backtrack(r + 1)
                cols.remove(c); diag.remove(r - c); anti.remove(r + c)
            return total""",
                 explain="""**Choose, explore, un-choose.** Claim the column and both diagonals, count how many ways the rows below can be finished, then free them for the next column. (Semicolons put several statements on one line.)"""),
            dict(code="""        return backtrack(0)""",
                 explain="""**Start** at row 0 with an empty board."""),
        ],
    ),
    "bt-queens-boards": dict(
        restate="""Same puzzle as counting queen layouts, but now return each layout drawn as n strings, one per row, with 'Q' for a queen and '.' for an empty square.

Tiny example: n = 1 gives `[["Q"]]`.""",
        brute="""Try every permutation of columns (one queen per row and per column, n! of them) and keep those with no shared diagonal. For n = 10 that is 3.6 million permutations, each checked in O(n). Backtracking cuts a branch the moment two queens share a diagonal, which removes most of them.

In code:

```python
class Solution:
    def all_layouts(self, n: int) -> List[List[str]]:
        def safe(columns):  # columns[r] is the column of the queen in row r
            for r1 in range(n):
                for r2 in range(r1 + 1, n):
                    if abs(columns[r1] - columns[r2]) == r2 - r1:  # same diagonal
                        return False
            return True

        out = []
        for columns in permutations(range(n)):  # one queen per row and per column
            if safe(columns):
                board = []
                for c in columns:
                    board.append("." * c + "Q" + "." * (n - c - 1))
                out.append(board)
        return out
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Exactly the counting solution, plus a **path** that records which column each row's queen is in (`queen_col`). At the base case, draw the board from that path.

The drawing trick: a row with its queen in column c is `"." * c + "Q" + "." * (n - c - 1)`, which is c dots, a Q, and the remaining dots.""",
        trace="""Example 1: n = 4. The search is the same as in the counting version and finds `queen_col = [1, 3, 0, 2]` then `[2, 0, 3, 1]`.

Drawing `[1, 3, 0, 2]`:

| Row | c | String |
| --- | --- | --- |
| 0 | 1 | `.Q..` |
| 1 | 3 | `...Q` |
| 2 | 0 | `Q...` |
| 3 | 2 | `..Q.` |""",
        chunks=[
            dict(code="""class Solution:
    def all_layouts(self, n: int) -> List[List[str]]:
        result, queen_col = [], []
        cols, diag, anti = set(), set(), set()""",
                 explain="""**State.** `queen_col[r]` is the column of the queen in row r (this is the path). The three sets mark attacked columns and diagonals."""),
            dict(code="""        def backtrack(r):
            if r == n:
                result.append(["." * c + "Q" + "." * (n - c - 1) for c in queen_col])
                return""",
                 explain="""**Base case: draw the board.** For each row, build c dots, a 'Q', then the dots that fill the rest of the row. The list comprehension creates brand new strings, so there is no need to copy anything."""),
            dict(code="""            for c in range(n):
                if c in cols or r - c in diag or r + c in anti:
                    continue""",
                 explain="""**Prune attacked squares**, exactly as in the counting version."""),
            dict(code="""                cols.add(c); diag.add(r - c); anti.add(r + c)
                queen_col.append(c)
                backtrack(r + 1)
                queen_col.pop()
                cols.remove(c); diag.remove(r - c); anti.remove(r + c)""",
                 explain="""**Choose, explore, un-choose.** Place the queen (sets and path), fill the next rows, then undo every piece of state."""),
            dict(code="""        backtrack(0)
        return result""",
                 explain="""**Start** at row 0. For n = 2 or 3 nothing is ever saved, so the result is an empty list."""),
        ],
    ),
}

_EXTRA_GUIDED = {
    "bt-phone-words": [
        dict(kind="mcq", q="In the decision tree for digits \"29\", what does one level of the tree correspond to?",
             options=["One letter of the alphabet", "One digit of the input", "One finished string", "One key on the whole keypad"],
             answer=1, explain="Level i chooses the letter for digits[i]. The branches at that level are the letters on that key."),
        dict(kind="mcq", q="What should `keypad_codes(\"\")` return?",
             options=["[\"\"]", "[]", "None", "An error"],
             answer=1, explain="The statement says an empty input gives an empty list. Without a special check the base case would add the empty string."),
        dict(kind="fill", q="Fill in the base case and the loop over letters.",
             code="if i == ___:\n    result.append(\"\".join(path))\n    return\nfor ch in keys[___]:\n    path.append(ch)\n    backtrack(i + 1)\n    path.pop()",
             blanks=["len(digits)", "digits[i]"], explain="Stop when every digit has a letter; at level i branch over the letters of digits[i]."),
    ],
    "bt-coin-combos": [
        dict(kind="mcq", q="A price may be used many times. After choosing prices[i], which index should the recursive call start from?",
             options=["0", "i", "i + 1", "len(prices)"],
             answer=1, explain="Starting at i allows reusing the same price. Starting at 0 would rebuild the same multiset in other orders; i + 1 would forbid reuse."),
        dict(kind="mcq", q="Prices are sorted and prices[i] > remain. What should the loop do?",
             options=["continue to the next price", "break out of the loop", "return the path", "subtract anyway"],
             answer=1, explain="Every later price is at least as big, so none of them fit either. break skips them all."),
        dict(kind="fill", q="Fill in the prune and the recursive call.",
             code="for i in range(start, len(prices)):\n    if prices[i] > remain:\n        ___\n    path.append(prices[i])\n    backtrack(___, remain - prices[i])\n    path.pop()",
             blanks=["break", "i"], explain="Stop at the first price that overshoots, and recurse with i so the price can be reused."),
    ],
    "bt-subsets-dupes": [
        dict(kind="mcq", q="For `[1, 2, 2]`, plain subsets backtracking returns `[2]` twice. Where do the two copies come from?",
             options=["Two different tree levels", "Picking the first 2 and the second 2 at the same level", "The empty set", "Sorting"],
             answer=1, explain="At one level (same start) both 2s start a branch, and those branches are identical. Skip the second one."),
        dict(kind="mcq", q="Which skip condition is correct after sorting?",
             options=["`i > 0 and snacks[i] == snacks[i - 1]`", "`i > start and snacks[i] == snacks[i - 1]`", "`snacks[i] in path`", "`snacks[i] == snacks[start]`"],
             answer=1, explain="With i > 0, a deeper level could never take the second 2 right after the first, so [2, 2] would be lost. `in path` would forbid repeats entirely."),
        dict(kind="fill", q="Fill in the sort and the skip.",
             code="snacks = ___(snacks)\n...\nfor i in range(start, len(snacks)):\n    if i > ___ and snacks[i] == snacks[i - 1]:\n        continue",
             blanks=["sorted", "start"], explain="Sort so equal values are adjacent, then skip a repeat only within the same level."),
    ],
    "bt-combo-once": [
        dict(kind="mcq", q="Each card may be used once. Which index does the recursive call get?",
             options=["i", "i + 1", "start", "0"], answer=1,
             explain="i + 1 moves past the card just used. i would allow reusing it."),
        dict(kind="mcq", q="Cards sorted `[1, 1, 2]`, bill 3. At the top level, after exploring the first 1, should you also start a branch with the second 1?",
             options=["Yes, it is a different card", "No, it would produce the same answers as the first 1", "Only if the bill is even", "Only at deeper levels"],
             answer=1, explain="Same value at the same level means the same set of answers. Skipping it avoids duplicate [1, 2] results. (The second 1 can still be used deeper, as in [1, 1, ...].)"),
        dict(kind="fill", q="Fill in the two filters inside the loop.",
             code="if i > start and cards[i] == ___:\n    continue\nif cards[i] > ___:\n    break",
             blanks=["cards[i - 1]|cards[i-1]", "remain"], explain="Skip a repeat of the previous value at this level, and stop when a card exceeds what is left."),
    ],
    "bt-grid-word": [
        dict(kind="mcq", q="How do you stop a path from reusing a cell?",
             options=["Never revisit any cell for the rest of the program", "Mark the cell while it is on the current path, and restore it when you back out", "Only move right and down", "Check the word for repeated letters"],
             answer=1, explain="A cell is only off limits for the current path. Other paths, including ones from other start cells, may use it, so you must restore it."),
        dict(kind="mcq", q="dfs(r, c, i) is called with r = -1. What should happen?",
             options=["Wrap around to the last row", "Return False before reading the board", "Return True", "Raise an IndexError"],
             answer=1, explain="Off the board means this direction fails. Check bounds before indexing; note that board[-1] would silently read the last row in Python."),
        dict(kind="fill", q="Fill in the mark and the restore.",
             code="saved = board[r][c]\nboard[r][c] = ___\nfound = (dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or\n         dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1))\nboard[r][c] = ___\nreturn found",
             blanks=["\"#\"|'#'", "saved"], explain="Overwrite the cell with a character no word uses, then put the saved letter back."),
    ],
    "bt-palindrome-cuts": [
        dict(kind="mcq", q="What is the choice made at each level of the decision tree?",
             options=["Which letter to delete", "Where the next piece ends", "Whether to reverse the string", "Which piece to sort"],
             answer=1, explain="From position start, the next piece is s[start:end]; the branches are the possible ends."),
        dict(kind="mcq", q="When is a partition complete?",
             options=["When the path has 2 pieces", "When start == len(s)", "When a piece has length 1", "When the last piece is a palindrome"],
             answer=1, explain="Every character before start is already placed in a piece, so start == len(s) means the whole string is cut."),
        dict(kind="fill", q="Fill in the loop range and the palindrome test.",
             code="for end in range(start + 1, ___):\n    piece = s[start:end]\n    if piece != piece[___]:\n        continue",
             blanks=["len(s) + 1|len(s)+1", "::-1"], explain="end must reach len(s) to allow the last piece, and piece[::-1] reverses it."),
    ],
    "bt-queens-count": [
        dict(kind="mcq", q="Why can we place exactly one queen per row and loop over columns?",
             options=["Queens can't share a row, and there are n queens for n rows", "It is faster to loop over columns", "Rows don't matter for queens", "To avoid recursion"],
             answer=0, explain="n queens, n rows, at most one per row: each row has exactly one. So level r of the recursion picks the column for row r."),
        dict(kind="mcq", q="Squares (2, 0) and (4, 2) are on the same '\\' diagonal. What do they share?",
             options=["r + c", "r - c", "r * c", "Nothing"], answer=1,
             explain="2 - 0 = 2 and 4 - 2 = 2. Along a '\\' diagonal both r and c grow by 1, so r - c stays fixed. On '/' diagonals r + c stays fixed."),
        dict(kind="fill", q="Fill in the safety check.",
             code="if c in cols or ___ in diag or ___ in anti:\n    continue",
             blanks=["r - c|r-c", "r + c|r+c"], explain="diag holds r - c values, anti holds r + c values."),
    ],
    "bt-queens-boards": [
        dict(kind="mcq", q="You already know how to count layouts. What extra state do you need to draw them?",
             options=["The whole board as a 2-D list, copied at every step", "The column of the queen in each row", "Nothing extra", "A set of rows"],
             answer=1, explain="queen_col[r] = c is enough to draw every row at the end."),
        dict(kind="mcq", q="n = 4 and the queen in some row is in column 2. Which string draws that row?",
             options=["\"Q...\"", "\"..Q.\"", "\".Q..\"", "\"...Q\""], answer=1,
             explain="Two dots, a Q, then 4 - 2 - 1 = 1 dot."),
        dict(kind="fill", q="Fill in the row drawing.",
             code="result.append([\".\" * ___ + \"Q\" + \".\" * (n - c - 1) for c in queen_col])",
             blanks=["c"], explain="c dots before the queen; the rest after it."),
    ],
}

for _p in PROBLEMS:
    _p["learn"] = _LEARN[_p["id"]]
    if _p["id"] in _EXTRA_GUIDED:
        _p["guided"] = (_p.get("guided") or []) + _EXTRA_GUIDED[_p["id"]]
