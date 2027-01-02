"""Foundations: Bridge Problems. Very easy problems that combine the Python fundamentals, as a ramp to Easy interview problems."""
from lc_helpers import frame, array, text, ints, word

# ---------- Visualizer trace ----------

RUN_CODE = """def running_totals(nums):
    out = []
    total = 0
    for x in nums:
        total += x
        out.append(total)
    return out"""


def trace_running():
    nums = [3, 1, 4, 2]
    out, total = [], 0
    frames = [frame("Step 2 of the method: do the example by hand. We keep one running total and write it down after every number.",
                    array(nums, "nums"), array(out, "out"), line=2, vars={"x": "-", "total": total, "out": "[]"})]
    for i, x in enumerate(nums):
        total += x
        out.append(total)
        frames.append(frame(f"x = {x}. total becomes {total - x} + {x} = {total}, and we append it to out.",
                            array(nums, "nums", {"x": i}, highlight=[i]), array(out, "out", highlight=[len(out) - 1]),
                            line=6, vars={"x": x, "total": total, "out": str(out)}))
    frames.append(frame("Every number was visited once, so this is O(n). Out has one entry per input number, as the problem asked.",
                        array(nums, "nums"), array(out, "out"), text(out, "return"), line=7, vars={"x": "-", "total": total, "out": str(out)}))
    return frames


ORDER = [
    "br-running-total", "br-count-vowels", "br-check-sorted", "br-ping-pong-labels", "br-reverse-each-word",
    "br-capitalize-names", "br-remove-adjacent-repeats", "br-second-largest", "br-find-duplicates",
    "br-merge-counts", "br-max-per-category", "br-first-unique-char", "br-average-ignoring-none",
    "br-biggest-jump", "br-above-average", "br-longest-word", "br-missing-number", "br-compress-runs",
]

LESSON = dict(
    title="Bridge Problems",
    summary="Eighteen very easy problems that each mix two or three Python fundamentals. They are the ramp between the tiny Python Fundamentals exercises and real Easy interview problems.",
    sections=[
        dict(
            heading="What the bridge set is",
            body="""The Python Fundamentals exercises practice **one** idea at a time. Real interview problems never say "use a dict here". You have to read a short story, decide which tools you need, and combine them.

The bridge problems are that step, made small. Each one needs two or three fundamentals at once (a loop plus a dict, a split plus a join, a set plus sorting) and nothing more advanced. No clever tricks, no special patterns.

How to use them:

- Do them in the listed order. They get a little harder as you go.
- Before coding, write the 4 steps below as comments in the editor.
- If you are stuck for more than 10 minutes, open one hint, then the next. Read the walkthrough after you solve it anyway: it explains why each line exists.
- When you can do most of these in 5 to 10 minutes each, start the Arrays & Hashing topic.""",
        ),
        dict(
            heading="How to attack an easy problem in 4 steps",
            body="""**1. Restate it.** In one sentence, in your own words: what goes in, what comes out. Check the return type in the starter code (`-> int`, `-> List[str]`, `-> bool`) and the constraints (can the list be empty?).

**2. Do an example by hand.** Take the given example and produce the answer with pen and paper. Pay attention to what *you* did: "I went through the numbers one by one and kept a running total." That sentence is your algorithm.

**3. Write the loop.** Almost every easy problem is: set something up before a loop, update it inside the loop, return it after. Decide:

- What do I keep track of? (a total, a count, a dict, a set, a best-so-far, a result list)
- What happens to it for each item?
- What do I return at the end?

**4. Test the edges.** Before submitting, run these through your code in your head:

- empty input (`[]` or `""`)
- one item
- all items the same
- negatives or zero
- ties (which one should win?)
- the answer at the very start or the very end

Most wrong answers on easy problems come from step 4, not from the main idea.""",
            visual=0,
        ),
        dict(
            heading="Fundamentals each problem uses",
            body="""| Problem | Fundamentals |
| --- | --- |
| Running Total | loop, running variable, append |
| Count the Vowels | loop over a string, `in`, `lower()` |
| Is It Sorted? | `range(1, n)`, comparing neighbors, early return |
| Ping and Pong Labels | `range(1, n + 1)`, `%`, if/elif, `str()` |
| Reverse Each Word | `split`, slicing `[::-1]`, `join` |
| Capitalize Names | `split`, string indexing, `upper`/`lower`, `join` |
| Remove Adjacent Repeats | loop, compare with the last kept item, `out[-1]` |
| Second Largest Distinct Value | set, sorting or two variables, edge case |
| Find the Duplicates | dict counting, sorted output |
| Merge Two Tallies | dict iteration, `.get` with a default |
| Best Score per Category | tuple unpacking, dict of best-so-far |
| First Unique Character | dict counting, `enumerate` |
| Average Ignoring Missing Values | `None` checks, float division, empty case |
| Biggest Jump Between Neighbors | `range(1, n)`, `abs`, max so far |
| Count Above Average | `sum`/`len`, a second pass |
| Longest Word | `split`, tie-break by first occurrence |
| Missing Number | `sum` formula or a set, `range` |
| Compress Runs | loop with a run counter, building a string from pieces |""",
        ),
    ],
    visuals=[dict(title="Running total, step by step", code=RUN_CODE, trace=trace_running)],
    quiz=[
        dict(q="You are about to submit an easy problem. Which input is most worth checking in your head first?",
             options=["A list of 1000 random numbers", "An empty list", "The exact example from the statement", "A list with 3 different numbers"],
             answer=1, explain="Empty input is the most common crash (nums[0], max([]), division by zero). The given example usually already works."),
        dict(q="What is the shape of most easy problems?",
             options=["Recursion", "Set something up, loop and update it, return it", "Sort, then binary search", "Two nested loops"],
             answer=1, explain="Setup, loop, return. Decide what you track, how each item changes it, and what you hand back."),
        dict(q="`sum(nums) / len(nums)` for `nums = []` does what?",
             options=["Returns 0", "Returns 0.0", "Raises ZeroDivisionError", "Returns None"],
             answer=2, explain="len([]) is 0. Handle the empty case before dividing."),
    ],
    order=ORDER,
)

V = "aeiouAEIOU"

