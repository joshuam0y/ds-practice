"""Patterns: Greedy."""
from lc_helpers import frame, array, text, ints, word

# ---------- Visualizer traces ----------

JUMP_CODE = """def can_reach_end(nums):
    farthest = 0                      # best index reachable so far
    for i, step in enumerate(nums):
        if i > farthest:              # we can't even stand here
            return False
        farthest = max(farthest, i + step)
    return True"""


def _trace_jump(nums):
    frames = []
    n = len(nums)
    farthest = 0
    frames.append(frame(f"nums[i] is the longest hop allowed from index i. Start at index 0, so the farthest index we can reach is 0.",
                        array(nums, "nums", {"i": 0}, highlight=[0]), line=2, vars={"i": "-", "step": "-", "farthest": 0}))
    for i, step in enumerate(nums):
        reach = list(range(min(farthest, n - 1) + 1))
        if i > farthest:
            frames.append(frame(f"i = {i} is past farthest = {farthest}. No earlier index can hop this far, so we are stuck. Return False.",
                                array(nums, "nums", {"i": i, "far": farthest}, highlight=reach, done=list(range(i))),
                                text("False", "return"), line=5, vars={"i": i, "step": step, "farthest": farthest}))
            return frames
        old = farthest
        farthest = max(farthest, i + step)
        reach = list(range(min(farthest, n - 1) + 1))
        if farthest > old:
            msg = f"i = {i} is reachable (i <= {old}). From here we can hop to {i} + {step} = {i + step}, which beats {old}, so farthest = {farthest}."
        else:
            msg = f"i = {i} is reachable. {i} + {step} = {i + step} does not beat {old}, so farthest stays {farthest}."
        frames.append(frame(msg, array(nums, "nums", {"i": i, "far": min(farthest, n - 1)}, highlight=reach, done=list(range(i))),
                            line=6, vars={"i": i, "step": step, "farthest": farthest}))
    frames.append(frame(f"The loop visited every index without getting stuck, so the last index ({n - 1}) is reachable. Return True.",
                        array(nums, "nums", {"far": min(farthest, n - 1)}, highlight=list(range(n))), text("True", "return"),
                        line=7, vars={"i": n - 1, "step": nums[-1], "farthest": farthest}))
    return frames


def trace_jump_ok():
    return _trace_jump([2, 4, 1, 0, 2, 1, 3])


def trace_jump_stuck():
    return _trace_jump([2, 1, 1, 0, 5])


GAS_CODE = """def pick_start(gas, cost):
    if sum(gas) < sum(cost):          # not enough fuel in total
        return -1
    tank, start = 0, 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]      # fuel left after leaving stop i
        if tank < 0:                  # ran dry: start..i all fail
            start = i + 1             # try the next stop instead
            tank = 0
    return start"""


def trace_gas():
    gas, cost = [1, 5, 2, 4, 3], [3, 1, 5, 2, 4]
    diff = [g - c for g, c in zip(gas, cost)]
    frames = [frame(f"Total gas {sum(gas)} vs total cost {sum(cost)}. Total gas is not smaller, so some start works. diff[i] = gas[i] - cost[i] is the net fuel change at stop i.",
                    array(gas, "gas"), array(cost, "cost"), array(diff, "diff"), line=2, vars={"i": "-", "tank": 0, "start": 0})]
    tank, start = 0, 0
    for i in range(len(gas)):
        tank += diff[i]
        frames.append(frame(f"Stop {i}: tank += {diff[i]}, so tank = {tank}.",
                            array(diff, "diff", {"i": i, "start": start}, window=[start, i]), text(tank, "tank"),
                            line=6, vars={"i": i, "tank": tank, "start": start}))
        if tank < 0:
            frames.append(frame(f"Tank is negative. Starting at {start} fails by stop {i}, and so does starting anywhere between {start} and {i} (they arrive with even less). Jump start to {i + 1} and empty the tank.",
                                array(diff, "diff", {"start": i + 1}, done=list(range(i + 1))), text(0, "tank"),
                                line=8, vars={"i": i, "tank": 0, "start": i + 1}))
            start, tank = i + 1, 0
    frames.append(frame(f"Never ran dry from stop {start} to the end, and the total is enough, so stop {start} is the answer.",
                        array(diff, "diff", {"start": start}, highlight=[start]), text(start, "return"),
                        line=10, vars={"i": len(gas) - 1, "tank": tank, "start": start}))
    return frames


LESSON = dict(
    title="Greedy",
    summary="Make the choice that looks best right now, never take it back, and prove that this local choice can't hurt the final answer.",
    signals=[
        "The problem asks for a **maximum or minimum** (most kids fed, fewest jumps, least candy) and the input is a simple list.",
        "Sorting the input first makes the best next move obvious (smallest cookie to the least greedy kid).",
        "You can scan left to right keeping one running number (farthest reach, fuel in the tank, open parentheses) and decide on the spot.",
        "\"Can you reach / complete / split ...?\" questions where a running best value settles it.",
        "A DP solution exists but feels like overkill: each state only ever uses the single best option.",
    ],
    idea="""A **greedy algorithm** builds the answer one step at a time. At each step it takes the option that looks best right now (the *greedy choice*) and never goes back to change it. No trying every option, no table of results. That makes greedy code short and fast, usually O(n) or O(n log n) because of a sort.

The hard part is not the code, it is knowing the greedy choice is **safe**: that some best answer agrees with it. Two ways to convince yourself in plain words:

- **Exchange argument.** Imagine someone hands you a best answer that does *not* make your greedy choice. Show you can swap their choice for yours without making their answer worse. Then a best answer that uses your choice exists, so taking it is safe. Example (feeding kids): suppose the best plan gives the least greedy kid a big cookie while a small cookie that would also satisfy them goes elsewhere or unused. Swap the two cookies. The least greedy kid is still happy, and whoever had the small cookie now has a bigger one, so still happy. Nothing got worse.
- **"Stays ahead" argument.** Show that after every step, greedy is at least as far along as any other plan. Example (jump game): `farthest` is the best index any sequence of hops could reach using indexes up to `i`, so if `farthest` can't pass an index, nothing can.

**When greedy fails.** Make change for 6 with coins `[1, 3, 4]`. Greedy grabs the biggest coin that fits: 4, then 1, then 1, so 3 coins. But 3 + 3 uses only 2 coins. Taking the 4 *looked* best and was wrong, and greedy can't undo it. When a small counterexample like this exists, switch to **dynamic programming**, which tries every option for each subproblem. (With US coins 1, 5, 10, 25, greedy happens to work; with odd coin sets it doesn't.)

Habit: before coding a greedy idea, spend one minute hunting for a tiny counterexample. If you can't find one and you can say the exchange argument out loud, code it.""",
    template="""def greedy_template(items):
    items.sort(key=priority)          # often: sort so the best next move comes first
    best = 0                          # a running answer or running state
    state = 0                         # e.g. farthest reach, fuel, open count
    for x in items:                   # one pass over the input
        if cannot_continue(state, x): # the running state says we are stuck
            return failure_value      # answer is decided early
        state = update(state, x)      # take the locally best option
        best = improve(best, state)   # never undo an earlier choice
    return best                       # the greedy answer


def can_reach_end(nums):
    farthest = 0                      # farthest index reachable so far
    for i, step in enumerate(nums):   # walk every index in order
        if i > farthest:              # this index can't be reached
            return False              # so nothing after it can be either
        farthest = max(farthest, i + step)  # greedy: keep only the best reach
    return True                       # never got stuck""",
    example=dict(
        title="Can you hop from the first index to the last?",
        problem="`nums = [2, 4, 1, 0, 2, 1, 3]`. From index `i` you may hop forward any distance from 1 to `nums[i]`. Can you land on the last index (6)?",
        walkthrough="""Instead of trying every hop sequence (exponential), track one number: `farthest`, the biggest index we know we can reach.

1. `i = 0`, hop 2: farthest = max(0, 0 + 2) = 2.
2. `i = 1` is <= 2, so reachable. hop 4: farthest = max(2, 5) = 5.
3. `i = 2` reachable. 2 + 1 = 3 does not beat 5.
4. `i = 3` reachable. Its hop is 0, a dead end, but we don't care because farthest is already 5.
5. `i = 4` reachable. 4 + 2 = 6, farthest = 6. That is the last index.
6. `i = 5`, `i = 6` both reachable. Return True.

Why is this safe? Every index up to `farthest` is reachable (hops can be shorter than the max), so the only thing that matters is the single best reach. Compare `[2, 1, 1, 0, 5]`: farthest gets stuck at 3, and at `i = 4` we see `4 > 3` and return False.""",
        visual=0,
    ),
    visuals=[
        dict(title="Jump game: farthest reach grows (reachable)", code=JUMP_CODE, trace=trace_jump_ok),
        dict(title="Jump game: stuck behind a zero", code=JUMP_CODE, trace=trace_jump_stuck),
        dict(title="Gas station: reset the start when the tank goes negative", code=GAS_CODE, trace=trace_gas),
    ],
    complexity="""- **Time:** usually **O(n)** for a single pass, or **O(n log n)** when you sort first (the sort dominates).
- **Space:** usually **O(1)** extra (a few running numbers), or O(n) if you keep a count map or a second array (candy).
- Compare with DP for the same problem: DP is often O(n^2) (jump game with a table) because it considers every option. Greedy is faster exactly because it commits to one option.""",
    interview="""Say it in four beats:

1. "Brute force tries every choice, which is exponential (or a DP at O(n^2))."
2. "Greedy choice: at each step I take X." (Say what X is: the smallest cookie that fits, the farthest reach.)
3. "It's safe because ..." Give the exchange argument in one or two sentences, or say what the running value guarantees.
4. "One pass, O(n) time, O(1) space" (add "plus O(n log n) for the sort" if you sorted).

Interviewers like hearing that you checked for a counterexample. Saying "I tried coins [1, 3, 4] style cases and couldn't break it" shows maturity.""",
    mistakes=[
        "Coding a greedy idea that feels right without checking a small counterexample (coin change with [1, 3, 4] is the classic trap).",
        "Forgetting to sort when the greedy choice depends on order (cookies, runs of cards).",
        "Sorting when the original order matters (jump game, gas station, candy). Those are left-to-right scans on the input as given.",
        "Off by one in jump problems: the minimum jumps loop should stop before the last index, or you count an extra jump.",
        "Gas station: resetting `start = i` instead of `i + 1`. Stop i itself is part of the failing stretch.",
        "Candy: doing only one pass. A rating that is higher than its *right* neighbor needs a second pass from the right.",
    ],
    quiz=[
        dict(q="Coins are `[1, 3, 4]` and you need 6. What does \"always take the biggest coin that fits\" return, and what is the real minimum?",
             options=["2 coins, minimum 2", "3 coins, minimum 2", "3 coins, minimum 3", "2 coins, minimum 1"],
             answer=1, explain="Greedy takes 4 + 1 + 1 (3 coins). The best is 3 + 3 (2 coins). Greedy is not safe here, so coin change needs DP."),
        dict(q="In the jump game scan, you reach index `i` and find `i > farthest`. What does that mean?",
             options=["Increase farthest by one", "Index i can't be reached, so return False", "Skip i and keep going", "Return True"],
             answer=1, explain="farthest is the best reach using every earlier index. If it is behind i, no hop sequence gets to i, and the last index is at or after i."),
        dict(q="What is an exchange argument?",
             options=["Trying every possible swap of the input", "Showing that any best answer can be changed to use the greedy choice without getting worse",
                      "Swapping two variables in Python", "Sorting the input in reverse"],
             answer=1, explain="If you can always swap the greedy choice into a best answer at no cost, then taking the greedy choice is safe."),
        dict(q="Assigning snacks to kids: why sort both lists first?",
             options=["Sorting is required by Python", "So the smallest snack is offered to the least greedy kid first, never wasting a big snack",
                      "To remove duplicates", "It makes the code O(n)"],
             answer=1, explain="With both sorted, a single pass can match each snack to the least greedy unfed kid. A big snack is never spent where a small one would do."),
    ],
    order=["gd-snack-kids", "gd-upswing-trades", "gd-hop-to-end", "gd-fewest-hops", "gd-fuel-loop", "gd-letter-chunks",
           "gd-merge-to-target", "gd-consecutive-runs", "gd-wildcard-parens", "gd-rating-treats"],
)


