from lc_helpers import frame, array, text, ints, word

# ---------- Visualizer traces ----------

PAL_CODE = """def is_palindrome(s):
    left, right = 0, len(s) - 1
    while left < right:
        if s[left] != s[right]:
            return False
        left += 1
        right -= 1
    return True"""


def trace_palindrome():
    s = list("racecar")
    frames = []
    left, right = 0, len(s) - 1
    frames.append(frame("Start with one pointer at each end of the string.", array(s, "s", {"left": left, "right": right}),
                        line=2, vars={"left": left, "right": right}))
    done = []
    while left < right:
        frames.append(frame(f"Compare s[{left}] = '{s[left]}' with s[{right}] = '{s[right]}'. They match, so this pair is fine.",
                            array(s, "s", {"left": left, "right": right}, highlight=[left, right], done=done),
                            line=4, vars={"left": left, "right": right}))
        done += [left, right]
        left += 1
        right -= 1
        frames.append(frame("Move both pointers toward the middle.", array(s, "s", {"left": left, "right": right}, done=done),
                            line=6, vars={"left": left, "right": right}))
    frames.append(frame("The pointers met, so every pair matched. Return True.", array(s, "s", {"left": left, "right": right}, done=done),
                        text("True", "return"), line=8, vars={"left": left, "right": right}))
    return frames


PAIR_CODE = """def pair_sum_sorted(nums, target):
    left, right = 0, len(nums) - 1
    while left < right:
        total = nums[left] + nums[right]
        if total == target:
            return [left, right]
        if total < target:
            left += 1      # need a bigger sum
        else:
            right -= 1     # need a smaller sum
    return []"""


def trace_pair_sum():
    nums, target = [1, 3, 4, 6, 8, 11], 10
    frames = [frame(f"Sorted input, target {target}. Pointers start at both ends.",
                    array(nums, "nums", {"left": 0, "right": len(nums) - 1}), line=2,
                    vars={"left": 0, "right": len(nums) - 1, "total": "-"})]
    left, right = 0, len(nums) - 1
    while left < right:
        total = nums[left] + nums[right]
        if total == target:
            frames.append(frame(f"{nums[left]} + {nums[right]} = {total}, which is the target. Return [{left}, {right}].",
                                array(nums, "nums", {"left": left, "right": right}, highlight=[left, right]), line=6,
                                vars={"left": left, "right": right, "total": total}))
            break
        if total < target:
            frames.append(frame(f"{nums[left]} + {nums[right]} = {total} is too small. The only way to grow the sum is to move left right.",
                                array(nums, "nums", {"left": left, "right": right}, highlight=[left, right]), line=8,
                                vars={"left": left, "right": right, "total": total}))
            left += 1
        else:
            frames.append(frame(f"{nums[left]} + {nums[right]} = {total} is too big. Move right left to shrink it.",
                                array(nums, "nums", {"left": left, "right": right}, highlight=[left, right]), line=10,
                                vars={"left": left, "right": right, "total": total}))
            right -= 1
    return frames


ZEROS_CODE = """def move_zeros(nums):
    slow = 0                        # next slot for a non-zero value
    for fast in range(len(nums)):   # fast reads every value
        if nums[fast] != 0:
            nums[slow], nums[fast] = nums[fast], nums[slow]
            slow += 1
    return nums"""


def trace_move_zeros():
    nums = [0, 4, 0, 0, 7, 2]
    slow = 0
    frames = [frame("`slow` marks where the next non-zero value belongs. `fast` will read every value once.",
                    array(nums, "nums", {"slow": 0, "fast": 0}), line=2, vars={"slow": 0, "fast": "-"})]
    for fast in range(len(nums)):
        if nums[fast] != 0:
            frames.append(frame(f"nums[{fast}] = {nums[fast]} is not zero. Swap it into slot {slow}.",
                                array(nums, "nums", {"slow": slow, "fast": fast}, highlight=[slow, fast], done=list(range(slow))),
                                line=5, vars={"slow": slow, "fast": fast}))
            nums[slow], nums[fast] = nums[fast], nums[slow]
            slow += 1
            frames.append(frame(f"After the swap, everything before index {slow} is final. Move `slow` up to {slow}.",
                                array(nums, "nums", {"slow": slow, "fast": fast}, done=list(range(slow))),
                                line=6, vars={"slow": slow, "fast": fast}))
        else:
            frames.append(frame(f"nums[{fast}] is 0. Leave it; `fast` moves on and `slow` stays put, waiting for a non-zero value.",
                                array(nums, "nums", {"slow": slow, "fast": fast}, highlight=[fast], done=list(range(slow))),
                                line=4, vars={"slow": slow, "fast": fast}))
    frames.append(frame("`fast` reached the end. All non-zero values are at the front in their original order, zeros at the back.",
                        array(nums, "nums", {"slow": slow}, done=list(range(slow))), line=7, vars={"slow": slow, "fast": len(nums) - 1}))
    return frames