PROBLEMS = [
    dict(
        id="br-running-total",
        title="Running Total",
        difficulty="Easy",
        tags=["Bridge", "Array", "Prefix Sum"],
        teach="""**Fundamentals used:** a running variable kept outside the loop, and `append`.""",
        statement="""A budgeting app shows your balance change after each transaction. Given a list of amounts `nums`, return a list where item `i` is the sum of `nums[0]` through `nums[i]`.""",
        fn="running_totals", params=[("nums", "List[int]")], ret="List[int]",
        examples=[dict(args=[[3, 1, 4, 2]], explain="3, 3+1 = 4, 4+4 = 8, 8+2 = 10."),
                  dict(args=[[5, -5, 5]], explain="Negative amounts reduce the total.")],
        constraints=["0 <= len(nums) <= 1000", "-1000 <= nums[i] <= 1000"],
        hints=["Do the example by hand. What do you remember between numbers?", "Keep one variable `total` and a result list.",
               "For each x: `total += x`, then `out.append(total)`."],
        solution="""class Solution:
    def running_totals(self, nums: List[int]) -> List[int]:
        out = []
        total = 0
        for x in nums:
            total += x
            out.append(total)
        return out
""",
        walkthrough=[["out = []", "The answer list. It will get one entry per input number."],
                     ["total = 0", "The sum so far. It lives outside the loop so it carries over from one number to the next."],
                     ["for x in nums:", "Visit each amount once, in order."],
                     ["total += x", "Include this amount in the running sum."],
                     ["out.append(total)", "Record the sum up to and including this position."],
                     ["return out", "An empty input skips the loop and returns []."]],
        approach="Keep one running sum and record it after each number. This is called a prefix sum, and it shows up in many harder problems.",
        complexity=["O(n)", "O(n)"],
        tests=[dict(args=[[]], note="empty list"), dict(args=[[7]], note="single number"), dict(args=[[0, 0, 0]], note="all zeros"),
               dict(args=[[-1, -2, -3]], note="all negative"), dict(args=[[1000, 1000]], note="large values"),
               dict(args=[[1, -1, 1, -1]], note="total goes back to zero")],
        gen=lambda r: [ints(r, r.randint(0, 20))],
        brute="""class Solution:
    def running_totals(self, nums):
        return [sum(nums[:i + 1]) for i in range(len(nums))]
""",
        guided=[dict(kind="mcq", q="Doing [3, 1, 4, 2] by hand, what do you carry from one number to the next?",
                     options=["The largest number so far", "The sum so far", "The previous number only", "Nothing"], answer=1,
                     explain="Each output is the previous output plus the new number, so you only need the sum so far."),
                dict(kind="mcq", q="Where does `total = 0` go?", options=["Inside the loop", "Before the loop", "After the loop", "In the return line"],
                     answer=1, explain="Inside the loop it would reset each time and you would just get the numbers back."),
                dict(kind="fill", q="Fill in the loop body.", code="for x in nums:\n    total ___ x\n    out.___(total)",
                     blanks=["+=", "append"], explain="Add the number to the total, then record the total.")],
        mistake_hints={"wrong": "Is total reset inside the loop? Set it to 0 once, before the loop.",
                       "TypeError": "Return the list `out`, not the number total."},
    ),
    dict(
        id="br-count-vowels",
        title="Count the Vowels",
        difficulty="Easy",
        tags=["Bridge", "String"],
        teach="""**Fundamentals used:** looping over a string, the `in` operator on a string, a counter.""",
        statement="""Given a string `s`, return how many of its characters are vowels. Vowels are `a, e, i, o, u` in either upper or lower case. (`y` is not a vowel here.)""",
        fn="count_vowels", params=[("s", "str")], ret="int",
        examples=[dict(args=["Data Science"], explain="a, a, i, e, e: 5 vowels (D and S are not vowels, case does not matter)."),
                  dict(args=["rhythm"], explain="No vowels; y does not count.")],
        constraints=["0 <= len(s) <= 1000"],
        hints=["Loop over each character.", "`ch in \"aeiou\"` checks whether a character is one of those letters.",
               "Lowercase the character first, or put both cases in the vowel string."],
        solution="""class Solution:
    def count_vowels(self, s: str) -> int:
        count = 0
        for ch in s:
            if ch.lower() in "aeiou":
                count += 1
        return count
""",
        walkthrough=[["count = 0", "Vowels seen so far."],
                     ["for ch in s:", "A string is a sequence of characters, so a for loop visits each one."],
                     ["if ch.lower() in \"aeiou\":", "Lowercase handles 'A' and 'a' the same way. `in` on a string checks whether the character appears in it."],
                     ["count += 1", "One more vowel."],
                     ["return count", "Total after the whole string."]],
        approach="Scan characters and count the ones in the vowel set, ignoring case.",
        complexity=["O(n)", "O(1)"],
        tests=[dict(args=[""], note="empty string"), dict(args=["AEIOU"], note="all uppercase vowels"), dict(args=["bcd"], note="no vowels"),
               dict(args=["yY"], note="y is not a vowel"), dict(args=["a e i"], note="spaces between vowels"),
               dict(args=["123!"], note="digits and punctuation")],
        gen=lambda r: [word(r, r.randint(0, 20), "abeEiyOu xz")],
        brute="""class Solution:
    def count_vowels(self, s):
        return sum(s.count(v) for v in "aeiouAEIOU")
""",
        guided=[dict(kind="mcq", q="How do you make 'E' and 'e' both count?",
                     options=["Use `ch.isalpha()`", "Compare `ch.lower()` against \"aeiou\"", "Sort the string first", "Use `s.split()`"], answer=1,
                     explain="Lowercasing each character means you only need to list the lowercase vowels."),
                dict(kind="fill", q="Fill in the check.", code="for ch in s:\n    if ch.lower() ___ \"aeiou\":\n        count += 1",
                     blanks=["in"], explain="`x in some_string` is True when x appears in the string.")],
        mistake_hints={"wrong": "Count uppercase vowels too (lowercase each character first) and do not count y."},
    ),
    dict(
        id="br-check-sorted",
        title="Is It Sorted?",
        difficulty="Easy",
        tags=["Bridge", "Array"],
        teach="""**Fundamentals used:** `range(1, len(nums))` to compare each item with the one before it, and an early `return`.""",
        statement="""Given a list `nums`, return `True` if it is in non-decreasing order (each item is greater than or equal to the one before it), otherwise `False`. Empty and one-item lists count as sorted.""",
        fn="is_sorted", params=[("nums", "List[int]")], ret="bool",
        examples=[dict(args=[[1, 2, 2, 5]], explain="Equal neighbors are allowed."), dict(args=[[1, 3, 2]], explain="3 is followed by the smaller 2.")],
        constraints=["0 <= len(nums) <= 1000"],
        hints=["You only need to compare neighbors.", "Loop `i` from 1 so `nums[i - 1]` always exists.",
               "Return False at the first drop; return True after the loop."],
        solution="""class Solution:
    def is_sorted(self, nums: List[int]) -> bool:
        for i in range(1, len(nums)):
            if nums[i] < nums[i - 1]:
                return False
        return True
""",
        walkthrough=[["for i in range(1, len(nums)):", "Start at 1 so there is always a previous item at i - 1. For lists with 0 or 1 items the range is empty."],
                     ["if nums[i] < nums[i - 1]: return False", "A drop anywhere means not sorted, so we can stop right away. Equal values are fine, so the test is <, not <=."],
                     ["return True", "No drop found after checking every neighbor pair."]],
        approach="Compare every adjacent pair; any decrease means unsorted.",
        complexity=["O(n)", "O(1)"],
        tests=[dict(args=[[]], note="empty list is sorted"), dict(args=[[4]], note="single item"), dict(args=[[2, 2, 2]], note="all equal is sorted"),
               dict(args=[[2, 1]], note="two items, descending"), dict(args=[[1, 2, 3, 0]], note="drop at the very end"),
               dict(args=[[-3, -1, 0]], note="negatives ascending")],
        gen=lambda r: [sorted(ints(r, r.randint(0, 8), 0, 9)) if r.random() < 0.5 else ints(r, r.randint(0, 8), 0, 9)],
        brute="""class Solution:
    def is_sorted(self, nums):
        return nums == sorted(nums)
""",
        guided=[dict(kind="mcq", q="Why start the loop at 1 instead of 0?",
                     options=["Index 0 is always sorted", "So nums[i - 1] never goes to nums[-1]", "It is faster", "range cannot start at 0"], answer=1,
                     explain="At i = 0, nums[i - 1] would be nums[-1], the LAST item, which silently compares the wrong pair."),
                dict(kind="mcq", q="Where does `return True` belong?", options=["In an else inside the loop", "After the loop", "Before the loop", "Nowhere"],
                     answer=1, explain="You only know it is sorted after every pair has been checked.")],
        mistake_hints={"wrong": "Equal neighbors are allowed (use <, not <=), and return True only after the loop.",
                       "IndexError": "Comparing nums[i] with nums[i + 1] needs range(len(nums) - 1). Comparing with nums[i - 1] needs range(1, len(nums))."},
    ),
    dict(
        id="br-ping-pong-labels",
        title="Ping and Pong Labels",
        difficulty="Easy",
        tags=["Bridge", "Math", "String"],
        teach="""**Fundamentals used:** `range(1, n + 1)`, the `%` operator, if/elif/else order, and `str()`.""",
        statement="""A table tennis club labels numbered seats. For each number from 1 to `n`:

- if it is a multiple of both 3 and 4, the label is `"PingPong"`
- otherwise if it is a multiple of 3, the label is `"Ping"`
- otherwise if it is a multiple of 4, the label is `"Pong"`
- otherwise the label is the number itself as a string

Return the list of labels.""",
        fn="seat_labels", params=[("n", "int")], ret="List[str]",
        examples=[dict(args=[6], explain="3 is Ping, 4 is Pong, 6 is Ping."), dict(args=[12], explain="12 is a multiple of 3 and 4, so PingPong.")],
        constraints=["0 <= n <= 1000"],
        hints=["Loop with `range(1, n + 1)` so n is included.", "A multiple of k has `x % k == 0`.",
               "Check the both case FIRST, otherwise 12 would stop at the Ping branch."],
        solution="""class Solution:
    def seat_labels(self, n: int) -> List[str]:
        out = []
        for x in range(1, n + 1):
            if x % 12 == 0:
                out.append("PingPong")
            elif x % 3 == 0:
                out.append("Ping")
            elif x % 4 == 0:
                out.append("Pong")
            else:
                out.append(str(x))
        return out
""",
        walkthrough=[["for x in range(1, n + 1):", "Numbers 1 through n. The + 1 makes n itself included."],
                     ["if x % 12 == 0:", "Multiples of both 3 and 4 are exactly the multiples of 12. This check goes first; in an if/elif chain only the first true branch runs."],
                     ["elif x % 3 == 0: ... elif x % 4 == 0:", "Single-multiple cases, checked only when the first test failed."],
                     ["else: out.append(str(x))", "The label must be a string, so convert the number with str()."],
                     ["return out", "One label per number."]],
        approach="Loop 1 to n, test the combined case first, then each single case, then default to the number as text.",
        complexity=["O(n)", "O(n)"],
        tests=[dict(args=[0], note="n = 0 gives an empty list"), dict(args=[1], note="just '1'"), dict(args=[3], note="first Ping"),
               dict(args=[4], note="first Pong"), dict(args=[24], note="two PingPongs"), dict(args=[13], note="ends just after a PingPong")],
        gen=lambda r: [r.randint(0, 60)],
        brute="""class Solution:
    def seat_labels(self, n):
        out = []
        for x in range(1, n + 1):
            s = ("Ping" if x % 3 == 0 else "") + ("Pong" if x % 4 == 0 else "")
            out.append(s or str(x))
        return out
""",
        mistake_hints={"wrong": "Check the both-multiples case first, include n itself (range(1, n + 1)), and add numbers as strings."},
    ),
    dict(
        id="br-reverse-each-word",
        title="Reverse Each Word",
        difficulty="Easy",
        tags=["Bridge", "String"],
        teach="""**Fundamentals used:** `split()`, slicing with `[::-1]`, and `" ".join(...)`.""",
        statement="""Given a sentence `s` of words separated by single spaces, reverse the letters of each word but keep the words in the same order. Return the new sentence.""",
        fn="reverse_words", params=[("s", "str")], ret="str",
        examples=[dict(args=["hello data world"], explain="Each word is flipped on its own."), dict(args=["a"], explain="One letter stays the same.")],
        constraints=["0 <= len(s) <= 1000", "Words are separated by exactly one space, with no spaces at the ends."],
        hints=["Break the sentence into words.", "Reverse one word with `w[::-1]`.", "Put them back together with `\" \".join(...)`."],
        solution="""class Solution:
    def reverse_words(self, s: str) -> str:
        words = s.split()
        flipped = [w[::-1] for w in words]
        return " ".join(flipped)
""",
        walkthrough=[["words = s.split()", "A list of the words in order."],
                     ["flipped = [w[::-1] for w in words]", "Reverse each word with a slice. The list keeps the word order."],
                     ["return \" \".join(flipped)", "Glue the words back with single spaces. An empty input gives an empty list and \"\"."]],
        approach="Split, reverse each piece, join with spaces.",
        complexity=["O(n)", "O(n)"],
        tests=[dict(args=[""], note="empty string"), dict(args=["ab"], note="single word"), dict(args=["ab cd"], note="two words"),
               dict(args=["aa bb"], note="palindromic words unchanged"), dict(args=["Hi There"], note="case is kept"),
               dict(args=["x y z"], note="one-letter words")],
        gen=lambda r: [" ".join(word(r, r.randint(1, 5)) for _ in range(r.randint(0, 6)))],
        brute="""class Solution:
    def reverse_words(self, s):
        out, cur = "", ""
        for ch in s + " ":
            if ch == " ":
                if cur:
                    out += ("" if not out else " ") + cur
                cur = ""
            else:
                cur = ch + cur
        return out
""",
        mistake_hints={"wrong": "s[::-1] reverses the whole sentence, including word order. Reverse each word separately."},
    ),
    dict(
        id="br-capitalize-names",
        title="Capitalize Names",
        difficulty="Easy",
        tags=["Bridge", "String"],
        teach="""**Fundamentals used:** `split()`, indexing `w[0]` and slicing `w[1:]`, `upper()` and `lower()`, `join`.""",
        statement="""A sign-up form stored names in messy case. Given `name` (words separated by spaces, possibly several spaces or spaces at the ends), return it with each word's first letter uppercase and the rest lowercase, words separated by exactly one space.""",
        fn="fix_name", params=[("name", "str")], ret="str",
        examples=[dict(args=["aDA   lovelace"], explain="Each word fixed, extra spaces collapsed to one."),
                  dict(args=["  GRACE "], explain="Spaces at the ends are dropped.")],
        constraints=["0 <= len(name) <= 200", "Only letters and spaces."],
        hints=["`split()` handles the extra spaces for you.", "For one word: `w[0].upper() + w[1:].lower()`.", "Join the fixed words with one space."],
        solution="""class Solution:
    def fix_name(self, name: str) -> str:
        fixed = []
        for w in name.split():
            fixed.append(w[0].upper() + w[1:].lower())
        return " ".join(fixed)
""",
        walkthrough=[["fixed = []", "The cleaned words."],
                     ["for w in name.split():", "split() with no argument drops extra and outer spaces, so every w is a real non-empty word."],
                     ["fixed.append(w[0].upper() + w[1:].lower())", "First letter up, everything after it down. w[1:] is safe even for a one-letter word (it is just \"\")."],
                     ["return \" \".join(fixed)", "Exactly one space between words."]],
        approach="Split on whitespace, fix each word's case, join with single spaces.",
        complexity=["O(n)", "O(n)"],
        tests=[dict(args=[""], note="empty"), dict(args=["   "], note="only spaces"), dict(args=["a"], note="one-letter word"),
               dict(args=["ALL CAPS NAME"], note="all uppercase"), dict(args=["already Fine"], note="mixed"),
               dict(args=["x  y  z"], note="single letters with double spaces")],
        gen=lambda r: ["  ".join(word(r, r.randint(1, 5), "aBcDe") for _ in range(r.randint(0, 4)))],
        brute="""class Solution:
    def fix_name(self, name):
        return " ".join(w.capitalize() for w in name.split())
""",
        mistake_hints={"wrong": "Lowercase the rest of each word, and use split() (not split(\" \")) so extra spaces vanish.",
                       "IndexError": "Empty pieces from split(\" \") have no [0]. Use split() with no argument."},
    ),
    dict(
        id="br-remove-adjacent-repeats",
        title="Remove Adjacent Repeats",
        difficulty="Easy",
        tags=["Bridge", "Array"],
        teach="""**Fundamentals used:** building a new list, and comparing with its last item `out[-1]` (guarded by checking the list is not empty).""",
        statement="""A sensor sends the same reading many times in a row. Given `nums`, return a new list where any run of equal neighbors is shrunk to one copy. Non-neighboring repeats stay.""",
        fn="squash_repeats", params=[("nums", "List[int]")], ret="List[int]",
        examples=[dict(args=[[1, 1, 2, 2, 2, 1]], explain="Runs 1,1 and 2,2,2 shrink; the last 1 is not next to the first ones, so it stays."),
                  dict(args=[[4, 5]], explain="No neighbors are equal.")],
        constraints=["0 <= len(nums) <= 1000"],
        hints=["Build a new list.", "Only add x if the list is empty or its last item differs from x.", "`if not out or out[-1] != x: out.append(x)`"],
        solution="""class Solution:
    def squash_repeats(self, nums: List[int]) -> List[int]:
        out = []
        for x in nums:
            if not out or out[-1] != x:
                out.append(x)
        return out
""",
        walkthrough=[["out = []", "The cleaned list."],
                     ["for x in nums:", "Look at each reading in order."],
                     ["if not out or out[-1] != x:", "`not out` is True when out is empty, and Python stops checking there, so out[-1] is never read on an empty list. Otherwise compare with the last kept value."],
                     ["out.append(x)", "Keep x only if it starts a new run."],
                     ["return out", "One value per run."]],
        approach="Keep a value only when it differs from the last kept value.",
        complexity=["O(n)", "O(n)"],
        tests=[dict(args=[[]], note="empty"), dict(args=[[3]], note="single"), dict(args=[[3, 3, 3, 3]], note="all the same"),
               dict(args=[[1, 2, 1, 2]], note="alternating, nothing removed"), dict(args=[[0, 0, -1, -1]], note="zeros and negatives"),
               dict(args=[[5, 6, 6]], note="run at the end")],
        gen=lambda r: [ints(r, r.randint(0, 20), 0, 2)],
        brute="""class Solution:
    def squash_repeats(self, nums):
        return [nums[i] for i in range(len(nums)) if i == 0 or nums[i] != nums[i - 1]]
""",
        mistake_hints={"IndexError": "out[-1] fails while out is empty. Check `not out` first.",
                       "wrong": "Only neighbors count. A set would also remove the non-neighbor repeats, which must stay."},
    ),
    dict(
        id="br-second-largest",
        title="Second Largest Distinct Value",
        difficulty="Easy",
        tags=["Bridge", "Array", "Set", "Sorting"],
        teach="""**Fundamentals used:** `set` to drop duplicates, `sorted`, negative indexing, and an edge case check.""",
        statement="""Given a list `nums`, return the second largest **distinct** value. If there are fewer than two distinct values, return `-1`.""",
        fn="second_largest", params=[("nums", "List[int]")], ret="int",
        examples=[dict(args=[[4, 9, 9, 2]], explain="Distinct values are 2, 4, 9. The second largest is 4 (not the second 9)."),
                  dict(args=[[7, 7]], explain="Only one distinct value.")],
        constraints=["0 <= len(nums) <= 1000", "0 <= nums[i] <= 10^6"],
        hints=["Duplicates of the largest must not count. Which container removes duplicates?",
               "Sort the distinct values.", "If there are at least two, the answer is at index -2."],
        solution="""class Solution:
    def second_largest(self, nums: List[int]) -> int:
        values = sorted(set(nums))
        if len(values) < 2:
            return -1
        return values[-2]
""",
        walkthrough=[["values = sorted(set(nums))", "set removes duplicates so two 9s count once. sorted gives a list from small to large."],
                     ["if len(values) < 2: return -1", "Edge case first: empty list or all equal values have no second largest."],
                     ["return values[-2]", "-1 is the largest, -2 the one just below it."]],
        approach="Deduplicate, sort, take the second from the end. (A one-pass version tracks the top two values, which is O(n) instead of O(n log n).)",
        complexity=["O(n log n)", "O(n)"],
        tests=[dict(args=[[]], note="empty list"), dict(args=[[5]], note="single value"), dict(args=[[1, 2]], note="two values"),
               dict(args=[[3, 3, 3, 1]], note="largest repeated"), dict(args=[[0, 0, 0, 0]], note="all equal"),
               dict(args=[[10, 9, 8, 7]], note="descending input")],
        gen=lambda r: [ints(r, r.randint(0, 10), 0, 8)],
        brute="""class Solution:
    def second_largest(self, nums):
        if not nums:
            return -1
        top = max(nums)
        rest = [x for x in nums if x != top]
        return max(rest) if rest else -1
""",
        mistake_hints={"wrong": "Remove duplicates first: in [4, 9, 9] the answer is 4, not 9. Return -1 when fewer than 2 distinct values.",
                       "IndexError": "Check the number of distinct values before reading values[-2]."},
    ),
    dict(
        id="br-find-duplicates",
        title="Find the Duplicates",
        difficulty="Easy",
        tags=["Bridge", "Hash Map", "Sorting"],
        teach="""**Fundamentals used:** counting with a dict, filtering with a comprehension, `sorted`.""",
        statement="""Given a list `nums`, return a sorted list (smallest first) of the values that appear more than once. Each such value appears once in the answer.""",
        fn="duplicates", params=[("nums", "List[int]")], ret="List[int]",
        examples=[dict(args=[[4, 1, 4, 2, 1, 4]], explain="1 appears twice and 4 three times."), dict(args=[[1, 2, 3]], explain="No repeats.")],
        constraints=["0 <= len(nums) <= 1000"],
        hints=["Count how many times each value appears.", "Keep the values whose count is at least 2.", "Sort before returning."],
        solution="""class Solution:
    def duplicates(self, nums: List[int]) -> List[int]:
        counts = {}
        for x in nums:
            counts[x] = counts.get(x, 0) + 1
        return sorted(x for x in counts if counts[x] > 1)
""",
        walkthrough=[["counts = {}", "Value to number of appearances."],
                     ["counts[x] = counts.get(x, 0) + 1", "The counting pattern; .get starts new values at 0."],
                     ["x for x in counts if counts[x] > 1", "Looping over a dict gives its keys, so each value appears once here. Keep the ones seen more than once."],
                     ["return sorted(...)", "The answer must be smallest first."]],
        approach="Count with a dict, keep keys with count > 1, sort.",
        complexity=["O(n log n)", "O(n)"],
        tests=[dict(args=[[]], note="empty"), dict(args=[[5]], note="single"), dict(args=[[5, 5]], note="one pair"),
               dict(args=[[2, 2, 2, 2]], note="many copies listed once"), dict(args=[[-1, 3, -1, 3]], note="negatives, sorted output"),
               dict(args=[[9, 8, 9, 8, 7]], note="input order differs from sorted order")],
        gen=lambda r: [ints(r, r.randint(0, 15), -5, 5)],
        brute="""class Solution:
    def duplicates(self, nums):
        return sorted(set(x for x in nums if nums.count(x) > 1))
""",
        mistake_hints={"wrong": "List each repeated value once, and sort the result.", "KeyError": "Use counts.get(x, 0) + 1."},
    ),
    dict(
        id="br-merge-counts",
        title="Merge Two Tallies",
        difficulty="Easy",
        tags=["Bridge", "Hash Map"],
        teach="""**Fundamentals used:** looping over a dict with `.items()`, `.get` with a default, copying a dict.""",
        statement="""Two stores counted their sales by product name. Given dicts `a` and `b` (name to count), return one dict with the total count for every product that appears in either.""",
        fn="merge_counts", params=[("a", "Dict[str, int]"), ("b", "Dict[str, int]")], ret="Dict[str, int]",
        examples=[dict(args=[{"pen": 3, "cup": 1}, {"cup": 4, "hat": 2}], explain="cup appears in both: 1 + 4 = 5."),
                  dict(args=[{}, {"pen": 1}], explain="First store sold nothing.")],
        constraints=["0 <= len(a), len(b) <= 500", "0 <= counts <= 1000"],
        hints=["Start with a copy of `a`.", "Then go through every item of `b`.", "`total[name] = total.get(name, 0) + count`"],
        solution="""class Solution:
    def merge_counts(self, a: Dict[str, int], b: Dict[str, int]) -> Dict[str, int]:
        total = dict(a)
        for name, count in b.items():
            total[name] = total.get(name, 0) + count
        return total
""",
        walkthrough=[["total = dict(a)", "A copy of a, so we do not change the caller's dict. `total = a` would NOT copy; both names would point at the same dict."],
                     ["for name, count in b.items():", ".items() gives (key, value) pairs; unpack them into two names."],
                     ["total[name] = total.get(name, 0) + count", "Add b's count to whatever a had (0 if a did not have it)."],
                     ["return total", "Every product from either store."]],
        approach="Copy one dict, add the other one's counts with .get defaults.",
        complexity=["O(len(a) + len(b))", "O(len(a) + len(b))"],
        tests=[dict(args=[{}, {}], note="both empty"), dict(args=[{"x": 1}, {}], note="second empty"),
               dict(args=[{"x": 1}, {"x": 1}], note="same single key"), dict(args=[{"x": 0}, {"y": 0}], note="zero counts are kept"),
               dict(args=[{"a": 1, "b": 2}, {"c": 3, "d": 4}], note="no overlap"),
               dict(args=[{"a": 5, "b": 5}, {"b": 5, "a": 5}], note="full overlap")],
        gen=lambda r: [{word(r, 1, "abcde"): r.randint(0, 9) for _ in range(r.randint(0, 4))},
                       {word(r, 1, "abcde"): r.randint(0, 9) for _ in range(r.randint(0, 4))}],
        brute="""class Solution:
    def merge_counts(self, a, b):
        return {k: a.get(k, 0) + b.get(k, 0) for k in set(a) | set(b)}
""",
        mistake_hints={"KeyError": "A name may be in only one dict. Use .get(name, 0).",
                       "wrong": "{**a, **b} overwrites instead of adding. Add the counts."},
    ),
    dict(
        id="br-max-per-category",
        title="Best Score per Category",
        difficulty="Easy",
        tags=["Bridge", "Hash Map"],
        teach="""**Fundamentals used:** unpacking pairs in a loop, a dict that stores the best value so far for each key.""",
        statement="""You are given a list of records `[category, score]`. Return a dict mapping each category to the highest score seen for it.""",
        fn="best_per_category", params=[("records", "List[List[Any]]")], ret="Dict[str, int]",
        examples=[dict(args=[[["math", 70], ["art", 85], ["math", 92]]], explain="math has 70 and 92, so 92."),
                  dict(args=[[["x", -5], ["x", -9]]], explain="Highest of two negatives is -5.")],
        constraints=["0 <= len(records) <= 1000", "-1000 <= score <= 1000"],
        hints=["Unpack each record with `for cat, score in records:`.", "If the category is new, store the score.",
               "Otherwise keep the bigger of the stored score and this one."],
        solution="""class Solution:
    def best_per_category(self, records: List[List[Any]]) -> Dict[str, int]:
        best = {}
        for cat, score in records:
            if cat not in best or score > best[cat]:
                best[cat] = score
        return best
""",
        walkthrough=[["best = {}", "Category to highest score so far."],
                     ["for cat, score in records:", "Each record is a two-item list; unpack it."],
                     ["if cat not in best or score > best[cat]:", "New category: store it. Known category: replace only if this score is higher. The `not in` check runs first, so best[cat] is never read for a missing key."],
                     ["best[cat] = score", "Record the new best."],
                     ["return best", "One entry per category."]],
        approach="Dict of best-so-far per key. Do not start at 0: negative scores would be wrong.",
        complexity=["O(n)", "O(k) for k categories"],
        tests=[dict(args=[[]], note="no records"), dict(args=[[["a", 0]]], note="single record"),
               dict(args=[[["a", -1], ["a", -2]]], note="negatives: starting at 0 would be wrong"),
               dict(args=[[["a", 3], ["a", 3]]], note="tie"), dict(args=[[["a", 1], ["b", 2], ["c", 3]]], note="all different categories"),
               dict(args=[[["a", 1], ["a", 5], ["a", 2]]], note="best in the middle")],
        gen=lambda r: [[[r.choice(["math", "art", "cs"]), r.randint(-20, 20)] for _ in range(r.randint(0, 10))]],
        brute="""class Solution:
    def best_per_category(self, records):
        cats = set(c for c, _ in records)
        return {c: max(s for k, s in records if k == c) for c in cats}
""",
        mistake_hints={"wrong": "Do not start each category at 0; scores can be negative. Store the first score you see.",
                       "KeyError": "Check `cat not in best` before reading best[cat]."},
    ),
    dict(
        id="br-first-unique-char",
        title="First Character That Appears Once",
        difficulty="Easy",
        tags=["Bridge", "Hash Map", "String"],
        teach="""**Fundamentals used:** two passes: count with a dict, then `enumerate` to find the first position that qualifies.""",
        statement="""Given a string `s`, return the index of the first character that appears exactly once in `s`. If there is none, return `-1`.""",
        fn="first_single", params=[("s", "str")], ret="int",
        examples=[dict(args=["banana"], explain="b appears once and is at index 0."), dict(args=["abab"], explain="Every character repeats.")],
        constraints=["0 <= len(s) <= 1000"],
        hints=["First count every character.", "Then walk the string again, in order.",
               "Return the first index whose character has count 1."],
        solution="""class Solution:
    def first_single(self, s: str) -> int:
        counts = {}
        for ch in s:
            counts[ch] = counts.get(ch, 0) + 1
        for i, ch in enumerate(s):
            if counts[ch] == 1:
                return i
        return -1
""",
        walkthrough=[["counts = {} ... counts[ch] = counts.get(ch, 0) + 1", "Pass 1: how often each character appears in the whole string. You need the full count before you can say anything appears once."],
                     ["for i, ch in enumerate(s):", "Pass 2 in original order, with positions, because we return an index."],
                     ["if counts[ch] == 1: return i", "First character with count exactly 1 is the answer."],
                     ["return -1", "No character appears once."]],
        approach="Count, then scan in order for the first count of 1. Two O(n) passes.",
        complexity=["O(n)", "O(k) for k distinct characters"],
        tests=[dict(args=[""], note="empty"), dict(args=["z"], note="single character"), dict(args=["aabbc"], note="answer at the end"),
               dict(args=["aa"], note="all repeated"), dict(args=["aAb"], note="case sensitive: a and A differ"),
               dict(args=["xyzx"], note="answer is not the first character")],
        gen=lambda r: [word(r, r.randint(0, 10), "abcd")],
        brute="""class Solution:
    def first_single(self, s):
        for i in range(len(s)):
            if s.count(s[i]) == 1:
                return i
        return -1
""",
        mistake_hints={"wrong": "Return the index, not the character. And count the whole string before deciding.",
                       "TLE": "s.count inside a loop is O(n^2). Count once with a dict."},
    ),
    dict(
        id="br-average-ignoring-none",
        title="Average Ignoring Missing Values",
        difficulty="Easy",
        tags=["Bridge", "Array", "Math"],
        teach="""**Fundamentals used:** checking `x is None`, float division `/`, and an empty-case guard before dividing.""",
        statement="""A survey stores missing answers as `None`. Given `values`, return the average of the numbers that are not `None`. If there are no numbers at all, return `0.0`.""",
        fn="average_present", params=[("values", "List[Optional[int]]")], ret="float",
        compare="float",
        examples=[dict(args=[[4, None, 2, None]], explain="(4 + 2) / 2 = 3.0."), dict(args=[[None, None]], explain="Nothing to average.")],
        constraints=["0 <= len(values) <= 1000", "Numbers are between -1000 and 1000."],
        hints=["Keep a sum and a count of real numbers.", "Skip items where `x is None`.", "If the count is 0 return 0.0, otherwise sum / count."],
        solution="""class Solution:
    def average_present(self, values: List[Optional[int]]) -> float:
        total = 0
        count = 0
        for x in values:
            if x is not None:
                total += x
                count += 1
        if count == 0:
            return 0.0
        return total / count
""",
        walkthrough=[["total = 0 / count = 0", "Sum and number of real answers."],
                     ["if x is not None:", "Use `is not None`, not `if x:`. `if x:` would also skip a real answer of 0."],
                     ["total += x; count += 1", "Include this number."],
                     ["if count == 0: return 0.0", "Guard against dividing by zero when everything is missing (or the list is empty)."],
                     ["return total / count", "`/` always gives a float in Python 3, so 3 / 2 is 1.5."]],
        approach="Sum and count the present values; guard the empty case; divide.",
        complexity=["O(n)", "O(1)"],
        tests=[dict(args=[[]], note="empty list"), dict(args=[[0, None]], note="0 is a real value, not missing"),
               dict(args=[[5]], note="single number"), dict(args=[[1, 2]], note="non-integer average 1.5"),
               dict(args=[[-3, None, 3]], note="average of zero with negatives"), dict(args=[[None, 7, None]], note="one real value among None")],
        gen=lambda r: [[None if r.random() < 0.3 else r.randint(-10, 10) for _ in range(r.randint(0, 10))]],
        brute="""class Solution:
    def average_present(self, values):
        nums = [v for v in values if v is not None]
        return sum(nums) / len(nums) if nums else 0.0
""",
        mistake_hints={"ZeroDivisionError": "If there are no real numbers, return 0.0 before dividing.",
                       "wrong": "`if x:` skips zeros. Use `if x is not None:`.",
                       "TypeError": "You added None to a number. Skip None values first."},
    ),
    dict(
        id="br-biggest-jump",
        title="Biggest Jump Between Neighbors",
        difficulty="Easy",
        tags=["Bridge", "Array"],
        teach="""**Fundamentals used:** `range(1, n)` over neighbor pairs, `abs`, and a best-so-far variable.""",
        statement="""Daily temperatures are in `temps`. Return the largest absolute difference between two consecutive days. If there are fewer than two days, return 0.""",
        fn="biggest_jump", params=[("temps", "List[int]")], ret="int",
        examples=[dict(args=[[50, 55, 41, 44]], explain="Jumps are 5, 14, 3. The largest is 14."), dict(args=[[30]], explain="One day has no neighbors.")],
        constraints=["0 <= len(temps) <= 1000"],
        hints=["Look at each pair temps[i - 1], temps[i].", "`abs(a - b)` ignores the direction.", "Start best at 0 and keep the max."],
        solution="""class Solution:
    def biggest_jump(self, temps: List[int]) -> int:
        best = 0
        for i in range(1, len(temps)):
            jump = abs(temps[i] - temps[i - 1])
            if jump > best:
                best = jump
        return best
""",
        walkthrough=[["best = 0", "Starting at 0 is safe here: an absolute difference is never negative, and 0 is the answer for short lists."],
                     ["for i in range(1, len(temps)):", "Each i pairs today with yesterday (i - 1). Empty and one-day lists skip the loop."],
                     ["jump = abs(temps[i] - temps[i - 1])", "Size of the change, up or down."],
                     ["if jump > best: best = jump", "Keep the largest seen."],
                     ["return best", "The biggest jump."]],
        approach="One pass over neighbor pairs keeping the max absolute difference.",
        complexity=["O(n)", "O(1)"],
        tests=[dict(args=[[]], note="empty"), dict(args=[[5, 5]], note="no change"), dict(args=[[10, 0]], note="drop counts (absolute value)"),
               dict(args=[[-5, 5]], note="negative to positive"), dict(args=[[1, 2, 3, 100]], note="jump at the end"),
               dict(args=[[100, 1, 2, 3]], note="jump at the start")],
        gen=lambda r: [ints(r, r.randint(0, 15), -50, 50)],
        brute="""class Solution:
    def biggest_jump(self, temps):
        return max([abs(a - b) for a, b in zip(temps, temps[1:])], default=0)
""",
        mistake_hints={"wrong": "Use abs() so drops count as much as rises.", "IndexError": "temps[i + 1] at the last i goes past the end. Use range(1, len(temps)) with temps[i - 1]."},
    ),
    dict(
        id="br-above-average",
        title="Count Above Average",
        difficulty="Easy",
        tags=["Bridge", "Array", "Math"],
        teach="""**Fundamentals used:** `sum` and `len`, then a second loop that uses the result of the first.""",
        statement="""Given a list of scores, return how many scores are strictly greater than the average of all scores. An empty list gives 0.""",
        fn="count_above_average", params=[("scores", "List[int]")], ret="int",
        examples=[dict(args=[[1, 2, 3, 10]], explain="Average is 4. Only 10 is above it."), dict(args=[[5, 5, 5]], explain="Nobody is strictly above 5.")],
        constraints=["0 <= len(scores) <= 1000"],
        hints=["You need the average before you can compare, so this takes two passes.", "Guard the empty list before dividing.",
               "Count scores with `s > avg`."],
        solution="""class Solution:
    def count_above_average(self, scores: List[int]) -> int:
        if not scores:
            return 0
        avg = sum(scores) / len(scores)
        return sum(1 for s in scores if s > avg)
""",
        walkthrough=[["if not scores: return 0", "Empty list: no average exists and dividing by len 0 would crash."],
                     ["avg = sum(scores) / len(scores)", "First pass (inside sum): the average, as a float."],
                     ["return sum(1 for s in scores if s > avg)", "Second pass: add 1 for each score strictly above it. This is a compact way to count."]],
        approach="Compute the average, then count values above it.",
        complexity=["O(n)", "O(1)"],
        tests=[dict(args=[[]], note="empty"), dict(args=[[7]], note="single score equals the average"),
               dict(args=[[1, 2]], note="average 1.5 is not a whole number"), dict(args=[[-4, 0, 4]], note="negatives"),
               dict(args=[[0, 0, 0, 100]], note="one outlier"), dict(args=[[3, 3, 4, 4]], note="half above")],
        gen=lambda r: [ints(r, r.randint(0, 12), -20, 20)],
        brute="""class Solution:
    def count_above_average(self, scores):
        n = len(scores)
        return len([s for s in scores if s * n > sum(scores)])
""",
        mistake_hints={"ZeroDivisionError": "Return 0 for an empty list before dividing.",
                       "wrong": "Strictly greater (>), and use / so the average keeps its fraction (// would round down)."},
    ),
    dict(
        id="br-longest-word",
        title="Longest Word in a Sentence",
        difficulty="Easy",
        tags=["Bridge", "String"],
        teach="""**Fundamentals used:** `split()`, a best-so-far variable, and a tie rule handled by using `>` instead of `>=`.""",
        statement="""Given a sentence `s`, return its longest word. If several words share the longest length, return the first one. If there are no words, return `""`.""",
        fn="longest_word", params=[("s", "str")], ret="str",
        examples=[dict(args=["I love data science"], explain="\"science\" has 7 letters."),
                  dict(args=["cat dog"], explain="Both have 3 letters; cat comes first.")],
        constraints=["0 <= len(s) <= 1000", "Only letters and spaces."],
        hints=["Split into words.", "Track the best word so far, starting with \"\".", "Replace it only when a word is strictly longer."],
        solution="""class Solution:
    def longest_word(self, s: str) -> str:
        best = ""
        for w in s.split():
            if len(w) > len(best):
                best = w
        return best
""",
        walkthrough=[["best = \"\"", "Starting with the empty string means any real word beats it, and an empty sentence returns \"\"."],
                     ["for w in s.split():", "Each word in order."],
                     ["if len(w) > len(best): best = w", "Strictly longer only. A word of equal length does not replace the earlier one, which is the tie rule."],
                     ["return best", "The first longest word."]],
        approach="Scan words keeping the first strictly longest.",
        complexity=["O(n)", "O(n)"],
        tests=[dict(args=[""], note="empty"), dict(args=["   "], note="only spaces"), dict(args=["a"], note="single letter"),
               dict(args=["ab cd ef"], note="three-way tie returns the first"), dict(args=["a bb ccc"], note="longest last"),
               dict(args=["ccc bb a"], note="longest first")],
        gen=lambda r: [" ".join(word(r, r.randint(1, 5)) for _ in range(r.randint(0, 6)))],
        brute="""class Solution:
    def longest_word(self, s):
        words = s.split()
        return max(words, key=len) if words else ""
""",
        mistake_hints={"wrong": "Use > (not >=) so ties keep the first word."},
    ),
    dict(
        id="br-missing-number",
        title="The Missing Ticket Number",
        difficulty="Easy",
        tags=["Bridge", "Math", "Set"],
        teach="""**Fundamentals used:** `range`, a set for fast lookups (or the sum formula 1 + ... + n = n(n+1)/2).""",
        statement="""Tickets were numbered 1 to `n`. Exactly one ticket is missing. Given the list `tickets` of the `n - 1` remaining numbers (in any order), return the missing number.""",
        fn="missing_ticket", params=[("tickets", "List[int]")], ret="int",
        examples=[dict(args=[[3, 1, 5, 2]], explain="n is 5 (4 tickets plus the missing one). 4 is missing."),
                  dict(args=[[]], explain="n is 1 and the only ticket, 1, is missing.")],
        constraints=["0 <= len(tickets) <= 1000", "The values are distinct and between 1 and len(tickets) + 1."],
        hints=["How big is n? One more than the number of tickets you have.", "Put the tickets in a set and check 1 to n.",
               "Or: the sum of 1..n minus the sum of the tickets."],
        solution="""class Solution:
    def missing_ticket(self, tickets: List[int]) -> int:
        n = len(tickets) + 1
        have = set(tickets)
        for t in range(1, n + 1):
            if t not in have:
                return t
        return -1
""",
        walkthrough=[["n = len(tickets) + 1", "One ticket is missing, so the full count is one more than what we have."],
                     ["have = set(tickets)", "A set makes each `in` check O(1). With the list it would be O(n) each, O(n^2) overall."],
                     ["for t in range(1, n + 1):", "Every number that should exist, 1 through n."],
                     ["if t not in have: return t", "The first number we do not have is the missing one."],
                     ["return -1", "Never reached for valid input, but every path should return something."]],
        approach="Build a set of the tickets and find the number from 1 to n that is not in it. The sum trick also works in O(1) extra space.",
        complexity=["O(n)", "O(n)"],
        tests=[dict(args=[[1]], note="n = 2, missing the last"), dict(args=[[2]], note="n = 2, missing the first"),
               dict(args=[[1, 2, 3, 4]], note="missing the largest"), dict(args=[[2, 3, 4, 5]], note="missing 1"),
               dict(args=[[5, 4, 3, 1]], note="unsorted input"), dict(args=[[1, 3]], note="missing the middle")],
        gen=lambda r: (lambda n: (lambda miss: [r.sample([x for x in range(1, n + 1) if x != miss], n - 1)])(r.randint(1, n)))(r.randint(1, 30)),
        brute="""class Solution:
    def missing_ticket(self, tickets):
        n = len(tickets) + 1
        return n * (n + 1) // 2 - sum(tickets)
""",
        mistake_hints={"wrong": "n is len(tickets) + 1, and the range must include n (range(1, n + 1)).",
                       "TLE": "`t not in tickets` on a list is slow. Turn tickets into a set first."},
    ),
    dict(
        id="br-compress-runs",
        title="Compress Runs of Letters",
        difficulty="Easy",
        tags=["Bridge", "String"],
        teach="""**Fundamentals used:** a run counter, comparing a character with the one before it, building a string from a list of pieces and `"".join`.""",
        statement="""Given a string `s` of lowercase letters, return a compressed version: each run of the same letter becomes the letter followed by the run length. For example `"aaabcc"` becomes `"a3b1c2"`. An empty string stays empty.""",
        fn="compress", params=[("s", "str")], ret="str",
        examples=[dict(args=["aaabcc"], explain="Runs: aaa, b, cc."), dict(args=["abca"], explain="The two a's are not neighbors, so each is its own run.")],
        constraints=["0 <= len(s) <= 1000", "Only lowercase letters."],
        hints=["Walk the string keeping the current letter and how long its run is.",
               "When the letter changes, write down the finished run and start a new one.",
               "Do not forget to write the last run after the loop."],
        solution="""class Solution:
    def compress(self, s: str) -> str:
        if not s:
            return ""
        pieces = []
        run_char, run_len = s[0], 1
        for ch in s[1:]:
            if ch == run_char:
                run_len += 1
            else:
                pieces.append(run_char + str(run_len))
                run_char, run_len = ch, 1
        pieces.append(run_char + str(run_len))
        return "".join(pieces)
""",
        walkthrough=[["if not s: return \"\"", "Edge case first, so s[0] below is safe."],
                     ["pieces = []", "Collect parts like \"a3\" and join once at the end (cheaper than += on a string in a loop)."],
                     ["run_char, run_len = s[0], 1", "The first character starts the first run, of length 1."],
                     ["for ch in s[1:]:", "Every character after the first."],
                     ["if ch == run_char: run_len += 1", "Same letter: the run grows."],
                     ["else: pieces.append(run_char + str(run_len)); run_char, run_len = ch, 1", "Letter changed: save the finished run (str() turns the number into text), then start a new run."],
                     ["pieces.append(run_char + str(run_len))", "The loop only saves a run when a new one starts, so the last run must be saved here. Forgetting this is the classic bug."],
                     ["return \"\".join(pieces)", "Glue the pieces with nothing between them."]],
        approach="Track the current run; flush it when the letter changes and once more at the end.",
        complexity=["O(n)", "O(n)"],
        tests=[dict(args=[""], note="empty string"), dict(args=["a"], note="single letter"), dict(args=["aaaa"], note="one long run"),
               dict(args=["ab"], note="two runs of 1"), dict(args=["aaaaaaaaaaaa"], note="run length with two digits"),
               dict(args=["abbbb"], note="last run is the long one (catches the missing final flush)")],
        gen=lambda r: [word(r, r.randint(0, 15), "aab")],
        brute="""class Solution:
    def compress(self, s):
        out = ""
        i = 0
        while i < len(s):
            j = i
            while j < len(s) and s[j] == s[i]:
                j += 1
            out += s[i] + str(j - i)
            i = j
        return out
""",
        mistake_hints={"wrong": "Did you add the last run after the loop? Also each run needs its count even when it is 1.",
                       "TypeError": "Convert the count with str() before adding it to a letter.",
                       "IndexError": "Handle the empty string before reading s[0]."},
    ),
]