# ---------- Test generators ----------

def _gen_cookies(r):
    return [ints(r, r.randint(0, 9), 1, 12), ints(r, r.randint(0, 9), 1, 12)]


def _gen_jump_reach(r):
    n = r.randint(1, 12)
    return [[r.choice([0, 0, 1, 1, 2, 3, 4]) for _ in range(n)]]


def _gen_jump_fewest(r):
    while True:
        n = r.randint(1, 14)
        nums = [r.randint(0, 4) for _ in range(n)]
        far = 0
        for i, x in enumerate(nums):
            if i > far:
                break
            far = max(far, i + x)
        else:
            return [nums]


def _gas_valid_starts(gas, cost):
    n, ok = len(gas), []
    for s in range(n):
        tank = 0
        for k in range(n):
            j = (s + k) % n
            tank += gas[j] - cost[j]
            if tank < 0:
                break
        else:
            ok.append(s)
    return ok


def _gen_gas(r):
    while True:
        n = r.randint(1, 8)
        gas, cost = ints(r, n, 0, 6), ints(r, n, 0, 6)
        if len(_gas_valid_starts(gas, cost)) <= 1:
            return [gas, cost]


def _gen_labels(r):
    return [word(r, r.randint(1, 16), "abcdefgh"[: r.randint(2, 8)])]


def _gen_triplets(r):
    n = r.randint(1, 7)
    return [[ints(r, 3, 1, 5) for _ in range(n)], ints(r, 3, 1, 5)]


def _gen_hand(r):
    if r.random() < 0.5:
        g = r.randint(1, 4)
        hand = []
        for _ in range(r.randint(1, 4)):
            s = r.randint(0, 8)
            hand += list(range(s, s + g))
        if r.random() < 0.4 and hand:
            hand[r.randrange(len(hand))] += r.choice([-1, 1])
        r.shuffle(hand)
        return [hand, g]
    return [ints(r, r.randint(1, 10), 0, 6), r.randint(1, 4)]


def _gen_parens(r):
    return [word(r, r.randint(0, 9), "()*")]


def _gen_candy(r):
    return [ints(r, r.randint(1, 12), 0, 5)]


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="gd-snack-kids",
        title="Snacks for Picky Kids",
        difficulty="Easy",
        tags=["Greedy", "Sorting", "Two Pointers"],
        statement="""You are running snack time. Kid `i` has an appetite `greed[i]`: they are happy only if they get one snack whose size is at least `greed[i]`. Snack `j` has size `sizes[j]`.

Each kid gets at most one snack and each snack goes to at most one kid. Return the **largest number of happy kids** you can make.""",
        fn="most_happy_kids",
        params=[("greed", "List[int]"), ("sizes", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[2, 5, 3], [1, 3, 2]], explain="Snack 2 goes to the kid with appetite 2 and snack 3 to the kid with appetite 3. Nothing satisfies the kid with appetite 5. Answer 2."),
            dict(args=[[4, 4], [9]], explain="Only one snack, so at most one happy kid."),
            dict(args=[[6], [1, 2, 3]], explain="No snack is big enough."),
        ],
        constraints=["0 <= len(greed), len(sizes) <= 3 * 10^4", "1 <= greed[i], sizes[j] <= 2^31 - 1"],
        hints=[
            "Which kid is easiest to please, and which snack is least valuable?",
            "Sort both lists.",
            "Walk the snacks from smallest to largest. Give a snack to the least greedy unfed kid if it is big enough; otherwise that snack is useless for everyone left.",
        ],
        solution="""class Solution:
    def most_happy_kids(self, greed: List[int], sizes: List[int]) -> int:
        greed.sort()
        sizes.sort()
        kid = 0
        for size in sizes:
            if kid < len(greed) and size >= greed[kid]:
                kid += 1
        return kid
""",
        walkthrough=[
            ["greed.sort()", "Least greedy kid first. They are the easiest to please, so they should be served first."],
            ["sizes.sort()", "Smallest snack first. Small snacks are the least useful, so we try to spend them before big ones."],
            ["kid = 0", "Index of the least greedy kid who is still unhappy. It also counts how many kids are happy so far."],
            ["for size in sizes:", "Offer each snack, smallest first."],
            ["if kid < len(greed) and size >= greed[kid]:", "Are there kids left, and is this snack big enough for the easiest one? The `kid < len(greed)` check comes first so we never index past the end."],
            ["kid += 1", "That kid is happy. Move to the next least greedy kid. If the snack was too small, we just drop it: every remaining kid is at least as greedy, so nobody could use it."],
            ["return kid", "kid equals the number of kids we made happy."],
        ],
        approach="""Sort both lists. Offer snacks from smallest to largest to the least greedy kid who is still waiting. A snack that is too small for that kid is too small for everyone left, so skip it.

Why it's safe (exchange argument): in any best plan, if the least greedy kid gets a bigger snack than the smallest snack that fits them, swap the two snacks. The least greedy kid is still happy and whoever held the small snack now holds a bigger one. So matching small to small never loses.""",
        complexity=["O(n log n + m log m)", "O(1) extra (sorting in place)"],
        tests=[
            dict(args=[[], [1, 2]], note="no kids"),
            dict(args=[[1, 2], []], note="no snacks"),
            dict(args=[[1], [1]], note="exact fit counts as happy"),
            dict(args=[[3, 3, 3], [3, 3]], note="duplicates on both sides"),
            dict(args=[[10, 1], [1, 10]], note="lists given in different orders"),
            dict(args=[[2, 2, 2], [1, 1, 1]], note="every snack too small"),
            dict(args=[[1, 2, 3], [3, 3, 3, 3]], note="more snacks than kids"),
            dict(args=[[5, 1, 4, 2], [4]], note="one snack, should go to someone"),
        ],
        gen=_gen_cookies,
        brute="""class Solution:
    def most_happy_kids(self, greed, sizes):
        # Maximum bipartite matching with augmenting paths
        owner = [-1] * len(sizes)
        def try_kid(k, seen):
            for j in range(len(sizes)):
                if sizes[j] >= greed[k] and not seen[j]:
                    seen[j] = True
                    if owner[j] == -1 or try_kid(owner[j], seen):
                        owner[j] = k
                        return True
            return False
        return sum(try_kid(k, [False] * len(sizes)) for k in range(len(greed)))
""",
        guided=[
            dict(kind="mcq", q="You hold the smallest snack. Who should get it?",
                 options=["The greediest kid", "The least greedy kid, if it is big enough for them", "A random kid", "Nobody, save it for last"],
                 answer=1, explain="Small snacks are the least useful. If the least greedy kid can't use it, nobody can. If they can, giving it to them keeps bigger snacks free for greedier kids."),
            dict(kind="mcq", q="After sorting, the current snack is too small for the least greedy unfed kid. What now?",
                 options=["Move to the next kid", "Throw this snack away and try the next snack", "Return the answer", "Restart from the first kid"],
                 answer=1, explain="Every other unfed kid is at least as greedy, so this snack can't help anyone. Move to a bigger snack and keep the same kid."),
            dict(kind="fill", q="Fill in the check and the update inside the loop.",
                 code="for size in sizes:\n    if kid < len(greed) and size ___ greed[kid]:\n        kid ___ 1",
                 blanks=[">=", "+="], explain="A snack works when it is at least the appetite. Then that kid is happy and we move to the next one."),
        ],
        mistake_hints={"wrong": "Did you sort both lists? The greedy only works when you go from smallest to largest on both sides.",
                       "IndexError": "Check `kid < len(greed)` before reading `greed[kid]`. You can run out of kids before snacks."},
    ),
    dict(
        id="gd-upswing-trades",
        title="Trade Every Upswing",
        difficulty="Easy",
        tags=["Greedy", "Array"],
        statement="""`prices[d]` is the price of one share on day `d`. You may hold **at most one share** at any time, but you can buy and sell as many times as you like (you can even sell and buy again on the same day).

Return the **most profit** you can make. If no trade helps, return 0.""",
        fn="max_profit",
        params=[("prices", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[3, 8, 2, 6, 7]], explain="Buy at 3, sell at 8 (+5). Buy at 2, sell at 7 (+5). Total 10."),
            dict(args=[[9, 7, 4, 1]], explain="Prices only fall, so never buy."),
            dict(args=[[1, 2, 3, 4]], explain="Buy at 1 and sell at 4 for +3, which equals the sum of the daily rises 1 + 1 + 1."),
        ],
        constraints=["1 <= len(prices) <= 3 * 10^4", "0 <= prices[d] <= 10^4"],
        hints=[
            "Draw the prices as a line chart. Which parts of the chart make you money?",
            "A long climb from 1 to 4 earns the same as three one-day climbs 1 to 2, 2 to 3, 3 to 4.",
            "Add up every positive day-to-day change.",
        ],
        solution="""class Solution:
    def max_profit(self, prices: List[int]) -> int:
        profit = 0
        for d in range(1, len(prices)):
            if prices[d] > prices[d - 1]:
                profit += prices[d] - prices[d - 1]
        return profit
""",
        walkthrough=[
            ["profit = 0", "Running total. If prices never rise, it stays 0."],
            ["for d in range(1, len(prices)):", "Look at each pair of neighboring days (yesterday d - 1, today d). Starting at 1 means there is always a yesterday."],
            ["if prices[d] > prices[d - 1]:", "Did the price go up from yesterday to today?"],
            ["profit += prices[d] - prices[d - 1]", "Then pretend we bought yesterday and sold today, and collect the rise. Chained rises add up to one long trade, so this never misses profit."],
            ["return profit", "The sum of every upward step."],
        ],
        approach="""Any profit comes from climbs in the price chart. A climb from day a to day b earns `prices[b] - prices[a]`, which equals the sum of the daily changes in between. So the best you can do is collect every positive daily change and skip every negative one. Greedy: grab each one-day rise.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[5]], note="single day, no trade possible"),
            dict(args=[[4, 4, 4]], note="flat prices"),
            dict(args=[[1, 5]], note="two days, rising"),
            dict(args=[[5, 1]], note="two days, falling"),
            dict(args=[[0, 10, 0, 10, 0, 10]], note="zigzag, many trades"),
            dict(args=[[2, 1, 2, 1, 2]], note="small zigzag starting high"),
            dict(args=[[0, 0, 10000]], note="zero price and the maximum price"),
            dict(args=[[7, 6, 5, 6, 7, 8]], note="dip then long climb"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 15), 0, 20)],
        brute="""class Solution:
    def max_profit(self, prices):
        # DP: free = best cash holding nothing, hold = best cash holding one share
        free, hold = 0, float('-inf')
        for p in prices:
            free, hold = max(free, hold + p), max(hold, free - p)
        return free
