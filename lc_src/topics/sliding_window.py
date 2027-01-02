"""Patterns: Sliding Window."""
from lc_helpers import frame, array, hashmap, text, queue, ints, word

# ---------- Visualizer traces ----------

FIXED_CODE = """def best_window_sum(nums, k):
    window = sum(nums[:k])          # sum of the first window
    best = window
    for right in range(k, len(nums)):
        window += nums[right]       # new value enters on the right
        window -= nums[right - k]   # oldest value leaves on the left
        best = max(best, window)
    return best"""


def trace_fixed_window():
    nums, k = [4, 2, 7, 1, 8, 3, 2], 3
    window = sum(nums[:k])
    best = window
    frames = [frame(f"Window size k = {k}. Add up the first {k} values once: 4 + 2 + 7 = {window}. That is our best so far.",
                    array(nums, "nums", {"L": 0, "R": k - 1}, window=[0, k - 1]), text(best, "best"),
                    line=2, vars={"L": 0, "R": k - 1, "window": window, "best": best})]
    for right in range(k, len(nums)):
        left_out = right - k
        frames.append(frame(f"Slide one step. {nums[right]} enters on the right, {nums[left_out]} leaves on the left. "
                            f"No need to re-add the middle values.",
                            array(nums, "nums", {"L": left_out + 1, "R": right}, window=[left_out + 1, right],
                                  highlight=[right], done=[left_out]), text(best, "best"),
                            line=5, vars={"L": left_out + 1, "R": right, "window": window, "best": best}))
        window += nums[right] - nums[left_out]
        old = best
        best = max(best, window)
        msg = f"New window sum = {window}. " + (f"Better than {old}, so best = {best}." if best > old else f"Not better than {best}.")
        frames.append(frame(msg, array(nums, "nums", {"L": left_out + 1, "R": right}, window=[left_out + 1, right]),
                            text(best, "best"), line=7, vars={"L": left_out + 1, "R": right, "window": window, "best": best}))
    frames.append(frame(f"The window reached the end. Each slide cost O(1), so the whole scan is O(n). Answer: {best}.",
                        array(nums, "nums"), text(best, "best"), line=8, vars={"L": "-", "R": "-", "window": window, "best": best}))
    return frames


VAR_CODE = """def longest_no_repeat(s):
    counts = {}                     # letter -> how many times it is in the window
    left = best = 0
    for right, ch in enumerate(s):
        counts[ch] = counts.get(ch, 0) + 1      # grow: take s[right]
        while counts[ch] > 1:                   # window broke the rule
            counts[s[left]] -= 1                # shrink: drop s[left]
            left += 1
        best = max(best, right - left + 1)      # window is valid again
    return best"""


def trace_variable_window():
    s = list("dataset")
    counts = {}
    left = best = 0
    frames = [frame("Find the longest stretch with no repeated letter. The window starts empty; `counts` tracks letters inside it.",
                    array(s, "s"), hashmap(counts, "counts"), text(best, "best"), line=3,
                    vars={"L": 0, "R": "-", "best": 0})]
    for right, ch in enumerate(s):
        counts[ch] = counts.get(ch, 0) + 1
        frames.append(frame(f"Grow: R = {right} brings in '{ch}'. counts['{ch}'] is now {counts[ch]}.",
                            array(s, "s", {"L": left, "R": right}, window=[left, right], highlight=[right]),
                            hashmap(dict(counts), "counts", highlight=[ch]), text(best, "best"), line=5,
                            vars={"L": left, "R": right, "best": best}))
        while counts[ch] > 1:
            gone = s[left]
            counts[gone] -= 1
            left += 1
            frames.append(frame(f"'{ch}' appears twice, so the window is broken. Shrink: drop '{gone}' from the left, L moves to {left}.",
                                array(s, "s", {"L": left, "R": right}, window=[left, right], done=list(range(left))),
                                hashmap(dict(counts), "counts", highlight=[gone]), text(best, "best"), line=7,
                                vars={"L": left, "R": right, "best": best}))
        old = best
        best = max(best, right - left + 1)
        frames.append(frame(f"Valid window s[{left}..{right}] has length {right - left + 1}. " +
                            (f"New best = {best}." if best > old else f"Best stays {best}."),
                            array(s, "s", {"L": left, "R": right}, window=[left, right], done=list(range(left))),
                            hashmap(dict(counts), "counts"), text(best, "best"), line=9,
                            vars={"L": left, "R": right, "best": best}))
    frames.append(frame(f"R reached the end. Each index entered once and left at most once, so O(n). Answer: {best}.",
                        array(s, "s"), hashmap(dict(counts), "counts"), text(best, "best"), line=10,
                        vars={"L": left, "R": len(s) - 1, "best": best}))
    return frames


LESSON = dict(
    title="Sliding Window",
    summary="Keep a contiguous stretch (a window) of an array or string and slide it forward, updating a running summary as values enter and leave, instead of recomputing every subarray from scratch.",
    signals=[
        "The problem asks about a **contiguous** subarray or substring (a stretch with no gaps).",
        "Words like **longest**, **shortest**, **at most k**, **at least**, **without repeating** describe that stretch.",
        "There is a fixed size: \"every block of k days\", \"each window of length k\".",
        "Brute force would try every start and every end: two nested loops plus work inside.",
        "You can update the answer cheaply when one item enters or leaves (a sum, a count, a set of letters).",
    ],
    idea="""A **subarray** (or substring) is a stretch of neighbors with no gaps. There are about n^2/2 of them, so checking each one is slow.

A **window** is one stretch, described by two indexes `left` and `right` (both inclusive). Instead of building each window from nothing, you **slide**: add the value that enters on the right and remove the value that leaves on the left. If that update is O(1), the whole scan is O(n).

There are two flavors:

- **Fixed size:** the window is always exactly `k` long. Every step, one value enters and one leaves.
- **Variable size:** `right` moves forward every step to **grow** the window. When the window breaks the rule (a repeated letter, a sum that got too big), move `left` forward to **shrink** it until the rule holds again. Then record the answer.

Why variable windows are O(n) even with a `while` loop inside the `for`: `left` only ever moves forward, so across the whole run it moves at most n times. Together `left` and `right` make at most 2n moves.

The window needs a running summary so checking the rule is cheap: a running `sum`, or a dict of **counts** (how many times each value is inside the window).""",
    template="""# Fixed size window of length k
def fixed_window(nums, k):
    window = sum(nums[:k])            # summary of the first window
    best = window
    for right in range(k, len(nums)): # right is the index entering
        window += nums[right]         # add the new value
        window -= nums[right - k]     # remove the value that fell off
        best = max(best, window)      # use the window
    return best


# Variable size window (longest valid stretch)
def variable_window(s):
    counts = {}                       # summary of what is inside the window
    left = 0                          # left edge, only moves forward
    best = 0
    for right in range(len(s)):       # grow: take s[right] every step
        counts[s[right]] = counts.get(s[right], 0) + 1
        while window_is_broken(counts):   # shrink until the rule holds again
            counts[s[left]] -= 1
            left += 1
        best = max(best, right - left + 1)  # window s[left..right] is valid
    return best""",
    example=dict(
        title="Longest stretch without a repeated letter",
        problem="In `\"dataset\"`, find the length of the longest substring with no repeated letter.",
        walkthrough="""1. R = 0 takes 'd', R = 1 takes 'a', R = 2 takes 't'. Window \"dat\" is valid, best = 3.
2. R = 3 takes 'a'. Now 'a' appears twice. Shrink: drop 'd' (L = 1), still two 'a's, drop 'a' (L = 2). Window \"ta\", length 2.
3. R = 4 takes 's': \"tas\", length 3. R = 5 takes 'e': \"tase\", length 4, best = 4.
4. R = 6 takes 't'. Two 't's. Shrink: drop 't' (L = 3). Window \"aset\", length 4. Best stays 4.

Answer 4. Every letter entered once and left at most once.""",
        visual=1,
    ),
    visuals=[
        dict(title="Fixed window: best sum of 3 in a row", code=FIXED_CODE, trace=trace_fixed_window, given=dict(k=3)),
        dict(title="Variable window: grow, break, shrink", code=VAR_CODE, trace=trace_variable_window),
    ],
    complexity="""- **Time O(n):** `right` moves n times. `left` also only moves forward, at most n times in total, even though it moves inside a `while`. So the total work is about 2n steps.
- **Space:** O(1) for a running sum. O(k) or O(size of the alphabet) when you keep a dict of counts.
- The brute force (every start, every end) is O(n^2) or worse.""",
    interview="""Say it like this:

1. "The answer is a contiguous stretch, so I'll use a sliding window instead of checking all O(n^2) subarrays."
2. "I grow the window with `right`. When it breaks the rule I shrink from `left` until it's valid again, then update the best."
3. "Each index enters and leaves the window at most once, so it's O(n) time, and the counts dict is O(k) space."

Then state exactly what rule makes the window valid. That one sentence is most of the problem.""",
    mistakes=[
        "Window length off by one: the window `left..right` inclusive has length `right - left + 1`.",
        "Updating the answer before the window is valid again (record after the shrink loop, not before).",
        "Using `if` instead of `while` for shrinking, so the window is still broken after one step.",
        "Forgetting to remove the leaving value from the summary (sum or counts) when `left` moves.",
        "Using a sliding window when values can be negative and you need a sum: shrinking no longer makes the sum smaller, so the logic breaks. Use prefix sums instead.",
        "Leaving keys with count 0 in a dict and then using `len(counts)` as the number of distinct values. Delete the key when its count hits 0.",
    ],
    quiz=[
        dict(q="A problem asks for the longest **subsequence** (items can be skipped). Is a sliding window a good fit?",
             options=["Yes, always", "No, sliding windows are for contiguous stretches with no gaps", "Only if the input is sorted", "Only for strings"],
             answer=1, explain="A window is always a contiguous block. Skipping items breaks that, so subsequence problems usually need DP or two pointers instead."),
        dict(q="In a variable window, the window just became invalid. What do you do?",
             options=["Move `right` back", "Reset `left = right`", "Move `left` forward (shrink) until the window is valid again", "Start over from index 0"],
             answer=2, explain="Shrinking from the left removes items one at a time until the rule holds. Resetting can skip valid windows."),
        dict(q="Why is a variable window O(n) even though there is a `while` loop inside the `for` loop?",
             options=["Python optimizes it", "`left` only moves forward, so in total it moves at most n times", "The while loop runs once at most", "It is actually O(n^2)"],
             answer=1, explain="Count total moves, not loop nesting. `right` moves n times and `left` moves at most n times overall."),
        dict(q="The window is `nums[left..right]`, both ends included. What is its length?",
             options=["`right - left`", "`right - left + 1`", "`right + left`", "`right - left - 1`"],
             answer=1, explain="From index 2 to index 4 there are 3 items: 4 - 2 + 1."),
    ],
    order=["sw-best-sell-day", "sw-best-k-average", "sw-longest-unique-run", "sw-shortest-sum-reach", "sw-two-kind-basket",
           "sw-replace-k-longest", "sw-shuffle-inside", "sw-smallest-cover", "sw-window-peaks", "sw-word-chain-starts"],
)