LESSON = dict(
    title="Two Pointers",
    summary="Walk two indexes through a sequence at the same time, usually from both ends toward the middle, so one pass does the work of checking every pair.",
    signals=[
        "The input is **sorted**, or sorting it would not hurt the answer.",
        "You need a **pair** (or triple) that meets a condition, like a sum equal to a target.",
        "The problem talks about a string or array being symmetric, reversed, or a palindrome.",
        "You must rearrange an array **in place** with O(1) extra space (move zeros, remove duplicates).",
        "A brute force answer would use two nested loops over the same array.",
    ],
    idea="""Brute force for a pair problem checks every pair: two nested loops, O(n^2).

Two pointers removes the inner loop. Put `left` at the start and `right` at the end. Look at the two values, then move **one** pointer based on what you saw. Each step rules out a whole group of pairs at once, so you never need to look at them.

Why it works on a sorted array: if `nums[left] + nums[right]` is too small, then pairing `nums[left]` with anything left of `right` is also too small, so `left` can never be part of the answer. Moving `left` forward throws all those pairs away in one step.

There is a second flavor: **fast and slow pointers** moving the same direction. `slow` marks where the next kept item goes, and `fast` scans ahead. That is how you rewrite an array in place.""",
    template="""def two_pointer_template(nums):
    left, right = 0, len(nums) - 1     # one pointer at each end
    while left < right:                # stop when they meet
        # look at nums[left] and nums[right]
        if condition_met(nums[left], nums[right]):
            return answer              # found what we wanted
        elif need_bigger(nums[left], nums[right]):
            left += 1                  # drop the smallest value
        else:
            right -= 1                 # drop the largest value
    return no_answer                   # pointers crossed: nothing found


def fast_slow_template(nums):
    slow = 0                           # next position to write a kept value
    for fast in range(len(nums)):      # fast reads every value once
        if keep(nums[fast]):
            nums[slow] = nums[fast]    # copy the kept value forward
            slow += 1
    return slow                        # number of kept values""",
    example=dict(
        title="Pair with a target sum in a sorted array",
        problem="Given the sorted list `[1, 3, 4, 6, 8, 11]` and target `10`, find two positions whose values add to 10.",
        walkthrough="""1. `left = 0` (value 1), `right = 5` (value 11). Sum 12 is too big. Anything paired with 11 is at least 12, so 11 is useless: `right -= 1`.
2. `left = 0` (1), `right = 4` (8). Sum 9 is too small. Anything paired with 1 is at most 9, so 1 is useless: `left += 1`.
3. `left = 1` (3), `right = 4` (8). Sum 11 is too big: `right -= 1`.
4. `left = 1` (3), `right = 3` (6). Sum 9 is too small: `left += 1`.
5. `left = 2` (4), `right = 3` (6). Sum 10. Return `[2, 3]`.

Five steps instead of the 15 pairs brute force would check.""",
        visual=1,
    ),
    visuals=[
        dict(title="Palindrome check", code=PAL_CODE, trace=trace_palindrome),
        dict(title="Pair sum in a sorted array", code=PAIR_CODE, trace=trace_pair_sum, given=dict(target=10)),
        dict(title="Fast and slow pointers: push zeros to the back", code=ZEROS_CODE, trace=trace_move_zeros),
    ],
    complexity="""- **Time O(n):** every step moves a pointer one place, and they can only move n times in total before they meet.
- **Space O(1):** just two integers.
- If you had to sort first, time becomes **O(n log n)** for the sort.""",
    interview="""Say it in three beats:

1. "Brute force is checking every pair, O(n^2)."
2. "Because the array is sorted, if the sum is too small I can drop the left value, since pairing it with anything smaller on the right is also too small. Same idea on the other side."
3. "Each step drops one element, so it's O(n) time and O(1) space."

Then trace a tiny example out loud before coding.""",
    mistakes=[
        "Using `while left <= right` when a pair needs two different elements. With `<=` the pointers can land on the same index.",
        "Moving both pointers at once when only one should move.",
        "Forgetting the array must be sorted. On unsorted input the logic that rules out pairs is wrong.",
        "Off by one on the start: `right = len(nums)` instead of `len(nums) - 1`.",
        "In palindrome problems, forgetting to skip non-letter characters or to lowercase before comparing.",
    ],
    quiz=[
        dict(q="In a sorted array, `nums[left] + nums[right]` is **smaller** than the target. What do you do?",
             options=["Move `left` one step right", "Move `right` one step left", "Move both pointers", "Restart with `left = 0`"],
             answer=0,
             explain="The sum must grow. Only moving `left` right can increase it, since `right` already points at the largest remaining value."),
        dict(q="Which loop condition is right when the two pointers must point at **different** elements?",
             options=["`while left <= right`", "`while left < right`", "`while left != len(nums)`", "`while right > 0`"],
             answer=1,
             explain="With `<` the loop stops as soon as the pointers would meet, so you never pair an element with itself."),
        dict(q="In the fast and slow version (moving zeros to the back), what does `slow` mean?",
             options=["The index of the last zero seen", "The next slot where a kept (non-zero) value should be written", "How many zeros there are", "The middle of the array"],
             answer=1,
             explain="Everything before `slow` is already final. `fast` scans, and each kept value is written at `slow`, then `slow` moves up one."),
        dict(q="Why does 3-sum sort the array first?",
             options=["Sorting is required by Python", "So that, after fixing one number, the other two can be found with two pointers and duplicates sit next to each other", "Sorting makes it O(n)", "To find the median"],
             answer=1,
             explain="Sorted order makes the 'too small, move left; too big, move right' logic valid, and equal values end up adjacent so skipping duplicates is easy. Total time is O(n^2)."),
        dict(q="Brute force for a pair problem is O(n^2). What does two pointers bring it down to (input already sorted)?",
             options=["O(log n)", "O(n)", "O(n log n)", "O(1)"],
             answer=1,
             explain="Each step moves one pointer one place, and together they can move at most n times."),
    ],
    order=["clean-palindrome", "tp-reverse-letters", "tp-is-subsequence", "tp-zeros-to-back", "tp-sorted-squares",
           "tp-one-delete-palindrome", "sorted-pair-target", "tp-zero-sum-triples", "tp-three-color-sort",
           "tp-widest-container", "tp-trapped-rain"],
)


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="clean-palindrome",
        title="Palindrome After Cleanup",
        difficulty="Easy",
        tags=["Two Pointers", "String"],
        statement="""A phrase counts as a palindrome if, after you turn every uppercase letter into lowercase and throw away everything that is not a letter or a digit, it reads the same forward and backward.

Given a string `s`, return `True` if it is a palindrome under that rule and `False` otherwise.""",
        fn="is_clean_palindrome",
        params=[("s", "str")],
        ret="bool",
        examples=[
            dict(args=["Step on no pets!"], explain="After cleanup it is \"steponnopets\", which reads the same both ways."),
            dict(args=["Data, science"], explain="\"datascience\" reversed is \"ecneicsatad\"."),
            dict(args=[" ,."], explain="Nothing is left after cleanup. An empty string reads the same both ways."),
        ],
        constraints=["0 <= len(s) <= 2 * 10^5", "`s` contains printable ASCII characters."],
        hints=[
            "You could build a cleaned copy and compare it with its reverse. Can you do it without the extra copy?",
            "Put one pointer at each end and walk them toward each other.",
            "When a pointer sits on a character that isn't a letter or digit, skip it before comparing. `str.isalnum()` and `str.lower()` help.",
        ],
        solution="""class Solution:
    def is_clean_palindrome(self, s: str) -> bool:
        left, right = 0, len(s) - 1
        while left < right:
            if not s[left].isalnum():
                left += 1
            elif not s[right].isalnum():
                right -= 1
            elif s[left].lower() != s[right].lower():
                return False
            else:
                left += 1
                right -= 1
        return True
""",
        walkthrough=[
            ["left, right = 0, len(s) - 1", "One pointer on the first character, one on the last."],
            ["while left < right:", "Keep going until the pointers meet. A middle character has nothing to compare with."],
            ["if not s[left].isalnum(): left += 1", "Skip punctuation and spaces on the left, one at a time."],
            ["elif not s[right].isalnum(): right -= 1", "Same on the right."],
            ["elif s[left].lower() != s[right].lower(): return False", "Both are letters or digits now. Compare them ignoring case; one mismatch means no palindrome."],
            ["else: left += 1; right -= 1", "They match, so move both pointers inward."],
            ["return True", "Every pair matched (or there was nothing to compare)."],
        ],
        approach="Two pointers from both ends. Skip characters that don't count, compare the rest case-insensitively, and stop at the first mismatch.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[""], note="empty string"),
            dict(args=["a"], note="single character"),
            dict(args=["ab"], note="two different characters"),
            dict(args=["0P"], note="digit and letter that differ"),
            dict(args=["A man, a plan"], note="punctuation in the middle"),
            dict(args=["No 'x' in Nixon"], note="mixed case with punctuation"),
            dict(args=["12321"], note="digits only"),
            dict(args=["!!a!!"], note="letter surrounded by punctuation"),
        ],
        gen=lambda r: [(lambda w: w + "".join(reversed(w)) if r.random() < 0.5 else w)(word(r, r.randint(1, 8), "abAB1 ,"))],
        brute="""class Solution:
    def is_clean_palindrome(self, s):
        t = [c.lower() for c in s if c.isalnum()]
        return t == t[::-1]
""",
        guided=[
            dict(kind="mcq", q="Brute force would build a cleaned copy and reverse it. That costs O(n) extra space. Which idea avoids the copy?",
                 options=["Sort the string", "Compare characters from both ends with two pointers", "Use a hash map of letter counts", "Recursion on s[1:-1]"],
                 answer=1, explain="A palindrome is about matching the i-th character from the front with the i-th from the back. Two pointers do exactly that in place. Letter counts can't see order."),
            dict(kind="mcq", q="`s[left]` is a comma. What should happen?",
                 options=["Return False", "Move both pointers", "Move only `left` forward", "Compare it with `s[right]` anyway"],
                 answer=2, explain="The comma doesn't count, so skip it. Only move the pointer that sits on it, because `s[right]` still needs a partner."),
            dict(kind="fill", q="Fill in the comparison and the moves when both characters count.",
                 code="elif s[left].___() != s[right].lower():\n    return False\nelse:\n    left ___ 1\n    right -= 1",
                 blanks=["lower", "+="], explain="Lowercase both sides so 'A' matches 'a', then step both pointers inward."),
        ],
        mistake_hints={"wrong": "Check the case rule (lowercase both) and that you skip characters that are not letters or digits on both sides.",
                       "IndexError": "A skip loop ran past the end. Keep `left < right` in every loop condition."},
    ),
    dict(
        id="sorted-pair-target",
        title="Target Pair in a Sorted List",
        difficulty="Medium",
        tags=["Two Pointers", "Array"],
        statement="""You are given a list of integers `nums` sorted in non-decreasing order and an integer `target`. Exactly one pair of different positions `i < j` has `nums[i] + nums[j] == target`.

Return `[i, j]`, using 0-based positions. Use only O(1) extra space.""",
        fn="pair_with_sum",
        params=[("nums", "List[int]"), ("target", "int")],
        ret="List[int]",
        examples=[
            dict(args=[[1, 3, 4, 6, 8, 11], 10], explain="nums[2] + nums[3] = 4 + 6 = 10."),
            dict(args=[[-3, 0, 2, 5], 2], explain="nums[0] + nums[3] = -3 + 5 = 2."),
        ],
        constraints=["2 <= len(nums) <= 3 * 10^4", "-1000 <= nums[i] <= 1000", "`nums` is sorted in non-decreasing order.", "Exactly one valid pair exists."],
        hints=[
            "The list is sorted. What does that tell you when a sum is too small?",
            "Start with the smallest and the largest value.",
            "Too small: move the left pointer right. Too big: move the right pointer left.",
        ],
        solution="""class Solution:
    def pair_with_sum(self, nums: List[int], target: int) -> List[int]:
        left, right = 0, len(nums) - 1
        while left < right:
            total = nums[left] + nums[right]
            if total == target:
                return [left, right]
            if total < target:
                left += 1
            else:
                right -= 1
        return []
""",
        walkthrough=[
            ["left, right = 0, len(nums) - 1", "Smallest value on the left, largest on the right."],
            ["total = nums[left] + nums[right]", "The sum of the current pair."],
            ["if total == target: return [left, right]", "Found it. left < right always holds, so the order is right."],
            ["if total < target: left += 1", "Too small. nums[left] with any value at or left of `right` is too small, so drop it."],
            ["else: right -= 1", "Too big. nums[right] with any value at or right of `left` is too big, so drop it."],
            ["return []", "Never reached when a pair is guaranteed, but keeps the function total."],
        ],
        approach="Pointers at both ends. Compare the sum with the target and move the pointer whose value can no longer be part of an answer.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[1, 2], 3], note="only two numbers"),
            dict(args=[[2, 2, 3], 4], note="pair of equal values"),
            dict(args=[[-5, -4, -1, 0], -9], note="all negative or zero"),
            dict(args=[[0, 0], 0], note="zeros"),
            dict(args=[[1, 1, 1, 50], 51], note="duplicates before the answer"),
        ],
        gen=lambda r: (lambda a: (lambda i, j: [a, a[i] + a[j]])(*sorted(r.sample(range(len(a)), 2))))(sorted(r.sample(range(-500, 500), r.randint(2, 12)))),
        n_random=0,
        brute="""class Solution:
    def pair_with_sum(self, nums, target):
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    return [i, j]
""",
    ),
]


def _unique_pair_case(r):
    # Distinct sorted values with exactly one pair summing to the target
    while True:
        a = sorted(r.sample(range(-500, 500), r.randint(2, 14)))
        i, j = sorted(r.sample(range(len(a)), 2))
        t = a[i] + a[j]
        pairs = sum(1 for x in range(len(a)) for y in range(x + 1, len(a)) if a[x] + a[y] == t)
        if pairs == 1:
            return [a, t]


PROBLEMS[1]["gen"] = _unique_pair_case
PROBLEMS[1]["n_random"] = 10

PROBLEMS[1]["mistake_hints"] = {
    "wrong": "Check which pointer you move. Sum too small means `left += 1` (bigger values are to the right). Sum too big means `right -= 1`.",
    "TLE": "Two nested loops are O(n^2). Use one pointer at each end so every step drops one element.",
}


# ---------- More problems (two pointers) ----------

def _three_sum_case(r):
    n = r.randint(0, 14)
    return [ints(r, n, -6, 6)]


def _near_palindrome_case(r):
    # A palindrome, sometimes with one or two stray letters inserted
    half = word(r, r.randint(1, 6), "abc")
    s = half + half[::-1][r.randint(0, 1):]
    for _ in range(r.choice([0, 1, 1, 2])):
        k = r.randint(0, len(s))
        s = s[:k] + r.choice("abc") + s[k:]
    return [s]


def _water_case(r):
    return [ints(r, r.randint(0, 20), 0, 8)]