""",
        guided=[
            dict(kind="mcq", q="Prices go 1, 2, 3, 4. Which is true?",
                 options=["One trade 1 to 4 earns more than three one-day trades", "Three one-day trades (1 to 2, 2 to 3, 3 to 4) earn exactly the same as one trade 1 to 4",
                          "You can't trade on consecutive days", "The answer is 4"],
                 answer=1, explain="(2 - 1) + (3 - 2) + (4 - 3) = 4 - 1. The middle prices cancel out. So we can think in one-day steps."),
            dict(kind="mcq", q="Today's price is lower than yesterday's. What should the greedy do?",
                 options=["Add the drop to the profit", "Ignore this day pair", "Stop the loop", "Reset profit to 0"],
                 answer=1, explain="Holding through a drop loses money, and we are free to not hold. So skip negative changes."),
            dict(kind="fill", q="Fill in the update.",
                 code="for d in range(1, len(prices)):\n    if prices[d] > prices[___]:\n        profit += prices[d] - prices[d - 1]",
                 blanks=["d - 1|d-1"], explain="Compare today with yesterday, and add the rise when it is positive."),
        ],
        mistake_hints={"wrong": "Add every positive day-to-day difference, not just the single biggest one. Unlimited trades means you take all of them.",
                       "IndexError": "Start the loop at day 1 so `prices[d - 1]` always exists."},
    ),
    dict(
        id="gd-hop-to-end",
        title="Can You Hop to the End?",
        difficulty="Medium",
        tags=["Greedy", "Array"],
        statement="""You stand on index 0 of a list `nums`. From index `i` you may hop forward by any whole number of steps from 1 up to `nums[i]` (a value of 0 means you can't move from there).

Return `True` if you can land on the **last index**, otherwise `False`.""",
        fn="can_reach_end",
        params=[("nums", "List[int]")],
        ret="bool",
        examples=[
            dict(args=[[2, 4, 1, 0, 2, 1, 3]], explain="Hop 0 -> 1, then 1 -> 5 (4 steps), then 5 -> 6."),
            dict(args=[[2, 1, 1, 0, 5]], explain="Every path lands on index 3, whose value is 0. Index 4 is out of reach."),
            dict(args=[[0]], explain="You already stand on the last index."),
        ],
        constraints=["1 <= len(nums) <= 10^4", "0 <= nums[i] <= 10^5"],
        hints=[
            "You don't need to know *which* hops to take, only *whether* the end is reachable.",
            "If you can reach index 5, you can also reach every index before it. So one number describes everything reachable.",
            "Scan left to right keeping `farthest`, the biggest index reachable so far. If the current index is past `farthest`, you are stuck.",
        ],
        solution="""class Solution:
    def can_reach_end(self, nums: List[int]) -> bool:
        farthest = 0
        for i, step in enumerate(nums):
            if i > farthest:
                return False
            farthest = max(farthest, i + step)
        return True
""",
        walkthrough=[
            ["farthest = 0", "We start on index 0, so the farthest index we know we can reach is 0."],
            ["for i, step in enumerate(nums):", "Visit indexes in order. `enumerate` gives both the index i and the value (the max hop) at once."],
            ["if i > farthest:", "Is this index beyond every place we can reach? Then no hop sequence lands here."],
            ["return False", "If we can't reach i, we can't reach anything after it either, including the last index."],
            ["farthest = max(farthest, i + step)", "Index i is reachable, so from it we could hop as far as i + step. Keep whichever reach is bigger. This is the greedy step: we only keep the best reach and forget how we got there."],
            ["return True", "We visited every index without getting stuck, so the last one is reachable."],
        ],
        approach="""Keep one number, `farthest`: the largest index reachable using the indexes seen so far. Every index up to `farthest` is reachable because hops can be shorter than the max. Walk left to right; if you ever stand on an index greater than `farthest`, return False. Otherwise extend `farthest` with `i + nums[i]`.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[5]], note="single element is already at the end"),
            dict(args=[[0, 1]], note="stuck on the first index"),
            dict(args=[[1, 0]], note="one hop lands exactly on the end"),
            dict(args=[[3, 0, 0, 0]], note="one big hop over zeros"),
            dict(args=[[3, 0, 0, 0, 1]], note="big hop falls one short"),
            dict(args=[[1, 1, 1, 1, 1]], note="all ones"),
            dict(args=[[2, 0, 2, 0, 0]], note="a zero at the very end is fine"),
            dict(args=[[1, 2, 0, 1, 0, 0]], note="zero after a hop that falls short"),
        ],
        gen=_gen_jump_reach,
        brute="""class Solution:
    def can_reach_end(self, nums):
        n = len(nums)
        ok = [False] * n
        ok[0] = True
        for i in range(n):
            if ok[i]:
                for j in range(i + 1, min(n, i + nums[i] + 1)):
                    ok[j] = True
        return ok[-1]
""",
        guided=[
            dict(kind="mcq", q="You know index 6 is reachable. What else do you know for sure?",
                 options=["Nothing else", "Every index from 0 to 6 is reachable", "Index 7 is reachable", "Only even indexes are reachable"],
                 answer=1, explain="To get to 6 you passed through or over smaller indexes, and you can always hop a shorter distance. So the reachable indexes form one block starting at 0, described by a single number."),
            dict(kind="mcq", q="While scanning, index `i` is greater than `farthest`. What do you return?",
                 options=["True", "False", "Keep scanning", "farthest"],
                 answer=1, explain="No earlier index can reach i, and you can't start from i. So the end (which is at or after i) is unreachable."),
            dict(kind="fill", q="Fill in the update for a reachable index.",
                 code="for i, step in enumerate(nums):\n    if i > farthest:\n        return False\n    farthest = ___(farthest, i + step)",
                 blanks=["max"], explain="Keep the better of the old reach and the reach from i."),
        ],
        mistake_hints={"wrong": "Check the order: test `i > farthest` before updating farthest. And remember nums[i] is the *maximum* hop, not the only one.",
                       "TLE": "Trying every hop (recursion or a nested loop) is too slow. Track a single `farthest` value in one pass."},
    ),
    dict(
        id="gd-fewest-hops",
        title="Fewest Hops to the End",
        difficulty="Medium",
        tags=["Greedy", "Array", "BFS"],
        statement="""Same hopping rules as before: from index `i` you may move forward 1 to `nums[i]` steps. This time the last index is **guaranteed reachable**.

Return the **smallest number of hops** needed to get from index 0 to the last index.""",
        fn="fewest_hops",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[2, 4, 1, 0, 2, 1, 3]], explain="0 -> 1 -> 5 -> 6 is 3 hops. Two hops can only reach index 5 at best."),
            dict(args=[[4, 1, 1, 1, 1]], explain="One hop of 4 lands on the last index."),
            dict(args=[[7]], explain="Already at the end: 0 hops."),
        ],
        constraints=["1 <= len(nums) <= 10^4", "0 <= nums[i] <= 1000", "The last index is reachable."],
        hints=[
            "Think in rounds: which indexes can you reach with 1 hop? With 2 hops?",
            "The indexes reachable with k hops form a contiguous block. The next block ends at the farthest reach from anywhere in this block.",
            "Scan once. Keep `cur_end` (end of the current block) and `farthest`. When i reaches `cur_end`, you must take another hop: count it and set `cur_end = farthest`.",
        ],
        solution="""class Solution:
    def fewest_hops(self, nums: List[int]) -> int:
        hops = 0
        cur_end = 0
        farthest = 0
        for i in range(len(nums) - 1):
            farthest = max(farthest, i + nums[i])
            if i == cur_end:
                hops += 1
                cur_end = farthest
        return hops
""",
        walkthrough=[
            ["hops = 0", "Number of hops taken so far."],
            ["cur_end = 0", "The last index reachable with the current number of hops. With 0 hops, only index 0."],
            ["farthest = 0", "The farthest index reachable with one more hop from anywhere scanned so far."],
            ["for i in range(len(nums) - 1):", "Scan every index except the last. Once we are at the last index we never need to hop from it, and including it would count one extra hop."],
            ["farthest = max(farthest, i + nums[i])", "From i we could reach i + nums[i]. Keep the best option for the next hop."],
            ["if i == cur_end:", "We've looked at every index reachable with `hops` hops. To go further, we must hop again."],
            ["hops += 1", "Take that hop."],
            ["cur_end = farthest", "With one more hop, the best we can do is reach `farthest`. Greedy: we never pick the actual landing spot, we just remember how far the next round extends."],
            ["return hops", "The loop ends once every needed round is counted."],
        ],
        approach="""This is breadth-first search on a line, without a queue. Indexes reachable in k hops form a block `[start, cur_end]`. While scanning the block, track the farthest reach from any index in it; that is where the next block ends. Each time the scan reaches the end of a block, count one hop.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[0]], note="single element, zero hops"),
            dict(args=[[1, 0]], note="one hop of length one"),
            dict(args=[[1, 1, 1, 1]], note="all ones, every step is a hop"),
            dict(args=[[10, 0, 0, 0]], note="one hop covers everything"),
            dict(args=[[2, 3, 0, 1, 4]], note="best path skips a zero"),
            dict(args=[[1, 4, 0, 0, 0, 0]], note="small hop then big hop"),
            dict(args=[[3, 1, 1, 1, 1, 1, 1]], note="long tail of ones"),
            dict(args=[[2, 1, 2, 1, 2, 1, 0]], note="alternating values"),
        ],
        gen=_gen_jump_fewest,
        brute="""class Solution:
    def fewest_hops(self, nums):
        n = len(nums)
        best = [float('inf')] * n
        best[0] = 0
        for i in range(n):
            for j in range(i + 1, min(n, i + nums[i] + 1)):
                best[j] = min(best[j], best[i] + 1)
        return best[-1]
""",
        mistake_hints={"wrong": "Loop to `len(nums) - 1`, not `len(nums)`. Counting a hop when you are already on the last index gives one too many.",
                       "TLE": "A DP over every (i, j) pair is O(n * max hop). The block-by-block greedy is a single pass."},
    ),
    dict(
        id="gd-fuel-loop",
        title="Circular Fuel Route",
        difficulty="Medium",
        tags=["Greedy", "Array"],
        statement="""A delivery van drives a loop of `n` stops numbered `0` to `n - 1`. At stop `i` it can pick up `gas[i]` units of fuel, and driving from stop `i` to the next stop (`(i + 1) % n`) uses `cost[i]` units. The tank has no size limit and starts empty.