# ---------- Random test helpers ----------

def _cover_case(r):
    text_ = word(r, r.randint(0, 16), "abcd")
    need = word(r, r.randint(1, 4), "abcd")
    return [text_, need]


def _chain_case(r):
    size = r.randint(1, 2)
    alphabet = "ab"
    words = [word(r, size, alphabet) for _ in range(r.randint(1, 3))]
    pieces = words[:]
    r.shuffle(pieces)
    s = word(r, r.randint(0, 4), alphabet) + "".join(pieces) + word(r, r.randint(0, 4), alphabet)
    if r.random() < 0.3:
        s = word(r, r.randint(0, 14), alphabet)
    return [s, words]


def _shortest_case(r):
    loads = ints(r, r.randint(1, 15), 1, 9)
    return [r.randint(1, sum(loads) + 5), loads]


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="sw-best-sell-day",
        title="Best Single Buy and Sell of a Stock",
        difficulty="Easy",
        tags=["Sliding Window", "Array", "Greedy"],
        statement="""`prices[i]` is a stock's price on day `i`. You may buy one share on one day and sell it on a **later** day.

Return the largest profit you can make. If no trade makes money, return `0` (you simply don't trade).""",
        fn="max_profit",
        params=[("prices", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[8, 3, 6, 2, 7, 4]], explain="Buy at 2 (day 3), sell at 7 (day 4): profit 5."),
            dict(args=[[9, 7, 4, 1]], explain="Prices only fall, so the best is not to trade: 0."),
        ],
        constraints=["1 <= len(prices) <= 10^5", "0 <= prices[i] <= 10^4"],
        hints=[
            "Brute force tries every buy day with every later sell day. What do you really need to know when you sell on day `i`?",
            "If you sell on day `i`, the best buy day is the cheapest price seen **before** it.",
            "Scan once. Keep `lowest` (cheapest price so far) and `best` (best profit so far). Each day, try selling today, then update `lowest`.",
        ],
        solution="""class Solution:
    def max_profit(self, prices: List[int]) -> int:
        lowest = prices[0]
        best = 0
        for price in prices[1:]:
            best = max(best, price - lowest)
            lowest = min(lowest, price)
        return best
""",
        walkthrough=[
            ["lowest = prices[0]", "The cheapest buy price seen so far. On day 0 it's the only price."],
            ["best = 0", "Not trading gives 0, so the answer is never below 0."],
            ["for price in prices[1:]:", "Each later day is a possible sell day. (Think of the window as [day of lowest .. today].)"],
            ["best = max(best, price - lowest)", "Selling today after buying at the cheapest earlier day gives the most profit for today."],
            ["lowest = min(lowest, price)", "Update after checking the sale, so we never buy and sell on the same day. A new low moves the left end of the window here."],
            ["return best", "The best of all sell days."],
        ],
        approach="The window's left end is the cheapest day so far and the right end is today. When a new lower price appears, jump the left end to it. One pass.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[5]], note="one day: no trade possible"),
            dict(args=[[1, 2]], note="two days, rising"),
            dict(args=[[2, 1]], note="two days, falling"),
            dict(args=[[3, 3, 3]], note="flat prices"),
            dict(args=[[1, 2, 3, 4, 5]], note="always rising: buy first, sell last"),
            dict(args=[[7, 1, 5, 0, 3]], note="the overall lowest comes after the best trade"),
            dict(args=[[2, 9, 1, 5]], note="the best trade happens before a new low"),
            dict(args=[[0, 10000]], note="largest possible profit"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 25), 0, 50)],
        brute="""class Solution:
    def max_profit(self, prices):
        best = 0
        for i in range(len(prices)):
            for j in range(i + 1, len(prices)):
                best = max(best, prices[j] - prices[i])
        return best
""",
        guided=[
            dict(kind="mcq", q="You plan to sell on day `i`. Which buy day is best?",
                 options=["Day 0", "Day i - 1", "The cheapest day before day i", "The most expensive day before day i"],
                 answer=2, explain="Profit is sell price minus buy price, so for a fixed sell day you want the smallest earlier price."),
            dict(kind="mcq", q="So what do you need to remember while scanning left to right?",
                 options=["Every earlier price", "Only the lowest price so far (and the best profit so far)", "The average price", "Nothing"],
                 answer=1, explain="One number, `lowest`, answers the question for every sell day. That turns O(n^2) into O(n)."),
            dict(kind="fill", q="Fill in the two updates inside the loop.",
                 code="best = max(best, price - ___)\nlowest = ___(lowest, price)",
                 blanks=["lowest", "min"], explain="Try selling today against the cheapest earlier day, then let today become the new cheapest if it is."),
        ],
        mistake_hints={"wrong": "Update `lowest` AFTER computing today's profit, and start `best` at 0 so falling prices give 0, not a negative number.",
                       "TLE": "Two nested loops is O(n^2). Keep the lowest price so far instead."},
    ),
    dict(
        id="sw-best-k-average",
        title="Best Average Over k Straight Games",
        difficulty="Easy",
        tags=["Sliding Window", "Array"],
        statement="""`scores` holds a player's points in each game, in order. Look at every run of exactly `k` **consecutive** games and compute its average.

Return the highest such average. Answers within `10^-5` of the correct value are accepted.""",
        fn="best_average",
        params=[("scores", "List[int]"), ("k", "int")],
        ret="float",
        compare="float",
        examples=[
            dict(args=[[4, 2, 7, 1, 8, 3], 3], explain="The runs sum to 13, 10, 16, 12. The best is 7 + 1 + 8 = 16, so 16 / 3 = 5.33333."),
            dict(args=[[-2, 5], 1], explain="With k = 1 the best single game is 5."),
        ],
        constraints=["1 <= k <= len(scores) <= 10^5", "-10^4 <= scores[i] <= 10^4"],
        hints=[
            "Comparing averages of the same length is the same as comparing sums. Divide by k once at the end.",
            "Recomputing each sum from scratch is O(n * k). What changes when the run moves one game forward?",
            "One score enters on the right and one leaves on the left. Add one, subtract one.",
        ],
        solution="""class Solution:
    def best_average(self, scores: List[int], k: int) -> float:
        window = sum(scores[:k])
        best = window
        for right in range(k, len(scores)):
            window += scores[right] - scores[right - k]
            best = max(best, window)
        return best / k
""",
        walkthrough=[
            ["window = sum(scores[:k])", "Sum of the first run, games 0 to k - 1. This is the only time we add k values."],
            ["best = window", "The first run is the best so far."],
            ["for right in range(k, len(scores)):", "`right` is the game entering the window. The game leaving is `right - k`."],
            ["window += scores[right] - scores[right - k]", "Slide: add the new game, drop the oldest. O(1) per step."],
            ["best = max(best, window)", "Keep the largest sum. Same length, so largest sum means largest average."],
            ["return best / k", "Divide once at the end. `/` in Python 3 always gives a float."],
        ],
        approach="Fixed-size window. Keep a running sum of the last k scores: add the entering score and subtract the leaving one. Track the largest sum and divide by k at the end.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[7], 1], note="single game"),
            dict(args=[[1, 2, 3], 3], note="k equals the whole list"),
            dict(args=[[-5, -1, -3], 2], note="all negative"),
            dict(args=[[0, 0, 0, 0], 2], note="all zeros"),
            dict(args=[[1, 1, 1, 9], 1], note="k = 1 picks the max"),
            dict(args=[[10, -10, 10, -10, 10], 2], note="alternating values"),
            dict(args=[[1, 2, 3, 4, 5, 6], 4], note="best run at the very end"),
            dict(args=[[10000, 10000, -10000], 2], note="largest values"),
        ],
        gen=lambda r: (lambda a: [a, r.randint(1, len(a))])(ints(r, r.randint(1, 25), -50, 50)),
        brute="""class Solution:
    def best_average(self, scores, k):
        return max(sum(scores[i:i + k]) / k for i in range(len(scores) - k + 1))
""",
        guided=[
            dict(kind="mcq", q="The run moves one game forward. What changes in its sum?",
                 options=["Everything, recompute it", "One score is added and one score is removed", "Only the first score changes", "Nothing"],
                 answer=1, explain="The k - 1 games in the middle stay. Only the entering and leaving games change the sum."),
            dict(kind="mcq", q="When `right` is the index entering the window, which index is leaving?",
                 options=["`right - 1`", "`right - k`", "`right - k + 1`", "`k`"],
                 answer=1, explain="The window after the step is `right - k + 1 .. right`, so the one that fell off is `right - k`."),
            dict(kind="fill", q="Fill in the slide.",
                 code="window += scores[right] - scores[___]",
                 blanks=["right - k|right-k"], explain="Add the new score, subtract the one that is k places behind it."),
        ],
        mistake_hints={"wrong": "Check which index leaves the window: it is `right - k`. And return `best / k`, the average, not the sum.",
                       "TLE": "Calling sum() on every slice is O(n * k). Keep a running sum instead."},
    ),
    dict(
        id="sw-longest-unique-run",
        title="Longest Stretch of Unique Characters",
        difficulty="Medium",
        tags=["Sliding Window", "Hash Map", "String"],
        statement="""Given a string `s`, return the length of the longest **substring** (a contiguous stretch of characters) in which no character appears more than once.""",
        fn="longest_unique",
        params=[("s", "str")],
        ret="int",
        examples=[
            dict(args=["dataset"], explain="\"aset\" (or \"tase\") has 4 different characters. Any 5-long stretch repeats a letter."),
            dict(args=["zzzz"], explain="Only single characters are repeat-free: 1."),
            dict(args=["k8 k8"], explain="\"k8 \" and \"8 k\" both have length 3. Spaces and digits count as characters."),
        ],
        constraints=["0 <= len(s) <= 5 * 10^4", "`s` has letters, digits, spaces and symbols."],
        hints=[
            "Brute force checks every substring. Instead, grow one window and repair it when it breaks.",
            "Keep a dict of counts for the characters inside the window `s[left..right]`.",
            "After adding `s[right]`, if its count is above 1, move `left` forward (removing characters) until it's back to 1. Then the window is valid.",
        ],
        solution="""class Solution:
    def longest_unique(self, s: str) -> int:
        counts = {}
        left = 0
        best = 0
        for right, ch in enumerate(s):
            counts[ch] = counts.get(ch, 0) + 1
            while counts[ch] > 1:
                counts[s[left]] -= 1
                left += 1
            best = max(best, right - left + 1)
        return best
""",
        walkthrough=[
            ["counts = {}", "How many times each character appears inside the current window."],
            ["left = 0", "Left edge of the window. It only moves forward."],
            ["best = 0", "Longest valid window seen. Stays 0 for an empty string."],
            ["for right, ch in enumerate(s):", "Grow the window by one character each step. `enumerate` gives the index and the character."],
            ["counts[ch] = counts.get(ch, 0) + 1", "Add the new character. `.get(ch, 0)` returns 0 if it isn't in the dict yet."],
            ["while counts[ch] > 1:", "Only the new character can be duplicated (the window was valid before), so check just that one."],
            ["counts[s[left]] -= 1; left += 1", "Shrink: drop the leftmost character. Repeat until the earlier copy of `ch` is gone."],
            ["best = max(best, right - left + 1)", "Now the window is valid. Its length is `right - left + 1`."],
            ["return best", "The longest valid window over all right ends."],
        ],
        approach="Variable window with a dict of counts. Grow on the right; if the new character is now duplicated, shrink from the left until it isn't. Record the length after each repair.",
        complexity=["O(n)", "O(k) where k is the number of distinct characters"],
        tests=[
            dict(args=[""], note="empty string"),
            dict(args=["a"], note="single character"),
            dict(args=["ab"], note="two different characters"),
            dict(args=["abcdef"], note="no repeats at all"),
            dict(args=["abba"], note="repeat forces left to jump past several characters"),
            dict(args=["tmmzuxt"], note="earlier repeat is already outside the window"),
            dict(args=["  "], note="spaces count as characters"),
            dict(args=["abcabcbb"], note="repeating pattern"),
            dict(args=["aab"], note="best window starts after the first character"),
        ],
        gen=lambda r: [word(r, r.randint(0, 25), "abcde ")],
        brute="""class Solution:
    def longest_unique(self, s):
        best = 0
        for i in range(len(s)):
            for j in range(i, len(s)):
                if len(set(s[i:j + 1])) == j - i + 1:
                    best = max(best, j - i + 1)
        return best
""",
        guided=[
            dict(kind="mcq", q="You add `s[right]` and now it appears twice in the window. What should the window do?",
                 options=["Grow more", "Shrink from the left until it appears once", "Restart at `right + 1`", "Return the answer"],
                 answer=1, explain="Remove characters from the left, one by one, until the older copy is gone. Restarting would skip valid windows like \"bca\" in \"abca\"."),
            dict(kind="mcq", q="When should you update `best`?",
                 options=["Before the shrink loop", "After the shrink loop, when the window is valid", "Only at the end", "Inside the shrink loop"],
                 answer=1, explain="Only a valid window counts. After the shrink loop there are no repeats."),
            dict(kind="fill", q="Fill in the shrink loop.",
                 code="while counts[ch] > ___:\n    counts[s[___]] -= 1\n    left += 1",
                 blanks=["1", "left"], explain="Keep dropping the leftmost character until the new one appears only once."),
        ],
        mistake_hints={"wrong": "Window length is `right - left + 1`. Update best after the shrink loop.",
                       "TLE": "Building a set for each substring is O(n^2) or worse. Grow and shrink one window instead.",
                       "KeyError": "Use counts.get(ch, 0) + 1 when adding a character that may not be in the dict yet."},
    ),
    dict(
        id="sw-shortest-sum-reach",
        title="Fewest Consecutive Trucks to Reach the Load",
        difficulty="Medium",
        tags=["Sliding Window", "Array", "Prefix Sum"],
        statement="""Trucks arrive in a fixed order and `loads[i]` is how many tons truck `i` carries (always positive). You need at least `target` tons from a run of **consecutive** trucks.

Return the length of the shortest such run. If even all trucks together carry less than `target`, return `0`.""",
        fn="shortest_reach",
        params=[("target", "int"), ("loads", "List[int]")],
        ret="int",
        examples=[
            dict(args=[9, [2, 4, 1, 5, 3, 2]], explain="1 + 5 + 3 = 9 uses 3 trucks, and so does 4 + 1 + 5 = 10. No 2 trucks in a row reach 9."),
            dict(args=[5, [1, 5, 2]], explain="Truck 1 alone carries 5: length 1."),
            dict(args=[20, [3, 3, 3]], explain="All together carry 9 < 20, so 0."),
        ],
        constraints=["1 <= target <= 10^9", "1 <= len(loads) <= 10^5", "1 <= loads[i] <= 10^4"],
        hints=[
            "All loads are positive. What happens to a run's sum when you add a truck? When you remove one?",
            "Grow the window on the right. As soon as the sum reaches the target, the window is a candidate.",
            "While the sum is still at least the target, record the length and shrink from the left, looking for something shorter.",
        ],
        solution="""class Solution:
    def shortest_reach(self, target: int, loads: List[int]) -> int:
        left = 0
        total = 0
        best = float("inf")
        for right, load in enumerate(loads):
            total += load
            while total >= target:
                best = min(best, right - left + 1)
                total -= loads[left]
                left += 1
        return 0 if best == float("inf") else best
""",
        walkthrough=[
            ["left = 0; total = 0", "The window `loads[left..right]` and its sum."],
            ["best = float(\"inf\")", "Start with infinity so any real length is smaller. If it stays infinity, nothing worked."],
            ["for right, load in enumerate(loads):", "Grow: add the next truck each step."],
            ["total += load", "Update the running sum."],
            ["while total >= target:", "This time the window is **good** when the sum is big enough, and we shrink to find the shortest good one. Because loads are positive, shrinking always lowers the sum."],
            ["best = min(best, right - left + 1)", "Record the current good window before shrinking."],
            ["total -= loads[left]; left += 1", "Drop the leftmost truck and check again."],
            ["return 0 if best == float(\"inf\") else best", "No window ever reached the target means 0."],
        ],
        approach="Variable window for the shortest valid stretch: grow until the sum reaches the target, then shrink as long as it stays valid, recording the length each time. Works because every load is positive.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[1, [1]], note="single truck, exactly the target"),
            dict(args=[2, [1]], note="single truck, not enough"),
            dict(args=[3, [1, 1, 1]], note="needs every truck"),
            dict(args=[4, [1, 1, 1]], note="all together still short"),
            dict(args=[7, [7, 7, 7]], note="every truck alone is enough"),
            dict(args=[11, [1, 2, 3, 4, 5]], note="best window at the end"),
            dict(args=[15, [5, 1, 3, 5, 10, 7, 4, 9, 2, 8]], note="shortest window in the middle"),
            dict(args=[100, [1, 99, 1, 1, 100]], note="single big truck beats a pair"),
        ],
        gen=_shortest_case,
        brute="""class Solution:
    def shortest_reach(self, target, loads):
        best = 0
        for i in range(len(loads)):
            s = 0
            for j in range(i, len(loads)):
                s += loads[j]
                if s >= target:
                    if best == 0 or j - i + 1 < best:
                        best = j - i + 1
                    break
        return best
""",
        mistake_hints={"wrong": "Record the length INSIDE the shrink loop (before removing the left truck), and return 0 when nothing reached the target.",
                       "TLE": "Trying every start and end is O(n^2). Grow on the right and shrink on the left."},
    ),
    dict(
        id="sw-two-kind-basket",
        title="Longest Walk With Two Kinds of Fruit",
        difficulty="Medium",
        tags=["Sliding Window", "Hash Map", "Array"],
        statement="""You walk along a row of fruit trees. `trees[i]` is the kind of fruit on tree `i`. You carry two baskets, and each basket can hold only **one kind** of fruit (as many as you like of it).

Starting at any tree, you pick one fruit from each tree as you move right, and you must stop as soon as a tree has a third kind. Return the largest number of fruits you can pick, which is the length of the longest stretch of trees with **at most 2 distinct** kinds.""",
        fn="two_kinds",
        params=[("trees", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[3, 1, 3, 2, 2, 3, 2]], explain="Trees 2 to 6 hold kinds 3, 2, 2, 3, 2: only two kinds, 5 fruits."),
            dict(args=[[5, 5, 5]], explain="One kind fits in one basket: 3."),
        ],
        constraints=["1 <= len(trees) <= 10^5", "0 <= trees[i] < len(trees)"],
        hints=[
            "Rephrase: longest contiguous stretch with at most 2 different values.",
            "Keep a dict of counts for the kinds in the window. `len(counts)` is the number of kinds, as long as you delete keys whose count drops to 0.",
            "When a third kind enters, shrink from the left until one kind disappears completely.",
        ],
        solution="""class Solution:
    def two_kinds(self, trees: List[int]) -> int:
        counts = {}
        left = 0
        best = 0
        for right, kind in enumerate(trees):
            counts[kind] = counts.get(kind, 0) + 1
            while len(counts) > 2:
                old = trees[left]
                counts[old] -= 1
                if counts[old] == 0:
                    del counts[old]
                left += 1
            best = max(best, right - left + 1)
        return best
""",
        walkthrough=[
            ["counts = {}", "Kind of fruit -> how many trees of that kind are inside the window."],
            ["for right, kind in enumerate(trees):", "Grow the window by one tree."],
            ["counts[kind] = counts.get(kind, 0) + 1", "Add the new tree's fruit."],
            ["while len(counts) > 2:", "Three kinds means the window broke the rule."],
            ["old = trees[left]; counts[old] -= 1", "Drop the leftmost tree."],
            ["if counts[old] == 0: del counts[old]", "Important: delete the key when none of that kind is left, otherwise `len(counts)` would still count it."],
            ["left += 1", "The window starts one tree later."],
            ["best = max(best, right - left + 1)", "The window has at most 2 kinds now. Record its length."],
            ["return best", "Longest valid stretch."],
        ],
        approach="Variable window: longest stretch with at most 2 distinct values. A counts dict holds the kinds in the window; shrink while it has more than 2 keys.",
        complexity=["O(n)", "O(1) (at most 3 keys in the dict)"],
        tests=[
            dict(args=[[0]], note="single tree"),
            dict(args=[[0, 1]], note="two kinds"),
            dict(args=[[0, 1, 2]], note="three kinds, three trees"),
            dict(args=[[2, 2, 2, 2]], note="all the same kind"),
            dict(args=[[0, 1, 0, 1, 0, 1]], note="alternating two kinds: take everything"),
            dict(args=[[0, 1, 2, 3, 4]], note="all different"),
            dict(args=[[1, 0, 1, 4, 1, 4, 1, 2, 3]], note="best stretch in the middle"),
            dict(args=[[0, 0, 1, 1, 2, 2, 2, 2]], note="best stretch at the end"),
        ],
        gen=lambda r: [[r.randint(0, 3) for _ in range(r.randint(1, 25))]],
        brute="""class Solution:
    def two_kinds(self, trees):
        best = 0
        for i in range(len(trees)):
            for j in range(i, len(trees)):
                if len(set(trees[i:j + 1])) <= 2:
                    best = max(best, j - i + 1)
        return best
""",
        mistake_hints={"wrong": "When a count drops to 0, delete that key. Otherwise len(counts) overcounts the kinds in the window.",
                       "TLE": "Use a dict of counts and shrink from the left; don't build a set for every stretch."},
    ),
    dict(
        id="sw-replace-k-longest",
        title="Longest Same-Letter Run With k Edits",
        difficulty="Medium",
        tags=["Sliding Window", "Hash Map", "String"],
        statement="""`s` is a string of uppercase letters. You may change **at most** `k` characters, each to any uppercase letter.

Return the length of the longest substring that can be made of one repeated letter after your changes.""",
        fn="longest_after_edits",
        params=[("s", "str"), ("k", "int")],
        ret="int",
        examples=[
            dict(args=["ABBAB", 1], explain="Change the A at index 3 to B: \"BBBB\" from index 1 to 4. Length 4."),
            dict(args=["XYZ", 0], explain="No changes allowed, every letter differs: 1."),
            dict(args=["AABCA", 2], explain="Change B and C in \"AABCA\" to A: all 5 letters."),
        ],
        constraints=["1 <= len(s) <= 10^5", "`s` has only uppercase English letters.", "0 <= k <= len(s)"],
        hints=[
            "For one window, how many changes does it need? Keep the most common letter and change everything else.",
            "Changes needed = window length - count of the most common letter in the window. The window is valid if that is at most k.",
            "Grow on the right, keep counts, and track `top`, the highest count seen. Shrink by one from the left when the window needs more than k changes.",
            "You never need to decrease `top`: a smaller `top` can't produce a longer answer, so a stale value is harmless.",
        ],
        solution="""class Solution:
    def longest_after_edits(self, s: str, k: int) -> int:
        counts = {}
        left = 0
        top = 0
        best = 0
        for right, ch in enumerate(s):
            counts[ch] = counts.get(ch, 0) + 1
            top = max(top, counts[ch])
            while (right - left + 1) - top > k:
                counts[s[left]] -= 1
                left += 1
            best = max(best, right - left + 1)
        return best
""",
        walkthrough=[
            ["counts = {}", "Letter -> how many times it appears in the window."],
            ["top = 0", "The highest count of any single letter we have seen in a window. These letters stay; all others get changed."],
            ["for right, ch in enumerate(s):", "Grow the window by one letter."],
            ["counts[ch] = counts.get(ch, 0) + 1", "Count the new letter."],
            ["top = max(top, counts[ch])", "Only the new letter's count went up, so it's the only one that can raise `top`."],
            ["while (right - left + 1) - top > k:", "Window length minus the letters we keep = letters we must change. More than k means invalid."],
            ["counts[s[left]] -= 1; left += 1", "Shrink from the left. We don't lower `top` here: an answer only grows when a letter beats the old `top`, so an outdated `top` never gives a wrong longer answer."],
            ["best = max(best, right - left + 1)", "Record the valid window's length."],
            ["return best", "Longest window that needs at most k changes."],
        ],
        approach="Variable window. A window is fixable when length - (count of its most common letter) <= k. Grow on the right, shrink on the left when it needs too many changes, and record lengths.",
        complexity=["O(n)", "O(26) = O(1)"],
        tests=[
            dict(args=["A", 0], note="single letter, no changes"),
            dict(args=["A", 1], note="more changes than needed"),
            dict(args=["AB", 0], note="two different letters, no changes"),
            dict(args=["AAAA", 2], note="all the same letter"),
            dict(args=["ABCD", 4], note="k equals the length: change everything"),
            dict(args=["ABAB", 2], note="alternating letters"),
            dict(args=["AABABBA", 1], note="best window in the middle"),
            dict(args=["BAAAB", 0], note="no changes, longest existing run"),
            dict(args=["ABCDEFGHIJ", 3], note="all distinct letters"),
        ],
        gen=lambda r: (lambda w: [w, r.randint(0, len(w))])(word(r, r.randint(1, 20), "ABC")),
        brute="""class Solution:
    def longest_after_edits(self, s, k):
        best = 0
        for i in range(len(s)):
            for j in range(i, len(s)):
                piece = s[i:j + 1]
                need = len(piece) - max(piece.count(c) for c in set(piece))
                if need <= k:
                    best = max(best, len(piece))
        return best
""",
        mistake_hints={"wrong": "Changes needed = window length - count of the most common letter. Compare that with k, and use the window length `right - left + 1`.",
                       "TLE": "Don't recount every letter of every window. Keep counts as letters enter and leave."},
    ),
    dict(
        id="sw-shuffle-inside",
        title="Is a Shuffled Code Hidden in the Text?",
        difficulty="Medium",
        tags=["Sliding Window", "Hash Map", "String"],
        statement="""Return `True` if some **contiguous** piece of `text` uses exactly the same letters as `code`, with the same counts, in any order (a rearrangement of `code`). Otherwise return `False`.""",
        fn="contains_shuffle",
        params=[("code", "str"), ("text", "str")],
        ret="bool",
        examples=[
            dict(args=["tea", "breakeat"], explain="\"eat\" at index 5 is a rearrangement of \"tea\"."),
            dict(args=["aab", "abcab"], explain="Every 3-letter piece has only one 'a' (or a 'c'), so False."),
        ],
        constraints=["1 <= len(code), len(text) <= 10^4", "Both have only lowercase English letters."],
        hints=[
            "A rearrangement of `code` has exactly `len(code)` letters. So which window size do you need?",
            "Fixed window of size `len(code)`. Two strings are rearrangements of each other when their letter counts are equal.",
            "Keep counts for the window and slide: add the entering letter, remove the leaving one, then compare with the counts of `code`.",
        ],
        solution="""class Solution:
    def contains_shuffle(self, code: str, text: str) -> bool:
        k = len(code)
        if k > len(text):
            return False
        need = [0] * 26
        window = [0] * 26
        for ch in code:
            need[ord(ch) - ord("a")] += 1
        for right, ch in enumerate(text):
            window[ord(ch) - ord("a")] += 1
            if right >= k:
                window[ord(text[right - k]) - ord("a")] -= 1
            if window == need:
                return True
        return False
""",
        walkthrough=[
            ["k = len(code)", "The window size. A rearrangement has the same length."],
            ["if k > len(text): return False", "`text` is too short to contain it."],
            ["need = [0] * 26; window = [0] * 26", "Letter counts as lists of 26 numbers (index 0 for 'a', 1 for 'b', ...). Comparing two such lists is O(26)."],
            ["for ch in code: need[ord(ch) - ord(\"a\")] += 1", "`ord` gives a character's number code, so `ord(ch) - ord('a')` maps 'a'..'z' to 0..25."],
            ["for right, ch in enumerate(text):", "Slide a window of size k across `text`."],
            ["window[ord(ch) - ord(\"a\")] += 1", "The letter at `right` enters."],
            ["if right >= k: window[ord(text[right - k]) - ord(\"a\")] -= 1", "Once the window is full, the letter k places back leaves, keeping the size exactly k."],
            ["if window == need: return True", "Same counts means the window is a rearrangement of `code`. (For the first k - 1 steps the window is too small, so it can't match.)"],
            ["return False", "No window matched."],
        ],
        approach="Fixed window of length len(code). Keep 26 letter counts for the window, update them in O(1) per slide, and compare with the counts of `code`.",
        complexity=["O(26 * n) = O(n)", "O(1)"],
        tests=[
            dict(args=["a", "a"], note="single letters that match"),
            dict(args=["a", "b"], note="single letters that differ"),
            dict(args=["abc", "ab"], note="text shorter than code"),
            dict(args=["abc", "cba"], note="whole text is the rearrangement"),
            dict(args=["ab", "eidboaoo"], note="letters present but not next to each other"),
            dict(args=["aa", "aba"], note="right letters, wrong counts"),
            dict(args=["xyz", "aaaaazyx"], note="match at the very end"),
            dict(args=["abc", "bcaxyz"], note="match at the very start"),
        ],
        gen=lambda r: [word(r, r.randint(1, 4), "abc"), word(r, r.randint(1, 15), "abc")],
        brute="""class Solution:
    def contains_shuffle(self, code, text):
        k = len(code)
        target = sorted(code)
        return any(sorted(text[i:i + k]) == target for i in range(len(text) - k + 1))
""",
        mistake_hints={"wrong": "The window must stay exactly len(code) long: when `right >= k`, remove text[right - k].",
                       "TLE": "Sorting every window is O(n * k log k). Keep counts and update them as you slide."},
    ),
    dict(
        id="sw-smallest-cover",
        title="Smallest Stretch That Contains Every Needed Letter",
        difficulty="Hard",
        tags=["Sliding Window", "Hash Map", "String"],
        statement="""Given strings `text` and `need`, find the shortest contiguous piece of `text` that contains every character of `need`, **including repeats** (if `need` has two 'a's, the piece needs at least two 'a's).

Return that piece. If several shortest pieces exist, return the one that starts first. If none exists, return the empty string `""`.""",
        fn="smallest_cover",
        params=[("text", "str"), ("need", "str")],
        ret="str",
        examples=[
            dict(args=["XAYBZCAB", "ABC"], explain="\"CAB\" at the end has an A, a B and a C and is only 3 long. Longer covering pieces like \"AYBZC\" also exist, but we want the shortest."),
            dict(args=["ab", "aa"], explain="`text` has only one 'a', so the answer is \"\"."),
        ],
        constraints=["1 <= len(text), len(need) <= 10^5", "Letters are upper or lowercase English letters (case matters)."],
        hints=[
            "Brute force checks every piece. Use a variable window: grow until it contains everything, then shrink to make it as short as possible.",
            "Keep `want`, the counts `need` asks for, and `have`, the counts inside the window.",
            "Track `missing`: how many characters of `need` (with repeats) are still not covered. It drops when a needed character enters while still short, and rises when one leaves and becomes short.",
            "While `missing == 0`, record the window if it's strictly shorter than the best, then remove `text[left]` and move `left`.",
        ],
        solution="""class Solution:
    def smallest_cover(self, text: str, need: str) -> str:
        want = Counter(need)
        have = {}
        missing = len(need)
        left = 0
        best_start, best_len = 0, float("inf")
        for right, ch in enumerate(text):
            have[ch] = have.get(ch, 0) + 1
            if have[ch] <= want[ch]:
                missing -= 1
            while missing == 0:
                if right - left + 1 < best_len:
                    best_start, best_len = left, right - left + 1
                out = text[left]
                have[out] -= 1
                if have[out] < want[out]:
                    missing += 1
                left += 1
        return "" if best_len == float("inf") else text[best_start:best_start + best_len]
""",
        walkthrough=[
            ["want = Counter(need)", "`Counter` counts each character: Counter('ABBC') is {'A': 1, 'B': 2, 'C': 1}. Asking for a missing key gives 0, not an error."],
            ["have = {}", "Counts inside the window."],
            ["missing = len(need)", "How many required characters (repeats included) the window still lacks. 0 means the window covers `need`."],
            ["best_start, best_len = 0, float(\"inf\")", "The best window found so far, stored as a start and a length."],
            ["for right, ch in enumerate(text):", "Grow the window."],
            ["have[ch] = have.get(ch, 0) + 1", "Add the entering character."],
            ["if have[ch] <= want[ch]: missing -= 1", "It filled a real gap only if we still needed more of it. Extra copies don't count."],
            ["while missing == 0:", "The window covers everything. Now shrink it as far as possible."],
            ["if right - left + 1 < best_len: ...", "Record it. Strictly shorter only, so for equal lengths the earliest one wins."],
            ["out = text[left]; have[out] -= 1", "Remove the leftmost character."],
            ["if have[out] < want[out]: missing += 1", "If that dropped us below what `need` asks for, the window is no longer covering and the loop ends."],
            ["left += 1", "Move the left edge."],
            ["return ... text[best_start:best_start + best_len]", "Slice out the best window, or \"\" if none ever covered."],
        ],
        approach="Variable window for the shortest valid stretch. A single `missing` counter tells in O(1) whether the window covers `need`. Grow until it covers, then shrink while it still covers, recording the shortest.",
        complexity=["O(len(text) + len(need))", "O(number of distinct characters)"],
        tests=[
            dict(args=["a", "a"], note="single matching character"),
            dict(args=["a", "b"], note="single character, no match"),
            dict(args=["a", "aa"], note="need is longer than text"),
            dict(args=["abc", "cba"], note="the whole text is the answer"),
            dict(args=["aAa", "A"], note="case matters"),
            dict(args=["bba", "ab"], note="answer at the end"),
            dict(args=["abab", "ab"], note="several shortest windows: return the first"),
            dict(args=["acbbaca", "aba"], note="needs a repeated letter"),
            dict(args=["cabwefgewcwaefgcf", "cae"], note="longer text with distractions"),
        ],
        gen=_cover_case,
        brute="""class Solution:
    def smallest_cover(self, text, need):
        from collections import Counter
        want = Counter(need)
        for length in range(1, len(text) + 1):
            for i in range(len(text) - length + 1):
                c = Counter(text[i:i + length])
                if all(c[x] >= n for x, n in want.items()):
                    return text[i:i + length]
        return ""
""",
        mistake_hints={"wrong": "Count repeats: 'aa' needs two a's. Decrease `missing` only when the entering character was still needed, and use strictly shorter (<) when recording so the first shortest window wins.",
                       "TLE": "Don't compare whole Counters for every window. Keep one `missing` counter so checking coverage is O(1)."},
    ),
    dict(
        id="sw-window-peaks",
        title="Peak Reading in Every Window",
        difficulty="Hard",
        tags=["Sliding Window", "Monotonic Queue", "Deque"],
        statement="""`readings` is a list of sensor values and `k` is a window size. Slide a window of exactly `k` consecutive readings from the left end to the right end, one step at a time.

Return a list with the **maximum** reading of each window position, in order. There are `len(readings) - k + 1` windows.""",
        fn="window_peaks",
        params=[("readings", "List[int]"), ("k", "int")],
        ret="List[int]",
        examples=[
            dict(args=[[2, 6, -1, 4, 3, 5, 0], 3], explain="Windows: [2,6,-1] -> 6, [6,-1,4] -> 6, [-1,4,3] -> 4, [4,3,5] -> 5, [3,5,0] -> 5."),
            dict(args=[[9, 8], 1], explain="With k = 1 each window is one value: [9, 8]."),
        ],
        constraints=["1 <= k <= len(readings) <= 10^5", "-10^4 <= readings[i] <= 10^4"],
        hints=[
            "Calling max() on every window is O(n * k). Which values in the window can never be the max again?",
            "If a newer value is bigger than an older one, the older one is useless: it leaves the window first and is smaller while it stays.",
            "Keep a deque (double-ended queue) of indexes whose values are decreasing from front to back. The front is the current max.",
            "For each new index: pop smaller values from the back, push it, drop the front if it fell out of the window, and once the window is full record the front's value.",
        ],
        solution="""class Solution:
    def window_peaks(self, readings: List[int], k: int) -> List[int]:
        dq = deque()
        result = []
        for i, x in enumerate(readings):
            while dq and readings[dq[-1]] <= x:
                dq.pop()
            dq.append(i)
            if dq[0] <= i - k:
                dq.popleft()
            if i >= k - 1:
                result.append(readings[dq[0]])
        return result
""",
        walkthrough=[
            ["dq = deque()", "A `deque` lets you add and remove at both ends in O(1). It stores indexes (not values) so we can tell when one has left the window."],
            ["result = []", "One max per window."],
            ["for i, x in enumerate(readings):", "`i` is the index entering the window."],
            ["while dq and readings[dq[-1]] <= x: dq.pop()", "Values at the back that are not bigger than `x` can never be a max again: `x` is newer and at least as big. Throw them out."],
            ["dq.append(i)", "Now the deque's values are strictly decreasing from front to back."],
            ["if dq[0] <= i - k: dq.popleft()", "The window is `i - k + 1 .. i`. If the front index is older than that, it has slid out."],
            ["if i >= k - 1:", "From index k - 1 on, the window is full."],
            ["result.append(readings[dq[0]])", "The front holds the largest value still in the window."],
            ["return result", "len(readings) - k + 1 maxima."],
        ],
        approach="Monotonic deque: keep indexes whose values decrease from front to back. New values knock out smaller ones from the back, old indexes leave from the front. The front is always the window max. Each index is pushed and popped at most once.",
        complexity=["O(n)", "O(k)"],
        tests=[
            dict(args=[[5], 1], note="single reading"),
            dict(args=[[1, 2, 3], 3], note="k equals the length: one window"),
            dict(args=[[3, 3, 3, 3], 2], note="all equal"),
            dict(args=[[1, 2, 3, 4, 5], 2], note="increasing: max is always the newest"),
            dict(args=[[5, 4, 3, 2, 1], 2], note="decreasing: max must leave from the front"),
            dict(args=[[-7, -8, 7, 5, 7, 1, 6, 0], 4], note="negatives and repeated maxima"),
            dict(args=[[1, -1], 1], note="k = 1 returns the list itself"),
            dict(args=[[4, 2, 12, 11, -5], 2], note="big value then smaller ones"),
        ],
        gen=lambda r: (lambda a: [a, r.randint(1, len(a))])(ints(r, r.randint(1, 25), -20, 20)),
        brute="""class Solution:
    def window_peaks(self, readings, k):
        return [max(readings[i:i + k]) for i in range(len(readings) - k + 1)]
""",
        mistake_hints={"wrong": "Store indexes in the deque, not values, so you can tell when the front left the window (index <= i - k).",
                       "TLE": "max() over each window is O(n * k). A monotonic deque does each step in O(1) on average.",
                       "IndexError": "Check that the deque is not empty before reading dq[-1] or dq[0]."},
    ),
    dict(
        id="sw-word-chain-starts",
        title="Where the Word Chain Begins",
        difficulty="Hard",
        tags=["Sliding Window", "Hash Map", "String"],
        statement="""You get a string `s` and a list `words`. All words have the **same length** and the list may contain repeats.

A **chain** is a substring of `s` made by joining every word in `words` exactly once (repeats used as many times as they appear), in any order, with nothing in between.

Return every index in `s` where a chain starts, in increasing order.""",
        fn="chain_starts",
        params=[("s", "str"), ("words", "List[str]")],
        ret="List[int]",
        examples=[
            dict(args=["catdogxdogcat", ["cat", "dog"]], explain="\"catdog\" starts at 0 and \"dogcat\" starts at 7."),
            dict(args=["aaaa", ["aa", "aa"]], explain="Only \"aaaa\" itself, starting at 0, uses both copies of \"aa\"."),
            dict(args=["redbluered", ["red", "red"]], explain="\"red\" never appears twice in a row, so []."),
        ],
        constraints=["1 <= len(s) <= 10^4", "1 <= len(words) <= 500", "1 <= len(words[i]) <= 30, all the same length", "Only lowercase English letters."],
        hints=[
            "A chain has a fixed total length: `len(words) * w` where `w` is the word length.",
            "For each start index, cut the next part of `s` into words of length `w` and compare their counts with `Counter(words)`. That's correct but repeats a lot of work.",
            "Faster: for each offset 0..w-1, slide a window that moves one **word** at a time. Add the word entering on the right; while some word appears too often, drop words from the left.",
            "When the window holds exactly len(words) words, record its start.",
        ],
        solution="""class Solution:
    def chain_starts(self, s: str, words: List[str]) -> List[int]:
        w = len(words[0])
        total = len(words)
        want = Counter(words)
        result = []
        for offset in range(w):
            left = offset
            have = Counter()
            used = 0
            for right in range(offset, len(s) - w + 1, w):
                piece = s[right:right + w]
                if piece not in want:
                    have.clear()
                    used = 0
                    left = right + w
                    continue
                have[piece] += 1
                used += 1
                while have[piece] > want[piece]:
                    have[s[left:left + w]] -= 1
                    used -= 1
                    left += w
                if used == total:
                    result.append(left)
        return sorted(result)
""",
        walkthrough=[
            ["w = len(words[0]); total = len(words)", "Every word has length `w`, and a chain uses `total` words."],
            ["want = Counter(words)", "How many times each word must appear in a chain."],
            ["for offset in range(w):", "A chain can start at any index, but it is cut into words every `w` characters. Starting points 0, w, 2w... share one sliding pass, so we need w passes (offsets 0..w-1) to cover all starts."],
            ["left = offset; have = Counter(); used = 0", "The window covers whole words from `left` up to the current piece. `have` counts its words, `used` is how many words it holds."],
            ["for right in range(offset, len(s) - w + 1, w):", "Step one whole word at a time. `right` is where the entering word starts."],
            ["piece = s[right:right + w]", "Cut out the entering word."],
            ["if piece not in want: have.clear(); used = 0; left = right + w; continue", "A word that isn't in the list can't be in any chain. Empty the window and restart just after it."],
            ["have[piece] += 1; used += 1", "Add the word to the window."],
            ["while have[piece] > want[piece]:", "Too many copies of this word. Shrink from the left, one word at a time, until it's allowed again."],
            ["have[s[left:left + w]] -= 1; used -= 1; left += w", "Drop the leftmost word."],
            ["if used == total: result.append(left)", "No word is over its limit and we have exactly `total` words, so the counts match exactly: a chain starts at `left`. (The next step's shrink keeps the window from getting too long.)"],
            ["return sorted(result)", "Different offsets find starts in mixed order, so sort them."],
        ],
        approach="Run w sliding windows, one per offset, each moving one word at a time with a Counter of the words inside. Shrink when a word is over its allowed count; a full window with no excess is a chain.",
        complexity=["O(len(s) * w) for slicing words", "O(number of words)"],
        tests=[
            dict(args=["a", ["a"]], note="single letter word that matches"),
            dict(args=["a", ["b"]], note="no match"),
            dict(args=["ab", ["abc"]], note="word longer than s"),
            dict(args=["aaa", ["a", "a"]], note="overlapping chains"),
            dict(args=["abab", ["ab", "ba"]], note="chains at both even and odd starts"),
            dict(args=["barfoofoobarthefoobarman", ["bar", "foo", "the"]], note="three words, several chains"),
            dict(args=["wordgoodgoodgoodbestword", ["word", "good", "best", "good"]], note="repeated word in the list"),
            dict(args=["xyzxyz", ["xyz", "xyz", "xyz"]], note="needs more copies than s has"),
            dict(args=["abcabc", ["bca"]], note="chain starts in the middle of an offset group"),
        ],
        gen=_chain_case,
        brute="""class Solution:
    def chain_starts(self, s, words):
        from collections import Counter
        w = len(words[0])
        L = w * len(words)
        want = Counter(words)
        out = []
        for i in range(len(s) - L + 1):
            parts = [s[i + j * w:i + (j + 1) * w] for j in range(len(words))]
            if Counter(parts) == want:
                out.append(i)
        return out
""",
        mistake_hints={"wrong": "A chain can start at ANY index, so run the word-by-word window once for each offset 0..w-1. Also respect repeated words with counts.",
                       "TLE": "Rebuilding a Counter at every index is O(n * m). Slide one word at a time and update counts."},
    ),
]


