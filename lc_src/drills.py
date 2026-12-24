# "Your turn" drills for the coding pattern lessons: short problems to do in your head or on paper
# right after the worked example, before the practice problems. Writes lc/data/drills.js.
# Run: python3 lc_src/drills.py
import json, os

Y = lambda q, a: dict(q=q, a=a)
DRILLS = {
 'arrays_hashing': [
  Y("**Spot the pattern.** You get a list of transaction ids and must say whether any id appears twice. What do you keep while you scan, and what is the time complexity?",
    "A **set of ids seen so far**. For each id: if it's already in the set, return True; otherwise add it. One pass: **O(n) time, O(n) space**. The brute force (compare every pair) is O(n^2)."),
  Y("**Trace it.** `nums = [3, 1, 4, 1]`, target 5. You scan left to right with a dict `seen = {value: index}` and check `target - x in seen` before adding x. At which index do you find a pair, and which pair?",
    "i=0, x=3: need 2, not seen; seen={3:0}. i=1, x=1: need 4, not seen; seen={3:0, 1:1}. i=2, x=4: need **1, seen at index 1**. Answer **(1, 2)**. Checking before adding is what stops x from pairing with itself."),
  Y("**Pick the key.** Group words so anagrams land together: `['tea', 'eat', 'bat', 'tab', 'ate']`. What dict key do you use, and what are the groups?",
    "Key = **`''.join(sorted(word))`** (or a 26-count tuple). 'tea', 'eat', 'ate' -> 'aet'; 'bat', 'tab' -> 'abt'. Groups: **[tea, eat, ate], [bat, tab]**. Sorting each word costs O(k log k), so total O(n k log k)."),
  Y("**Count, then use the counts.** Find the 2 most frequent values in `[5, 5, 2, 9, 9, 9, 2, 5, 5]`. Which tool counts in one line, and what are the top 2?",
    "`collections.Counter(nums)` gives {5: 4, 9: 3, 2: 2}. Top 2: **5 and 9** (`Counter.most_common(2)`). For an O(n) answer instead of sorting, use **bucket sort by frequency**: index i holds the values that appear i times."),
  Y("**Find the bug.** \n```python\ndef has_dup(nums):\n    seen = []\n    for x in nums:\n        if x in seen:\n            return True\n        seen.append(x)\n    return False\n```\nIt's correct. Why would an interviewer still push back?",
    "`seen` is a **list**, so `x in seen` scans it: **O(n^2)** overall. Change it to `seen = set()` and `seen.add(x)` for O(n). Same logic, the right data structure."),
  Y("**Prefix idea.** Return a list where position i is the product of every element except nums[i], without using division. For `[1, 2, 3, 4]`, what are the left products, the right products, and the answer?",
    "Left (product of everything before i): **[1, 1, 2, 6]**. Right (everything after i): **[24, 12, 4, 1]**. Multiply them: **[24, 12, 8, 6]**. Two passes, O(n), no division."),
 ],
 'two_pointers': [
  Y("**Spot the pattern.** The input is sorted and you need two numbers that add up to a target. Why is two pointers better than a dict here?",
    "Sorted input lets you **move one end based on the sum**: too small, move left up; too big, move right down. **O(n) time and O(1) space**, no dict needed."),
  Y("**Trace it.** Sorted `[1, 3, 4, 6, 9]`, target 10. Start L=0, R=4. Write each step.",
    "1+9 = 10. Found on the first step: **(0, 4)**. Try target 7: 1+9=10 too big, R=3; 1+6=7, **found (0, 3)**."),
  Y("**Palindrome check.** Is 'Race car!' a palindrome if you ignore case and anything that isn't a letter? How do the pointers handle the space and '!'?",
    "**Yes.** Each pointer skips non-letters with a `while not s[i].isalnum()` loop, then compares lowercased letters: r-r, a-a, c-c, e is the middle. O(n) time, O(1) space, no cleaned copy needed."),
  Y("**Why do we move the shorter side?** Two vertical lines with heights h[L] and h[R] hold water up to `min(h[L], h[R]) * (R - L)`. Why move the pointer at the shorter line inward?",
    "The width only shrinks as you move in, so the area can only grow if the **limiting height** grows. Moving the taller line can never raise `min(...)` above the short line. Moving the short one is the only move that can help."),
  Y("**Three numbers summing to 0.** You sort, fix nums[i], and run two pointers on the rest. How do you avoid duplicate triples in `[-1, -1, 0, 1, 2]`?",
    "**Skip repeated values**: skip i if `nums[i] == nums[i-1]`, and after finding a triple, move L past equal values. Here you'd report [-1, 0, 1] once and [-1, -1, 2] once. Total O(n^2)."),
 ],
 'sliding_window': [
  Y("**Spot the pattern.** \"Longest substring with no repeated characters.\" What is the window, and when does it shrink?",
    "The window is `s[left:right+1]`, kept **valid** (no repeats). Grow right each step; while the new character is already inside, **move left forward** (removing chars from a set). Track the best length. O(n)."),
  Y("**Trace it.** s = 'abcabb'. Using the rule above, what is the window after each right step, and the best length?",
    "a, ab, abc (3), then 'a' repeats: drop a -> bca (3), 'b' repeats: drop b -> cab (3), 'b' repeats: drop c, a, b -> b. Best **3**."),
  Y("**Fixed-size window.** Max sum of any 3 consecutive values in `[2, 1, 5, 1, 3, 2]`. How do you slide without re-adding everything?",
    "First window 2+1+5 = 8. Slide: add the new value, subtract the one leaving: 8+1-2 = 7, 7+3-1 = 9, 9+2-5 = 6. Best **9**. O(n) instead of O(n k)."),
  Y("**Best time to buy and sell** (one buy, one later sell). Prices `[7, 2, 5, 1, 4]`. What do you track in one pass, and what's the max profit?",
    "Track the **lowest price so far** and the best `price - lowest`. lowest 7, 2 (profit 0), 5 -> 3, 1 (lowest), 4 -> 3. Max profit **3**."),
  Y("**When does sliding window NOT work?** \"Shortest subarray with sum >= k\" when the array can contain negative numbers. Why does it break?",
    "Sliding window assumes **growing the window never decreases the sum** (so shrinking is safe). Negatives break that. Use **prefix sums with a monotonic deque** instead."),
 ],
 'stack': [
  Y("**Spot the pattern.** Check whether brackets like `{[()]}` are balanced. Why a stack?",
    "The **most recent unmatched opener must close first**: last in, first out. Push openers; on a closer, the top must be its match, so pop it. Balanced if the stack is empty at the end."),
  Y("**Trace it.** `'([)]'`. Show the stack at each character. Balanced?",
    "( -> ['(']. [ -> ['(', '[']. ) -> top is '[', not '(': **not balanced**. Order matters, not just counts."),
  Y("**Monotonic stack.** For each value in `[2, 1, 2, 4, 3]`, find the next value to its right that is bigger (or -1). What do you keep on the stack, and what's the answer?",
    "Keep the **indices still waiting for a bigger value**, values decreasing from bottom to top. Each new value pops every smaller waiting value and becomes its answer. Answer: **[4, 2, 4, -1, -1]**. Each index is pushed and popped once: O(n), same idea as the worked example."),
  Y("**Evaluate postfix.** `['2', '3', '+', '4', '*']`. What's on the stack after each token, and the result?",
    "[2], [2, 3], + -> [5], [5, 4], * -> **[20]**. For `-` and `/`, the order is `second_popped op first_popped`. In Python use `int(a / b)` to truncate toward zero."),
  Y("**Min stack.** push, pop and get_min must all be O(1). What extra thing do you store?",
    "Store each element **together with the minimum at that point**, e.g. `(value, min_so_far)`. get_min reads the top's second field; popping restores the old min automatically."),
 ],
 'binary_search': [
  Y("**Spot the pattern.** When can you binary search something that isn't a sorted list?",
    "When there's a **yes/no condition that flips once** (all False then all True) over a range: \"can we finish with speed k?\" Search the **answer space** for the first True. O(log range) checks."),
  Y("**Trace it.** Find 7 in `[1, 3, 5, 7, 9, 11]` with lo=0, hi=5, mid=(lo+hi)//2. List every mid.",
    "mid=2 (5 < 7): lo=3. mid=4 (9 > 7): hi=3. mid=3 (7): **found at index 3**. Three looks instead of four."),
  Y("**Off by one.** Your loop is `while lo < hi` with `lo = mid` when the condition is true. What goes wrong when hi = lo + 1?",
    "mid = lo, so `lo = mid` doesn't move: an **infinite loop**. Either use `lo = mid + 1` (searching for the first True with `hi = mid`), or round mid up. Pick one template and always use it."),
  Y("**Answer space.** Ship packages `[3, 2, 2, 4, 1, 4]` in order within 3 days; each day's load can't exceed the capacity. What range do you search, and what's the smallest capacity?",
    "Capacity is between **max = 4** (must fit the biggest package) and **sum = 16** (one day). Capacity 6: [3, 2], [2, 4], [1, 4] is 3 days, works. Capacity 5: [3, 2], [2], [4, 1], [4] is 4 days, too many. Answer **6**. Each check is a greedy O(n) pass."),
  Y("**Rotated sorted array.** `[4, 5, 6, 7, 0, 1, 2]`. At any mid, how do you know which half is sorted?",
    "Compare with the ends: if `nums[lo] <= nums[mid]`, the **left half is sorted**; otherwise the right half is. Check if the target falls inside the sorted half's range; search there, else the other half."),
 ],
}
txt = json.dumps(DRILLS, ensure_ascii=False)
assert '\u2014' not in txt, 'em dash found'
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lc', 'data', 'drills.js')
open(p, 'w').write('window.LC_DRILLS = ' + txt + '\n')
print('wrote', os.path.normpath(p), sum(map(len, DRILLS.values())), 'drills')
