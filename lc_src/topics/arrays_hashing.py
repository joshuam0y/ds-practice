"""Patterns: Arrays & Hashing."""
from lc_helpers import frame, array, hashmap, text, ints, distinct_ints, word

# ---------- Visualizer traces ----------

PAIR_CODE = """def pair_indices(nums, target):
    seen = {}                      # value -> index where we saw it
    for i, x in enumerate(nums):
        need = target - x          # the partner x is waiting for
        if need in seen:           # O(1) lookup instead of a scan
            return [seen[need], i]
        seen[x] = i                # remember x for later values
    return []"""


def trace_pair_map():
    nums, target = [7, 2, 11, 4, 5, 9], 9
    seen = {}
    frames = [frame(f"Unsorted list, target {target}. The map starts empty. It will remember every value we have passed.",
                    array(nums, "nums"), hashmap(seen, "seen"), line=2, vars={"i": "-", "x": "-", "need": "-"})]
    for i, x in enumerate(nums):
        need = target - x
        frames.append(frame(f"i = {i}, x = {x}. To reach {target}, x needs a partner of {target} - {x} = {need}. Is {need} in the map?",
                            array(nums, "nums", {"i": i}, highlight=[i], done=list(range(i))), hashmap(seen, "seen"),
                            line=4, vars={"i": i, "x": x, "need": need}))
        if need in seen:
            j = seen[need]
            frames.append(frame(f"Yes: {need} was seen at index {j}. Return [{j}, {i}]. One pass, each lookup O(1).",
                                array(nums, "nums", {"i": i}, highlight=[j, i]), hashmap(seen, "seen", highlight=[need]),
                                text(f"[{j}, {i}]", "return"), line=6, vars={"i": i, "x": x, "need": need}))
            return frames
        seen[x] = i
        frames.append(frame(f"No. Store {x} -> {i} so a later value can find it.",
                            array(nums, "nums", {"i": i}, done=list(range(i + 1))), hashmap(seen, "seen", highlight=[x]),
                            line=7, vars={"i": i, "x": x, "need": need}))
    return frames


PREFIX_CODE = """def build_prefix(nums):
    prefix = [0] * (len(nums) + 1)   # prefix[i] = sum of nums[:i]
    for i, x in enumerate(nums):
        prefix[i + 1] = prefix[i] + x  # running total
    return prefix

def range_sum(prefix, lo, hi):       # sum of nums[lo..hi]
    return prefix[hi + 1] - prefix[lo]"""


def trace_prefix():
    nums = [3, -1, 4, 2, 5]
    prefix = [0] * (len(nums) + 1)
    frames = [frame("prefix[i] will hold the sum of the first i values. prefix[0] = 0 means 'sum of nothing'.",
                    array(nums, "nums"), array(prefix, "prefix", highlight=[0]), line=2, vars={"i": "-", "x": "-"})]
    for i, x in enumerate(nums):
        prefix[i + 1] = prefix[i] + x
        frames.append(frame(f"prefix[{i + 1}] = prefix[{i}] + nums[{i}] = {prefix[i]} + {x} = {prefix[i + 1]}.",
                            array(nums, "nums", {"i": i}, highlight=[i]), array(prefix, "prefix", {"i+1": i + 1}, highlight=[i + 1]),
                            line=4, vars={"i": i, "x": x}))
    lo, hi = 1, 3
    ans = prefix[hi + 1] - prefix[lo]
    frames.append(frame(f"Query: sum of nums[{lo}..{hi}] = {nums[lo]} + {nums[lo + 1]} + {nums[hi]}. Instead of looping, take prefix[{hi + 1}] - prefix[{lo}] = {prefix[hi + 1]} - {prefix[lo]} = {ans}. O(1) per query.",
                        array(nums, "nums", window=[lo, hi]), array(prefix, "prefix", {"lo": lo, "hi+1": hi + 1}, highlight=[lo, hi + 1]),
                        text(ans, "range sum"), line=8, vars={"lo": lo, "hi": hi}))
    return frames


COUNT_CODE = """def count_subarrays(nums, k):
    counts = {0: 1}        # prefix sum -> how many times seen
    running = 0
    total = 0
    for x in nums:
        running += x                          # prefix sum ending here
        total += counts.get(running - k, 0)   # earlier prefixes that leave k
        counts[running] = counts.get(running, 0) + 1
    return total"""


def trace_prefix_count():
    nums, k = [1, 2, 1, 2, 1], 3
    counts = {0: 1}
    running = total = 0
    frames = [frame(f"Count subarrays summing to {k}. Seed the map with {{0: 1}}: an empty prefix, so a subarray that starts at index 0 can be counted.",
                    array(nums, "nums"), hashmap(counts, "counts"), line=2, vars={"x": "-", "running": 0, "total": 0})]
    for i, x in enumerate(nums):
        running += x
        need = running - k
        add = counts.get(need, 0)
        total += add
        msg = (f"x = {x}, running = {running}. A subarray ending here sums to {k} when an earlier prefix equals {running} - {k} = {need}. "
               + (f"Prefix {need} is in the map {add} time(s), so add {add}. total = {total}." if add else f"{need} is not in the map, add nothing."))
        frames.append(frame(msg, array(nums, "nums", {"i": i}, highlight=[i], done=list(range(i))),
                            hashmap(counts, "counts", highlight=[need] if add else []), line=7,
                            vars={"x": x, "running": running, "need (running - k)": need, "total": total}))
        counts[running] = counts.get(running, 0) + 1
        frames.append(frame(f"Record prefix {running} (now seen {counts[running]} time(s)).",
                            array(nums, "nums", {"i": i}, done=list(range(i + 1))), hashmap(counts, "counts", highlight=[running]),
                            line=8, vars={"x": x, "running": running, "total": total}))
    frames.append(frame(f"Done. {total} subarrays sum to {k}: [1,2], [2,1], [1,2], [2,1].",
                        array(nums, "nums"), hashmap(counts, "counts"), text(total, "return"), line=9,
                        vars={"x": "-", "running": running, "total": total}))
    return frames


LESSON = dict(
    title="Arrays & Hashing",
    summary="Trade a little memory for a lot of speed: a dict or set remembers what you have already seen, so a question that needs a second loop becomes an O(1) lookup.",
    signals=[
        "\"Have I seen this before?\" questions: duplicates, pairs that add to a target, a value's partner.",
        "Counting things: frequencies, most common, anagrams, \"same letters\".",
        "Grouping items that share a property (same sorted letters, same key).",
        "The input is **not sorted** and sorting would lose the original positions you must return.",
        "Sums of contiguous ranges (subarrays): think **prefix sums**, often with a hash map of prefix counts.",
        "A brute force with two nested loops where the inner loop only searches for one value.",
        "The problem asks for O(n) time and allows O(n) extra space.",
    ],
    idea="""Most array problems start with a brute force that has two nested loops: for each item, scan the rest to find something. The inner loop is a **search**, and searching a list is O(n).

A Python `dict` or `set` is a hash table. Looking up a key, adding a key, and checking `x in s` all cost **O(1) on average**. So if the inner loop is only looking for one specific value, replace it with a lookup in a hash table you fill as you go. Two loops become one: O(n^2) becomes O(n).

The three tools you will use over and over:

- **set** for "have I seen it?" (duplicates, membership, consecutive runs).
- **dict / Counter** for "how many?" or "where?" (frequencies, value -> index, key -> group).
- **prefix sums** for "sum of a range". `prefix[i]` is the total of the first `i` values, so any range sum is one subtraction. Pair it with a dict of prefix counts to count subarrays with a given sum.

A good hash key is the trick in harder problems: the sorted letters of a word (anagrams), a tuple of letter counts, or `(row, col)` / `(box, digit)` pairs (Sudoku).""",
    template="""from collections import Counter, defaultdict

def seen_before(nums):
    seen = set()                        # values we have passed
    for x in nums:                      # one pass, O(n)
        if x in seen:                   # O(1) average lookup
            return True                 # found the repeat
        seen.add(x)                     # remember it for later
    return False

def find_partner(nums, target):
    where = {}                          # value -> index
    for i, x in enumerate(nums):        # i is the position, x the value
        if target - x in where:         # is x's partner already stored?
            return [where[target - x], i]
        where[x] = i                    # store after checking, so x can't pair with itself
    return []

def group_by_key(items, key):
    groups = defaultdict(list)          # key -> list of items, new keys start as []
    for item in items:
        groups[key(item)].append(item)  # same key, same bucket
    return list(groups.values())

def count_subarrays_with_sum(nums, k):
    counts = Counter({0: 1})            # prefix sum 0 seen once (the empty prefix)
    running = total = 0
    for x in nums:
        running += x                    # sum of nums[0..i]
        total += counts[running - k]    # earlier prefixes that leave exactly k
        counts[running] += 1            # record this prefix
    return total""",
    example=dict(
        title="Find two positions that add to a target (unsorted)",
        problem="Given `nums = [7, 2, 11, 4, 5, 9]` and `target = 9`, return the two positions whose values add to 9.",
        walkthrough="""Brute force tries every pair: 15 pairs for 6 numbers, O(n^2). The inner loop is only searching for one value, `target - x`, so a dict can do that search in O(1).

1. `i = 0, x = 7`. Partner needed: 2. The map is empty. Store `7 -> 0`.
2. `i = 1, x = 2`. Partner needed: 7. **7 is in the map at index 0.** Return `[0, 1]`.

If the answer were later in the list, the map keeps growing by one entry per step and we still make only one pass. Note the order inside the loop: **check first, then store**. Storing first would let a value pair with itself (for `x = 4.5`, `target = 9`).""",
        visual=0,
    ),
    visuals=[
        dict(title="Hash map pair search (one pass)", code=PAIR_CODE, trace=trace_pair_map, given=dict(target=9)),
        dict(title="Prefix sums and an O(1) range query", code=PREFIX_CODE, trace=trace_prefix),
        dict(title="Counting subarrays with a prefix-count map", code=COUNT_CODE, trace=trace_prefix_count, given=dict(k=3)),
    ],
    complexity="""- **Time O(n):** one pass, and each dict or set operation is O(1) on average.
- **Space O(n):** in the worst case the map holds every value.
- Sorting-based keys cost more: grouping anagrams by `"".join(sorted(word))` is O(m log m) per word of length m. A 26-slot count tuple makes it O(m).
- The worst case for a hash table is O(n) per lookup (many collisions), but interviewers accept "O(1) average" for dict and set.""",
    interview="""1. "Brute force is two nested loops, O(n^2). The inner loop is just looking for one value."
2. "I can replace that search with a hash map lookup, which is O(1) on average. I'll fill the map as I scan."
3. "That's O(n) time and O(n) extra space for the map. It's a time for space trade."

If the interviewer asks for O(1) space, say what you would give up: sort first (O(n log n) time, but you lose the original indexes) or, for values in the range 1..n, use the array itself as the hash table (mark positions by sign or by swapping).""",
    mistakes=[
        "Storing a value in the map **before** checking for its partner, so a value pairs with itself.",
        "Using `x in some_list` inside a loop. That is O(n) per check and silently turns your solution into O(n^2). Convert to a set first.",
        "Using a list (unhashable) as a dict key. Convert it to a tuple: `tuple(counts)`.",
        "Forgetting to seed the prefix-count map with `{0: 1}`, which misses subarrays that start at index 0.",
        "Assuming a dict is sorted by key. It keeps insertion order, not sorted order.",
        "Sorting the input when you must return original indexes.",
    ],
    quiz=[
        dict(q="Why does `x in my_set` beat `x in my_list` for a large collection?",
             options=["Sets are sorted", "A set uses hashing, so the check is O(1) on average instead of a scan", "Lists cannot hold duplicates", "Sets use less memory"],
             answer=1, explain="A set hashes `x` straight to a bucket. A list has to compare `x` with each item until it finds it, O(n). Sets are not sorted and use more memory than lists."),
        dict(q="You want to bucket words that are anagrams of each other. Which dict key works?",
             options=["`word`", "`len(word)`", "`tuple(sorted(word))` or `''.join(sorted(word))`", "`set(word)`"],
             answer=2, explain="Anagrams have the same letters with the same counts, so the sorted letters are identical. `set(word)` loses counts (\"aab\" and \"abb\" collide) and a set is not hashable anyway."),
        dict(q="`prefix = [0, 3, 2, 6, 8, 13]` for `nums = [3, -1, 4, 2, 5]`. What is the sum of `nums[1..3]`?",
             options=["`prefix[3] - prefix[1]` = 4", "`prefix[4] - prefix[1]` = 5", "`prefix[4] - prefix[0]` = 8", "`prefix[3] - prefix[0]` = 6"],
             answer=1, explain="The sum of `nums[lo..hi]` is `prefix[hi + 1] - prefix[lo]`. Here 8 - 3 = 5, which is -1 + 4 + 2."),
        dict(q="In the prefix-count method for \"count subarrays summing to k\", why start with `counts = {0: 1}`?",
             options=["To avoid a KeyError", "So a subarray that starts at index 0 is counted when the running sum itself equals k", "Because the answer is at least 1", "It is not needed"],
             answer=1, explain="A subarray `nums[0..i]` has sum `running`. It is counted when `running - k` is in the map, which means 0 must be there before we start."),
    ],
    order=[
        "unsorted-pair-positions", "repeat-detector", "same-letter-mix", "letters-from-clippings", "one-to-one-letter-map",
        "pattern-word-match", "dominant-vote", "compact-sorted-unique", "merge-into-first-list", "shared-start",
        "roman-numeral-value", "find-text-position",
        "anagram-buckets", "most-common-k", "product-without-self", "sudoku-board-check", "longest-run-of-integers",
        "pack-unpack-strings", "shift-right-in-place", "count-sum-k-subarrays", "number-to-roman", "researcher-impact-score",
        "zigzag-rows", "flip-word-order",
        "smallest-absent-positive", "justify-paragraph",
    ],
)

PROBLEMS = []


# ---------- Random case helpers ----------

def _unique_pair(r):
    # Unsorted values with exactly one pair i < j adding to the target
    while True:
        n = r.randint(2, 14)
        a = [r.randint(-50, 50) for _ in range(n)]
        i, j = sorted(r.sample(range(n), 2))
        t = a[i] + a[j]
        if sum(1 for x in range(n) for y in range(x + 1, n) if a[x] + a[y] == t) == 1:
            return [a, t]


def _anagram_pair(r):
    w = word(r, r.randint(0, 10), "abcde")
    if r.random() < 0.5:
        t = "".join(r.sample(w, len(w)))
    else:
        t = word(r, r.randint(0, 10), "abcde")
    return [w, t]


def _majority(r):
    n = r.randint(1, 25)
    m = r.randint(-20, 20)
    k = n // 2 + 1 + r.randint(0, n - n // 2 - 1)
    rest = [r.randint(-20, 20) for _ in range(n - k)]
    rest = [x if x != m else m + 1 for x in rest]
    a = [m] * k + rest
    r.shuffle(a)
    return [a]


def _iso_pair(r):
    n = r.randint(1, 10)
    s = word(r, n, "abcd")
    if r.random() < 0.6:
        letters = list("wxyz")
        r.shuffle(letters)
        mp = dict(zip("abcd", letters))
        t = "".join(mp[c] for c in s)
        if r.random() < 0.3:
            i = r.randrange(n)
            t = t[:i] + r.choice("wxyz") + t[i + 1:]
    else:
        t = word(r, n, "wxyz")
    return [s, t]


def _pattern_case(r):
    n = r.randint(1, 7)
    p = word(r, n, "abc")
    pool = ["red", "blue", "gold", "jade"]
    r.shuffle(pool)
    mp = dict(zip("abc", pool))
    ws = [mp[c] for c in p]
    if r.random() < 0.4:
        ws[r.randrange(n)] = r.choice(pool)
    if r.random() < 0.15:
        ws.append(r.choice(pool))
    return [p, " ".join(ws)]


def _merge_case(r):
    m, n = r.randint(0, 8), r.randint(0, 8)
    a = sorted(ints(r, m, -20, 20))
    b = sorted(ints(r, n, -20, 20))
    return [a + [0] * n, m, b, n]