# ---------- "Learn this problem" walkthroughs and guided steps (second pass) ----------
# chunks are (number_of_solution_lines, explanation); _attach_learn slices the reference solution so the chunks
# always join back into exactly the full solution.

def _hdr(desc):
    return "The method header from the starter code (`self` is just the object; ignore it). " + desc


def _mcq(q, options, answer, explain):
    return dict(kind="mcq", q=q, options=options, answer=answer, explain=explain)


def _fill(q, code, blanks, explain):
    return dict(kind="fill", q=q, code=code, blanks=blanks, explain=explain)


LEARN = {
    "br-running-total": dict(
        restate="You get a list of amounts. For each position, report the total of everything up to and including it. [3, 1, 4, 2] gives [3, 4, 8, 10].",
        brute="""For each position i, add up `nums[0..i]` from scratch: `sum(nums[:i + 1])`. That is 1 + 2 + ... + n additions, O(n^2). For 10^5 amounts that is about 5 billion steps.

In code:

```python
class Solution:
    def running_totals(self, nums: List[int]) -> List[int]:
        out = []
        for i in range(len(nums)):
            total = 0
            for j in range(i + 1):  # start again from position 0
                total += nums[j]
            out.append(total)
        return out
```""",
        insight="Each answer is the previous answer plus one new number. So keep a single running total and never re-add old numbers: O(n). This running total is called a **prefix sum**, a tool you will see again in Arrays & Hashing.",
        trace="""Example 1, nums = [3, 1, 4, 2].

| x | total | out |
| --- | --- | --- |
| 3 | 3 | [3] |
| 1 | 4 | [3, 4] |
| 4 | 8 | [3, 4, 8] |
| 2 | 10 | [3, 4, 8, 10] |""",
        chunks=[(2, _hdr("`nums` is the list of amounts; we return a list of totals.")),
                (2, "Setup before the loop: `out = []` will hold one total per position, and `total = 0` is the sum so far. Both must be outside the loop so they carry over."),
                (3, "`for x in nums:` visits each amount once. `total += x` brings the sum up to date. `out.append(total)` records the total at this position."),
                (1, "`return out`. An empty input never enters the loop and returns [].")],
    ),
    "br-count-vowels": dict(
        restate="You get some text. Count how many characters are a, e, i, o or u, upper or lower case. \"Data Science\" has 5.",
        brute="""Calling `s.count(v)` for each of the 10 vowel characters is 10 passes, still O(n). A single loop is the clearer version, and every character must be looked at anyway, so O(n) is the best possible.

In code:

```python
class Solution:
    def count_vowels(self, s: str) -> int:
        total = 0
        for v in "aeiouAEIOU":
            total += s.count(v)  # one full pass per vowel
        return total
```""",
        insight="Loop over characters, lowercase each one, and test membership with `in \"aeiou\"`. Lowercasing means you only list the vowels once.",
        trace="""Example 1, s = "Data Science".

| ch | lower in vowels? | count |
| --- | --- | --- |
| D | no | 0 |
| a | yes | 1 |
| t | no | 1 |
| a | yes | 2 |
| (space), S, c | no | 2 |
| i | yes | 3 |
| e | yes | 4 |
| n, c | no | 4 |
| e | yes | 5 |""",
        chunks=[(2, _hdr("`s` is the text.")),
                (1, "`count = 0` before the loop."),
                (3, "`for ch in s:` visits every character. `ch.lower() in \"aeiou\"` treats A and a the same and checks if it is a vowel. `count += 1` when it is."),
                (1, "`return count`.")],
    ),
    "br-check-sorted": dict(
        restate="You get a list. Return True if each item is at least as big as the one before it, otherwise False. [1, 2, 2, 5] is True; [1, 3, 2] is False.",
        brute="""`return nums == sorted(nums)` is correct but sorts the whole list, O(n log n), and makes a copy. Checking neighbors is O(n) with no copy.

In code:

```python
class Solution:
    def is_sorted(self, nums: List[int]) -> bool:
        return nums == sorted(nums)
```""",
        insight="A list is sorted exactly when **every neighboring pair** is in order. So you only compare `nums[i - 1]` and `nums[i]`, and you can stop at the first bad pair.",
        trace="""Example 2, nums = [1, 3, 2] (Example 1 just passes every pair).

1. i = 1: compare 1 and 3. Fine.
2. i = 2: compare 3 and 2. 2 < 3, return False.""",
        chunks=[(2, _hdr("`nums` is the list; return a bool.")),
                (3, "`for i in range(1, len(nums)):` starts at 1 so `nums[i - 1]` always exists (and lists of 0 or 1 items skip the loop). `if nums[i] < nums[i - 1]: return False` stops at the first drop; equal neighbors are allowed."),
                (1, "`return True` after the loop: every pair was checked and none dropped.")],
    ),
    "br-ping-pong-labels": dict(
        restate="For each number 1 to n, write a label: PingPong for multiples of both 3 and 4, Ping for multiples of 3, Pong for multiples of 4, otherwise the number as text. Return the list of labels.",
        brute="""One loop with an if/elif chain is already optimal: there are n labels to produce, so O(n). The challenge is the order of the checks, not speed.

In code:

```python
class Solution:
    def seat_labels(self, n: int) -> List[str]:
        out = []
        for x in range(1, n + 1):
            if x % 3 == 0 and x % 4 == 0:  # "both" must be checked first
                out.append("PingPong")
            elif x % 3 == 0:
                out.append("Ping")
            elif x % 4 == 0:
                out.append("Pong")
            else:
                out.append(str(x))
        return out
```""",
        insight="In an if/elif chain only the **first** true branch runs. The most specific case (multiple of both, which means multiple of 12) must come first, or 12 would be caught by the Ping branch.",
        trace="""Example 1, n = 6.

| x | x%12 | x%3 | x%4 | label |
| --- | --- | --- | --- | --- |
| 1 | 1 | 1 | 1 | "1" |
| 2 | 2 | 2 | 2 | "2" |
| 3 | 3 | 0 | 3 | "Ping" |
| 4 | 4 | 1 | 0 | "Pong" |
| 5 | 5 | 2 | 1 | "5" |
| 6 | 6 | 0 | 2 | "Ping" |""",
        chunks=[(2, _hdr("`n` is the last seat number; return a list of strings.")),
                (2, "`out = []` collects labels. `range(1, n + 1)` gives 1 through n; the + 1 includes n."),
                (2, "Check the combined case first: a multiple of both 3 and 4 is a multiple of 12."),
                (4, "Then the single cases with elif, so they only run when the earlier tests failed."),
                (2, "`else:` no rule matched, so the label is the number turned into text with `str(x)`."),
                (1, "`return out`.")],
    ),
    "br-reverse-each-word": dict(
        restate="You get a sentence. Flip the letters inside each word, but keep the words in the same order. \"hello data world\" becomes \"olleh atad dlrow\".",
        brute="""Reversing the whole sentence with `s[::-1]` is the tempting mistake: it also reverses the word order. Doing it character by character is O(n) but fiddly. split, reverse, join is also O(n) and clean.

In code:

```python
class Solution:
    def reverse_words(self, s: str) -> str:
        words = []
        cur = ""
        for ch in s + " ":  # the extra space makes sure the last word is saved
            if ch == " ":
                if cur:
                    words.append(cur)
                cur = ""
            else:
                cur = ch + cur  # adding at the front reverses the word
        return " ".join(words)
```""",
        insight="Break the problem into string tools you know: `split()` into words, `w[::-1]` on each word, `\" \".join(...)` to put them back.",
        trace="""Example 1, s = "hello data world".

1. split: ["hello", "data", "world"].
2. reverse each: ["olleh", "atad", "dlrow"].
3. join with spaces: "olleh atad dlrow".""",
        chunks=[(2, _hdr("`s` is the sentence.")),
                (1, "`words = s.split()` gives the words in order."),
                (1, "`flipped = [w[::-1] for w in words]` reverses each word with a slice; the list keeps the word order."),
                (1, "`return \" \".join(flipped)` glues them back with single spaces.")],
    ),
    "br-capitalize-names": dict(
        restate="You get a name with messy capitals and spacing. Return it with each word's first letter capital, the rest lowercase, and one space between words. \"aDA   lovelace\" becomes \"Ada Lovelace\".",
        brute="""Walking character by character, tracking whether you are at the start of a word, works in O(n) but is easy to get wrong. split, fix, join is also O(n) and much simpler.

In code:

```python
class Solution:
    def fix_name(self, name: str) -> str:
        out = ""
        pending_space = False  # saw a space since the last word?
        start_of_word = True
        for ch in name:
            if ch == " ":
                start_of_word = True
            elif start_of_word:
                if out:
                    out += " "  # exactly one space between words
                out += ch.upper()
                start_of_word = False
            else:
                out += ch.lower()
        return out
```""",
        insight="`split()` (no argument) already removes extra and outer spaces. For each word: `w[0].upper() + w[1:].lower()`. Then join with one space.",
        trace="""Example 1, name = "aDA   lovelace".

1. split: ["aDA", "lovelace"].
2. "aDA": "A" + "da" = "Ada".
3. "lovelace": "L" + "ovelace" = "Lovelace".
4. join: "Ada Lovelace".""",
        chunks=[(2, _hdr("`name` is the messy name.")),
                (3, "`fixed = []` collects cleaned words. `for w in name.split():` gives only real, non-empty words. `w[0].upper() + w[1:].lower()` capitalizes the first letter and lowercases the rest; `w[1:]` is \"\" for one-letter words, so it is safe."),
                (1, "`return \" \".join(fixed)`: exactly one space between words.")],
    ),
    "br-remove-adjacent-repeats": dict(
        restate="You get a list of readings. When the same value repeats several times in a row, keep only one. Repeats that are not next to each other stay. [1, 1, 2, 2, 2, 1] becomes [1, 2, 1].",
        brute="""Removing items from the list while looping skips items and costs O(n) per removal. Building a new list is O(n) and safe.

In code:

```python
class Solution:
    def squash_repeats(self, nums: List[int]) -> List[int]:
        out = list(nums)
        i = 1
        while i < len(out):
            if out[i] == out[i - 1]:
                out.pop(i)  # O(n): everything after i shifts left, so don't move i
            else:
                i += 1
        return out
```""",
        insight="A value starts a new run exactly when it differs from the **last value you kept**. Compare with `out[-1]`, guarding the empty case with `not out` first.",
        trace="""Example 1, nums = [1, 1, 2, 2, 2, 1].

| x | out[-1] | keep? | out |
| --- | --- | --- | --- |
| 1 | (empty) | yes | [1] |
| 1 | 1 | no | [1] |
| 2 | 1 | yes | [1, 2] |
| 2 | 2 | no | [1, 2] |
| 2 | 2 | no | [1, 2] |
| 1 | 2 | yes | [1, 2, 1] |""",
        chunks=[(2, _hdr("`nums` is the list of readings.")),
                (1, "`out = []` is the cleaned list."),
                (3, "`for x in nums:` each reading in order. `if not out or out[-1] != x:` is True when out is empty (Python stops there, so out[-1] is never read on an empty list) or when x differs from the last kept value. Then `out.append(x)`."),
                (1, "`return out`.")],
    ),
    "br-second-largest": dict(
        restate="You get a list of numbers. Return the second biggest **different** value, or -1 if there are not two different values. In [4, 9, 9, 2] the answer is 4, not 9.",
        brute="""Sorting the raw list and taking `nums[-2]` is wrong when the largest repeats (it gives 9). Dedupe first. Sorting the distinct values is O(n log n), fine here; a one-pass top-two tracker is O(n).

In code:

```python
class Solution:
    def second_largest(self, nums: List[int]) -> int:
        distinct = sorted(set(nums))  # remove repeats, then sort small to large
        if len(distinct) < 2:
            return -1
        return distinct[-2]
```""",
        insight="\"Distinct\" in the statement means: remove duplicates first, with a set. Then the answer is the second from the end of the sorted distinct values. Handle fewer than two distinct values before indexing.",
        trace="""Example 1, nums = [4, 9, 9, 2].

1. set: {2, 4, 9}.
2. sorted: [2, 4, 9].
3. 3 values, so at least 2. values[-2] is 4. Return 4.""",
        chunks=[(2, _hdr("`nums` is the list.")),
                (1, "`values = sorted(set(nums))`: set removes duplicates, sorted makes an ascending list."),
                (2, "Edge case: fewer than two distinct values means there is no second largest, so return -1. Doing this before indexing avoids IndexError."),
                (1, "`return values[-2]`: -1 is the largest, -2 the next one down.")],
    ),
    "br-find-duplicates": dict(
        restate="You get a list. Return the values that appear more than once, each listed once, smallest first. [4, 1, 4, 2, 1, 4] gives [1, 4].",
        brute="""For each value call `nums.count(x)`: each count scans the list, so O(n^2). For 10^5 values that is 10^10 steps.

In code:

```python
class Solution:
    def duplicates(self, nums: List[int]) -> List[int]:
        out = []
        for x in nums:
            if nums.count(x) > 1 and x not in out:  # count scans the whole list
                out.append(x)
        out.sort()
        return out
```""",
        insight="Count everything once with a dict (O(n)), then keep the keys whose count is at least 2, then sort.",
        trace="""Example 1, nums = [4, 1, 4, 2, 1, 4].

1. counts after the loop: {4: 3, 1: 2, 2: 1}.
2. keys with count > 1: 4, 1.
3. sorted: [1, 4].""",
        chunks=[(2, _hdr("`nums` is the list.")),
                (3, "Build the counts: `counts = {}` then for each x, `counts[x] = counts.get(x, 0) + 1`. `.get` starts new values at 0."),
                (1, "`sorted(x for x in counts if counts[x] > 1)`: looping over a dict gives each key once, we keep the repeated ones, and sorted returns them smallest first.")],
    ),
    "br-merge-counts": dict(
        restate="You get two dicts of product counts. Return one dict where each product's count is the sum from both. {pen: 3, cup: 1} and {cup: 4, hat: 2} give {pen: 3, cup: 5, hat: 2}.",
        brute="""`{**a, **b}` merges keys but **overwrites** cup with 4 instead of adding. Looping over the union of keys with `.get` on both works and is O(len(a) + len(b)), same as the solution.

In code:

```python
class Solution:
    def merge_counts(self, a: Dict[str, int], b: Dict[str, int]) -> Dict[str, int]:
        out = {}
        for k in set(a) | set(b):  # every key that appears in either dict
            out[k] = a.get(k, 0) + b.get(k, 0)
        return out
```""",
        insight="Start from a copy of `a`, then add each of b's counts with `.get(name, 0)` so names only in b start at 0.",
        trace="""Example 1.

1. total = copy of a: {pen: 3, cup: 1}.
2. b's cup, 4: total.get(cup, 0) is 1, so cup = 5.
3. b's hat, 2: total.get(hat, 0) is 0, so hat = 2.
4. Return {pen: 3, cup: 5, hat: 2}.""",
        chunks=[(2, _hdr("`a` and `b` are dicts from name to count.")),
                (1, "`total = dict(a)` makes a copy so we do not change the caller's dict. (`total = a` would just be a second name for the same dict.)"),
                (2, "`for name, count in b.items():` unpacks each pair. `total[name] = total.get(name, 0) + count` adds b's count to whatever is there, using 0 if the name is new."),
                (1, "`return total`.")],
    ),
    "br-max-per-category": dict(
        restate="You get records [category, score]. Return a dict from each category to its highest score. math 70, art 85, math 92 gives {math: 92, art: 85}.",
        brute="""For each category, scan all records again to find its max: O(n * k) for k categories. One pass with a dict of best-so-far is O(n).

In code:

```python
class Solution:
    def best_per_category(self, records: List[List[Any]]) -> Dict[str, int]:
        out = {}
        for category, _ in records:
            if category not in out:
                # scan all the records again for this one category
                out[category] = max(score for c, score in records if c == category)
        return out
```""",
        insight="A dict that holds the **best so far** per key. A new key stores its first score; a known key only updates when the score is higher. Do not start at 0, because scores can be negative.",
        trace="""Example 1.

| record | best before | action | best after |
| --- | --- | --- | --- |
| math, 70 | {} | new | {math: 70} |
| art, 85 | {math: 70} | new | {math: 70, art: 85} |
| math, 92 | math is 70 | 92 > 70, update | {math: 92, art: 85} |""",
        chunks=[(2, _hdr("`records` is a list of [category, score] pairs.")),
                (1, "`best = {}` maps a category to its top score so far."),
                (3, "`for cat, score in records:` unpacks each record. `if cat not in best or score > best[cat]:` stores a new category, or replaces a lower score. The `not in` check runs first, so `best[cat]` is never read for a missing key."),
                (1, "`return best`.")],
    ),
    "br-first-unique-char": dict(
        restate="You get a string. Return the position of the first character that appears exactly once in the whole string, or -1. In \"banana\" that is b at position 0.",
        brute="""For each position, call `s.count(s[i])`: each count is O(n), so O(n^2). For a 10^5 character string that is 10^10 steps.

In code:

```python
class Solution:
    def first_single(self, s: str) -> int:
        for i in range(len(s)):
            if s.count(s[i]) == 1:
                return i
        return -1
```""",
        insight="Two passes. First count every character with a dict (you need the whole-string counts before deciding). Then walk the string again in order with `enumerate` and return the first index whose count is 1.",
        trace="""Example 1, s = "banana".

1. Pass 1 counts: {b: 1, a: 3, n: 2}.
2. Pass 2: i = 0, ch = b, count 1. Return 0.""",
        chunks=[(2, _hdr("`s` is the string; return an index.")),
                (3, "Pass 1: `counts = {}` and for each character `counts[ch] = counts.get(ch, 0) + 1`."),
                (3, "Pass 2: `for i, ch in enumerate(s):` in original order, with positions. `if counts[ch] == 1: return i` returns the first character that appears once."),
                (1, "`return -1`: every character repeats.")],
    ),
    "br-average-ignoring-none": dict(
        restate="You get a list of numbers where some entries are None (missing). Average only the real numbers. If there are none, return 0.0. [4, None, 2, None] gives 3.0.",
        brute="""Filtering into a new list then `sum / len` is also O(n) and fine. The traps are not speed: dividing by zero, and `if x:` wrongly skipping 0.

In code:

```python
class Solution:
    def average_present(self, values: List[Optional[int]]) -> float:
        present = []
        for v in values:
            if v is not None:  # not "if v", because that would skip 0
                present.append(v)
        if not present:
            return 0.0
        return sum(present) / len(present)
```""",
        insight="Sum and count only values that are `is not None`, then guard `count == 0` before dividing. In Python 3, `/` always returns a float.",
        trace="""Example 1, values = [4, None, 2, None].

| x | counted? | total | count |
| --- | --- | --- | --- |
| 4 | yes | 4 | 1 |
| None | no | 4 | 1 |
| 2 | yes | 6 | 2 |
| None | no | 6 | 2 |

count is 2, so return 6 / 2 = 3.0.""",
        chunks=[(2, _hdr("`values` may contain None. Return a float.")),
                (2, "`total` and `count` both start at 0, before the loop."),
                (4, "`for x in values:` each entry. `if x is not None:` skips missing values but keeps a real 0 (`if x:` would wrongly skip 0). Then add to the total and the count."),
                (2, "`if count == 0: return 0.0` avoids ZeroDivisionError for empty or all-None input."),
                (1, "`return total / count`: `/` gives a float like 1.5.")],
    ),
    "br-biggest-jump": dict(
        restate="You get daily temperatures. Return the biggest change between two days in a row, up or down. [50, 55, 41, 44] changes by 5, 14, 3, so 14.",
        brute="""Comparing every pair of days (not just neighbors) would be O(n^2) and answers a different question. Only consecutive days matter, so one pass over neighbors is O(n) and optimal.

In code:

```python
class Solution:
    def biggest_jump(self, temps: List[int]) -> int:
        best = 0
        for i in range(1, len(temps)):
            best = max(best, abs(temps[i] - temps[i - 1]))
        return best
```""",
        insight="Loop `i` from 1 and compare `temps[i]` with `temps[i - 1]`. `abs` makes drops count like rises. Keep the max seen.",
        trace="""Example 1, temps = [50, 55, 41, 44].

| i | pair | jump | best |
| --- | --- | --- | --- |
| start | - | - | 0 |
| 1 | 50, 55 | 5 | 5 |
| 2 | 55, 41 | 14 | 14 |
| 3 | 41, 44 | 3 | 14 |""",
        chunks=[(2, _hdr("`temps` is the list of temperatures.")),
                (1, "`best = 0`: safe because a jump is never negative, and 0 is the answer for fewer than two days."),
                (4, "`for i in range(1, len(temps)):` each i pairs today with yesterday. `jump = abs(temps[i] - temps[i - 1])` is the size of the change. `if jump > best: best = jump` keeps the largest."),
                (1, "`return best`.")],
    ),
    "br-above-average": dict(
        restate="You get scores. Count how many are strictly greater than the average of all of them. [1, 2, 3, 10] has average 4, and only 10 is above it, so 1.",
        brute="""Recomputing the average inside the loop for every score is O(n^2). Compute it once, then compare: two O(n) passes.

In code:

```python
class Solution:
    def count_above_average(self, scores: List[int]) -> int:
        count = 0
        for s in scores:
            average = sum(scores) / len(scores)  # the same O(n) sum, done again every time
            if s > average:
                count += 1
        return count
```""",
        insight="You need the average before you can compare, so this naturally takes two passes. Guard the empty list before dividing.",
        trace="""Example 1, scores = [1, 2, 3, 10].

1. Not empty.
2. avg = 16 / 4 = 4.0.
3. 1 > 4? no. 2? no. 3? no. 10? yes. Count is 1.""",
        chunks=[(2, _hdr("`scores` is the list.")),
                (2, "`if not scores: return 0`: an empty list has no average, and dividing by len 0 would crash."),
                (1, "`avg = sum(scores) / len(scores)`: first pass, as a float (not `//`, which would round down)."),
                (1, "`return sum(1 for s in scores if s > avg)`: second pass, adding 1 for each score strictly above the average. That is a compact way to count.")],
    ),
    "br-longest-word": dict(
        restate="You get a sentence. Return its longest word; if several tie, the first one. If there are no words, return \"\". \"cat dog\" gives \"cat\".",
        brute="""Sorting the words by length and taking the last would be O(n log n) and also gets ties wrong (stable sort puts the last tied word at the end). One pass is O(n).

In code:

```python
class Solution:
    def longest_word(self, s: str) -> str:
        words = s.split()
        if not words:
            return ""
        # reverse=True puts the longest first and keeps tied words in their original order
        return sorted(words, key=len, reverse=True)[0]
```""",
        insight="Best-so-far with a strict `>`: a later word replaces the best only if it is strictly longer, so the first of a tie wins. Starting `best` as \"\" handles the empty sentence.",
        trace="""Example 2, s = "cat dog" (the tie case).

1. best = "".
2. "cat": 3 > 0, best = "cat".
3. "dog": 3 > 3? no, best stays "cat".
Return "cat".""",
        chunks=[(2, _hdr("`s` is the sentence.")),
                (1, "`best = \"\"`: any real word beats it, and an empty sentence returns it."),
                (3, "`for w in s.split():` each word in order. `if len(w) > len(best): best = w` only strictly longer words replace the best, which is the tie rule."),
                (1, "`return best`.")],
    ),
    "br-missing-number": dict(
        restate="Tickets 1 to n were printed and one is missing. You get the others in any order. Return the missing number. [3, 1, 5, 2] means n = 5 and 4 is missing.",
        brute="""For each t from 1 to n, check `t in tickets` on the list: each check is O(n), so O(n^2). A set makes each check O(1), so O(n). (The math trick n(n+1)/2 minus the sum is O(n) time and O(1) space.)

In code:

```python
class Solution:
    def missing_ticket(self, tickets: List[int]) -> int:
        n = len(tickets) + 1
        for t in range(1, n + 1):
            if t not in tickets:  # O(n) search in a list
                return t
```""",
        insight="n is one more than the number of tickets you hold. Put the tickets in a set, then find the number from 1 to n that is not in it.",
        trace="""Example 1, tickets = [3, 1, 5, 2].

1. n = 4 + 1 = 5. have = {1, 2, 3, 5}.
2. t = 1, 2, 3: all present.
3. t = 4: missing. Return 4.""",
        chunks=[(2, _hdr("`tickets` holds the n - 1 numbers you have.")),
                (2, "`n = len(tickets) + 1` because exactly one is missing. `have = set(tickets)` gives O(1) lookups."),
                (3, "`for t in range(1, n + 1):` every number that should exist (n included). `if t not in have: return t` returns the first one we do not have."),
                (1, "`return -1`: never reached for valid input, but every path should return something.")],
    ),
    "br-compress-runs": dict(
        restate="You get a string of letters. Replace each run of the same letter with the letter and the run length. \"aaabcc\" becomes \"a3b1c2\". Letters that repeat but are not neighbors are separate runs.",
        brute="""For each run you could count ahead with an inner loop; that is still O(n) overall since each character is visited once. Building the result with `out += ...` in a loop can be O(n^2) for long strings, so collect pieces in a list and join once.

In code:

```python
class Solution:
    def compress(self, s: str) -> str:
        out = ""
        i = 0
        while i < len(s):
            j = i
            while j < len(s) and s[j] == s[i]:
                j += 1
            out += s[i] + str(j - i)
            i = j
        return out
```""",
        insight="Track the current run (its letter and length). When the letter changes, save the finished run and start a new one. The last run never sees a change, so save it after the loop.",
        trace="""Example 1, s = "aaabcc".

| ch | same as run? | run | pieces |
| --- | --- | --- | --- |
| (start) | - | a, 1 | [] |
| a | yes | a, 2 | [] |
| a | yes | a, 3 | [] |
| b | no | b, 1 | [a3] |
| c | no | c, 1 | [a3, b1] |
| c | yes | c, 2 | [a3, b1] |
| (after loop) | - | - | [a3, b1, c2] |

join gives "a3b1c2".""",
        chunks=[(2, _hdr("`s` is the string to compress.")),
                (2, "`if not s: return \"\"`: edge case first, so `s[0]` below is safe."),
                (2, "`pieces = []` collects parts like \"a3\". `run_char, run_len = s[0], 1` starts the first run with the first character."),
                (6, "`for ch in s[1:]:` every later character. Same letter: `run_len += 1`. Different letter: save the finished run as `run_char + str(run_len)` (str turns the number into text), then start a new run of length 1."),
                (1, "Save the last run. The loop only saves a run when a new one starts, so without this line the final run is lost."),
                (1, "`return \"\".join(pieces)` glues the pieces with nothing between them.")],
    ),
}