Return the index of the stop where the van should start to drive the whole loop once without the tank ever going negative, or `-1` if no start works. If a start exists, it is unique.""",
        fn="pick_start",
        params=[("gas", "List[int]"), ("cost", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[1, 5, 2, 4, 3], [3, 1, 5, 2, 4]], explain="From stop 1 the tank after each leg is 4, 1, 3, 2, 0. Never negative."),
            dict(args=[[2, 2], [3, 2]], explain="Total fuel 4 is less than total cost 5, so no start works."),
        ],
        constraints=["1 <= n <= 10^5", "0 <= gas[i], cost[i] <= 10^4", "If a valid start exists it is unique."],
        hints=[
            "If the total fuel is less than the total cost, the answer is -1. What if it isn't?",
            "Suppose you start at s and first run dry while leaving stop i. Could any stop between s and i be a good start?",
            "No: you arrived at each of them with a tank of 0 or more, and still failed. So jump the start to i + 1 and reset the tank.",
        ],
        solution="""class Solution:
    def pick_start(self, gas: List[int], cost: List[int]) -> int:
        if sum(gas) < sum(cost):
            return -1
        tank = 0
        start = 0
        for i in range(len(gas)):
            tank += gas[i] - cost[i]
            if tank < 0:
                start = i + 1
                tank = 0
        return start
