"""Patterns: Stack."""
from lc_helpers import frame, array, stack, hashmap, text, ints, word

# ---------- Visualizer traces ----------

BRACKET_CODE = """def balanced(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    st = []
    for ch in s:
        if ch in pairs:                       # a closer
            if not st or st[-1] != pairs[ch]:
                return False                  # nothing to match, or wrong kind
            st.pop()                          # matched: remove the opener
        else:
            st.append(ch)                     # an opener waits on the stack
    return not st                             # leftovers never got closed"""


def trace_brackets():
    s = list("{[()()]}")
    pairs = {")": "(", "]": "[", "}": "{"}
    st = []
    frames = [frame("Openers wait on the stack. Each closer must match the opener on TOP, the most recent one still open.",
                    array(s, "s"), stack(st, "open brackets"), line=3, vars={"i": "-", "ch": "-", "top": "-"})]
    for i, ch in enumerate(s):
        if ch in pairs:
            top = st[-1] if st else None
            frames.append(frame(f"'{ch}' is a closer. It needs '{pairs[ch]}' on top, and the top is '{top}'. Match, so pop it.",
                                array(s, "s", {"i": i}, highlight=[i], done=list(range(i))), stack(st, "open brackets"),
                                line=8, vars={"i": i, "ch": ch, "top": top}))
            st.pop()
        else:
            st.append(ch)
            frames.append(frame(f"'{ch}' is an opener. Push it; it waits for its closer.",
                                array(s, "s", {"i": i}, highlight=[i], done=list(range(i))), stack(st, "open brackets"),
                                line=10, vars={"i": i, "ch": ch, "top": st[-1]}))
    frames.append(frame("Every character is read and the stack is empty, so every opener was closed in the right order. Return True.",
                        array(s, "s", done=list(range(len(s)))), stack(st, "open brackets"), text("True", "return"),
                        line=11, vars={"i": len(s) - 1, "ch": "-", "top": "-"}))
    return frames


WARM_CODE = """def days_until_warmer(temps):
    answer = [0] * len(temps)
    st = []                                   # indexes still waiting, temps falling
    for i, t in enumerate(temps):
        while st and temps[st[-1]] < t:       # today is warmer than the top
            j = st.pop()
            answer[j] = i - j                 # day j waited i - j days
        st.append(i)                          # today waits for its own warmer day
    return answer"""


def trace_warmer():
    temps = [70, 66, 68, 75, 71, 69, 76]
    answer = [0] * len(temps)
    st = []

    def show(st):
        return [f"{j}: {temps[j]}" for j in st]
    frames = [frame("The stack holds days still waiting for a warmer day. Their temperatures fall from bottom to top (a monotonic stack).",
                    array(temps, "temps"), stack(show(st), "waiting days"), array(answer, "answer"),
                    line=3, vars={"i": "-", "t": "-", "stack": "[]"})]
    for i, t in enumerate(temps):
        frames.append(frame(f"Day {i} is {t} degrees. Compare it with the day on top of the stack.",
                            array(temps, "temps", {"i": i}, highlight=[i]), stack(show(st), "waiting days"), array(answer, "answer"),
                            line=4, vars={"i": i, "t": t, "stack": str(st)}))
        while st and temps[st[-1]] < t:
            j = st.pop()
            answer[j] = i - j
            frames.append(frame(f"{t} is warmer than day {j} ({temps[j]}). Pop day {j}: it waited {i} - {j} = {i - j} day(s).",
                                array(temps, "temps", {"i": i, "j": j}, highlight=[i, j]), stack(show(st), "waiting days"),
                                array(answer, "answer", highlight=[j]), line=7, vars={"i": i, "t": t, "stack": str(st)}))
        st.append(i)
        frames.append(frame(f"Nothing on the stack is colder than {t} any more. Push day {i}; it now waits too.",
                            array(temps, "temps", {"i": i}), stack(show(st), "waiting days"), array(answer, "answer"),
                            line=8, vars={"i": i, "t": t, "stack": str(st)}))
    frames.append(frame("Done. Days left on the stack never got a warmer day, so they keep 0. Each day was pushed once and popped at most once: O(n).",
                        array(temps, "temps"), stack(show(st), "waiting days"), array(answer, "answer"),
                        line=9, vars={"i": len(temps) - 1, "t": "-", "stack": str(st)}))
    return frames


LESSON = dict(
    title="Stack",
    summary="A stack is a pile where you only touch the top: the last thing pushed is the first thing popped. Use it when the most recent unfinished item is the one you must deal with next.",
    signals=[
        "Matching pairs that can **nest**: brackets, tags, `3[ab]` style encodings.",
        "You need to undo or go back to the **most recent** thing (a path with `..`, an editor's backspace).",
        "Expressions: evaluating postfix (reverse Polish) or a calculator with parentheses.",
        "\"Next greater\", \"next smaller\", \"how many days until warmer\": for each item, find the first later item that beats it. That is a **monotonic stack**.",
        "Brute force would scan forward from every item to find its partner (O(n^2)).",
    ],
    idea="""A **stack** is last in, first out (LIFO). In Python a plain list is a perfect stack:

- `st.append(x)` pushes on top, O(1)
- `st.pop()` removes and returns the top, O(1)
- `st[-1]` peeks at the top without removing it
- `if st:` checks it isn't empty (always check before `pop()` or `st[-1]`)

**Why stacks fit nesting:** in `{[()]}`, the bracket that must close first is the one that opened **last**. The stack keeps unfinished things in exactly that order.

**Monotonic stack:** a stack whose values stay sorted (for example, falling from bottom to top). It answers \"for each item, what is the next bigger item?\" in one pass. Items wait on the stack until something bigger arrives; that bigger item pops every smaller item off the top and becomes their answer. Each item is pushed once and popped at most once, so the whole thing is O(n) even with a `while` inside the `for`.""",
    template="""# Matching / nesting
def matched(s):
    st = []                              # unfinished openers, newest on top
    for ch in s:
        if is_opener(ch):
            st.append(ch)                # wait for the matching closer
        else:
            if not st or not fits(st[-1], ch):
                return False             # nothing open, or the wrong kind
            st.pop()                     # the newest opener is now closed
    return not st                        # anything left was never closed


# Monotonic stack: next greater item for every index
def next_greater(nums):
    answer = [-1] * len(nums)            # default when nothing bigger comes
    st = []                              # indexes waiting, values falling
    for i, x in enumerate(nums):
        while st and nums[st[-1]] < x:   # x beats the waiting top
            answer[st.pop()] = x         # so x is its next greater item
        st.append(i)                     # x waits for its own answer
    return answer""",
    example=dict(
        title="Days until a warmer day",
        problem="Temperatures `[70, 66, 68, 75, 71, 69, 76]`. For each day, how many days until a warmer one? (0 if never.)",
        walkthrough="""1. Day 0 (70): stack empty, push. Stack: [0].
2. Day 1 (66): not warmer than 70, push. Stack: [0, 1].
3. Day 2 (68): warmer than 66, pop day 1, answer[1] = 1. Not warmer than 70, push. Stack: [0, 2].
4. Day 3 (75): pops day 2 (answer 1) and day 0 (answer 3). Push. Stack: [3].
5. Day 4 (71), day 5 (69): each is colder than the top, push. Stack: [3, 4, 5].
6. Day 6 (76): pops day 5 (1), day 4 (2), day 3 (3). Push. Stack: [6].
7. Day 6 never gets a warmer day, so it stays 0.

Answer: `[3, 1, 1, 3, 2, 1, 0]`.""",
        visual=1,
    ),
    visuals=[
        dict(title="Bracket matching with a stack", code=BRACKET_CODE, trace=trace_brackets),
        dict(title="Monotonic stack: next warmer day", code=WARM_CODE, trace=trace_warmer),
    ],
    complexity="""- **Push, pop, peek:** O(1) each with a Python list.
- **Matching problems:** O(n) time, O(n) space in the worst case (all openers).
- **Monotonic stack:** O(n) time. The `while` loop looks scary, but each index is pushed once and popped at most once, so the total number of pops over the whole run is at most n. O(n) space.""",
    interview="""Say it like this:

1. "The most recent unfinished item is the one that gets resolved next, so I'll use a stack."
2. For monotonic stacks: "Each element waits on the stack until a bigger one shows up; that one pops it and is its answer. The stack stays decreasing."
3. "Every element is pushed and popped at most once, so it's O(n) time and O(n) space."

Mention the empty-stack check out loud. Interviewers watch for it.""",
    mistakes=[
        "Calling `st.pop()` or `st[-1]` on an empty stack (IndexError). Check `if st` first.",
        "Forgetting the final check: `return not st`. Leftover openers mean the string is NOT balanced.",
        "In a monotonic stack, pushing values when you need distances. Push **indexes**, you can always look up the value.",
        "Using `if` instead of `while` when popping, so only one smaller item gets its answer.",
        "Mixing up the order of operands when popping two values: the first pop is the **right** operand (`b = pop(); a = pop(); a - b`).",
        "Integer division: Python's `//` rounds toward negative infinity. To truncate toward zero use `int(a / b)`.",
    ],
    quiz=[
        dict(q="Which Python operations make a list behave as a stack?",
             options=["`insert(0, x)` and `pop(0)`", "`append(x)` and `pop()`", "`append(x)` and `pop(0)`", "`sort()` and `pop()`"],
             answer=1, explain="Both work on the end of the list, which is O(1). Working at index 0 is O(n) and gives a queue order anyway."),
        dict(q="The string is `\"(]\"`. When you read `]`, the top of the stack is `(`. What happens?",
             options=["Pop and continue", "Push `]`", "Return False, the kinds don't match", "Ignore it"],
             answer=2, explain="A closer must match the most recent opener. `(` can only be closed by `)`."),
        dict(q="For \"next greater element\", the stack holds indexes whose values are...",
             options=["Increasing from bottom to top", "Decreasing (or equal) from bottom to top", "Sorted by index only, values random", "All equal"],
             answer=1, explain="A bigger value pops everything smaller off the top, so what remains is decreasing from bottom to top."),
        dict(q="A monotonic stack loop has a `while` inside a `for`. Its time is...",
             options=["O(n^2)", "O(n log n)", "O(n), since each index is pushed and popped at most once", "O(1)"],
             answer=2, explain="Count total pops over the whole run: at most n."),
    ],
    order=["st-bracket-check", "st-next-bigger", "st-warmer-wait", "st-min-tracker", "st-postfix-eval", "st-asteroid-clash",
           "st-path-tidy", "st-decode-repeats", "st-balanced-builder", "st-convoy-count", "st-histogram-rect", "st-calculator"],
)


# ---------- Random test helpers ----------

def _bracket_case(r):
    if r.random() < 0.5:
        # build a balanced string, then maybe break it
        out, st = [], []
        for _ in range(r.randint(1, 8)):
            if st and r.random() < 0.5:
                out.append({"(": ")", "[": "]", "{": "}"}[st.pop()])
            else:
                c = r.choice("([{")
                st.append(c)
                out.append(c)
        while st:
            out.append({"(": ")", "[": "]", "{": "}"}[st.pop()])
        s = "".join(out)
        if r.random() < 0.4 and s:
            k = r.randrange(len(s))
            s = s[:k] + r.choice("()[]{}") + s[k + 1:]
        return [s]
    return [word(r, r.randint(1, 10), "()[]{}")]


def _next_bigger_case(r):
    values = r.sample(range(0, 40), r.randint(1, 12))
    queries = r.sample(values, r.randint(1, len(values)))
    return [queries, values]


def _min_tracker_case(r):
    ops, args, size = ["MinTracker"], [[]], 0
    for _ in range(r.randint(1, 20)):
        choice = r.choice(["push", "push", "pop", "top", "get_min"]) if size else "push"
        ops.append(choice)
        if choice == "push":
            args.append([r.randint(-10, 10)])
            size += 1
        else:
            args.append([])
            if choice == "pop":
                size -= 1
    return [ops, args]


def _postfix_case(r):
    # Build a random expression tree and write it in postfix, avoiding division by zero
    def build(depth):
        if depth == 0 or r.random() < 0.3:
            v = r.randint(-20, 20)
            return [str(v)], v
        lt, lv = build(depth - 1)
        rt, rv = build(depth - 1)
        op = r.choice("+-*/")
        if op == "/" and rv == 0:
            op = "+"
        v = {"+": lv + rv, "-": lv - rv, "*": lv * rv}.get(op) if op != "/" else int(lv / rv)
        return lt + rt + [op], v
    return [build(r.randint(0, 3))[0]]


def _asteroid_case(r):
    return [[r.choice([-1, 1]) * r.randint(1, 6) for _ in range(r.randint(1, 12))]]


def _path_case(r):
    parts = [r.choice(["a", "b", "dir", ".", "..", "", "...", "x_1"]) for _ in range(r.randint(0, 8))]
    return ["/" + "/".join(parts) + ("/" if r.random() < 0.3 else "")]


