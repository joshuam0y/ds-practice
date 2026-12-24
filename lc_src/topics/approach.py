"""Foundations: How to Solve Any Problem. A lesson only, no problems."""

LESSON = dict(
    title="How to Solve Any Problem",
    summary="A repeatable method for coding interviews: understand the problem, make examples, start from brute force, find the bottleneck, then write and test clean code while talking out loud the whole time.",
    sections=[
        dict(
            heading="Why you need a method",
            body="""Most people who freeze in an interview do not lack knowledge. They start typing before they understand the problem, get stuck halfway, and have nothing to fall back on.

A method fixes that. When you follow the same steps every time, you always know what to do next, the interviewer can follow your thinking, and you earn credit even if you do not finish the optimal solution.

The seven steps below take about 45 minutes in a real interview. Roughly:

| Step | Time |
| --- | --- |
| 1. Clarify | 2 to 4 min |
| 2. Examples | 3 to 5 min |
| 3. Brute force | 2 to 3 min |
| 4. Optimize | 5 to 10 min |
| 5. Code | 10 to 15 min |
| 6. Test | 5 min |
| 7. Talk | the whole time |""",
        ),
        dict(
            heading="Step 1: Clarify the problem",
            body="""Restate the problem in your own words, then ask questions. You are looking for anything that changes the algorithm.

Good questions to ask almost every time:

- **Input size.** "How big can the list get?" (This tells you what complexity you need. See the Big-O lesson.)
- **Value range.** "Can numbers be negative? Zero? Very large?"
- **Duplicates.** "Can values repeat? If two answers tie, which one do you want?"
- **Empty input.** "Can the list be empty? What should I return then?"
- **Sorted or not.** "Is the input sorted?" (Sorted input is a huge hint.)
- **Output format.** "Return indexes or values? Any order, or a specific one?"
- **Mutation.** "May I change the input in place?"

Example. Problem: "Find two numbers that add to a target." You ask: "Is there always exactly one answer? Can I use the same element twice? Do you want indexes or values?" Each answer changes your code.""",
        ),
        dict(
            heading="Step 2: Write your own examples",
            body="""The example in the prompt is usually the easy, happy case. Write two or three of your own, small enough to do by hand:

1. **A normal case** a bit different from the given one.
2. **Edge cases:** empty input, one element, all values the same, negatives, the answer at the very start or very end, no answer at all.
3. **A tricky case** that would break a naive idea (for example, duplicates when you planned to use a set).

Work each example by hand and write down the expected output. Doing it by hand is often where you discover the algorithm: notice what *you* did to get the answer.

```python
# Problem: length of the longest run of equal values in a list
# [1, 1, 2, 2, 2, 3]  -> 3   (normal)
# []                  -> 0   (empty)
# [7]                 -> 1   (single element)
# [4, 4, 4]           -> 3   (all the same, run touches the end)
```""",
        ),
        dict(
            heading="Step 3: State the brute force and its cost",
            body="""Say the simplest correct solution out loud, even if it is slow, and give its time and space cost.

"The brute force is to check every pair with two nested loops. That is O(n^2) time and O(1) space."

Why bother:

- It proves you understand the problem.
- It gives you something to code if you run out of time. A working brute force beats a broken clever solution.
- It is the starting point for optimizing. You improve it by finding what it wastes.

You usually do **not** code the brute force. Just state it, then ask "Should I code this or look for something faster?" Most interviewers say go faster.""",
        ),
        dict(
            heading="Step 4: Find the bottleneck and optimize",
            body="""Look at the brute force and ask: **what work is repeated or wasted?**

Common bottlenecks and fixes:

| Wasted work | Fix |
| --- | --- |
| Searching a list again and again (`x in list` inside a loop) | Put the values in a set or dict for O(1) lookups |
| Recomputing a sum over a range again and again | Prefix sums, or a sliding window |
| Checking every pair in a sorted list | Two pointers |
| Searching a sorted range one by one | Binary search |
| Solving the same subproblem many times in recursion | Memoization (dynamic programming) |
| Re-sorting to get the smallest item each time | A heap |

Also use the **best conceivable runtime** idea: you must at least read the input, so O(n) is a floor for most problems. If your brute force is O(n^2), aim for O(n log n) or O(n).

Then use the **pattern signals** (the cheat sheet below): words in the problem point to a pattern.

Before coding, say the optimized plan in two or three sentences and its complexity, and get a nod from the interviewer.""",
        ),
        dict(
            heading="Step 5: Write clean code",
            body="""Now code the plan. Habits that help:

- **Good names.** `left`, `right`, `seen`, `count`, not `a`, `b`, `x2`.
- **Small helper functions** for repeated pieces (for example `in_bounds(r, c)` in grid problems).
- **Handle edge cases at the top** when it makes the main logic simpler:

```python
class Solution:
    def longest_run(self, nums: List[int]) -> int:
        if not nums:                 # edge case first: empty list has no runs
            return 0
        best = cur = 1               # every non-empty list has a run of 1
        for i in range(1, len(nums)):
            if nums[i] == nums[i - 1]:
                cur += 1             # the run continues
            else:
                cur = 1              # a new run starts here
            best = max(best, cur)    # remember the longest run so far
        return best
```

- **Use Python's tools** (Counter, defaultdict, deque, heapq, bisect). See the Python Toolkit lesson.
- **Do not go silent.** Say what each block is for as you write it.""",
        ),
        dict(
            heading="Step 6: Test by tracing",
            body="""Do not say "I think it works." Prove it on paper.

1. **Trace a small normal example** line by line, writing the variable values as you go (exactly like the trace table in this site's visualizer).
2. **Run your edge cases** from Step 2 through the code: empty, one element, all same.
3. **Look for classic bugs:** off by one in a range, a loop that never ends, a variable that is not reset, returning inside the loop too early, integer division where you wanted a float.

If you find a bug, say so calmly and fix it. Finding your own bug is a *positive* signal to interviewers.

Finally, restate the time and space complexity of the final code.""",
        ),
        dict(
            heading="Step 7: Talk out loud the whole time",
            body="""Interviewers grade your thinking, not just the final code. Silence gives them nothing.

Useful phrases:

- "Let me restate the problem to make sure I have it right..."
- "My first idea is brute force, which is O(n^2) because..."
- "The slow part is looking up values again and again, so a hash map should help."
- "I'll handle the empty case first."
- "Let me trace this with the example to check it."
- "I'm stuck on X. One idea is Y, but that fails when Z."

If you are stuck, say what you have tried and why it fails. Interviewers often give a hint, and taking a hint well counts in your favor.""",
        ),
        dict(
            heading="Pattern recognition cheat sheet",
            body="""Read the problem and look for these signals. Each one is a strong hint about which pattern to try first.

| Signal in the problem | Pattern to try |
| --- | --- |
| "Have I seen this before?", count things, find a pair, group items | Hash map or set (Arrays & Hashing) |
| Sum or count over a range of indexes, asked many times | Prefix sums |
| Input is **sorted**, find a pair or triple, palindrome, reverse in place | Two pointers |
| Longest or shortest **contiguous** subarray or substring with a property | Sliding window |
| Matching brackets, "next greater element", undo, evaluate an expression | Stack (often a monotonic stack) |
| Sorted input and "find" in O(log n), or "minimum value that works" | Binary search (on the array or on the answer) |
| Linked list, find the middle, detect a cycle, reverse | Fast and slow pointers, pointer rewiring |
| Tree, depth, path, subtree, level by level | DFS (recursion) or BFS (queue) |
| Many words, prefixes, autocomplete | Trie |
| "k largest", "k smallest", "k closest", running median, merge k lists | Heap |
| "All combinations", "all permutations", "all subsets", place items with rules | Backtracking |
| Grid of cells, connected regions, islands, dependencies, shortest steps | Graph BFS or DFS, union find, topological sort |
| Weighted shortest path, minimum cost to connect | Dijkstra, Prim or Kruskal (Advanced Graphs) |
| "Number of ways", "minimum cost", "can you reach", choices that overlap | Dynamic programming |
| Two strings or a grid compared cell by cell | 2-D dynamic programming |
| Pick the locally best choice and never look back (with a proof) | Greedy |
| Ranges with start and end, overlaps, meeting rooms | Intervals (sort by start) |
| Rotate a matrix, digits of a number, GCD, overflow | Math and geometry |
| "Without extra space", XOR tricks, powers of two, count bits | Bit manipulation |

**Input size is a signal too.** n up to 20 suggests exponential backtracking is fine. n up to 10^5 needs O(n log n) or better. See the Big-O lesson for the full table.""",
        ),
        dict(
            heading="Recommended study roadmap",
            body="""Study the topics in this order. Each one builds on the ones before it.

| # | Topic | Why it comes here |
| --- | --- | --- |
| 1 | Foundations | Method, Big-O, Python tools and recursion are used by every later topic. |
| 2 | Arrays & Hashing | The most common interview problems; teaches you to trade space for time with dicts and sets. |
| 3 | Two Pointers | Builds on arrays; the first pattern that turns O(n^2) pair checks into O(n). |
| 4 | Sliding Window | A special case of two pointers for contiguous ranges, often paired with a hash map. |
| 5 | Stack | A simple data structure with powerful patterns (matching, monotonic stack); needs only arrays. |
| 6 | Binary Search | Uses sorted arrays and careful pointer logic from two pointers; teaches O(log n) thinking. |
| 7 | Linked List | Pointer manipulation practice; fast and slow pointers reuse the two pointer idea. |
| 8 | Trees | Recursion becomes essential; DFS and BFS here are the base for graphs. |
| 9 | Tries | A tree of characters; builds directly on tree traversal and hash maps. |
| 10 | Heap | Priority queues for "top k" and scheduling; uses trees conceptually and sorting ideas. |
| 11 | Backtracking | Recursion plus choices and undo; the recursion tree from trees and the Recursion lesson. |
| 12 | Graphs | Generalizes trees: DFS, BFS, visited sets, grids, topological sort. |
| 13 | Advanced Graphs | Dijkstra and minimum spanning trees combine graphs with heaps. |
| 14 | 1-D DP | Memoized recursion turned into a table; needs comfort with recursion and backtracking. |
| 15 | 2-D DP | Same idea with two changing inputs (two strings, a grid). |
| 16 | Greedy | Easier to trust once you know DP, since greedy is DP where one choice is always safe. |
| 17 | Intervals | Sorting plus greedy reasoning about overlaps. |
| 18 | Math & Geometry | Grab bag of matrix and number tricks; light on new patterns. |
| 19 | Bit Manipulation | Niche but quick wins: XOR, masks, counting bits. |

### Suggested 7 week schedule

Aim for about 1.5 to 2 hours a day, 5 or 6 days a week.

| Week | Topics | Goal |
| --- | --- | --- |
| 1 | Foundations, Arrays & Hashing | Method and Python tools feel automatic; all Easy hashing problems |
| 2 | Two Pointers, Sliding Window, Stack | Recognize each from the problem text |
| 3 | Binary Search, Linked List | Write binary search without off by one bugs |
| 4 | Trees, Tries | Recursive DFS and BFS by heart |
| 5 | Heap, Backtracking, Graphs | Choose BFS vs DFS, write the backtracking template |
| 6 | Advanced Graphs, 1-D DP, 2-D DP | Go from brute recursion to memo to table |
| 7 | Greedy, Intervals, Math, Bits, review | Mixed timed practice and redo missed problems |

If you have 8 weeks, spend the extra week on DP and graphs, which are the hardest for most people. If you only have 6, merge week 7 into weeks 5 and 6 and skip Math and Bits until the end.""",
        ),
        dict(
            heading="How to use this site",
            body="""For each topic, follow the same loop:

1. **Read the lesson.** Pay most attention to the signals (how to recognize the pattern) and the template.
2. **Step through the visualizer.** Click Next one step at a time and predict what changes before you click. Watch the trace table of variables.
3. **Do the guided problems.** The first two or three problems in each topic ask you questions that lead to the key idea, then have you fill in the important lines before writing the full solution.
4. **Solve the rest Easy to Hard.** Use the 7 steps above every time. Give yourself about 20 minutes for Easy and 30 for Medium before opening a hint. Open hints one at a time; they go from vague to specific.
5. **Review the solution line by line**, even when you passed. Compare it with yours: is it shorter, faster, or handling an edge case you missed? Read the walkthrough until you could explain every line to someone else.
6. **Redo missed problems** a few days later from a blank editor. Spaced repetition is how a pattern becomes automatic.

When a hidden test fails, read its note (it says what case it checks, like "empty list" or "all duplicates"). That tells you which edge case you missed.""",
        ),
    ],
    quiz=[
        dict(q="You just read a problem. What should you do first?",
             options=["Start coding the fastest solution you can think of", "Restate it and ask clarifying questions about input size, edge cases and output",
                      "Write the brute force code", "Ask for a hint"],
             answer=1, explain="Clarifying first stops you from solving the wrong problem. Input size and edge cases often decide the algorithm."),
        dict(q="The problem asks for the longest contiguous substring with no repeated letters. Which pattern should you try first?",
             options=["Binary search", "Sliding window", "Heap", "Backtracking"],
             answer=1, explain="\"Longest contiguous substring with a property\" is the classic sliding window signal."),
        dict(q="Why state the brute force even when you know it is too slow?",
             options=["Interviewers require you to code it", "It shows you understand the problem and gives a baseline to optimize from",
                      "It is always the final answer", "It avoids having to analyze complexity"],
             answer=1, explain="The brute force proves understanding, is a fallback if time runs out, and you optimize by finding its wasted work."),
        dict(q="Your brute force has `if x in some_list` inside a loop over n items. What is the usual fix?",
             options=["Sort the list every iteration", "Use a set or dict so each lookup is O(1)", "Use recursion", "Use a while loop instead of for"],
             answer=1, explain="`x in list` is O(n), making the whole thing O(n^2). A set lookup is O(1) on average, so the total becomes O(n)."),
    ],
)

PROBLEMS = []