""",
        walkthrough=[
            ["if sum(gas) < sum(cost): return -1", "If the whole loop needs more fuel than exists, no start can work."],
            ["tank = 0", "Fuel in the tank for the current candidate start."],
            ["start = 0", "Our current guess for the starting stop."],
            ["for i in range(len(gas)):", "Drive forward one stop at a time, a single pass."],
            ["tank += gas[i] - cost[i]", "Fill up at stop i, then pay for the leg to the next stop. The difference is the net change."],
            ["if tank < 0:", "We ran dry leaving stop i. Starting at `start` fails."],
            ["start = i + 1", "Every stop from start to i also fails: we reached each of them with a non-negative tank, and starting there means starting with 0, which is no better. So the next candidate is i + 1."],
            ["tank = 0", "New candidate, empty tank."],
            ["return start", "The total check promised a start exists, and start is the only one that survived. (The part we skipped, 0 to start - 1, is covered by the total: the surplus from start to the end pays for the deficit before start.)"],
        ],
        approach="""First, if total gas < total cost, return -1. Otherwise scan once with a running tank. Whenever the tank goes negative at stop i, no stop from the current start up to i can be the answer, so move the start to i + 1 and reset the tank. The start left at the end is the answer.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[5], [5]], note="one stop, exactly enough"),
            dict(args=[[4], [5]], note="one stop, not enough"),
            dict(args=[[0, 0, 0], [0, 0, 1]], note="zeros and not enough fuel"),
            dict(args=[[1, 1, 3], [2, 2, 1]], note="answer is the last stop"),
            dict(args=[[4, 0, 0], [1, 1, 2]], note="answer is the first stop"),
            dict(args=[[2, 3, 4], [3, 4, 3]], note="total short by one"),
            dict(args=[[3, 1, 1, 5], [1, 2, 2, 5]], note="tank hits exactly zero but never below"),
            dict(args=[[1, 2, 3, 4], [2, 3, 4, 1]], note="tank goes negative several times before the answer"),
        ],
        gen=_gen_gas,
        brute="""class Solution:
    def pick_start(self, gas, cost):
        n = len(gas)
        for s in range(n):
            tank = 0
            for k in range(n):
                j = (s + k) % n
                tank += gas[j] - cost[j]
                if tank < 0:
                    break
            else:
                return s
        return -1
""",
        mistake_hints={"wrong": "When the tank goes negative at stop i, the new start is i + 1, not i. And don't forget the total-fuel check that returns -1.",
                       "TLE": "Simulating the loop from every start is O(n^2). One pass with the reset trick is enough."},
    ),
    dict(
        id="gd-letter-chunks",
        title="Split Into Letter-Exclusive Chunks",
        difficulty="Medium",
        tags=["Greedy", "Hash Map", "String"],
        statement="""Cut the string `s` into as many pieces as possible so that **each letter appears in at most one piece**. Keeping the pieces in order and gluing them back together must give `s`.

Return a list with the **length of each piece**, from left to right.""",
        fn="chunk_sizes",
        params=[("s", "str")],
        ret="List[int]",
        examples=[
            dict(args=["abacdcfgf"], explain="Pieces \"aba\", \"cdc\", \"fgf\": sizes [3, 3, 3]. No letter is in two pieces."),
            dict(args=["abcab"], explain="'a' appears at both ends, so everything is one piece: [5]."),
            dict(args=["xyz"], explain="All letters differ, so every letter is its own piece."),
        ],
        constraints=["1 <= len(s) <= 500", "`s` has only lowercase English letters."],
        hints=[
            "Once a piece contains some letter, it must stretch at least to that letter's last appearance.",
            "First record the last index of every letter.",
            "Scan left to right, extending the current piece's end to the last index of each letter you see. When i reaches that end, cut.",
        ],
        solution="""class Solution:
    def chunk_sizes(self, s: str) -> List[int]:
        last = {ch: i for i, ch in enumerate(s)}
        sizes = []
        start = 0
        end = 0
        for i, ch in enumerate(s):
            end = max(end, last[ch])
            if i == end:
                sizes.append(end - start + 1)
                start = i + 1
        return sizes
""",
        walkthrough=[
            ["last = {ch: i for i, ch in enumerate(s)}", "A dict comprehension. Later indexes overwrite earlier ones, so last[ch] ends up as the last position of ch."],
            ["sizes = []", "The answer, built left to right."],
            ["start = 0", "Where the current piece begins."],
            ["end = 0", "The smallest index the current piece must reach, so far."],
            ["for i, ch in enumerate(s):", "Walk every character once."],
            ["end = max(end, last[ch])", "ch is in this piece, so the piece must include ch's last copy too. Push the end further if needed."],
            ["if i == end:", "Every letter seen in this piece has its last copy at or before i. Cutting here is safe, and cutting as early as possible makes the most pieces (greedy)."],
            ["sizes.append(end - start + 1)", "Length of the piece from start to end, inclusive."],
            ["start = i + 1", "The next piece begins right after the cut."],
            ["return sizes", "Lengths in order."],
        ],
        approach="""Record each letter's last index. Scan, growing the current piece's required end to cover the last copy of every letter in it. The moment the scan reaches that end, cut. Cutting at the earliest legal point never hurts later pieces, so it gives the most pieces.""",
        complexity=["O(n)", "O(1) extra (at most 26 letters in the map)"],
        tests=[
            dict(args=["a"], note="single character"),
            dict(args=["aaaa"], note="one letter repeated"),
            dict(args=["abcd"], note="all different letters"),
            dict(args=["abba"], note="nested letters, one piece"),
            dict(args=["aabbcc"], note="pairs side by side"),
            dict(args=["abcabc"], note="everything overlaps"),
            dict(args=["zxzyy"], note="piece then a separate pair"),
            dict(args=["qwertyq"], note="first and last letter equal"),
        ],
        gen=_gen_labels,
        brute="""class Solution:
    def chunk_sizes(self, s):
        sizes, start = [], 0
        for i in range(len(s)):
            if not (set(s[:i + 1]) & set(s[i + 1:])):
                sizes.append(i + 1 - start)
                start = i + 1
        return sizes
""",
        mistake_hints={"wrong": "Use the last index of each letter, and extend `end` with max (never shrink it). Cut only when `i == end`.",
                       "KeyError": "Build the `last` dict from the whole string before the main loop."},
    ),
    dict(
        id="gd-merge-to-target",
        title="Max-Merge to a Target Triple",
        difficulty="Medium",
        tags=["Greedy", "Array"],
        statement="""You have a list of triples `triples`, each `[a, b, c]`, and a `target` triple `[x, y, z]`.

One move: pick two different triples and replace the second with their element-wise max, `[max(a1, a2), max(b1, b2), max(c1, c2)]`. You can make any number of moves.

Return `True` if `target` can appear as one of the triples, otherwise `False`.""",
        fn="can_form",
        params=[("triples", "List[List[int]]"), ("target", "List[int]")],
        ret="bool",
        examples=[
            dict(args=[[[1, 4, 2], [3, 1, 1], [5, 9, 1]], [3, 4, 2]], explain="Merge [1, 4, 2] with [3, 1, 1] to get [3, 4, 2]. [5, 9, 1] is never used."),
            dict(args=[[[2, 2, 2], [1, 3, 1]], [2, 3, 3]], explain="No triple has a 3 in the last spot, and max can only pick existing values, so z = 3 is impossible."),
        ],
        constraints=["1 <= len(triples) <= 10^5", "1 <= every value <= 1000"],
        hints=[
            "Max never goes down. What happens if you merge in a triple that has some value bigger than the target in the same spot?",
            "Such a triple is poison: never use it. Ignore it.",
            "Every other triple is safe to merge. Check whether the safe ones together hit x, y and z exactly.",
        ],
        solution="""class Solution:
    def can_form(self, triples: List[List[int]], target: List[int]) -> bool:
        matched = set()
        for t in triples:
            if t[0] <= target[0] and t[1] <= target[1] and t[2] <= target[2]:
                for k in range(3):
                    if t[k] == target[k]:
                        matched.add(k)
        return len(matched) == 3
""",
        walkthrough=[
            ["matched = set()", "Positions (0, 1, 2) where some safe triple already equals the target value."],
            ["for t in triples:", "Look at each triple once."],
            ["if t[0] <= target[0] and t[1] <= target[1] and t[2] <= target[2]:", "A triple is safe only if no value is above the target. A bigger value would stick forever, because max can't bring it back down."],
            ["for k in range(3):", "Check each of the three positions."],
            ["if t[k] == target[k]: matched.add(k)", "This safe triple can supply the target value at position k."],
            ["return len(matched) == 3", "Merging all safe triples gives exactly the target if every position was supplied by someone. Merging extra safe triples never hurts, which is the greedy insight."],
        ],
        approach="""Throw away any triple with a value above the target (it would poison the result). Merging all the remaining triples is always safe because none can push a value past the target. So the answer is True exactly when, for each of the three positions, some safe triple equals the target there.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[[1, 2, 3]], [1, 2, 3]], note="single triple already equal"),
            dict(args=[[[1, 2, 3]], [1, 2, 4]], note="single triple, not equal"),
            dict(args=[[[5, 5, 5], [1, 1, 1]], [1, 1, 1]], note="one poison triple, one exact match"),
            dict(args=[[[3, 1, 1], [1, 3, 1], [1, 1, 3]], [3, 3, 3]], note="each triple supplies one position"),
            dict(args=[[[3, 1, 4], [1, 3, 1], [1, 1, 3]], [3, 3, 3]], note="the only triple with x = 3 is poisoned"),
            dict(args=[[[2, 2, 2], [2, 2, 2]], [2, 2, 2]], note="duplicates"),
            dict(args=[[[1, 1, 1], [2, 1, 1], [1, 2, 1]], [2, 2, 2]], note="z can never reach 2"),
            dict(args=[[[1, 7, 1], [7, 1, 1], [1, 1, 7], [8, 1, 1]], [7, 7, 7]], note="mix of safe and poison"),
        ],
        gen=_gen_triplets,
        brute="""class Solution:
    def can_form(self, triples, target):
        n = len(triples)
        for mask in range(1, 1 << n):
            cur = [0, 0, 0]
            for i in range(n):
                if mask >> i & 1:
                    cur = [max(a, b) for a, b in zip(cur, triples[i])]
            if cur == list(target):
                return True
        return False
""",
        mistake_hints={"wrong": "Skip any triple with a value larger than the target in any position, even if another position matches."},
    ),
    dict(
        id="gd-consecutive-runs",
        title="Deal Cards Into Consecutive Runs",
        difficulty="Medium",
        tags=["Greedy", "Hash Map", "Sorting"],
        statement="""You hold cards with integer values `hand`. You want to split **all** of them into groups of exactly `group_size` cards, where each group is a run of consecutive values (like 4, 5, 6).

Return `True` if this is possible, otherwise `False`.""",
        fn="can_split_runs",
        params=[("hand", "List[int]"), ("group_size", "int")],
        ret="bool",
        examples=[
            dict(args=[[5, 3, 4, 8, 6, 7], 3], explain="Groups [3, 4, 5] and [6, 7, 8]."),
            dict(args=[[1, 2, 4, 5], 2], explain="Groups [1, 2] and [4, 5]."),
            dict(args=[[1, 2, 3, 5], 2], explain="[1, 2] works, but 3 and 5 are not consecutive."),
        ],
        constraints=["1 <= len(hand) <= 10^4", "0 <= hand[i] <= 10^9", "1 <= group_size <= len(hand)"],
        hints=[
            "Look at the smallest card. Which group can it possibly be in?",
            "Nothing smaller exists, so the smallest card must *start* a run: smallest, smallest + 1, ..., smallest + group_size - 1.",
            "Count cards with a Counter. Go through values in sorted order; for each value still present, remove that many copies of the whole run, failing if any card is short.",
        ],
        solution="""class Solution:
    def can_split_runs(self, hand: List[int], group_size: int) -> bool:
        if len(hand) % group_size != 0:
            return False
        count = Counter(hand)
        for low in sorted(count):
            need = count[low]
            if need == 0:
                continue
            for v in range(low, low + group_size):
                if count[v] < need:
                    return False
                count[v] -= need
        return True
""",
        walkthrough=[
            ["if len(hand) % group_size != 0: return False", "If the cards don't divide evenly into groups, it's impossible."],
            ["count = Counter(hand)", "value -> how many cards have it. A Counter returns 0 for missing values instead of raising KeyError."],
            ["for low in sorted(count):", "Visit distinct values from smallest to largest. sorted() makes a separate list, so changing counts inside the loop is fine."],
            ["need = count[low]", "How many cards of this value are still unused. Each one is now the smallest card left, so each must start its own run."],
            ["if need == 0: continue", "All copies were already used inside earlier runs."],
            ["for v in range(low, low + group_size):", "The run low, low + 1, ..., low + group_size - 1."],
            ["if count[v] < need: return False", "Not enough copies of v to finish `need` runs. Since these runs were forced, there's no other way."],
            ["count[v] -= need", "Use those cards."],
            ["return True", "Every card was placed in a run."],
        ],
        approach="""The smallest remaining card has no smaller neighbor, so it must start a run. That forced choice is the greedy step. Process distinct values in sorted order with a Counter; for each value with copies left, build that many runs at once by subtracting from the next `group_size` values.""",
        complexity=["O(n log n)", "O(n)"],
        tests=[
            dict(args=[[7], 1], note="one card, group size 1"),
            dict(args=[[1, 2, 3], 1], note="group size 1 always works"),
            dict(args=[[1, 2, 3], 2], note="count not divisible by group size"),
            dict(args=[[2, 2, 3, 3, 4, 4], 3], note="two identical runs"),
            dict(args=[[1, 1, 2, 3], 2], note="duplicate smallest needs two partners"),
            dict(args=[[0, 1, 2, 2, 3, 4], 3], note="runs that share no cards but touch"),
            dict(args=[[10, 12, 11, 13], 4], note="one run, unsorted input"),
            dict(args=[[1, 3, 5, 7], 2], note="gaps everywhere"),
            dict(args=[[1000000000, 999999999], 2], note="large values"),
        ],
        gen=_gen_hand,
        brute="""class Solution:
    def can_split_runs(self, hand, group_size):
        from collections import Counter
        def go(c):
            if not c:
                return True
            x = min(c)
            # x must be in some run; try every run containing x
            for lo in range(x - group_size + 1, x + 1):
                run = list(range(lo, lo + group_size))
                if all(c[v] > 0 for v in run):
                    d = c.copy()
                    for v in run:
                        d[v] -= 1
                        if d[v] == 0:
                            del d[v]
                    if go(d):
                        return True
            return False
        return go(Counter(hand))
""",
        mistake_hints={"wrong": "Always start runs from the smallest remaining value, and remove `need` copies of the whole run, not just one.",
                       "TLE": "Removing one card at a time from a list is slow. Use a Counter and subtract `need` copies at once."},
    ),
    dict(
        id="gd-wildcard-parens",
        title="Parentheses With Wildcards",
        difficulty="Medium",
        tags=["Greedy", "String", "Stack"],
        statement="""A string `s` contains only `'('`, `')'` and `'*'`. Each `'*'` may be treated as `'('`, as `')'`, or as nothing.

Return `True` if some choice for the stars makes `s` a **balanced** string: every `'('` is closed by a later `')'`, and no `')'` appears without an open `'('` before it. The empty string is balanced.""",
        fn="can_balance",
        params=[("s", "str")],
        ret="bool",
        examples=[
            dict(args=["(*))"], explain="Treat the star as '(' to get \"(())\"."),
            dict(args=["*)("], explain="The final '(' can never be closed."),
            dict(args=["((*"], explain="Two opens, but at most one star can close one of them."),
        ],
        constraints=["0 <= len(s) <= 100", "`s` has only '(', ')' and '*'."],
        hints=[
            "Without stars you'd keep a single counter of open parentheses. With stars, the counter could be several values.",
            "Track the **range** of possible open counts: `lo` (fewest) and `hi` (most).",
            "'(' raises both, ')' lowers both, '*' lowers lo and raises hi. If hi < 0, fail. Never let lo go below 0. At the end, balanced if lo == 0.",
        ],
        solution="""class Solution:
    def can_balance(self, s: str) -> bool:
        lo = 0
        hi = 0
        for ch in s:
            if ch == '(':
                lo += 1
                hi += 1
            elif ch == ')':
                lo -= 1
                hi -= 1
            else:
                lo -= 1
                hi += 1
            if hi < 0:
                return False
            lo = max(lo, 0)
        return lo == 0
""",
        walkthrough=[
            ["lo = 0", "The fewest open parentheses we could have right now (if stars close as much as possible)."],
            ["hi = 0", "The most open parentheses we could have (if every star is '(')."],
            ["for ch in s:", "Read left to right."],
            ["if ch == '(': lo += 1; hi += 1", "A real open: every possibility gains one."],
            ["elif ch == ')': lo -= 1; hi -= 1", "A real close: every possibility loses one."],
            ["else: lo -= 1; hi += 1", "A star: as ')' it lowers the count, as '(' it raises it, as nothing it keeps it. So the range widens both ways."],
            ["if hi < 0: return False", "Even with every star as '(' there are more closes than opens. No choice can fix that later."],
            ["lo = max(lo, 0)", "A negative count is never a legal state. It means we over-used stars as ')'; we can treat some as empty instead, so the smallest legal count is 0."],
            ["return lo == 0", "Balanced needs an open count of 0 at the end. Since every count between lo and hi is possible, 0 is possible exactly when lo is 0."],
        ],
        approach="""Instead of trying all 3^k star choices, track the range `[lo, hi]` of open counts that some choice could produce. Update both ends for each character, fail if `hi` drops below 0, clamp `lo` at 0, and at the end check `lo == 0`. Every count in the range is reachable, so the range tells the whole story.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[""], note="empty string"),
            dict(args=["*"], note="single star can be nothing"),
            dict(args=[")"], note="single close"),
            dict(args=["("], note="single open"),
            dict(args=["**"], note="two stars"),
            dict(args=["*("], note="open after star can't be closed"),
            dict(args=[")*"], note="close first, a later star can't help"),
            dict(args=["(*()"], note="star needed as a close in the middle"),
            dict(args=["(((***"], note="three opens closed by three stars"),
            dict(args=["((()))"], note="no stars, balanced"),
        ],
        gen=_gen_parens,
        brute="""class Solution:
    def can_balance(self, s):
        from itertools import product
        stars = [i for i, c in enumerate(s) if c == '*']
        for pick in product(['(', ')', ''], repeat=len(stars)):
            t = list(s)
            for i, c in zip(stars, pick):
                t[i] = c
            bal = 0
            for c in t:
                if c == '(':
                    bal += 1
                elif c == ')':
                    bal -= 1
                    if bal < 0:
                        break
            else:
                if bal == 0:
                    return True
        return False
""",
        mistake_hints={"wrong": "Check `hi < 0` before clamping, clamp `lo` to at least 0 after each character, and return `lo == 0` at the end (not `hi == 0`).",
                       "TLE": "Trying every star choice is exponential. Track only the range [lo, hi] of possible open counts."},
    ),
    dict(
        id="gd-rating-treats",
        title="Fair Treats by Rating",
        difficulty="Hard",
        tags=["Greedy", "Array"],
        statement="""Students stand in a line and `ratings[i]` is student `i`'s score. Hand out treats so that:

- every student gets at least 1 treat, and
- a student with a **strictly higher** rating than a neighbor gets **more** treats than that neighbor.

Return the **smallest total** number of treats.""",
        fn="fewest_treats",
        params=[("ratings", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[3, 1, 4]], explain="Give [2, 1, 2]: both ends beat the middle. Total 5."),
            dict(args=[[2, 2, 2]], explain="Equal ratings need nothing extra: [1, 1, 1]."),
            dict(args=[[1, 3, 5, 4]], explain="Give [1, 2, 3, 1]. Total 7."),
        ],
        constraints=["1 <= len(ratings) <= 2 * 10^4", "0 <= ratings[i] <= 2 * 10^4"],
        hints=[
            "Each student has two rules: one about the left neighbor, one about the right neighbor. Can you handle them separately?",
            "Pass left to right: if a student beats their left neighbor, give one more than that neighbor.",
            "Then pass right to left: if a student beats their right neighbor, make sure they have at least one more than that neighbor (take the max with what they already have).",
        ],
        solution="""class Solution:
    def fewest_treats(self, ratings: List[int]) -> int:
        n = len(ratings)
        treats = [1] * n
        for i in range(1, n):
            if ratings[i] > ratings[i - 1]:
                treats[i] = treats[i - 1] + 1
        for i in range(n - 2, -1, -1):
            if ratings[i] > ratings[i + 1]:
                treats[i] = max(treats[i], treats[i + 1] + 1)
        return sum(treats)
""",
        walkthrough=[
            ["n = len(ratings)", "Number of students."],
            ["treats = [1] * n", "Everyone starts with the minimum of 1."],
            ["for i in range(1, n):", "Left to right, handling only the 'beats my left neighbor' rule."],
            ["if ratings[i] > ratings[i - 1]: treats[i] = treats[i - 1] + 1", "Give just one more than the left neighbor. The smallest amount that satisfies this rule."],
            ["for i in range(n - 2, -1, -1):", "Right to left, from the second to last student down to index 0, handling the 'beats my right neighbor' rule."],
            ["if ratings[i] > ratings[i + 1]:", "This student must have more than the right neighbor."],
            ["treats[i] = max(treats[i], treats[i + 1] + 1)", "Take the max so the left rule from the first pass stays satisfied. Using the max (not a sum) keeps the total as small as possible."],
            ["return sum(treats)", "Total handed out."],
        ],
        approach="""Split the two neighbor rules. A left-to-right pass gives each student the fewest treats that satisfy the left rule (each rising run counts up 1, 2, 3, ...). A right-to-left pass does the same for the right rule, keeping the larger of the two requirements. Each student ends with exactly the minimum both rules force, so the total is minimal.""",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[7]], note="single student"),
            dict(args=[[1, 2]], note="two students, rising"),
            dict(args=[[2, 1]], note="two students, falling"),
            dict(args=[[1, 2, 3, 4, 5]], note="strictly increasing"),
            dict(args=[[5, 4, 3, 2, 1]], note="strictly decreasing"),
            dict(args=[[1, 3, 2, 2, 1]], note="equal neighbors reset the rule"),
            dict(args=[[1, 2, 3, 2, 1]], note="peak in the middle needs both passes"),
            dict(args=[[3, 1, 1, 3]], note="valleys and equals"),
            dict(args=[[0, 0, 0, 0]], note="all equal and zero ratings"),
        ],
        gen=_gen_candy,
        brute="""class Solution:
    def fewest_treats(self, ratings):
        n = len(ratings)
        t = [1] * n
        changed = True
        while changed:
            changed = False
            for i in range(n):
                for j in (i - 1, i + 1):
                    if 0 <= j < n and ratings[i] > ratings[j] and t[i] <= t[j]:
                        t[i] = t[j] + 1
                        changed = True
        return sum(t)
""",
        mistake_hints={"wrong": "One pass is not enough: a student who beats their right neighbor is fixed only by a right-to-left pass. In that pass use max(), not +=.",
                       "IndexError": "The right-to-left loop is range(n - 2, -1, -1) so i + 1 stays in bounds."},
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
    "gd-snack-kids": dict(
        restate="""Some kids, some snacks. A kid is happy if their snack is at least as big as their appetite. Each kid and each snack can be used once. **In:** two lists of numbers. **Out:** the most kids you can make happy.

Tiny example: appetites [2, 5], snacks [3]. The 3 can make the appetite-2 kid happy, so the answer is 1.""",
        brute="""Try every way to hand out snacks: for each kid, try every unused snack or nothing.

```python
class Solution:
    def most_happy_kids(self, greed: List[int], sizes: List[int]) -> int:
        def best(kid, used):  # most happy kids from this kid onward
            if kid == len(greed):
                return 0
            most = best(kid + 1, used)  # give this kid nothing
            for j in range(len(sizes)):
                if j not in used and sizes[j] >= greed[kid]:
                    most = max(most, 1 + best(kid + 1, used | {j}))
            return most

        return best(0, set())
```

The number of ways explodes (roughly n! assignments). With 30,000 kids that is unthinkable. Even a smarter matching algorithm is O(n * m) or worse, around 10^9 steps at the max size.""",
        insight="""The words **"largest number"** plus a simple yes/no fit rule hint at greedy, and the lesson's tip "sorting makes the best next move obvious" applies.

Key observation: the smallest snack is the least useful snack. If it can't satisfy the least greedy kid, it can't satisfy anyone, so throw it away. If it can, give it to that kid, because saving it can't help (exchange argument from the lesson). After sorting both lists, one pass with a kid pointer does it.""",
        trace="""Example 1: greed = [2, 5, 3], sizes = [1, 3, 2]. After sorting: greed = [2, 3, 5], sizes = [1, 2, 3].

| step | size | greed[kid] | fits? | kid after |
| --- | --- | --- | --- | --- |
| 1 | 1 | 2 | no, drop the snack | 0 |
| 2 | 2 | 2 | yes | 1 |
| 3 | 3 | 3 | yes | 2 |

Snacks run out. Return kid = 2.""",
    ),
    "gd-upswing-trades": dict(
        restate="""You see a stock's price for every day. You can buy one share, sell it later, buy again, and so on (never holding two). **In:** a list of prices. **Out:** the biggest total profit.

Tiny example: prices [1, 5]. Buy at 1, sell at 5, profit 4.""",
        brute="""Try every set of buy and sell days, recursively: each day you either act or wait.

That's 2 choices per day, so O(2^n). With 30,000 days that's a number with thousands of digits. A DP with two states (holding or not) is O(n) and correct, but greedy is even simpler.

In code:

```python
class Solution:
    def max_profit(self, prices: List[int]) -> int:
        n = len(prices)

        def go(day, holding):  # best profit from this day on
            if day == n:
                return 0
            wait = go(day + 1, holding)
            if holding:
                act = prices[day] + go(day + 1, False)   # sell today
            else:
                act = -prices[day] + go(day + 1, True)   # buy today
            return max(wait, act)

        return go(0, False)
```""",
        insight="""**"As many times as you like"** is the hint: there's no limit to protect, so never skip a profit.

Any climb from day a to day b equals the sum of the one-day changes in between (the middle prices cancel). So the best total is simply the sum of all positive one-day changes. Greedy choice from the lesson's template: at each step take the local gain if it is positive.""",
        trace="""Example 1: prices = [3, 8, 2, 6, 7].

| d | yesterday | today | change | profit |
| --- | --- | --- | --- | --- |
| 1 | 3 | 8 | +5 | 5 |
| 2 | 8 | 2 | -6 (skip) | 5 |
| 3 | 2 | 6 | +4 | 9 |
| 4 | 6 | 7 | +1 | 10 |

Return 10 (same as buy 3 sell 8, buy 2 sell 7).""",
    ),
    "gd-hop-to-end": dict(
        restate="""You stand on the first square of a row. Each square's number says the longest jump you may take from it (shorter jumps are fine). **In:** the list of jump limits. **Out:** True if you can land on the last square.

Tiny example: [1, 0, 3]. From square 0 you reach square 1, whose limit is 0. Stuck, so False.""",
        brute="""From every square, try every jump length recursively, or fill a table `ok[j]` by looping over every jump from every reachable square.

```python
class Solution:
    def can_reach_end(self, nums: List[int]) -> bool:
        n = len(nums)
        ok = [False] * n  # ok[i]: can we reach square i?
        ok[0] = True
        for i in range(n):
            if ok[i]:
                for j in range(i + 1, min(n, i + nums[i] + 1)):  # every square we can jump to
                    ok[j] = True
        return ok[-1]
```

That's O(n * max jump). With 10^4 squares and jumps up to 10^5, about 10^9 steps. Too slow.""",
        insight="""The question asks only **whether** you can reach the end, not how. Reachable squares always form one block from 0 to some index (you can always jump shorter). So one number, `farthest`, describes everything.

This is exactly `can_reach_end` from the lesson template: scan left to right, fail if `i > farthest`, else `farthest = max(farthest, i + nums[i])`.""",
        trace="""Example 1: nums = [2, 4, 1, 0, 2, 1, 3].

| i | nums[i] | i > farthest? | farthest after |
| --- | --- | --- | --- |
| 0 | 2 | no | 2 |
| 1 | 4 | no | 5 |
| 2 | 1 | no | 5 |
| 3 | 0 | no | 5 |
| 4 | 2 | no | 6 |
| 5 | 1 | no | 6 |
| 6 | 3 | no | 9 |

Never stuck. Return True.""",
    ),
    "gd-fewest-hops": dict(
        restate="""Same jumping game, and now the end is guaranteed reachable. **In:** jump limits. **Out:** the smallest number of jumps to land on the last square.

Tiny example: [3, 1, 1, 1]. One jump of 3 lands on the end, so 1.""",
        brute="""DP: `best[j]` = fewest jumps to reach j. For each i, update every j it can reach.

```python
class Solution:
    def fewest_hops(self, nums: List[int]) -> int:
        n = len(nums)
        best = [inf] * n  # best[j]: fewest jumps to reach j
        best[0] = 0
        for i in range(n):
            for j in range(i + 1, min(n, i + nums[i] + 1)):  # every square i can jump to
                best[j] = min(best[j], best[i] + 1)
        return best[-1]
```

O(n * max jump): up to 10^4 x 1000 = 10^7, which passes but is wasteful, and the greedy is a clean O(n).""",
        insight="""Think in **rounds**, like breadth-first search: round 1 = squares reachable with 1 jump, round 2 = with 2 jumps, and so on. Each round is a contiguous block, and the next block ends at the farthest reach from anywhere in the current block.

So scan once, tracking `farthest` (as in the jump game template) and `cur_end`, the end of the current round. When `i` hits `cur_end`, a new jump is forced: count it and move `cur_end` to `farthest`. The words **"smallest number of"** plus left-to-right reach are the hint.""",
        trace="""Example 1: nums = [2, 4, 1, 0, 2, 1, 3]. The loop stops before the last index (6).

| i | i + nums[i] | farthest | i == cur_end? | hops | cur_end |
| --- | --- | --- | --- | --- | --- |
| start | | 0 | | 0 | 0 |
| 0 | 2 | 2 | yes | 1 | 2 |
| 1 | 5 | 5 | no | 1 | 2 |
| 2 | 3 | 5 | yes | 2 | 5 |
| 3 | 3 | 5 | no | 2 | 5 |
| 4 | 6 | 6 | no | 2 | 5 |
| 5 | 6 | 6 | yes | 3 | 6 |

Return 3.""",
    ),
    "gd-fuel-loop": dict(
        restate="""A van drives a circle of stops. At each stop it gets some fuel, and each leg to the next stop costs some fuel. **In:** two lists, fuel per stop and cost per leg. **Out:** the stop to start from so the van finishes the whole circle without running dry, or -1.

Tiny example: gas [3, 1], cost [2, 2]. Start at 0: 3 - 2 = 1 left, then 1 + 1 - 2 = 0. Works, so 0.""",
        brute="""Try every start and simulate the full circle.

```python
class Solution:
    def pick_start(self, gas: List[int], cost: List[int]) -> int:
        n = len(gas)
        for s in range(n):  # try every start
            tank = 0
            for k in range(n):  # drive the full circle
                j = (s + k) % n
                tank += gas[j] - cost[j]
                if tank < 0:  # ran out
                    break
            else:  # the loop never hit break: we made it around
                return s
        return -1
```

O(n^2). With 10^5 stops that's 10^10 steps, far too many.""",
        insight="""Two observations:

1. If total gas < total cost, nothing works. Otherwise some start works.
2. If you start at `s` and first run dry leaving stop `i`, then every stop between `s` and `i` also fails as a start (you reached each with a tank of 0 or more and still failed, so starting there with 0 is no better).

So when the tank goes negative, jump the start to `i + 1`. That's the gas station visual in the lesson: one pass, one running tank.""",
        trace="""Example 1: gas = [1, 5, 2, 4, 3], cost = [3, 1, 5, 2, 4]. Totals 15 vs 15, so a start exists.

| i | gas - cost | tank | action | start |
| --- | --- | --- | --- | --- |
| 0 | -2 | -2 | negative: reset | 1 |
| 1 | +4 | 4 | | 1 |
| 2 | -3 | 1 | | 1 |
| 3 | +2 | 3 | | 1 |
| 4 | -1 | 2 | | 1 |

Return 1.""",
    ),
    "gd-letter-chunks": dict(
        restate="""Cut a string into as many pieces as you can, but every letter must live in only one piece. **In:** a string. **Out:** the lengths of the pieces, left to right.

Tiny example: "aabc" can be cut into "aa", "b", "c", so [2, 1, 1].""",
        brute="""Try a cut after each position and check whether any letter shows up on both sides.

```python
class Solution:
    def chunk_sizes(self, s: str) -> List[int]:
        sizes = []
        start = 0  # where the current chunk begins
        for i in range(len(s)):
            left = set(s[:i + 1])
            right = set(s[i + 1:])
            if not (left & right):  # no letter is on both sides, so cut here
                sizes.append(i + 1 - start)
                start = i + 1
        return sizes
```

Each check builds sets of the whole string, so O(n^2) overall. At 500 characters that's fine, but it hides the idea, and at bigger sizes it breaks down.""",
        insight="""A piece that contains a letter must stretch to that letter's **last** appearance. So precompute `last[ch]`, and while scanning keep `end` = the farthest last-appearance of any letter seen in the current piece. When `i == end`, nothing inside the piece appears later, so cut. Cutting as early as possible gives the most pieces (greedy).

This is the "running state" from the greedy template: one number (`end`) that only grows, like `farthest` in the jump game.""",
        trace="""Example 1: s = "abacdcfgf". last = a:2, b:1, c:5, d:4, f:8, g:7.

| i | ch | end | i == end? | sizes |
| --- | --- | --- | --- | --- |
| 0 | a | 2 | no | [] |
| 1 | b | 2 | no | [] |
| 2 | a | 2 | yes, cut | [3] |
| 3 | c | 5 | no | [3] |
| 4 | d | 5 | no | [3] |
| 5 | c | 5 | yes, cut | [3, 3] |
| 6 | f | 8 | no | [3, 3] |
| 7 | g | 8 | no | [3, 3] |
| 8 | f | 8 | yes, cut | [3, 3, 3] |""",
    ),
    "gd-merge-to-target": dict(
        restate="""You have a bunch of triples of numbers. You can combine two by taking the bigger value in each spot. **In:** the triples and a target triple. **Out:** True if some combination equals the target exactly.

Tiny example: [1, 5, 1] and [5, 1, 1] combine to [5, 5, 1]. If the target is [5, 5, 1], the answer is True.""",
        brute="""Try every subset of triples, take the element-wise max of the subset, and compare with the target.

That's 2^n subsets. With 10^5 triples, 2^100000 is beyond hopeless.

In code:

```python
class Solution:
    def can_form(self, triples: List[List[int]], target: List[int]) -> bool:
        n = len(triples)
        for mask in range(1, 1 << n):  # every subset except the empty one
            merged = [0, 0, 0]
            for i in range(n):
                if mask >> i & 1:
                    for k in range(3):  # element-wise max
                        merged[k] = max(merged[k], triples[i][k])
            if merged == list(target):
                return True
        return False
```""",
        insight="""Max can only go **up**. So a triple with any value above the target in the same spot can never be used: it would push that spot too high forever. Call it poison and skip it.

Every other triple is safe to merge in: it can't push anything past the target. So just merge all safe triples and see whether each of the 3 spots hits the target exactly, which means some safe triple has the target value in that spot. Greedy idea: "take everything that can't hurt".""",
        trace="""Example 1: triples = [[1, 4, 2], [3, 1, 1], [5, 9, 1]], target = [3, 4, 2].

| triple | safe? | spots equal to target | matched |
| --- | --- | --- | --- |
| [1, 4, 2] | yes | 1 (4), 2 (2) | {1, 2} |
| [3, 1, 1] | yes | 0 (3) | {0, 1, 2} |
| [5, 9, 1] | no, 5 > 3 | skipped | {0, 1, 2} |

All three spots matched. Return True.""",
    ),
    "gd-consecutive-runs": dict(
        restate="""Split all your cards into groups of a fixed size where each group is a run of consecutive numbers. **In:** the card values and the group size. **Out:** True or False.

Tiny example: cards [3, 1, 2, 4], size 2: groups [1, 2] and [3, 4], so True.""",
        brute="""Backtracking: pick a card, try every run it could belong to, remove those cards, recurse, undo if it fails.

With 10^4 cards, the number of branches can grow exponentially. Too slow and hard to reason about.

In code:

```python
class Solution:
    def can_split_runs(self, hand: List[int], group_size: int) -> bool:
        def go(cards):  # can these cards be split into runs?
            if not cards:
                return True
            card = cards[0]
            # try every run this card could belong to
            for low in range(card - group_size + 1, card + 1):
                rest = list(cards)
                ok = True
                for v in range(low, low + group_size):
                    if v not in rest:
                        ok = False
                        break
                    rest.remove(v)
                if ok and go(rest):
                    return True
            return False

        return go(hand)
```""",
        insight="""Look at the **smallest** card. Nothing is smaller, so it can't sit in the middle or end of a run: it **must start one**. That's a forced, safe choice (the greedy step).

So go through values in sorted order with a Counter. For each value with `need` copies still unused, build `need` runs starting there at once, subtracting `need` from each of the next `group_size` values. If any value is short, fail.""",
        trace="""Example 1: hand = [5, 3, 4, 8, 6, 7], group_size = 3. count = {3:1, 4:1, 5:1, 6:1, 7:1, 8:1}.

| low | need | run | counts after |
| --- | --- | --- | --- |
| 3 | 1 | 3, 4, 5 | 3:0, 4:0, 5:0 |
| 4 | 0 | skip | |
| 5 | 0 | skip | |
| 6 | 1 | 6, 7, 8 | 6:0, 7:0, 8:0 |
| 7, 8 | 0 | skip | |

Return True.""",
    ),
    "gd-wildcard-parens": dict(
        restate="""A string of '(' and ')' also has wildcards '*' that can be '(', ')' or nothing. **In:** the string. **Out:** True if some choice of the wildcards makes the parentheses balanced.

Tiny example: "(*" is balanced if the star is ')'.""",
        brute="""Try every replacement of every star (3 choices each) and check the result with a counter.

With k stars that's 3^k strings. For 100 characters, 3^100 is about 5 x 10^47. Impossible.

In code:

```python
class Solution:
    def can_balance(self, s: str) -> bool:
        stars = [i for i, ch in enumerate(s) if ch == "*"]
        for choice in product(["(", ")", ""], repeat=len(stars)):  # 3 choices per star
            t = list(s)
            for i, ch in zip(stars, choice):
                t[i] = ch
            depth = 0
            ok = True
            for ch in "".join(t):
                depth += 1 if ch == "(" else -1
                if depth < 0:  # closed something that was never opened
                    ok = False
                    break
            if ok and depth == 0:
                return True
        return False
```""",
        insight="""For plain parentheses you'd keep one counter of open brackets. With stars, the counter could be many values at once, but they always form a **range** `[lo, hi]`. Track just the two ends:

- '(' : both go up. ')' : both go down. '*' : lo down, hi up.
- If `hi < 0`, even making every star '(' fails: return False.
- Clamp `lo` at 0, because a negative count is never legal (some star should have been empty instead).
- At the end, balanced if `lo == 0`.

It's a greedy "running state" scan like the lesson template, with two numbers instead of one.""",
        trace="""Example 1: s = "(*))".

| ch | lo | hi | note |
| --- | --- | --- | --- |
| ( | 1 | 1 | |
| * | 0 | 2 | |
| ) | -1 then clamp 0 | 1 | |
| ) | -1 then clamp 0 | 0 | hi not negative |

End: lo == 0, return True.""",
    ),
    "gd-rating-treats": dict(
        restate="""Kids stand in a line with scores. Everyone gets at least one treat, and a kid with a higher score than a neighbor must get more than that neighbor. **In:** scores. **Out:** the fewest total treats.

Tiny example: [1, 2]: give [1, 2], total 3.""",
        brute="""Start everyone at 1 and keep fixing violations (raise a kid who should have more than a neighbor) until nothing changes.

Each sweep is O(n) and a long decreasing run needs up to n sweeps, so O(n^2). With 2 x 10^4 kids that's 4 x 10^8 steps. Too slow.

In code:

```python
class Solution:
    def fewest_treats(self, ratings: List[int]) -> int:
        n = len(ratings)
        treats = [1] * n
        changed = True
        while changed:  # keep sweeping until nothing is wrong
            changed = False
            for i in range(n):
                for j in (i - 1, i + 1):  # left and right neighbor
                    if 0 <= j < n and ratings[i] > ratings[j] and treats[i] <= treats[j]:
                        treats[i] = treats[j] + 1
                        changed = True
        return sum(treats)
```""",
        insight="""Each kid has two separate rules: one about the left neighbor and one about the right. Solve them separately and combine:

1. Left to right: if I beat my left neighbor, I need left + 1.
2. Right to left: if I beat my right neighbor, I need right + 1, but keep the bigger of the two requirements (max).

Each pass is a greedy scan giving the least amount the rule forces. Using max keeps both rules true without adding extra.""",
        trace="""Example 1: ratings = [3, 1, 4]. Start treats = [1, 1, 1].

Left to right:
1. i = 1: 1 > 3? no. treats = [1, 1, 1].
2. i = 2: 4 > 1? yes, treats[2] = 2. treats = [1, 1, 2].

Right to left:
3. i = 1: 1 > 4? no.
4. i = 0: 3 > 1? yes, treats[0] = max(1, 1 + 1) = 2. treats = [2, 1, 2].

Sum = 5.""",
    ),
}