PROBLEMS += [
    dict(
        id="tp-reverse-letters",
        title="Flip a Word Tile Row In Place",
        difficulty="Easy",
        tags=["Two Pointers", "String", "In Place"],
        statement="""A row of letter tiles is stored as a list of single characters, `letters`. Reverse the row **in place**: change the list itself so it reads backward, using only O(1) extra memory.

Return nothing. The judge reads `letters` after your function finishes.""",
        fn="reverse_letters",
        params=[("letters", "List[str]")],
        ret="None",
        inplace=0,
        examples=[
            dict(args=[["d", "a", "t", "a"]], explain="The row becomes [\"a\", \"t\", \"a\", \"d\"]."),
            dict(args=[["N", "E", "U"]], explain="The middle tile stays where it is: [\"U\", \"E\", \"N\"]."),
        ],
        constraints=["0 <= len(letters) <= 10^5", "Each item is one printable ASCII character."],
        hints=[
            "Which tile ends up in position 0? Which one ends up in the last position?",
            "Swap the first and last tiles, then the second and second to last, and so on.",
            "Use `left` and `right` pointers and stop when they meet. Python can swap with `a[i], a[j] = a[j], a[i]`.",
        ],
        solution="""class Solution:
    def reverse_letters(self, letters: List[str]) -> None:
        left, right = 0, len(letters) - 1
        while left < right:
            letters[left], letters[right] = letters[right], letters[left]
            left += 1
            right -= 1
""",
        walkthrough=[
            ["left, right = 0, len(letters) - 1", "`left` starts on the first tile and `right` on the last. For an empty list, right is -1, so the loop never runs."],
            ["while left < right:", "Each pass handles one pair. When the pointers meet (odd length) or cross (even length), every pair has been swapped."],
            ["letters[left], letters[right] = letters[right], letters[left]", "Python tuple swap: the right side is built first, then assigned, so no temporary variable is needed."],
            ["left += 1", "Move inward on the left."],
            ["right -= 1", "Move inward on the right. Both move together because each pair is done."],
        ],
        approach="Swap the two ends, then move both pointers one step inward. Repeat until they meet. Only two integers of extra memory.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[]], note="empty list"),
            dict(args=[["x"]], note="single tile"),
            dict(args=[["a", "b"]], note="two tiles"),
            dict(args=[["r", "a", "c", "e", "c", "a", "r"]], note="already a palindrome"),
            dict(args=[["z", "z", "z", "z"]], note="all the same"),
            dict(args=[["1", " ", "!", "Q"]], note="digits, spaces and punctuation"),
            dict(args=[["a", "b", "c", "d", "e"]], note="odd length"),
            dict(args=[["H", "e", "l", "l", "o", "!"]], note="even length"),
        ],
        gen=lambda r: [list(word(r, r.randint(0, 15), "abcXYZ019 "))],
        brute="""class Solution:
    def reverse_letters(self, letters):
        letters[:] = letters[::-1]
""",
        guided=[
            dict(kind="mcq", q="`letters[::-1]` builds a reversed copy. Why is that not allowed here?",
                 options=["It is too slow", "It uses O(n) extra memory and does not change the original list", "It only works on strings", "It reverses the wrong way"],
                 answer=1, explain="Slicing makes a new list. The task asks you to change `letters` itself with O(1) extra memory, so swap items inside it."),
            dict(kind="mcq", q="After swapping `letters[left]` and `letters[right]`, what happens to the pointers?",
                 options=["Only `left` moves", "Only `right` moves", "Both move one step toward the middle", "Both reset"],
                 answer=2, explain="That pair is finished, so both sides move inward to the next pair."),
            dict(kind="fill", q="Fill in the loop condition and the swap.",
                 code="while left ___ right:\n    letters[left], letters[right] = letters[___], letters[left]",
                 blanks=["<", "right"], explain="Stop when the pointers meet. The tuple swap puts the right value on the left and the left value on the right."),
        ],
        mistake_hints={"wrong": "Did you return a new list instead of changing `letters`? The judge reads the list you were given. Swap inside it.",
                       "IndexError": "Start `right` at `len(letters) - 1`, not `len(letters)`."},
    ),
    dict(
        id="tp-is-subsequence",
        title="Hidden Inside the Longer Message",
        difficulty="Easy",
        tags=["Two Pointers", "String"],
        statement="""You have a short code `small` and a long message `big`. Return `True` if you can find the characters of `small` inside `big` **in the same order**, possibly with other characters in between (you can delete characters from `big` but never reorder them). Otherwise return `False`.

An empty `small` is always hidden inside any message.""",
        fn="is_hidden",
        params=[("small", "str"), ("big", "str")],
        ret="bool",
        examples=[
            dict(args=["tea", "theatre"], explain="t at index 0, e at 2, a at 3. In order, so True."),
            dict(args=["ba", "abc"], explain="'b' appears at index 1, but no 'a' comes after it. Order matters, so False."),
        ],
        constraints=["0 <= len(small) <= 100", "0 <= len(big) <= 10^4", "Both contain only lowercase English letters."],
        hints=[
            "Read `big` from left to right. When should you check off a character of `small`?",
            "Keep one pointer `i` in `small` (the next character you still need) and one pointer `j` in `big`.",
            "If `small[i] == big[j]`, move `i` forward. Always move `j` forward. At the end, did `i` reach `len(small)`?",
        ],
        solution="""class Solution:
    def is_hidden(self, small: str, big: str) -> bool:
        i = 0
        for ch in big:
            if i < len(small) and small[i] == ch:
                i += 1
        return i == len(small)
""",
        walkthrough=[
            ["i = 0", "`i` is the index of the next character of `small` we still need to find."],
            ["for ch in big:", "The second pointer is the loop itself: it walks through `big` once, left to right."],
            ["if i < len(small) and small[i] == ch:", "The `i < len(small)` check comes first so we never read past the end of `small` after we found everything."],
            ["i += 1", "Found the needed character, so check it off and start looking for the next one. Taking the earliest match is always safe: it leaves the most of `big` for the rest."],
            ["return i == len(small)", "If `i` walked all the way through `small`, every character was found in order."],
        ],
        approach="Greedy two pointers: scan `big` once, and every time it shows the character `small` needs next, advance the pointer in `small`. Matching as early as possible never hurts.",
        complexity=["O(len(big))", "O(1)"],
        tests=[
            dict(args=["", "abc"], note="empty small is always hidden"),
            dict(args=["", ""], note="both empty"),
            dict(args=["a", ""], note="empty big with a non-empty small"),
            dict(args=["abc", "abc"], note="identical strings"),
            dict(args=["abcd", "abc"], note="small is longer than big"),
            dict(args=["aaa", "aa"], note="needs more copies of a repeated letter than big has"),
            dict(args=["aa", "bab"], note="repeated letter spread out, only one copy"),
            dict(args=["z", "aaaaaz"], note="match only at the very end"),
            dict(args=["axc", "ahbgdc"], note="one character missing"),
        ],
        gen=lambda r: [word(r, r.randint(0, 4), "abc"), word(r, r.randint(0, 12), "abc")],
        brute="""class Solution:
    def is_hidden(self, small, big):
        from itertools import combinations
        if len(small) > len(big):
            return False
        return any("".join(big[k] for k in c) == small for c in combinations(range(len(big)), len(small)))
""",
        guided=[
            dict(kind="mcq", q="`big` shows the character `small` needs next. Should you use it now or save it for later?",
                 options=["Save it, a later copy might be better", "Use it now, matching early never hurts", "It depends on the rest of the string", "Skip every other match"],
                 answer=1, explain="Using the earliest match leaves the largest part of `big` for the remaining characters, so it can never make things worse. This is a greedy choice."),
            dict(kind="mcq", q="When `small[i] != big[j]`, which pointer moves?",
                 options=["Only `i`", "Only `j`", "Both", "Neither, return False"],
                 answer=1, explain="We still need `small[i]`, so `i` waits. `j` moves on to look further in `big`."),
            dict(kind="fill", q="Fill in the final check.",
                 code="return i == ___",
                 blanks=["len(small)"], explain="Success means every character of `small` was checked off."),
        ],
        mistake_hints={"IndexError": "Check `i < len(small)` before reading `small[i]`. After everything is found, `i` equals `len(small)`.",
                       "wrong": "Order matters. 'ba' is not hidden in 'abc'. Only move `i` forward, never back."},
    ),
    dict(
        id="tp-zeros-to-back",
        title="Push the Empty Shelves to the End",
        difficulty="Easy",
        tags=["Two Pointers", "Array", "In Place"],
        statement="""A warehouse row is a list of integers `stock`, where `0` means an empty shelf. Move every `0` to the end of the list while keeping the non-zero values in their original relative order.

Do it **in place** (change `stock` itself) with O(1) extra memory. Return nothing.""",
        fn="zeros_to_back",
        params=[("stock", "List[int]")],
        ret="None",
        inplace=0,
        examples=[
            dict(args=[[0, 4, 0, 0, 7, 2]], explain="The non-zero values keep their order 4, 7, 2: [4, 7, 2, 0, 0, 0]."),
            dict(args=[[5, 0, -3]], explain="[5, -3, 0]."),
        ],
        constraints=["0 <= len(stock) <= 10^4", "-2^31 <= stock[i] <= 2^31 - 1"],
        hints=[
            "Think of it as keeping the non-zero values and writing them to the front, in order.",
            "Use a `slow` pointer for the next free front slot and a `fast` pointer that reads every value.",
            "When `stock[fast]` is not zero, swap it with `stock[slow]` and move `slow` forward. The zeros drift to the back on their own.",
        ],
        solution="""class Solution:
    def zeros_to_back(self, stock: List[int]) -> None:
        slow = 0
        for fast in range(len(stock)):
            if stock[fast] != 0:
                stock[slow], stock[fast] = stock[fast], stock[slow]
                slow += 1
""",
        walkthrough=[
            ["slow = 0", "`slow` is where the next non-zero value should go. Everything before it is already final."],
            ["for fast in range(len(stock)):", "`fast` reads every position once, left to right."],
            ["if stock[fast] != 0:", "We only act on values we want to keep at the front."],
            ["stock[slow], stock[fast] = stock[fast], stock[slow]", "Swap the non-zero value into the front slot. Whatever was at `slow` is a zero (or the same value when slow == fast), so a zero moves back."],
            ["slow += 1", "One more final value at the front."],
        ],
        approach="Fast and slow pointers moving the same direction. `fast` finds non-zero values and swaps them into position `slow`. Since values are written in the order they are read, the original order is kept.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[]], note="empty list"),
            dict(args=[[0]], note="single zero"),
            dict(args=[[9]], note="single non-zero"),
            dict(args=[[0, 0, 0]], note="all zeros"),
            dict(args=[[1, 2, 3]], note="no zeros"),
            dict(args=[[1, 2, 0, 0]], note="zeros already at the back"),
            dict(args=[[0, 0, 1]], note="one value behind many zeros"),
            dict(args=[[-1, 0, -1, 0, 2]], note="negatives and repeated values keep their order"),
        ],
        gen=lambda r: [[r.choice([0, 0, r.randint(-9, 9)]) for _ in range(r.randint(0, 20))]],
        brute="""class Solution:
    def zeros_to_back(self, stock):
        kept = [x for x in stock if x != 0]
        stock[:] = kept + [0] * (len(stock) - len(kept))
""",
        mistake_hints={"wrong": "The non-zero values must keep their original order. Read with `fast` left to right and write each one at `slow`.",
                       "TLE": "Removing a zero with `pop` and appending it is O(n) per move. Use the swap with two pointers instead."},
    ),
    dict(
        id="tp-sorted-squares",
        title="Square the Sorted Readings",
        difficulty="Easy",
        tags=["Two Pointers", "Array"],
        statement="""A sensor log `readings` is sorted in non-decreasing order and may contain negative numbers. Return a new list holding the square of every reading, also sorted in non-decreasing order.

Try to do it in O(n) time without calling a sort.""",
        fn="sorted_squares",
        params=[("readings", "List[int]")],
        ret="List[int]",
        examples=[
            dict(args=[[-5, -2, 0, 3, 4]], explain="Squares are 25, 4, 0, 9, 16. Sorted: [0, 4, 9, 16, 25]."),
            dict(args=[[-3, -3, 1]], explain="[1, 9, 9]."),
        ],
        constraints=["0 <= len(readings) <= 10^4", "-10^4 <= readings[i] <= 10^4", "`readings` is sorted in non-decreasing order."],
        hints=[
            "Squaring then sorting works in O(n log n). Where in the list are the **largest** squares?",
            "The biggest square comes from one of the two ends, because the most negative and the most positive values sit there.",
            "Compare the squares at `left` and `right`, put the bigger one at the back of the answer, and move that pointer inward. Fill the answer from the end.",
        ],
        solution="""class Solution:
    def sorted_squares(self, readings: List[int]) -> List[int]:
        n = len(readings)
        result = [0] * n
        left, right = 0, n - 1
        for pos in range(n - 1, -1, -1):
            if abs(readings[left]) > abs(readings[right]):
                result[pos] = readings[left] ** 2
                left += 1
            else:
                result[pos] = readings[right] ** 2
                right -= 1
        return result
""",
        walkthrough=[
            ["n = len(readings)", "Save the length since we use it a few times."],
            ["result = [0] * n", "Make the answer list up front so we can fill it from the back."],
            ["left, right = 0, n - 1", "The two candidates for the largest square are the two ends."],
            ["for pos in range(n - 1, -1, -1):", "`pos` walks from the last index down to 0. Each step places the next largest square."],
            ["if abs(readings[left]) > abs(readings[right]):", "Bigger absolute value means bigger square. Compare absolute values to avoid squaring twice."],
            ["result[pos] = readings[left] ** 2; left += 1", "The left end wins: place its square and move `left` inward."],
            ["else: result[pos] = readings[right] ** 2; right -= 1", "Otherwise the right end wins (ties go here, which is fine since the squares are equal)."],
            ["return result", "Filled from largest to smallest at decreasing positions, so it is sorted ascending."],
        ],
        approach="The largest square is always at one of the two ends. Use two pointers from the ends, pick the bigger absolute value each time, and fill the answer from the back.",
        complexity=["O(n)", "O(n) for the output"],
        tests=[
            dict(args=[[]], note="empty list"),
            dict(args=[[7]], note="single value"),
            dict(args=[[-7]], note="single negative"),
            dict(args=[[-4, -3, -1]], note="all negative"),
            dict(args=[[0, 2, 3]], note="all non-negative"),
            dict(args=[[-2, -2, 2, 2]], note="ties between the ends"),
            dict(args=[[0, 0, 0]], note="all zeros"),
            dict(args=[[-10000, 10000]], note="largest values"),
        ],
        gen=lambda r: [sorted(ints(r, r.randint(0, 20), -30, 30))],
        brute="""class Solution:
    def sorted_squares(self, readings):
        return sorted(x * x for x in readings)
""",
        mistake_hints={"wrong": "Fill the answer from the back: the ends hold the LARGEST squares, not the smallest.",
                       "IndexError": "Loop exactly n times (one per position) so the pointers never cross."},
    ),
    dict(
        id="tp-one-delete-palindrome",
        title="Palindrome With One Typo Allowed",
        difficulty="Easy",
        tags=["Two Pointers", "String", "Greedy"],
        statement="""A string `s` of lowercase letters might have a single typo. Return `True` if `s` reads the same forward and backward after deleting **at most one** character, and `False` otherwise.""",
        fn="almost_palindrome",
        params=[("s", "str")],
        ret="bool",
        examples=[
            dict(args=["level"], explain="Already a palindrome, no deletion needed."),
            dict(args=["radxar"], explain="Delete the 'x' to get \"radar\"."),
            dict(args=["abcda"], explain="Two characters would have to go, so False."),
        ],
        constraints=["1 <= len(s) <= 10^5", "`s` has only lowercase English letters."],
        hints=[
            "Start with the usual palindrome check from both ends. What should happen at the first mismatch?",
            "At the first mismatch, one of the two characters must be the typo. You don't know which one.",
            "Try both: is `s[left+1 .. right]` a palindrome, or is `s[left .. right-1]`? Each check is a plain two pointer scan.",
        ],
        solution="""class Solution:
    def almost_palindrome(self, s: str) -> bool:
        def is_pal(lo: int, hi: int) -> bool:
            while lo < hi:
                if s[lo] != s[hi]:
                    return False
                lo += 1
                hi -= 1
            return True

        left, right = 0, len(s) - 1
        while left < right:
            if s[left] != s[right]:
                return is_pal(left + 1, right) or is_pal(left, right - 1)
            left += 1
            right -= 1
        return True
""",
        walkthrough=[
            ["def is_pal(lo, hi):", "A helper: is the piece `s[lo..hi]` (inclusive) a palindrome? It is the plain two pointer check, with no deletions allowed."],
            ["left, right = 0, len(s) - 1", "The outer scan starts at both ends."],
            ["while left < right:", "Compare pairs until the pointers meet."],
            ["if s[left] != s[right]:", "First mismatch. One of these two characters has to be deleted, and we only get one deletion."],
            ["return is_pal(left + 1, right) or is_pal(left, right - 1)", "Try deleting the left one, then the right one. Everything outside `left..right` already matched, so only the middle needs checking."],
            ["left += 1; right -= 1", "The pair matched, keep moving inward."],
            ["return True", "No mismatch at all: it was already a palindrome."],
        ],
        approach="Normal two pointer palindrome check. At the first mismatch, spend the one allowed deletion on either side and check the rest strictly. At most two extra linear scans.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=["a"], note="single character"),
            dict(args=["ab"], note="two different characters: delete either one"),
            dict(args=["aa"], note="two equal characters"),
            dict(args=["abc"], note="three distinct characters"),
            dict(args=["abca"], note="delete an inner character"),
            dict(args=["deeee"], note="typo at the very start"),
            dict(args=["cbbcc"], note="only deleting the right side works"),
            dict(args=["ccbbc"], note="only deleting the left side works"),
            dict(args=["abcdba"], note="mismatch in the middle, one delete fixes it"),
            dict(args=["abcdea"], note="needs two deletions"),
        ],
        gen=_near_palindrome_case,
        brute="""class Solution:
    def almost_palindrome(self, s):
        if s == s[::-1]:
            return True
        for i in range(len(s)):
            t = s[:i] + s[i + 1:]
            if t == t[::-1]:
                return True
        return False
""",
        mistake_hints={"wrong": "At the first mismatch you must try BOTH deletions (skip left or skip right). Checking only one side fails on cases like 'cbbcc'.",
                       "TLE": "Trying every deletion position and rebuilding the string is O(n^2). Only the first mismatch matters."},
    ),
    dict(
        id="tp-zero-sum-triples",
        title="Three Trades That Cancel Out",
        difficulty="Medium",
        tags=["Two Pointers", "Array", "Sorting"],
        statement="""`changes` is a list of daily balance changes (positive or negative). Find every group of three values, taken from three **different positions**, that adds up to exactly `0`.

Return a list of these groups. Each group is a list of three values. Do not include the same group of values twice, even if it can be made from different positions. The groups and the values inside each group may be in any order.""",
        fn="zero_sum_triples",
        params=[("changes", "List[int]")],
        ret="List[List[int]]",
        compare="unordered_nested",
        examples=[
            dict(args=[[-2, 0, 1, 1, 2, -1]], explain="-2 + 0 + 2 = 0, -2 + 1 + 1 = 0, and -1 + 0 + 1 = 0. Three different value groups."),
            dict(args=[[3, -1, 5]], explain="The only group sums to 7, so the answer is empty."),
            dict(args=[[0, 0, 0, 0]], explain="[0, 0, 0] can be made many ways, but it is listed once."),
        ],
        constraints=["0 <= len(changes) <= 1000", "-10^5 <= changes[i] <= 10^5"],
        hints=[
            "Brute force tries every triple: O(n^3). Can you reduce it to a problem you already know?",
            "Fix the first value `a`. Then you need two more values that sum to `-a`. That is the sorted pair-sum problem.",
            "Sort first. For each index i, run two pointers on the part to the right of i.",
            "To avoid repeats: skip `i` when `nums[i] == nums[i - 1]`, and after finding a group, move `left` past equal values.",
        ],
        solution="""class Solution:
    def zero_sum_triples(self, changes: List[int]) -> List[List[int]]:
        nums = sorted(changes)
        result = []
        for i in range(len(nums) - 2):
            if i > 0 and nums[i] == nums[i - 1]:
                continue
            if nums[i] > 0:
                break
            left, right = i + 1, len(nums) - 1
            while left < right:
                total = nums[i] + nums[left] + nums[right]
                if total < 0:
                    left += 1
                elif total > 0:
                    right -= 1
                else:
                    result.append([nums[i], nums[left], nums[right]])
                    left += 1
                    right -= 1
                    while left < right and nums[left] == nums[left - 1]:
                        left += 1
        return result
""",
        walkthrough=[
            ["nums = sorted(changes)", "Sorting makes the pair search work and puts equal values next to each other, which makes skipping repeats easy. We sort a copy so the input is untouched."],
            ["for i in range(len(nums) - 2):", "`i` is the first (smallest) value of the group. We need two more values after it, hence `- 2`."],
            ["if i > 0 and nums[i] == nums[i - 1]: continue", "Same first value as last time would find the very same groups again, so skip it."],
            ["if nums[i] > 0: break", "The smallest value is already positive, so the three can't sum to 0. Every later i is even bigger, so stop."],
            ["left, right = i + 1, len(nums) - 1", "Two pointers over the rest of the list, looking for a pair that sums to `-nums[i]`."],
            ["total = nums[i] + nums[left] + nums[right]", "The sum of the current group of three."],
            ["if total < 0: left += 1", "Too small, so we need a bigger value: move `left` right."],
            ["elif total > 0: right -= 1", "Too big, so we need a smaller value: move `right` left."],
            ["result.append([...]); left += 1; right -= 1", "Found one. Record it and move both pointers, since this pair is used up."],
            ["while left < right and nums[left] == nums[left - 1]: left += 1", "Skip copies of the value we just used, or we would record the same group again."],
            ["return result", "Every distinct group, each found exactly once."],
        ],
        approach="Sort, then fix the first value and solve the sorted pair-sum problem on the rest with two pointers. Skip equal neighbors to avoid repeated groups. O(n^2) overall, far better than O(n^3).",
        complexity=["O(n^2)", "O(1) extra besides the sorted copy and the output"],
        tests=[
            dict(args=[[]], note="empty list"),
            dict(args=[[0]], note="fewer than three values"),
            dict(args=[[0, 0]], note="two zeros only"),
            dict(args=[[0, 0, 0]], note="exactly three zeros"),
            dict(args=[[1, 2, -3]], note="exactly one group"),
            dict(args=[[1, 2, 3, 4]], note="all positive: no group"),
            dict(args=[[-1, -1, -1, 2, 2, 2]], note="many duplicates, one distinct group"),
            dict(args=[[-4, -2, -2, -2, 0, 1, 2, 2, 2, 3, 3, 4, 4, 6, 6]], note="many groups with repeated values"),
            dict(args=[[-5, 1, 4, -5, 1, 4]], note="the same group available from different positions"),
        ],
        gen=_three_sum_case,
        brute="""class Solution:
    def zero_sum_triples(self, changes):
        from itertools import combinations
        found = set()
        for c in combinations(changes, 3):
            if sum(c) == 0:
                found.add(tuple(sorted(c)))
        return [list(t) for t in found]
""",
        mistake_hints={"wrong": "Duplicate groups are the usual bug. Skip `i` when nums[i] == nums[i-1], and after a match move `left` past equal values.",
                       "TLE": "Three nested loops are O(n^3). Sort, fix one value, and use two pointers for the other two."},
    ),
    dict(
        id="tp-three-color-sort",
        title="Sort the Red, White and Blue Flags",
        difficulty="Medium",
        tags=["Two Pointers", "Array", "In Place", "Sorting"],
        statement="""A parade line of flags is stored in `flags`, where `0` is red, `1` is white and `2` is blue. Rearrange the list **in place** so all reds come first, then whites, then blues.

Don't call a library sort. Aim for a single pass with O(1) extra memory. Return nothing.""",
        fn="sort_flags",
        params=[("flags", "List[int]")],
        ret="None",
        inplace=0,
        examples=[
            dict(args=[[2, 0, 1, 2, 0, 1]], explain="Becomes [0, 0, 1, 1, 2, 2]."),
            dict(args=[[1, 0]], explain="Becomes [0, 1]."),
        ],
        constraints=["0 <= len(flags) <= 300", "Each value is 0, 1 or 2."],
        hints=[
            "Counting how many 0s, 1s and 2s there are and rewriting works in two passes. Can you do it in one?",
            "Keep three regions: reds at the front, blues at the back, and an unknown part in the middle.",
            "Use `low` (next slot for a 0), `mid` (current item) and `high` (next slot for a 2, from the back).",
            "A 0 swaps with `low` (move both low and mid). A 2 swaps with `high` (move only high, because the swapped-in item hasn't been looked at). A 1 just moves mid.",
        ],
        solution="""class Solution:
    def sort_flags(self, flags: List[int]) -> None:
        low, mid, high = 0, 0, len(flags) - 1
        while mid <= high:
            if flags[mid] == 0:
                flags[low], flags[mid] = flags[mid], flags[low]
                low += 1
                mid += 1
            elif flags[mid] == 2:
                flags[mid], flags[high] = flags[high], flags[mid]
                high -= 1
            else:
                mid += 1
""",
        walkthrough=[
            ["low, mid, high = 0, 0, len(flags) - 1", "Regions: [0, low) is red, [low, mid) is white, [mid, high] is unknown, (high, end] is blue. At the start everything is unknown."],
            ["while mid <= high:", "Keep going while there is an unknown item. `<=` because the item at `high` itself is still unknown."],
            ["if flags[mid] == 0:", "A red flag belongs at the front."],
            ["flags[low], flags[mid] = flags[mid], flags[low]; low += 1; mid += 1", "Swap it to position `low`. The item that came back from `low` was white (already checked), so `mid` can safely move on too."],
            ["elif flags[mid] == 2:", "A blue flag belongs at the back."],
            ["flags[mid], flags[high] = flags[high], flags[mid]; high -= 1", "Swap it to `high` and shrink the blue region. Do NOT move `mid`: the item we just pulled in from `high` hasn't been looked at yet."],
            ["else: mid += 1", "A white flag is already in the right region. Just move on."],
        ],
        approach="The Dutch national flag method: three pointers split the list into red, white, unknown and blue regions. Each step shrinks the unknown region by one, so it is one pass.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[]], note="empty list"),
            dict(args=[[2]], note="single item"),
            dict(args=[[0, 0, 0]], note="all red"),
            dict(args=[[2, 2, 2]], note="all blue"),
            dict(args=[[2, 1, 0]], note="reverse order"),
            dict(args=[[0, 1, 2]], note="already sorted"),
            dict(args=[[2, 0, 2, 0]], note="no white at all"),
            dict(args=[[1, 1, 2, 0, 1]], note="mostly white"),
            dict(args=[[2, 2, 0, 0, 1, 1, 2, 0]], note="swap from high brings in another 2"),
        ],
        gen=lambda r: [[r.randint(0, 2) for _ in range(r.randint(0, 25))]],
        brute="""class Solution:
    def sort_flags(self, flags):
        counts = [flags.count(c) for c in range(3)]
        flags[:] = [0] * counts[0] + [1] * counts[1] + [2] * counts[2]
""",
        mistake_hints={"wrong": "After swapping a 2 to the back, don't move `mid`. The value that came from `high` still needs to be checked.",
                       "IndexError": "The loop condition is `mid <= high`, and `high` starts at len(flags) - 1."},
    ),
    dict(
        id="tp-widest-container",
        title="Two Walls That Hold the Most Water",
        difficulty="Medium",
        tags=["Two Pointers", "Array", "Greedy"],
        statement="""`walls[i]` is the height of a vertical wall standing at position `i` on a flat floor. Pick two walls. Together with the floor they form a tank whose water level can be at most the **shorter** wall, and whose width is the distance between the positions.

Return the largest amount of water such a tank can hold, which is `min(walls[i], walls[j]) * (j - i)`. Walls in between do not get in the way.""",
        fn="most_water",
        params=[("walls", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[2, 7, 3, 6, 4, 1]], explain="Walls at positions 1 and 4: min(7, 4) * 3 = 12. No other pair beats it."),
            dict(args=[[5, 5]], explain="min(5, 5) * 1 = 5."),
        ],
        constraints=["2 <= len(walls) <= 10^5", "0 <= walls[i] <= 10^4"],
        hints=[
            "Brute force checks every pair, O(n^2). Start with the widest tank: the first and last wall.",
            "From there, any other tank is narrower. To have a chance at more water, it needs a taller short wall.",
            "Move the pointer at the **shorter** wall inward. Moving the taller one can never help, because the short wall still limits the height and the width shrinks.",
        ],
        solution="""class Solution:
    def most_water(self, walls: List[int]) -> int:
        left, right = 0, len(walls) - 1
        best = 0
        while left < right:
            height = min(walls[left], walls[right])
            best = max(best, height * (right - left))
            if walls[left] < walls[right]:
                left += 1
            else:
                right -= 1
        return best
""",
        walkthrough=[
            ["left, right = 0, len(walls) - 1", "Start with the widest possible tank."],
            ["best = 0", "Largest amount seen so far."],
            ["while left < right:", "A tank needs two different walls."],
            ["height = min(walls[left], walls[right])", "Water spills over the shorter wall, so it sets the level."],
            ["best = max(best, height * (right - left))", "Area is height times width. Keep the best."],
            ["if walls[left] < walls[right]: left += 1", "The left wall is the short one. Every tank that keeps it and uses a closer right wall is narrower and still capped by it, so none can beat what we just measured. Drop it."],
            ["else: right -= 1", "Same reasoning when the right wall is shorter (or they tie: dropping either is safe)."],
            ["return best", "Every pair we skipped was proven to be no better."],
        ],
        approach="Start wide and move the shorter wall inward each time. The shorter wall can't be part of any better tank, so dropping it loses nothing. One pass.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[1, 1]], note="two equal walls"),
            dict(args=[[0, 0]], note="zero height walls"),
            dict(args=[[0, 9]], note="one wall has height 0"),
            dict(args=[[4, 4, 4, 4]], note="all the same height: widest wins"),
            dict(args=[[1, 2, 3, 4, 5]], note="increasing heights"),
            dict(args=[[5, 4, 3, 2, 1]], note="decreasing heights"),
            dict(args=[[1, 9, 1, 1, 1, 9, 1]], note="two tall walls in the middle"),
            dict(args=[[10, 1, 1, 1, 1, 1, 1, 1, 1, 10]], note="answer uses the two ends"),
        ],
        gen=lambda r: [ints(r, r.randint(2, 30), 0, 20)],
        brute="""class Solution:
    def most_water(self, walls):
        best = 0
        for i in range(len(walls)):
            for j in range(i + 1, len(walls)):
                best = max(best, min(walls[i], walls[j]) * (j - i))
        return best
""",
        mistake_hints={"wrong": "Always move the SHORTER wall. Moving the taller one can only lose water.",
                       "TLE": "Checking every pair is O(n^2). Start with the two ends and move one pointer per step."},
    ),
    dict(
        id="tp-trapped-rain",
        title="Rain Caught Between the Buildings",
        difficulty="Hard",
        tags=["Two Pointers", "Array", "Dynamic Programming"],
        statement="""A skyline is drawn as bars of width 1: `heights[i]` is the height of the bar at position `i`. After a heavy rain, water settles in the dips between bars.

Return the total number of unit squares of water trapped. Water at a position can rise only as high as the **lower** of the tallest bar to its left and the tallest bar to its right.""",
        fn="trapped_rain",
        params=[("heights", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[3, 0, 1, 0, 2]], explain="Above position 1: min(3, 2) - 0 = 2. Position 2: 2 - 1 = 1. Position 3: 2 - 0 = 2. Total 5."),
            dict(args=[[1, 2, 3]], explain="Heights only rise, so water runs off. 0."),
            dict(args=[[4, 1, 1, 4]], explain="3 + 3 = 6."),
        ],
        constraints=["0 <= len(heights) <= 2 * 10^4", "0 <= heights[i] <= 10^5"],
        hints=[
            "Look at one position. How much water sits on top of it?",
            "water[i] = min(tallest bar on the left, tallest bar on the right) - heights[i], if that is positive. Computing the left and right maxima as two arrays gives O(n) time and O(n) space.",
            "For O(1) space: use two pointers and keep `left_max` and `right_max`. Whichever side has the smaller max is the limiting side.",
            "If `left_max < right_max`, the water at `left` is exactly `left_max - heights[left]`, because something at least as tall as right_max is waiting on the right. Then move `left`. Otherwise do the mirror on the right.",
        ],
        solution="""class Solution:
    def trapped_rain(self, heights: List[int]) -> int:
        left, right = 0, len(heights) - 1
        left_max = right_max = 0
        water = 0
        while left <= right:
            left_max = max(left_max, heights[left])
            right_max = max(right_max, heights[right])
            if left_max < right_max:
                water += left_max - heights[left]
                left += 1
            else:
                water += right_max - heights[right]
                right -= 1
        return water
""",
        walkthrough=[
            ["left, right = 0, len(heights) - 1", "One pointer at each end. Positions get settled from the outside in."],
            ["left_max = right_max = 0", "The tallest bar seen so far from the left, and from the right."],
            ["water = 0", "Running total."],
            ["while left <= right:", "`<=` this time, because every position (including the last one where the pointers meet) needs its water counted."],
            ["left_max = max(left_max, heights[left]); right_max = max(...)", "Include the current bars in the maxima. If the bar itself is the new max, its water becomes 0, which is right."],
            ["if left_max < right_max:", "The left side is the limit. We know a wall at least `right_max` tall exists to the right of `left`, so the right side won't be what spills."],
            ["water += left_max - heights[left]; left += 1", "So the level at `left` is exactly `left_max`. Add the water and settle this position."],
            ["else: water += right_max - heights[right]; right -= 1", "Mirror case: the right side is the limit, so settle `right`."],
            ["return water", "Every position was settled once."],
        ],
        approach="Water at i is min(max to the left, max to the right) minus the height. Two pointers keep a running max from each side and always settle the side with the smaller max, because that max is the true limit there. O(n) time, O(1) space.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[]], note="empty skyline"),
            dict(args=[[5]], note="single bar"),
            dict(args=[[2, 0]], note="two bars, no room for water"),
            dict(args=[[2, 0, 2]], note="one simple dip"),
            dict(args=[[0, 0, 0]], note="flat ground"),
            dict(args=[[5, 4, 3, 2, 1]], note="only falling"),
            dict(args=[[3, 3, 3]], note="all the same height"),
            dict(args=[[0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]], note="several pools of different depth"),
            dict(args=[[5, 2, 1, 2, 1, 5]], note="one deep pool with an uneven floor"),
            dict(args=[[1, 0, 9, 0, 1]], note="tall bar in the middle, short sides"),
        ],
        gen=_water_case,
        brute="""class Solution:
    def trapped_rain(self, heights):
        total = 0
        for i in range(len(heights)):
            level = min(max(heights[:i + 1]), max(heights[i:]))
            total += level - heights[i]
        return total
""",
        mistake_hints={"wrong": "The level at a position is min(left max, right max). Settle the side whose max is SMALLER, and count each position exactly once (`while left <= right`).",
                       "TLE": "Recomputing the left and right maxima for every position is O(n^2). Keep running maxima instead."},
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
    out = []
    for n, (_, explain) in enumerate(parts):
        code = "\n".join(lines[starts[n]:starts[n + 1]]).rstrip()
        out.append(dict(code=code, explain=explain))
    return out