PROBLEMS += [
    dict(
        id="unsorted-pair-positions",
        title="Two Transactions That Hit the Target",
        difficulty="Easy",
        tags=["Hash Map", "Array"],
        statement="""An auditor has a list of transaction amounts `nums` (not sorted) and a target amount `target`. Exactly one pair of **different** positions `i < j` has `nums[i] + nums[j] == target`.

Return `[i, j]` (0-based, smaller position first).""",
        fn="pair_positions",
        params=[("nums", "List[int]"), ("target", "int")],
        ret="List[int]",
        examples=[
            dict(args=[[7, 2, 11, 4, 5, 9], 9], explain="nums[0] + nums[1] = 7 + 2 = 9."),
            dict(args=[[4, -3, 10, 8], 5], explain="nums[1] + nums[3] = -3 + 8 = 5."),
            dict(args=[[6, 6], 12], explain="The same value can be used twice if it appears at two positions."),
        ],
        constraints=["2 <= len(nums) <= 10^4", "-10^9 <= nums[i], target <= 10^9", "Exactly one valid pair exists."],
        hints=[
            "Brute force checks every pair. What is the inner loop really searching for?",
            "For a value x, the only partner that works is target - x.",
            "Keep a dict from value to index of everything you have passed. Check it before you add the current value.",
        ],
        solution="""class Solution:
    def pair_positions(self, nums: List[int], target: int) -> List[int]:
        seen = {}
        for i, x in enumerate(nums):
            need = target - x
            if need in seen:
                return [seen[need], i]
            seen[x] = i
        return []
""",
        walkthrough=[
            ["seen = {}", "A dict that maps a value we already passed to the index where we saw it."],
            ["for i, x in enumerate(nums):", "Walk the list once. `enumerate` gives the index `i` and the value `x` together."],
            ["need = target - x", "The one value that would complete a pair with x."],
            ["if need in seen:", "Dict membership is O(1) on average. This replaces the whole inner loop of the brute force."],
            ["return [seen[need], i]", "The partner came earlier, so its index is smaller. Put it first."],
            ["seen[x] = i", "No partner yet, so remember x. We store it after checking so x can never pair with itself."],
            ["return []", "Never reached when a pair is guaranteed, but keeps the function well defined."],
        ],
        approach="One pass with a dict from value to index. For each value, look up `target - x`; if it was seen, return both indexes, otherwise store the value.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[1, 2], 3], note="smallest input, the pair is the whole list"),
            dict(args=[[3, 3, 4], 6], note="duplicate values form the pair"),
            dict(args=[[3, 2, 4], 6], note="must not pair 3 with itself"),
            dict(args=[[-1, -2, -3, -4], -7], note="all negative"),
            dict(args=[[0, 5, 0], 0], note="two zeros"),
            dict(args=[[10**9, -10**9, 7], 0], note="extreme values"),
            dict(args=[[1, 9, 2, 8, 30], 38], note="pair at the very end"),
            dict(args=[[5, 1, 1, 1, 1, 4], 9], note="pair is first and last"),
        ],
        gen=_unique_pair,
        brute="""class Solution:
    def pair_positions(self, nums, target):
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    return [i, j]
""",
        guided=[
            dict(kind="mcq", q="Brute force uses two loops: for each `i`, scan every `j > i`. For a fixed `x = nums[i]`, what is the inner loop searching for?",
                 options=["The largest value", "The single value `target - x`", "Any value smaller than x", "A value equal to x"],
                 answer=1, explain="Only `target - x` can complete the pair. A search for one specific value is exactly what a hash table does in O(1)."),
            dict(kind="mcq", q="You scan left to right and keep a dict of values you've passed. When should you add the current value to the dict?",
                 options=["Before checking for its partner", "After checking for its partner", "Only at the end of the loop over all values", "Never, store indexes in a list"],
                 answer=1, explain="Check first, then store. If you stored first, `x = 3` with `target = 6` would find itself."),
            dict(kind="fill", q="Fill in the lookup and the store.",
                 code="for i, x in enumerate(nums):\n    need = target - x\n    if need in ___:\n        return [seen[need], i]\n    seen[___] = i",
                 blanks=["seen", "x"], explain="Look up the partner in `seen`. If it is not there, map the current value x to its index."),
        ],
        mistake_hints={"wrong": "Return the earlier index first, and make sure a value can't pair with itself (check before storing).",
                       "TLE": "Two nested loops are O(n^2). Use a dict so the partner search is O(1)."},
    ),
    dict(
        id="repeat-detector",
        title="Any Account Number Repeated?",
        difficulty="Easy",
        tags=["Hash Set", "Array"],
        statement="""A bank exported a list of account numbers `nums`. Return `True` if any number appears at least twice, and `False` if every number is different.""",
        fn="has_repeat",
        params=[("nums", "List[int]")],
        ret="bool",
        examples=[
            dict(args=[[4, 1, 7, 1]], explain="1 appears twice."),
            dict(args=[[10, 20, 30]], explain="All different."),
        ],
        constraints=["0 <= len(nums) <= 10^5", "-10^9 <= nums[i] <= 10^9"],
        hints=[
            "Comparing every pair works but is O(n^2).",
            "What structure answers \"have I seen this before?\" in O(1)?",
            "Add each number to a set; if it is already in the set, you found a repeat. (Or compare `len(set(nums))` with `len(nums)`.)",
        ],
        solution="""class Solution:
    def has_repeat(self, nums: List[int]) -> bool:
        seen = set()
        for x in nums:
            if x in seen:
                return True
            seen.add(x)
        return False
""",
        walkthrough=[
            ["seen = set()", "An empty set for the numbers we have passed."],
            ["for x in nums:", "Look at each number once."],
            ["if x in seen:", "Set membership is O(1) on average."],
            ["return True", "We met x before, so it repeats. Stop early, no need to read the rest."],
            ["seen.add(x)", "First time we see x: remember it."],
            ["return False", "We read everything and never hit a repeat."],
        ],
        approach="Scan once with a set. The first number already in the set is a repeat. The one-liner `len(set(nums)) < len(nums)` is also O(n) but never stops early.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[]], note="empty list"),
            dict(args=[[5]], note="single element"),
            dict(args=[[2, 2]], note="two equal values"),
            dict(args=[[-1, 1]], note="negative and positive of the same size are different"),
            dict(args=[[0, 0, 0, 0]], note="all the same"),
            dict(args=[[10**9, -10**9, 10**9]], note="extreme values"),
            dict(args=[[1, 2, 3, 4, 5, 6, 7, 8, 9, 1]], note="repeat is first and last"),
            dict(args=[list(range(2000))], note="2000 distinct values"),
        ],
        gen=lambda r: [ints(r, r.randint(0, 30), -40, 40)],
        brute="""class Solution:
    def has_repeat(self, nums):
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] == nums[j]:
                    return True
        return False
""",
        guided=[
            dict(kind="mcq", q="Which approach answers this in O(n) time?",
                 options=["Two nested loops comparing every pair", "Sort, then compare neighbors", "Keep a set of numbers seen so far", "Binary search for each number"],
                 answer=2, explain="A set check is O(1), so one pass is O(n). Sorting then comparing neighbors also works but costs O(n log n). Nested loops are O(n^2)."),
            dict(kind="fill", q="Complete the loop.",
                 code="seen = set()\nfor x in nums:\n    if x ___ seen:\n        return True\n    seen.___(x)\nreturn False",
                 blanks=["in", "add"], explain="`x in seen` checks membership; `seen.add(x)` remembers it."),
        ],
        mistake_hints={"TLE": "Avoid `x in nums_list` or nested loops. A set makes each check O(1).",
                       "wrong": "Check the empty list (no repeats, so False)."},
    ),
    dict(
        id="same-letter-mix",
        title="Same Letters, Different Order",
        difficulty="Easy",
        tags=["Hash Map", "Counting", "String"],
        statement="""Two product codes `s` and `t` are "letter swaps" of each other if you can rearrange the characters of `s` to get exactly `t` (every character used the same number of times).

Return `True` if they are letter swaps, otherwise `False`.""",
        fn="same_letters",
        params=[("s", "str"), ("t", "str")],
        ret="bool",
        examples=[
            dict(args=["listen", "silent"], explain="Same letters, each used once."),
            dict(args=["aab", "abb"], explain="Same set of letters, but the counts differ."),
            dict(args=["", ""], explain="Two empty strings use no letters, so they match."),
        ],
        constraints=["0 <= len(s), len(t) <= 5 * 10^4", "`s` and `t` contain lowercase English letters."],
        hints=[
            "Order doesn't matter, only how many of each letter.",
            "If the lengths differ the answer is immediately False.",
            "Count letters in both strings (a dict or `Counter`) and compare the counts.",
        ],
        solution="""class Solution:
    def same_letters(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False
        counts = {}
        for ch in s:
            counts[ch] = counts.get(ch, 0) + 1
        for ch in t:
            if counts.get(ch, 0) == 0:
                return False
            counts[ch] -= 1
        return True
""",
        walkthrough=[
            ["if len(s) != len(t): return False", "Different lengths can never use the same letters the same number of times. Cheap early exit."],
            ["counts = {}", "Letter -> how many times it appears in s (and has not been matched yet)."],
            ["for ch in s: counts[ch] = counts.get(ch, 0) + 1", "Tally s. `get(ch, 0)` returns 0 for a letter we haven't seen yet."],
            ["for ch in t:", "Now spend the tallies on t's letters."],
            ["if counts.get(ch, 0) == 0: return False", "t needs a letter that s has run out of (or never had)."],
            ["counts[ch] -= 1", "Use up one copy of that letter."],
            ["return True", "Equal lengths and t never overspent, so every count ends at exactly 0."],
        ],
        approach="Count the letters of s, then subtract the letters of t, failing as soon as a count would go below zero. `Counter(s) == Counter(t)` is the same idea in one line.",
        complexity=["O(n)", "O(1) (at most 26 letters)"],
        tests=[
            dict(args=["a", "a"], note="single equal letter"),
            dict(args=["a", "b"], note="single different letter"),
            dict(args=["ab", "a"], note="different lengths"),
            dict(args=["", "a"], note="one empty string"),
            dict(args=["aaaa", "aaaa"], note="all the same letter"),
            dict(args=["abc", "abd"], note="one letter differs"),
            dict(args=["zyxw", "wxyz"], note="reversed"),
            dict(args=["aabbcc", "abcabc"], note="duplicates reordered"),
        ],
        gen=_anagram_pair,
        brute="""class Solution:
    def same_letters(self, s, t):
        return sorted(s) == sorted(t)
""",
        guided=[
            dict(kind="mcq", q="`\"aab\"` and `\"abb\"` contain the same set of letters. Why aren't they letter swaps?",
                 options=["They have different lengths", "The letter counts differ (two a's vs one a)", "They are in a different order", "They are letter swaps"],
                 answer=1, explain="Rearranging keeps counts. So you must compare how many of each letter, not just which letters appear."),
            dict(kind="mcq", q="Which check is correct and runs in O(n)?",
                 options=["`set(s) == set(t)`", "`sorted(s) == sorted(t)`", "Compare letter counts from a dict or Counter", "`s == t[::-1]`"],
                 answer=2, explain="Counts are exactly what must match, and counting is O(n). Sorting is also correct but O(n log n). Sets lose counts."),
            dict(kind="fill", q="Fill in the counting line and the spend line.",
                 code="for ch in s:\n    counts[ch] = counts.___(ch, 0) + 1\nfor ch in t:\n    if counts.get(ch, 0) == 0:\n        return False\n    counts[ch] ___ 1",
                 blanks=["get", "-="], explain="`dict.get(key, default)` avoids a KeyError for new letters. Each letter of t uses one copy."),
        ],
        mistake_hints={"wrong": "Did you compare sets? Sets ignore counts. Also check strings of different lengths.",
                       "KeyError": "Use `counts.get(ch, 0)` or a Counter so missing letters count as 0."},
    ),
    dict(
        id="letters-from-clippings",
        title="Build a Note From Clippings",
        difficulty="Easy",
        tags=["Hash Map", "Counting", "String"],
        statement="""You want to spell the string `note` using letters cut from the string `clippings`. Each letter in `clippings` can be used at most once.

Return `True` if `note` can be built, otherwise `False`.""",
        fn="can_build",
        params=[("note", "str"), ("clippings", "str")],
        ret="bool",
        examples=[
            dict(args=["cab", "abcd"], explain="Each needed letter is available."),
            dict(args=["moon", "mon"], explain="The note needs two o's, the clippings have one."),
        ],
        constraints=["1 <= len(note), len(clippings) <= 10^5", "Both contain lowercase English letters."],
        hints=[
            "Only counts matter.",
            "Count what the clippings offer, then spend those counts on the note.",
        ],
        solution="""class Solution:
    def can_build(self, note: str, clippings: str) -> bool:
        have = Counter(clippings)
        for ch in note:
            if have[ch] == 0:
                return False
            have[ch] -= 1
        return True
""",
        walkthrough=[
            ["have = Counter(clippings)", "Counter builds letter -> count in one O(n) call. Missing letters read as 0, never a KeyError."],
            ["for ch in note:", "Spend letters one at a time."],
            ["if have[ch] == 0: return False", "No copies left of a letter we need."],
            ["have[ch] -= 1", "Use one copy."],
            ["return True", "Every letter of the note was paid for."],
        ],
        approach="Count the supply with a Counter and subtract each needed letter. Equivalent one-liner: `not (Counter(note) - Counter(clippings))`.",
        complexity=["O(n + m)", "O(1) (26 letters)"],
        tests=[
            dict(args=["a", "a"], note="single letter available"),
            dict(args=["a", "b"], note="single letter missing"),
            dict(args=["aa", "a"], note="needs two copies, has one"),
            dict(args=["aa", "aab"], note="enough copies"),
            dict(args=["abc", "cba"], note="exact same letters"),
            dict(args=["zzz", "zzzzzz"], note="more than enough"),
            dict(args=["abcdefghijklmnopqrstuvwxyz", "zyxwvutsrqponmlkjihgfedcb"], note="missing only 'a'"),
            dict(args=["longnote", "a"], note="note longer than clippings"),
        ],
        gen=lambda r: [word(r, r.randint(1, 8), "abcd"), word(r, r.randint(1, 14), "abcde")],
        brute="""class Solution:
    def can_build(self, note, clippings):
        return all(note.count(c) <= clippings.count(c) for c in set(note))
""",
        mistake_hints={"wrong": "Each clipping letter is used at most once, so compare counts, not just whether the letter exists."},
    ),
    dict(
        id="one-to-one-letter-map",
        title="Consistent Letter Cipher",
        difficulty="Easy",
        tags=["Hash Map", "String"],
        statement="""A cipher replaces each letter with another character. It is **consistent** when the same letter always becomes the same character, and two different letters never become the same character (a letter may map to itself).

Given strings `s` and `t` of equal length, return `True` if some consistent cipher turns `s` into `t`.""",
        fn="consistent_cipher",
        params=[("s", "str"), ("t", "str")],
        ret="bool",
        examples=[
            dict(args=["foot", "beer"], explain="f->b, o->e, t->r. Each letter has one target and no target is shared."),
            dict(args=["ab", "cc"], explain="a and b would both have to become c."),
            dict(args=["aba", "xyz"], explain="a would have to become both x and z."),
        ],
        constraints=["1 <= len(s) == len(t) <= 5 * 10^4", "Both strings contain printable ASCII characters."],
        hints=[
            "Two things can go wrong: a letter maps to two targets, or two letters map to one target.",
            "One dict catches the first problem. What catches the second?",
            "Keep two dicts: s-letter -> t-letter and t-letter -> s-letter. Every pair must agree with both.",
        ],
        solution="""class Solution:
    def consistent_cipher(self, s: str, t: str) -> bool:
        forward, backward = {}, {}
        for a, b in zip(s, t):
            if forward.get(a, b) != b or backward.get(b, a) != a:
                return False
            forward[a] = b
            backward[b] = a
        return True
""",
        walkthrough=[
            ["forward, backward = {}, {}", "`forward` maps letters of s to letters of t; `backward` maps the other way."],
            ["for a, b in zip(s, t):", "Walk both strings together: a from s, b from t at the same position."],
            ["if forward.get(a, b) != b", "If a already has a target, it must be b. (`get(a, b)` returns b when a is new, so a new letter passes.)"],
            ["or backward.get(b, a) != a:", "If b is already claimed, it must be by a. This stops two letters sharing one target."],
            ["return False", "Either rule broke."],
            ["forward[a] = b; backward[b] = a", "Record the pairing both ways."],
            ["return True", "Every position agreed with one consistent cipher."],
        ],
        approach="Track the mapping in both directions with two dicts and reject the first conflict. A one-direction map alone would accept \"ab\" -> \"cc\".",
        complexity=["O(n)", "O(k) for k distinct characters"],
        tests=[
            dict(args=["a", "b"], note="single character"),
            dict(args=["a", "a"], note="maps to itself"),
            dict(args=["aa", "ab"], note="one letter, two targets"),
            dict(args=["ab", "aa"], note="two letters, one target"),
            dict(args=["abc", "bca"], note="a rotation of letters is fine"),
            dict(args=["aaaa", "zzzz"], note="all the same"),
            dict(args=["abab", "cdcd"], note="repeating pattern"),
            dict(args=["abab", "cddc"], note="pattern breaks late"),
            dict(args=["12 1", "ab a"], note="digits and spaces count as characters"),
        ],
        gen=_iso_pair,
        brute="""class Solution:
    def consistent_cipher(self, s, t):
        return [s.index(c) for c in s] == [t.index(c) for c in t]
""",
        mistake_hints={"wrong": "Did you only check one direction? \"ab\" -> \"cc\" must be False because two letters share a target."},
    ),
    dict(
        id="pattern-word-match",
        title="Sentence Follows the Pattern",
        difficulty="Easy",
        tags=["Hash Map", "String"],
        statement="""`pattern` is a string of letters and `s` is a sentence of words separated by single spaces. `s` follows the pattern when there is a one-to-one pairing between pattern letters and words: the same letter always means the same word, and different letters always mean different words. The number of words must equal the number of letters.

Return `True` if `s` follows `pattern`.""",
        fn="follows_pattern",
        params=[("pattern", "str"), ("s", "str")],
        ret="bool",
        examples=[
            dict(args=["abba", "up down down up"], explain="a = up, b = down."),
            dict(args=["abba", "up down down left"], explain="a would mean both up and left."),
            dict(args=["aa", "go stop"], explain="One letter cannot mean two different words."),
        ],
        constraints=["1 <= len(pattern) <= 300", "`pattern` has lowercase letters.", "1 <= len(s) <= 3000", "`s` is lowercase words separated by single spaces, no leading or trailing spaces."],
        hints=[
            "Split the sentence into words first and compare the counts.",
            "This is the consistent-cipher idea with words instead of letters.",
            "Keep letter -> word and word -> letter dicts.",
        ],
        solution="""class Solution:
    def follows_pattern(self, pattern: str, s: str) -> bool:
        words = s.split()
        if len(words) != len(pattern):
            return False
        to_word, to_letter = {}, {}
        for ch, w in zip(pattern, words):
            if to_word.get(ch, w) != w or to_letter.get(w, ch) != ch:
                return False
            to_word[ch] = w
            to_letter[w] = ch
        return True
""",
        walkthrough=[
            ["words = s.split()", "Turn the sentence into a list of words."],
            ["if len(words) != len(pattern): return False", "One word per letter is required. `zip` would silently drop extras, so check first."],
            ["to_word, to_letter = {}, {}", "Two dicts so the pairing is one-to-one in both directions."],
            ["for ch, w in zip(pattern, words):", "Pair each letter with its word."],
            ["if to_word.get(ch, w) != w or to_letter.get(w, ch) != ch: return False", "The letter already means another word, or the word is already taken by another letter."],
            ["to_word[ch] = w; to_letter[w] = ch", "Record the pairing both ways."],
            ["return True", "No conflicts."],
        ],
        approach="Split, check the lengths match, then verify a two-way mapping between letters and words.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=["a", "hello"], note="single letter and word"),
            dict(args=["a", "hello world"], note="more words than letters"),
            dict(args=["ab", "hi"], note="fewer words than letters"),
            dict(args=["ab", "hi hi"], note="two letters, same word"),
            dict(args=["aaaa", "x x x x"], note="all the same"),
            dict(args=["abc", "x y z"], note="all different"),
            dict(args=["abca", "x y z y"], note="breaks on the last word"),
            dict(args=["ba", "cat dog"], note="letters not in alphabet order"),
        ],
        gen=_pattern_case,
        brute="""class Solution:
    def follows_pattern(self, pattern, s):
        w = s.split()
        if len(w) != len(pattern):
            return False
        return [pattern.index(c) for c in pattern] == [w.index(x) for x in w]
""",
        mistake_hints={"wrong": "Check the word count first, and check both directions (two letters can't share a word)."},
    ),
    dict(
        id="dominant-vote",
        title="The Winning Ballot",
        difficulty="Easy",
        tags=["Hash Map", "Counting", "Array"],
        statement="""`votes` lists the candidate ID on each ballot. One candidate is guaranteed to have **more than half** of all ballots. Return that candidate's ID.

Follow-up: can you do it in O(1) extra space?""",
        fn="winner",
        params=[("votes", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[4, 7, 4]], explain="4 has 2 of 3 ballots."),
            dict(args=[[1, 1, 2, 2, 1, 3, 1]], explain="1 has 4 of 7 ballots."),
        ],
        constraints=["1 <= len(votes) <= 5 * 10^4", "-10^9 <= votes[i] <= 10^9", "A majority candidate always exists."],
        hints=[
            "Counting with a dict works in O(n) time and O(n) space.",
            "For O(1) space: pair each majority ballot with a different ballot and cancel them. What survives?",
            "Keep a `candidate` and a `count`. Same ID: count up. Different ID: count down. At zero, switch candidate.",
        ],
        solution="""class Solution:
    def winner(self, votes: List[int]) -> int:
        candidate, count = None, 0
        for v in votes:
            if count == 0:
                candidate = v
            count += 1 if v == candidate else -1
        return candidate
""",
        walkthrough=[
            ["candidate, count = None, 0", "The current leader and its unmatched lead."],
            ["for v in votes:", "One pass over the ballots."],
            ["if count == 0: candidate = v", "Every earlier ballot has been cancelled out, so start fresh with this one."],
            ["count += 1 if v == candidate else -1", "A matching vote adds to the lead; a different vote cancels one."],
            ["return candidate", "The majority has more than half the ballots, so it can't be fully cancelled and must be the survivor."],
        ],
        approach="Boyer-Moore voting: cancel pairs of different votes. Because the winner has more than all other ballots combined, it is the one left standing. A `Counter(votes).most_common(1)` answer is also fine (O(n) space).",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[9]], note="single ballot"),
            dict(args=[[2, 2]], note="two equal ballots"),
            dict(args=[[5, 5, 5, 5]], note="all the same"),
            dict(args=[[3, 1, 3]], note="winner at both ends"),
            dict(args=[[1, 2, 3, 3, 3]], note="winner arrives late"),
            dict(args=[[-7, -7, 0]], note="negative IDs"),
            dict(args=[[10**9, -10**9, 10**9]], note="extreme IDs"),
            dict(args=[[6, 6, 6, 1, 2, 3, 6]], note="other votes in the middle"),
        ],
        gen=_majority,
        brute="""class Solution:
    def winner(self, votes):
        return max(set(votes), key=votes.count)
""",
        mistake_hints={"wrong": "If you used voting, reset the candidate only when count is 0, before comparing."},
    ),
    dict(
        id="compact-sorted-unique",
        title="Squash Repeated Readings",
        difficulty="Easy",
        tags=["Array", "Two Pointers", "In Place"],
        statement="""`nums` is sorted in non-decreasing order. Rewrite it **in place** so that its first `k` slots hold each distinct value once, in the original sorted order, and return `k`. What you leave after position `k - 1` does not matter.

The judge checks the returned `k` and `nums[:k]`.""",
        fn="squash",
        params=[("nums", "List[int]")],
        ret="int",
        adapter="""def call(fn, nums):
    k = fn(nums)
    return [k, nums[:k]]
""",
        examples=[
            dict(args=[[1, 1, 2]], explain="k = 2, and nums starts with [1, 2]. The judge shows [k, nums[:k]]."),
            dict(args=[[0, 0, 1, 1, 1, 2, 3, 3]], explain="k = 4, nums starts with [0, 1, 2, 3]."),
        ],
        constraints=["1 <= len(nums) <= 3 * 10^4", "-100 <= nums[i] <= 100", "`nums` is sorted in non-decreasing order."],
        hints=[
            "Because the list is sorted, repeats sit next to each other.",
            "Keep a write position for the next distinct value, and a read position that scans.",
            "Write `nums[read]` when it differs from the last value you wrote.",
        ],
        solution="""class Solution:
    def squash(self, nums: List[int]) -> int:
        write = 1
        for read in range(1, len(nums)):
            if nums[read] != nums[write - 1]:
                nums[write] = nums[read]
                write += 1
        return write
""",
        walkthrough=[
            ["write = 1", "nums[0] is always kept, so the next distinct value goes to index 1."],
            ["for read in range(1, len(nums)):", "Scan every other value."],
            ["if nums[read] != nums[write - 1]:", "Compare with the last value we kept. In a sorted list, different means new."],
            ["nums[write] = nums[read]", "Copy the new value into the next free slot."],
            ["write += 1", "One more distinct value kept."],
            ["return write", "`write` counts the kept values, which is k."],
        ],
        approach="Fast and slow pointers. The slow pointer marks where the next distinct value goes; the fast pointer reads. Sorting guarantees a value is new exactly when it differs from the last one kept.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[5]], note="single element"),
            dict(args=[[2, 2, 2, 2]], note="all the same"),
            dict(args=[[1, 2, 3]], note="already distinct"),
            dict(args=[[-3, -3, -1, 0, 0]], note="negatives"),
            dict(args=[[-100, 100]], note="extreme values"),
            dict(args=[[1, 1, 1, 2]], note="last value is new"),
            dict(args=[[0, 1, 1, 1, 1]], note="tail of repeats"),
            dict(args=[sorted([i // 3 for i in range(300)])], note="many groups of three"),
        ],
        gen=lambda r: [sorted(ints(r, r.randint(1, 25), -10, 10))],
        brute="""class Solution:
    def squash(self, nums):
        vals = sorted(set(nums))
        nums[:len(vals)] = vals
        return len(vals)
""",
        mistake_hints={"wrong": "Return the count k, and make sure nums[:k] holds the distinct values in order (the judge reads the list too).",
                       "IndexError": "Start reading from index 1 and compare with nums[write - 1]."},
    ),
    dict(
        id="merge-into-first-list",
        title="Merge Two Sorted Ledgers In Place",
        difficulty="Easy",
        tags=["Array", "Two Pointers", "Sorting", "In Place"],
        statement="""`first` has length `m + n`: its first `m` values are sorted and the last `n` slots are placeholder zeros. `second` holds `n` sorted values.

Merge `second` into `first` so `first` becomes one sorted list of all `m + n` values. Modify `first` in place and return nothing.""",
        fn="merge_into",
        params=[("first", "List[int]"), ("m", "int"), ("second", "List[int]"), ("n", "int")],
        ret="None",
        inplace=0,
        examples=[
            dict(args=[[1, 4, 9, 0, 0], 3, [2, 10], 2], explain="first becomes [1, 2, 4, 9, 10]."),
            dict(args=[[0], 0, [3], 1], explain="first had no real values, so it becomes [3]."),
        ],
        constraints=["0 <= m, n <= 200", "len(first) == m + n", "-10^9 <= values <= 10^9", "Both real parts are sorted."],
        hints=[
            "Filling from the front would overwrite values in `first` you haven't used yet.",
            "Where is there free space? At the back.",
            "Compare the largest remaining values of both lists and place the larger one at the last free slot.",
        ],
        solution="""class Solution:
    def merge_into(self, first: List[int], m: int, second: List[int], n: int) -> None:
        i, j = m - 1, n - 1
        for k in range(m + n - 1, -1, -1):
            if j < 0:
                break
            if i >= 0 and first[i] > second[j]:
                first[k] = first[i]
                i -= 1
            else:
                first[k] = second[j]
                j -= 1
""",
        walkthrough=[
            ["i, j = m - 1, n - 1", "Pointers at the largest real value of each list."],
            ["for k in range(m + n - 1, -1, -1):", "`k` is the slot to fill, moving from the back of `first` toward the front."],
            ["if j < 0: break", "`second` is used up. What remains of `first` is already in place."],
            ["if i >= 0 and first[i] > second[j]:", "`first` still has values and its largest beats second's largest."],
            ["first[k] = first[i]; i -= 1", "Move it to slot k. Its old slot is now free to be overwritten later."],
            ["else: first[k] = second[j]; j -= 1", "Otherwise place second's value (ties go here, which is fine)."],
        ],
        approach="Merge from the back. The empty slots are at the end of `first`, so writing the largest values there never overwrites anything unread.",
        complexity=["O(m + n)", "O(1)"],
        tests=[
            dict(args=[[], 0, [], 0], note="both empty"),
            dict(args=[[5], 1, [], 0], note="second is empty"),
            dict(args=[[0, 0], 0, [1, 2], 2], note="first has no real values"),
            dict(args=[[4, 5, 6, 0, 0, 0], 3, [1, 2, 3], 3], note="all of second goes in front"),
            dict(args=[[1, 2, 3, 0, 0, 0], 3, [4, 5, 6], 3], note="all of second goes at the back"),
            dict(args=[[2, 2, 0, 0], 2, [2, 2], 2], note="all equal"),
            dict(args=[[-5, 0, 0, 0], 1, [-9, -5, 7], 3], note="negatives and a tie"),
            dict(args=[[-10**9, 10**9, 0], 2, [0], 1], note="extreme values"),
        ],
        gen=_merge_case,
        brute="""class Solution:
    def merge_into(self, first, m, second, n):
        first[:] = sorted(first[:m] + second)
""",
        mistake_hints={"wrong": "Fill from the back, and keep going until second is used up (leftover values of first are already in place).",
                       "IndexError": "Check `i >= 0` before reading first[i]."},
    ),
    dict(
        id="shared-start",
        title="Longest Shared Start",
        difficulty="Easy",
        tags=["String", "Array"],
        statement="""Given a list of file names `names`, return the longest string that every name starts with. Return `""` if they share no starting character.""",
        fn="shared_start",
        params=[("names", "List[str]")],
        ret="str",
        examples=[
            dict(args=[["report_q1", "report_q2", "repo"]], explain="All three start with \"repo\"."),
            dict(args=[["alpha", "beta"]], explain="Nothing in common."),
        ],
        constraints=["1 <= len(names) <= 200", "0 <= len(names[i]) <= 200", "Names contain lowercase letters, digits and underscores."],
        hints=[
            "The answer can be no longer than the shortest name.",
            "Check one column at a time: does every name have the same character at position i?",
        ],
        solution="""class Solution:
    def shared_start(self, names: List[str]) -> str:
        shortest = min(names, key=len)
        for i, ch in enumerate(shortest):
            for name in names:
                if name[i] != ch:
                    return shortest[:i]
        return shortest
""",
        walkthrough=[
            ["shortest = min(names, key=len)", "The prefix can't be longer than the shortest name, so use it as the reference and as a safe bound for indexes."],
            ["for i, ch in enumerate(shortest):", "Check column i, where the shortest name has character ch."],
            ["for name in names:", "Every name must agree in this column."],
            ["if name[i] != ch: return shortest[:i]", "First disagreement: the shared part is everything before column i."],
            ["return shortest", "Every column of the shortest name matched, so the whole shortest name is the answer."],
        ],
        approach="Vertical scan: compare column by column against the shortest name and stop at the first mismatch.",
        complexity=["O(total characters)", "O(1) extra"],
        tests=[
            dict(args=[["solo"]], note="single name"),
            dict(args=[["", "abc"]], note="an empty name"),
            dict(args=[["same", "same", "same"]], note="all the same"),
            dict(args=[["ab", "a"]], note="one name is a prefix of the other"),
            dict(args=[["x1", "x2", "y1"]], note="mismatch at the first column"),
            dict(args=[["data_2025", "data_2026"]], note="long shared part"),
            dict(args=[["abc", "abd", "ab"]], note="shortest is last"),
            dict(args=[["a_b", "a_c", "a_"]], note="underscore in common"),
        ],
        gen=lambda r: [(lambda p: [p + word(r, r.randint(0, 4), "ab") for _ in range(r.randint(1, 6))])(word(r, r.randint(0, 4), "ab"))],
        brute="""class Solution:
    def shared_start(self, names):
        p = names[0]
        while not all(n.startswith(p) for n in names):
            p = p[:-1]
        return p
""",
        mistake_hints={"IndexError": "Some name is shorter than the one you are scanning. Use the shortest name as the bound.",
                       "wrong": "Check the case where one name is a prefix of another, and the empty name."},
    ),
    dict(
        id="roman-numeral-value",
        title="Read a Roman Numeral",
        difficulty="Easy",
        tags=["Hash Map", "String", "Math"],
        statement="""Roman numerals use I=1, V=5, X=10, L=50, C=100, D=500, M=1000. Symbols are normally written from largest to smallest and added. When a smaller symbol sits directly **before** a larger one, it is subtracted instead (so IV is 4 and CM is 900).

Given a valid numeral `s` for a value from 1 to 3999, return its value.""",
        fn="roman_value",
        params=[("s", "str")],
        ret="int",
        examples=[
            dict(args=["XIV"], explain="10 + (5 - 1) = 14."),
            dict(args=["MMXXVI"], explain="1000 + 1000 + 10 + 10 + 5 + 1 = 2026."),
            dict(args=["CDXC"], explain="(500 - 100) + (100 - 10) = 490."),
        ],
        constraints=["1 <= len(s) <= 15", "`s` is a valid Roman numeral for a value in [1, 3999]."],
        hints=[
            "Store symbol values in a dict.",
            "A symbol is subtracted exactly when the next symbol is larger.",
        ],
        solution="""class Solution:
    def roman_value(self, s: str) -> int:
        value = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
        total = 0
        for i, ch in enumerate(s):
            if i + 1 < len(s) and value[ch] < value[s[i + 1]]:
                total -= value[ch]
            else:
                total += value[ch]
        return total
""",
        walkthrough=[
            ["value = {...}", "Symbol -> number lookup table."],
            ["total = 0", "Running answer."],
            ["for i, ch in enumerate(s):", "Look at each symbol along with its position."],
            ["if i + 1 < len(s) and value[ch] < value[s[i + 1]]:", "There is a next symbol and it is bigger, so this one is the subtractive kind (like the I in IV)."],
            ["total -= value[ch]", "Subtract it."],
            ["else: total += value[ch]", "Normal case: add it."],
            ["return total", "The sum of all signed symbol values."],
        ],
        approach="Add each symbol's value, except subtract it when the next symbol is larger.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=["I"], note="smallest value"),
            dict(args=["IV"], note="subtractive pair only"),
            dict(args=["IX"], note="nine"),
            dict(args=["XL"], note="forty"),
            dict(args=["MMMCMXCIX"], note="largest value 3999"),
            dict(args=["MCMXCIV"], note="several subtractive pairs"),
            dict(args=["III"], note="repeated symbol"),
            dict(args=["DCCCLXXXVIII"], note="long numeral 888"),
        ],
        gen=lambda r: [_to_roman(r.randint(1, 3999))],
        brute="""class Solution:
    def roman_value(self, s):
        for a, b in (("CM", "DCCCC"), ("CD", "CCCC"), ("XC", "LXXXX"), ("XL", "XXXX"), ("IX", "VIIII"), ("IV", "IIII")):
            s = s.replace(a, b)
        v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
        return sum(v[c] for c in s)
""",
        mistake_hints={"IndexError": "Guard the lookahead with `i + 1 < len(s)`.",
                       "wrong": "Subtract a symbol only when the very next symbol is larger."},
    ),
    dict(
        id="find-text-position",
        title="Locate a Phrase in a Log Line",
        difficulty="Easy",
        tags=["String"],
        statement="""Return the index where `phrase` first appears inside `line`, or `-1` if it never appears. Write the search yourself (don't use `str.find` or `str.index`).""",
        fn="locate",
        params=[("line", "str"), ("phrase", "str")],
        ret="int",
        examples=[
            dict(args=["error at disk error", "error"], explain="It appears at 0 and at 14; the first is 0."),
            dict(args=["all good", "warn"], explain="Not there."),
        ],
        constraints=["1 <= len(line), len(phrase) <= 10^4", "Both contain lowercase letters and spaces."],
        hints=[
            "Try every starting position where the phrase could still fit.",
            "At each start, compare the slice `line[i:i + m]` with the phrase.",
        ],
        solution="""class Solution:
    def locate(self, line: str, phrase: str) -> int:
        n, m = len(line), len(phrase)
        for i in range(n - m + 1):
            if line[i:i + m] == phrase:
                return i
        return -1
""",
        walkthrough=[
            ["n, m = len(line), len(phrase)", "Lengths of the text and the phrase."],
            ["for i in range(n - m + 1):", "The last start that still fits is n - m. If m > n the range is empty."],
            ["if line[i:i + m] == phrase:", "Slice m characters starting at i and compare. Each slice costs O(m)."],
            ["return i", "First match wins."],
            ["return -1", "No start position matched."],
        ],
        approach="Try every start position and compare a slice. This is O(n * m) in the worst case, which is fine here. (KMP gets O(n + m) but is rarely expected for an Easy.)",
        complexity=["O(n * m)", "O(m) for the slice"],
        tests=[
            dict(args=["a", "a"], note="single character match"),
            dict(args=["a", "ab"], note="phrase longer than line"),
            dict(args=["abc", "c"], note="match at the very end"),
            dict(args=["aaaa", "aa"], note="overlapping matches, first wins"),
            dict(args=["aaab", "aab"], note="false start before the match"),
            dict(args=["hello world", " "], note="phrase is a space"),
            dict(args=["abcabd", "abd"], note="near miss then match"),
            dict(args=["xyz", "xyz"], note="whole line"),
        ],
        gen=lambda r: [word(r, r.randint(1, 15), "ab"), word(r, r.randint(1, 3), "ab")],
        brute="""class Solution:
    def locate(self, line, phrase):
        return line.find(phrase)
""",
        mistake_hints={"wrong": "Your loop may stop one too early. The last valid start is len(line) - len(phrase), so use range(n - m + 1)."},
    ),
]


def _to_roman(num):
    pairs = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
             (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = []
    for v, sym in pairs:
        while num >= v:
            out.append(sym)
            num -= v
    return "".join(out)


def _top_k_case(r):
    m = r.randint(1, 8)
    vals = distinct_ints(r, m, -50, 50)
    counts = list(range(1, m + 1))
    r.shuffle(counts)
    nums = [v for v, c in zip(vals, counts) for _ in range(c)]
    r.shuffle(nums)
    return [nums, r.randint(1, m)]


def _sudoku_case(r):
    digits = list("123456789")
    r.shuffle(digits)
    board = [[digits[(row * 3 + row // 3 + col) % 9] for col in range(9)] for row in range(9)]
    for row in range(9):
        for col in range(9):
            if r.random() < 0.65:
                board[row][col] = "."
    if r.random() < 0.6:
        blanks = [(a, b) for a in range(9) for b in range(9) if board[a][b] == "."]
        a, b = r.choice(blanks)
        board[a][b] = r.choice("123456789")
    return [board]


def _solved_board():
    return [[str((row * 3 + row // 3 + col) % 9 + 1) for col in range(9)] for row in range(9)]


EMPTY_BOARD = [["."] * 9 for _ in range(9)]


def _board_with(cells):
    b = [["."] * 9 for _ in range(9)]
    for (row, col), d in cells.items():
        b[row][col] = d
    return b


PROBLEMS += [
    dict(
        id="anagram-buckets",
        title="Bucket the Scrambled Words",
        difficulty="Medium",
        tags=["Hash Map", "String", "Sorting"],
        statement="""Group the strings in `words` so that two strings land in the same group exactly when one is a rearrangement of the other's letters (same letters, same counts).

Return the groups in any order; the strings inside a group can also be in any order. Every input string appears in exactly one group (repeated strings stay repeated).""",
        fn="bucket_words",
        params=[("words", "List[str]")],
        ret="List[List[str]]",
        compare="unordered_nested",
        examples=[
            dict(args=[["tea", "ant", "eat", "tan", "ate", "nab"]], explain="[\"tea\", \"eat\", \"ate\"], [\"ant\", \"tan\"], [\"nab\"]."),
            dict(args=[[""]], explain="One group holding the empty string."),
        ],
        constraints=["1 <= len(words) <= 10^4", "0 <= len(words[i]) <= 100", "Lowercase English letters only."],
        hints=[
            "Two words belong together when they have something in common that doesn't depend on order. What is it?",
            "Turn each word into a key that is identical for all of its rearrangements.",
            "Use `''.join(sorted(w))` (or a tuple of 26 letter counts) as the key of a `defaultdict(list)`.",
        ],
        solution="""class Solution:
    def bucket_words(self, words: List[str]) -> List[List[str]]:
        groups = defaultdict(list)
        for w in words:
            key = [0] * 26
            for ch in w:
                key[ord(ch) - ord("a")] += 1
            groups[tuple(key)].append(w)
        return list(groups.values())
""",
        walkthrough=[
            ["groups = defaultdict(list)", "key -> list of words. A new key automatically starts as an empty list."],
            ["for w in words:", "Place each word in a bucket."],
            ["key = [0] * 26", "A count slot for each letter a to z."],
            ["for ch in w: key[ord(ch) - ord(\"a\")] += 1", "`ord(ch) - ord('a')` turns 'a'..'z' into 0..25. Count each letter."],
            ["groups[tuple(key)].append(w)", "Lists can't be dict keys (they are mutable), so convert to a tuple. Rearrangements give the same tuple and share a bucket."],
            ["return list(groups.values())", "Just the buckets; the keys were only for matching."],
        ],
        approach="Map each word to an order-free signature (26 letter counts, or its sorted letters) and bucket by signature in a defaultdict.",
        complexity=["O(n * m) with count keys (O(n * m log m) with sorted keys)", "O(n * m)"],
        tests=[
            dict(args=[["a"]], note="single word"),
            dict(args=[["", ""]], note="two empty strings group together"),
            dict(args=[["ab", "ba", "ab"]], note="repeated word stays repeated"),
            dict(args=[["abc", "def", "ghi"]], note="no anagrams, each alone"),
            dict(args=[["aab", "abb", "bab"]], note="same letters, different counts"),
            dict(args=[["zz", "zz", "zz"]], note="all the same"),
            dict(args=[["a", "", "a"]], note="empty string mixed with letters"),
            dict(args=[["stop", "pots", "tops", "opts", "spot"]], note="one big group"),
        ],
        gen=lambda r: [[word(r, r.randint(0, 4), "abc") for _ in range(r.randint(1, 12))]],
        brute="""class Solution:
    def bucket_words(self, words):
        out = []
        for w in words:
            for g in out:
                if sorted(g[0]) == sorted(w):
                    g.append(w)
                    break
            else:
                out.append([w])
        return out
""",
        mistake_hints={"TypeError": "A list can't be a dict key. Use `tuple(counts)` or `''.join(sorted(w))`.",
                       "wrong": "Each input word must appear in exactly one group, duplicates included."},
    ),
    dict(
        id="most-common-k",
        title="The K Most Traded Tickers",
        difficulty="Medium",
        tags=["Hash Map", "Counting", "Bucket Sort", "Heap"],
        statement="""`trades` lists a ticker ID for each trade. Return the `k` IDs that appear most often, in any order.

The input guarantees the answer is unique (no tie at the cutoff).""",
        fn="top_k",
        params=[("trades", "List[int]"), ("k", "int")],
        ret="List[int]",
        compare="unordered",
        examples=[
            dict(args=[[5, 5, 5, 2, 2, 9], 2], explain="5 appears 3 times, 2 appears twice."),
            dict(args=[[8], 1]),
        ],
        constraints=["1 <= len(trades) <= 10^5", "-10^4 <= trades[i] <= 10^4", "1 <= k <= number of distinct IDs", "The answer is unique."],
        hints=[
            "First count each ID.",
            "Sorting the counts works in O(n log n). A heap of size k gives O(n log k).",
            "For O(n): a count is between 1 and n, so make bucket i hold the IDs that appear exactly i times, then read buckets from high to low.",
        ],
        solution="""class Solution:
    def top_k(self, trades: List[int], k: int) -> List[int]:
        counts = Counter(trades)
        buckets = [[] for _ in range(len(trades) + 1)]
        for ticker, c in counts.items():
            buckets[c].append(ticker)
        result = []
        for c in range(len(buckets) - 1, 0, -1):
            for ticker in buckets[c]:
                result.append(ticker)
                if len(result) == k:
                    return result
        return result
""",
        walkthrough=[
            ["counts = Counter(trades)", "ID -> how many trades. O(n)."],
            ["buckets = [[] for _ in range(len(trades) + 1)]", "Bucket i will hold the IDs seen exactly i times. Counts go from 1 to n, so n + 1 buckets. (Don't write `[[]] * n`, which makes one shared list.)"],
            ["for ticker, c in counts.items(): buckets[c].append(ticker)", "Drop every ID into the bucket for its count."],
            ["result = []", "IDs collected so far, most frequent first."],
            ["for c in range(len(buckets) - 1, 0, -1):", "Walk the buckets from the highest count down."],
            ["result.append(ticker)", "Take every ID in this bucket."],
            ["if len(result) == k: return result", "Stop as soon as we have k."],
        ],
        approach="Count with a Counter, then bucket sort by count (counts are at most n) and read the buckets from the top. `Counter.most_common(k)` or `heapq.nlargest(k, counts, key=counts.get)` are fine shorter answers at O(n log n) / O(n log k).",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[1], 1], note="single trade"),
            dict(args=[[3, 3, 3], 1], note="all the same"),
            dict(args=[[1, 2, 2, 3, 3, 3], 3], note="k equals number of distinct IDs"),
            dict(args=[[-1, -1, 4], 1], note="negative ID"),
            dict(args=[[7, 7, 8, 8, 8, 9], 2], note="two highest counts"),
            dict(args=[[10**4, -10**4, -10**4], 1], note="extreme IDs"),
            dict(args=[[4, 1, 4, 2, 4, 1], 2], note="unsorted input"),
            dict(args=[[i for i in range(1, 41) for _ in range(i)], 5], note="40 IDs with counts 1 to 40"),
        ],
        gen=_top_k_case,
        brute="""class Solution:
    def top_k(self, trades, k):
        ids = sorted(set(trades), key=lambda x: -trades.count(x))
        return ids[:k]
""",
        mistake_hints={"wrong": "Return the IDs, not their counts, and make sure you return exactly k of them.",
                       "IndexError": "Counts go up to len(trades), so you need len(trades) + 1 buckets."},
    ),
    dict(
        id="product-without-self",
        title="Product of Everyone Else",
        difficulty="Medium",
        tags=["Array", "Prefix Sum"],
        statement="""Given `nums`, return a list `out` where `out[i]` is the product of every value in `nums` **except** `nums[i]`.

Do it in O(n) time and **without using division** (zeros make division unsafe anyway). Every product fits in a 32-bit integer.""",
        fn="others_product",
        params=[("nums", "List[int]")],
        ret="List[int]",
        examples=[
            dict(args=[[2, 3, 4]], explain="[3*4, 2*4, 2*3] = [12, 8, 6]."),
            dict(args=[[5, 0, 2, 1]], explain="Only position 1 skips the zero: 5*2*1 = 10."),
        ],
        constraints=["2 <= len(nums) <= 10^5", "-30 <= nums[i] <= 30", "Every prefix and suffix product fits in a 32-bit integer."],
        hints=[
            "out[i] = (product of everything left of i) * (product of everything right of i).",
            "You can compute all left products in one pass from the left.",
            "Store left products in `out`, then sweep from the right with a running right product and multiply it in.",
        ],
        solution="""class Solution:
    def others_product(self, nums: List[int]) -> List[int]:
        n = len(nums)
        out = [1] * n
        left = 1
        for i in range(n):
            out[i] = left
            left *= nums[i]
        right = 1
        for i in range(n - 1, -1, -1):
            out[i] *= right
            right *= nums[i]
        return out
""",
        walkthrough=[
            ["out = [1] * n", "The answer list, filled in two passes."],
            ["left = 1", "Product of everything left of the current index. Nothing is left of index 0, and an empty product is 1."],
            ["out[i] = left", "Save the left product for i before including nums[i]."],
            ["left *= nums[i]", "Now include nums[i] for the next index."],
            ["right = 1", "Product of everything right of the current index, starting from the end."],
            ["out[i] *= right", "Multiply in the right side. out[i] is now left side times right side, which skips nums[i]."],
            ["right *= nums[i]", "Include nums[i] for the index to its left."],
            ["return out", "Two passes, no division, O(1) extra space besides the output."],
        ],
        approach="Prefix and suffix products: the answer at i is the product of the prefix before i times the suffix after i. Build prefixes into the output, then fold in suffixes from the right.",
        complexity=["O(n)", "O(1) extra (the output list doesn't count)"],
        tests=[
            dict(args=[[1, 1]], note="two ones"),
            dict(args=[[3, 7]], note="two values swap"),
            dict(args=[[0, 0, 5]], note="two zeros make everything 0"),
            dict(args=[[0, 4, 5]], note="one zero at the start"),
            dict(args=[[-1, -2, -3]], note="all negative"),
            dict(args=[[2, 2, 2, 2]], note="all the same"),
            dict(args=[[-1, 1, 0, -3, 3]], note="mixed signs with a zero"),
            dict(args=[[30, -30, 1, 1, 1]], note="extreme values"),
        ],
        gen=lambda r: [ints(r, r.randint(2, 10), -5, 5)],
        brute="""class Solution:
    def others_product(self, nums):
        out = []
        for i in range(len(nums)):
            p = 1
            for j in range(len(nums)):
                if j != i:
                    p *= nums[j]
            out.append(p)
        return out
""",
        mistake_hints={"ZeroDivisionError": "Don't divide the total product by nums[i]. Use left and right products instead.",
                       "wrong": "Save the left product into out[i] before multiplying nums[i] in, and the same for the right."},
    ),
    dict(
        id="sudoku-board-check",
        title="Is This Sudoku Board Legal So Far?",
        difficulty="Medium",
        tags=["Hash Set", "Matrix"],
        statement="""`board` is a 9 x 9 grid of strings: a digit `"1"` to `"9"`, or `"."` for an empty cell. The board is **legal so far** if no digit repeats within any row, any column, or any of the nine 3 x 3 boxes. Empty cells are ignored, and the board does not need to be solvable.

Return `True` if the board is legal so far.""",
        fn="board_ok",
        params=[("board", "List[List[str]]")],
        ret="bool",
        examples=[
            dict(args=[_board_with({(0, 0): "5", (0, 4): "7", (4, 4): "5", (8, 8): "9"})], explain="No digit repeats in a row, column or box."),
            dict(args=[_board_with({(0, 0): "3", (2, 2): "3"})], explain="Both 3s are in the top-left box."),
        ],
        constraints=["`board` is 9 x 9.", "Each cell is \"1\" to \"9\" or \".\"."],
        hints=[
            "You need 27 \"have I seen this?\" checks: 9 rows, 9 columns, 9 boxes.",
            "Which box is cell (r, c) in? Divide both coordinates by 3.",
            "Use one set of keys like `(\"row\", r, d)`, `(\"col\", c, d)`, `(\"box\", r // 3, c // 3, d)`. A key seen twice means a repeat.",
        ],
        solution="""class Solution:
    def board_ok(self, board: List[List[str]]) -> bool:
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]
        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == ".":
                    continue
                b = (r // 3) * 3 + c // 3
                if d in rows[r] or d in cols[c] or d in boxes[b]:
                    return False
                rows[r].add(d)
                cols[c].add(d)
                boxes[b].add(d)
        return True
""",
        walkthrough=[
            ["rows = [set() for _ in range(9)]", "One set per row of the digits placed there so far. Same for columns and boxes."],
            ["for r in range(9): for c in range(9):", "Visit every cell once."],
            ["d = board[r][c]; if d == \".\": continue", "Empty cells can't conflict."],
            ["b = (r // 3) * 3 + c // 3", "Box number 0 to 8: `r // 3` picks the band of rows, `c // 3` the stack of columns."],
            ["if d in rows[r] or d in cols[c] or d in boxes[b]: return False", "This digit already appeared in the same row, column, or box."],
            ["rows[r].add(d); cols[c].add(d); boxes[b].add(d)", "Record it in all three places."],
            ["return True", "No repeats anywhere."],
        ],
        approach="One pass over the 81 cells with 27 sets (rows, columns, boxes). The key insight is the box index `(r // 3) * 3 + c // 3`.",
        complexity=["O(81) = O(1)", "O(81) = O(1)"],
        tests=[
            dict(args=[EMPTY_BOARD], note="empty board"),
            dict(args=[_solved_board()], note="a fully solved board"),
            dict(args=[_board_with({(0, 0): "1", (0, 8): "1"})], note="repeat in a row"),
            dict(args=[_board_with({(0, 4): "2", (8, 4): "2"})], note="repeat in a column"),
            dict(args=[_board_with({(3, 3): "9", (5, 5): "9"})], note="repeat in the center box only"),
            dict(args=[_board_with({(0, 0): "4", (3, 3): "4", (6, 6): "4"})], note="same digit on a diagonal, different boxes"),
            dict(args=[_board_with({(8, 7): "6", (6, 6): "6"})], note="repeat in the bottom-right box"),
            dict(args=[_board_with({(2, 2): "8", (3, 3): "8"})], note="adjacent cells in different boxes"),
        ],
        gen=_sudoku_case,
        brute="""class Solution:
    def board_ok(self, board):
        cells = [(r, c, board[r][c]) for r in range(9) for c in range(9) if board[r][c] != "."]
        for i in range(len(cells)):
            for j in range(i + 1, len(cells)):
                r1, c1, d1 = cells[i]
                r2, c2, d2 = cells[j]
                if d1 == d2 and (r1 == r2 or c1 == c2 or (r1 // 3 == r2 // 3 and c1 // 3 == c2 // 3)):
                    return False
        return True
""",
        mistake_hints={"wrong": "Check the box formula: cells (r, c) share a box when r // 3 and c // 3 both match.",
                       "IndexError": "The box index should run 0 to 8: (r // 3) * 3 + c // 3."},
    ),
    dict(
        id="longest-run-of-integers",
        title="Longest Streak of Consecutive IDs",
        difficulty="Medium",
        tags=["Hash Set", "Array"],
        statement="""Given an unsorted list of integers `ids`, return the length of the longest run of values `x, x + 1, x + 2, ...` that are all present (positions don't matter). Duplicates count once.

Aim for O(n) time.""",
        fn="longest_streak",
        params=[("ids", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[10, 4, 20, 1, 3, 2]], explain="1, 2, 3, 4 gives length 4."),
            dict(args=[[7, 7, 8, -1, 0]], explain="-1, 0 and 7, 8 both have length 2."),
            dict(args=[[]], explain="No values, no streak."),
        ],
        constraints=["0 <= len(ids) <= 10^5", "-10^9 <= ids[i] <= 10^9"],
        hints=[
            "Sorting gives O(n log n). Can a set do better?",
            "Only start counting from a value that begins a streak. How can you tell x begins one?",
            "x starts a streak when x - 1 is not in the set. From there, count up while x + 1, x + 2, ... are present.",
        ],
        solution="""class Solution:
    def longest_streak(self, ids: List[int]) -> int:
        present = set(ids)
        best = 0
        for x in present:
            if x - 1 in present:
                continue
            length = 1
            while x + length in present:
                length += 1
            best = max(best, length)
        return best
""",
        walkthrough=[
            ["present = set(ids)", "O(1) lookups, and duplicates disappear."],
            ["best = 0", "Longest streak found. Stays 0 for an empty list."],
            ["for x in present:", "Consider each distinct value."],
            ["if x - 1 in present: continue", "x is in the middle of a streak, not its start. Skip it; the start will count this streak."],
            ["length = 1; while x + length in present: length += 1", "x is a start. Walk upward until the streak breaks."],
            ["best = max(best, length)", "Keep the longest."],
            ["return best", "Each value is visited by the inner while loop at most once overall, so the total work is O(n)."],
        ],
        approach="Put the values in a set and only extend streaks from their first value (x - 1 missing). Every value is stepped over once, so the whole thing is O(n) even with the inner loop.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[5]], note="single element"),
            dict(args=[[2, 2, 2]], note="all the same"),
            dict(args=[[1, 3, 5]], note="no neighbors"),
            dict(args=[[-3, -1, -2]], note="negatives"),
            dict(args=[[10**9, 10**9 - 1, -10**9]], note="extreme values"),
            dict(args=[[0, 1, 2, 10, 11, 12, 13]], note="second streak is longer"),
            dict(args=[[1, 2, 0, 1]], note="duplicate inside the streak"),
            dict(args=[list(range(2000, 0, -1))], note="2000 values in reverse order"),
        ],
        gen=lambda r: [ints(r, r.randint(0, 25), -15, 15)],
        brute="""class Solution:
    def longest_streak(self, ids):
        v = sorted(set(ids))
        best = cur = 0
        for i, x in enumerate(v):
            cur = cur + 1 if i and x == v[i - 1] + 1 else 1
            best = max(best, cur)
        return best
""",
        mistake_hints={"TLE": "Only start counting when x - 1 is missing. Otherwise you recount the same streak from every value (O(n^2)).",
                       "wrong": "Remove duplicates (use a set) and return 0 for an empty list."},
    ),
    dict(
        id="pack-unpack-strings",
        title="Pack a List of Strings Into One",
        difficulty="Medium",
        tags=["String", "Design"],
        statement="""Write two methods in `class Solution`:

- `encode(self, strs)` turns a list of strings into **one string**.
- `decode(self, packed)` turns that string back into the original list.

The strings can contain **any** characters, including digits, `#`, commas and spaces, and can be empty. The judge encodes your input, then decodes the result with a fresh `Solution()` and checks you get the same list back.""",
        fn="encode",
        params=[("strs", "List[str]")],
        ret="List[str]",
        adapter="""def call(fn, strs):
    packed = fn(list(strs))
    if not isinstance(packed, str):
        raise TypeError("encode must return a single str")
    return type(fn.__self__)().decode(packed)
""",
        starter="""class Solution:
    def encode(self, strs: List[str]) -> str:
        

    def decode(self, packed: str) -> List[str]:
        
""",
        examples=[
            dict(args=[["hi", "there"]], explain="Any encoding works as long as decode gives back [\"hi\", \"there\"]."),
            dict(args=[["", "a#b", "3#"]], explain="Empty strings and '#' must survive the round trip."),
            dict(args=[[]], explain="An empty list round-trips to an empty list."),
        ],
        constraints=["0 <= len(strs) <= 200", "0 <= len(strs[i]) <= 200", "Strings may contain any printable ASCII character."],
        hints=[
            "Joining with a separator fails when a string contains the separator.",
            "What if each piece told you how long it is?",
            "Write each string as `len(s)` + `\"#\"` + `s`. To decode, read digits up to '#', then take exactly that many characters.",
        ],
        solution="""class Solution:
    def encode(self, strs: List[str]) -> str:
        return "".join(f"{len(s)}#{s}" for s in strs)

    def decode(self, packed: str) -> List[str]:
        out = []
        i = 0
        while i < len(packed):
            j = packed.index("#", i)
            size = int(packed[i:j])
            out.append(packed[j + 1:j + 1 + size])
            i = j + 1 + size
        return out
""",
        walkthrough=[
            ["return \"\".join(f\"{len(s)}#{s}\" for s in strs)", "Each string becomes its length, a '#', then the string itself. [\"a#b\", \"\"] becomes \"3#a#b0#\"."],
            ["out = []; i = 0", "Decoded strings, and our read position in the packed text."],
            ["while i < len(packed):", "Each loop reads one length header and one string."],
            ["j = packed.index(\"#\", i)", "The first '#' at or after i ends the length header. The header is all digits, so this '#' can't belong to a string."],
            ["size = int(packed[i:j])", "The digits before '#' are the length."],
            ["out.append(packed[j + 1:j + 1 + size])", "Take exactly `size` characters after the '#'. Any '#' or digits inside the string are just data."],
            ["i = j + 1 + size", "Jump to the start of the next header."],
            ["return out", "All strings recovered in order."],
        ],
        approach="Length-prefix encoding: write `len(s)#s` for each string. The decoder always knows exactly how many characters to take, so no character inside a string can confuse it.",
        complexity=["O(total length)", "O(total length)"],
        tests=[
            dict(args=[[""]], note="one empty string (different from an empty list)"),
            dict(args=[["", ""]], note="two empty strings"),
            dict(args=[["#"]], note="just a separator character"),
            dict(args=[["12#", "#34"]], note="digits next to '#'"),
            dict(args=[["a,b", " , "]], note="commas and spaces"),
            dict(args=[["x" * 150]], note="length with three digits"),
            dict(args=[["0#", "0#0#"]], note="looks like an encoding itself"),
            dict(args=[["same", "same", "same"]], note="repeated strings"),
        ],
        gen=lambda r: [[word(r, r.randint(0, 6), "ab#1 ,") for _ in range(r.randint(0, 6))]],
        brute="""import json


class Solution:
    def encode(self, strs):
        return json.dumps(strs)

    def decode(self, packed):
        return json.loads(packed)
""",
        mistake_hints={"wrong": "A plain separator breaks when a string contains it. Prefix each string with its length.",
                       "ValueError": "When decoding, read the digits only up to the first '#' after your current position.",
                       "AttributeError": "Define both encode and decode as methods of class Solution."},
    ),
    dict(
        id="shift-right-in-place",
        title="Rotate the Schedule Right",
        difficulty="Medium",
        tags=["Array", "Two Pointers", "In Place"],
        statement="""Rotate `nums` to the right by `k` steps **in place**: every value moves `k` positions right, and values that fall off the end wrap around to the front. `k` may be larger than the length.

Return nothing; the judge checks `nums` after your call. Try to use O(1) extra space.""",
        fn="rotate_right",
        params=[("nums", "List[int]"), ("k", "int")],
        ret="None",
        inplace=0,
        examples=[
            dict(args=[[1, 2, 3, 4, 5], 2], explain="[4, 5, 1, 2, 3]."),
            dict(args=[[8, 9], 3], explain="Rotating by 3 on length 2 is the same as rotating by 1: [9, 8]."),
        ],
        constraints=["1 <= len(nums) <= 10^5", "-10^9 <= nums[i] <= 10^9", "0 <= k <= 10^5"],
        hints=[
            "Rotating by the length changes nothing, so reduce k first.",
            "With extra space you could write `nums[:] = nums[-k:] + nums[:-k]`. Careful when k is 0.",
            "O(1) space trick: reverse the whole list, then reverse the first k values, then reverse the rest.",
        ],
        solution="""class Solution:
    def rotate_right(self, nums: List[int], k: int) -> None:
        n = len(nums)
        k %= n

        def flip(lo, hi):
            while lo < hi:
                nums[lo], nums[hi] = nums[hi], nums[lo]
                lo += 1
                hi -= 1

        flip(0, n - 1)
        flip(0, k - 1)
        flip(k, n - 1)
""",
        walkthrough=[
            ["k %= n", "Rotating by n is a full circle. Keep only the remainder, so k is in 0..n-1."],
            ["def flip(lo, hi):", "A helper that reverses nums[lo..hi] in place with two pointers."],
            ["nums[lo], nums[hi] = nums[hi], nums[lo]", "Swap the ends, then move both pointers inward."],
            ["flip(0, n - 1)", "Reverse everything. [1,2,3,4,5] becomes [5,4,3,2,1]: the last k values are now at the front, but backwards."],
            ["flip(0, k - 1)", "Fix the order of the first k values: [4,5,3,2,1]."],
            ["flip(k, n - 1)", "Fix the order of the rest: [4,5,1,2,3]. Done."],
        ],
        approach="Three reversals. Reversing the whole list moves the last k values to the front; reversing each part restores their order. O(1) space.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[7], 0], note="single element, no rotation"),
            dict(args=[[7], 5], note="single element, big k"),
            dict(args=[[1, 2, 3], 0], note="k is 0"),
            dict(args=[[1, 2, 3], 3], note="k equals the length"),
            dict(args=[[1, 2, 3], 7], note="k larger than the length"),
            dict(args=[[5, 5, 5, 5], 2], note="all the same"),
            dict(args=[[-1, -100, 3, 99], 2], note="negatives"),
            dict(args=[list(range(1000)), 999], note="1000 values, k = n - 1"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 12), -20, 20), r.randint(0, 30)],
        brute="""class Solution:
    def rotate_right(self, nums, k):
        for _ in range(k % len(nums)):
            nums.insert(0, nums.pop())
""",
        mistake_hints={"wrong": "Reduce k with k %= n first. Also note `nums = ...` rebinds the name; use `nums[:] = ...` to change the caller's list.",
                       "IndexError": "Reduce k with k %= len(nums) before slicing or reversing."},
    ),
    dict(
        id="count-sum-k-subarrays",
        title="Count Stretches That Sum to K",
        difficulty="Medium",
        tags=["Hash Map", "Prefix Sum"],
        statement="""`changes` is a list of daily balance changes (can be negative). Count how many **contiguous** stretches of days (non-empty subarrays) have changes that add up to exactly `k`.""",
        fn="count_stretches",
        params=[("changes", "List[int]"), ("k", "int")],
        ret="int",
        examples=[
            dict(args=[[1, 2, 1, 2, 1], 3], explain="[1,2], [2,1], [1,2], [2,1]: four stretches."),
            dict(args=[[3, -3, 3], 0], explain="[3,-3] and [-3,3]."),
        ],
        constraints=["1 <= len(changes) <= 2 * 10^4", "-1000 <= changes[i] <= 1000", "-10^7 <= k <= 10^7"],
        hints=[
            "Values can be negative, so a sliding window does not work (growing a window can make the sum smaller).",
            "The sum of changes[i..j] is prefix[j + 1] - prefix[i].",
            "Scan once keeping a dict of how many times each prefix sum has appeared. At each step, add the count of `running - k`. Start with {0: 1}.",
        ],
        solution="""class Solution:
    def count_stretches(self, changes: List[int], k: int) -> int:
        seen = {0: 1}
        running = 0
        total = 0
        for x in changes:
            running += x
            total += seen.get(running - k, 0)
            seen[running] = seen.get(running, 0) + 1
        return total
""",
        walkthrough=[
            ["seen = {0: 1}", "Prefix sum -> how many times it has appeared. The empty prefix (sum 0) appears once before we start."],
            ["running = 0; total = 0", "The prefix sum so far and the answer."],
            ["running += x", "Now `running` is the sum of everything up to and including this day."],
            ["total += seen.get(running - k, 0)", "A stretch ending today sums to k exactly when an earlier prefix equals running - k. Each such earlier prefix is one stretch."],
            ["seen[running] = seen.get(running, 0) + 1", "Record today's prefix after counting, so a stretch is never empty."],
            ["return total", "One pass, O(1) work per day."],
        ],
        approach="Prefix sums plus a hash map of prefix counts. sum(i..j) = k means prefix[j] - prefix[i - 1] = k, so for each j count earlier prefixes equal to prefix[j] - k.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[5], 5], note="single element equal to k"),
            dict(args=[[5], 3], note="single element not equal to k"),
            dict(args=[[0, 0, 0], 0], note="zeros: every stretch counts (6)"),
            dict(args=[[1, -1, 1, -1], 0], note="alternating signs"),
            dict(args=[[-2, -3, -5], -5], note="all negative"),
            dict(args=[[2, 2, 2, 2], 4], note="all the same"),
            dict(args=[[1, 2, 3], 100], note="no stretch works"),
            dict(args=[[1000] * 50 + [-1000] * 50, 0], note="large values cancel"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 20), -5, 5), r.randint(-6, 6)],
        brute="""class Solution:
    def count_stretches(self, changes, k):
        n = len(changes)
        return sum(1 for i in range(n) for j in range(i, n) if sum(changes[i:j + 1]) == k)
""",
        mistake_hints={"wrong": "Seed the map with {0: 1} and add to the map after counting. A sliding window fails with negative numbers.",
                       "TLE": "Checking every subarray is O(n^2) or worse. Use prefix sums with a dict of counts."},
    ),
    dict(
        id="number-to-roman",
        title="Write a Number in Roman Numerals",
        difficulty="Medium",
        tags=["Greedy", "Math", "String"],
        statement="""Convert an integer `num` from 1 to 3999 into a Roman numeral using the standard rules: symbols I=1, V=5, X=10, L=50, C=100, D=500, M=1000, written largest first, with the six subtractive forms IV=4, IX=9, XL=40, XC=90, CD=400, CM=900. A symbol never repeats more than three times in a row.""",
        fn="to_roman",
        params=[("num", "int")],
        ret="str",
        examples=[
            dict(args=[2026], explain="MM + XX + VI."),
            dict(args=[944], explain="CM (900) + XL (40) + IV (4)."),
        ],
        constraints=["1 <= num <= 3999"],
        hints=[
            "Treat the subtractive forms as symbols of their own.",
            "List all 13 symbols from largest to smallest. Repeatedly take the largest one that still fits.",
        ],
        solution="""class Solution:
    def to_roman(self, num: int) -> str:
        table = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                 (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
        parts = []
        for value, symbol in table:
            count, num = divmod(num, value)
            parts.append(symbol * count)
        return "".join(parts)
""",
        walkthrough=[
            ["table = [(1000, \"M\"), (900, \"CM\"), ...]", "All 13 symbols, including the subtractive pairs, from largest to smallest."],
            ["parts = []", "Pieces of the answer. Joining a list at the end is faster than `+=` on a string."],
            ["for value, symbol in table:", "Try the biggest symbols first (greedy)."],
            ["count, num = divmod(num, value)", "`divmod` gives how many times the symbol fits and what is left over."],
            ["parts.append(symbol * count)", "Repeat the symbol that many times ('X' * 3 is 'XXX'; 'CM' * 0 is '')."],
            ["return \"\".join(parts)", "Glue the pieces together."],
        ],
        approach="Greedy over a table of the 13 symbol values (including IV, IX, XL, XC, CD, CM). Taking the largest that fits always gives the standard numeral.",
        complexity=["O(1) (13 symbols, at most 15 characters)", "O(1)"],
        tests=[
            dict(args=[1], note="smallest"),
            dict(args=[3999], note="largest"),
            dict(args=[4], note="subtractive IV"),
            dict(args=[9], note="subtractive IX"),
            dict(args=[40], note="subtractive XL"),
            dict(args=[400], note="subtractive CD"),
            dict(args=[3888], note="longest numeral"),
            dict(args=[1000], note="exact thousand"),
        ],
        gen=lambda r: [r.randint(1, 3999)],
        brute="""class Solution:
    def to_roman(self, num):
        th = ["", "M", "MM", "MMM"]
        hu = ["", "C", "CC", "CCC", "CD", "D", "DC", "DCC", "DCCC", "CM"]
        te = ["", "X", "XX", "XXX", "XL", "L", "LX", "LXX", "LXXX", "XC"]
        on = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]
        return th[num // 1000] + hu[num // 100 % 10] + te[num // 10 % 10] + on[num % 10]
""",
        mistake_hints={"wrong": "Include the six subtractive symbols in your table, in order from largest to smallest."},
    ),
    dict(
        id="researcher-impact-score",
        title="Researcher Impact Score",
        difficulty="Medium",
        tags=["Array", "Sorting", "Counting"],
        statement="""`citations[i]` is how many times paper `i` was cited. A researcher's impact score is the largest `h` such that they have at least `h` papers with **at least** `h` citations each.

Return the impact score.""",
        fn="impact_score",
        params=[("citations", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[3, 0, 6, 1, 5]], explain="Three papers have at least 3 citations (3, 6, 5). There aren't four with at least 4."),
            dict(args=[[10, 10]], explain="Only two papers, so the score is at most 2."),
        ],
        constraints=["1 <= len(citations) <= 5000", "0 <= citations[i] <= 1000"],
        hints=[
            "Sort the citations from most to least.",
            "After sorting descending, the paper at position i (0-based) is the (i+1)-th best. Is it cited at least i + 1 times?",
            "For O(n): counts above n can be capped at n. Bucket papers by citation count and sweep from high to low.",
        ],
        solution="""class Solution:
    def impact_score(self, citations: List[int]) -> int:
        ranked = sorted(citations, reverse=True)
        h = 0
        for i, c in enumerate(ranked):
            if c >= i + 1:
                h = i + 1
            else:
                break
        return h
""",
        walkthrough=[
            ["ranked = sorted(citations, reverse=True)", "Best-cited paper first."],
            ["h = 0", "Score so far. A researcher with no cited papers scores 0."],
            ["for i, c in enumerate(ranked):", "Paper i is the (i + 1)-th most cited."],
            ["if c >= i + 1: h = i + 1", "This paper and every paper before it have at least i + 1 citations, so i + 1 papers qualify."],
            ["else: break", "Citations only go down from here while the needed count goes up, so no larger h is possible."],
            ["return h", "The largest h that worked."],
        ],
        approach="Sort descending; h is the last position (1-based) where the citation count is at least the position. A bucket count by capped citations gives O(n).",
        complexity=["O(n log n)", "O(n)"],
        tests=[
            dict(args=[[0]], note="single uncited paper"),
            dict(args=[[1]], note="single cited paper"),
            dict(args=[[100]], note="single highly cited paper"),
            dict(args=[[0, 0, 0]], note="all zero"),
            dict(args=[[4, 4, 4, 4]], note="all the same, equals n"),
            dict(args=[[1, 1, 1, 1, 1]], note="many papers, one citation each"),
            dict(args=[[0, 1, 2, 3, 4, 5, 6]], note="increasing"),
            dict(args=[[1000] * 30], note="caps at the number of papers"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 15), 0, 12)],
        brute="""class Solution:
    def impact_score(self, citations):
        for h in range(len(citations), -1, -1):
            if sum(1 for c in citations if c >= h) >= h:
                return h
""",
        mistake_hints={"wrong": "h can never exceed the number of papers, and the test is 'at least h citations' (>=, not >)."},
    ),
    dict(
        id="zigzag-rows",
        title="Read a Zigzag Message Row by Row",
        difficulty="Medium",
        tags=["String", "Simulation"],
        statement="""Write the characters of `s` in a zigzag over `rows` lines: go down from line 0 to line `rows - 1`, then diagonally back up to line 0, then down again, and so on. Then read line 0 left to right, then line 1, and so on, and return that string.

With 3 lines, `"PAYDAYLOANS"` is written as

```
P   A   A
A D Y O N
Y   L   S
```
and read as `"PAAADYONYLS"`.""",
        fn="zigzag",
        params=[("s", "str"), ("rows", "int")],
        ret="str",
        examples=[
            dict(args=["PAYDAYLOANS", 3], explain="As drawn above."),
            dict(args=["ABCDEF", 2], explain="Line 0 gets A, C, E and line 1 gets B, D, F."),
            dict(args=["HELLO", 1], explain="One line means no zigzag."),
        ],
        constraints=["1 <= len(s) <= 1000", "1 <= rows <= 1000", "`s` contains letters, digits, ',' and '.'."],
        hints=[
            "You don't need the 2-D drawing, only which line each character lands on.",
            "Keep one list per line and a current line index that bounces between 0 and rows - 1.",
            "Flip direction whenever you reach the top or bottom line. Handle rows == 1 separately.",
        ],
        solution="""class Solution:
    def zigzag(self, s: str, rows: int) -> str:
        if rows == 1 or rows >= len(s):
            return s
        lines = [[] for _ in range(rows)]
        row, step = 0, 1
        for ch in s:
            lines[row].append(ch)
            if row == 0:
                step = 1
            elif row == rows - 1:
                step = -1
            row += step
        return "".join("".join(line) for line in lines)
""",
        walkthrough=[
            ["if rows == 1 or rows >= len(s): return s", "With one line, or at least as many lines as characters, every character sits on its own path in order."],
            ["lines = [[] for _ in range(rows)]", "One list of characters per line."],
            ["row, step = 0, 1", "Start at the top, moving down."],
            ["lines[row].append(ch)", "Place this character on its line."],
            ["if row == 0: step = 1 / elif row == rows - 1: step = -1", "Bounce: at the top go down, at the bottom go up."],
            ["row += step", "Move to the next line."],
            ["return \"\".join(\"\".join(line) for line in lines)", "Read line 0, then line 1, and so on."],
        ],
        approach="Simulate the bounce between the top and bottom lines, appending each character to its line, then concatenate the lines.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=["A", 1], note="single character"),
            dict(args=["AB", 1], note="one line"),
            dict(args=["AB", 5], note="more lines than characters"),
            dict(args=["ABCD", 4], note="lines equal to length"),
            dict(args=["ABCDE", 4], note="one character bounces back"),
            dict(args=["AAAAAA", 3], note="all the same"),
            dict(args=["0123456789", 3], note="digits"),
            dict(args=["a.b,c.d,e", 2], note="punctuation"),
        ],
        gen=lambda r: [word(r, r.randint(1, 20), "abcdef"), r.randint(1, 6)],
        brute="""class Solution:
    def zigzag(self, s, rows):
        if rows == 1:
            return s
        cycle = 2 * rows - 2
        def line(i):
            p = i % cycle
            return p if p < rows else cycle - p
        return "".join(ch for _, _, ch in sorted((line(i), i, ch) for i, ch in enumerate(s)))
""",
        mistake_hints={"IndexError": "Flip direction at both the top (row 0) and the bottom (row rows - 1).",
                       "ZeroDivisionError": "Handle rows == 1 before using a cycle length of 2 * rows - 2.",
                       "wrong": "Check rows == 1 and rows larger than the string length."},
    ),
    dict(
        id="flip-word-order",
        title="Reverse the Word Order",
        difficulty="Medium",
        tags=["String", "Two Pointers"],
        statement="""`s` contains words separated by spaces. There may be leading spaces, trailing spaces, or several spaces between words. Return the words in reverse order, joined by single spaces, with no leading or trailing spaces.""",
        fn="reverse_words",
        params=[("s", "str")],
        ret="str",
        examples=[
            dict(args=["the market is open"], explain="\"open is market the\"."),
            dict(args=["   rates   rose  "], explain="Extra spaces disappear: \"rose rates\"."),
        ],
        constraints=["1 <= len(s) <= 10^4", "`s` has letters, digits and spaces.", "`s` has at least one word."],
        hints=[
            "First get the words without any spaces around them.",
            "`str.split()` with no argument splits on runs of whitespace and drops empty pieces.",
            "Reverse the list of words and join with a single space.",
        ],
        solution="""class Solution:
    def reverse_words(self, s: str) -> str:
        words = s.split()
        words.reverse()
        return " ".join(words)
""",
        walkthrough=[
            ["words = s.split()", "No argument means: split on any run of spaces and ignore leading and trailing ones. \"  a  b \" gives ['a', 'b']. (Note `s.split(' ')` would keep empty strings.)"],
            ["words.reverse()", "Reverse the list in place. `words[::-1]` would make a reversed copy instead."],
            ["return \" \".join(words)", "One space between words. `join` builds the result in O(n), unlike repeated `+=`."],
        ],
        approach="Split on whitespace, reverse the list, join with single spaces. In an interview, mention the manual version: scan from the end, collect each word, then join, which shows you understand what split does.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=["a"], note="single one-letter word"),
            dict(args=["   solo   "], note="one word with padding"),
            dict(args=["a b"], note="two words"),
            dict(args=["one  two   three"], note="multiple spaces between words"),
            dict(args=["x x x"], note="all the same word"),
            dict(args=["2026 q4 report"], note="digits"),
            dict(args=[" lead"], note="leading space only"),
            dict(args=["trail "], note="trailing space only"),
        ],
        gen=lambda r: [" " * r.randint(0, 2) + (" " * r.randint(1, 3)).join(word(r, r.randint(1, 4), "abc") for _ in range(r.randint(1, 5))) + " " * r.randint(0, 2)],
        brute="""class Solution:
    def reverse_words(self, s):
        out, i = [], len(s) - 1
        while i >= 0:
            while i >= 0 and s[i] == " ":
                i -= 1
            j = i
            while i >= 0 and s[i] != " ":
                i -= 1
            if j > i:
                out.append(s[i + 1:j + 1])
        return " ".join(out)
""",
        mistake_hints={"wrong": "Use `s.split()` with no argument. `s.split(' ')` keeps empty strings for repeated spaces."},
    ),
]