GUIDED = {
    "br-check-sorted": [
        _fill("Fill in the comparison and the final return.", "for i in range(1, len(nums)):\n    if nums[i] ___ nums[i - 1]:\n        return False\nreturn ___",
              ["<", "True"], "A drop means unsorted; if no pair drops, it is sorted.")],
    "br-ping-pong-labels": [
        _mcq("Why must the PingPong check come first?", ["It is the most common", "In an if/elif chain only the first true branch runs, and 12 would match Ping first", "Python requires it", "It is faster"], 1,
             "12 is a multiple of 3, so a Ping check placed first would catch it."),
        _mcq("Which range gives 1 through n?", ["`range(n)`", "`range(1, n)`", "`range(1, n + 1)`", "`range(0, n + 1)`"], 2, "The stop is excluded, so add 1."),
        _fill("Fill in the combined test and the default label.", "if x % ___ == 0:\n    out.append(\"PingPong\")\n...\nelse:\n    out.append(___(x))",
              ["12", "str"], "Multiples of 3 and 4 are multiples of 12; numbers must become strings.")],
    "br-reverse-each-word": [
        _mcq("What does `s[::-1]` do to \"ab cd\"?", ["\"ba dc\"", "\"dc ba\"", "\"cd ab\"", "\"ab cd\""], 1, "It reverses the whole string, including word order. We want each word reversed in place."),
        _fill("Fill in the three steps.", "words = s.___()\nflipped = [w[___] for w in words]\nreturn \" \".join(flipped)", ["split", "::-1"], "Split, reverse each word, join.")],
    "br-capitalize-names": [
        _mcq("Which split handles \"a   b\" without empty pieces?", ["`split(\" \")`", "`split()`", "`split(\",\")`", "`list()`"], 1, "Plain split() collapses runs of spaces."),
        _fill("Fill in the word fix.", "fixed.append(w[0].___() + w[1:].___())", ["upper", "lower"], "Capital first letter, lowercase rest.")],
    "br-remove-adjacent-repeats": [
        _mcq("Why not use `set(nums)`?", ["Sets are slow", "A set removes ALL repeats and loses order, but non-neighbor repeats must stay", "Sets can't hold ints", "It works fine"], 1,
             "In [1, 1, 2, 1] the final 1 must stay."),
        _mcq("Why write `not out or out[-1] != x` in that order?", ["Style only", "If out is empty, `not out` is True and Python skips `out[-1]`, avoiding IndexError", "It is faster", "out[-1] must be checked first"], 1,
             "`or` stops as soon as the left side is True."),
        _fill("Fill in the condition.", "if not out or out[___] != x:\n    out.append(x)", ["-1"], "Compare with the last kept value.")],
    "br-second-largest": [
        _mcq("In [4, 9, 9, 2], why is the answer 4 and not 9?", ["9 is the largest, and the question asks for distinct values", "4 comes first", "Sorting is wrong", "9 appears twice so it is skipped entirely"], 0,
             "The second 9 is the same value as the largest. Remove duplicates first."),
        _fill("Fill in the dedupe and the pick.", "values = sorted(___(nums))\nif len(values) < 2:\n    return -1\nreturn values[___]", ["set", "-2"], "Distinct sorted values; second from the end.")],
    "br-find-duplicates": [
        _mcq("Why is `nums.count(x)` inside a loop a bad idea for big inputs?", ["It is wrong", "Each count scans the whole list, so the total is O(n^2)", "count does not exist", "It returns a list"], 1,
             "Count once with a dict instead."),
        _fill("Fill in the filter.", "return sorted(x for x in counts if counts[x] ___ 1)", [">"], "Appears more than once.")],
    "br-merge-counts": [
        _mcq("What does `{**a, **b}` give for a = {cup: 1}, b = {cup: 4}?", ["{cup: 5}", "{cup: 4}", "{cup: 1}", "An error"], 1, "Later keys overwrite earlier ones; nothing is added."),
        _fill("Fill in the add.", "total[name] = total.___(name, ___) + count", ["get", "0"], "Names only in b start at 0.")],
    "br-max-per-category": [
        _mcq("Scores for x are -5 and -9. If each category started at 0, what would you get?", ["-5", "0", "-9", "-14"], 1, "0 beats both, which is wrong. Store the first real score instead."),
        _fill("Fill in the condition.", "if cat ___ in best or score > best[cat]:\n    best[cat] = score", ["not"], "New category or a higher score.")],
    "br-first-unique-char": [
        _mcq("Why can't you decide in a single left-to-right pass without counts?", ["You can", "A character might repeat later in the string, so you need the whole-string counts first", "Strings are immutable", "enumerate is slow"], 1,
             "In \"aba\", a looks unique at index 0 until you reach index 2."),
        _fill("Fill in the second pass.", "for i, ch in ___(s):\n    if counts[ch] == ___:\n        return i", ["enumerate", "1"], "First position whose character appears once.")],
    "br-average-ignoring-none": [
        _mcq("Why use `if x is not None` instead of `if x`?", ["It is faster", "`if x` also skips a real 0", "`is` is required for numbers", "No difference"], 1, "0 is falsy, but it is a real answer."),
        _fill("Fill in the guard and the division.", "if count == 0:\n    return ___\nreturn total ___ count", ["0.0", "/"], "Avoid dividing by zero; `/` gives a float.")],
    "br-biggest-jump": [
        _mcq("Temps go from 10 to 0. Should that count as a jump of 10?", ["No, only rises count", "Yes, use abs so drops count too", "It counts as -10", "Only if it is the last pair"], 1,
             "The question asks for the absolute difference."),
        _fill("Fill in the jump.", "jump = ___(temps[i] - temps[i ___ 1])", ["abs", "-"], "Absolute change from yesterday.")],
    "br-above-average": [
        _mcq("What happens with `sum(scores) / len(scores)` on an empty list?", ["0", "0.0", "ZeroDivisionError", "None"], 2, "Guard the empty case first."),
        _fill("Fill in the count.", "return sum(1 for s in scores if s ___ avg)", [">"], "Strictly greater than the average.")],
    "br-longest-word": [
        _mcq("Words \"cat\" and \"dog\" tie. Which comparison keeps \"cat\"?", ["`len(w) >= len(best)`", "`len(w) > len(best)`", "`len(w) == len(best)`", "`len(w) < len(best)`"], 1,
             "Strictly longer only; equal length does not replace."),
        _fill("Fill in the start and the test.", "best = ___\nfor w in s.split():\n    if len(w) ___ len(best):\n        best = w", ["\"\"|''", ">"], "Start empty; replace only when strictly longer.")],
    "br-missing-number": [
        _mcq("You hold 4 tickets. What is n?", ["4", "5", "3", "It depends on the values"], 1, "One ticket is missing, so n is one more than what you hold."),
        _mcq("Why turn tickets into a set?", ["To sort them", "`in` on a set is O(1), on a list O(n)", "Sets remove the missing number", "It is required by range"], 1, "n lookups on a list would be O(n^2)."),
        _fill("Fill in n and the range.", "n = len(tickets) + ___\nfor t in range(1, n ___ 1):", ["1", "+"], "n includes the missing ticket; the range must include n.")],
    "br-compress-runs": [
        _mcq("After the loop ends, what is still not saved?", ["Nothing", "The last run", "The first run", "The longest run"], 1, "Runs are only saved when a new letter starts, and the last run has no next letter."),
        _fill("Fill in the save line.", "pieces.append(run_char + ___(run_len))", ["str"], "Turn the count into text before adding it to the letter.")],
}


def _attach_learn(problems, learn, guided):
    for p in problems:
        info = dict(learn[p["id"]])
        lines = p["solution"].rstrip("\n").split("\n")
        chunks, i = [], 0
        for n, explain in info["chunks"]:
            chunks.append(dict(code="\n".join(lines[i:i + n]), explain=explain))
            i += n
        assert i == len(lines), f"{p['id']}: chunks cover {i} of {len(lines)} lines"
        info["chunks"] = chunks
        p["learn"] = info
        if p["id"] in guided:
            p["guided"] = (p.get("guided") or []) + guided[p["id"]]


_attach_learn(PROBLEMS, LEARN, GUIDED)