# ---------- Learn walkthroughs and guided steps for every problem ----------

def _chunks(solution, parts):
    """Cut the reference solution into chunks. parts: [(marker, explain), ...]; each chunk starts at the first
    line (after the previous chunk's start) containing its marker. The first chunk always starts at line 1."""
    lines = solution.rstrip("\n").split("\n")
    starts = [0]
    for marker, _ in parts[1:]:
        k = next(i for i in range(starts[-1] + 1, len(lines)) if marker in lines[i])
        starts.append(k)
    starts.append(len(lines))
    return [dict(code="\n".join(lines[starts[n]:starts[n + 1]]).rstrip(), explain=explain)
            for n, (_, explain) in enumerate(parts)]


LEARN = {
    "sw-best-sell-day": dict(
        restate="""You get a list of daily prices. Buy once, sell once on a later day. What's the most money you can make? If every trade loses money, the answer is 0 (just don't trade).

Example in words: prices `[8, 3, 6, 2, 7, 4]`: buy at 2, sell at 7, profit 5.""",
        brute="""Try every buy day with every later sell day:

```python
class Solution:
    def max_profit(self, prices: List[int]) -> int:
        best = 0
        for i in range(len(prices)):
            for j in range(i + 1, len(prices)):
                best = max(best, prices[j] - prices[i])
        return best
```

O(n^2). With n = 10^5 that is 5 * 10^9 pairs, far too slow.""",
        insight="""Fix the sell day. The best buy day for it is simply the **cheapest day before it**. So while scanning left to right, remember only `lowest` (the cheapest price so far).

In sliding window terms: the window runs from the cheapest day so far (left edge) to today (right edge). When a new low shows up, the left edge jumps to it. It's the lesson's variable window with a very simple rule.""",
        trace="""Example 1: `[8, 3, 6, 2, 7, 4]`, start `lowest = 8`, `best = 0`.

| price | profit if sold today | best | lowest after |
|---|---|---|---|
| 3 | 3 - 8 = -5 | 0 | 3 |
| 6 | 6 - 3 = 3 | 3 | 3 |
| 2 | 2 - 3 = -1 | 3 | 2 |
| 7 | 7 - 2 = 5 | 5 | 2 |
| 4 | 4 - 2 = 2 | 5 | 2 |

Answer 5.""",
        chunks=[
            ("class Solution", "Method header. `lowest` starts at the first price (the only possible buy day so far). `best` starts at 0 because not trading is always allowed."),
            ("for price in prices[1:]", "`prices[1:]` is every day after the first. For each one, first try selling today against the cheapest earlier day, and keep the best profit. Then let today become the new cheapest if it is. That order matters: updating `lowest` first would let you buy and sell on the same day."),
            ("return best", "The best profit over all sell days."),
        ],
    ),
    "sw-best-k-average": dict(
        restate="""You have a list of game scores and a number k. Look at every block of k games in a row and find the block with the highest average.

Example in words: `[4, 2, 7, 1, 8, 3]` with k = 3: the blocks sum to 13, 10, 16, 12. The best is 16, so the answer is 16 / 3 = 5.333...""",
        brute="""Sum every block from scratch:

```python
class Solution:
    def best_average(self, scores: List[int], k: int) -> float:
        n = len(scores)
        best = -inf
        for i in range(n - k + 1):
            total = 0
            for j in range(i, i + k):  # add up the whole block again
                total += scores[j]
            best = max(best, total / k)
        return best
```

Each sum costs k steps and there are about n blocks: O(n * k). With n = 10^5 and k = 5 * 10^4 that's billions of additions.""",
        insight="""\"Every block of k in a row\" is the **fixed size window** signal. Moving the block one step changes only two scores: one enters on the right, one leaves on the left. So keep a running sum and update it in O(1), exactly like the lesson's `fixed_window` template.

Also: all blocks have the same length, so the biggest sum is the biggest average. Divide once at the end.""",
        trace="""Example 1: `[4, 2, 7, 1, 8, 3]`, k = 3. First window `[4, 2, 7]` sums to 13.

| right (enters) | leaves | window sum | best |
|---|---|---|---|
| start | | 13 | 13 |
| 3 (1) | 0 (4) | 13 + 1 - 4 = 10 | 13 |
| 4 (8) | 1 (2) | 10 + 8 - 2 = 16 | 16 |
| 5 (3) | 2 (7) | 16 + 3 - 7 = 12 | 16 |

Answer 16 / 3 = 5.33333.""",
        chunks=[
            ("class Solution", "Method header. Sum the first window once (indexes 0 to k - 1). It's the best so far."),
            ("for right in range", "`right` is the index entering the window. The window is now `right - k + 1 .. right`, so the index that just fell off is `right - k`. Add one, subtract one, and keep the largest sum."),
            ("return best / k", "Turn the best sum into an average. In Python 3 `/` always gives a float."),
        ],
    ),
    "sw-longest-unique-run": dict(
        restate="""Find the longest stretch of a string (no gaps) where no character appears twice. Return its length.

Example in words: in \"dataset\" the stretch \"aset\" has 4 different characters, and every 5-long stretch has a repeat. Answer 4.""",
        brute="""Try every start and end and check for repeats with a set:

```python
class Solution:
    def longest_unique(self, s: str) -> int:
        n = len(s)
        best = 0
        for i in range(n):
            for j in range(i, n):
                piece = s[i:j + 1]
                if len(set(piece)) == len(piece):  # a set drops repeats, so equal sizes mean none
                    best = max(best, len(piece))
        return best
```

About n^2 / 2 substrings, each checked in O(n): O(n^3). With n = 5 * 10^4 that's hopeless.""",
        insight="""\"Longest\" + \"substring\" + a rule about what's inside (no repeats) is the **variable window** signal. Use the lesson's `variable_window` template:

- grow with `right` every step,
- the window breaks when the new character's count goes above 1,
- shrink from `left` until it's back to 1,
- then record the length.""",
        trace="""Example 1: \"dataset\".

| right, char | shrink? | window | length | best |
|---|---|---|---|---|
| 0 d | no | d | 1 | 1 |
| 1 a | no | da | 2 | 2 |
| 2 t | no | dat | 3 | 3 |
| 3 a | 'a' twice: drop d, drop a | ta | 2 | 3 |
| 4 s | no | tas | 3 | 3 |
| 5 e | no | tase | 4 | 4 |
| 6 t | 't' twice: drop t | aset | 4 | 4 |

Answer 4.""",
        chunks=[
            ("class Solution", "Method header and the window's state: `counts` (character -> how many times it's in the window), the left edge, and the best length."),
            ("for right, ch in enumerate", "Grow: `enumerate` gives each index and character. Add the character to `counts`. `counts.get(ch, 0)` returns 0 when `ch` isn't a key yet, so there's no KeyError."),
            ("while counts[ch] > 1", "The window was valid before this step, so only `ch` can be repeated. Shrink: remove the leftmost character and move `left`, until `ch` appears once."),
            ("best = max", "The window `left..right` is valid now. Its length is `right - left + 1`."),
            ("return best", "Longest valid window seen."),
        ],
    ),
    "sw-shortest-sum-reach": dict(
        restate="""Trucks arrive in order with positive loads. Find the fewest trucks **in a row** whose loads add up to at least the target. If even all of them aren't enough, return 0.

Example in words: target 9, loads `[2, 4, 1, 5, 3, 2]`: `[1, 5, 3]` adds to 9 using 3 trucks, and no 2 neighbors reach 9. Answer 3.""",
        brute="""For each start, add trucks until you reach the target:

```python
class Solution:
    def shortest_reach(self, target: int, loads: List[int]) -> int:
        n = len(loads)
        best = inf
        for i in range(n):
            s = 0
            for j in range(i, n):
                s += loads[j]
                if s >= target:
                    best = min(best, j - i + 1)
                    break  # adding more trucks only makes it longer
        return 0 if best == inf else best
```

O(n^2) in the worst case: 10^10 steps for n = 10^5.""",
        insight="""\"Shortest\" + \"in a row\" + **all positive** numbers is the variable window signal. Positive values mean adding a truck always raises the sum and removing one always lowers it, so the window logic is safe.

This is the \"shortest valid\" twist on the lesson's `variable_window`: grow until the window is valid (sum reaches target), then shrink **while it stays valid**, recording the length each time.""",
        trace="""Example 1: target 9, loads `[2, 4, 1, 5, 3, 2]`.

| right (load) | sum after adding | shrink steps (record length, then drop left) | best |
|---|---|---|---|
| 0 (2) | 2 | none | inf |
| 1 (4) | 6 | none | inf |
| 2 (1) | 7 | none | inf |
| 3 (5) | 12 | record 4, drop 2 → 10; record 3, drop 4 → 6 | 3 |
| 4 (3) | 9 | record 3, drop 1 → 8 | 3 |
| 5 (2) | 10 | record 3, drop 5 → 5 | 3 |

Answer 3.""",
        chunks=[
            ("class Solution", "Method header and state: left edge, the window's running sum, and `best = float(\"inf\")` (infinity, so any real length is smaller)."),
            ("for right, load in enumerate", "Grow: add the next truck's load."),
            ("while total >= target", "The window is valid. Record its length first, then try a shorter one by dropping the leftmost truck. Repeat while it's still valid."),
            ("return 0 if best", "If `best` is still infinity, no window ever reached the target, so return 0."),
        ],
    ),
    "sw-two-kind-basket": dict(
        restate="""Walk along a row of trees, picking one fruit per tree, but you can only carry two kinds of fruit. What's the longest stretch of trees (no gaps) with at most 2 different kinds?

Example in words: `[3, 1, 3, 2, 2, 3, 2]`: from tree 2 to tree 6 the kinds are 3, 2, 2, 3, 2, only two kinds. Answer 5.""",
        brute="""Check every stretch:

```python
class Solution:
    def two_kinds(self, trees: List[int]) -> int:
        n = len(trees)
        best = 0
        for i in range(n):
            for j in range(i, n):
                if len(set(trees[i:j + 1])) <= 2:  # at most two different kinds
                    best = max(best, j - i + 1)
        return best
```

O(n^2) stretches times O(n) to build each set. Way too slow for n = 10^5.""",
        insight="""Rephrase: **longest** stretch with **at most 2 distinct** values. That's the lesson's `variable_window` template with the rule \"at most 2 keys in `counts`\".

One detail: when a count drops to 0, delete that key, so `len(counts)` really is the number of kinds in the window.""",
        trace="""Example 1: `[3, 1, 3, 2, 2, 3, 2]`.

| right (kind) | counts after | shrink | left | length | best |
|---|---|---|---|---|---|
| 0 (3) | {3:1} | no | 0 | 1 | 1 |
| 1 (1) | {3:1, 1:1} | no | 0 | 2 | 2 |
| 2 (3) | {3:2, 1:1} | no | 0 | 3 | 3 |
| 3 (2) | 3 kinds: drop 3, drop 1 | yes | 2 | 2 | 3 |
| 4 (2) | {3:1, 2:2} | no | 2 | 3 | 3 |
| 5 (3) | {3:2, 2:2} | no | 2 | 4 | 4 |
| 6 (2) | {3:2, 2:3} | no | 2 | 5 | 5 |

Answer 5.""",
        chunks=[
            ("class Solution", "Method header and window state: `counts` (kind -> trees of that kind in the window), the left edge, and the best length."),
            ("for right, kind in enumerate", "Grow by one tree and count its kind."),
            ("while len(counts) > 2", "Three kinds: the window broke the rule. Drop the leftmost tree. If its kind's count hits 0, delete the key, otherwise `len(counts)` would still count that kind. Move `left`."),
            ("best = max", "At most 2 kinds now. Record the length."),
            ("return best", "Longest valid stretch."),
        ],
    ),
    "sw-replace-k-longest": dict(
        restate="""You have a string of capital letters and may change up to k of them. What's the longest stretch you can turn into one repeated letter?

Example in words: \"ABBAB\" with k = 1: change the A at index 3 to B and you get \"BBBB\" from index 1 to 4. Answer 4.""",
        brute="""For every stretch, count its most common letter; the stretch works if `length - most_common <= k`:

```python
class Solution:
    def longest_after_edits(self, s: str, k: int) -> int:
        n = len(s)
        best = 0
        for i in range(n):
            for j in range(i, n):
                piece = s[i:j + 1]
                most_common = max(Counter(piece).values())
                need = len(piece) - most_common  # letters we would have to change
                if need <= k:
                    best = max(best, len(piece))
        return best
```

O(n^2) stretches, each counted in O(n): O(n^3). Far too slow for n = 10^5.""",
        insight="""For one window, the cheapest plan is to keep its most common letter and change everything else. So:

**changes needed = window length - count of the most common letter**

The window is valid while that is `<= k`. Now it's the lesson's `variable_window`: grow, shrink while it needs more than k changes, record.

Trick: keep `top`, the highest count seen, and never lower it. A stale `top` can make the window look valid a bit too long, but the answer only grows when some letter beats `top`, so the final answer is still right.""",
        trace="""Example 1: \"ABBAB\", k = 1.

| right, char | counts | top | changes = len - top | left | best |
|---|---|---|---|---|---|
| 0 A | A:1 | 1 | 1 - 1 = 0 | 0 | 1 |
| 1 B | A:1, B:1 | 1 | 2 - 1 = 1 | 0 | 2 |
| 2 B | A:1, B:2 | 2 | 3 - 2 = 1 | 0 | 3 |
| 3 A | A:2 → shrink drops A | 2 | 4 - 2 = 2 > 1, after drop 3 - 2 = 1 | 1 | 3 |
| 4 B | A:1, B:3 | 3 | 4 - 3 = 1 | 1 | 4 |

Answer 4.""",
        chunks=[
            ("class Solution", "Method header and state: letter counts in the window, left edge, `top` (highest single-letter count seen), and the best length."),
            ("for right, ch in enumerate", "Grow: count the new letter. Only its count went up, so it's the only one that can raise `top`."),
            ("while (right - left + 1) - top > k", "Window length minus the letters we keep = letters we must change. If that's more than k, drop the leftmost letter."),
            ("best = max", "Record the valid window's length."),
            ("return best", "Longest window needing at most k changes."),
        ],
    ),
    "sw-shuffle-inside": dict(
        restate="""Does `text` contain a stretch that uses exactly the letters of `code` (same counts, any order)?

Example in words: `code = \"tea\"`, `text = \"breakeat\"`: the stretch \"eat\" (indexes 5 to 7) uses t, e, a once each, so `True`.""",
        brute="""Sort `code`, then sort every stretch of the same length and compare:

```python
class Solution:
    def contains_shuffle(self, code: str, text: str) -> bool:
        k = len(code)
        target = sorted(code)
        for i in range(len(text) - k + 1):
            if sorted(text[i:i + k]) == target:  # same letters in some order
                return True
        return False
```

O(n * k log k). With both strings around 10^4 long that's around 10^9 steps.""",
        insight="""A rearrangement of `code` has exactly `len(code)` letters, so the window size is **fixed**: use the lesson's `fixed_window` template. Two strings are rearrangements of each other exactly when their letter counts match. Keep 26 counts for the window, update them in O(1) per slide, and compare with the counts of `code` (26 numbers, so O(1)).""",
        trace="""Example 1: `code = \"tea\"` (k = 3), `text = \"breakeat\"`.

| right | enters | leaves | window | counts match? |
|---|---|---|---|---|
| 0 | b | | b | no (too short) |
| 1 | r | | br | no |
| 2 | e | | bre | no |
| 3 | a | b | rea | no |
| 4 | k | r | eak | no |
| 5 | e | e | ake | no |
| 6 | a | a | kea | no |
| 7 | t | k | eat | yes: return True |""",
        chunks=[
            ("class Solution", "Method header. `k` is the window size. If `text` is shorter than `code` there's no room, so return False."),
            ("need = [0] * 26", "Two lists of 26 counts, one slot per letter. `ord(ch) - ord(\"a\")` turns 'a'..'z' into 0..25 (`ord` gives a character's number). Fill `need` from `code`."),
            ("for right, ch in enumerate(text)", "Slide over `text`. The letter at `right` enters. Once the window is full (`right >= k`), the letter k places back leaves, so the size stays k."),
            ("if window == need", "Comparing two lists checks all 26 counts. Equal means this window is a rearrangement of `code`."),
            ("return False", "No window matched."),
        ],
    ),
    "sw-smallest-cover": dict(
        restate="""Find the shortest stretch of `text` that contains every character of `need`, with repeats (if `need` has two a's, the stretch needs two a's). If several are equally short, return the first one. If none exists, return \"\".

Example in words: `text = \"XAYBZCAB\"`, `need = \"ABC\"`: \"CAB\" at the end has all three letters and is only 3 long.""",
        brute="""Check every stretch, shortest first, by comparing counts:

```python
class Solution:
    def smallest_cover(self, text: str, need: str) -> str:
        want = Counter(need)
        n = len(text)
        for length in range(1, n + 1):  # shortest first, so the first hit is the answer
            for i in range(n - length + 1):
                have = Counter(text[i:i + length])
                if all(have[ch] >= amount for ch, amount in want.items()):
                    return text[i:i + length]
        return ""
```

O(n^2) stretches times the cost of counting each: O(n^3) in the worst case. Hopeless for n = 10^5.""",
        insight="""\"Shortest\" + \"substring\" + \"contains everything\" is the variable window \"shortest valid\" shape: grow until the window covers `need`, then shrink while it still covers, recording each time (like `sw-shortest-sum-reach`).

The hard part is checking \"covers\" quickly. Keep one number, `missing`: how many required characters (counting repeats) the window still lacks. It drops by 1 only when a character enters that we still needed, and rises by 1 only when a character leaves and we now have fewer than needed. `missing == 0` means covered. That's O(1) per step.""",
        trace="""Example 1: `text = \"XAYBZCAB\"`, `need = \"ABC\"`, start `missing = 3`.

| right, char | missing after | shrinking (record, then drop) | best |
|---|---|---|---|
| 0 X | 3 | | |
| 1 A | 2 | | |
| 2 Y | 2 | | |
| 3 B | 1 | | |
| 4 Z | 1 | | |
| 5 C | 0 | record \"XAYBZC\", drop X; record \"AYBZC\", drop A → missing 1 | AYBZC |
| 6 A | 0 | drop Y (not shorter); record \"BZCA\", drop B → missing 1 | BZCA |
| 7 B | 0 | drop Z (not shorter); record \"CAB\", drop C → missing 1 | CAB |

Answer \"CAB\".""",
        chunks=[
            ("class Solution", "Method header. `want = Counter(need)` counts each required character (a `Counter` returns 0 for keys it doesn't have). `have` counts the window. `missing` starts at the total number of required characters. The best window is stored as a start and a length (infinity until we find one)."),
            ("for right, ch in enumerate", "Grow: add the character. If we now have no more of it than required, it filled a real gap, so `missing` drops. Extra copies don't change `missing`."),
            ("while missing == 0", "The window covers `need`. Record it if strictly shorter (strict, so the first of equal-length windows wins)."),
            ("out = text[left]", "Shrink: remove the leftmost character. If that leaves us with fewer than required, the window no longer covers, `missing` goes up, and the loop will stop. Move `left`."),
            ("return \"\" if", "No covering window ever appeared: return \"\". Otherwise slice out the best one."),
        ],
    ),
    "sw-window-peaks": dict(
        restate="""Slide a window of size k across a list. For each position, report the biggest value inside the window.

Example in words: `[2, 6, -1, 4, 3, 5, 0]` with k = 3: the windows' maxima are 6, 6, 4, 5, 5.""",
        brute="""```python
class Solution:
    def window_peaks(self, readings: List[int], k: int) -> List[int]:
        out = []
        for i in range(len(readings) - k + 1):
            out.append(max(readings[i:i + k]))  # looks at all k values again
        return out
```

Each `max` looks at k values, so O(n * k). With n = 10^5 and k = 5 * 10^4 that's billions of comparisons.""",
        insight="""It's a fixed window (lesson's `fixed_window`), but a max can't be updated by \"subtract the leaving value\". Instead notice: if a newer value is at least as big as an older one, the older one can **never** be the max again (it leaves first and is never bigger).

So keep a **deque** (double-ended queue: add or remove at both ends in O(1)) of indexes whose values decrease from front to back. A new value removes smaller ones from the back; an index that slid out leaves from the front; the front is always the max. This is called a **monotonic queue**.""",
        trace="""Example 1: `[2, 6, -1, 4, 3, 5, 0]`, k = 3. The deque holds indexes (values shown).

| i (value) | pop smaller from back | deque after | front out of window? | output |
|---|---|---|---|---|
| 0 (2) | | [0 (2)] | | |
| 1 (6) | pop 0 | [1 (6)] | | |
| 2 (-1) | | [1 (6), 2 (-1)] | | 6 |
| 3 (4) | pop 2 | [1 (6), 3 (4)] | | 6 |
| 4 (3) | | [3 (4), 4 (3)] | index 1 <= 4 - 3: pop front | 4 |
| 5 (5) | pop 4, pop 3 | [5 (5)] | | 5 |
| 6 (0) | | [5 (5), 6 (0)] | | 5 |

Answer `[6, 6, 4, 5, 5]`.""",
        chunks=[
            ("class Solution", "Method header. `deque()` comes from `collections` (preloaded). It stores indexes, not values, so we can tell when one has left the window. `result` collects one max per window."),
            ("for i, x in enumerate", "For each new index: any value at the back that is `<= x` can never be a max again, so pop it. Then add `i`. The deque's values now decrease from front to back."),
            ("if dq[0] <= i - k", "The window is `i - k + 1 .. i`. If the front index is older than that, it slid out: remove it from the front."),
            ("if i >= k - 1", "From index k - 1 on, the window is full, so record its max: the value at the front index."),
            ("return result", "One max per window, `n - k + 1` of them."),
        ],
    ),
    "sw-word-chain-starts": dict(
        restate="""All words have the same length. Find every position in `s` where the words appear glued together, each used exactly once, in any order.

Example in words: `s = \"catdogxdogcat\"`, words `[\"cat\", \"dog\"]`: \"catdog\" starts at 0 and \"dogcat\" starts at 7. Answer `[0, 7]`.""",
        brute="""For every start index, cut the next `len(words) * w` characters into words and compare counts:

```python
class Solution:
    def chain_starts(self, s: str, words: List[str]) -> List[int]:
        w = len(words[0])
        m = len(words)
        L = m * w  # length of the full chain
        want = Counter(words)
        out = []
        for i in range(len(s) - L + 1):
            parts = []
            for j in range(m):  # cut the stretch into m words
                parts.append(s[i + j * w:i + (j + 1) * w])
            if Counter(parts) == want:
                out.append(i)
        return out
```

O(n * m * w), where m is the number of words. With n = 10^4 and m = 500 that's millions of slices and Counter builds. It passes small inputs but wastes a lot of repeated work.""",
        insight="""A chain is cut into words every `w` characters. Starts 0, w, 2w, ... all share the same cut points, so one sliding window can serve all of them if it moves **one word at a time**. Do that once for each offset 0..w-1.

Inside each pass it's the lesson's `variable_window` with words instead of characters: add the entering word; while some word appears more often than allowed, drop words from the left; when the window holds exactly `len(words)` words, it's a chain. A word not in the list resets the window.""",
        trace="""Example 1: `s = \"catdogxdogcat\"`, w = 3, need {cat: 1, dog: 1}.

Offset 0 (pieces at 0, 3, 6, 9):
1. right 0 \"cat\": have {cat:1}, used 1.
2. right 3 \"dog\": have {cat:1, dog:1}, used 2 = total: record start 0.
3. right 6 \"xdo\": not a word, reset, left = 9.
4. right 9 \"gca\": not a word, reset.

Offset 1 (pieces at 1, 4, 7, 10):
1. \"atd\", \"ogx\": not words, reset, left = 7.
2. right 7 \"dog\": used 1.
3. right 10 \"cat\": used 2: record start 7.

Offset 2: \"tdo\", \"gxd\", \"ogc\": never a word.

Sorted answer `[0, 7]`.""",
        chunks=[
            ("class Solution", "Method header. `w` is the word length, `total` the number of words in a chain, `want` how many times each word is needed, `result` the starts found."),
            ("for offset in range(w)", "One pass per offset, so every start index is covered. Each pass has its own window: left edge, word counts `have`, and `used` (words in the window)."),
            ("for right in range(offset", "Step one whole word at a time; `right` is where the entering word starts. A piece that isn't in `want` can't be in any chain, so clear the window and restart just after it (`continue` jumps to the next piece)."),
            ("have[piece] += 1", "Add the word. While it appears more than allowed, drop the leftmost word (one word at a time) until it's fine again."),
            ("if used == total", "No word is over its limit and the window has exactly `total` words, so the counts match exactly: a chain starts at `left`."),
            ("return sorted(result)", "Different offsets find starts out of order, so sort them."),
        ],
    ),
}