def _justify_case(r):
    words = [word(r, r.randint(1, 6), "abcdefg") for _ in range(r.randint(1, 12))]
    width = r.randint(max(len(w) for w in words), 20)
    return [words, width]


PROBLEMS += [
    dict(
        id="smallest-absent-positive",
        title="Smallest Unused Ticket Number",
        difficulty="Hard",
        tags=["Array", "In Place Hashing"],
        statement="""`tickets` is an unsorted list of integers (it may contain negatives, zeros and repeats). Return the smallest **positive** integer that does not appear in it.

Your solution must run in O(n) time and use O(1) extra space (you may modify the list).""",
        fn="smallest_missing",
        params=[("tickets", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[3, 4, -1, 1]], explain="1 is there, 2 is not."),
            dict(args=[[1, 2, 3]], explain="1, 2, 3 are all there, so the answer is 4."),
            dict(args=[[8, 9, 11]], explain="1 is missing."),
        ],
        constraints=["1 <= len(tickets) <= 10^5", "-2^31 <= tickets[i] <= 2^31 - 1"],
        hints=[
            "With n numbers, the answer is between 1 and n + 1. Values outside 1..n can be ignored.",
            "A set solves it in O(n) space. To get O(1) space, use the list itself as the set.",
            "Put each value v in 1..n at index v - 1 by swapping. Then the first index i with tickets[i] != i + 1 gives the answer i + 1.",
        ],
        solution="""class Solution:
    def smallest_missing(self, tickets: List[int]) -> int:
        n = len(tickets)
        for i in range(n):
            while 1 <= tickets[i] <= n and tickets[tickets[i] - 1] != tickets[i]:
                j = tickets[i] - 1
                tickets[i], tickets[j] = tickets[j], tickets[i]
        for i in range(n):
            if tickets[i] != i + 1:
                return i + 1
        return n + 1
""",
        walkthrough=[
            ["n = len(tickets)", "With n slots, at best 1..n are all present, so the answer is at most n + 1."],
            ["for i in range(n):", "Visit each slot and settle the value sitting there."],
            ["while 1 <= tickets[i] <= n", "Only values 1..n have a home slot (value v belongs at index v - 1). Others are ignored."],
            ["and tickets[tickets[i] - 1] != tickets[i]:", "Stop if the home slot already holds this value. This also stops endless swapping on duplicates."],
            ["j = tickets[i] - 1; tickets[i], tickets[j] = tickets[j], tickets[i]", "Send the value home. A new value lands at i, so the while loop checks again. Compute j first: swapping with the index expression inline would mix up which slot gets written."],
            ["for i in range(n): if tickets[i] != i + 1: return i + 1", "The first slot not holding its own number tells us that number is missing."],
            ["return n + 1", "Every slot 1..n was filled correctly."],
        ],
        approach="Cyclic placement: use the list as its own hash table by swapping each value v in 1..n to index v - 1. Each swap puts one value in its final place, so there are at most n swaps in total: O(n) time, O(1) space.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[1]], note="single element, present"),
            dict(args=[[2]], note="single element, 1 missing"),
            dict(args=[[0, -1, -5]], note="no positives"),
            dict(args=[[1, 1, 1]], note="all the same"),
            dict(args=[[2, 2, 1, 1]], note="duplicates of the answer's neighbors"),
            dict(args=[[2**31 - 1, -2**31, 1]], note="extreme values"),
            dict(args=[[5, 4, 3, 2, 1]], note="reverse order, all present"),
            dict(args=[[1, 2, 4, 5, 6]], note="gap in the middle"),
            dict(args=[list(range(2000, 0, -1))], note="2000 values"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 15), -3, 12)],
        brute="""class Solution:
    def smallest_missing(self, tickets):
        s = set(tickets)
        x = 1
        while x in s:
            x += 1
        return x
""",
        mistake_hints={"TLE": "Your swap loop may never end on duplicates. Stop when the home slot already holds the same value.",
                       "wrong": "Compute the target index before swapping, and return n + 1 when 1..n are all present.",
                       "IndexError": "Only swap values in the range 1..n."},
    ),
    dict(
        id="justify-paragraph",
        title="Fully Justify a Paragraph",
        difficulty="Hard",
        tags=["String", "Simulation"],
        statement="""Lay out `words` into lines that are exactly `width` characters wide.

- Pack words greedily: put as many words on a line as fit with at least one space between neighbors.
- Every line except the last is **fully justified**: spread the extra spaces between words as evenly as possible. If they don't divide evenly, the gaps on the **left** get one more space than the gaps on the right.
- A line with only one word is left aligned (padded with spaces on the right).
- The **last** line is left aligned: single spaces between words, padded on the right.

Return the list of lines.""",
        fn="justify",
        params=[("words", "List[str]"), ("width", "int")],
        ret="List[str]",
        examples=[
            dict(args=[["data", "is", "the", "new", "oil", "today"], 12], explain="[\"data  is the\", \"new      oil\", \"today       \"]. First line: 3 extra spaces over 2 gaps, so the left gap gets 2."),
            dict(args=[["hello", "world"], 5], explain="Each word fills a line: [\"hello\", \"world\"]."),
        ],
        constraints=["1 <= len(words) <= 300", "1 <= len(words[i]) <= 20", "len(words[i]) <= width <= 100", "Words contain letters and punctuation, no spaces."],
        hints=[
            "Split the work in two: decide which words go on each line, then build each line's text.",
            "A word fits if letters so far + spaces needed (one per gap) + the new word <= width.",
            "For a line with g gaps and s spaces to place, each gap gets s // g and the first s % g gaps get one more (`divmod`).",
        ],
        solution="""class Solution:
    def justify(self, words: List[str], width: int) -> List[str]:
        lines = []
        line, letters = [], 0
        for w in words:
            if line and letters + len(line) + len(w) > width:
                lines.append(self.spread(line, letters, width))
                line, letters = [], 0
            line.append(w)
            letters += len(w)
        lines.append(" ".join(line).ljust(width))
        return lines

    def spread(self, line, letters, width):
        gaps = len(line) - 1
        if gaps == 0:
            return line[0].ljust(width)
        each, extra = divmod(width - letters, gaps)
        parts = []
        for i, w in enumerate(line[:-1]):
            parts.append(w + " " * (each + (1 if i < extra else 0)))
        parts.append(line[-1])
        return "".join(parts)
""",
        walkthrough=[
            ["lines = []; line, letters = [], 0", "Finished lines, the words on the current line, and how many letters they use."],
            ["for w in words:", "Greedily try to place each word."],
            ["if line and letters + len(line) + len(w) > width:", "With the new word there would be len(line) gaps, each needing at least one space. Too long, so close the current line."],
            ["lines.append(self.spread(line, letters, width))", "Justify the full line and save it."],
            ["line, letters = [], 0", "Start a new line."],
            ["line.append(w); letters += len(w)", "Put the word on the current line."],
            ["lines.append(\" \".join(line).ljust(width))", "The last line is left aligned: single spaces, then `ljust` pads on the right."],
            ["gaps = len(line) - 1", "In `spread`: the number of places between words."],
            ["if gaps == 0: return line[0].ljust(width)", "One word on a line is left aligned."],
            ["each, extra = divmod(width - letters, gaps)", "Total spaces to hand out, split evenly; `extra` gaps get one more."],
            ["parts.append(w + \" \" * (each + (1 if i < extra else 0)))", "The first `extra` gaps (the leftmost) get the bonus space."],
            ["parts.append(line[-1]); return \"\".join(parts)", "The last word has no gap after it."],
        ],
        approach="Two phases: greedy line packing (a word fits if letters + one space per gap + word <= width), then distribute spaces with divmod, giving leftover spaces to the leftmost gaps. The last line and single-word lines are left aligned.",
        complexity=["O(total characters)", "O(total characters)"],
        tests=[
            dict(args=[["a"], 1], note="single word, exact width"),
            dict(args=[["a"], 4], note="single word, padded"),
            dict(args=[["a", "b"], 3], note="two words fit exactly on the last line"),
            dict(args=[["a", "b", "c"], 3], note="extra word forces a justified line"),
            dict(args=[["ab", "c", "d", "efg"], 7], note="uneven gaps go to the left"),
            dict(args=[["longword", "x"], 8], note="single-word line left aligned"),
            dict(args=[["aa", "aa", "aa", "aa"], 5], note="all the same"),
            dict(args=[["What", "do", "you", "mean,", "really?"], 10], note="punctuation"),
        ],
        gen=_justify_case,
        brute="""class Solution:
    def justify(self, words, width):
        rows, cur = [], []
        for w in words:
            if cur and len(" ".join(cur + [w])) > width:
                rows.append(cur)
                cur = []
            cur.append(w)
        out = []
        for row in rows:
            if len(row) == 1:
                out.append(row[0] + " " * (width - len(row[0])))
                continue
            gaps = [1] * (len(row) - 1)
            i = 0
            while sum(map(len, row)) + sum(gaps) < width:
                gaps[i % len(gaps)] += 1
                i += 1
            s = row[0]
            for g, w in zip(gaps, row[1:]):
                s += " " * g + w
            out.append(s)
        last = " ".join(cur)
        out.append(last + " " * (width - len(last)))
        return out
""",
        mistake_hints={"wrong": "Check three special cases: the last line (left aligned), a line with one word (left aligned), and uneven gaps (extra spaces go to the left gaps).",
                       "ZeroDivisionError": "A line with one word has zero gaps. Handle it before dividing."},
    ),
]