CHUNK_PARTS = {
    "gd-snack-kids": [
        (2, "The method signature the judge calls: two lists, returns an int."),
        (2, "Sort both lists in place, smallest first. Now the least greedy kid and the smallest snack sit at index 0, so the greedy choice is always at the front."),
        (1, "`kid` points at the least greedy kid who is still unhappy. Because kids are served in order, it also equals the number of happy kids so far."),
        (3, "Offer each snack, smallest first. If there are kids left (`kid < len(greed)`, checked first so we never index past the end) and the snack is big enough, that kid is happy and we move to the next. If it's too small, we do nothing: the snack is useless for every greedier kid too."),
        (1, "The count of happy kids."),
    ],
    "gd-upswing-trades": [
        (3, "Signature, then `profit = 0`: if prices never rise we make nothing."),
        (3, "Walk over neighboring day pairs (start at 1 so `d - 1` exists). Whenever today is higher than yesterday, collect the rise as if we bought yesterday and sold today. Back-to-back rises add up to one long trade, so nothing is lost."),
        (1, "The sum of all upward steps is the best possible profit."),
    ],
    "gd-hop-to-end": [
        (3, "Signature, then `farthest = 0`: standing on index 0, that's the only place we know we can reach."),
        (3, "Scan indexes in order. `enumerate` gives the index `i` and its jump limit `step`. If `i` is beyond `farthest`, no jump sequence reaches it, and the end is at or after it: return False."),
        (1, "`i` is reachable, so from it we could reach `i + step`. Keep only the best reach. This one line is the whole greedy idea."),
        (1, "We never got stuck, so the last index is reachable."),
    ],
    "gd-fewest-hops": [
        (5, "Three counters: `hops` taken so far, `cur_end` = last index reachable with that many hops (0 at the start), and `farthest` = best reach with one more hop."),
        (2, "Scan every index except the last (once you're on the last index you never jump again; including it would count an extra hop). Each index can extend the next round's reach."),
        (3, "When `i` reaches `cur_end`, we've seen every square reachable in the current round, so another hop is forced. Count it and extend the round to `farthest`. We never decide where to land, only how far the next round goes."),
        (1, "The number of rounds needed."),
    ],
    "gd-fuel-loop": [
        (2, "Method signature."),
        (2, "If the circle needs more fuel than exists in total, no start works."),
        (2, "`tank` = fuel for the current candidate start, `start` = that candidate."),
        (2, "Drive stop by stop. At stop `i` we fill up `gas[i]` and pay `cost[i]` for the next leg, so the tank changes by the difference."),
        (3, "Ran dry: the current start fails, and so does every stop up to `i` (they'd arrive with no more fuel than we had). Try `i + 1` next with an empty tank."),
        (1, "Because the total is enough, the last surviving candidate is the answer."),
    ],
    "gd-letter-chunks": [
        (3, "Signature, then a dict comprehension mapping each letter to its last index (later positions overwrite earlier ones)."),
        (3, "`sizes` collects answers. `start` is where the current piece begins; `end` is the smallest index the piece must reach so far."),
        (2, "For each character, the piece must include that letter's last copy, so push `end` out if needed (max never shrinks it)."),
        (3, "When `i` equals `end`, every letter in this piece has finished appearing. Cut: record the length `end - start + 1` (inclusive, hence + 1) and start the next piece right after."),
        (1, "Piece lengths in order."),
    ],
    "gd-merge-to-target": [
        (3, "Signature, then `matched`: a set of positions (0, 1, 2) where some safe triple equals the target."),
        (2, "Look at each triple and keep it only if none of its values exceeds the target. A bigger value would be stuck forever, since max never decreases."),
        (3, "For a safe triple, note every position where it equals the target exactly."),
        (1, "Merging all safe triples hits the target exactly when each of the three positions was matched by someone."),
    ],
    "gd-consecutive-runs": [
        (2, "Method signature."),
        (2, "If the number of cards isn't a multiple of the group size, there's no way to split them evenly."),
        (1, "`Counter` maps each value to how many cards have it, and returns 0 for missing values instead of raising an error."),
        (4, "Visit distinct values from smallest to largest (`sorted` makes a separate list, so editing counts inside the loop is safe). `need` = copies of `low` still unused; each must start its own run. If none are left (used inside earlier runs), skip."),
        (4, "Build `need` runs at once: every value from `low` to `low + group_size - 1` must have at least `need` copies. If not, fail; otherwise use them up."),
        (1, "Every card found a run."),
    ],
    "gd-wildcard-parens": [
        (4, "Signature, then `lo` and `hi`: the fewest and the most open brackets we could have, given the star choices so far."),
        (1, "Read characters left to right."),
        (3, "A real '(' adds one open bracket in every scenario."),
        (3, "A real ')' closes one in every scenario."),
        (3, "A star could close one (lo goes down), open one (hi goes up), or be empty, so the range widens."),
        (3, "If even the most-open scenario is negative, there are too many ')' already: fail. Then clamp `lo` at 0, because a negative count isn't legal; the scenario where a star was empty takes its place."),
        (1, "Every count between `lo` and `hi` is possible, so a final count of 0 is possible exactly when `lo` is 0."),
    ],
    "gd-rating-treats": [
        (4, "Signature, `n` students, and everyone starts with the minimum of 1 treat."),
        (3, "Left-to-right pass for the left-neighbor rule: if I beat my left neighbor, I get exactly one more than them, the least the rule allows."),
        (3, "Right-to-left pass (from `n - 2` down to 0) for the right-neighbor rule. Use `max` so the left rule from the first pass stays satisfied without handing out extra."),
        (1, "Add everything up."),
    ],
}