def _decode_case(r):
    def build(depth):
        out = ""
        for _ in range(r.randint(1, 3)):
            if depth > 0 and r.random() < 0.5:
                out += str(r.randint(1, 4)) + "[" + build(depth - 1) + "]"
            else:
                out += word(r, r.randint(1, 3), "abc")
        return out
    return [build(r.randint(0, 3))]


def _convoy_case(r):
    target = r.randint(5, 40)
    n = r.randint(1, min(8, target))
    position = r.sample(range(0, target), n)
    speed = [r.randint(1, 6) for _ in range(n)]
    return [target, position, speed]


def _calc_case(r):
    def expr(depth):
        terms = []
        for k in range(r.randint(1, 3)):
            if depth > 0 and r.random() < 0.35:
                t = "(" + expr(depth - 1) + ")"
            else:
                t = str(r.randint(0, 30))
            if k == 0 and r.random() < 0.25:
                t = "-" + t
            terms.append(t)
        out = terms[0]
        for t in terms[1:]:
            out += r.choice([" + ", " - ", "+", "-"]) + t
        return out
    return [expr(r.randint(0, 3))]


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="st-bracket-check",
        title="Do the Brackets Close Properly?",
        difficulty="Easy",
        tags=["Stack", "String"],
        statement="""A config file uses three kinds of brackets: `()`, `[]` and `{}`. Given a string `s` made only of these six characters, return `True` if it is **balanced** and `False` otherwise.

Balanced means every opening bracket is closed by the same kind of bracket, brackets close in the right order (the most recently opened one closes first), and no closing bracket appears without an open one to match.""",
        fn="balanced",
        params=[("s", "str")],
        ret="bool",
        examples=[
            dict(args=["{[()()]}"], explain="Every bracket closes the most recent open one of its kind."),
            dict(args=["([)]"], explain="`)` arrives while `[` is the most recent open bracket, so False."),
            dict(args=["(("], explain="Two brackets are opened and never closed: False."),
        ],
        constraints=["1 <= len(s) <= 10^4", "`s` contains only `()[]{}`."],
        hints=[
            "When you see a closing bracket, which opening bracket must it match?",
            "It must match the most recently opened bracket that is still open. \"Most recent\" means a stack.",
            "Push openers. On a closer, the stack must be non-empty and its top must be the matching opener; pop it. At the end the stack must be empty.",
        ],
        solution="""class Solution:
    def balanced(self, s: str) -> bool:
        pairs = {")": "(", "]": "[", "}": "{"}
        st = []
        for ch in s:
            if ch in pairs:
                if not st or st[-1] != pairs[ch]:
                    return False
                st.pop()
            else:
                st.append(ch)
        return not st
""",
        walkthrough=[
            ["pairs = {\")\": \"(\", \"]\": \"[\", \"}\": \"{\"}", "A dict from each closer to the opener it needs. `ch in pairs` also tells us if `ch` is a closer."],
            ["st = []", "The stack of brackets that are open and still waiting to be closed. The top (`st[-1]`) is the newest."],
            ["for ch in s:", "Read the brackets left to right."],
            ["if ch in pairs:", "It's a closer."],
            ["if not st or st[-1] != pairs[ch]: return False", "Fail if nothing is open (`not st`, which also prevents an IndexError) or the newest open bracket is the wrong kind."],
            ["st.pop()", "It matched, so that opener is now closed."],
            ["else: st.append(ch)", "It's an opener. Push it and let it wait."],
            ["return not st", "An empty stack means everything was closed. `not []` is True; a leftover opener makes it False."],
        ],
        approach="Push each opener. Each closer must match the opener on top of the stack, which is popped. Balanced if no mismatch happened and the stack ends empty.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=["("], note="single opener"),
            dict(args=[")"], note="single closer with nothing open"),
            dict(args=["()"], note="one simple pair"),
            dict(args=["()[]{}"], note="pairs side by side"),
            dict(args=["{[]}"], note="nested pairs"),
            dict(args=["(]"], note="wrong kind of closer"),
            dict(args=["())"], note="extra closer at the end"),
            dict(args=["]["], note="closer before its opener"),
            dict(args=["((((((()))))))"], note="deep nesting"),
            dict(args=["{[(])}"], note="crossed nesting"),
        ],
        gen=_bracket_case,
        brute="""class Solution:
    def balanced(self, s):
        prev = None
        while prev != s:
            prev = s
            s = s.replace("()", "").replace("[]", "").replace("{}", "")
        return s == ""
""",
        guided=[
            dict(kind="mcq", q="You read a closing `]`. Which opening bracket must it match?",
                 options=["The first bracket in the string", "Any `[` anywhere before it", "The most recently opened bracket that is still open", "The next bracket after it"],
                 answer=2, explain="Brackets nest, so the newest open bracket must close first. Last in, first out is exactly a stack."),
            dict(kind="mcq", q="You finish reading the string and the stack still holds `[\"(\"]`. Balanced?",
                 options=["Yes, no mismatch happened", "No, an opener was never closed", "Only if the string is short", "It depends on the other brackets"],
                 answer=1, explain="Leftovers on the stack are openers with no closer, so return False. That's why the last line is `return not st`."),
            dict(kind="fill", q="Fill in the closer check.",
                 code="if not st or st[-1] != ___[ch]:\n    return False\nst.___()",
                 blanks=["pairs", "pop"], explain="Look up the opener this closer needs and compare with the top. If it fits, pop it."),
        ],
        mistake_hints={"IndexError": "You read st[-1] or called pop() on an empty stack. Check `not st` first: a closer with nothing open means False.",
                       "wrong": "Remember the final check: leftover openers mean not balanced (`return not st`)."},
    ),
    dict(
        id="st-next-bigger",
        title="Next Higher Price on the List",
        difficulty="Easy",
        tags=["Stack", "Monotonic Stack", "Hash Map"],
        statement="""`values` is a list of **distinct** prices. `queries` is a list of distinct prices that all appear somewhere in `values`.

For each price `q` in `queries`, find where `q` sits in `values` and look to its right for the first price that is **bigger** than `q`. Report that price, or `-1` if no bigger price comes after it. Return the answers in the order of `queries`.""",
        fn="next_bigger",
        params=[("queries", "List[int]"), ("values", "List[int]")],
        ret="List[int]",
        examples=[
            dict(args=[[3, 8, 5], [5, 3, 9, 8, 2]], explain="After 3 the first bigger price is 9. Nothing after 8 is bigger: -1. After 5 comes 3 (smaller) then 9."),
            dict(args=[[1, 4], [1, 4, 2]], explain="After 1 comes 4. Nothing after 4 is bigger: [4, -1]."),
        ],
        constraints=["1 <= len(queries) <= len(values) <= 1000", "0 <= values[i] <= 10^4", "All values are distinct; every query is in `values`."],
        hints=[
            "Brute force: for each query, find it and scan right. That's O(n * m). Can you compute the answer for **every** value in one pass?",
            "Walk through `values`. Keep a stack of values that are still waiting for something bigger.",
            "When a new value is bigger than the top of the stack, it is the answer for that top. Pop and record in a dict, and repeat.",
            "Values still on the stack at the end never found anything bigger: -1. Then answer each query from the dict.",
        ],
        solution="""class Solution:
    def next_bigger(self, queries: List[int], values: List[int]) -> List[int]:
        answer = {}
        st = []
        for x in values:
            while st and st[-1] < x:
                answer[st.pop()] = x
            st.append(x)
        return [answer.get(q, -1) for q in queries]
""",
        walkthrough=[
            ["answer = {}", "value -> its next bigger value. Values are distinct, so they can be keys."],
            ["st = []", "Values waiting for a bigger value to appear. They will be in falling order from bottom to top."],
            ["for x in values:", "Scan once, left to right."],
            ["while st and st[-1] < x:", "`x` is bigger than the value on top, so `x` is the FIRST bigger value to its right (anything between them was smaller, or it would have popped the top already)."],
            ["answer[st.pop()] = x", "Pop it and record its answer. Keep going: `x` may answer several waiting values."],
            ["st.append(x)", "Now `x` waits for its own bigger value."],
            ["return [answer.get(q, -1) for q in queries]", "Values never popped have no answer, so `.get(q, -1)` gives -1 for them."],
        ],
        approach="Monotonic stack over `values`: each new value pops every smaller value waiting on the stack and becomes their next bigger value. Store results in a dict, then answer the queries by lookup.",
        complexity=["O(n + m)", "O(n)"],
        tests=[
            dict(args=[[7], [7]], note="single value: nothing after it"),
            dict(args=[[1], [1, 2]], note="answer right after it"),
            dict(args=[[2], [2, 1]], note="only a smaller value after it"),
            dict(args=[[1, 2, 3], [1, 2, 3]], note="increasing list"),
            dict(args=[[3, 2, 1], [3, 2, 1]], note="decreasing list: all -1"),
            dict(args=[[4, 1, 2], [1, 3, 4, 2]], note="queries in a different order"),
            dict(args=[[6, 5], [6, 5, 4, 3, 2, 1, 7]], note="one big value answers many"),
            dict(args=[[0], [0, 10000]], note="smallest and largest values"),
        ],
        gen=_next_bigger_case,
        brute="""class Solution:
    def next_bigger(self, queries, values):
        out = []
        for q in queries:
            i = values.index(q)
            out.append(next((v for v in values[i + 1:] if v > q), -1))
        return out
""",
        guided=[
            dict(kind="mcq", q="You're scanning `values` and the new value `x` is bigger than the top of the stack. What does that mean for the top?",
                 options=["Nothing", "`x` is the top's next bigger value", "The top should be pushed again", "The top's answer is -1"],
                 answer=1, explain="Everything between the top and `x` was smaller than the top (otherwise it would have been popped). So `x` is the first bigger value."),
            dict(kind="mcq", q="Should that check be `if` or `while`?",
                 options=["`if`, one pop per value", "`while`, because `x` might be bigger than several waiting values"],
                 answer=1, explain="In [6, 5, 4, 7], the 7 answers 4, 5 and 6. Keep popping while the top is smaller."),
            dict(kind="fill", q="Fill in the loop.",
                 code="while st and st[-1] ___ x:\n    answer[st.___()] = x\nst.append(x)",
                 blanks=["<", "pop"], explain="Pop every waiting value that `x` beats and record `x` as its answer."),
        ],
        mistake_hints={"wrong": "Use `while`, not `if`: one new value can be the answer for several waiting values. Default to -1 for values never popped.",
                       "TLE": "Scanning right from every query is O(n * m). One pass with a stack answers every value."},
    ),
    dict(
        id="st-warmer-wait",
        title="How Long Until a Warmer Day?",
        difficulty="Medium",
        tags=["Stack", "Monotonic Stack", "Array"],
        statement="""`temps[i]` is the forecast high on day `i`. For each day, return how many days you must wait after it to get a **strictly warmer** day. If no warmer day comes, use `0` for that day.""",
        fn="days_until_warmer",
        params=[("temps", "List[int]")],
        ret="List[int]",
        examples=[
            dict(args=[[70, 66, 68, 75, 71, 69, 76]], explain="Day 0 waits until day 3 (75): 3 days. Day 1 waits 1 day for 68. Day 6 never gets warmer: 0."),
            dict(args=[[50, 50, 50]], explain="Equal is not warmer, so every answer is 0."),
        ],
        constraints=["1 <= len(temps) <= 10^5", "30 <= temps[i] <= 100"],
        hints=[
            "This is \"next greater element\", but the answer is a distance in days.",
            "Keep a stack of days still waiting for a warmer day. Store **indexes**, so you can compute distances.",
            "When today is warmer than the day on top, pop that day and set its answer to `today - that_day`. Repeat, then push today.",
        ],
        solution="""class Solution:
    def days_until_warmer(self, temps: List[int]) -> List[int]:
        answer = [0] * len(temps)
        st = []
        for i, t in enumerate(temps):
            while st and temps[st[-1]] < t:
                j = st.pop()
                answer[j] = i - j
            st.append(i)
        return answer
""",
        walkthrough=[
            ["answer = [0] * len(temps)", "Default 0, which is right for any day that never gets a warmer one."],
            ["st = []", "Indexes of days still waiting. Their temperatures don't increase from bottom to top."],
            ["for i, t in enumerate(temps):", "Day `i` with temperature `t`."],
            ["while st and temps[st[-1]] < t:", "Today is strictly warmer than the waiting day on top. `<` (not `<=`) because equal isn't warmer."],
            ["j = st.pop(); answer[j] = i - j", "Day `j` found its warmer day: today. It waited `i - j` days."],
            ["st.append(i)", "Today joins the waiting days."],
            ["return answer", "Days still on the stack keep 0."],
        ],
        approach="Monotonic stack of indexes. Each day pops all colder waiting days and fills in their wait as the index difference. Every index is pushed and popped at most once.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[60]], note="single day"),
            dict(args=[[60, 61]], note="two days, warmer next"),
            dict(args=[[61, 60]], note="two days, colder next"),
            dict(args=[[30, 40, 50, 60]], note="every day warmer than the last"),
            dict(args=[[90, 80, 70, 60]], note="every day colder: all 0"),
            dict(args=[[70, 70, 71]], note="equal temperatures then a warmer day"),
            dict(args=[[55, 38, 53, 81, 61, 93, 97, 32, 43, 78]], note="mixed values"),
            dict(args=[[100, 30, 30, 30, 100]], note="highest value: equal is not warmer"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 25), 30, 50)],
        brute="""class Solution:
    def days_until_warmer(self, temps):
        out = []
        for i, t in enumerate(temps):
            out.append(next((j - i for j in range(i + 1, len(temps)) if temps[j] > t), 0))
        return out
""",
        guided=[
            dict(kind="mcq", q="Should the stack hold temperatures or day indexes?",
                 options=["Temperatures, since we compare them", "Indexes, since the answer is a distance and `temps[i]` gives the temperature anyway"],
                 answer=1, explain="With an index you can get both the temperature (`temps[j]`) and the distance (`i - j`)."),
            dict(kind="mcq", q="Today is 72 and the top of the stack is a 72 degree day. Pop it?",
                 options=["Yes", "No, equal is not strictly warmer"],
                 answer=1, explain="Use `<` in the comparison. That day keeps waiting for something above 72."),
            dict(kind="fill", q="Fill in the pop.",
                 code="while st and temps[st[-1]] < t:\n    j = st.pop()\n    answer[j] = ___",
                 blanks=["i - j|i-j"], explain="Day j waited from j until today, i."),
        ],
        mistake_hints={"wrong": "Store indexes on the stack and use a strict `<` so equal temperatures don't count as warmer.",
                       "TLE": "Scanning forward from every day is O(n^2). The monotonic stack does it in O(n)."},
    ),
    dict(
        id="st-min-tracker",
        title="A Stack That Knows Its Minimum",
        difficulty="Medium",
        tags=["Stack", "Design"],
        statement="""Design a class `MinTracker`, a stack of integers that can also report its smallest value instantly.

- `MinTracker()` creates an empty stack.
- `push(val)` puts `val` on top.
- `pop()` removes the top value (returns nothing).
- `top()` returns the top value.
- `get_min()` returns the smallest value currently in the stack.

Every method must run in O(1) time. `pop`, `top` and `get_min` are only called when the stack is not empty.

**Input format:** two lists. The first holds method names, the second the arguments for each call. The output is the list of return values (`None` for the constructor, `push` and `pop`).""",
        design="MinTracker",
        starter="""class MinTracker:

    def __init__(self):


    def push(self, val: int) -> None:


    def pop(self) -> None:


    def top(self) -> int:


    def get_min(self) -> int:

""",
        examples=[
            dict(args=[["MinTracker", "push", "push", "push", "get_min", "pop", "top", "get_min"],
                       [[], [4], [1], [6], [], [], [], []]],
                 explain="After pushing 4, 1, 6 the minimum is 1. Popping 6 leaves top 1 and minimum 1."),
            dict(args=[["MinTracker", "push", "push", "get_min", "pop", "get_min"],
                       [[], [2], [-3], [], [], []]],
                 explain="The minimum is -3 until it is popped, then it goes back to 2."),
        ],
        constraints=["-2^31 <= val <= 2^31 - 1", "At most 3 * 10^4 calls in total.", "pop, top and get_min are called only on a non-empty stack."],
        hints=[
            "Keeping one `self.min` variable breaks when the minimum is popped: what is the new minimum?",
            "The minimum only depends on what is below each item. Could each item remember the minimum at the moment it was pushed?",
            "Store pairs `(val, min_so_far)` on one stack, or keep a second stack of minimums that is pushed and popped alongside the main one.",
        ],
        solution="""class MinTracker:

    def __init__(self):
        self.items = []

    def push(self, val: int) -> None:
        current = min(val, self.items[-1][1]) if self.items else val
        self.items.append((val, current))

    def pop(self) -> None:
        self.items.pop()

    def top(self) -> int:
        return self.items[-1][0]

    def get_min(self) -> int:
        return self.items[-1][1]
""",
        walkthrough=[
            ["self.items = []", "One stack of pairs: (value, smallest value from the bottom up to and including this one)."],
            ["current = min(val, self.items[-1][1]) if self.items else val", "The new minimum is the smaller of `val` and the minimum stored with the item below. On an empty stack it's just `val`."],
            ["self.items.append((val, current))", "Each item carries a snapshot of the minimum at its level."],
            ["def pop(self): self.items.pop()", "Popping removes the pair. The item below already knows the minimum for the smaller stack, so nothing needs recomputing."],
            ["def top(self): return self.items[-1][0]", "The value part of the top pair."],
            ["def get_min(self): return self.items[-1][1]", "The minimum part of the top pair. O(1)."],
        ],
        approach="Each stack entry stores its value together with the minimum of everything at or below it. Push computes the new minimum from the entry below; pop just discards. All O(1).",
        complexity=["O(1) per call", "O(n)"],
        tests=[
            dict(args=[["MinTracker", "push", "top", "get_min"], [[], [5], [], []]], note="single push"),
            dict(args=[["MinTracker", "push", "push", "push", "get_min", "pop", "get_min"], [[], [0], [0], [0], [], [], []]], note="duplicate minimum: popping one copy keeps the other"),
            dict(args=[["MinTracker", "push", "push", "get_min", "pop", "get_min"], [[], [1], [1], [], [], []]], note="equal values"),
            dict(args=[["MinTracker", "push", "push", "push", "get_min", "pop", "get_min", "pop", "get_min"], [[], [3], [2], [1], [], [], [], [], []]], note="decreasing pushes, min rises after pops"),
            dict(args=[["MinTracker", "push", "push", "push", "get_min", "pop", "get_min"], [[], [1], [2], [3], [], [], []]], note="increasing pushes, min stays"),
            dict(args=[["MinTracker", "push", "pop", "push", "get_min", "top"], [[], [-5], [], [7], [], []]], note="stack empties then refills"),
            dict(args=[["MinTracker", "push", "push", "get_min"], [[], [-2147483648], [2147483647], []]], note="extreme values"),
            dict(args=[["MinTracker", "push", "push", "push", "pop", "top", "get_min"], [[], [-1], [4], [-7], [], [], []]], note="negative values"),
        ],
        gen=_min_tracker_case,
        brute="""class MinTracker:
    def __init__(self):
        self.a = []
    def push(self, val):
        self.a.append(val)
    def pop(self):
        self.a.pop()
    def top(self):
        return self.a[-1]
    def get_min(self):
        return min(self.a)
""",
        mistake_hints={"wrong": "A single min variable breaks when the minimum is popped. Store the minimum-so-far with every item.",
                       "TLE": "Calling min() over the whole stack is O(n) per call. Keep the minimum alongside each item.",
                       "IndexError": "On the first push the stack is empty, so there is no item below to compare with. Handle that case."},
    ),
    dict(
        id="st-postfix-eval",
        title="Evaluate a Postfix Calculation",
        difficulty="Medium",
        tags=["Stack", "Math"],
        statement="""A pocket calculator records calculations in **postfix** order (also called reverse Polish notation): the two numbers come first and the operator comes after them. For example `["4", "2", "-"]` means `4 - 2`, and `["1", "2", "+", "3", "*"]` means `(1 + 2) * 3`.

Given the list `tokens`, return the result as an integer. The operators are `+`, `-`, `*` and `/`. Division **truncates toward zero** (so `-7 / 2` is `-3`). The input is always a valid expression and never divides by zero.""",
        fn="eval_postfix",
        params=[("tokens", "List[str]")],
        ret="int",
        examples=[
            dict(args=[["1", "2", "+", "3", "*"]], explain="1 + 2 = 3, then 3 * 3 = 9."),
            dict(args=[["15", "7", "1", "1", "+", "-", "/"]], explain="1 + 1 = 2, 7 - 2 = 5, 15 / 5 = 3."),
            dict(args=[["-7", "2", "/"]], explain="-3.5 truncated toward zero is -3."),
        ],
        constraints=["1 <= len(tokens) <= 10^4", "Each token is an operator or an integer in [-200, 200].", "All intermediate results fit in a 32-bit integer."],
        hints=[
            "When you see an operator, which two numbers does it apply to?",
            "The two most recent numbers (or results) that haven't been used yet. Most recent means a stack.",
            "Push numbers. On an operator, pop `b` then `a` (in that order!), compute `a op b`, push the result.",
            "Python's `//` rounds down (-7 // 2 is -4). Use `int(a / b)` to truncate toward zero.",
        ],
        solution="""class Solution:
    def eval_postfix(self, tokens: List[str]) -> int:
        st = []
        for tok in tokens:
            if tok in ("+", "-", "*", "/"):
                b = st.pop()
                a = st.pop()
                if tok == "+":
                    st.append(a + b)
                elif tok == "-":
                    st.append(a - b)
                elif tok == "*":
                    st.append(a * b)
                else:
                    st.append(int(a / b))
            else:
                st.append(int(tok))
        return st[-1]
""",
        walkthrough=[
            ["st = []", "Numbers waiting to be used by an operator."],
            ["for tok in tokens:", "Read left to right."],
            ["if tok in (\"+\", \"-\", \"*\", \"/\"):", "Check for an operator first. Note `\"-7\"` is a number, not an operator, because the whole token is compared."],
            ["b = st.pop(); a = st.pop()", "The top is the RIGHT operand, the one below it the LEFT. For `[\"4\", \"2\", \"-\"]`, b = 2 and a = 4, so 4 - 2."],
            ["st.append(a + b) ... a - b ... a * b", "Compute and push the result. It may be an operand for a later operator."],
            ["st.append(int(a / b))", "`a / b` is float division, and `int()` chops off the fraction toward zero. `//` would round -3.5 down to -4."],
            ["else: st.append(int(tok))", "A number token: convert the string to an int and push."],
            ["return st[-1]", "A valid expression leaves exactly one value: the answer."],
        ],
        approach="Scan tokens with a stack. Numbers are pushed; an operator pops two values (right operand first), applies itself, and pushes the result.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[["42"]], note="a single number"),
            dict(args=[["-5"]], note="a single negative number"),
            dict(args=[["3", "4", "-"]], note="operand order for subtraction"),
            dict(args=[["7", "2", "/"]], note="positive division truncates"),
            dict(args=[["7", "-2", "/"]], note="negative result truncates toward zero"),
            dict(args=[["0", "5", "/"]], note="zero divided by a number"),
            dict(args=[["2", "3", "4", "*", "+"]], note="operator applies to a previous result"),
            dict(args=[["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"]], note="long mixed expression"),
        ],
        gen=_postfix_case,
        brute="""class Solution:
    def eval_postfix(self, tokens):
        pos = [len(tokens) - 1]
        def go():
            tok = tokens[pos[0]]
            pos[0] -= 1
            if tok in "+-*/" and len(tok) == 1:
                b = go()
                a = go()
                if tok == "+": return a + b
                if tok == "-": return a - b
                if tok == "*": return a * b
                q = abs(a) // abs(b)
                return q if (a >= 0) == (b > 0) or a == 0 else -q
            return int(tok)
        return go()
""",
        mistake_hints={"wrong": "Pop the right operand first: b = pop(), then a = pop(), and compute a - b or a / b. Use int(a / b) to truncate toward zero.",
                       "ValueError": "You tried int() on an operator. Check for the four operators before converting."},
    ),
    dict(
        id="st-asteroid-clash",
        title="Drones on a Collision Course",
        difficulty="Medium",
        tags=["Stack", "Array", "Simulation"],
        statement="""Drones fly along a single line. `drones[i]` describes drone `i` in left to right order: its absolute value is its size and its sign is its direction (positive flies right, negative flies left). All drones fly at the same speed.

When a right-flying drone meets a left-flying drone, the smaller one is destroyed. If they are the same size, both are destroyed. Drones flying the same direction never meet.

Return the drones that remain after all collisions, in left to right order.""",
        fn="survivors",
        params=[("drones", "List[int]")],
        ret="List[int]",
        examples=[
            dict(args=[[4, 9, -6]], explain="9 meets -6 and wins. 4 and 9 fly the same way: [4, 9]."),
            dict(args=[[3, -3]], explain="Same size, both are destroyed: []."),
            dict(args=[[-2, 5, 1, -7, 4]], explain="-7 beats 1, then beats 5. -2 flies left away from everything and 4 flies right: [-2, -7, 4]."),
        ],
        constraints=["1 <= len(drones) <= 10^4", "-1000 <= drones[i] <= 1000", "drones[i] != 0"],
        hints=[
            "Which pairs can collide? Only a right-flyer that is to the LEFT of a left-flyer.",
            "Process drones left to right and keep the survivors so far on a stack. A new left-flyer can only hit the right-flyers at the top of the stack.",
            "While the top is a right-flyer and the new drone flies left: compare sizes. Pop the smaller top, or destroy the new drone, or destroy both if equal.",
        ],
        solution="""class Solution:
    def survivors(self, drones: List[int]) -> List[int]:
        st = []
        for d in drones:
            alive = True
            while alive and d < 0 and st and st[-1] > 0:
                if st[-1] < -d:
                    st.pop()
                    continue
                if st[-1] == -d:
                    st.pop()
                alive = False
            if alive:
                st.append(d)
        return st
""",
        walkthrough=[
            ["st = []", "Drones that survived so far, left to right. The top is the rightmost survivor."],
            ["for d in drones:", "Bring in the next drone from the left."],
            ["alive = True", "Whether this new drone is still flying."],
            ["while alive and d < 0 and st and st[-1] > 0:", "A collision happens only when the new drone flies left (`d < 0`) and the top survivor flies right (`st[-1] > 0`)."],
            ["if st[-1] < -d: st.pop(); continue", "The top is smaller, so it's destroyed. The new drone keeps flying and may hit the next one down."],
            ["if st[-1] == -d: st.pop()", "Equal sizes: the top is destroyed..."],
            ["alive = False", "...and in both the equal case and the top-is-bigger case, the new drone is destroyed too."],
            ["if alive: st.append(d)", "It survived every collision (or never had one), so it joins the survivors."],
            ["return st", "The stack is already in left to right order."],
        ],
        approach="Stack of survivors. Each left-flying newcomer fights the right-flyers on top of the stack until it is destroyed or no right-flyer is left to hit.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[5]], note="single drone"),
            dict(args=[[-1, 1]], note="flying apart: no collision"),
            dict(args=[[1, -1]], note="equal sizes destroy each other"),
            dict(args=[[1, 2, 3]], note="all fly right"),
            dict(args=[[-3, -2, -1]], note="all fly left"),
            dict(args=[[1, 2, -5]], note="one big drone destroys several"),
            dict(args=[[10, 2, -5]], note="left-flyer wins one fight then loses"),
            dict(args=[[2, 2, -2, -2]], note="pairs of equal sizes"),
            dict(args=[[1, -2, -2, -2]], note="left-flyers after the fight keep going"),
        ],
        gen=_asteroid_case,
        brute="""class Solution:
    def survivors(self, drones):
        a = list(drones)
        changed = True
        while changed:
            changed = False
            for i in range(len(a) - 1):
                if a[i] > 0 and a[i + 1] < 0:
                    if a[i] > -a[i + 1]:
                        a = a[:i + 1] + a[i + 2:]
                    elif a[i] < -a[i + 1]:
                        a = a[:i] + a[i + 1:]
                    else:
                        a = a[:i] + a[i + 2:]
                    changed = True
                    break
        return a
""",
        mistake_hints={"wrong": "Only a right-flyer on the stack (positive) and a new left-flyer (negative) collide. Handle three outcomes: top smaller, equal, top bigger.",
                       "IndexError": "Check `st` is not empty before reading st[-1] in the loop condition."},
    ),
    dict(
        id="st-path-tidy",
        title="Tidy Up a Folder Path",
        difficulty="Medium",
        tags=["Stack", "String"],
        statement="""You get an absolute folder path `path` in a Unix-style file system (it starts with `/`). Return the tidy, **canonical** version of it:

- `.` means the current folder, so it can be dropped.
- `..` means go up to the parent folder. Going up from the root `/` stays at the root.
- Several slashes in a row act like one slash.
- Any other name, including `...`, is a normal folder name.

The canonical path starts with a single `/`, has exactly one `/` between folder names, and does not end with `/` (unless it is just the root `/`).""",
        fn="tidy_path",
        params=[("path", "str")],
        ret="str",
        examples=[
            dict(args=["/home//data/./reports/"], explain="Double slash and `.` disappear, and the trailing slash goes: \"/home/data/reports\"."),
            dict(args=["/a/b/../../c"], explain="Into a, into b, back up twice to the root, then into c: \"/c\"."),
            dict(args=["/../.."], explain="You can't go above the root: \"/\"."),
        ],
        constraints=["1 <= len(path) <= 3000", "`path` has letters, digits, `.`, `/` and `_`.", "`path` starts with `/`."],
        hints=[
            "Split the path on `/`. What pieces do you get, and which ones matter?",
            "Empty pieces (from `//` or the ends) and `.` do nothing. `..` undoes the most recent folder: most recent means stack.",
            "Push normal names. On `..`, pop if the stack is not empty. At the end, join with `/` and put `/` in front.",
        ],
        solution="""class Solution:
    def tidy_path(self, path: str) -> str:
        st = []
        for part in path.split("/"):
            if part == "" or part == ".":
                continue
            if part == "..":
                if st:
                    st.pop()
            else:
                st.append(part)
        return "/" + "/".join(st)
""",
        walkthrough=[
            ["st = []", "The folders we are currently inside, from the root down."],
            ["for part in path.split(\"/\"):", "`\"/a//b/\".split(\"/\")` gives `['', 'a', '', 'b', '']`. Each piece is a name, an empty string, `.` or `..`."],
            ["if part == \"\" or part == \".\": continue", "Empty pieces come from repeated or edge slashes, and `.` means stay. Both are skipped."],
            ["if part == \"..\": if st: st.pop()", "Go up one folder by removing the most recent one. At the root (empty stack) there's nothing to remove."],
            ["else: st.append(part)", "A real folder name, including odd ones like `...`. Go into it."],
            ["return \"/\" + \"/\".join(st)", "Join the folders with single slashes and add the leading slash. An empty stack gives just \"/\"."],
        ],
        approach="Split on `/`, skip empty pieces and `.`, pop on `..`, push everything else. Join what's left.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=["/"], note="just the root"),
            dict(args=["//"], note="only slashes"),
            dict(args=["/.."], note="up from the root stays at the root"),
            dict(args=["/a/"], note="trailing slash"),
            dict(args=["/..."], note="three dots is a normal name"),
            dict(args=["/a/./b/./c/."], note="many single dots"),
            dict(args=["/a/../../b/../c//.//"], note="mix of everything"),
            dict(args=["/x_1/..a/b../"], note="names that contain dots"),
        ],
        gen=_path_case,
        brute="""class Solution:
    def tidy_path(self, path):
        import posixpath
        return "/" + posixpath.normpath(path).lstrip("/")
""",
        mistake_hints={"wrong": "Treat only exactly '.' and '..' specially. '...' and 'a..' are normal names. Remove the trailing slash and keep '/' for the root.",
                       "IndexError": "Popping on '..' at the root: check the stack is not empty first."},
    ),
    dict(
        id="st-decode-repeats",
        title="Expand a Compressed Message",
        difficulty="Medium",
        tags=["Stack", "String", "Recursion"],
        statement="""A message is compressed with the rule `k[text]`, which means `text` repeated `k` times. These can be nested, like `2[a3[b]]`, which expands to `abbbabbb`.

Given a valid compressed string `s`, return the fully expanded message. `k` is always a positive integer (it may have more than one digit), brackets are always well formed, and digits appear only as repeat counts.""",
        fn="expand",
        params=[("s", "str")],
        ret="str",
        examples=[
            dict(args=["3[ab]c"], explain="\"ab\" three times, then \"c\": \"abababc\"."),
            dict(args=["2[x2[yz]]"], explain="Inside first: 2[yz] is \"yzyz\", so x2[yz] is \"xyzyz\", twice: \"xyzyzxyzyz\"."),
            dict(args=["10[q]"], explain="Counts can have several digits: ten q's."),
        ],
        constraints=["1 <= len(s) <= 30", "`s` has lowercase letters, digits and square brackets.", "1 <= k <= 300", "The expanded message has at most 10^4 characters."],
        hints=[
            "The innermost brackets must be expanded first, and when a `]` arrives you need to get back to what you were building before the matching `[`.",
            "Keep the string being built (`cur`) and the number being read (`num`). On `[`, save both on a stack and start fresh.",
            "On `]`, pop the saved `(prev, k)` and set `cur = prev + cur * k`.",
        ],
        solution="""class Solution:
    def expand(self, s: str) -> str:
        st = []
        cur = ""
        num = 0
        for ch in s:
            if ch.isdigit():
                num = num * 10 + int(ch)
            elif ch == "[":
                st.append((cur, num))
                cur, num = "", 0
            elif ch == "]":
                prev, k = st.pop()
                cur = prev + cur * k
            else:
                cur += ch
        return cur
""",
        walkthrough=[
            ["st = []", "Saved states: (text built before a `[`, repeat count for the bracket)."],
            ["cur = \"\"; num = 0", "`cur` is the text at the current bracket level. `num` is the count being read."],
            ["if ch.isdigit(): num = num * 10 + int(ch)", "Build multi-digit numbers: reading '1' then '0' gives 1, then 10."],
            ["elif ch == \"[\": st.append((cur, num))", "Entering a bracket. Save what we had and how many times the inside should repeat."],
            ["cur, num = \"\", 0", "Start fresh for the inside of the bracket."],
            ["elif ch == \"]\": prev, k = st.pop()", "The inside is finished. Get back the outer text and the count."],
            ["cur = prev + cur * k", "`\"ab\" * 3` is \"ababab\". Attach the repeated inside after the outer text. Now we're back at the outer level."],
            ["else: cur += ch", "A plain letter is added to the current level."],
            ["return cur", "After the last character we are at the top level, holding the whole message."],
        ],
        approach="A stack saves the outer text and the repeat count each time a bracket opens. When it closes, pop and combine: outer + inner * k. Nested brackets are handled naturally because the innermost closes first.",
        complexity=["O(length of the output)", "O(length of the output)"],
        tests=[
            dict(args=["a"], note="no brackets"),
            dict(args=["1[a]"], note="repeat once"),
            dict(args=["abc3[d]"], note="letters before a bracket"),
            dict(args=["2[a]2[b]"], note="brackets side by side"),
            dict(args=["3[a2[c]]"], note="nested brackets"),
            dict(args=["2[2[2[z]]]"], note="deep nesting"),
            dict(args=["12[ab]"], note="two digit count"),
            dict(args=["x2[y]x"], note="letters after a bracket"),
        ],
        gen=_decode_case,
        brute="""class Solution:
    def expand(self, s):
        import re
        while "[" in s:
            s = re.sub(r"(\\d+)\\[([a-z]*)\\]", lambda m: m.group(2) * int(m.group(1)), s)
        return s
""",
        mistake_hints={"wrong": "Counts can be more than one digit: num = num * 10 + int(ch). On ']' combine as prev + cur * k.",
                       "ValueError": "Convert only digit characters with int(). Check ch.isdigit() first."},
    ),
    dict(
        id="st-balanced-builder",
        title="All Balanced Bracket Labels",
        difficulty="Medium",
        tags=["Stack", "Backtracking", "Recursion"],
        statement="""A label printer prints strings of brackets. `pair` is a 2-character string: the opening symbol then the closing symbol (like `"()"` or `"[]"`).

Return every **balanced** string that uses exactly `n` opening and `n` closing symbols, in any order. Balanced means that reading left to right, the number of closers never goes above the number of openers, and they are equal at the end.""",
        fn="balanced_labels",
        params=[("n", "int"), ("pair", "str")],
        ret="List[str]",
        compare="unordered",
        examples=[
            dict(args=[3, "()"], explain="The five balanced strings with 3 pairs."),
            dict(args=[1, "[]"], explain="Only \"[]\"."),
        ],
        constraints=["0 <= n <= 7", "`pair` is two different characters."],
        hints=[
            "Build the string one character at a time. At each step, which characters are allowed?",
            "You can add an opener if you have used fewer than `n`. You can add a closer only if more openers than closers are in the string so far.",
            "Write a recursive helper `build(current, opens, closes)`. When the length reaches `2 * n`, save the string.",
        ],
        solution="""class Solution:
    def balanced_labels(self, n: int, pair: str) -> List[str]:
        left_sym, right_sym = pair[0], pair[1]
        result = []

        def build(current, opens, closes):
            if len(current) == 2 * n:
                result.append("".join(current))
                return
            if opens < n:
                current.append(left_sym)
                build(current, opens + 1, closes)
                current.pop()
            if closes < opens:
                current.append(right_sym)
                build(current, opens, closes + 1)
                current.pop()

        build([], 0, 0)
        return result
""",
        walkthrough=[
            ["left_sym, right_sym = pair[0], pair[1]", "The opener and closer symbols."],
            ["result = []", "Finished strings."],
            ["def build(current, opens, closes):", "`current` is a list of characters used as a stack: we append to try a choice and pop to undo it (backtracking)."],
            ["if len(current) == 2 * n: result.append(\"\".join(current)); return", "All 2n characters placed. The rules below guarantee it is balanced, so save a copy as a string."],
            ["if opens < n: current.append(left_sym); build(...); current.pop()", "Try an opener if we still have one left, explore, then undo it so the next choice starts clean."],
            ["if closes < opens: current.append(right_sym); build(...); current.pop()", "A closer is only allowed when it has an unmatched opener before it. This keeps every prefix legal."],
            ["build([], 0, 0); return result", "Start with nothing. For n = 0 the empty string is the one answer."],
        ],
        approach="Backtracking with two counters. Add an opener while some remain; add a closer only while it would close an open one. Every full-length string built this way is balanced, and every balanced string is built exactly once.",
        complexity=["O(4^n / sqrt(n)) strings, each of length 2n", "O(n) recursion depth besides the output"],
        tests=[
            dict(args=[0, "()"], note="n = 0 gives one empty string"),
            dict(args=[1, "()"], note="one pair"),
            dict(args=[2, "()"], note="two pairs"),
            dict(args=[2, "<>"], note="different symbols"),
            dict(args=[4, "()"], note="four pairs"),
            dict(args=[5, "{}"], note="five pairs, curly symbols"),
            dict(args=[6, "()"], note="six pairs"),
            dict(args=[7, "[]"], note="seven pairs"),
            dict(args=[3, "<>"], note="three pairs with angle symbols"),
        ],
        brute="""class Solution:
    def balanced_labels(self, n, pair):
        from itertools import product
        out = []
        for combo in product(pair, repeat=2 * n):
            depth = 0
            ok = True
            for ch in combo:
                depth += 1 if ch == pair[0] else -1
                if depth < 0:
                    ok = False
                    break
            if ok and depth == 0:
                out.append("".join(combo))
        return out
""",
        mistake_hints={"wrong": "Allow a closer only when closes < opens, and an opener only when opens < n. Use the symbols from `pair`, not always '(' and ')'.",
                       "TLE": "Generating all 2^(2n) strings and filtering is slow. Only extend strings that are still legal."},
    ),
    dict(
        id="st-convoy-count",
        title="How Many Convoys Reach the Depot?",
        difficulty="Medium",
        tags=["Stack", "Sorting", "Monotonic Stack"],
        statement="""Trucks drive along a one-lane road toward a depot at mile `target`. Truck `i` starts at mile `position[i]` and drives at a constant `speed[i]` miles per hour. Trucks can't pass each other: a faster truck that catches a slower one ahead slows down and they drive together as one **convoy** at the slower speed.

A truck that catches up exactly at the depot also counts as joining that convoy. A single truck alone is a convoy too.

Return how many convoys arrive at the depot.""",
        fn="convoy_count",
        params=[("target", "int"), ("position", "List[int]"), ("speed", "List[int]")],
        ret="int",
        examples=[
            dict(args=[12, [10, 8, 0, 5, 3], [2, 4, 1, 1, 3]], explain="Trucks at 10 and 8 both need 1 hour: one convoy. The truck at 5 needs 7 hours, and the truck at 3 (3 hours) gets stuck behind it. The truck at 0 needs 12 hours and arrives alone. 3 convoys."),
            dict(args=[10, [3], [3]], explain="One truck, one convoy."),
        ],
        constraints=["1 <= len(position) == len(speed) <= 10^5", "0 <= position[i] < target <= 10^6", "All positions are distinct.", "1 <= speed[i] <= 10^6"],
        hints=[
            "Work out the time each truck would need alone: `(target - position) / speed`.",
            "Look at trucks from the one closest to the depot backward. A truck behind can only catch the convoy directly ahead of it.",
            "If a truck's time is <= the time of the convoy ahead, it joins that convoy. Otherwise it starts a new, slower convoy. Keep the convoy times on a stack.",
        ],
        solution="""class Solution:
    def convoy_count(self, target: int, position: List[int], speed: List[int]) -> int:
        trucks = sorted(zip(position, speed), reverse=True)
        st = []
        for pos, spd in trucks:
            time = (target - pos) / spd
            if not st or time > st[-1]:
                st.append(time)
        return len(st)
""",
        walkthrough=[
            ["trucks = sorted(zip(position, speed), reverse=True)", "`zip` pairs each position with its speed. Sorting by position, largest first, puts the truck nearest the depot first."],
            ["st = []", "Arrival times of the convoys found so far. The top is the convoy directly ahead of the current truck."],
            ["for pos, spd in trucks:", "Go from the front of the road to the back."],
            ["time = (target - pos) / spd", "How long this truck needs alone. Equal fractions give exactly equal floats, so ties are compared correctly."],
            ["if not st or time > st[-1]: st.append(time)", "Slower than the convoy ahead (needs more time), so it can never catch it: a new convoy. If time <= st[-1] it catches up by the depot and joins, so we push nothing. The convoy keeps the slower leader's time."],
            ["return len(st)", "Each time on the stack is one convoy."],
        ],
        approach="Sort trucks from nearest to farthest. A truck joins the convoy ahead if it would arrive no later than it; otherwise it leads a new convoy. The stack of convoy times grows only with strictly larger times.",
        complexity=["O(n log n) for the sort", "O(n)"],
        tests=[
            dict(args=[10, [0], [1]], note="single truck"),
            dict(args=[10, [0, 5], [1, 1]], note="same speed never catch up"),
            dict(args=[10, [0, 5], [2, 1]], note="catches up exactly at the depot"),
            dict(args=[10, [0, 5], [10, 1]], note="fast truck behind catches up early"),
            dict(args=[10, [5, 0], [1, 10]], note="positions not sorted in the input"),
            dict(args=[100, [0, 2, 4], [4, 2, 1]], note="everyone catches the leader: 1 convoy"),
            dict(args=[100, [0, 2, 4], [1, 2, 4]], note="every truck slower than the one ahead"),
            dict(args=[20, [6, 2, 17], [3, 9, 2]], note="a truck catches a convoy made earlier"),
        ],
        gen=_convoy_case,
        brute="""class Solution:
    def convoy_count(self, target, position, speed):
        from fractions import Fraction
        t = [Fraction(target - p, s) for p, s in zip(position, speed)]
        count = 0
        for i in range(len(position)):
            ahead = [t[j] for j in range(len(position)) if position[j] > position[i]]
            if all(a < t[i] for a in ahead):
                count += 1
        return count
""",
        mistake_hints={"wrong": "Sort by position from nearest the depot to farthest. A truck joins the convoy ahead when its time is <= that convoy's time (catching up at the depot counts).",
                       "TypeError": "zip the two lists into pairs before sorting: sorted(zip(position, speed), reverse=True)."},
    ),
    dict(
        id="st-histogram-rect",
        title="Biggest Banner on the Skyline",
        difficulty="Hard",
        tags=["Stack", "Monotonic Stack", "Array"],
        statement="""Buildings stand side by side, each 1 unit wide. `heights[i]` is the height of building `i`. You want to hang the largest possible rectangular banner flat against the buildings: it must sit on the ground, cover a run of **consecutive** buildings, and be no taller than the shortest building it covers.

Return the largest banner area.""",
        fn="largest_banner",
        params=[("heights", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[3, 1, 4, 5, 2, 3]], explain="Buildings 2 and 3 (heights 4 and 5) give 4 * 2 = 8. Using buildings 2 to 5 gives 2 * 4 = 8 as well. Nothing is bigger."),
            dict(args=[[6]], explain="One building: 6 * 1 = 6."),
        ],
        constraints=["1 <= len(heights) <= 10^5", "0 <= heights[i] <= 10^4"],
        hints=[
            "Fix the banner's height to `heights[i]` (building i is the shortest one it covers). How far left and right can it stretch?",
            "It stretches until a building shorter than `heights[i]` on each side. So you need the next smaller building to the left and to the right.",
            "Keep a stack of indexes with increasing heights. When a shorter building arrives at `i`, pop the top: the new top is its left boundary and `i` is its right boundary.",
            "Add a height 0 at the end so every building gets popped.",
        ],
        solution="""class Solution:
    def largest_banner(self, heights: List[int]) -> int:
        st = []
        best = 0
        for i, h in enumerate(heights + [0]):
            while st and heights[st[-1]] > h:
                top = st.pop()
                left = st[-1] if st else -1
                width = i - left - 1
                best = max(best, heights[top] * width)
            st.append(i)
        return best
""",
        walkthrough=[
            ["st = []", "Indexes of buildings with increasing heights from bottom to top. Each one is still waiting for a shorter building on its right."],
            ["for i, h in enumerate(heights + [0]):", "The extra 0 at the end is shorter than everything, so it pops every remaining building and no special cleanup is needed."],
            ["while st and heights[st[-1]] > h:", "Building `i` is shorter than the top, so the top's banner can't extend to `i`. Its right boundary is found."],
            ["top = st.pop()", "We now compute the widest banner whose height is `heights[top]`."],
            ["left = st[-1] if st else -1", "The building now under it on the stack is the nearest shorter building on the left. If the stack is empty, nothing to the left is shorter, so the boundary is -1 (before the start)."],
            ["width = i - left - 1", "The banner covers everything strictly between `left` and `i`."],
            ["best = max(best, heights[top] * width)", "Area = height times width. Keep the largest."],
            ["st.append(i)", "Building `i` now waits for its own right boundary."],
            ["return best", "Every building was popped once, so every possible banner height was considered."],
        ],
        approach="For each building, the widest banner of its height reaches from the nearest shorter building on the left to the nearest shorter building on the right. A monotonic increasing stack finds both boundaries at the moment a building is popped.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[0]], note="single building of height 0"),
            dict(args=[[2, 4]], note="two buildings"),
            dict(args=[[5, 5, 5, 5]], note="all the same height"),
            dict(args=[[1, 2, 3, 4, 5]], note="increasing heights"),
            dict(args=[[5, 4, 3, 2, 1]], note="decreasing heights"),
            dict(args=[[2, 0, 2]], note="a zero splits the skyline"),
            dict(args=[[2, 1, 5, 6, 2, 3]], note="best banner in the middle"),
            dict(args=[[4, 2, 0, 3, 2, 5]], note="zero in the middle and best on the right"),
            dict(args=[[1, 1, 1, 1, 1, 1, 1, 9]], note="tall building vs a wide short banner"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 25), 0, 10)],
        brute="""class Solution:
    def largest_banner(self, heights):
        best = 0
        for i in range(len(heights)):
            low = heights[i]
            for j in range(i, len(heights)):
                low = min(low, heights[j])
                best = max(best, low * (j - i + 1))
        return best
""",
        mistake_hints={"wrong": "Width is i - left - 1, where left is the index under the popped one (or -1 if the stack is empty). Add a 0 at the end so the last buildings get popped.",
                       "TLE": "Checking every start and end is O(n^2). Use an increasing stack so each building is pushed and popped once."},
    ),
    dict(
        id="st-calculator",
        title="Calculator With Parentheses",
        difficulty="Hard",
        tags=["Stack", "Math", "String"],
        statement="""Evaluate a math expression given as a string `s` and return the result as an integer. The expression has non-negative integers, `+`, `-`, parentheses `(` `)` and spaces.

A `-` can also be a sign at the very start of the expression or right after a `(`, like `-(2 + 3)` or `(-4 + 1)`. A `+` is never used as a sign.

Don't use `eval()` or any library that evaluates expressions.""",
        fn="calculate",
        params=[("s", "str")],
        ret="int",
        examples=[
            dict(args=["7 - (2 + 3) + 1"], explain="2 + 3 = 5, then 7 - 5 + 1 = 3."),
            dict(args=["-(4 - (1 - 10))"], explain="1 - 10 = -9, 4 - (-9) = 13, then the sign makes it -13."),
            dict(args=["  12 "], explain="Just a number with spaces: 12."),
        ],
        constraints=["1 <= len(s) <= 3 * 10^5", "`s` has digits, `+`, `-`, `(`, `)` and spaces.", "`s` is a valid expression.", "Every number and every intermediate result fits in a 32-bit integer."],
        hints=[
            "Without parentheses, keep a running `result` and the `sign` (+1 or -1) of the next number.",
            "A `(` starts a fresh sub-calculation. You must remember the result so far and the sign in front of the parenthesis.",
            "On `(`: push `result` and `sign`, then reset `result = 0`, `sign = 1`. On `)`: finish the inner value, pop the sign and the old result, and combine: `old + sign * inner`.",
            "Build numbers digit by digit: `num = num * 10 + int(ch)`.",
        ],
        solution="""class Solution:
    def calculate(self, s: str) -> int:
        st = []
        result = 0
        sign = 1
        num = 0
        for ch in s:
            if ch.isdigit():
                num = num * 10 + int(ch)
            elif ch == "+" or ch == "-":
                result += sign * num
                num = 0
                sign = 1 if ch == "+" else -1
            elif ch == "(":
                st.append(result)
                st.append(sign)
                result, sign = 0, 1
            elif ch == ")":
                result += sign * num
                num = 0
                result = st.pop() * result
                result = st.pop() + result
        return result + sign * num
""",
        walkthrough=[
            ["st = []", "Saved (result, sign) for every open parenthesis."],
            ["result = 0; sign = 1; num = 0", "`result` is the total so far at this level, `sign` applies to the number being read, `num` is the number being read."],
            ["if ch.isdigit(): num = num * 10 + int(ch)", "Numbers can have several digits."],
            ["elif ch == \"+\" or ch == \"-\":", "The number before this operator is complete."],
            ["result += sign * num; num = 0", "Add it with its sign. A leading `-` or a `-` right after `(` works too: num is 0 there, so adding 0 changes nothing, and the sign is just set for what follows."],
            ["sign = 1 if ch == \"+\" else -1", "The sign for the next number or parenthesis."],
            ["elif ch == \"(\": st.append(result); st.append(sign)", "Save the outer total and the sign in front of this parenthesis."],
            ["result, sign = 0, 1", "Start a fresh calculation for the inside."],
            ["elif ch == \")\": result += sign * num; num = 0", "Finish the inside: add its last number."],
            ["result = st.pop() * result", "Apply the sign that was in front of the parenthesis (pushed last, so popped first)."],
            ["result = st.pop() + result", "Add it to the outer total we saved. Now we are back at the outer level."],
            ["return result + sign * num", "Spaces were ignored by falling through every branch. Add the last number, which has no operator after it."],
        ],
        approach="Scan once with a running total and a sign. A stack saves the outer total and sign at each `(` and restores them at `)`. Only + and - exist, so no precedence beyond parentheses is needed.",
        complexity=["O(n)", "O(depth of parentheses)"],
        tests=[
            dict(args=["0"], note="single zero"),
            dict(args=["-5"], note="leading minus"),
            dict(args=["1 + 1"], note="simple addition"),
            dict(args=["2-1 + 2"], note="mixed spacing"),
            dict(args=["(1+(4+5+2)-3)+(6+8)"], note="nested parentheses"),
            dict(args=["-(-(3))"], note="signs on nested parentheses"),
            dict(args=["10 - (2 - (3 - 4))"], note="minus distributes through nesting"),
            dict(args=["(  ( 7 ) )"], note="parentheses around a single number with spaces"),
            dict(args=["1 - (-2)"], note="minus sign right after a parenthesis"),
            dict(args=["2147483647"], note="largest 32-bit value"),
        ],
        gen=_calc_case,
        brute="""class Solution:
    def calculate(self, s):
        return eval(s)
""",
        mistake_hints={"wrong": "On ')' first add the last number (result += sign * num), then pop the sign, then pop the old result. Push result and sign in that order on '('.",
                       "ValueError": "Ignore spaces. Only call int() on digit characters."},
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
    "st-bracket-check": dict(
        restate="""A string has only the brackets `()`, `[]`, `{}`. Is every opening bracket closed by the right kind, in the right order, with no stray closers?

Example in words: `{[()()]}` is fine: each bracket closes the most recently opened one. `([)]` is not: `)` arrives while `[` is still the newest open bracket.""",
        brute="""Keep deleting adjacent pairs `()`, `[]`, `{}` until nothing changes; balanced if the string ends up empty:

```python
class Solution:
    def balanced(self, s: str) -> bool:
        changed = True
        while changed:
            shorter = s.replace("()", "").replace("[]", "").replace("{}", "")
            changed = shorter != s
            s = shorter
        return s == ""
```

Each round is O(n) and you may need up to n / 2 rounds (deep nesting): O(n^2). For n = 10^4 that's around 10^8 character copies.""",
        insight="""A closer must match the **most recently opened** bracket that's still open. \"Most recent first\" is last in, first out: a **stack**. This is the lesson's matching template: push openers, and on a closer check and pop the top.""",
        trace="""Example 1: `{[()()]}`.

| char | action | stack after |
|---|---|---|
| { | push | { |
| [ | push | { [ |
| ( | push | { [ ( |
| ) | top is ( : match, pop | { [ |
| ( | push | { [ ( |
| ) | match, pop | { [ |
| ] | top is [ : match, pop | { |
| } | top is { : match, pop | (empty) |

Stack is empty at the end: `True`.""",
        chunks=[
            ("class Solution", "Method header. `pairs` maps each closer to the opener it needs; `ch in pairs` also tells us whether `ch` is a closer. `st` is the stack of open brackets (a plain list; the top is `st[-1]`)."),
            ("for ch in s", "Read left to right. For a closer: fail if nothing is open (`not st`, checked first so `st[-1]` never crashes) or if the newest open bracket is the wrong kind. Otherwise it matched, so pop that opener."),
            ("else:", "An opener: push it and let it wait for its closer."),
            ("return not st", "Empty stack means every opener was closed. `not []` is True; any leftover opener makes it False."),
        ],
    ),
    "st-next-bigger": dict(
        restate="""For each query value, find it in `values` and look right for the first value bigger than it. Report that value, or -1 if none.

Example in words: `values = [5, 3, 9, 8, 2]`. After 3 the first bigger value is 9. After 8 nothing is bigger: -1. After 5 comes 3 (smaller), then 9. So queries `[3, 8, 5]` give `[9, -1, 9]`.""",
        brute="""For each query, find its position and scan right:

```python
class Solution:
    def next_bigger(self, queries: List[int], values: List[int]) -> List[int]:
        out = []
        for q in queries:
            i = values.index(q)  # find q
            answer = -1
            for v in values[i + 1:]:  # scan right for the first bigger value
                if v > q:
                    answer = v
                    break
            out.append(answer)
        return out
```

O(m * n) for m queries and n values. Fine at n = 1000 (a million steps), but it doesn't scale and misses the pattern interviewers are testing.""",
        insight="""\"First bigger value to the right\" is the **next greater element** signal, the lesson's monotonic stack template. Scan `values` once. Values wait on a stack until a bigger one arrives; that bigger value is their answer. Store answers in a dict, then look up each query.""",
        trace="""Example 1: `values = [5, 3, 9, 8, 2]`.

| x | pops (answer recorded) | stack after |
|---|---|---|
| 5 | | [5] |
| 3 | | [5, 3] |
| 9 | 3 → 9, 5 → 9 | [9] |
| 8 | | [9, 8] |
| 2 | | [9, 8, 2] |

`answer = {3: 9, 5: 9}`. Queries `[3, 8, 5]` → `[9, -1, 9]` (8 was never popped).""",
        chunks=[
            ("class Solution", "Method header. `answer` maps a value to its next bigger value (values are distinct, so they work as keys). `st` holds values still waiting."),
            ("for x in values", "For each new value: while the top is smaller, `x` is the top's first bigger value to the right (everything in between was smaller than the top, or it would already have been popped). Pop and record. Then `x` waits on the stack."),
            ("return [answer.get", "Build the output in query order. `.get(q, -1)` gives -1 for values that never found a bigger one."),
        ],
    ),
    "st-warmer-wait": dict(
        restate="""For each day, how many days until a strictly warmer day? Use 0 if it never comes.

Example in words: `[70, 66, 68, 75, 71, 69, 76]`: day 0 (70) waits until day 3 (75), so 3. Day 6 is last, so 0.""",
        brute="""For each day, scan forward:

```python
class Solution:
    def days_until_warmer(self, temps: List[int]) -> List[int]:
        n = len(temps)
        answer = [0] * n
        for i in range(n):
            for j in range(i + 1, n):  # scan forward for a warmer day
                if temps[j] > temps[i]:
                    answer[i] = j - i
                    break
        return answer
```

O(n^2) when temperatures keep falling: 10^10 steps for n = 10^5.""",
        insight="""This is \"next greater element\" again, but the answer is a **distance**. So push **indexes** on the monotonic stack (lesson's `next_greater` template): `temps[j]` gives the temperature and `i - j` gives the wait.""",
        trace="""Example 1: `[70, 66, 68, 75, 71, 69, 76]`.

| day i (temp) | pops (answer) | stack after (indexes) |
|---|---|---|
| 0 (70) | | [0] |
| 1 (66) | | [0, 1] |
| 2 (68) | 1 → 1 | [0, 2] |
| 3 (75) | 2 → 1, 0 → 3 | [3] |
| 4 (71) | | [3, 4] |
| 5 (69) | | [3, 4, 5] |
| 6 (76) | 5 → 1, 4 → 2, 3 → 3 | [6] |

Answer `[3, 1, 1, 3, 2, 1, 0]`.""",
        chunks=[
            ("class Solution", "Method header. `answer` starts all 0, which is already right for days that never get warmer. `st` holds indexes of days still waiting."),
            ("for i, t in enumerate", "For each day: while it's strictly warmer than the waiting day on top, pop that day `j` and record its wait `i - j`. Strict `<` because an equal temperature isn't warmer."),
            ("st.append(i)", "Today now waits for its own warmer day."),
            ("return answer", "Days left on the stack keep 0."),
        ],
    ),
    "st-min-tracker": dict(
        restate="""Build a stack class with `push`, `pop`, `top`, and `get_min`, where every method, including getting the minimum, takes O(1) time.

Example in words: push 4, 1, 6. The minimum is 1. Pop (removes 6): top is 1, minimum still 1.""",
        brute="""Store values in a list and compute `min(self.a)` in `get_min`. Correct, but `get_min` is O(n). With 3 * 10^4 calls on a big stack, that's up to about 10^9 steps.

A single `self.min` variable is O(1) but **wrong**: after popping the minimum, you don't know the next smallest without scanning.

In code:

```python
class MinTracker:
    def __init__(self):
        self.a = []

    def push(self, val: int) -> None:
        self.a.append(val)

    def pop(self) -> None:
        self.a.pop()

    def top(self) -> int:
        return self.a[-1]

    def get_min(self) -> int:
        return min(self.a)  # looks at every value, every time
```""",
        insight="""The minimum of a stack only depends on the items **below and including** the top. So when you push, remember the minimum at that moment right next to the value: push the pair `(val, min_so_far)`. Popping restores the previous minimum for free, because the item below carries its own snapshot. This is the stack idea from the lesson: the most recent state is the one you need.""",
        trace="""Example 1: `push 4, push 1, push 6, get_min, pop, top, get_min`.

| call | stack of (val, min) after | returns |
|---|---|---|
| push 4 | [(4, 4)] | None |
| push 1 | [(4, 4), (1, 1)] | None |
| push 6 | [(4, 4), (1, 1), (6, 1)] | None |
| get_min | same | 1 |
| pop | [(4, 4), (1, 1)] | None |
| top | same | 1 |
| get_min | same | 1 |""",
        chunks=[
            ("class MinTracker", "The class and its constructor. `self.items` is one stack of pairs: (value, smallest value at or below this one)."),
            ("def push", "The new minimum is the smaller of `val` and the minimum stored with the item below (`self.items[-1][1]`). On an empty stack there's nothing below, so it's just `val`. The conditional expression `A if cond else B` handles both. Then push the pair."),
            ("def pop", "Remove the top pair. The pair below already knows the minimum of the smaller stack, so nothing else to do."),
            ("def top", "`self.items[-1]` is the top pair; `[0]` is its value."),
            ("def get_min", "`[1]` is the stored minimum. O(1)."),
        ],
    ),
    "st-postfix-eval": dict(
        restate="""Evaluate a calculation written in postfix order, where each operator comes after its two numbers. Division chops toward zero.

Example in words: `[\"1\", \"2\", \"+\", \"3\", \"*\"]` means (1 + 2) * 3 = 9.""",
        brute="""You could repeatedly scan the list for "number, number, operator", replace those three tokens with the result, and repeat. Each replacement rebuilds the list (O(n)) and there are about n / 2 operators: O(n^2). With 10^4 tokens that's around 10^8 steps, and the code is messy.

In code:

```python
class Solution:
    def eval_postfix(self, tokens: List[str]) -> int:
        items = list(tokens)
        while len(items) > 1:
            # the first operator always has its two numbers right before it
            i = 0
            while items[i] not in ("+", "-", "*", "/"):
                i += 1
            a, b, op = int(items[i - 2]), int(items[i - 1]), items[i]
            if op == "+":
                value = a + b
            elif op == "-":
                value = a - b
            elif op == "*":
                value = a * b
            else:
                value = abs(a) // abs(b)  # divide, dropping the fraction
                if (a < 0) != (b < 0):
                    value = -value
            items = items[:i - 2] + [str(value)] + items[i + 1:]  # rebuilds the list
        return int(items[0])
```""",
        insight="""An operator always applies to the **two most recent** values that haven't been used yet. Most recent = stack. Push numbers; on an operator pop two, compute, push the result back. Careful with order: the first pop is the **right** operand (lesson mistakes list).""",
        trace="""Example 1: `[\"1\", \"2\", \"+\", \"3\", \"*\"]`.

| token | action | stack after |
|---|---|---|
| 1 | push | [1] |
| 2 | push | [1, 2] |
| + | b = 2, a = 1, push 1 + 2 | [3] |
| 3 | push | [3, 3] |
| * | b = 3, a = 3, push 3 * 3 | [9] |

Answer 9.""",
        chunks=[
            ("class Solution", "Method header and an empty stack of numbers waiting to be used."),
            ("for tok in tokens", "Check for one of the four operators first (comparing the whole token, so \"-7\" counts as a number). Pop `b` first: it's the RIGHT operand. Then `a`, the left one."),
            ("if tok == \"+\"", "Apply the operator to `a` and `b` and push the result; it may feed a later operator. For division, `a / b` is float division and `int()` chops toward zero (`//` would round -3.5 down to -4)."),
            ("else:", "A number token: turn the text into an int and push it."),
            ("return st[-1]", "A valid expression leaves exactly one value."),
        ],
    ),
    "st-asteroid-clash": dict(
        restate="""Drones fly on a line; the sign is the direction (+ right, - left), the size is the absolute value. A right-flyer meeting a left-flyer: the smaller one is destroyed, equal sizes both go. Which drones remain?

Example in words: `[4, 9, -6]`: 9 meets -6 and wins. 4 and 9 fly the same way. Result `[4, 9]`.""",
        brute="""Simulate: repeatedly find the first adjacent pair (positive, then negative), resolve it, and rebuild the list, until no such pair exists. Each collision costs O(n) to rebuild and there can be n collisions: O(n^2), 10^8 for n = 10^4.

In code:

```python
class Solution:
    def survivors(self, drones: List[int]) -> List[int]:
        a = list(drones)
        i = 0
        while i < len(a) - 1:
            if a[i] > 0 and a[i + 1] < 0:  # moving toward each other
                if a[i] > -a[i + 1]:
                    a.pop(i + 1)     # the right one is destroyed
                elif a[i] < -a[i + 1]:
                    a.pop(i)         # the left one is destroyed
                else:
                    a.pop(i + 1)     # equal size: both are destroyed
                    a.pop(i)
                i = 0  # start looking from the beginning again
            else:
                i += 1
        return a
```""",
        insight="""Process drones left to right and keep survivors on a **stack**. A new left-flyer can only hit the right-flyers at the **top** (the nearest ones). It keeps fighting the top until it's destroyed or no right-flyer is left. Each drone is pushed and popped at most once, so O(n), like the lesson's monotonic stack.""",
        trace="""Example 3: `[-2, 5, 1, -7, 4]`.

| drone | fights | stack after |
|---|---|---|
| -2 | stack empty | [-2] |
| 5 | flies right, no fight | [-2, 5] |
| 1 | flies right | [-2, 5, 1] |
| -7 | beats 1 (pop), beats 5 (pop), top -2 flies left: stop | [-2, -7] |
| 4 | flies right | [-2, -7, 4] |

Answer `[-2, -7, 4]`.""",
        chunks=[
            ("class Solution", "Method header. `st` holds survivors in left to right order; the top is the rightmost survivor."),
            ("for d in drones", "Bring in each drone; `alive` says whether it's still flying."),
            ("while alive and d < 0", "A collision only happens when the new drone flies left and the top flies right. If the top is smaller, it's destroyed: pop it, and `continue` to fight the next one."),
            ("if st[-1] == -d", "Equal sizes: the top is destroyed too. In both this case and the top-is-bigger case, the new drone is destroyed (`alive = False`), which ends the loop."),
            ("if alive:", "It survived (or never fought), so it joins the survivors."),
            ("return st", "Already in left to right order."),
        ],
    ),
    "st-path-tidy": dict(
        restate="""Clean up a Unix-style folder path: drop `.`, make `..` go up one folder (but never above the root), merge repeated slashes, and remove the trailing slash.

Example in words: `/a/b/../../c` goes into a, into b, up twice to the root, then into c: `/c`.""",
        brute="""Split the path into parts and drop the empty ones and the `.` ones. Then, while a `..` is left, find the first one and delete it together with the folder before it.

Every round searches the list and shifts it, which is O(n), and there can be about n / 2 rounds: **O(n^2)**. It also walks over the same folders again and again.

In code:

```python
class Solution:
    def tidy_path(self, path: str) -> str:
        parts = []
        for part in path.split("/"):
            if part != "" and part != ".":  # drop "//" gaps and "."
                parts.append(part)
        while ".." in parts:
            i = parts.index("..")  # the first ".." always follows a real name (or nothing)
            if i == 0:
                parts.pop(0)       # already at the root, nowhere to go up
            else:
                parts.pop(i)       # remove ".."
                parts.pop(i - 1)   # and the folder before it
        return "/" + "/".join(parts)
```""",
        insight="""\"`..` undoes the most recent folder\" is the **undo** signal from the lesson: use a stack of folder names. Split on `/` so you handle one piece at a time: skip empty pieces and `.`, pop on `..`, push anything else.""",
        trace="""Example 1: `\"/home//data/./reports/\"`.split(\"/\") = `['', 'home', '', 'data', '.', 'reports', '']`.

| piece | action | stack after |
|---|---|---|
| '' | skip | [] |
| home | push | [home] |
| '' | skip | [home] |
| data | push | [home, data] |
| . | skip | [home, data] |
| reports | push | [home, data, reports] |
| '' | skip | same |

Join: `\"/home/data/reports\"`.""",
        chunks=[
            ("class Solution", "Method header and the stack of folders we're currently inside, from the root down."),
            ("for part in path.split", "Split on `/`. Empty pieces (from `//` or a slash at either end) and `.` change nothing, so skip them with `continue`."),
            ("if part == \"..\"", "Go up: pop the most recent folder, but only if there is one (at the root there's nothing to pop)."),
            ("else:", "Any other piece, including `...`, is a real folder name: go into it."),
            ("return \"/\" +", "Join the folders with single slashes and put one slash in front. An empty stack gives just \"/\"."),
        ],
    ),
    "st-decode-repeats": dict(
        restate="""Expand a compressed message where `k[text]` means text repeated k times, and these can be nested.

Example in words: `3[ab]c` is \"ab\" three times then \"c\": \"abababc\".""",
        brute="""Repeatedly find an innermost bracket (one with no `[` inside), expand it, and rebuild the whole string, until no brackets remain. Each round copies the string, and there's one round per bracket pair: roughly O(output length * number of brackets). It works, but it's slow and fiddly with multi-digit counts.

In code:

```python
class Solution:
    def expand(self, s: str) -> str:
        while "]" in s:
            close = s.index("]")              # the first "]" ends an innermost bracket
            start = s.rindex("[", 0, close)   # its "[" is the nearest one to the left
            d = start
            while d > 0 and s[d - 1].isdigit():  # walk left over every digit of the count
                d -= 1
            count = int(s[d:start])
            inside = s[start + 1:close]
            s = s[:d] + inside * count + s[close + 1:]  # rebuild the whole string
        return s
```""",
        insight="""Brackets nest, and when a `]` arrives you must return to what you were building before the matching `[`. That's the lesson's matching idea with a stack: on `[` save (text so far, repeat count) and start fresh; on `]` pop and combine `prev + cur * k`.""",
        trace="""Example 1: `\"3[ab]c\"`.

| char | action | cur | num | stack |
|---|---|---|---|---|
| 3 | digit | \"\" | 3 | [] |
| [ | save (\"\", 3), reset | \"\" | 0 | [(\"\", 3)] |
| a | add | \"a\" | 0 | [(\"\", 3)] |
| b | add | \"ab\" | 0 | [(\"\", 3)] |
| ] | pop, \"\" + \"ab\" * 3 | \"ababab\" | 0 | [] |
| c | add | \"abababc\" | 0 | [] |""",
        chunks=[
            ("class Solution", "Method header. `st` saves outer states, `cur` is the text at the current bracket level, `num` is the repeat count being read."),
            ("for ch in s", "Digits build the count: `num * 10 + int(ch)` turns '1', '2' into 12."),
            ("elif ch == \"[\"", "Entering a bracket: save the outer text and the count as a pair, then start fresh inside."),
            ("elif ch == \"]\"", "Leaving a bracket: pop the outer text and count. `cur * k` repeats the inside (\"ab\" * 3 is \"ababab\"); attach it after the outer text."),
            ("else:", "A letter: add it to the current level."),
            ("return cur", "After the last character we're back at the top level with the full message."),
        ],
    ),
    "st-balanced-builder": dict(
        restate="""List every balanced string with n opening and n closing symbols (the symbols come from `pair`, like \"()\").

Example in words: n = 3 with \"()\" gives 5 strings: `((()))`, `(()())`, `(())()`, `()(())`, `()()()`.""",
        brute="""Generate all 2^(2n) strings of the two symbols and keep the balanced ones (check each with a running depth counter). For n = 7 that's 2^14 = 16,384 strings, each checked in O(n): fine-ish, but it doubles with every extra character and wastes almost all its work on invalid strings.

In code:

```python
class Solution:
    def balanced_labels(self, n: int, pair: str) -> List[str]:
        opener = pair[0]
        out = []
        for combo in product(pair, repeat=2 * n):  # every string of 2n symbols
            depth = 0
            ok = True
            for ch in combo:
                if ch == opener:
                    depth += 1
                else:
                    depth -= 1
                if depth < 0:  # closed something that was never opened
                    ok = False
                    break
            if ok and depth == 0:
                out.append("".join(combo))
        return out
```""",
        insight="""Build the string one symbol at a time and **never** make an illegal prefix:

- an opener is allowed while fewer than n have been used,
- a closer is allowed only while there are more openers than closers so far (it has something to close; a stack count).

The characters being built act as a stack: append to try a choice, recurse, pop to undo it. This is called **backtracking**.""",
        trace="""Example 1: n = 3, \"()\". The recursion always tries an opener first, then a closer.

1. `(((` (no openers left) → `((()))` saved.
2. Back up to `((`, try `)`: `(()` → opener: `(()(` → `(()())` saved.
3. Back to `(()`, try `)`: `(())` → `(())(` → `(())()` saved.
4. Back to `(`, try `)`: `()` → `()(` → `()((` → `()(())` saved.
5. Back to `()(`, try `)`: `()()` → `()()(` → `()()()` saved.

5 strings.""",
        chunks=[
            ("class Solution", "Method header. Unpack the opener and closer symbols and make the result list."),
            ("def build", "A recursive helper. `current` is a list of characters used like a stack; `opens` and `closes` count what's been used. When the length reaches 2n, the rules below guarantee it's balanced, so join it into a string and save it."),
            ("if opens < n", "Try adding an opener if one is left: append, explore everything that follows, then pop to undo the choice so the next option starts clean."),
            ("if closes < opens", "Try a closer only when there's an unmatched opener before it. Same append, explore, undo."),
            ("build([], 0, 0)", "Start with nothing. For n = 0 the empty string is saved right away."),
        ],
    ),
    "st-convoy-count": dict(
        restate="""Trucks drive toward a depot and can't pass. A faster truck that catches a slower one ahead joins it as a convoy. How many convoys arrive?

Example in words: target 12. Trucks at 10 and 8 both need 1 hour, so they form one convoy. The truck at 3 (3 hours) gets stuck behind the truck at 5 (7 hours). The truck at 0 needs 12 hours and arrives alone. 3 convoys.""",
        brute="""For each truck, look at every truck ahead of it. If it would reach the end before one of them, or at the same time, it catches up and joins that convoy. If it catches nobody, it leads a convoy of its own, so count those.

That compares every truck with every other truck: **O(n^2)**, about 10^10 checks for 10^5 trucks. Far too slow. (Simulating the trucks minute by minute is even worse, because the time step must be tiny to catch exact meetings.)

In code:

```python
class Solution:
    def convoy_count(self, target: int, position: List[int], speed: List[int]) -> int:
        n = len(position)
        leaders = 0
        for i in range(n):
            catches_someone = False
            for j in range(n):
                if position[j] > position[i]:  # truck j is ahead of truck i
                    # hours to arrive = distance / speed, so compare the two without dividing
                    time_i = (target - position[i]) * speed[j]
                    time_j = (target - position[j]) * speed[i]
                    if time_i <= time_j:  # i would arrive first or together: it catches up
                        catches_someone = True
            if not catches_someone:
                leaders += 1  # nobody ahead slows it down, so it leads a convoy
        return leaders
```""",
        insight="""Only the **arrival time if alone** matters: `(target - position) / speed`. Go from the truck nearest the depot backward. A truck catches the convoy right ahead if its time is **not more** than that convoy's time; otherwise it's slower and leads a new convoy. Keep convoy times on a stack: it only grows with strictly larger times, a monotonic stack like the lesson's.""",
        trace="""Example 1: target 12. Sorted nearest first: (10, 2), (8, 4), (5, 1), (3, 3), (0, 1).

| truck (pos, speed) | time alone | vs top | stack of convoy times |
|---|---|---|---|
| (10, 2) | 1 | empty: new convoy | [1] |
| (8, 4) | 1 | 1 <= 1: joins | [1] |
| (5, 1) | 7 | 7 > 1: new convoy | [1, 7] |
| (3, 3) | 3 | 3 <= 7: joins | [1, 7] |
| (0, 1) | 12 | 12 > 7: new convoy | [1, 7, 12] |

3 convoys.""",
        chunks=[
            ("class Solution", "Method header. `zip` pairs each position with its speed; sorting with `reverse=True` puts the truck nearest the depot first. `st` holds convoy arrival times."),
            ("for pos, spd in trucks", "Time this truck would need alone. Division here is exact enough: equal fractions give exactly equal floats."),
            ("if not st or time > st[-1]", "Slower than the convoy ahead (needs more time): it can never catch it, so it starts a new convoy. Otherwise it catches up by the depot and joins, and we push nothing."),
            ("return len(st)", "One entry per convoy."),
        ],
    ),
    "st-histogram-rect": dict(
        restate="""Bars of width 1 stand side by side. Find the largest rectangle that sits on the ground and fits under the bars (its height is at most the shortest bar it covers).

Example in words: `[3, 1, 4, 5, 2, 3]`: the bars 4 and 5 give a rectangle of height 4 and width 2, area 8.""",
        brute="""Try every start and end, tracking the shortest bar:

```python
class Solution:
    def largest_banner(self, heights: List[int]) -> int:
        n = len(heights)
        best = 0
        for i in range(n):
            low = heights[i]  # shortest bar from i to j
            for j in range(i, n):
                low = min(low, heights[j])
                best = max(best, low * (j - i + 1))
        return best
```

O(n^2): 10^10 steps for n = 10^5.""",
        insight="""Turn it around: for each bar, what's the widest rectangle whose height is exactly that bar's height? It stretches left and right until a **shorter** bar. So you need the nearest shorter bar on each side: a \"next smaller element\" question, the mirror of the lesson's `next_greater` template.

Keep a stack of indexes with **increasing** heights. When a shorter bar arrives at `i`, pop the top: `i` is its right boundary and the new top is its left boundary. Add a 0 at the end so every bar gets popped.""",
        trace="""Example 1: `[3, 1, 4, 5, 2, 3]` plus a final 0.

| i (h) | pops: bar (height), left, width, area | stack after | best |
|---|---|---|---|
| 0 (3) | | [0] | 0 |
| 1 (1) | 0 (3), left -1, width 1, area 3 | [1] | 3 |
| 2 (4) | | [1, 2] | 3 |
| 3 (5) | | [1, 2, 3] | 3 |
| 4 (2) | 3 (5), left 2, w 1, 5; 2 (4), left 1, w 2, 8 | [1, 4] | 8 |
| 5 (3) | | [1, 4, 5] | 8 |
| 6 (0) | 5 (3) w 1, 3; 4 (2) w 4, 8; 1 (1) w 6, 6 | [6] | 8 |

Answer 8.""",
        chunks=[
            ("class Solution", "Method header. `st` holds indexes of bars with increasing heights, each waiting for a shorter bar on its right. `best` is the largest area."),
            ("for i, h in enumerate", "`heights + [0]` adds a 0-height bar at the end; it's shorter than everything, so it pops every remaining bar. While the top is taller than `h`, that top's rectangle can't extend to `i`: pop it."),
            ("left = st[-1] if st else -1", "The bar now below it on the stack is the nearest shorter bar on the left; with an empty stack nothing on the left is shorter, so use -1. The rectangle covers everything strictly between `left` and `i`, so its width is `i - left - 1`. Update `best`."),
            ("st.append(i)", "Bar `i` now waits for its own right boundary."),
            ("return best", "Every bar was popped once, so every possible height was tried."),
        ],
    ),
    "st-calculator": dict(
        restate="""Evaluate a string with non-negative integers, `+`, `-`, parentheses and spaces. A `-` can also be a sign at the start or right after `(`.

Example in words: `7 - (2 + 3) + 1` is 7 - 5 + 1 = 3.""",
        brute="""Repeatedly find an innermost `( ... )`, evaluate the flat expression inside, and paste the number back into the string; repeat until no parentheses remain. Each round rebuilds the string, so deep nesting costs O(n^2): around 10^10 for n = 3 * 10^5. Handling the minus signs that appear after pasting (like `1 - -2`) also gets messy.

In code:

```python
class Solution:
    def calculate(self, s: str) -> int:
        def flat(e):  # adds up an expression with no parentheses, like "7-5+1"
            e = e.replace("--", "+").replace("+-", "-")  # signs left over from pasting
            total, sign, num = 0, 1, 0
            for ch in e + "+":  # the extra "+" makes sure the last number is added
                if ch.isdigit():
                    num = num * 10 + int(ch)
                else:
                    total += sign * num
                    num = 0
                    sign = 1 if ch == "+" else -1
            return total

        s = s.replace(" ", "")
        while "(" in s:
            close = s.index(")")             # the first ")" ends an innermost pair
            start = s.rindex("(", 0, close)  # its "(" is the nearest one to the left
            value = flat(s[start + 1:close])
            s = s[:start] + str(value) + s[close + 1:]  # rebuild the whole string
        return flat(s)
```""",
        insight="""Without parentheses it's easy: keep a running `result` and the `sign` of the next number. A `(` starts a fresh sub-calculation, and you must remember the outer `result` and the sign in front of the parenthesis until the matching `)`. \"Remember until the matching close\" is the lesson's matching pattern: push `(result, sign)` on `(`, pop them on `)`.""",
        trace="""Example 1: `\"7 - (2 + 3) + 1\"` (spaces skipped).

| char | result | sign | num | stack |
|---|---|---|---|---|
| 7 | 0 | 1 | 7 | [] |
| - | 7 | -1 | 0 | [] |
| ( | 0 | 1 | 0 | [7, -1] |
| 2 | 0 | 1 | 2 | [7, -1] |
| + | 2 | 1 | 0 | [7, -1] |
| 3 | 2 | 1 | 3 | [7, -1] |
| ) | inner 5, times -1, plus 7 = 2 | 1 | 0 | [] |
| + | 2 | 1 | 0 | [] |
| 1 | 2 | 1 | 1 | [] |

End: 2 + 1 * 1 = 3.""",
        chunks=[
            ("class Solution", "Method header and state: the stack, the running `result` at this level, the `sign` (+1 or -1) for the next number, and `num`, the number being read."),
            ("for ch in s", "Digits build multi-digit numbers."),
            ("elif ch == \"+\" or ch == \"-\"", "The number before this operator is complete: add it with its sign and reset `num`. Then set the sign for what comes next. A leading `-` (or one right after `(`) works too: `num` is 0, so nothing is added and only the sign is set."),
            ("elif ch == \"(\"", "Save the outer total and the sign in front of the parenthesis, then start a fresh calculation inside."),
            ("elif ch == \")\"", "Finish the inside by adding its last number. Pop the sign (pushed last, popped first) and apply it, then pop the outer total and add. We're back at the outer level. Spaces match no branch, so they're ignored."),
            ("return result + sign * num", "Add the last number, which has no operator after it."),
        ],
    ),
}