# ---------- Learn walkthroughs and guided steps (attached to problems by id) ----------

LEARN, GUIDED = {}, {}

LEARN.update({
    "unsorted-pair-positions": dict(
        restate="""You get a list of numbers in no particular order and a target. Somewhere in the list are exactly two numbers (at different positions) that add up to the target. Hand back their two positions, smaller one first.

Tiny example: in `[7, 2, 11]` with target 9, the 7 (position 0) and the 2 (position 1) add to 9, so the answer is `[0, 1]`.""",
        brute="""Try every pair:

```python
class Solution:
    def pair_positions(self, nums: List[int], target: int) -> List[int]:
        n = len(nums)
        for i in range(n):
            for j in range(i + 1, n):  # start after i, so a position is never paired with itself
                if nums[i] + nums[j] == target:
                    return [i, j]
```

That checks about n * n / 2 pairs, so it is **O(n^2)**. With n = 10^4 that is about 5 * 10^7 pair checks: slow in Python and a red flag in an interview.""",
        insight="""Look at what the inner loop does: for a fixed `x = nums[i]` it searches for **one specific value**, `target - x`. Searching for a specific value is what a hash map does in O(1).

So scan once, and keep a dict `seen` from value to index for everything to your left. This is the **find_partner** template from the lesson. The hint in the statement: "not sorted" (two pointers won't work without losing positions) and "return the positions" (so store indexes as dict values).""",
        trace="""Example 1: `nums = [7, 2, 11, 4, 5, 9]`, `target = 9`.

| step | i | x | need = 9 - x | need in seen? | seen after |
|---|---|---|---|---|---|
| 1 | 0 | 7 | 2 | no | {7: 0} |
| 2 | 1 | 2 | 7 | **yes, at 0** | return [0, 1] |

We stop after two steps. If the pair were at the end we would still do just one pass.""",
        chunks=[
            dict(code="""class Solution:
    def pair_positions(self, nums: List[int], target: int) -> List[int]:
        seen = {}""",
                 explain="""- The method signature takes the list and the target and returns a list of two ints.
- `seen = {}` is the hash map. Keys are values we have already passed; values are the index where we saw them. We need the index because the answer is positions, not values."""),
            dict(code="""        for i, x in enumerate(nums):
            need = target - x""",
                 explain="""- `enumerate(nums)` gives pairs `(index, value)`, so we get `i` and `x` without writing `nums[i]` everywhere.
- `need` is the only partner that works for x. Computing it once keeps the next line readable."""),
            dict(code="""            if need in seen:
                return [seen[need], i]""",
                 explain="""- `need in seen` checks the dict's keys in O(1) on average. This single line replaces the brute force's entire inner loop.
- If the partner exists, it was seen **earlier**, so `seen[need]` is the smaller index and goes first."""),
            dict(code="""            seen[x] = i
        return []""",
                 explain="""- No partner yet, so remember x at index i for numbers further right.
- We store **after** checking. If we stored first, `x = 3` with `target = 6` would find itself.
- `return []` is never reached when a pair is guaranteed, but it means the function always returns a list."""),
        ],
    ),
    "repeat-detector": dict(
        restate="""You get a list of account numbers. Answer one yes/no question: does any number show up more than once?

Tiny example: `[4, 1, 7, 1]` has 1 twice, so `True`. `[10, 20, 30]` has no repeats, so `False`. An empty list has no repeats.""",
        brute="""Compare every pair:

```python
class Solution:
    def has_repeat(self, nums: List[int]) -> bool:
        n = len(nums)
        for i in range(n):
            for j in range(i + 1, n):
                if nums[i] == nums[j]:
                    return True
        return False
```

That is **O(n^2)**. With n = 10^5 that is about 5 * 10^9 comparisons, which would take minutes in Python.""",
        insight="""The inner loop asks "have I seen this value before?". A **set** answers that in O(1) on average, because it hashes the value straight to a bucket.

This is exactly the **seen_before** template from the lesson. Words that hint at it: "appears at least twice", "every number is different", "duplicate".""",
        trace="""Example 1: `nums = [4, 1, 7, 1]`.

| step | x | x in seen? | seen after |
|---|---|---|---|
| 1 | 4 | no | {4} |
| 2 | 1 | no | {4, 1} |
| 3 | 7 | no | {4, 1, 7} |
| 4 | 1 | **yes** | return True |""",
        chunks=[
            dict(code="""class Solution:
    def has_repeat(self, nums: List[int]) -> bool:
        seen = set()""",
                 explain="""- `seen` holds every number we have passed so far. A set (not a list) so that membership checks are O(1)."""),
            dict(code="""        for x in nums:
            if x in seen:
                return True""",
                 explain="""- Look at each number once.
- If it is already in the set, we have met it before: that is a repeat. Returning right away means we may not even read the whole list."""),
            dict(code="""            seen.add(x)
        return False""",
                 explain="""- First time we see x, so add it for later checks.
- If the loop finishes, no number was ever seen twice, so the answer is `False`. This also handles the empty list."""),
        ],
    ),
    "same-letter-mix": dict(
        restate="""Two strings are "letter swaps" if one is just the other with its characters shuffled: same letters, each used the same number of times. Return `True` or `False`.

Tiny example: "listen" and "silent" use l, i, s, t, e, n once each, so `True`. "aab" vs "abb": both use a and b, but the counts differ, so `False`.""",
        brute="""Sort both and compare: `sorted(s) == sorted(t)`. This is correct and short, but sorting costs **O(n log n)**.

A worse brute force: for each character of s, find and remove one matching character from t (a list). Each find is O(n), so that is **O(n^2)**: about 2.5 * 10^9 steps for n = 5 * 10^4.

In code:

```python
class Solution:
    def same_letters(self, s: str, t: str) -> bool:
        return sorted(s) == sorted(t)
```""",
        insight="""Order doesn't matter, only **how many of each letter**. Counting is a hash map job: letter -> count. Count s, then spend those counts on t. If t ever needs a letter that has run out, the answer is False.

This uses the "how many?" side of the lesson (dict or `Counter`). Hint words: "rearrange", "same number of times".""",
        trace="""Example 1: `s = "listen"`, `t = "silent"`. Lengths are both 6, so continue.

1. Count s: `{l: 1, i: 1, s: 1, t: 1, e: 1, n: 1}`.
2. Spend t one letter at a time:

| ch in t | count before | count after |
|---|---|---|
| s | 1 | 0 |
| i | 1 | 0 |
| l | 1 | 0 |
| e | 1 | 0 |
| n | 1 | 0 |
| t | 1 | 0 |

3. t never asked for a letter whose count was already 0, so return `True`.""",
        chunks=[
            dict(code="""class Solution:
    def same_letters(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False""",
                 explain="""- If the lengths differ, one string has more letters than the other, so they can't be rearrangements. This cheap check also guarantees that "t never overspends" means "counts match exactly"."""),
            dict(code="""        counts = {}
        for ch in s:
            counts[ch] = counts.get(ch, 0) + 1""",
                 explain="""- `counts` maps a letter to how many of it s has.
- `counts.get(ch, 0)` returns the current count, or 0 if ch is new, so we never hit a KeyError. Then add one."""),
            dict(code="""        for ch in t:
            if counts.get(ch, 0) == 0:
                return False
            counts[ch] -= 1""",
                 explain="""- Walk t and spend one copy of each letter it uses.
- If the count is 0 (ran out, or s never had this letter), t uses it more often than s: not a rearrangement.
- Otherwise use up one copy."""),
            dict(code="""        return True""",
                 explain="""- Same length and t never overspent, so every count is exactly 0: the letter counts match."""),
        ],
    ),
    "letters-from-clippings": dict(
        restate="""You want to spell a note by cutting letters out of a magazine string. Each cut-out letter can be used once. Can you spell the whole note?

Tiny example: note "cab", clippings "abcd": you have a c, an a and a b, so `True`. Note "moon" needs two o's but "mon" has one, so `False`.""",
        brute="""For each letter of the note, search the clippings for an unused copy and cross it out. Each search is O(m), so the total is **O(n * m)**: up to 10^10 steps at 10^5 each.

In code:

```python
class Solution:
    def can_build(self, note: str, clippings: str) -> bool:
        unused = list(clippings)
        for letter in note:
            if letter not in unused:  # O(m) search
                return False
            unused.remove(letter)     # cross out one copy
        return True
```""",
        insight="""Only counts matter: the note needs some number of each letter, the clippings supply some number. Count the supply once with a `Counter`, then subtract what the note needs. This is the same counting idea as "Same Letters, Different Order", but here the note can be shorter than the supply.

Hint words: "each letter can be used at most once".""",
        trace="""Example 1: `note = "cab"`, `clippings = "abcd"`.

1. `have = {a: 1, b: 1, c: 1, d: 1}`.
2. `c`: have 1, use it -> 0.
3. `a`: have 1, use it -> 0.
4. `b`: have 1, use it -> 0.
5. Every letter was paid for: `True`.""",
        chunks=[
            dict(code="""class Solution:
    def can_build(self, note: str, clippings: str) -> bool:
        have = Counter(clippings)""",
                 explain="""- `Counter(clippings)` counts every letter in one O(m) call.
- A Counter returns 0 for a missing key instead of raising KeyError, which makes the next chunk simple."""),
            dict(code="""        for ch in note:
            if have[ch] == 0:
                return False
            have[ch] -= 1""",
                 explain="""- Go through the note letter by letter.
- If no copies are left, we can't spell this letter: `False`.
- Otherwise use one copy, so it can't be used again."""),
            dict(code="""        return True""",
                 explain="""- Every letter in the note had a copy available."""),
        ],
    ),
    "one-to-one-letter-map": dict(
        restate="""Can you turn s into t by swapping letters with a fixed code? The code must be consistent: a letter always turns into the same character, and two different letters can't turn into the same character.

Tiny example: "foot" -> "beer" works (f->b, o->e, t->r). "ab" -> "cc" fails because a and b would both become c.""",
        brute="""For each position i, compare it with every other position j: if `s[i] == s[j]` then `t[i]` must equal `t[j]`, and vice versa. That is **O(n^2)**: about 2.5 * 10^9 pair checks for n = 5 * 10^4.

In code:

```python
class Solution:
    def consistent_cipher(self, s: str, t: str) -> bool:
        n = len(s)
        for i in range(n):
            for j in range(i + 1, n):
                # both pairs must match, or neither pair may match
                if (s[i] == s[j]) != (t[i] == t[j]):
                    return False
        return True
```""",
        insight="""Build the code as you go with a dict: letter of s -> letter of t. A conflict is a letter that already has a different target. But one dict misses the second rule ("ab" -> "cc" passes it), so keep a **second dict** for the reverse direction.

Hint words: "same letter always becomes the same", "two different letters never become the same": that is a one-to-one mapping, checked both ways.""",
        trace="""Example 1: `s = "foot"`, `t = "beer"`.

| step | a | b | forward | backward | ok? |
|---|---|---|---|---|---|
| 1 | f | b | {f: b} | {b: f} | new pair |
| 2 | o | e | {f: b, o: e} | {b: f, e: o} | new pair |
| 3 | o | e | same | same | o already -> e, matches |
| 4 | t | r | + {t: r} | + {r: t} | new pair |

No conflicts, return `True`.""",
        chunks=[
            dict(code="""class Solution:
    def consistent_cipher(self, s: str, t: str) -> bool:
        forward, backward = {}, {}""",
                 explain="""- `forward` remembers what each letter of s turns into.
- `backward` remembers which letter of s claimed each character of t. It catches two letters sharing a target."""),
            dict(code="""        for a, b in zip(s, t):
            if forward.get(a, b) != b or backward.get(b, a) != a:
                return False""",
                 explain="""- `zip(s, t)` walks both strings side by side: `a` from s, `b` from t.
- `forward.get(a, b)`: if a has a target, that target; if not, b itself, so a brand new letter passes. If the stored target isn't b, a would map to two things.
- `backward.get(b, a) != a`: b was already claimed by a different letter."""),
            dict(code="""            forward[a] = b
            backward[b] = a
        return True""",
                 explain="""- Record the pair in both directions (harmless if it was already there).
- No conflicts across the whole string: a consistent code exists."""),
        ],
    ),
    "pattern-word-match": dict(
        restate="""A pattern like "abba" and a sentence like "up down down up". Does the sentence follow the pattern? Each letter stands for one word, the same letter always means the same word, and different letters mean different words. The word count must equal the letter count.""",
        brute="""Compare every pair of positions i, j: letters equal must mean words equal, and words equal must mean letters equal. **O(n^2)** pairs. With at most 300 letters that is fine in practice, but the dict method is O(n) and cleaner.

In code:

```python
class Solution:
    def follows_pattern(self, pattern: str, s: str) -> bool:
        words = s.split()
        if len(words) != len(pattern):
            return False
        n = len(words)
        for i in range(n):
            for j in range(i + 1, n):
                # equal letters need equal words, and different letters need different words
                if (pattern[i] == pattern[j]) != (words[i] == words[j]):
                    return False
        return True
```""",
        insight="""This is the consistent cipher again, with words in place of letters. Split the sentence, check the counts match, then keep **two dicts** (letter -> word and word -> letter) and reject the first conflict.

Hint words: "same letter always means the same word" and "different letters always mean different words".""",
        trace="""Example 1: `pattern = "abba"`, `s = "up down down up"`. Words: `[up, down, down, up]`, 4 words, 4 letters.

| step | ch | w | to_word | to_letter |
|---|---|---|---|---|
| 1 | a | up | {a: up} | {up: a} |
| 2 | b | down | + {b: down} | + {down: b} |
| 3 | b | down | b already -> down, ok | ok |
| 4 | a | up | a already -> up, ok | ok |

Return `True`.""",
        chunks=[
            dict(code="""class Solution:
    def follows_pattern(self, pattern: str, s: str) -> bool:
        words = s.split()
        if len(words) != len(pattern):
            return False""",
                 explain="""- `s.split()` gives the list of words.
- We need one word per letter. Check before zipping, because `zip` stops at the shorter list and would hide extra words or letters."""),
            dict(code="""        to_word, to_letter = {}, {}
        for ch, w in zip(pattern, words):
            if to_word.get(ch, w) != w or to_letter.get(w, ch) != ch:
                return False""",
                 explain="""- Two dicts so the pairing is checked in both directions.
- `to_word.get(ch, w)`: the word this letter already means, or w if it's new. A different word means a conflict.
- `to_letter.get(w, ch)`: the letter that already claimed this word. A different letter means two letters share one word."""),
            dict(code="""            to_word[ch] = w
            to_letter[w] = ch
        return True""",
                 explain="""- Save the pairing both ways, then keep going.
- No conflicts: the sentence follows the pattern."""),
        ],
    ),
    "dominant-vote": dict(
        restate="""A list of ballots, each with a candidate ID. One candidate has more than half of all ballots. Find that candidate.

Tiny example: `[4, 7, 4]`: 4 has 2 of 3 ballots, more than half, so return 4.""",
        brute="""For each candidate, count its ballots with `votes.count(v)`: each count is O(n), so **O(n^2)** total, about 2.5 * 10^9 steps for n = 5 * 10^4.

A better first answer: count everything once with a `Counter` and take the largest. That is O(n) time but O(n) extra space. The follow-up asks for O(1) space.

In code:

```python
class Solution:
    def winner(self, votes: List[int]) -> int:
        for v in votes:
            if votes.count(v) > len(votes) // 2:  # count scans every ballot
                return v
```""",
        insight="""Pair up ballots for different candidates and throw both away. The winner has more ballots than everyone else combined, so it can never run out of ballots first: it is the survivor.

You can do the cancelling in one pass with just two variables: a `candidate` and a `count` (its unmatched lead). This is called Boyer-Moore voting. Hint words: "more than half" is the guarantee that makes it work.""",
        trace="""Example 1: `votes = [4, 7, 4]`.

| step | v | count before | action | candidate | count after |
|---|---|---|---|---|---|
| 1 | 4 | 0 | count is 0, pick 4 | 4 | 1 |
| 2 | 7 | 1 | different, cancel | 4 | 0 |
| 3 | 4 | 0 | count is 0, pick 4 | 4 | 1 |

Return 4.""",
        chunks=[
            dict(code="""class Solution:
    def winner(self, votes: List[int]) -> int:
        candidate, count = None, 0""",
                 explain="""- `candidate` is the current survivor, `count` how many of its ballots are not cancelled yet. Nothing has been read, so no candidate and 0."""),
            dict(code="""        for v in votes:
            if count == 0:
                candidate = v""",
                 explain="""- Read each ballot once.
- When the count is 0, every ballot so far has been cancelled in pairs. Start over with this ballot as the new candidate."""),
            dict(code="""            count += 1 if v == candidate else -1""",
                 explain="""- A ballot for the candidate grows its lead.
- A ballot for anyone else cancels one of the candidate's ballots (the pair is thrown away)."""),
            dict(code="""        return candidate""",
                 explain="""- The majority can't be cancelled completely, so whoever survives is the answer. This relies on the guarantee; without it you would need a second pass to verify."""),
        ],
    ),
    "compact-sorted-unique": dict(
        restate="""A sorted list may have repeats, like `[1, 1, 2]`. Rewrite the front of the same list so it holds each value once, in order (`[1, 2, ...]`), and return how many distinct values there are (2). Whatever is left after them doesn't matter.""",
        brute="""Build `sorted(set(nums))` and copy it into the front. That is O(n log n) time and O(n) extra space, and it ignores the rule to work in place.

Another brute force deletes each repeat with `nums.pop(i)`, but each pop shifts the rest of the list: **O(n^2)**.

In code:

```python
class Solution:
    def squash(self, nums: List[int]) -> int:
        vals = sorted(set(nums))
        nums[:len(vals)] = vals
        return len(vals)
```""",
        insight="""The list is **sorted**, so repeats sit next to each other. A value is new exactly when it differs from the last value you kept.

Use two indexes (the fast and slow pointers idea): `read` scans every value, `write` marks where the next kept value goes. Hint words: "sorted" and "in place".""",
        trace="""Example 1: `nums = [1, 1, 2]`. Start with `write = 1` (nums[0] is always kept).

| read | nums[read] | last kept nums[write - 1] | new? | nums after | write |
|---|---|---|---|---|---|
| 1 | 1 | 1 | no | [1, 1, 2] | 1 |
| 2 | 2 | 1 | yes, copy to index 1 | [1, 2, 2] | 2 |

Return 2, and `nums[:2]` is `[1, 2]`.""",
        chunks=[
            dict(code="""class Solution:
    def squash(self, nums: List[int]) -> int:
        write = 1""",
                 explain="""- The first value is always kept (the list is non-empty), so the next distinct value goes at index 1."""),
            dict(code="""        for read in range(1, len(nums)):
            if nums[read] != nums[write - 1]:""",
                 explain="""- `read` visits every later value.
- `nums[write - 1]` is the last value we kept. In a sorted list, a value that differs from it is one we haven't kept yet."""),
            dict(code="""                nums[write] = nums[read]
                write += 1""",
                 explain="""- Copy the new value into the next free slot at the front.
- Move `write` forward. `write` never passes `read`, so we never overwrite a value we haven't read."""),
            dict(code="""        return write""",
                 explain="""- `write` is the number of values kept, which is k."""),
        ],
    ),
    "merge-into-first-list": dict(
        restate="""Two sorted lists. The first has extra zeros at the end as empty space, exactly enough for the second list. Merge so the first list becomes all the values in sorted order, without making a new list.

Tiny example: `first = [1, 4, 9, 0, 0]` (m = 3), `second = [2, 10]` -> first becomes `[1, 2, 4, 9, 10]`.""",
        brute="""Copy in and sort: `first[:] = sorted(first[:m] + second)`. That is **O((m + n) log(m + n))** and uses extra space. It works, but it ignores that both lists are already sorted.

Merging from the front in place is the trap: writing into `first[0]` overwrites a value you haven't used yet, so you would have to shift everything right, O(m * n).

In code:

```python
class Solution:
    def merge_into(self, first: List[int], m: int, second: List[int], n: int) -> None:
        first[:] = sorted(first[:m] + second)
```""",
        insight="""The free space is at the **back**. So merge from the back: compare the largest remaining values of both lists and put the bigger one in the last free slot. A slot you write into is always either empty or a value already moved, so nothing gets lost.

This is a two pointer idea (one pointer per list, plus a write pointer). Hint words: "sorted", "in place", "placeholder zeros at the end".""",
        trace="""Example 1: `first = [1, 4, 9, 0, 0]`, m = 3, `second = [2, 10]`, n = 2. Start `i = 2`, `j = 1`.

| k | first[i] | second[j] | bigger | first after |
|---|---|---|---|---|
| 4 | 9 | 10 | 10 (second) | [1, 4, 9, 0, 10], j = 0 |
| 3 | 9 | 2 | 9 (first) | [1, 4, 9, 9, 10], i = 1 |
| 2 | 4 | 2 | 4 (first) | [1, 4, 4, 9, 10], i = 0 |
| 1 | 1 | 2 | 2 (second) | [1, 2, 4, 9, 10], j = -1 |
| 0 | - | - | second is empty, stop | [1, 2, 4, 9, 10] |""",
        chunks=[
            dict(code="""class Solution:
    def merge_into(self, first: List[int], m: int, second: List[int], n: int) -> None:
        i, j = m - 1, n - 1""",
                 explain="""- `i` points at the largest real value in `first`, `j` at the largest in `second`. They move left as values are placed."""),
            dict(code="""        for k in range(m + n - 1, -1, -1):
            if j < 0:
                break""",
                 explain="""- `k` is the slot being filled, from the last index down to 0. `range(start, -1, -1)` counts down and includes 0.
- If `second` is used up, the rest of `first` is already sorted and already in its place, so stop."""),
            dict(code="""            if i >= 0 and first[i] > second[j]:
                first[k] = first[i]
                i -= 1""",
                 explain="""- `i >= 0` checks `first` still has real values (otherwise `first[i]` would read from the end with a negative index).
- If first's largest is bigger, move it to slot k and step `i` left."""),
            dict(code="""            else:
                first[k] = second[j]
                j -= 1""",
                 explain="""- Otherwise second's largest goes into slot k. Ties land here too, which is fine for sorted output."""),
        ],
    ),
    "shared-start": dict(
        restate="""Several file names. Find the longest beginning that all of them share. If even the first character differs, return an empty string.

Tiny example: "report_q1", "report_q2", "repo" all start with "repo", so the answer is "repo".""",
        brute="""Take the first name and try every prefix from longest to shortest, checking `all(n.startswith(p) for n in names)` each time. Each check is O(total characters), and you may try up to L prefixes: **O(L * total)**. With 200 names of length 200 that's around 8 * 10^6 steps: not terrible, but wasteful.

In code:

```python
class Solution:
    def shared_start(self, names: List[str]) -> str:
        p = names[0]
        while not all(n.startswith(p) for n in names):
            p = p[:-1]
        return p
```""",
        insight="""Check **column by column**: is character i the same in every name? The first column where some name disagrees (or a name runs out) ends the prefix. Using the shortest name as the reference means you never index past the end of any name.

This is a straightforward scan, not a hash map trick: sometimes the best solution is just careful indexing.""",
        trace="""Example 1: names `["report_q1", "report_q2", "repo"]`. Shortest is "repo".

| i | ch in "repo" | all match? |
|---|---|---|
| 0 | r | yes |
| 1 | e | yes |
| 2 | p | yes |
| 3 | o | yes |

The loop ends without a mismatch, so return the whole shortest name: "repo".""",
        chunks=[
            dict(code="""class Solution:
    def shared_start(self, names: List[str]) -> str:
        shortest = min(names, key=len)""",
                 explain="""- `min(..., key=len)` returns the shortest name. The answer can't be longer than it, and indexing up to its length is safe for every name."""),
            dict(code="""        for i, ch in enumerate(shortest):
            for name in names:
                if name[i] != ch:
                    return shortest[:i]""",
                 explain="""- For each column i, `ch` is the shortest name's character there.
- Every name must have that same character in column i.
- On the first mismatch, the shared part is the characters before column i: `shortest[:i]`."""),
            dict(code="""        return shortest""",
                 explain="""- All columns matched, so the entire shortest name is the shared start."""),
        ],
    ),
    "roman-numeral-value": dict(
        restate="""Turn a Roman numeral into a number. Add the symbol values, except when a smaller symbol comes right before a bigger one: then the smaller one is subtracted.

Tiny example: "XIV" is X (10) + IV (5 - 1 = 4) = 14.""",
        brute="""Replace each subtractive pair with its long form first ("IV" -> "IIII", "CM" -> "DCCCC", ...) and then add all symbols. That works, but you have to remember six special cases. The input is at most 15 characters, so any approach is fast; the goal here is clean logic.

In code:

```python
class Solution:
    def roman_value(self, s: str) -> int:
        for a, b in (("CM", "DCCCC"), ("CD", "CCCC"), ("XC", "LXXXX"), ("XL", "XXXX"), ("IX", "VIIII"), ("IV", "IIII")):
            s = s.replace(a, b)
        v = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
        return sum(v[c] for c in s)
```""",
        insight="""A symbol is subtracted **exactly when the next symbol is larger**. So one pass, looking one character ahead, handles every case without special-casing IV, IX, XL and the rest.

A dict holds the seven symbol values: the "lookup table" use of a hash map.""",
        trace="""Example 1: `s = "XIV"`.

| i | ch | value | next | next bigger? | total |
|---|---|---|---|---|---|
| 0 | X | 10 | I (1) | no, add | 10 |
| 1 | I | 1 | V (5) | yes, subtract | 9 |
| 2 | V | 5 | none | no, add | 14 |

Return 14.""",
        chunks=[
            dict(code="""class Solution:
    def roman_value(self, s: str) -> int:
        value = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
        total = 0""",
                 explain="""- `value` is a lookup table from symbol to number.
- `total` collects the answer."""),
            dict(code="""        for i, ch in enumerate(s):
            if i + 1 < len(s) and value[ch] < value[s[i + 1]]:
                total -= value[ch]""",
                 explain="""- Look at each symbol with its index so we can peek at the next one.
- `i + 1 < len(s)` makes sure a next symbol exists before reading `s[i + 1]` (otherwise IndexError on the last symbol).
- If the next symbol is bigger, this one is subtracted (the I in IV)."""),
            dict(code="""            else:
                total += value[ch]
        return total""",
                 explain="""- Every other symbol is added.
- After the loop, `total` is the value of the numeral."""),
        ],
    ),
    "find-text-position": dict(
        restate="""Find where a phrase first appears inside a line of text. Return the starting index, or -1 if it isn't there. Don't use the built-in `find`.

Tiny example: in "error at disk error", "error" first starts at index 0.""",
        brute="""Try every start position and compare character by character. This **is** the standard answer here: O(n * m) in the worst case, which is fine for these limits in practice. Faster algorithms exist (KMP, Rabin-Karp: O(n + m)) but are rarely expected for an Easy; mention them if asked.

In code:

```python
class Solution:
    def locate(self, line: str, phrase: str) -> int:
        n, m = len(line), len(phrase)
        for start in range(n - m + 1):
            matched = 0
            while matched < m and line[start + matched] == phrase[matched]:
                matched += 1
            if matched == m:  # every character matched
                return start
        return -1
```""",
        insight="""The phrase can only start at positions 0 through `n - m` (after that it wouldn't fit). At each start, compare a slice of length m with the phrase. The first match is the answer.

The detail that trips people: the loop bound. `range(n - m + 1)` includes the last start `n - m`.""",
        trace="""Example 1: `line = "error at disk error"` (n = 19), `phrase = "error"` (m = 5). Starts go 0..14.

1. i = 0: `line[0:5]` is "error", equal to the phrase. Return 0.

(If the first one hadn't matched we'd keep going; the second "error" starts at 14, the last possible start.)""",
        chunks=[
            dict(code="""class Solution:
    def locate(self, line: str, phrase: str) -> int:
        n, m = len(line), len(phrase)""",
                 explain="""- Store both lengths; we use them for the loop bound and the slice."""),
            dict(code="""        for i in range(n - m + 1):
            if line[i:i + m] == phrase:
                return i""",
                 explain="""- Valid starts are 0 to n - m inclusive, so `range(n - m + 1)`. If the phrase is longer than the line, this range is empty.
- `line[i:i + m]` is the m characters starting at i. Comparing it with the phrase costs O(m).
- First match wins, so return immediately."""),
            dict(code="""        return -1""",
                 explain="""- No start matched: the phrase isn't in the line."""),
        ],
    ),
})