LEARN = {
    "clean-palindrome": dict(
        restate="""You get a sentence. Throw away everything that isn't a letter or a digit, and treat uppercase and lowercase as the same. Does what's left read the same forward and backward?

Example in words: \"Step on no pets!\" becomes \"steponnopets\", which is the same reversed, so the answer is `True`.""",
        brute="""Build the cleaned string, then compare it with its reverse:

```python
class Solution:
    def is_clean_palindrome(self, s: str) -> bool:
        t = []
        for c in s:
            if c.isalnum():  # keep letters and digits only
                t.append(c.lower())
        return t == t[::-1]
```

This is actually O(n) time, so it is not slow. The cost is **memory**: it builds two extra copies of the text (O(n) space). Interviewers often ask for O(1) extra space, which needs a different idea.""",
        insight="""\"Reads the same forward and backward\" means character 0 must equal the last character, character 1 the second to last, and so on. That is the **pair from both ends** shape from the lesson's `two_pointer_template`: `left` at the start, `right` at the end, walking inward.

The only twist is skipping characters that don't count. When a pointer sits on a space or comma, move just that pointer.""",
        trace="""Example 1: `\"Step on no pets!\"` (length 16, so `left = 0`, `right = 15`).

| step | left, char | right, char | action |
|---|---|---|---|
| 1 | 0 'S' | 15 '!' | '!' doesn't count: `right` to 14 |
| 2 | 0 'S' | 14 's' | 's' == 's': both move |
| 3 | 1 't' | 13 't' | match, both move |
| 4 | 2 'e' | 12 'e' | match, both move |
| 5 | 3 'p' | 11 'p' | match, both move |
| 6 | 4 ' ' | 10 ' ' | space doesn't count: `left` to 5 |
| 7 | 5 'o' | 10 ' ' | space: `right` to 9 |
| 8 | 5 'o' | 9 'o' | match, both move |
| 9 | 6 'n' | 8 'n' | match, both move |
| 10 | 7 ' ' | 7 ' ' | `left < right` is False: stop |

No mismatch was found, so return `True`.""",
        chunks=[
            ("class Solution", "The method header, then the two pointers: `left` on the first character, `right` on the last. For an empty string `right` is -1, so the loop below never runs and we return True."),
            ("while left < right", "Loop while there are still two different characters to compare. When the pointers meet, the middle character has no partner and needs no check.\n\n`isalnum()` is True for letters and digits. If `s[left]` is anything else, skip it by moving only `left`, then go around the loop again. Same for `right`. We move one pointer at a time, so the other one keeps its spot waiting for a partner."),
            ("elif s[left].lower()", "Both characters count now. `.lower()` makes 'S' and 's' equal. One mismatch is enough to prove it's not a palindrome, so return False right away."),
            ("else:", "They matched, so this pair is done. Move both pointers inward."),
            ("return True", "We only get here if every pair matched."),
        ],
    ),
    "sorted-pair-target": dict(
        restate="""You get a sorted list of numbers and a target. Exactly one pair of positions adds up to the target. Return the two positions, smaller one first.

Example in words: in `[1, 3, 4, 6, 8, 11]` with target 10, 4 + 6 = 10, and they sit at positions 2 and 3, so return `[2, 3]`.""",
        brute="""Try every pair:

```python
class Solution:
    def pair_with_sum(self, nums: List[int], target: int) -> List[int]:
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] + nums[j] == target:
                    return [i, j]
```

That's about n^2 / 2 pairs. With n = 30,000 that is 450 million checks, far too slow. It also ignores the fact that the list is sorted.""",
        insight="""The word **sorted** is the hint. Look at the smallest and largest values together:

- If their sum is too small, the smallest value can't be in the answer: even the biggest partner isn't enough. Drop it (`left += 1`).
- If the sum is too big, the largest value can't be in the answer: even the smallest partner is too much. Drop it (`right -= 1`).

Each step throws away one value for good. That's exactly the lesson's `two_pointer_template`.""",
        trace="""Example 1: `nums = [1, 3, 4, 6, 8, 11]`, `target = 10`.

| step | left (value) | right (value) | total | action |
|---|---|---|---|---|
| 1 | 0 (1) | 5 (11) | 12 | too big: `right -= 1` |
| 2 | 0 (1) | 4 (8) | 9 | too small: `left += 1` |
| 3 | 1 (3) | 4 (8) | 11 | too big: `right -= 1` |
| 4 | 1 (3) | 3 (6) | 9 | too small: `left += 1` |
| 5 | 2 (4) | 3 (6) | 10 | found: return `[2, 3]` |""",
        chunks=[
            ("class Solution", "Method header and the two pointers at the smallest value (`left`) and the largest value (`right`)."),
            ("while left < right", "A pair needs two different positions, so stop when the pointers meet. Compute the sum of the current pair."),
            ("if total == target", "Found it. `left` is always less than `right`, so the order is already correct."),
            ("if total < target", "Too small: drop the smallest value by moving `left` right. Otherwise (too big) drop the largest by moving `right` left. Only one pointer moves per step."),
            ("return []", "Never reached when a pair is guaranteed, but it keeps the function from returning None by accident."),
        ],
    ),
    "tp-reverse-letters": dict(
        restate="""You get a list of single characters. Reverse it, but change the list itself instead of making a new one, and use only a couple of extra variables.

Example in words: `[\"d\", \"a\", \"t\", \"a\"]` must become `[\"a\", \"t\", \"a\", \"d\"]`, in the same list object.""",
        brute="""The obvious Python answer is `letters[:] = letters[::-1]`. It's O(n) time, which is already optimal, but `letters[::-1]` builds a full copy first, so it uses O(n) extra memory. The task asks for O(1) extra memory, so we need to swap items in place.

In code:

```python
class Solution:
    def reverse_letters(self, letters: List[str]) -> None:
        letters[:] = letters[::-1]
```""",
        insight="""After reversing, position 0 holds what was last, and the last position holds what was first. So the first and last items simply **swap**. Then the second and second to last, and so on. That is the lesson's `two_pointer_template` with both pointers moving inward after every swap.""",
        trace="""Example 1: `[\"d\", \"a\", \"t\", \"a\"]`.

1. `left = 0`, `right = 3`: swap 'd' and 'a' → `[\"a\", \"a\", \"t\", \"d\"]`. Move to 1 and 2.
2. `left = 1`, `right = 2`: swap 'a' and 't' → `[\"a\", \"t\", \"a\", \"d\"]`. Move to 2 and 1.
3. `left = 2`, `right = 1`: `left < right` is False, stop.

Result: `[\"a\", \"t\", \"a\", \"d\"]`.""",
        chunks=[
            ("class Solution", "Method header. It returns `None` because the judge reads the list you changed. `left` starts on the first item and `right` on the last."),
            ("while left < right", "Keep swapping pairs until the pointers meet (odd length, the middle stays put) or cross (even length)."),
            ("letters[left], letters[right]", "Python's tuple swap. The right-hand side is evaluated first, into a temporary pair, then assigned, so no `temp` variable is needed. Then both pointers step inward because this pair is finished."),
        ],
    ),
    "tp-is-subsequence": dict(
        restate="""Can you find the letters of `small` inside `big`, in order, with gaps allowed? You may skip letters in `big` but never reorder.

Example in words: \"tea\" is hidden in \"theatre\": t (position 0), then e (2), then a (3).""",
        brute="""Try every way of picking `len(small)` positions out of `big` and check if they spell `small`. With combinations that is "len(big) choose len(small)" tries, which explodes: picking 50 positions from 10,000 is an astronomically large number. Hopeless.

In code:

```python
class Solution:
    def is_hidden(self, small: str, big: str) -> bool:
        # every way to pick len(small) positions out of big, in order
        for positions in combinations(range(len(big)), len(small)):
            picked = "".join(big[p] for p in positions)
            if picked == small:
                return True
        return False
```""",
        insight="""Use each letter of `big` as soon as it matches what you need next. Taking the earliest match is always safe: it leaves the most of `big` for the remaining letters. This is the **same direction** two pointer idea from the lesson (like `fast_slow_template`): one pointer walks through `big` every step, the other (`i` in `small`) only moves when it finds a match.""",
        trace="""Example 1: `small = \"tea\"`, `big = \"theatre\"`.

| ch from big | i before | small[i] | match? | i after |
|---|---|---|---|---|
| t | 0 | t | yes | 1 |
| h | 1 | e | no | 1 |
| e | 1 | e | yes | 2 |
| a | 2 | a | yes | 3 |
| t, r, e | 3 | (done) | skip | 3 |

`i == len(small) == 3`, so return `True`.""",
        chunks=[
            ("class Solution", "Method header. `i` is the position in `small` of the next letter we still need."),
            ("for ch in big", "The loop is the second pointer: it visits every letter of `big` once. If we still need letters (`i < len(small)`, checked first so we never index past the end) and this letter is the one we need, check it off by moving `i`."),
            ("return i == len(small)", "If `i` moved past every letter of `small`, all of them were found in order."),
        ],
    ),
    "tp-zeros-to-back": dict(
        restate="""A list has some zeros. Move all zeros to the end, keep the other numbers in their original order, and do it inside the same list.

Example in words: `[0, 4, 0, 0, 7, 2]` becomes `[4, 7, 2, 0, 0, 0]`.""",
        brute="""Each time you see a zero, `pop` it out and `append` it at the end:

```python
class Solution:
    def zeros_to_back(self, stock: List[int]) -> None:
        i = 0
        for _ in range(len(stock)):  # look at each original item once
            if stock[i] == 0:
                stock.pop(i)     # O(n): later items shift left, so don't move i
                stock.append(0)
            else:
                i += 1
```

Each `pop(i)` shifts every later item one step left, which is O(n). Doing that for up to n zeros is O(n^2): 10^4 squared is 10^8 shifts. Too slow, and the loop indexes get confusing as the list moves under you.""",
        insight="""Think of it as **keeping** the non-zero values and packing them at the front, in order. That's the lesson's `fast_slow_template`: `fast` reads every value, `slow` marks the next slot for a kept value. Swapping (instead of copying) makes the zeros drift to the back automatically.""",
        trace="""Example 1: `[0, 4, 0, 0, 7, 2]`.

| fast | value | action | list after | slow |
|---|---|---|---|---|
| 0 | 0 | skip | [0, 4, 0, 0, 7, 2] | 0 |
| 1 | 4 | swap 0 and 1 | [4, 0, 0, 0, 7, 2] | 1 |
| 2 | 0 | skip | same | 1 |
| 3 | 0 | skip | same | 1 |
| 4 | 7 | swap 1 and 4 | [4, 7, 0, 0, 0, 2] | 2 |
| 5 | 2 | swap 2 and 5 | [4, 7, 2, 0, 0, 0] | 3 |""",
        chunks=[
            ("class Solution", "Method header (returns `None`, the judge reads the list). `slow = 0`: the next front slot that should receive a non-zero value."),
            ("for fast in range", "`fast` visits every index once. We only act when the value is non-zero."),
            ("stock[slow], stock[fast]", "Swap the kept value into the front slot. The slot at `slow` held a zero (or the same value when `slow == fast`), so a zero moves back. Then one more front slot is final, so `slow` moves up."),
        ],
    ),
    "tp-sorted-squares": dict(
        restate="""You get a sorted list that may have negative numbers. Square every number and return the squares in sorted order.

Example in words: `[-5, -2, 0, 3, 4]` squares to 25, 4, 0, 9, 16, which sorted is `[0, 4, 9, 16, 25]`.""",
        brute="""```python
class Solution:
    def sorted_squares(self, readings: List[int]) -> List[int]:
        return sorted(x * x for x in readings)
```

Short and correct, but sorting is O(n log n). It also ignores that the input is already sorted. The O(n) version is what interviewers want to see.""",
        insight="""Negative numbers flip order when squared: -5 is the smallest but 25 is the biggest square. Where are the **largest** squares? At the two ends of the sorted list (very negative on the left, very positive on the right).

So use the lesson's `two_pointer_template` from both ends: compare the two ends, place the bigger square at the **back** of the answer, and move that pointer inward. You fill the answer from largest to smallest.""",
        trace="""Example 1: `[-5, -2, 0, 3, 4]`.

| pos | left (value) | right (value) | bigger | result |
|---|---|---|---|---|
| 4 | 0 (-5) | 4 (4) | -5 → 25 | [0, 0, 0, 0, 25] |
| 3 | 1 (-2) | 4 (4) | 4 → 16 | [0, 0, 0, 16, 25] |
| 2 | 1 (-2) | 3 (3) | 3 → 9 | [0, 0, 9, 16, 25] |
| 1 | 1 (-2) | 2 (0) | -2 → 4 | [0, 4, 9, 16, 25] |
| 0 | 2 (0) | 2 (0) | tie → 0 | [0, 4, 9, 16, 25] |""",
        chunks=[
            ("class Solution", "Method header. Save `n`, make the answer list `[0] * n` up front (so we can write to any position), and put the pointers at both ends."),
            ("for pos in range", "`range(n - 1, -1, -1)` counts down: n - 1, n - 2, ..., 0. Each step fills one position of the answer, from the back."),
            ("if abs(readings[left])", "The bigger absolute value has the bigger square. If the left end wins, place its square and move `left` inward."),
            ("else:", "Otherwise the right end wins (ties too, which is fine since both squares are equal). Place it and move `right` inward."),
            ("return result", "Filled from largest to smallest at falling positions, so it's sorted ascending."),
        ],
    ),
    "tp-one-delete-palindrome": dict(
        restate="""A string might have one typo. Is it a palindrome if you are allowed to delete **at most one** character?

Example in words: \"radxar\" is not a palindrome, but deleting the 'x' gives \"radar\", so the answer is `True`.""",
        brute="""Check the string, then try deleting each position and check again:

```python
class Solution:
    def almost_palindrome(self, s: str) -> bool:
        if s == s[::-1]:
            return True
        for i in range(len(s)):
            t = s[:i] + s[i + 1:]  # s without position i
            if t == t[::-1]:
                return True
        return False
```

Each try builds and checks a new string in O(n), and there are n tries: O(n^2). For n = 10^5 that's 10^10 steps. Too slow.""",
        insight="""Run the normal palindrome check with the lesson's `two_pointer_template`. Everything is fine until the **first mismatch**. At that point one of the two mismatched characters must be the typo, and you don't know which, so try both:

- skip the left one: is `s[left+1 .. right]` a palindrome?
- skip the right one: is `s[left .. right-1]` a palindrome?

The outer parts already matched, so only the middle piece needs checking, with no more deletions allowed.""",
        trace="""Example 2: `\"radxar\"` (indexes 0 to 5).

1. left 0 'r', right 5 'r': match, move in.
2. left 1 'a', right 4 'a': match, move in.
3. left 2 'd', right 3 'x': mismatch.
   - Skip left: is `s[3..3]` = \"x\" a palindrome? Yes (one character).
4. Return `True`.

Example 3: `\"abcda\"`: after 'a' == 'a', left 1 'b' vs right 3 'd' mismatch. Skip left: \"cd\" is not a palindrome. Skip right: \"bc\" is not. Return `False`.""",
        chunks=[
            ("class Solution", "Method header and a helper `is_pal(lo, hi)`: the plain two pointer palindrome check on the piece `s[lo..hi]` (both ends included). It returns False at the first mismatch and True if all pairs match. Defining it inside the method lets it read `s` directly."),
            ("left, right = 0", "The main scan: pointers at both ends."),
            ("while left < right", "Compare pairs moving inward. At the first mismatch, spend the one deletion: try skipping the left character, and if that fails (`or`), try skipping the right one. Whatever those checks say is the final answer."),
            ("left += 1", "The pair matched, so move both pointers in."),
            ("return True", "No mismatch at all: it was already a palindrome."),
        ],
    ),
    "tp-zero-sum-triples": dict(
        restate="""Find every group of three numbers (from three different positions) that adds up to 0. Each group of **values** should appear once, even if you can build it from different positions.

Example in words: in `[-2, 0, 1, 1, 2, -1]` the groups are {-2, 0, 2}, {-2, 1, 1} and {-1, 0, 1}.""",
        brute="""Three nested loops over all triples, storing sorted triples in a set to remove repeats:

```python
class Solution:
    def zero_sum_triples(self, changes: List[int]) -> List[List[int]]:
        n = len(changes)
        found = set()
        for i in range(n):
            for j in range(i + 1, n):
                for k in range(j + 1, n):
                    if changes[i] + changes[j] + changes[k] == 0:
                        triple = tuple(sorted([changes[i], changes[j], changes[k]]))
                        found.add(triple)  # the set ignores repeats
        return [list(triple) for triple in found]
```

That's O(n^3). With n = 1000 it's about 166 million triples, far too slow in Python.""",
        insight="""Fix the first number `a`. Now you need two numbers that sum to `-a`, and that is the **sorted pair sum** problem you already know (`sorted-pair-target`). So: sort once, then for each `i` run the lesson's `two_pointer_template` on the part to the right of `i`. That's O(n) per `i`, O(n^2) total.

Sorting also puts equal values side by side, which makes skipping repeats easy: skip an `i` equal to the previous one, and after a match move `left` past equal values.""",
        trace="""Example 1 sorted: `[-2, -1, 0, 1, 1, 2]`.

| i (value) | left (value) | right (value) | total | action |
|---|---|---|---|---|
| 0 (-2) | 1 (-1) | 5 (2) | -1 | too small: left++ |
| 0 (-2) | 2 (0) | 5 (2) | 0 | record [-2, 0, 2], move both |
| 0 (-2) | 3 (1) | 4 (1) | 0 | record [-2, 1, 1], move both, pointers cross |
| 1 (-1) | 2 (0) | 5 (2) | 1 | too big: right-- |
| 1 (-1) | 2 (0) | 4 (1) | 0 | record [-1, 0, 1] |
| 2 (0) | 3 (1) | 5 (2) | 3 | too big: right-- |
| 2 (0) | 3 (1) | 4 (1) | 2 | too big, pointers cross |
| 3 (1) | | | | nums[i] > 0: stop |""",
        chunks=[
            ("class Solution", "Method header. `sorted()` returns a sorted copy (the input stays untouched). `result` collects the groups."),
            ("for i in range", "`i` picks the smallest number of the group. We need two more after it, hence `len(nums) - 2`.\n\nSkip `i` if its value equals the previous one: it would find exactly the same groups again. And if `nums[i] > 0`, all three numbers are positive from here on, so nothing can sum to 0: `break` ends the loop early."),
            ("left, right = i + 1", "Set up the pair search on everything to the right of `i`, and compute the current total."),
            ("if total < 0", "Too small: move `left` right to a bigger value. Too big: move `right` left to a smaller value."),
            ("else:", "A match. Record it and move both pointers, since this pair is used up. Then skip any `left` values equal to the one we just used, otherwise the same group would be recorded again."),
            ("return result", "Each distinct group was recorded exactly once."),
        ],
    ),
    "tp-three-color-sort": dict(
        restate="""A list contains only 0s, 1s and 2s. Rearrange it in place so all 0s come first, then 1s, then 2s, without calling a sort.

Example in words: `[2, 0, 1, 2, 0, 1]` becomes `[0, 0, 1, 1, 2, 2]`.""",
        brute="""Count each color, then rewrite the list:

```python
class Solution:
    def sort_flags(self, flags: List[int]) -> None:
        c0, c1, c2 = flags.count(0), flags.count(1), flags.count(2)
        flags[:] = [0] * c0 + [1] * c1 + [2] * c2  # [:] writes into the original list
```

This is O(n) and fine in practice, but it takes two passes. The classic follow-up asks for **one pass** with O(1) memory, which needs three pointers.""",
        insight="""Keep the list split into four regions with three pointers:

- `[0, low)`: all 0s (done)
- `[low, mid)`: all 1s (done)
- `[mid, high]`: not looked at yet
- `(high, end]`: all 2s (done)

Look at `flags[mid]`: a 0 swaps to `low`, a 2 swaps to `high`, a 1 stays. Every step shrinks the unknown region by one. This extends the lesson's `fast_slow_template` (a write pointer at the front) with a second write pointer at the back.""",
        trace="""Example 1: `[2, 0, 1, 2, 0, 1]`, start low = 0, mid = 0, high = 5.

| flags[mid] | action | list after | low, mid, high |
|---|---|---|---|
| 2 | swap mid and high, high-- | [1, 0, 1, 2, 0, 2] | 0, 0, 4 |
| 1 | mid++ | same | 0, 1, 4 |
| 0 | swap low and mid, low++, mid++ | [0, 1, 1, 2, 0, 2] | 1, 2, 4 |
| 1 | mid++ | same | 1, 3, 4 |
| 2 | swap mid and high, high-- | [0, 1, 1, 0, 2, 2] | 1, 3, 3 |
| 0 | swap low and mid, low++, mid++ | [0, 0, 1, 1, 2, 2] | 2, 4, 3 |

`mid > high`, so stop.""",
        chunks=[
            ("class Solution", "Method header. `low` is where the next 0 goes, `mid` is the item being examined, `high` is where the next 2 goes (filling from the back)."),
            ("while mid <= high", "Run while there are unknown items. `<=` because the item at `high` itself hasn't been looked at."),
            ("if flags[mid] == 0", "A 0 belongs at the front: swap it to `low`. The item coming back from `low` is a 1 we already checked (or the same item), so both `low` and `mid` move forward."),
            ("elif flags[mid] == 2", "A 2 belongs at the back: swap it to `high` and shrink the back region. `mid` does NOT move, because the item we just pulled in from `high` hasn't been examined yet."),
            ("else:", "A 1 is already in the middle region. Just move on."),
        ],
    ),
    "tp-widest-container": dict(
        restate="""Each number is the height of a wall. Pick two walls; the water between them can rise only to the shorter wall, and its width is the distance between them. Find the biggest amount of water.

Example in words: in `[2, 7, 3, 6, 4, 1]`, walls 7 (position 1) and 4 (position 4) hold min(7, 4) * 3 = 12.""",
        brute="""Check every pair of walls:

```python
class Solution:
    def most_water(self, walls: List[int]) -> int:
        best = 0
        for i in range(len(walls)):
            for j in range(i + 1, len(walls)):
                height = min(walls[i], walls[j])  # water spills over the shorter wall
                width = j - i
                best = max(best, height * width)
        return best
```

O(n^2). With n = 10^5 that's 5 * 10^9 pairs. Too slow.""",
        insight="""Start with the widest pair: the two ends. Every other pair is narrower. Now ask: can the **shorter** wall be part of any better pair? Any pair using it with a closer partner is narrower and still capped by that short wall's height, so no. Drop it.

That gives the lesson's `two_pointer_template` rule: always move the pointer at the shorter wall. Each step rules out a whole group of pairs.""",
        trace="""Example 1: `[2, 7, 3, 6, 4, 1]`.

| left (h) | right (h) | height | area | best | move |
|---|---|---|---|---|---|
| 0 (2) | 5 (1) | 1 | 5 | 5 | right is shorter: right-- |
| 0 (2) | 4 (4) | 2 | 8 | 8 | left is shorter: left++ |
| 1 (7) | 4 (4) | 4 | 12 | 12 | right is shorter: right-- |
| 1 (7) | 3 (6) | 6 | 12 | 12 | right is shorter: right-- |
| 1 (7) | 2 (3) | 3 | 3 | 12 | right-- , pointers meet |

Answer 12.""",
        chunks=[
            ("class Solution", "Method header. Start at the widest pair (both ends). `best` remembers the largest area so far."),
            ("while left < right", "A tank needs two different walls. The water level is the shorter wall, the width is `right - left`. Update `best`."),
            ("if walls[left] < walls[right]", "Drop the shorter wall: it can't be in any better pair. On a tie, dropping either one is safe."),
            ("return best", "Every pair we skipped was proven not to beat `best`."),
        ],
    ),
    "tp-trapped-rain": dict(
        restate="""Bars of different heights stand side by side. After rain, water fills the dips. How many unit squares of water are trapped?

Example in words: `[3, 0, 1, 0, 2]` traps 2 + 1 + 2 = 5 squares: the water level between the bar of 3 and the bar of 2 is 2.""",
        brute="""For each position, find the tallest bar on its left and on its right (scanning each time):

```python
class Solution:
    def trapped_rain(self, heights: List[int]) -> int:
        total = 0
        for i in range(len(heights)):
            tallest_left = max(heights[:i + 1])  # scans everything up to i
            tallest_right = max(heights[i:])     # scans everything from i on
            level = min(tallest_left, tallest_right)
            total += level - heights[i]
        return total
```

Each position scans the whole list: O(n^2). For n = 2 * 10^4 that is 4 * 10^8 steps. Too slow. (Precomputing left-max and right-max arrays makes it O(n) time but O(n) extra space.)""",
        insight="""Water at position i = min(tallest on the left, tallest on the right) - height[i].

Use the lesson's `two_pointer_template` with running maxima `left_max` and `right_max`. If `left_max < right_max`, then the left side is the limit at `left`: there is already a bar of at least `right_max` somewhere to the right, so the right side won't be the one that spills. So the water at `left` is exactly `left_max - heights[left]`. Settle it and move `left`. Otherwise settle `right` the same way.""",
        trace="""Example 1: `[3, 0, 1, 0, 2]`.

| left | right | left_max | right_max | settle | add | water |
|---|---|---|---|---|---|---|
| 0 | 4 | 3 | 2 | right (4) | 2 - 2 = 0 | 0 |
| 0 | 3 | 3 | 2 | right (3) | 2 - 0 = 2 | 2 |
| 0 | 2 | 3 | 2 | right (2) | 2 - 1 = 1 | 3 |
| 0 | 1 | 3 | 2 | right (1) | 2 - 0 = 2 | 5 |
| 0 | 0 | 3 | 3 | right (0) | 3 - 3 = 0 | 5 |

Answer 5.""",
        chunks=[
            ("class Solution", "Method header. Pointers at both ends, the tallest bar seen from each side so far, and the running total."),
            ("while left <= right", "`<=` here (not `<`): every position, including the one where the pointers meet, must be settled once. First include the current bars in the running maxima; if a bar is the new max, its water will be 0."),
            ("if left_max < right_max", "The left side is the limit, so the water level at `left` is `left_max`. Add the water and move on."),
            ("else:", "Mirror case: the right side is the limit (or they tie). Settle `right`."),
            ("return water", "Every position was settled exactly once."),
        ],
    ),
}