GUIDED = {
    "st-min-tracker": [
        dict(kind="mcq", q="You keep a single `self.min`. The minimum value is popped. What goes wrong?",
             options=["Nothing", "You don't know the new minimum without scanning the whole stack", "Push breaks", "top() breaks"],
             answer=1, explain="One variable can't remember the history. You need the minimum for every stack height."),
        dict(kind="mcq", q="What should each stack entry store?",
             options=["Only the value", "The value and the minimum of everything at or below it", "The value and the maximum", "The index"],
             answer=1, explain="Then the top entry always knows the current minimum, and popping restores the previous one automatically."),
        dict(kind="fill", q="Fill in the push.",
             code="current = ___(val, self.items[-1][1]) if self.items else val\nself.items.append((val, ___))",
             blanks=["min", "current"], explain="The new minimum is the smaller of val and the minimum below; store it with the value."),
    ],
    "st-postfix-eval": [
        dict(kind="mcq", q="An operator arrives. Which values does it use?",
             options=["The first two numbers in the list", "The two most recent unused values (the top two of the stack)", "All numbers so far"],
             answer=1, explain="Postfix puts each operator right after its operands, so they're the most recent values."),
        dict(kind="mcq", q="Stack is [10, 4] and the operator is `-`. What's pushed?",
             options=["-6", "6", "14"],
             answer=1, explain="First pop gives b = 4 (right operand), second gives a = 10. a - b = 6."),
        dict(kind="fill", q="Fill in the pops and the truncating division.",
             code="b = st.pop()\na = st.___()\n...\nst.append(___(a / b))",
             blanks=["pop", "int"], explain="Pop the right operand first, then the left. int(a / b) truncates toward zero."),
    ],
    "st-asteroid-clash": [
        dict(kind="mcq", q="Which pairs can collide?",
             options=["Any two neighbors", "A right-flyer that is to the LEFT of a left-flyer", "A left-flyer to the left of a right-flyer", "Two right-flyers"],
             answer=1, explain="They fly toward each other only in that arrangement. The other way they fly apart."),
        dict(kind="mcq", q="Stack top is 5, the new drone is -7. What happens?",
             options=["-7 is destroyed", "Both destroyed", "5 is popped and -7 keeps fighting the next top"],
             answer=2, explain="7 > 5, so the 5 is destroyed and -7 keeps flying left."),
        dict(kind="fill", q="Fill in the collision condition.",
             code="while alive and d ___ 0 and st and st[-1] ___ 0:",
             blanks=["<", ">"], explain="New drone flies left, top survivor flies right."),
    ],
    "st-path-tidy": [
        dict(kind="mcq", q="What does `\"/a//b/\".split(\"/\")` give?",
             options=["['a', 'b']", "['', 'a', '', 'b', '']", "['/a', '/b']"],
             answer=1, explain="Empty strings appear for the leading slash, the double slash and the trailing slash. Skip them."),
        dict(kind="mcq", q="The piece is `..` and the stack is empty (we're at the root). What happens?",
             options=["Error", "Nothing, you can't go above the root", "Push '..'"],
             answer=1, explain="Check `if st` before popping."),
        dict(kind="fill", q="Fill in the skip condition and the final join.",
             code="if part == \"\" or part == ___:\n    continue\n...\nreturn \"/\" + ___.join(st)",
             blanks=["\".\"|'.'", "\"/\"|'/'"], explain="Skip empty pieces and '.', then join the folders with single slashes."),
    ],
    "st-decode-repeats": [
        dict(kind="mcq", q="You hit `[`. What must you remember for later?",
             options=["Nothing", "The text built so far and the repeat count", "Only the count", "The position of `[`"],
             answer=1, explain="At the matching `]` you need both to rebuild: prev + inside * count."),
        dict(kind="mcq", q="How do you read the count `12`?",
             options=["Each digit separately", "num = num * 10 + int(ch) for each digit", "int(s)"],
             answer=1, explain="Reading '1' then '2' gives 1 then 12."),
        dict(kind="fill", q="Fill in the `]` case.",
             code="prev, k = st.pop()\ncur = ___ + cur * ___",
             blanks=["prev", "k"], explain="The repeated inside goes after the text that came before the bracket."),
    ],
    "st-balanced-builder": [
        dict(kind="mcq", q="When may you add an opener?",
             options=["Always", "While fewer than n openers are used", "Only at the start"],
             answer=1, explain="There are exactly n openers available."),
        dict(kind="mcq", q="When may you add a closer?",
             options=["Always", "When closers used < openers used", "When closers used < n"],
             answer=1, explain="A closer needs an unmatched opener before it, or the prefix becomes invalid."),
        dict(kind="fill", q="Fill in the closer branch.",
             code="if closes ___ opens:\n    current.append(right_sym)\n    build(current, opens, closes + 1)\n    current.___()",
             blanks=["<", "pop"], explain="Only close what's open, and undo the choice after exploring it."),
    ],
    "st-convoy-count": [
        dict(kind="mcq", q="What number summarizes each truck for this problem?",
             options=["Its speed", "Its position", "Its time to reach the depot alone: (target - position) / speed"],
             answer=2, explain="Whether a truck catches the one ahead depends only on who would arrive first."),
        dict(kind="mcq", q="In which order should you process trucks?",
             options=["Farthest first", "Nearest to the depot first", "By speed"],
             answer=1, explain="A truck can only be blocked by trucks ahead of it, so handle those first."),
        dict(kind="fill", q="Fill in the new-convoy test.",
             code="if not st or time ___ st[-1]:\n    st.append(time)",
             blanks=[">"], explain="Needs strictly more time than the convoy ahead, so it never catches it. Equal time means it catches up at the depot and joins."),
    ],
    "st-histogram-rect": [
        dict(kind="mcq", q="For a rectangle whose height is bar i's height, how far can it stretch?",
             options=["To the ends of the list", "Until the nearest shorter bar on each side", "Until the nearest taller bar"],
             answer=1, explain="A shorter bar would poke into the rectangle."),
        dict(kind="mcq", q="You pop bar `top` because bar `i` is shorter. What is its left boundary?",
             options=["top - 1", "The index now on top of the stack (or -1 if empty)", "0"],
             answer=1, explain="The stack is increasing, so the bar below `top` is the nearest shorter one on the left."),
        dict(kind="fill", q="Fill in the width.",
             code="left = st[-1] if st else -1\nwidth = i - ___ - 1",
             blanks=["left"], explain="The rectangle covers the bars strictly between `left` and `i`."),
    ],
    "st-calculator": [
        dict(kind="mcq", q="You reach `(`. What must be saved?",
             options=["Nothing", "The result so far and the sign in front of the parenthesis", "Only the current number"],
             answer=1, explain="The inside is computed fresh, then combined as old_result + sign * inside."),
        dict(kind="mcq", q="You read `-` at the very start, `num` is 0. What does `result += sign * num` do?",
             options=["Crashes", "Adds 0, then the sign for the next number becomes -1", "Makes result negative"],
             answer=1, explain="That's why a leading or after-parenthesis minus needs no special case."),
        dict(kind="fill", q="Fill in the `)` case.",
             code="result += sign * num\nnum = 0\nresult = st.pop() ___ result\nresult = st.pop() ___ result",
             blanks=["*", "+"], explain="First pop is the sign (multiply), second is the outer result (add)."),
    ],
}

for _p in PROBLEMS:
    _l = dict(LEARN[_p["id"]])
    _l["chunks"] = _chunks(_p["solution"], _l["chunks"])
    _p["learn"] = _l
    if _p["id"] in GUIDED:
        _p["guided"] = GUIDED[_p["id"]]