GUIDED.update({
    "letters-from-clippings": [
        dict(kind="mcq", q="What do you actually need to know about `clippings` to answer the question?",
             options=["The order of its letters", "How many copies of each letter it has", "Only which letters appear", "Its length"],
             answer=1, explain="Each letter can be used once, so you need counts. Knowing only which letters appear fails on \"moon\" vs \"mon\"."),
        dict(kind="mcq", q="`have = Counter(\"mon\")`. What is `have[\"z\"]`?",
             options=["KeyError", "None", "0", "1"],
             answer=2, explain="A Counter returns 0 for missing keys, which is why it is handy for spending counts."),
        dict(kind="fill", q="Spend one copy per letter of the note.",
             code="have = Counter(clippings)\nfor ch in note:\n    if have[ch] == ___:\n        return False\n    have[ch] ___ 1\nreturn True",
             blanks=["0", "-="], explain="Out of copies means False. Otherwise use one copy."),
    ],
    "one-to-one-letter-map": [
        dict(kind="mcq", q="You only keep `forward = {letter of s: letter of t}` and reject when a letter gets a second target. Which input is wrongly accepted?",
             options=["s = \"aa\", t = \"ab\"", "s = \"ab\", t = \"cc\"", "s = \"abc\", t = \"bca\"", "s = \"a\", t = \"a\""],
             answer=1, explain="a -> c and b -> c never give one letter two targets, but two letters share c. You need a reverse check too."),
        dict(kind="mcq", q="What catches two letters mapping to the same target?",
             options=["Sorting both strings", "Comparing lengths", "A second dict from t's letters back to s's letters", "Counting letters in t"],
             answer=2, explain="`backward[b]` remembers which s-letter claimed b. A different claimant is a conflict."),
        dict(kind="fill", q="Fill in the two conflict checks.",
             code="for a, b in zip(s, t):\n    if forward.get(a, ___) != b or backward.get(b, ___) != a:\n        return False\n    forward[a] = b\n    backward[b] = a",
             blanks=["b", "a"], explain="Using the expected value as the default means a new letter passes the check."),
    ],
    "pattern-word-match": [
        dict(kind="mcq", q="`pattern = \"ab\"`, `s = \"go go stop\"`. What should you check first?",
             options=["Whether a maps to go", "That the number of words equals the number of letters", "Whether the words are sorted", "Whether s has duplicates"],
             answer=1, explain="3 words vs 2 letters is an instant False. `zip` would quietly drop the extra word, so check lengths first."),
        dict(kind="mcq", q="Which earlier problem is this most like?",
             options=["Two Transactions That Hit the Target", "Consistent Letter Cipher (a two-way mapping)", "Any Account Number Repeated?", "Read a Roman Numeral"],
             answer=1, explain="Same rule, one-to-one in both directions, just with words instead of letters."),
        dict(kind="fill", q="Complete the setup and the check.",
             code="words = s.___()\nif len(words) != len(pattern):\n    return False\nfor ch, w in zip(pattern, words):\n    if to_word.get(ch, w) != w or to_letter.get(w, ch) != ___:\n        return False",
             blanks=["split", "ch"], explain="`split()` makes the word list. The word must be claimed by this same letter."),
    ],
    "dominant-vote": [
        dict(kind="mcq", q="Counting with a dict is O(n) time. What does it cost in space?",
             options=["O(1)", "O(log n)", "O(n) in the worst case", "O(n^2)"],
             answer=2, explain="Every ballot could be for a different candidate (besides the majority), so the dict can grow with n."),
        dict(kind="mcq", q="Cancel one majority ballot against one other ballot, over and over. Why does the majority always survive?",
             options=["It appears first", "It has more ballots than all other candidates combined", "It has the largest ID", "It doesn't always survive"],
             answer=1, explain="More than half means it outnumbers everyone else put together, so it can't run out first."),
        dict(kind="mcq", q="With `candidate` and `count`, what do you do when `count == 0`?",
             options=["Return candidate", "Make the current ballot the new candidate", "Skip the ballot", "Reset candidate to None"],
             answer=1, explain="All earlier ballots cancelled out, so start fresh with this one."),
        dict(kind="fill", q="Fill in the voting loop.",
             code="for v in votes:\n    if count == 0:\n        candidate = ___\n    count += 1 if v == candidate else ___",
             blanks=["v", "-1"], explain="Pick the current ballot when the lead is gone; a different ballot cancels one."),
    ],
    "compact-sorted-unique": [
        dict(kind="mcq", q="The list is sorted. Where are all the copies of a value?",
             options=["Anywhere in the list", "Next to each other", "At the end", "At even indexes"],
             answer=1, explain="Sorting groups equal values, so a value is new exactly when it differs from the one before it."),
        dict(kind="mcq", q="You keep a `write` index for the next kept value. What do you compare `nums[read]` with?",
             options=["nums[read + 1]", "nums[0]", "nums[write - 1], the last value kept", "Every value before it"],
             answer=2, explain="The last kept value is the only one that could equal it, because the list is sorted."),
        dict(kind="fill", q="Fill in the copy step.",
             code="write = 1\nfor read in range(1, len(nums)):\n    if nums[read] != nums[write - 1]:\n        nums[___] = nums[read]\n        write ___ 1\nreturn write",
             blanks=["write", "+="], explain="Copy into the next free slot, then move the write position forward."),
    ],
    "merge-into-first-list": [
        dict(kind="mcq", q="Why is merging from the front of `first` a problem?",
             options=["It's slower", "Writing to first[0] can overwrite a value you haven't placed yet", "It doesn't sort", "It fails on negative numbers"],
             answer=1, explain="The real values sit at the front. Writing there destroys them unless you shift everything."),
        dict(kind="mcq", q="Where is the free space you can safely write into?",
             options=["At the front", "In the middle", "At the back (the placeholder zeros)", "In second"],
             answer=2, explain="So fill from the back, placing the largest values first."),
        dict(kind="mcq", q="When can you stop the loop early?",
             options=["When first runs out", "When second runs out", "Never", "When the values are equal"],
             answer=1, explain="Once second is empty, the remaining values of first are already in the right place."),
        dict(kind="fill", q="Fill in the comparison and the pointer move.",
             code="if i >= 0 and first[i] > second[j]:\n    first[k] = first[i]\n    i -= 1\nelse:\n    first[k] = second[___]\n    j ___ 1",
             blanks=["j", "-="], explain="Otherwise take second's largest and step its pointer left."),
    ],
    "shared-start": [
        dict(kind="mcq", q="What is the longest the answer could possibly be?",
             options=["The longest name", "The shortest name", "The first name", "The total length"],
             answer=1, explain="Every name must contain the prefix, including the shortest one."),
        dict(kind="mcq", q="Scanning column by column, when do you stop?",
             options=["At the first column where some name has a different character", "After checking all columns of the longest name", "When you find a repeated letter", "Never, check everything"],
             answer=0, explain="The prefix ends right before the first column that disagrees."),
        dict(kind="fill", q="Fill in the mismatch return.",
             code="shortest = min(names, key=___)\nfor i, ch in enumerate(shortest):\n    for name in names:\n        if name[i] != ch:\n            return shortest[:___]\nreturn shortest",
             blanks=["len", "i"], explain="`key=len` finds the shortest name; the prefix is everything before column i."),
    ],
    "roman-numeral-value": [
        dict(kind="mcq", q="In \"XIV\", why is the I subtracted?",
             options=["I is always subtracted", "The symbol after it (V) is larger", "It's in the middle", "X comes before it"],
             answer=1, explain="A symbol is subtracted exactly when the next one is larger."),
        dict(kind="mcq", q="What must you check before reading `s[i + 1]`?",
             options=["That s is uppercase", "That `i + 1 < len(s)`", "That s[i] is not I", "Nothing"],
             answer=1, explain="The last symbol has no next one; reading past the end raises IndexError."),
        dict(kind="fill", q="Fill in the subtract rule.",
             code="for i, ch in enumerate(s):\n    if i + 1 < len(s) and value[ch] ___ value[s[i + 1]]:\n        total -= value[ch]\n    else:\n        total ___ value[ch]",
             blanks=["<", "+="], explain="Smaller before larger means subtract, otherwise add."),
    ],
    "find-text-position": [
        dict(kind="mcq", q="`line` has length 10 and `phrase` has length 3. What is the last index where the phrase could start?",
             options=["9", "8", "7", "10"],
             answer=2, explain="It needs 3 characters: indexes 7, 8, 9. So the last start is n - m = 7."),
        dict(kind="mcq", q="Which loop visits exactly the valid starts?",
             options=["range(n)", "range(n - m)", "range(n - m + 1)", "range(m)"],
             answer=2, explain="`range` stops before its argument, so add 1 to include n - m."),
        dict(kind="fill", q="Fill in the bound and the slice.",
             code="for i in range(n - m + ___):\n    if line[i:i + ___] == phrase:\n        return i\nreturn -1",
             blanks=["1", "m"], explain="Include the last start, and compare m characters."),
    ],
})
LEARN.update({
    "anagram-buckets": dict(
        restate="""You get a list of words. Put words in the same pile when they use exactly the same letters the same number of times, just shuffled. Return the piles.

Tiny example: `["ab", "ba", "c"]` becomes `[["ab", "ba"], ["c"]]`. "ab" and "ba" share the letters a and b; "c" is alone.""",
        brute="""Compare every word with every pile you have so far, and check "same letters?" by sorting both:

```python
class Solution:
    def bucket_words(self, words: List[str]) -> List[List[str]]:
        piles = []
        for w in words:
            for pile in piles:
                if sorted(pile[0]) == sorted(w):  # same letters?
                    pile.append(w)
                    break
            else:  # the loop never hit break: no pile fits, so start a new one
                piles.append([w])
        return piles
```

With n words this compares each word against up to n piles: **O(n^2 * m log m)** for words of length m. At n = 10^4 that is about 10^8 comparisons, each sorting up to 100 letters. Far too slow.""",
        insight="""The words in one pile all share something that does **not depend on order**: their letter counts (or their sorted letters). If you compute that signature for each word, two words belong together exactly when their signatures are equal.

"Equal signature means same pile" is a dict lookup, not a scan. This is the lesson's **group_by_key** template: `groups[key(item)].append(item)` with a `defaultdict(list)`. The hint in the statement is the word **group** plus "rearrangement", which tells you order should not matter in the key.""",
        trace="""Example 1: `["tea", "ant", "eat", "tan", "ate", "nab"]`. The key is the tuple of 26 letter counts; below it is written as just the letters that appear.

| word | key (letter counts) | groups after this step |
| --- | --- | --- |
| tea | a1 e1 t1 | {a1e1t1: [tea]} |
| ant | a1 n1 t1 | adds {a1n1t1: [ant]} |
| eat | a1 e1 t1 | a1e1t1: [tea, eat] |
| tan | a1 n1 t1 | a1n1t1: [ant, tan] |
| ate | a1 e1 t1 | a1e1t1: [tea, eat, ate] |
| nab | a1 b1 n1 | adds {a1b1n1: [nab]} |

Return the three lists: `[["tea", "eat", "ate"], ["ant", "tan"], ["nab"]]`.""",
        chunks=[
            dict(code='''class Solution:
    def bucket_words(self, words: List[str]) -> List[List[str]]:
        groups = defaultdict(list)''',
                 explain="""- `groups` maps a signature to the list of words with that signature.
- `defaultdict(list)` means the first time we use a new key, it starts as an empty list automatically. With a plain dict you would need `if key not in groups: groups[key] = []`."""),
            dict(code='''        for w in words:
            key = [0] * 26''',
                 explain="""- Visit every word once.
- `key` is a list of 26 zeros, one counter for each letter a to z. It will become this word's signature."""),
            dict(code='''            for ch in w:
                key[ord(ch) - ord("a")] += 1''',
                 explain="""- `ord(ch)` is the character's number code. Subtracting `ord("a")` turns 'a' into 0, 'b' into 1, up to 'z' into 25, which is exactly the slot for that letter.
- Add one to that letter's counter. After the loop, `key` says how many of each letter the word has, and the order of letters in the word no longer matters."""),
            dict(code='''            groups[tuple(key)].append(w)''',
                 explain="""- Dict keys must be **hashable** (unchangeable). A list can change, so it can't be a key. A tuple can't, so `tuple(key)` works.
- Words with the same counts produce the same tuple and land in the same list."""),
            dict(code='''        return list(groups.values())''',
                 explain="""- We only needed the keys to match words up. The answer is the lists themselves, so return the dict's values as a list."""),
        ],
    ),
    "most-common-k": dict(
        restate="""You get a list of ticker IDs, one per trade, and a number k. Return the k IDs that show up most often. Order of the answer does not matter.

Tiny example: trades `[1, 1, 2]`, k = 1. ID 1 appears twice, ID 2 once, so the answer is `[1]`.""",
        brute="""For each distinct ID, count it by scanning the whole list, then sort IDs by count:

```python
class Solution:
    def top_k(self, trades: List[int], k: int) -> List[int]:
        # count(x) scans the whole list for every distinct ID
        ids = sorted(set(trades), key=lambda x: trades.count(x), reverse=True)
        return ids[:k]
```

`trades.count(x)` is O(n) and runs once per distinct ID, so this is **O(n * d)** where d is the number of distinct IDs. At n = 10^5 with many distinct IDs, that approaches 10^10 steps. Counting once with a Counter and sorting fixes most of it (O(n log n)), and buckets get it to O(n).""",
        insight="""Two separate jobs: **count** each ID (a Counter, one pass), then **pick the top k counts**.

For the second job, notice that a count can only be between 1 and n (you can't appear more times than there are trades). Small whole numbers in a known range mean you can use them as list indexes: bucket number c holds every ID seen exactly c times. Reading buckets from the highest index down gives the most frequent IDs first, with no sorting.

Words that hint at it: "most often" means counting (lesson tool: dict / Counter for "how many?"), and "k most" means a top-k pick (heap or buckets).""",
        trace="""Example 1: trades `[5, 5, 5, 2, 2, 9]`, k = 2.

1. Count: `{5: 3, 2: 2, 9: 1}`.
2. Make 7 empty buckets (indexes 0 to 6, since n = 6).
3. Fill: `buckets[3] = [5]`, `buckets[2] = [2]`, `buckets[1] = [9]`.
4. Walk c = 6, 5, 4: all empty.
5. c = 3: take 5. result = [5].
6. c = 2: take 2. result = [5, 2]. That is k = 2 IDs, so return `[5, 2]`.""",
        chunks=[
            dict(code='''class Solution:
    def top_k(self, trades: List[int], k: int) -> List[int]:
        counts = Counter(trades)''',
                 explain="""- `Counter(trades)` walks the list once and builds a dict of ID -> how many times it appears. O(n)."""),
            dict(code='''        buckets = [[] for _ in range(len(trades) + 1)]''',
                 explain="""- Make `n + 1` empty lists, indexes 0 to n. Bucket c will hold IDs that appear exactly c times. The biggest possible count is n, so we need index n.
- The list comprehension creates a **separate** list each time. `[[]] * (n + 1)` would make n + 1 references to one shared list, so appending to one bucket would change them all."""),
            dict(code='''        for ticker, c in counts.items():
            buckets[c].append(ticker)''',
                 explain="""- `counts.items()` gives (ID, count) pairs.
- Drop each ID into the bucket for its count. Now IDs are grouped by frequency without any sorting."""),
            dict(code='''        result = []
        for c in range(len(buckets) - 1, 0, -1):''',
                 explain="""- `result` collects IDs, most frequent first.
- `range(len(buckets) - 1, 0, -1)` counts down from n to 1. We skip bucket 0 because nothing appears 0 times."""),
            dict(code='''            for ticker in buckets[c]:
                result.append(ticker)
                if len(result) == k:
                    return result
        return result''',
                 explain="""- Take every ID in the current bucket.
- As soon as we have k IDs we are done, so return right away. The problem promises no tie at the cutoff, so stopping mid-bucket never gives a wrong answer.
- The final `return result` is a safety net; with valid input the early return always fires."""),
        ],
    ),
    "product-without-self": dict(
        restate="""For each position in the list, multiply together every **other** value and put that product in the answer at that position. You may not divide.

Tiny example: `[2, 3, 4]` gives `[12, 8, 6]`: position 0 multiplies 3 and 4, position 1 multiplies 2 and 4, position 2 multiplies 2 and 3.""",
        brute="""For each index, loop over all the others and multiply:

```python
class Solution:
    def others_product(self, nums: List[int]) -> List[int]:
        n = len(nums)
        out = []
        for i in range(n):
            p = 1
            for j in range(n):
                if j != i:  # skip the number itself
                    p *= nums[j]
            out.append(p)
        return out
```

That is **O(n^2)**. At n = 10^5 that is 10^10 multiplications, far too slow. (Multiplying everything once and dividing by `nums[i]` is O(n), but the problem forbids division, and it breaks when a value is 0.)""",
        insight=""""Everything except position i" splits into two pieces: everything **left** of i and everything **right** of i. So `out[i] = (product of the prefix before i) * (product of the suffix after i)`.

This is the **prefix sums** idea from the lesson, using multiplication instead of addition. One pass from the left builds all prefix products, one pass from the right builds all suffix products. The phrase "except itself" with "no division" is the hint: you need the parts on each side, not the total.""",
        trace="""Example 1: `nums = [2, 3, 4]`.

Left pass (store the product of everything left of i, then include nums[i]):

| i | out[i] = left | left after `left *= nums[i]` |
| --- | --- | --- |
| 0 | 1 | 2 |
| 1 | 2 | 6 |
| 2 | 6 | 24 |

out = [1, 2, 6]. Right pass (multiply in everything right of i):

| i | out[i] *= right | right after `right *= nums[i]` |
| --- | --- | --- |
| 2 | 6 * 1 = 6 | 4 |
| 1 | 2 * 4 = 8 | 12 |
| 0 | 1 * 12 = 12 | 24 |

Answer: `[12, 8, 6]`.""",
        chunks=[
            dict(code='''class Solution:
    def others_product(self, nums: List[int]) -> List[int]:
        n = len(nums)
        out = [1] * n''',
                 explain="""- `out` is the answer list. Starting every slot at 1 is safe because 1 does not change a product."""),
            dict(code='''        left = 1
        for i in range(n):
            out[i] = left
            left *= nums[i]''',
                 explain="""- `left` is the product of everything strictly left of index i. Nothing is left of index 0, and the product of nothing is 1.
- `out[i] = left` saves the left product **before** nums[i] is included, because out[i] must skip nums[i].
- `left *= nums[i]` then includes nums[i], ready for index i + 1."""),
            dict(code='''        right = 1
        for i in range(n - 1, -1, -1):
            out[i] *= right
            right *= nums[i]''',
                 explain="""- The mirror image, walking from the last index down to 0. `right` is the product of everything strictly right of i.
- `out[i] *= right` multiplies in the right side. out[i] already held the left side, so now it holds left times right, which is every value except nums[i].
- `right *= nums[i]` includes nums[i] for the index to its left."""),
            dict(code='''        return out''',
                 explain="""- Two passes, no division, and only two extra numbers (`left`, `right`) besides the output."""),
        ],
    ),
    "sudoku-board-check": dict(
        restate="""You see a partly filled 9 by 9 Sudoku grid. Empty cells are ".". Check only the rule "no digit twice in the same row, column, or 3 by 3 box". You do not need to solve it.

Tiny example: if row 0 has a 1 in column 0 and another 1 in column 8, the board breaks the row rule, so the answer is False.""",
        brute="""Compare every filled cell with every other filled cell: if they hold the same digit and share a row, column, or box, fail.

```python
class Solution:
    def board_ok(self, board: List[List[str]]) -> bool:
        # 1. Collect every filled cell as (row, column, digit)
        cells = []
        for r in range(9):
            for c in range(9):
                if board[r][c] != ".":
                    cells.append((r, c, board[r][c]))

        # 2. Compare every pair of filled cells once
        for i in range(len(cells)):
            for j in range(i + 1, len(cells)):
                r1, c1, d1 = cells[i]
                r2, c2, d2 = cells[j]
                same_row = r1 == r2
                same_col = c1 == c2
                same_box = r1 // 3 == r2 // 3 and c1 // 3 == c2 // 3
                if d1 == d2 and (same_row or same_col or same_box):
                    return False

        # 3. No pair broke a rule
        return True
```

With up to 81 cells that is about 3,240 pairs. The board size is fixed, so this is technically O(1) and would pass. The point of the problem is the clean O(81) one-pass version using sets, which is what interviewers want to see.""",
        insight="""Each of the 27 units (9 rows, 9 columns, 9 boxes) asks **"have I seen this digit before?"**. That is the lesson's **seen_before** template with a set, used 27 times at once.

The only new idea is naming the box a cell is in: `r // 3` tells you which band of three rows (0, 1, 2), `c // 3` which stack of three columns. Combine them as `(r // 3) * 3 + c // 3` to number the boxes 0 to 8. The hint words are "no digit repeats", which is a duplicate check.""",
        trace="""Example 1: digits at (0,0) = 5, (0,4) = 7, (4,4) = 5, (8,8) = 9. All other cells are ".", which we skip.

| cell | digit | box = (r//3)*3 + c//3 | already in row / col / box? | action |
| --- | --- | --- | --- | --- |
| (0,0) | 5 | 0 | no / no / no | add 5 to row 0, col 0, box 0 |
| (0,4) | 7 | 1 | no / no / no | add 7 to row 0, col 4, box 1 |
| (4,4) | 5 | 4 | no (row 4 empty) / no (col 4 has 7) / no | add |
| (8,8) | 9 | 8 | no / no / no | add |

No conflict was found, so return True. The two 5s are in different rows, columns and boxes.""",
        chunks=[
            dict(code='''class Solution:
    def board_ok(self, board: List[List[str]]) -> bool:
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]''',
                 explain="""- Three lists of 9 sets each. `rows[r]` holds the digits already placed in row r; `cols` and `boxes` work the same way.
- The comprehension makes 9 separate sets (not one shared set)."""),
            dict(code='''        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == ".":
                    continue''',
                 explain="""- Visit every cell, row by row.
- `d` is the cell's contents. An empty cell can't cause a repeat, so `continue` skips to the next cell."""),
            dict(code='''                b = (r // 3) * 3 + c // 3''',
                 explain="""- `//` is whole-number division. `r // 3` is 0 for rows 0 to 2, 1 for rows 3 to 5, 2 for rows 6 to 8. Same for columns.
- Multiplying the row band by 3 and adding the column stack numbers the boxes 0, 1, 2 across the top, 3, 4, 5 in the middle, 6, 7, 8 at the bottom."""),
            dict(code='''                if d in rows[r] or d in cols[c] or d in boxes[b]:
                    return False''',
                 explain="""- Three O(1) set lookups. If the digit already appeared in this row, column, or box, the board is broken, so stop and return False."""),
            dict(code='''                rows[r].add(d)
                cols[c].add(d)
                boxes[b].add(d)
        return True''',
                 explain="""- First time this digit appears in these units: record it in all three sets.
- If we get through all 81 cells without a conflict, the board is legal so far."""),
        ],
    ),
    "longest-run-of-integers": dict(
        restate="""You get unsorted whole numbers. Find the longest chain like 4, 5, 6, 7 where every number in the chain is somewhere in the list. Positions don't matter and repeats count once. Return the chain's length.

Tiny example: `[3, 1, 2, 9]` contains 1, 2, 3, so the answer is 3.""",
        brute="""Option 1: for each value x, keep checking if x + 1, x + 2, ... are in the list using `in` on the list. Each check is O(n) and a chain can be n long, so this is **O(n^3)** in the worst case.

Option 2: sort, then walk and count runs of neighbors that differ by 1. That is **O(n log n)**, fine in practice, but the problem asks for O(n).

At n = 10^5, O(n^3) is 10^15 steps, hopeless.

Option 1 in code:

```python
class Solution:
    def longest_streak(self, ids: List[int]) -> int:
        best = 0
        for x in ids:
            length = 1
            while x + length in ids:  # O(n) search in a list, every step
                length += 1
            best = max(best, length)
        return best
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Two ideas:

1. Put the values in a **set** so "is x + 1 present?" is O(1) (the lesson's set tool for "have I seen it?").
2. Only start counting from the **first** value of a chain. x starts a chain exactly when x - 1 is **not** in the set. Values in the middle of a chain are skipped, so each value is stepped over by the counting loop only once in total. That keeps the whole thing O(n).

The hint words are "unsorted" plus "O(n)", which rules out sorting and points to hashing.""",
        trace="""Example 1: `[10, 4, 20, 1, 3, 2]`, set = {1, 2, 3, 4, 10, 20}. (A set's loop order can vary; the result is the same.)

| x | x - 1 in set? | action | best |
| --- | --- | --- | --- |
| 10 | 9: no, start | 11 missing, length 1 | 1 |
| 4 | 3: yes | skip, middle of a chain | 1 |
| 20 | 19: no, start | 21 missing, length 1 | 1 |
| 1 | 0: no, start | 2, 3, 4 present, 5 missing, length 4 | 4 |
| 3 | 2: yes | skip | 4 |
| 2 | 1: yes | skip | 4 |

Return 4.""",
        chunks=[
            dict(code='''class Solution:
    def longest_streak(self, ids: List[int]) -> int:
        present = set(ids)
        best = 0''',
                 explain="""- `present` gives O(1) membership checks and drops repeats, which must count once anyway.
- `best` is the longest chain found so far. It stays 0 if the list is empty."""),
            dict(code='''        for x in present:
            if x - 1 in present:
                continue''',
                 explain="""- Loop over the distinct values (the set, not the original list, so repeats aren't processed twice).
- If x - 1 exists, x is not the start of its chain. The chain's real start will count it, so skip x. This one line is what makes the algorithm O(n) instead of O(n^2)."""),
            dict(code='''            length = 1
            while x + length in present:
                length += 1''',
                 explain="""- x starts a chain of at least length 1 (x itself).
- Keep asking "is the next number there?" `x + length` is the next number after the chain so far. Stop at the first gap."""),
            dict(code='''            best = max(best, length)
        return best''',
                 explain="""- Keep the longest chain seen.
- Every value is visited once by the for loop and at most once by some while loop, so total work is O(n)."""),
        ],
    ),
    "pack-unpack-strings": dict(
        restate="""Write `encode`, which squashes a list of strings into one string, and `decode`, which turns that string back into exactly the same list. The strings can contain anything, including the characters you might want to use as separators, and can be empty.

Tiny example: `["hi", ""]` might encode to `"2#hi0#"`, and decoding that must give back `["hi", ""]`.""",
        brute="""The obvious idea is to join with a separator and split on it:

```python
def encode(strs): return ",".join(strs)
def decode(s): return s.split(",")
```

This is fast (O(total length)) but **wrong**: `["a,b"]` and `["a", "b"]` both encode to `"a,b"`. It also can't tell `[]` from `[""]`. Picking a rarer separator only makes the bug rarer, because the strings can contain any character. So the problem is about correctness, not speed.

A slower version that does work turns every character into its number, so the separators can never be confused with the text:

```python
class Solution:
    def encode(self, strs: List[str]) -> str:
        out = ""
        for s in strs:
            # write each character as its number, so "," and ";" can only be separators
            out += ",".join(str(ord(ch)) for ch in s) + ";"
        return out

    def decode(self, packed: str) -> List[str]:
        out = []
        for part in packed.split(";")[:-1]:  # [:-1] drops the empty piece after the last ";"
            if part == "":
                out.append("")
            else:
                out.append("".join(chr(int(num)) for num in part.split(",")))
        return out
```""",
        insight="""If each piece **announces its own length** before its contents, the decoder never has to guess where a string ends: it reads the length, then takes exactly that many characters, no matter what they are.

The length itself needs an end marker, but that is safe: the length is only digits, so the first '#' after it must be the marker. Whatever comes after is counted, not searched. The statement's hint is "can contain any characters, including digits, #, commas", which tells you that every separator idea will fail.""",
        trace="""Example 1: `["hi", "there"]`.

Encode: "hi" has length 2 -> `"2#hi"`; "there" has length 5 -> `"5#there"`. Packed: `"2#hi5#there"` (11 characters, indexes 0 to 10).

Decode:

| step | i | j (next '#') | size = int(packed[i:j]) | taken = packed[j+1 : j+1+size] | next i |
| --- | --- | --- | --- | --- | --- |
| 1 | 0 | 1 | 2 | "hi" (indexes 2, 3) | 4 |
| 2 | 4 | 5 | 5 | "there" (indexes 6 to 10) | 11 |

i = 11 equals the length, so stop. Result `["hi", "there"]`.""",
        chunks=[
            dict(code='''class Solution:
    def encode(self, strs: List[str]) -> str:
        return "".join(f"{len(s)}#{s}" for s in strs)''',
                 explain="""- For each string, build `length#string` with an f-string. `f"{len(s)}#{s}"` for "a#b" gives "3#a#b".
- `"".join(...)` glues all the pieces with nothing between them. That is fine because every piece says how long it is.
- An empty list gives "", and an empty string gives "0#", so `[]` and `[""]` stay different."""),
            dict(code='''    def decode(self, packed: str) -> List[str]:
        out = []
        i = 0
        while i < len(packed):''',
                 explain="""- `out` collects decoded strings in order.
- `i` is our reading position, always at the start of a length header.
- Each loop reads one header plus one string, until the whole packed text is used."""),
            dict(code='''            j = packed.index("#", i)
            size = int(packed[i:j])''',
                 explain="""- `packed.index("#", i)` finds the first '#' at or after position i. The header is only digits, so this '#' is the end of the header, never part of a string.
- `packed[i:j]` is the digits, and `int(...)` turns them into the length."""),
            dict(code='''            out.append(packed[j + 1:j + 1 + size])
            i = j + 1 + size
        return out''',
                 explain="""- The string starts right after the '#' (index j + 1) and is exactly `size` characters long. Any '#' or digits inside it are just data because we count instead of searching.
- Move `i` past the string to the next header.
- When i reaches the end, every string has been recovered."""),
        ],
    ),
    "shift-right-in-place": dict(
        restate="""Slide every value in the list k places to the right. Values pushed off the end come back around at the front. Change the list itself instead of returning a new one.

Tiny example: `[1, 2, 3]` rotated by 1 becomes `[3, 1, 2]`.""",
        brute="""Do it one step at a time: take the last value off and put it at the front, k times.

```python
class Solution:
    def rotate_right(self, nums: List[int], k: int) -> None:
        for _ in range(k):
            last = nums.pop()     # take the last value off
            nums.insert(0, last)  # O(n): every other value shifts right
```

`insert(0, ...)` shifts every value over, so each step is O(n), giving **O(n * k)**. At n = 10^5 and k = 10^5 that is 10^10 moves. Slicing a copy (`nums[:] = nums[-k:] + nums[:-k]`) is O(n) time but uses O(n) extra space.""",
        insight="""Rotating by n does nothing, so first reduce k with `k %= n`.

Then the trick: reversing the whole list puts the last k values at the front, just backwards, and the first n - k values at the back, also backwards. Reversing each of those two parts fixes their order. Each reversal is the **two pointers** swap from both ends, so the total is O(n) time and O(1) space.

The hint words are "in place" and "O(1) extra space", which rule out building a new list.""",
        trace="""Example 1: `nums = [1, 2, 3, 4, 5]`, k = 2. n = 5, so `k %= 5` keeps k = 2.

1. `flip(0, 4)` reverses everything: `[5, 4, 3, 2, 1]`. The values that must end up in front (4, 5) are in front, but backwards.
2. `flip(0, 1)` reverses the first k = 2 values: `[4, 5, 3, 2, 1]`.
3. `flip(2, 4)` reverses the rest: `[4, 5, 1, 2, 3]`. Done.""",
        chunks=[
            dict(code='''class Solution:
    def rotate_right(self, nums: List[int], k: int) -> None:
        n = len(nums)
        k %= n''',
                 explain="""- `k %= n` keeps only the remainder of k divided by n. Rotating 7 times on a list of 5 is the same as rotating 2 times. Without this, `k - 1` could point past the end of the list."""),
            dict(code='''
        def flip(lo, hi):
            while lo < hi:
                nums[lo], nums[hi] = nums[hi], nums[lo]
                lo += 1
                hi -= 1''',
                 explain="""- A helper function defined inside the method. It can see `nums` from the outer function.
- It reverses the slice from index `lo` to `hi` (both included) in place using two pointers: swap the ends, move both inward, stop when they meet.
- `a, b = b, a` swaps two values in one line in Python."""),
            dict(code='''
        flip(0, n - 1)
        flip(0, k - 1)
        flip(k, n - 1)''',
                 explain="""- Reverse the whole list, then the first k values, then the rest. If k is 0, `flip(0, -1)` does nothing because 0 < -1 is false, and the two full reversals cancel out.
- The method returns nothing (None). The judge looks at `nums` after the call, which is why we change it in place rather than assigning a new list to the name `nums`."""),
        ],
    ),
    "count-sum-k-subarrays": dict(
        restate="""You have a list of daily changes (some negative). Count how many runs of consecutive days add up to exactly k. Every start day and end day pair counts separately.

Tiny example: changes `[2, 1, 3]`, k = 3. The runs [2, 1] and [3] both add to 3, so the answer is 2.""",
        brute="""Try every start and every end, and add up the run:

```python
class Solution:
    def count_stretches(self, changes: List[int], k: int) -> int:
        n = len(changes)
        count = 0
        for i in range(n):         # every start
            total = 0
            for j in range(i, n):  # every end
                total += changes[j]
                if total == k:
                    count += 1
        return count
```

That is **O(n^2)**. At n = 2 * 10^4 that is 4 * 10^8 additions, too slow (especially in Python). A sliding window does not work because negative numbers mean growing the window can shrink the sum.""",
        insight="""Use **prefix sums**: let `running` be the total of all days so far. The run from day i + 1 to day j sums to `prefix[j] - prefix[i]`. We want that to equal k, so we want an earlier prefix equal to `running - k`.

So at each day, ask a dict "how many earlier prefixes equal `running - k`?" This is exactly the lesson's **count_subarrays_with_sum** template (and the third visual). Seed the dict with `{0: 1}` so runs that start on day 0 are counted. The hint words are "contiguous" plus "sum to exactly k", and negatives in the input, which rule out a sliding window.""",
        trace="""Example 1: changes `[1, 2, 1, 2, 1]`, k = 3. Start with `seen = {0: 1}`.

| x | running | running - k | seen[running - k] | total | seen after recording running |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | -2 | 0 | 0 | {0:1, 1:1} |
| 2 | 3 | 0 | 1 | 1 | {0:1, 1:1, 3:1} |
| 1 | 4 | 1 | 1 | 2 | adds 4:1 |
| 2 | 6 | 3 | 1 | 3 | adds 6:1 |
| 1 | 7 | 4 | 1 | 4 | adds 7:1 |

Return 4.""",
        chunks=[
            dict(code='''class Solution:
    def count_stretches(self, changes: List[int], k: int) -> int:
        seen = {0: 1}
        running = 0
        total = 0''',
                 explain="""- `seen` maps a prefix sum to how many times it has appeared so far.
- It starts with `{0: 1}`: before any day, the total is 0, and that "empty prefix" lets a run that starts at the very first day be counted.
- `running` is the prefix sum; `total` is the answer."""),
            dict(code='''        for x in changes:
            running += x''',
                 explain="""- Walk the days once. After this line, `running` is the sum of every day up to and including today."""),
            dict(code='''            total += seen.get(running - k, 0)''',
                 explain="""- A run ending today sums to k when it starts right after some earlier prefix equal to `running - k`.
- Each earlier time that prefix appeared is a different start, so add how many there are. `.get(key, 0)` returns 0 when the prefix never appeared."""),
            dict(code='''            seen[running] = seen.get(running, 0) + 1
        return total''',
                 explain="""- Record today's prefix **after** counting. Doing it before would let a run of zero days count when k is 0.
- One pass with O(1) dict work per day: O(n) time, O(n) space for the dict."""),
        ],
    ),
    "number-to-roman": dict(
        restate="""Turn a normal number from 1 to 3999 into Roman numerals.

Tiny example: 14 becomes "XIV": X is 10, then IV is 4.""",
        brute="""You could handle each digit with lots of if statements ("if the tens digit is 4, write XL, if it is 9, write XC, ..."). It works but is long and easy to get wrong.

Speed is not the issue here: the number is at most 3999, so any approach is O(1). The goal is a short, correct method.

In code:

```python
class Solution:
    def to_roman(self, num: int) -> str:
        out = ""
        # (place value, symbol for 1, symbol for 5, symbol for 10) at that place
        places = [(1000, "M", "", ""), (100, "C", "D", "M"), (10, "X", "L", "C"), (1, "I", "V", "X")]
        for value, one, five, ten in places:
            digit = num // value % 10
            if digit == 9:
                out += one + ten
            elif digit >= 5:
                out += five + one * (digit - 5)
            elif digit == 4:
                out += one + five
            else:
                out += one * digit
        return out
```""",
        insight="""Treat the six subtractive pairs (CM, CD, XC, XL, IX, IV) as **symbols of their own**. Then you have 13 symbols, and the numeral is always built by taking the **largest symbol that still fits**, as many times as it fits, then moving to the next smaller one. That is a greedy rule, and with this symbol table it always gives the standard answer.

A lookup table driving a loop is the arrays and hashing habit: put the rules in data instead of in if statements.""",
        trace="""Example 1: num = 2026.

| symbol (value) | divmod(num, value) | appended | num left |
| --- | --- | --- | --- |
| M (1000) | (2, 26) | "MM" | 26 |
| CM (900) down to XL (40) | count 0 each | "" | 26 |
| X (10) | (2, 6) | "XX" | 6 |
| IX (9) | (0, 6) | "" | 6 |
| V (5) | (1, 1) | "V" | 1 |
| IV (4) | (0, 1) | "" | 1 |
| I (1) | (1, 0) | "I" | 0 |

Joined: "MMXXVI".""",
        chunks=[
            dict(code='''class Solution:
    def to_roman(self, num: int) -> str:
        table = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
                 (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]''',
                 explain="""- All 13 symbols as (value, text) pairs, from largest to smallest. The order matters: greedy only works if we try big symbols first.
- Including 900, 400, 90, 40, 9 and 4 is what makes subtractive forms like CM come out naturally."""),
            dict(code='''        parts = []
        for value, symbol in table:
            count, num = divmod(num, value)''',
                 explain="""- `parts` collects pieces of the answer.
- `divmod(a, b)` returns `(a // b, a % b)`: how many times b fits in a, and what is left. So `count` is how many copies of this symbol we need, and `num` becomes the remainder."""),
            dict(code='''            parts.append(symbol * count)
        return "".join(parts)''',
                 explain="""- `"X" * 2` is `"XX"`, and `"CM" * 0` is `""`, so this adds the right number of copies (possibly none).
- Joining a list once at the end is the efficient way to build a string in Python."""),
        ],
    ),
    "researcher-impact-score": dict(
        restate="""Each number is how many times one paper was cited. Find the biggest h where the researcher has at least h papers that each have at least h citations.

Tiny example: citations `[5, 5, 1]`. Two papers have at least 2 citations, but there are not three papers with at least 3. So the score is 2.""",
        brute="""Try every possible h from the largest down, and count qualifying papers each time:

```python
class Solution:
    def impact_score(self, citations: List[int]) -> int:
        n = len(citations)
        for h in range(n, -1, -1):  # largest possible score first
            papers = 0
            for c in citations:
                if c >= h:
                    papers += 1
            if papers >= h:
                return h
```

That is **O(n^2)**: up to n + 1 values of h, each counted over n papers. At n = 5000 that is 25 million checks, slow in Python but borderline. Sorting gets it to O(n log n).""",
        insight="""Sort the papers from most cited to least. Then the paper at position i (0-based) is the (i + 1)-th best. If it has at least i + 1 citations, so do all the papers before it, so i + 1 papers qualify for h = i + 1.

As i grows the needed count goes up while the citations go down, so the first failure ends the search. The words "at least h papers with at least h" hint at comparing a **count** with a **value**, which sorting lines up for you. (Counting buckets of citations capped at n, like the bucket idea in the top k problem, gives O(n).)""",
        trace="""Example 1: `[3, 0, 6, 1, 5]`, sorted descending `[6, 5, 3, 1, 0]`.

| i | c | need i + 1 | c >= i + 1? | h |
| --- | --- | --- | --- | --- |
| 0 | 6 | 1 | yes | 1 |
| 1 | 5 | 2 | yes | 2 |
| 2 | 3 | 3 | yes | 3 |
| 3 | 1 | 4 | no, stop | 3 |

Return 3.""",
        chunks=[
            dict(code='''class Solution:
    def impact_score(self, citations: List[int]) -> int:
        ranked = sorted(citations, reverse=True)
        h = 0''',
                 explain="""- `sorted(..., reverse=True)` returns a new list from largest to smallest without changing the input.
- `h` starts at 0: with no qualifying papers the score is 0."""),
            dict(code='''        for i, c in enumerate(ranked):
            if c >= i + 1:
                h = i + 1''',
                 explain="""- `enumerate` gives the position i and the citation count c.
- Position i holds the (i + 1)-th most cited paper. If it has at least i + 1 citations, the top i + 1 papers all do, so h = i + 1 works."""),
            dict(code='''            else:
                break
        return h''',
                 explain="""- Once a paper falls short, every later paper has the same or fewer citations while the requirement keeps growing, so no larger h can work. Stop early.
- Return the last h that worked."""),
        ],
    ),
    "zigzag-rows": dict(
        restate="""Write the message going down a set number of lines, then diagonally back up, then down again, like a zigzag. Then read the lines one after another, top line first.

Tiny example: "ABCD" on 2 lines puts A, C on line 0 and B, D on line 1, so the answer is "ACBD".""",
        brute="""Build the real 2-D picture: a grid with `rows` lines and enough columns, fill each character at its zigzag position with spaces elsewhere, then read it line by line skipping spaces. It works, but the grid has about `rows * len(s)` cells, up to 10^6 here, mostly empty, and the column math is fiddly.

The good news: the efficient version is also O(n), it just skips the picture.

In code:

```python
class Solution:
    def zigzag(self, s: str, rows: int) -> str:
        if rows == 1:
            return s
        grid = [[" "] * len(s) for _ in range(rows)]
        r, c = 0, 0
        going_down = True
        for ch in s:
            grid[r][c] = ch
            if r == rows - 1:
                going_down = False
            elif r == 0:
                going_down = True
            if going_down:
                r += 1
            else:  # diagonal: up one row, right one column
                r -= 1
                c += 1
        out = ""
        for row in grid:
            for ch in row:
                if ch != " ":
                    out += ch
        return out
```""",
        insight="""Reading line by line only needs to know **which line each character lands on**, not its column. As you walk the string, the line number goes 0, 1, 2, ..., rows - 1, then back down to 0, and repeats. Keep one list per line, append each character to its line, and flip direction at the top and bottom.

This is grouping by a key, the lesson's **group_by_key** idea, where the key is the line number. Watch the special case of a single line, where there is no bouncing.""",
        trace="""Example 1: "PAYDAYLOANS", rows = 3.

| char | line | step after |
| --- | --- | --- |
| P | 0 | +1 |
| A | 1 | +1 |
| Y | 2 | -1 (bottom) |
| D | 1 | -1 |
| A | 0 | +1 (top) |
| Y | 1 | +1 |
| L | 2 | -1 |
| O | 1 | -1 |
| A | 0 | +1 |
| N | 1 | +1 |
| S | 2 | -1 |

Lines: 0 = "PAA", 1 = "ADYON", 2 = "YLS". Answer "PAAADYONYLS".""",
        chunks=[
            dict(code='''class Solution:
    def zigzag(self, s: str, rows: int) -> str:
        if rows == 1 or rows >= len(s):
            return s''',
                 explain="""- With one line, the zigzag is just the string. With at least as many lines as characters, each character gets its own line going down and we never bounce, so the reading order is unchanged.
- Without this check, rows == 1 would make the bounce logic flip every step and break."""),
            dict(code='''        lines = [[] for _ in range(rows)]
        row, step = 0, 1''',
                 explain="""- One separate list per line to collect characters.
- `row` is the current line; `step` is +1 when moving down and -1 when moving up. We start at the top moving down."""),
            dict(code='''        for ch in s:
            lines[row].append(ch)''',
                 explain="""- Put each character on the line we are currently on."""),
            dict(code='''            if row == 0:
                step = 1
            elif row == rows - 1:
                step = -1
            row += step''',
                 explain="""- At the top line, head down. At the bottom line, head up. In between, keep the current direction.
- Then move one line in that direction."""),
            dict(code='''        return "".join("".join(line) for line in lines)''',
                 explain="""- The inner join turns each line's list of characters into a string; the outer join puts the lines one after another, top first."""),
        ],
    ),
    "flip-word-order": dict(
        restate="""Take a sentence that may have extra spaces at the start, at the end, or between words. Give back the words in the opposite order with exactly one space between them and no spaces at the ends.

Tiny example: `"  hi  there "` becomes `"there hi"`.""",
        brute="""Scan the string character by character, building each word, and insert each finished word at the front of a result list:

```python
class Solution:
    def reverse_words(self, s: str) -> str:
        result = []
        word = ""
        for ch in s + " ":  # the extra space makes sure the last word is saved
            if ch != " ":
                word += ch
            elif word:
                result.insert(0, word)  # O(w): shifts every word already there
                word = ""
        return " ".join(result)
```

`insert(0, ...)` shifts the whole list each time, so with w words this is **O(w^2)**, and building the output with `+=` on strings can also be quadratic. At 10^4 characters it would still run, but it is clumsy. The clean version is O(n).""",
        insight="""The task is really three small jobs: **pull out the words** (ignoring any number of spaces), **reverse their order**, and **join with single spaces**. Python's `str.split()` with no argument does the first job exactly: it splits on runs of whitespace and drops empty pieces.

The lesson's habit applies to strings too: build the result as a list and `" ".join(...)` it once, which is O(n), instead of adding strings in a loop.""",
        trace="""Example 1: `"the market is open"`.

1. `s.split()` gives `["the", "market", "is", "open"]`.
2. `words.reverse()` changes it to `["open", "is", "market", "the"]`.
3. `" ".join(words)` gives `"open is market the"`.""",
        chunks=[
            dict(code='''class Solution:
    def reverse_words(self, s: str) -> str:
        words = s.split()''',
                 explain="""- `split()` with **no argument** splits on any run of whitespace and ignores leading and trailing spaces, so `"  a  b "` becomes `["a", "b"]`.
- By contrast, `s.split(" ")` would give empty strings for every extra space, which would turn into extra spaces in the answer."""),
            dict(code='''        words.reverse()''',
                 explain="""- Reverses the list in place in O(n). (`words[::-1]` would also work and makes a reversed copy.)"""),
            dict(code='''        return " ".join(words)''',
                 explain="""- Puts exactly one space between neighboring words and none at the ends."""),
        ],
    ),
    "smallest-absent-positive": dict(
        restate="""Find the smallest positive whole number (1, 2, 3, ...) that is **not** in the list. The list can have negatives, zeros, repeats and huge numbers. You must use O(n) time and only O(1) extra memory.

Tiny example: `[2, 1, 7]` contains 1 and 2 but not 3, so the answer is 3.""",
        brute="""Put everything in a set and count up from 1:

```python
class Solution:
    def smallest_missing(self, tickets: List[int]) -> int:
        s = set(tickets)
        x = 1
        while x in s:
            x += 1
        return x
```

This is O(n) time, which is great, but the set uses **O(n) extra space**, which the problem forbids. Sorting then scanning uses less space but costs O(n log n) time. Neither meets both limits.""",
        insight="""With n numbers, the answer is always between 1 and n + 1 (at best the list holds exactly 1..n). So only values 1..n matter, and there are exactly n slots in the list to hold them.

Use **the list itself as the hash table**: value v belongs at index v - 1. Swap each value toward its home slot until every slot holds either its own number or junk. Then the first slot i that doesn't hold i + 1 tells you i + 1 is missing. This is the lesson's tip for O(1) space when values are in 1..n. Each swap puts one value in its final place, so there are at most n swaps in total.""",
        trace="""Example 1: `[3, 4, -1, 1]`, n = 4.

| i | what happens | list after |
| --- | --- | --- |
| 0 | 3 belongs at index 2 (holds -1): swap | [-1, 4, 3, 1] |
| 0 | -1 is out of range: stop | [-1, 4, 3, 1] |
| 1 | 4 belongs at index 3 (holds 1): swap | [-1, 1, 3, 4] |
| 1 | 1 belongs at index 0 (holds -1): swap | [1, -1, 3, 4] |
| 1 | -1 out of range: stop | [1, -1, 3, 4] |
| 2 | 3 is already home | same |
| 3 | 4 is already home | same |

Scan: index 0 holds 1 (good), index 1 holds -1, not 2. Return 2.""",
        chunks=[
            dict(code='''class Solution:
    def smallest_missing(self, tickets: List[int]) -> int:
        n = len(tickets)''',
                 explain="""- `n` is the number of slots. The answer is somewhere in 1..n + 1, so only values 1..n need a home."""),
            dict(code='''        for i in range(n):
            while 1 <= tickets[i] <= n and tickets[tickets[i] - 1] != tickets[i]:''',
                 explain="""- For each slot, keep sending its value home until the value there can't move.
- `1 <= tickets[i] <= n`: only values 1..n have a home (index v - 1). Negatives, zeros and big numbers stay put as junk.
- `tickets[tickets[i] - 1] != tickets[i]`: the home slot doesn't already hold this value. This also stops an endless loop when there are duplicates (two 1s would otherwise swap forever)."""),
            dict(code='''                j = tickets[i] - 1
                tickets[i], tickets[j] = tickets[j], tickets[i]''',
                 explain="""- `j` is the home index of the value at i. Computing it first matters: if you wrote the index expression directly inside the swap, Python would update `tickets[i]` first and then compute the second index from the new value, sending things to the wrong place.
- After the swap, a new value sits at i, so the while loop checks it too."""),
            dict(code='''        for i in range(n):
            if tickets[i] != i + 1:
                return i + 1
        return n + 1''',
                 explain="""- Now every value 1..n that exists is at its home. The first slot not holding its own number (i + 1) means that number is missing.
- If all slots are correct, the list is exactly 1..n, so the answer is n + 1."""),
        ],
    ),
    "justify-paragraph": dict(
        restate="""Lay out words into lines of an exact width, like a newspaper column. Fit as many words per line as possible. Stretch each line (except the last) by adding spaces between words, giving any leftover spaces to the gaps on the left. A line with one word, and the last line, are left aligned and padded with spaces on the right.

Tiny example: words `["a", "b", "c"]`, width 3. "a b" fits on line 1 and is already 3 wide; "c" goes on the last line as "c  ".""",
        brute="""There is no faster trick to find here: any correct solution must look at every character once, which is O(total characters). The "brute force" risk is a messy solution: placing spaces one at a time in a loop until the line is full (round robin) works but is harder to reason about than a formula.

So this problem is about **careful simulation**: splitting the work into clean steps and handling the special cases.

In code:

```python
class Solution:
    def justify(self, words: List[str], width: int) -> List[str]:
        # 1. Split the words into lines
        lines, cur = [], []
        for w in words:
            if cur and len(" ".join(cur + [w])) > width:
                lines.append(cur)
                cur = []
            cur.append(w)

        # 2. Full lines: hand out spaces one at a time, left to right, until the line is full
        out = []
        for line in lines:
            if len(line) == 1:
                out.append(line[0] + " " * (width - len(line[0])))
                continue
            letters = sum(len(w) for w in line)
            gaps = [1] * (len(line) - 1)
            i = 0
            while letters + sum(gaps) < width:
                gaps[i % len(gaps)] += 1
                i += 1
            text = line[0]
            for gap, w in zip(gaps, line[1:]):
                text += " " * gap + w
            out.append(text)

        # 3. The last line is left aligned
        last = " ".join(cur)
        out.append(last + " " * (width - len(last)))
        return out
```""",
        insight="""Split the problem into two jobs:

1. **Which words go on each line?** Greedy: a new word fits if `letters so far + one space per gap + the new word <= width`. With the new word added, the number of gaps equals the number of words already on the line.
2. **How do I spread the spaces?** For a line with `g` gaps and `s` spaces to place, `divmod(s, g)` gives `each` spaces per gap and `extra` gaps that get one more. The leftmost `extra` gaps get the bonus.

Then the special cases are the last line and one-word lines (left aligned with `ljust`). The hint is the word **"exactly"** in the width rule, which tells you the space arithmetic must be precise.""",
        trace="""Example 1: `["data", "is", "the", "new", "oil", "today"]`, width 12.

| word | line before | letters | fits? (letters + gaps + len(word) <= 12) | action |
| --- | --- | --- | --- | --- |
| data | [] | 0 | line empty, always fits | line = [data], letters 4 |
| is | [data] | 4 | 4 + 1 + 2 = 7 yes | letters 6 |
| the | [data, is] | 6 | 6 + 2 + 3 = 11 yes | letters 9 |
| new | [data, is, the] | 9 | 9 + 3 + 3 = 15 no | spread: 3 spaces over 2 gaps, divmod(3, 2) = (1, 1): "data  is the" |
| oil | [new] | 3 | 3 + 1 + 3 = 7 yes | letters 6 |
| today | [new, oil] | 6 | 6 + 2 + 5 = 13 no | spread: 6 spaces, 1 gap: "new      oil" |

The loop ends with [today] on the last line: `"today".ljust(12)` gives `"today       "`.""",
        chunks=[
            dict(code='''class Solution:
    def justify(self, words: List[str], width: int) -> List[str]:
        lines = []
        line, letters = [], 0''',
                 explain="""- `lines` holds the finished text lines.
- `line` is the list of words on the line being built, and `letters` is how many letters those words use (spaces not included)."""),
            dict(code='''        for w in words:
            if line and letters + len(line) + len(w) > width:
                lines.append(self.spread(line, letters, width))
                line, letters = [], 0''',
                 explain="""- If the line already has words, adding `w` would need one space per gap. With `len(line)` words already there, adding one more makes `len(line)` gaps.
- If letters + those spaces + the new word is too wide, the current line is full: justify it with `spread` and save it, then start an empty line.
- `if line and ...` makes sure a word always goes on an empty line (every word fits within width by the constraints)."""),
            dict(code='''            line.append(w)
            letters += len(w)
        lines.append(" ".join(line).ljust(width))
        return lines''',
                 explain="""- Put the word on the current line and count its letters.
- After the loop, the remaining words form the last line. It is left aligned: single spaces, then `ljust(width)` pads with spaces on the right up to the width."""),
            dict(code='''
    def spread(self, line, letters, width):
        gaps = len(line) - 1
        if gaps == 0:
            return line[0].ljust(width)''',
                 explain="""- A helper method that justifies one full line.
- A line of k words has k - 1 gaps.
- With one word there are no gaps to stretch, so it is left aligned. This check also prevents dividing by zero below."""),
            dict(code='''        each, extra = divmod(width - letters, gaps)
        parts = []
        for i, w in enumerate(line[:-1]):
            parts.append(w + " " * (each + (1 if i < extra else 0)))
        parts.append(line[-1])
        return "".join(parts)''',
                 explain="""- `width - letters` is the number of spaces to hand out. `divmod` splits them: every gap gets `each`, and the first `extra` gaps get one more, so the left gaps are never smaller than the right ones.
- Loop over every word except the last (`line[:-1]`), adding the word followed by its gap.
- The last word has no gap after it, so it is added on its own. Join everything into one string of exactly `width` characters."""),
        ],
    ),
})