GUIDED = {
    "sw-shortest-sum-reach": [
        dict(kind="mcq", q="Why does the sliding window work here but would break if loads could be negative?",
             options=["It wouldn't break", "With positive loads, adding always raises the sum and removing always lowers it, so shrinking is safe", "Negative numbers can't be summed", "Windows need sorted input"],
             answer=1, explain="With negatives, dropping a value could RAISE the sum, so the shrink logic stops making sense. Prefix sums handle that case."),
        dict(kind="mcq", q="The window sum just reached the target. What next?",
             options=["Return its length", "Record its length, then shrink from the left while the sum stays at least the target", "Grow more"],
             answer=1, explain="We want the shortest, so keep shrinking while it's valid, recording each time."),
        dict(kind="fill", q="Fill in the shrink loop.",
             code="while total ___ target:\n    best = min(best, right - left + 1)\n    total -= loads[___]\n    left += 1",
             blanks=[">=", "left"], explain="While valid, record, then drop the leftmost load."),
    ],
    "sw-two-kind-basket": [
        dict(kind="mcq", q="Rephrase the fruit problem as a window rule.",
             options=["Longest stretch with at most 2 distinct values", "Shortest stretch with 2 values", "Any 2 trees", "Most common fruit"],
             answer=0, explain="Two baskets, one kind each: the stretch may hold at most 2 kinds."),
        dict(kind="mcq", q="A count in `counts` drops to 0. Why delete the key?",
             options=["To save memory only", "So `len(counts)` is the real number of kinds in the window", "Python requires it"],
             answer=1, explain="A key with count 0 would still be counted by `len`, making the window look broken when it isn't."),
        dict(kind="fill", q="Fill in the shrink condition and the cleanup.",
             code="while len(counts) > ___:\n    old = trees[left]\n    counts[old] -= 1\n    if counts[old] == 0:\n        ___ counts[old]\n    left += 1",
             blanks=["2", "del"], explain="Shrink while there are more than 2 kinds; delete kinds that left completely."),
    ],
    "sw-replace-k-longest": [
        dict(kind="mcq", q="A window is \"AABAC\" (length 5). How many changes does it need to become one letter?",
             options=["1", "2", "3", "5"],
             answer=1, explain="Keep the most common letter, A (3 times), and change the other 2. Changes = length - top count = 5 - 3."),
        dict(kind="mcq", q="When is the window invalid?",
             options=["When it has more than k distinct letters", "When (length - top count) > k", "When length > k"],
             answer=1, explain="That's the number of letters we'd have to change."),
        dict(kind="fill", q="Fill in the shrink condition.",
             code="while (right - left + 1) - ___ > k:\n    counts[s[left]] -= 1\n    left += 1",
             blanks=["top"], explain="Window length minus the most common letter's count is the number of changes needed."),
    ],
    "sw-shuffle-inside": [
        dict(kind="mcq", q="What size is the window?",
             options=["Any size", "Exactly len(code)", "len(text)", "26"],
             answer=1, explain="A rearrangement of `code` has the same length, so this is a fixed window."),
        dict(kind="mcq", q="How do you test whether the window is a rearrangement of `code`?",
             options=["Compare the strings", "Compare their letter counts", "Compare their first letters", "Sort both every time"],
             answer=1, explain="Same letters with the same counts means one is a rearrangement of the other. Counts update in O(1) per slide."),
        dict(kind="fill", q="Fill in the leaving letter.",
             code="if right >= k:\n    window[ord(text[right ___ k]) - ord(\"a\")] -= 1",
             blanks=["-"], explain="The letter k places behind the entering one has fallen out of the window."),
    ],
    "sw-smallest-cover": [
        dict(kind="mcq", q="Grow-until-valid then shrink-while-valid: which earlier problem has the same shape?",
             options=["Longest unique run", "Fewest consecutive trucks to reach the load", "Best single buy and sell", "Best average over k games"],
             answer=1, explain="Both want the SHORTEST valid window, so they record inside the shrink loop."),
        dict(kind="mcq", q="`need = \"AAB\"` and the window already has two A's. Another A enters. Does `missing` change?",
             options=["Yes, it drops by 1", "No, the extra A wasn't needed"],
             answer=1, explain="Only characters that fill a real gap count: `if have[ch] <= want[ch]`."),
        dict(kind="fill", q="Fill in the two updates of `missing`.",
             code="if have[ch] ___ want[ch]:\n    missing -= 1\n...\nif have[out] ___ want[out]:\n    missing += 1",
             blanks=["<=", "<"], explain="Entering: it filled a gap if we now have at most what's wanted. Leaving: it opened a gap if we now have fewer than wanted."),
    ],
    "sw-window-peaks": [
        dict(kind="mcq", q="The window holds 3 then 7 (7 is newer). Can 3 ever be a window max again?",
             options=["Yes", "No: 7 is bigger and stays in the window at least as long as 3"],
             answer=1, explain="Older and smaller values are useless. Throw them away as soon as a bigger value arrives."),
        dict(kind="mcq", q="Why store indexes in the deque instead of values?",
             options=["Indexes are smaller", "To tell when the front has slid out of the window", "Deques can't hold values"],
             answer=1, explain="`dq[0] <= i - k` tells us the front index is no longer in the window."),
        dict(kind="fill", q="Fill in the back pop and the front check.",
             code="while dq and readings[dq[-1]] ___ x:\n    dq.pop()\ndq.append(i)\nif dq[0] <= i - ___:\n    dq.popleft()",
             blanks=["<=", "k"], explain="Pop values not bigger than x from the back; drop the front once it's k or more places behind."),
    ],
    "sw-word-chain-starts": [
        dict(kind="mcq", q="Words have length 3. If the window moves one WORD at a time, which start indexes does a pass from offset 0 cover?",
             options=["All of them", "0, 3, 6, 9, ...", "Only 0", "1, 4, 7, ..."],
             answer=1, explain="So we need 3 passes (offsets 0, 1, 2) to cover every possible start."),
        dict(kind="mcq", q="The entering piece isn't one of the words. What happens to the window?",
             options=["Skip the piece and keep the window", "Clear it and restart just after the piece", "Shrink by one word"],
             answer=1, explain="No chain can contain a non-word, so every window that includes it is useless."),
        dict(kind="fill", q="Fill in the over-count shrink.",
             code="while have[piece] > want[piece]:\n    have[s[left:left + ___]] -= 1\n    used -= 1\n    left += ___",
             blanks=["w", "w"], explain="Drop one whole word (w characters) from the left at a time."),
    ],
}

for _p in PROBLEMS:
    _l = dict(LEARN[_p["id"]])
    _l["chunks"] = _chunks(_p["solution"], _l["chunks"])
    _p["learn"] = _l
    if _p["id"] in GUIDED:
        _p["guided"] = GUIDED[_p["id"]]