GUIDED = {
    "sorted-pair-target": [
        dict(kind="mcq", q="The list is sorted and `nums[left] + nums[right]` is **bigger** than the target. What can you conclude?",
             options=["`nums[left]` can't be in the answer", "`nums[right]` can't be in the answer, even its smallest partner gives too much", "Both are useless", "Nothing yet"],
             answer=1, explain="`nums[left]` is the smallest remaining value. If even that is too much with `nums[right]`, every partner is too much. Drop `right`."),
        dict(kind="mcq", q="How many pointers move in one step?",
             options=["Always both", "Exactly one, the one whose value was ruled out", "None until a match", "It alternates"],
             answer=1, explain="Only one value is proven useless per step. Moving both could skip the answer."),
        dict(kind="fill", q="Fill in the two moves.",
             code="if total < target:\n    left ___ 1\nelse:\n    right ___ 1",
             blanks=["+=", "-="], explain="Too small: grow by moving left right. Too big: shrink by moving right left."),
    ],
    "tp-zeros-to-back": [
        dict(kind="mcq", q="Which lesson template fits \"move zeros to the back, keep the others in order, in place\"?",
             options=["Pointers from both ends", "Fast and slow pointers moving the same direction", "Binary search", "A hash map"],
             answer=1, explain="`fast` reads every value, `slow` marks where the next kept value goes. Kept values are written in reading order, so their order is preserved."),
        dict(kind="mcq", q="`stock[fast]` is 0. What happens?",
             options=["Swap it to the end", "Nothing: `fast` moves on and `slow` stays", "Move `slow` forward", "Delete it"],
             answer=1, explain="`slow` waits on that zero's slot. The next non-zero value will be swapped into it."),
        dict(kind="fill", q="Fill in the swap and the update.",
             code="if stock[fast] != 0:\n    stock[slow], stock[fast] = stock[___], stock[slow]\n    slow ___ 1",
             blanks=["fast", "+="], explain="Put the non-zero value at `slow` and send the zero back, then grow the finished front part."),
    ],
    "tp-sorted-squares": [
        dict(kind="mcq", q="In a sorted list with negatives, where is the **largest** square?",
             options=["Always at the end", "Always at the start", "At one of the two ends", "In the middle"],
             answer=2, explain="The most negative value is on the left and the most positive on the right. Either can have the biggest square."),
        dict(kind="mcq", q="So which end of the answer list should you fill first?",
             options=["The front, smallest first", "The back, largest first"],
             answer=1, explain="Comparing the two ends always finds the largest remaining square, so place it at the back and work forward."),
        dict(kind="fill", q="Fill in the comparison and the loop direction.",
             code="for pos in range(n - 1, ___, -1):\n    if abs(readings[left]) ___ abs(readings[right]):",
             blanks=["-1", ">"], explain="`range(n - 1, -1, -1)` counts down to 0. The bigger absolute value has the bigger square."),
    ],
    "tp-one-delete-palindrome": [
        dict(kind="mcq", q="During the normal palindrome check you hit the first mismatch `s[left] != s[right]`. What now?",
             options=["Return False", "Delete the left one and continue", "Try deleting the left one OR the right one, and check the middle part", "Restart from the beginning"],
             answer=2, explain="Either character might be the typo. Test both options; one success is enough."),
        dict(kind="mcq", q="After deleting one character, how many more deletions are allowed in the middle check?",
             options=["Zero", "One", "Unlimited"],
             answer=0, explain="The middle part must be a strict palindrome, so `is_pal` is the plain check with no skipping."),
        dict(kind="fill", q="Fill in the two options at the first mismatch.",
             code="return is_pal(left ___ 1, right) or is_pal(left, right ___ 1)",
             blanks=["+", "-"], explain="Skip the left character, or skip the right character."),
    ],
    "tp-zero-sum-triples": [
        dict(kind="mcq", q="If you fix the first number `a`, what problem is left?",
             options=["Find one number equal to -a", "Find two numbers that sum to -a", "Sort the rest", "Count zeros"],
             answer=1, explain="a + b + c = 0 means b + c = -a. On a sorted list that's the two pointer pair sum."),
        dict(kind="mcq", q="Why sort the list first?",
             options=["The output must be sorted", "The pair search needs sorted order, and equal values end up adjacent so repeats are easy to skip", "Sorting is O(n)", "It isn't needed"],
             answer=1, explain="Both reasons matter. Sorting costs O(n log n), small next to the O(n^2) search."),
        dict(kind="mcq", q="`nums[i] == nums[i - 1]`. What should you do with this `i`?",
             options=["Process it normally", "Skip it, it would find the same groups again", "Stop the loop"],
             answer=1, explain="The same first value with the same remaining numbers produces the same groups."),
        dict(kind="fill", q="Fill in the duplicate skip after a match.",
             code="while left < right and nums[left] == nums[left ___ 1]:\n    left += 1",
             blanks=["-"], explain="Compare with the value we just used (one step back) and move past copies of it."),
    ],
    "tp-three-color-sort": [
        dict(kind="mcq", q="You swap a 2 from `mid` to `high`. Should `mid` move forward?",
             options=["Yes", "No, the value that came from `high` hasn't been checked yet"],
             answer=1, explain="That incoming value could be a 0, 1 or 2. Look at it on the next step."),
        dict(kind="mcq", q="You swap a 0 from `mid` to `low`. Should `mid` move forward?",
             options=["Yes, the value coming from `low` was already checked (it's a 1, or the same item)", "No"],
             answer=0, explain="Everything between `low` and `mid` is a known 1, so it's safe to move both."),
        dict(kind="fill", q="Fill in the loop condition and the 2 case.",
             code="while mid ___ high:\n    ...\n    elif flags[mid] == 2:\n        flags[mid], flags[high] = flags[high], flags[mid]\n        high ___ 1",
             blanks=["<=", "-="], explain="Keep going while unknown items remain (including `high` itself), and shrink the back region after placing a 2."),
    ],
    "tp-widest-container": [
        dict(kind="mcq", q="Water level between two walls is set by...",
             options=["The taller wall", "The shorter wall", "Their average", "The widest gap"],
             answer=1, explain="Water spills over the shorter wall."),
        dict(kind="mcq", q="Left wall is 2, right wall is 8. Which pointer should move?",
             options=["Left, the shorter one", "Right, the taller one", "Both"],
             answer=0, explain="Any pair keeping the short wall is narrower and still capped at 2, so it can't win. Drop the short wall."),
        dict(kind="fill", q="Fill in the area update.",
             code="height = ___(walls[left], walls[right])\nbest = max(best, height * (right ___ left))",
             blanks=["min", "-"], explain="Shorter wall times the distance between the walls."),
    ],
    "tp-trapped-rain": [
        dict(kind="mcq", q="How much water sits above position i?",
             options=["max(left max, right max) - h[i]", "min(tallest bar on the left, tallest bar on the right) - h[i]", "h[i]", "The distance to the next bar"],
             answer=1, explain="The lower of the two surrounding peaks sets the water level."),
        dict(kind="mcq", q="`left_max = 3` and `right_max = 5`. Can you settle position `left` right now?",
             options=["No, you need the true max on its right first", "Yes: the right side has at least 5, so the limit is left_max = 3"],
             answer=1, explain="The true right max is at least 5, bigger than 3, so min(...) is 3 no matter what lies between."),
        dict(kind="fill", q="Fill in the left case.",
             code="if left_max < right_max:\n    water += ___ - heights[left]\n    left ___ 1",
             blanks=["left_max", "+="], explain="The level at `left` is `left_max`. Then settle the next position."),
    ],
}

for _p in PROBLEMS:
    _l = dict(LEARN[_p["id"]])
    _l["chunks"] = _chunks(_p["solution"], _l["chunks"])
    _p["learn"] = _l
    if _p["id"] in GUIDED:
        _p["guided"] = GUIDED[_p["id"]]