GUIDED.update({
    "anagram-buckets": [
        dict(kind="mcq", q="Two words go in the same group when one is a rearrangement of the other. What do all words in one group have in common?",
             options=["Their first letter", "Their length only", "The count of each letter", "Their alphabetical position in the list"],
             answer=2, explain="A rearrangement keeps exactly the same letters with the same counts. Same length is necessary but not enough (\"ab\" vs \"cd\")."),
        dict(kind="mcq", q="Comparing each word with every group is O(n^2). What turns \"find my group\" into an O(1) step?",
             options=["Sorting the list of words", "A dict from an order-free signature to the list of words", "A set of all words", "Two pointers"],
             answer=1, explain="Compute a signature that is the same for all rearrangements and use it as a dict key: the group_by_key template."),
        dict(kind="mcq", q="You count letters into a list `key = [0] * 26`. Why can't you write `groups[key].append(w)`?",
             options=["Lists are too slow", "Lists are mutable, so they are not hashable and can't be dict keys", "The list has the wrong length", "defaultdict only accepts strings"],
             answer=1, explain="Dict keys must be hashable. Convert with `tuple(key)`."),
        dict(kind="fill", q="Fill in the letter index and the dict key.",
             code="for ch in w:\n    key[ord(ch) - ord(___)] += 1\ngroups[___(key)].append(w)",
             blanks=["\"a\"|'a'", "tuple"], explain="`ord(ch) - ord('a')` maps a..z to 0..25, and `tuple(key)` makes the counts usable as a key."),
    ],
    "most-common-k": [
        dict(kind="mcq", q="What is the first thing you need before you can pick the most common IDs?",
             options=["Sort the trades", "A count of how many times each ID appears", "The largest ID", "A set of IDs"],
             answer=1, explain="\"Most often\" is about frequency, so count first with a Counter (one O(n) pass)."),
        dict(kind="mcq", q="Every count is a whole number between 1 and n. How can you order IDs by count in O(n) without sorting?",
             options=["Binary search on the counts", "Make bucket c hold the IDs seen exactly c times, then read buckets from high to low", "Use a set of counts", "Reverse the list"],
             answer=1, explain="Counts are small integers in a known range, so they can be list indexes. That is bucket sort."),
        dict(kind="mcq", q="Which line correctly makes n + 1 separate empty buckets?",
             options=["`[[]] * (n + 1)`", "`[[] for _ in range(n + 1)]`", "`list(n + 1)`", "`[] * (n + 1)`"],
             answer=1, explain="`[[]] * (n + 1)` repeats one shared list, so appending to one bucket appends to all. The comprehension builds a new list each time."),
        dict(kind="fill", q="Fill in the bucket fill and the downward walk.",
             code="for ticker, c in counts.items():\n    buckets[___].append(ticker)\nfor c in range(len(buckets) - 1, 0, ___):",
             blanks=["c", "-1"], explain="An ID goes in the bucket for its count; the walk steps down by 1 from the highest count."),
    ],
    "product-without-self": [
        dict(kind="mcq", q="Why not multiply everything and divide by `nums[i]`?",
             options=["Division is O(n)", "The problem forbids division, and a 0 in the list would make it divide by zero", "It gives the wrong sign", "It uses too much memory"],
             answer=1, explain="Division is banned here, and zeros break it anyway. We need a way that only multiplies."),
        dict(kind="mcq", q="The product of everything except index i can be written as:",
             options=["(product left of i) * (product right of i)", "(product of all) - nums[i]", "nums[i] squared", "(product left of i) + (product right of i)"],
             answer=0, explain="Everything except i is exactly the part before i and the part after i. These are prefix and suffix products."),
        dict(kind="mcq", q="In the left-to-right pass, why do we write `out[i] = left` **before** `left *= nums[i]`?",
             options=["It doesn't matter", "So out[i] holds the product strictly left of i, without nums[i]", "To avoid an IndexError", "So the right pass is skipped"],
             answer=1, explain="out[i] must skip nums[i], so it has to be saved before nums[i] is multiplied in."),
        dict(kind="fill", q="Fill in the right-to-left pass.",
             code="right = 1\nfor i in range(n - 1, -1, -1):\n    out[i] ___ right\n    right *= ___",
             blanks=["*=", "nums[i]"], explain="Multiply the suffix product into out[i], then include nums[i] in the suffix for the next index to the left."),
    ],
    "sudoku-board-check": [
        dict(kind="mcq", q="For each row, column and box, what question are we really asking?",
             options=["Is it full?", "Have I seen this digit before in this unit?", "Do the digits add to 45?", "Is it sorted?"],
             answer=1, explain="A repeat check, the seen_before pattern. Each of the 27 units gets its own set."),
        dict(kind="mcq", q="Cell (4, 7) is in which 3 by 3 box, numbering boxes 0 to 8 left to right, top to bottom?",
             options=["Box 2", "Box 5", "Box 4", "Box 7"],
             answer=1, explain="4 // 3 = 1 (middle band), 7 // 3 = 2 (right stack), so box 1 * 3 + 2 = 5."),
        dict(kind="mcq", q="A cell holds \".\". What should the loop do?",
             options=["Return False", "Add \".\" to the sets", "Skip it", "Stop the loop"],
             answer=2, explain="Empty cells can never conflict. Adding \".\" to the sets would wrongly flag the second empty cell as a repeat."),
        dict(kind="fill", q="Fill in the box index and the conflict check.",
             code="b = (r // 3) * 3 + c ___ 3\nif d in rows[r] or d in cols[c] or d in ___[b]:\n    return False",
             blanks=["//", "boxes"], explain="Whole-number division picks the column stack, and the box set is indexed by b."),
    ],
    "longest-run-of-integers": [
        dict(kind="mcq", q="The problem asks for O(n) on unsorted input. Which tool lets you ask \"is x + 1 present?\" in O(1)?",
             options=["A sorted copy", "A set of the values", "A stack", "Binary search"],
             answer=1, explain="A set gives O(1) average membership. Sorting would already cost O(n log n)."),
        dict(kind="mcq", q="If you count a streak upward from every value, `[1, 2, 3, ..., n]` costs O(n^2). How do you avoid recounting?",
             options=["Only start counting at x when x - 1 is not in the set", "Only count even numbers", "Stop after 10 steps", "Remove x from the list after counting"],
             answer=0, explain="x - 1 missing means x is the first value of its streak. Middle values are skipped, so each value is walked over once in total."),
        dict(kind="fill", q="Fill in the start check and the extend loop.",
             code="for x in present:\n    if x - 1 ___ present:\n        continue\n    length = 1\n    while x + ___ in present:\n        length += 1",
             blanks=["in", "length"], explain="Skip x if its predecessor exists. Otherwise extend while the next number, x + length, is present."),
    ],
    "pack-unpack-strings": [
        dict(kind="mcq", q="Why does `\",\".join(strs)` with `split(\",\")` fail?",
             options=["It's too slow", "A string that contains a comma gets split into pieces, and [] vs [\"\"] look the same", "join can't handle empty strings", "split returns a tuple"],
             answer=1, explain="Strings can contain any character, so no separator is safe on its own."),
        dict(kind="mcq", q="What extra information lets the decoder know exactly where each string ends, no matter its contents?",
             options=["The string's first letter", "The string's length, written before it", "A checksum at the end", "The number of strings"],
             answer=1, explain="If the decoder knows the length, it counts characters instead of searching for a separator."),
        dict(kind="mcq", q="In `\"3#a#b\"`, why is the first '#' after the start safe to treat as the end of the length?",
             options=["Because '#' never appears in strings", "Because the length header contains only digits, so the first '#' must end it", "Because we read from the right", "It isn't safe"],
             answer=1, explain="The header is all digits; the string's own '#' characters come after it and are taken by count."),
        dict(kind="fill", q="Fill in the decode steps.",
             code="j = packed.index(\"#\", i)\nsize = ___(packed[i:j])\nout.append(packed[j + 1:j + 1 + size])\ni = j + 1 + ___",
             blanks=["int", "size"], explain="Convert the digits to a number, take exactly that many characters, then jump past them."),
    ],
    "shift-right-in-place": [
        dict(kind="mcq", q="nums has length 5 and k = 12. Rotating by 12 is the same as rotating by:",
             options=["12", "7", "2", "0"],
             answer=2, explain="Every 5 rotations bring the list back to where it started, so only 12 % 5 = 2 matters."),
        dict(kind="mcq", q="Reversing the whole of `[1, 2, 3, 4, 5]` gives `[5, 4, 3, 2, 1]`. For k = 2, what is true now?",
             options=["The list is already rotated", "The last 2 values are at the front but in reverse order", "The list is sorted", "Nothing useful happened"],
             answer=1, explain="4 and 5 are in front, backwards; 1, 2, 3 are at the back, backwards. Reversing each part fixes the order."),
        dict(kind="mcq", q="Why write `nums[:] = ...` instead of `nums = ...` if you use slicing?",
             options=["It is faster", "`nums = ...` only rebinds the local name; the caller's list doesn't change", "Slices can't be assigned", "No difference"],
             answer=1, explain="In-place means changing the list object the caller passed in. Slice assignment does that."),
        dict(kind="fill", q="Fill in the reduction and the three reversals.",
             code="k ___ n\nflip(0, n - 1)\nflip(0, k - 1)\nflip(___, n - 1)",
             blanks=["%=", "k"], explain="Reduce k first, then reverse all, the first k values, and the rest starting at index k."),
    ],
    "count-sum-k-subarrays": [
        dict(kind="mcq", q="Why doesn't a sliding window (grow right, shrink left when the sum is too big) work here?",
             options=["The list is too long", "Values can be negative, so growing the window can make the sum smaller", "k can be 0", "Windows only work on strings"],
             answer=1, explain="A sliding window relies on sums only growing as you add elements. Negatives break that."),
        dict(kind="mcq", q="With `prefix[j]` = sum of the first j values, the sum of the run from index i to j - 1 is:",
             options=["prefix[j] + prefix[i]", "prefix[j] - prefix[i]", "prefix[j] * prefix[i]", "prefix[i] - prefix[j]"],
             answer=1, explain="Subtracting the total before i from the total through j - 1 leaves exactly the run."),
        dict(kind="mcq", q="At the current day the running total is 10 and k = 3. Which earlier prefix sums mark a run ending today that sums to 3?",
             options=["3", "13", "7", "10"],
             answer=2, explain="running - earlier = k means earlier = running - k = 7. Count how many times 7 has appeared."),
        dict(kind="fill", q="Fill in the seed and the count line.",
             code="seen = {0: ___}\nfor x in changes:\n    running += x\n    total += seen.get(running ___ k, 0)\n    seen[running] = seen.get(running, 0) + 1",
             blanks=["1", "-"], explain="The empty prefix 0 appears once before we start, and we look up running - k."),
    ],
    "number-to-roman": [
        dict(kind="mcq", q="How do you handle forms like 900 = CM and 4 = IV most simply?",
             options=["Special if statements for each digit", "Treat CM, CD, XC, XL, IX, IV as symbols in the table", "Build the numeral backwards", "They can't be handled greedily"],
             answer=1, explain="With 13 symbols including the subtractive pairs, a simple greedy loop produces them naturally."),
        dict(kind="mcq", q="In what order must the table be listed for the greedy loop to work?",
             options=["Alphabetical", "Largest value to smallest", "Smallest to largest", "Any order"],
             answer=1, explain="Greedy takes the biggest symbol that fits first. Starting small would write 4 as IIII."),
        dict(kind="fill", q="Fill in the split and the repeat.",
             code="for value, symbol in table:\n    count, num = ___(num, value)\n    parts.append(symbol ___ count)",
             blanks=["divmod", "*"], explain="`divmod` gives how many copies and the remainder; string times count repeats the symbol."),
    ],
    "researcher-impact-score": [
        dict(kind="mcq", q="What is the largest the score can ever be?",
             options=["The largest citation count", "The number of papers", "The sum of citations", "10"],
             answer=1, explain="h needs at least h papers, so h can't exceed the number of papers."),
        dict(kind="mcq", q="After sorting from most to least cited, the paper at position i (0-based) has c citations. When does h = i + 1 work?",
             options=["When c > i", "When c >= i + 1", "When c == i", "When c <= i + 1"],
             answer=1, explain="It is the (i + 1)-th best paper; if it has at least i + 1 citations, so do all papers before it."),
        dict(kind="fill", q="Fill in the sort and the test.",
             code="ranked = sorted(citations, reverse=___)\nfor i, c in enumerate(ranked):\n    if c >= ___:\n        h = i + 1\n    else:\n        break",
             blanks=["True", "i + 1|i+1"], explain="Sort descending, then check that the (i + 1)-th paper has at least i + 1 citations."),
    ],
    "zigzag-rows": [
        dict(kind="mcq", q="To produce the answer, what do you actually need to know about each character?",
             options=["Its exact column in the drawing", "Which line it lands on", "Its ASCII code", "How many times it appears"],
             answer=1, explain="Reading line by line only depends on the line number, so skip the 2-D grid."),
        dict(kind="mcq", q="With 4 lines, the line numbers for the characters go:",
             options=["0, 1, 2, 3, 0, 1, 2, 3, ...", "0, 1, 2, 3, 2, 1, 0, 1, ...", "0, 1, 2, 3, 3, 2, 1, 0, ...", "0, 2, 4, 6, ..."],
             answer=1, explain="Down to the bottom line, then back up without repeating the bottom or top line."),
        dict(kind="mcq", q="What should happen when rows == 1?",
             options=["Return an empty string", "Return s unchanged", "Raise an error", "Reverse s"],
             answer=1, explain="One line holds everything in order. It also avoids bounce logic that would break with one line."),
        dict(kind="fill", q="Fill in the bounce.",
             code="if row == 0:\n    step = 1\nelif row == rows - ___:\n    step = -1\nrow ___ step",
             blanks=["1", "+="], explain="Turn around at the bottom line (rows - 1), then move one line in the current direction."),
    ],
    "flip-word-order": [
        dict(kind="mcq", q="What does `\"  a  b \".split()` (no argument) return?",
             options=["['', '', 'a', '', 'b', '']", "['a', 'b']", "['  a  b ']", "['a', ' ', 'b']"],
             answer=1, explain="With no argument, split treats any run of whitespace as one break and drops empty pieces."),
        dict(kind="mcq", q="Why build the answer with `\" \".join(words)` instead of `result += word + \" \"` in a loop?",
             options=["join is O(n) overall, while repeated += can copy the string each time, and you'd need to strip the trailing space", "join sorts the words", "+= is not allowed on strings", "They are identical"],
             answer=0, explain="join builds the string once and puts spaces only between words."),
        dict(kind="fill", q="Complete the solution.",
             code="words = s.___()\nwords.___()\nreturn \" \".join(words)",
             blanks=["split", "reverse"], explain="Split on whitespace, reverse the list in place, then join with a single space."),
    ],
    "smallest-absent-positive": [
        dict(kind="mcq", q="The list has n numbers. The answer must be in which range?",
             options=["1 to n + 1", "0 to n", "1 to the largest value", "Any positive number"],
             answer=0, explain="At best the list is exactly 1..n, giving n + 1. Otherwise some number in 1..n is missing."),
        dict(kind="mcq", q="A set solves it in O(n) time. Why isn't that allowed?",
             options=["Sets are O(n log n)", "The set uses O(n) extra space; the problem demands O(1)", "Sets can't hold negatives", "It gives wrong answers on duplicates"],
             answer=1, explain="We need to reuse the input list itself as the lookup table."),
        dict(kind="mcq", q="Using the list as its own table, where should value v (1 <= v <= n) be placed?",
             options=["At index v", "At index v - 1", "At index n - v", "At the end"],
             answer=1, explain="Value 1 goes at index 0, value 2 at index 1, and so on. Then slot i should hold i + 1."),
        dict(kind="fill", q="Fill in the swap condition and the target index.",
             code="while 1 <= tickets[i] <= n and tickets[tickets[i] - 1] ___ tickets[i]:\n    j = tickets[i] - ___\n    tickets[i], tickets[j] = tickets[j], tickets[i]",
             blanks=["!=", "1"], explain="Swap only while the home slot doesn't already hold this value (this also stops loops on duplicates)."),
    ],
    "justify-paragraph": [
        dict(kind="mcq", q="The current line has 3 words using 9 letters. Can a 3-letter word join it at width 12?",
             options=["Yes, 9 + 3 = 12", "No, it would need 3 gaps of at least one space: 9 + 3 + 3 = 15 > 12", "Yes, spaces don't count", "Only if it is the last line"],
             answer=1, explain="Adding a 4th word makes 3 gaps, each needing at least one space."),
        dict(kind="mcq", q="A line needs 7 spaces spread over 3 gaps. How are they split?",
             options=["2, 2, 3", "3, 2, 2", "7, 0, 0", "2, 3, 2"],
             answer=1, explain="divmod(7, 3) = (2, 1): each gap gets 2, and the 1 leftover goes to the leftmost gap."),
        dict(kind="mcq", q="Which lines are left aligned instead of fully justified?",
             options=["Only the first line", "The last line and any line with a single word", "Lines with even word counts", "None"],
             answer=1, explain="The last line uses single spaces, and a single-word line has no gaps to stretch."),
        dict(kind="fill", q="Fill in the space split and the bonus rule.",
             code="each, extra = ___(width - letters, gaps)\nfor i, w in enumerate(line[:-1]):\n    parts.append(w + \" \" * (each + (1 if i ___ extra else 0)))",
             blanks=["divmod", "<"], explain="The first `extra` gaps (indexes 0 to extra - 1) get one more space."),
    ],
})

for _p in PROBLEMS:
    _p["learn"] = LEARN[_p["id"]]
    if _p["id"] in GUIDED:
        _p["guided"] = GUIDED[_p["id"]]