GUIDED = {
    "gd-fewest-hops": [
        dict(kind="mcq", q="With 1 hop from index 0 you can reach indexes 1 to nums[0]. What do the squares reachable with exactly k hops look like?",
             options=["Random scattered indexes", "One contiguous block of indexes", "Only even indexes", "A single index"],
             answer=1, explain="Jumps can be any length up to the limit, so each round reaches a solid block, just like the jump game's `farthest` idea."),
        dict(kind="mcq", q="You are scanning and `i` reaches `cur_end`, the end of the current round's block. What must happen?",
             options=["Return the answer", "Take one more hop and extend the round to `farthest`", "Reset farthest to 0", "Move i back to 0"],
             answer=1, explain="Everything reachable in this round has been seen. To go further you need another hop, and the best the next round can reach is `farthest`."),
        dict(kind="mcq", q="Why does the loop run over `range(len(nums) - 1)` instead of `range(len(nums))`?",
             options=["To avoid an IndexError", "Once you stand on the last index you never hop again; looping there could count one extra hop", "It's faster", "No reason"],
             answer=1, explain="If `cur_end` happened to equal the last index, the loop would count a hop from the finish line."),
        dict(kind="fill", q="Fill in the round change.",
             code="for i in range(len(nums) - 1):\n    farthest = max(farthest, i + nums[i])\n    if i == ___:\n        hops += 1\n        cur_end = ___",
             blanks=["cur_end", "farthest"], explain="When the scan reaches the end of a round, count a hop and extend the round to the best reach found."),
    ],
    "gd-fuel-loop": [
        dict(kind="mcq", q="Total gas is 10 and total cost is 12. What is the answer?",
             options=["0", "The stop with the most gas", "-1", "Depends on the order"],
             answer=2, explain="No start can create fuel out of nothing. If the whole loop costs more than all the fuel, every start fails."),
        dict(kind="mcq", q="Starting from stop 2, the tank first goes negative while leaving stop 5. Which stop should you try next?",
             options=["3", "5", "6", "0"],
             answer=2, explain="Stops 2 to 5 all fail: you arrived at 3, 4 and 5 with a tank of 0 or more and still ran dry, so starting there with 0 is no better. Next candidate is 6."),
        dict(kind="fill", q="Fill in the reset.",
             code="tank += gas[i] - cost[i]\nif tank < 0:\n    start = ___\n    tank = ___",
             blanks=["i + 1|i+1", "0"], explain="Jump the start past the failing stretch and begin with an empty tank."),
    ],
    "gd-letter-chunks": [
        dict(kind="mcq", q="The current piece contains the letter 'c', whose last appearance is index 9. What does that tell you?",
             options=["Cut right now", "The piece must extend at least to index 9", "'c' must be moved", "Nothing"],
             answer=1, explain="Every copy of 'c' must be in the same piece, so the piece can't end before index 9."),
        dict(kind="mcq", q="What should you compute before the main scan?",
             options=["A sorted copy of s", "The last index of each letter", "The count of each letter", "The first index of each letter"],
             answer=1, explain="Last indexes tell you how far each letter forces the piece to stretch."),
        dict(kind="fill", q="Fill in the scan.",
             code="for i, ch in enumerate(s):\n    end = max(end, ___)\n    if i == end:\n        sizes.append(end - start + 1)\n        start = ___",
             blanks=["last[ch]", "i + 1|i+1"], explain="Stretch end to cover ch's last copy; when i reaches end, record the piece and start the next one after it."),
    ],
    "gd-merge-to-target": [
        dict(kind="mcq", q="Target is [3, 4, 2]. Can the triple [5, 1, 1] ever be used?",
             options=["Yes, merge it first", "No: its 5 would push the first spot above 3 forever", "Only if merged last", "Yes, max will fix it"],
             answer=1, explain="max never decreases a value. Once a spot is 5, it can't come back to 3."),
        dict(kind="mcq", q="A triple has every value at or below the target. Is it ever harmful to merge it in?",
             options=["Yes, always", "No, it can't push any spot past the target", "Only if it has a 0", "Only if it equals the target"],
             answer=1, explain="Its values are all within the target, so merging it never overshoots. Merging every safe triple is safe."),
        dict(kind="fill", q="Fill in the check for a safe triple and the match.",
             code="if t[0] <= target[0] and t[1] <= target[1] and t[2] ___ target[2]:\n    for k in range(3):\n        if t[k] == target[k]:\n            matched.___(k)",
             blanks=["<=", "add"], explain="Safe means no value above the target; then record every exact match position in the set."),
    ],
    "gd-consecutive-runs": [
        dict(kind="mcq", q="The smallest card left is 4 and group size is 3. Which run must it be part of?",
             options=["2, 3, 4", "3, 4, 5", "4, 5, 6", "Any of these"],
             answer=2, explain="There are no cards smaller than 4, so 4 can only be the first card of a run: 4, 5, 6."),
        dict(kind="mcq", q="There are 2 copies of the smallest value 4 (group size 3). What do you need?",
             options=["One copy each of 5 and 6", "At least two copies each of 5 and 6", "Two copies of 4 only", "Nothing more"],
             answer=1, explain="Each copy of 4 starts its own run, so you need two runs 4, 5, 6."),
        dict(kind="fill", q="Fill in the run-building loop.",
             code="for v in range(low, low + ___):\n    if count[v] < need:\n        return False\n    count[v] ___ need",
             blanks=["group_size", "-="], explain="The run covers group_size values; each must have enough copies, which we then use up."),
    ],
    "gd-wildcard-parens": [
        dict(kind="mcq", q="Why track two numbers `lo` and `hi` instead of one open-bracket counter?",
             options=["For speed", "Each star could be '(', ')' or empty, so the open count can be a whole range of values", "To count stars", "Python needs it"],
             answer=1, explain="Different star choices lead to different counts. They always form a range, so its two ends describe all of them."),
        dict(kind="mcq", q="After a ')', `hi` becomes -1. What does that mean?",
             options=["Clamp it to 0", "Even with every star as '(', there are too many ')': return False", "Keep going", "Swap lo and hi"],
             answer=1, explain="hi is the most open brackets possible. If even that is negative, no choice can fix the prefix."),
        dict(kind="mcq", q="After a star, `lo` becomes -1 but `hi` is 1. What do you do with lo?",
             options=["Return False", "Set lo to 0", "Set lo to hi", "Leave it at -1"],
             answer=1, explain="A negative count is never legal. That scenario is replaced by one where the star was empty, so the smallest legal count is 0."),
        dict(kind="fill", q="Fill in the end of the loop body and the return.",
             code="    if hi < 0:\n        return False\n    lo = ___(lo, 0)\nreturn lo == ___",
             blanks=["max", "0"], explain="Clamp lo at 0 each step, and the string can balance when the fewest possible opens is 0."),
    ],
    "gd-rating-treats": [
        dict(kind="mcq", q="Ratings [1, 2, 3, 2, 1]. A single left-to-right pass gives [1, 2, 3, 1, 1]. What's wrong?",
             options=["Nothing", "Index 3 (rating 2) beats its right neighbor (1) but has the same amount", "Index 0 should have 0", "Index 2 has too many"],
             answer=1, explain="One pass only checks left neighbors. A second pass from the right is needed for the right-neighbor rule."),
        dict(kind="mcq", q="In the right-to-left pass, a student who beats their right neighbor already has 3 treats, and right neighbor + 1 is 2. What should they have?",
             options=["2", "3", "5", "4"],
             answer=1, explain="Take max(3, 2) = 3. Both rules are satisfied and nothing extra is handed out."),
        dict(kind="fill", q="Fill in the second pass.",
             code="for i in range(n - 2, -1, -1):\n    if ratings[i] > ratings[i + 1]:\n        treats[i] = ___(treats[i], treats[i + 1] + 1)",
             blanks=["max"], explain="Keep whichever requirement is bigger: the left rule (already stored) or the right rule."),
    ],
}

for _p in PROBLEMS:
    _p["learn"] = dict(LEARN[_p["id"]], chunks=_chunks(_p["solution"], CHUNK_PARTS[_p["id"]]))
    if not _p.get("guided"):
        _p["guided"] = GUIDED[_p["id"]]
