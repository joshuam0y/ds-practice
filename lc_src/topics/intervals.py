import heapq

from lc_helpers import frame, array, text, ints

# ---------- Visualizer traces ----------

MERGE_CODE = """def merge(intervals):
    intervals.sort(key=lambda iv: iv[0])     # 1. sort by start
    merged = [intervals[0][:]]
    for start, end in intervals[1:]:
        last = merged[-1]                     # 2. compare with the last merged
        if start <= last[1]:                  # overlap (touching counts)
            last[1] = max(last[1], end)       # 3. stretch the last one
        else:
            merged.append([start, end])       # gap: start a new interval
    return merged"""


def _ivs(lst):
    return [f"[{a},{b}]" for a, b in lst]


def trace_merge():
    raw = [[8, 10], [1, 3], [15, 18], [2, 6], [9, 12], [6, 7]]
    frames = [frame("Unsorted meetings. Overlaps are hard to spot when neighbors in the list are far apart in time.",
                    array(_ivs(raw), "intervals"), line=1, vars={"start": "-", "end": "-", "last": "-", "merged": "-"})]
    ivs = sorted(raw, key=lambda iv: iv[0])
    frames.append(frame("Sort by start. Now anything that overlaps the current interval must come right after it.",
                        array(_ivs(ivs), "intervals (sorted by start)"), line=2, vars={"start": "-", "end": "-", "last": "-", "merged": "-"}))
    merged = [ivs[0][:]]
    frames.append(frame(f"Seed merged with the first interval {ivs[0]}.",
                        array(_ivs(ivs), "intervals (sorted by start)", {"cur": 0}, highlight=[0]), array(_ivs(merged), "merged", highlight=[0]),
                        line=3, vars={"start": ivs[0][0], "end": ivs[0][1], "last": str(merged[-1]), "merged": str(merged)}))
    for i in range(1, len(ivs)):
        start, end = ivs[i]
        last = merged[-1]
        if start <= last[1]:
            old = last[:]
            last[1] = max(last[1], end)
            note = (f"{ivs[i]} starts at {start} <= {old[1]} (end of last {old}). Overlap: stretch the end to max({old[1]}, {end}) = {last[1]}.")
            line = 7
        else:
            merged.append([start, end])
            note = f"{ivs[i]} starts at {start} > {last[1]}. There is a gap, so it starts a new merged interval."
            line = 9
        frames.append(frame(note, array(_ivs(ivs), "intervals (sorted by start)", {"cur": i}, highlight=[i], done=list(range(i))),
                            array(_ivs(merged), "merged", highlight=[len(merged) - 1]), line=line,
                            vars={"start": start, "end": end, "last": str(merged[-1]), "merged": str(merged)}))
    frames.append(frame(f"Done: {merged}.", array(_ivs(ivs), "intervals (sorted by start)", done=list(range(len(ivs)))),
                        array(_ivs(merged), "merged"), text(merged, "return"), line=10,
                        vars={"start": "-", "end": "-", "last": str(merged[-1]), "merged": str(merged)}))
    return frames


ROOMS_CODE = """def rooms(meetings):
    meetings.sort()                           # by start time
    ends = []                                 # min-heap of end times of busy rooms
    for start, end in meetings:
        if ends and ends[0] <= start:         # earliest room is free again
            heapq.heappop(ends)               # reuse it
        heapq.heappush(ends, end)             # this meeting occupies a room
    return len(ends)                          # rooms ever opened"""


def trace_rooms():
    ms = sorted([[0, 30], [5, 10], [15, 20], [10, 15], [25, 35]])
    ends, best = [], 0
    frames = [frame("Meetings sorted by start. The heap holds the end time of every room in use; its top is the room that frees up first.",
                    array(_ivs(ms), "meetings (sorted)"), array(ends, "ends heap"), line=2, vars={"start": "-", "end": "-", "rooms": 0})]
    for i, (s, e) in enumerate(ms):
        if ends and ends[0] <= s:
            freed = heapq.heappop(ends)
            frames.append(frame(f"Meeting [{s},{e}] starts at {s}. The earliest room ends at {freed} <= {s}, so reuse it.",
                                array(_ivs(ms), "meetings (sorted)", {"cur": i}, highlight=[i], done=list(range(i))),
                                array(ends, "ends heap", highlight=[0] if ends else []), line=6, vars={"start": s, "end": e, "rooms": len(ends)}))
        else:
            frames.append(frame(f"Meeting [{s},{e}] starts at {s}." + (f" The earliest room is busy until {ends[0]}, so we need another room." if ends else " No rooms yet."),
                                array(_ivs(ms), "meetings (sorted)", {"cur": i}, highlight=[i], done=list(range(i))),
                                array(ends, "ends heap", highlight=[0] if ends else []), line=5, vars={"start": s, "end": e, "rooms": len(ends)}))
        heapq.heappush(ends, e)
        best = max(best, len(ends))
        frames.append(frame(f"Push end time {e}. Rooms in use: {len(ends)}.",
                            array(_ivs(ms), "meetings (sorted)", {"cur": i}, highlight=[i], done=list(range(i))),
                            array(ends, "ends heap", highlight=[0]), line=7, vars={"start": s, "end": e, "rooms": len(ends)}))
    frames.append(frame(f"The heap never shrinks below the peak, so its size {len(ends)} is the number of rooms needed.",
                        array(_ivs(ms), "meetings (sorted)", done=list(range(len(ms)))), array(ends, "ends heap"),
                        text(len(ends), "return"), line=8, vars={"start": "-", "end": "-", "rooms": len(ends)}))
    return frames


LESSON = dict(
    title="Intervals",
    summary="Problems about ranges like [start, end]: meetings, bookings, time slots. Sort them, then sweep left to right comparing each one with the last one you kept.",
    signals=[
        "The input is a list of pairs `[start, end]`: meetings, reservations, shifts, ranges.",
        "Words like **overlap**, **merge**, **conflict**, **free time**, **rooms needed**, **cover**.",
        "You need the fewest removals, arrows, or rooms so that ranges don't clash.",
        "A brute force would compare every pair of intervals, O(n^2).",
    ],
    idea="""Almost every interval problem starts the same way: **sort by start** (sometimes by end). After sorting, an interval can only overlap the ones right before it, so one left-to-right pass is enough.

### When do two intervals overlap?

For `a = [a_start, a_end]` and `b = [b_start, b_end]` with `a_start <= b_start` (true after sorting):

- They overlap when `b_start <= a_end` if ends are **inclusive** (they both contain the end point, so `[1, 3]` and `[3, 5]` share the point 3).
- They overlap when `b_start < a_end` if ends are **exclusive** (a meeting from 1 to 3 is over at time 3, so another meeting can start at 3).

Read the statement to decide which one. Getting `<` vs `<=` wrong is the most common interval bug.

The general test, without sorting, is `max(a_start, b_start) <= min(a_end, b_end)` (inclusive).

### The sweep

1. Sort.
2. Keep the **last** interval you kept (or merged).
3. For each next interval: if it overlaps the last one, combine or count a conflict; otherwise it starts a new group.

Some problems sort by **end** instead: when you want to keep as many non-overlapping intervals as possible, always keep the one that ends first, since it leaves the most room for the rest. For "how many at once" (rooms), use a min-heap of end times.""",
    template="""def sweep(intervals):
    intervals.sort(key=lambda iv: iv[0])   # sort by start time
    merged = [intervals[0][:]]             # copy the first one as the current group
    for start, end in intervals[1:]:       # every later interval, in start order
        last = merged[-1]                  # the group we are building
        if start <= last[1]:               # overlaps (use < if touching is NOT overlap)
            last[1] = max(last[1], end)    # extend; max because it may be fully inside
        else:
            merged.append([start, end])    # gap: begin a new group
    return merged""",
    example=dict(
        title="Merge overlapping meetings",
        problem="Merge `[[8, 10], [1, 3], [15, 18], [2, 6], [9, 12], [6, 7]]` where touching intervals count as overlapping.",
        walkthrough="""1. Sort by start: `[1,3], [2,6], [6,7], [8,10], [9,12], [15,18]`.
2. merged = `[[1,3]]`.
3. `[2,6]`: 2 <= 3, overlap. End becomes max(3, 6) = 6: `[[1,6]]`.
4. `[6,7]`: 6 <= 6, touching counts. End becomes 7: `[[1,7]]`.
5. `[8,10]`: 8 > 7, gap. New group: `[[1,7], [8,10]]`.
6. `[9,12]`: 9 <= 10, overlap. End becomes 12: `[[1,7], [8,12]]`.
7. `[15,18]`: 15 > 12, gap: `[[1,7], [8,12], [15,18]]`.

Without sorting, `[8,10]` and `[9,12]` would never be compared with each other in a single pass.""",
        visual=0,
    ),
    visuals=[
        dict(title="Merge intervals after sorting", code=MERGE_CODE, trace=trace_merge),
        dict(title="Meeting rooms with a heap of end times", code=ROOMS_CODE, trace=trace_rooms),
    ],
    complexity="""- Sorting costs **O(n log n)** and dominates. The sweep itself is **O(n)**.
- Space: **O(n)** for the output (Python's sort also uses up to O(n) extra memory).
- With a heap of end times (meeting rooms), each interval is pushed and popped once: O(n log n).""",
    interview="""1. "I'll sort by start time so that overlapping intervals end up next to each other."
2. "Then I sweep once, comparing each interval with the last merged one. They overlap if the new start is <= the last end." Say whether touching counts.
3. "Sorting is O(n log n), the sweep is O(n), so O(n log n) total."

Ask the interviewer: "Does [1, 3] overlap [3, 5]?" It shows you know the edge case.""",
    mistakes=[
        "Forgetting to sort first.",
        "Using `<` when touching intervals should overlap, or `<=` when they shouldn't.",
        "Setting `last[1] = end` instead of `max(last[1], end)`. An interval fully inside the last one would shrink it.",
        "Comparing with the previous interval in the input instead of the last **merged** one.",
        "Sorting by start in a problem that needs sorting by end (fewest removals, arrows).",
        "Changing the caller's interval lists in place when you then return them; copy with `iv[:]` if that matters.",
    ],
    quiz=[
        dict(q="Meetings `[1, 4]` and `[4, 6]`: a meeting that ends at 4 is over when the other starts. Do they conflict?",
             options=["Yes, they share the time 4", "No, ends are exclusive here, so use start < last_end for a conflict", "Only if they are in the same room", "Can't tell without sorting"],
             answer=1, explain="With exclusive ends, [1, 4) and [4, 6) don't overlap. The check is start < previous end."),
        dict(q="Why do we update with `max(last[1], end)` instead of `end`?",
             options=["To keep the list sorted", "The new interval might end before the last one does, like [1, 10] then [2, 5]", "Python needs it", "To handle negative numbers"],
             answer=1, explain="[2, 5] is inside [1, 10]. Setting the end to 5 would wrongly shrink the merged interval."),
        dict(q="To keep the **most** non-overlapping intervals, which one do you greedily keep first?",
             options=["The one that starts first", "The longest one", "The one that ends first", "The shortest one"],
             answer=2, explain="Ending first leaves the most room for everything after it. That is why those problems sort by end."),
        dict(q="What is the time complexity of merging n intervals?",
             options=["O(n)", "O(n log n)", "O(n^2)", "O(log n)"], answer=1, explain="The sort is O(n log n); the sweep is O(n)."),
    ],
    order=["iv-meeting-conflicts", "iv-summary-ranges", "iv-merge-overlaps", "iv-insert-slot", "iv-fewest-removals",
           "iv-arrows", "iv-rooms-needed", "iv-smallest-covering"],
)


# ---------- Generators ----------

def _rand_ivs(r, n, lo=0, hi=30, maxlen=8, min_len=0):
    out = []
    for _ in range(n):
        s = r.randint(lo, hi)
        out.append([s, s + r.randint(min_len, maxlen)])
    return out


def _gen_insert(r):
    # sorted, non-overlapping (and non-touching) intervals
    ivs, cur = [], r.randint(0, 5)
    for _ in range(r.randint(0, 7)):
        s = cur + r.randint(1, 4)
        e = s + r.randint(0, 4)
        ivs.append([s, e])
        cur = e
    s = r.randint(0, cur + 5)
    return [ivs, [s, s + r.randint(0, 10)]]


def _gen_ranges(r):
    return [sorted(r.sample(range(-20, 21), r.randint(0, 15)))]


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="iv-meeting-conflicts",
        title="Can One Person Attend Every Meeting?",
        difficulty="Easy",
        tags=["Intervals", "Sorting"],
        statement="""`meetings[i] = [start, end]` is a meeting that runs from time `start` until time `end`. A meeting that ends at time 5 is over at 5, so another meeting may start at exactly 5.

Return `True` if one person could attend every meeting (no two overlap), otherwise `False`.""",
        fn="can_attend_all",
        params=[("meetings", "List[List[int]]")],
        ret="bool",
        examples=[
            dict(args=[[[9, 10], [1, 4], [4, 7]]], explain="Sorted: [1,4], [4,7], [9,10]. [1,4] ends exactly when [4,7] starts, which is fine."),
            dict(args=[[[2, 6], [8, 9], [5, 8]]], explain="[2,6] and [5,8] both run during time 5 to 6."),
        ],
        constraints=["0 <= len(meetings) <= 10^4", "0 <= start < end <= 10^6"],
        hints=[
            "Comparing every pair is O(n^2). What order would make conflicts easy to spot?",
            "After sorting by start, which meeting could the current one possibly clash with?",
            "Sort by start, then check each meeting's start against the previous meeting's end. Touching (start == previous end) is allowed.",
        ],
        solution="""class Solution:
    def can_attend_all(self, meetings: List[List[int]]) -> bool:
        meetings = sorted(meetings)
        for i in range(1, len(meetings)):
            if meetings[i][0] < meetings[i - 1][1]:
                return False
        return True
""",
        walkthrough=[
            ["meetings = sorted(meetings)", "Lists compare item by item, so this sorts by start (then by end). `sorted` returns a new list and leaves the input alone."],
            ["for i in range(1, len(meetings)):", "Compare each meeting with the one just before it. With 0 or 1 meetings the loop doesn't run."],
            ["if meetings[i][0] < meetings[i - 1][1]: return False", "This meeting starts before the previous one ends: a clash. Strict `<` because ends are exclusive here (start == previous end is fine)."],
            ["return True", "No neighbor clashed. Since the list is sorted, no other pair can clash either."],
        ],
        approach="Sort by start and check that every meeting starts no earlier than the previous one ends.",
        complexity=["O(n log n)", "O(n)"],
        tests=[
            dict(args=[[]], note="no meetings"),
            dict(args=[[[1, 2]]], note="single meeting"),
            dict(args=[[[1, 5], [5, 10]]], note="touching meetings are fine"),
            dict(args=[[[1, 5], [4, 10]]], note="overlap by one unit"),
            dict(args=[[[1, 10], [2, 3]]], note="one meeting inside another"),
            dict(args=[[[5, 6], [1, 2], [3, 4]]], note="unsorted, no conflict"),
            dict(args=[[[1, 3], [1, 3]]], note="identical meetings"),
            dict(args=[[[0, 1000000], [999999, 1000000]]], note="boundary values"),
        ],
        gen=lambda r: [_rand_ivs(r, r.randint(0, 6), 0, 40, 6, 1)],
        brute="""class Solution:
    def can_attend_all(self, meetings):
        for i in range(len(meetings)):
            for j in range(i + 1, len(meetings)):
                a, b = meetings[i], meetings[j]
                if max(a[0], b[0]) < min(a[1], b[1]):
                    return False
        return True
""",
        guided=[
            dict(kind="mcq", q="After sorting by start time, which earlier meeting can meeting i possibly clash with in this check?",
                 options=["Any earlier meeting, so check them all", "Only meeting i - 1 matters", "Only meeting 0", "None, sorting removes clashes"],
                 answer=1, explain="If no clash has been found so far, the earlier meetings don't overlap each other, so meeting i - 1 ends latest among them. If meeting i starts after it ends, it starts after all of them end."),
            dict(kind="mcq", q="Meeting [1, 5] and meeting [5, 8]. In this problem, do they clash?",
                 options=["Yes, both include time 5", "No, the first is over at 5", "Only if they are the same length", "Depends on sorting"],
                 answer=1, explain="The statement says a meeting ending at 5 is over at 5. So the clash test is strict: start < previous end."),
            dict(kind="fill", q="Fill in the clash test.",
                 code="meetings = sorted(meetings)\nfor i in range(1, len(meetings)):\n    if meetings[i][___] ___ meetings[i - 1][1]:\n        return False\nreturn True",
                 blanks=["0", "<"],
                 explain="Compare this meeting's start (index 0) with the previous end, using a strict < because touching is allowed."),
        ],
        mistake_hints={"wrong": "Did you sort first? And touching meetings ([1, 5], [5, 8]) are allowed, so use < not <=.",
                       "IndexError": "Start the loop at 1 so meetings[i - 1] exists, and handle the empty list."},
    ),
    dict(
        id="iv-summary-ranges",
        title="Compress Badge Numbers Into Ranges",
        difficulty="Easy",
        tags=["Intervals", "Array"],
        statement="""A security desk logs badge numbers in `badges`, sorted in increasing order with no repeats. Compress them into the fewest runs of consecutive numbers and describe each run as a string:

- `"a->b"` for a run from `a` to `b` when `a != b`
- `"a"` for a run of a single number

Return the run strings in increasing order.""",
        fn="badge_ranges",
        params=[("badges", "List[int]")],
        ret="List[str]",
        examples=[
            dict(args=[[0, 1, 2, 4, 5, 7]], explain="Runs: 0 to 2, 4 to 5, and 7 alone."),
            dict(args=[[-3, -1, 0, 1, 9]], explain="-3 alone, -1 to 1, 9 alone."),
            dict(args=[[]], explain="No badges, no runs."),
        ],
        constraints=["0 <= len(badges) <= 20", "-2^31 <= badges[i] < 2^31", "`badges` is strictly increasing."],
        hints=[
            "A run ends exactly where the next number is not previous + 1.",
            "Keep the start of the current run. Walk forward while numbers are consecutive.",
            "When the run ends, output start alone or `f\"{start}->{end}\"`, then start a new run.",
        ],
        solution="""class Solution:
    def badge_ranges(self, badges: List[int]) -> List[str]:
        result = []
        i = 0
        while i < len(badges):
            start = badges[i]
            while i + 1 < len(badges) and badges[i + 1] == badges[i] + 1:
                i += 1
            end = badges[i]
            result.append(str(start) if start == end else f"{start}->{end}")
            i += 1
        return result
""",
        walkthrough=[
            ["result = []", "The run strings."],
            ["i = 0; while i < len(badges):", "A while loop because the inner loop moves i forward by more than one at a time."],
            ["start = badges[i]", "A new run begins here."],
            ["while i + 1 < len(badges) and badges[i + 1] == badges[i] + 1: i += 1", "Extend the run while the next number is exactly one more. The bounds check comes first so badges[i + 1] never goes past the end."],
            ["end = badges[i]", "i now sits on the last number of the run."],
            ["result.append(str(start) if start == end else f\"{start}->{end}\")", "Format a single number or a range. An f-string puts the values into the text."],
            ["i += 1", "Move to the first number after the run."],
        ],
        approach="Walk the sorted list, extending a run while each number is the previous plus one, and emit the run when the chain breaks.",
        complexity=["O(n)", "O(1) besides the output"],
        tests=[
            dict(args=[[5]], note="single number"),
            dict(args=[[1, 2]], note="one run of two"),
            dict(args=[[1, 3]], note="two single numbers"),
            dict(args=[[1, 2, 3, 4, 5]], note="all one run"),
            dict(args=[[2, 4, 6, 8]], note="no two consecutive"),
            dict(args=[[-2, -1, 0]], note="run through zero with negatives"),
            dict(args=[[-2147483648, 2147483647]], note="extreme values"),
            dict(args=[[0, 2, 3, 4, 6, 8, 9]], note="runs and singles mixed"),
        ],
        gen=_gen_ranges,
        brute="""class Solution:
    def badge_ranges(self, badges):
        runs = []
        for x in badges:
            if runs and runs[-1][1] + 1 == x:
                runs[-1][1] = x
            else:
                runs.append([x, x])
        return [str(a) if a == b else str(a) + "->" + str(b) for a, b in runs]
""",
        guided=[
            dict(kind="mcq", q="Badges `[4, 5, 6, 9]`. How do you know the run starting at 4 has ended?",
                 options=["When you reach the end of the list only", "When the next number is not the current number + 1", "When the next number is odd", "After 3 numbers"],
                 answer=1, explain="9 is not 6 + 1, so the run 4 to 6 ends at 6. Also stop at the end of the list."),
            dict(kind="fill", q="Fill in the inner loop condition and the range format.",
                 code="while i + 1 < len(badges) and badges[i + 1] == ___:\n    i += 1\nend = badges[i]\nresult.append(str(start) if start == end else f\"{start}___{end}\")",
                 blanks=["badges[i] + 1|badges[i]+1|1 + badges[i]", "->"],
                 explain="Extend while the next value is exactly one more; ranges are written with an arrow."),
        ],
        mistake_hints={"IndexError": "Check `i + 1 < len(badges)` before reading badges[i + 1].",
                       "wrong": "Single numbers are written alone (\"7\"), not \"7->7\". Don't forget the last run after the loop."},
    ),
    dict(
        id="iv-merge-overlaps",
        title="Combine Overlapping Bookings",
        difficulty="Medium",
        tags=["Intervals", "Sorting"],
        statement="""A study room's booking log has `bookings[i] = [start, end]` (inclusive). Bookings that overlap or touch (one ends exactly when the next starts) should be combined into one block.

Return the combined blocks sorted by start time.""",
        fn="combine_bookings",
        params=[("bookings", "List[List[int]]")],
        ret="List[List[int]]",
        examples=[
            dict(args=[[[8, 10], [1, 3], [15, 18], [2, 6], [9, 12], [6, 7]]], explain="Sorted and merged: [1,7], [8,12], [15,18]."),
            dict(args=[[[1, 4], [4, 5]]], explain="They touch at 4, so they combine into [1, 5]."),
            dict(args=[[[1, 10], [2, 3]]], explain="[2, 3] is inside [1, 10]."),
        ],
        constraints=["1 <= len(bookings) <= 10^4", "0 <= start <= end <= 10^4"],
        hints=[
            "Which bookings can overlap the earliest one? Make that question easy to answer.",
            "Sort by start. Then each booking either extends the last block or starts a new one.",
            "Overlap test: start <= last block's end. Extend with max, since a booking might be fully inside the block.",
        ],
        solution="""class Solution:
    def combine_bookings(self, bookings: List[List[int]]) -> List[List[int]]:
        bookings = sorted(bookings, key=lambda b: b[0])
        merged = [bookings[0][:]]
        for start, end in bookings[1:]:
            last = merged[-1]
            if start <= last[1]:
                last[1] = max(last[1], end)
            else:
                merged.append([start, end])
        return merged
""",
        walkthrough=[
            ["bookings = sorted(bookings, key=lambda b: b[0])", "Sort by start. `key=lambda b: b[0]` tells sorted to compare only the first item of each pair."],
            ["merged = [bookings[0][:]]", "Start the first block with a copy of the first booking. Copying means editing the block won't change the input."],
            ["for start, end in bookings[1:]:", "Every other booking, in start order, unpacked into two names."],
            ["last = merged[-1]", "The block we are currently growing. `[-1]` is the last item of a list."],
            ["if start <= last[1]:", "Inclusive overlap: the booking starts before or exactly when the block ends."],
            ["last[1] = max(last[1], end)", "Grow the block. `max` matters when the booking ends earlier than the block (fully inside)."],
            ["else: merged.append([start, end])", "There is a gap, so this booking begins a new block."],
            ["return merged", "Blocks are in start order because the input was sorted."],
        ],
        approach="Sort by start and sweep, extending the last merged block whenever the next booking starts at or before its end.",
        complexity=["O(n log n)", "O(n)"],
        tests=[
            dict(args=[[[1, 1]]], note="single zero-length booking"),
            dict(args=[[[1, 2], [3, 4]]], note="gap of one, not touching"),
            dict(args=[[[3, 4], [1, 2]]], note="unsorted, no merge"),
            dict(args=[[[1, 5], [1, 5], [1, 5]]], note="all identical"),
            dict(args=[[[1, 4], [2, 3], [3, 3]]], note="nested inside the first"),
            dict(args=[[[0, 0], [0, 0], [1, 1]]], note="zero-length bookings"),
            dict(args=[[[5, 6], [1, 2], [2, 5]]], note="a chain that merges everything"),
            dict(args=[[[0, 10000], [10000, 10000]]], note="boundary values touching"),
        ],
        gen=lambda r: [_rand_ivs(r, r.randint(1, 10), 0, 40, 6)],
        brute="""class Solution:
    def combine_bookings(self, bookings):
        ivs = [list(b) for b in bookings]
        changed = True
        while changed:
            changed = False
            for i in range(len(ivs)):
                for j in range(i + 1, len(ivs)):
                    a, b = ivs[i], ivs[j]
                    if max(a[0], b[0]) <= min(a[1], b[1]):
                        ivs[i] = [min(a[0], b[0]), max(a[1], b[1])]
                        ivs.pop(j)
                        changed = True
                        break
                if changed:
                    break
        return sorted(ivs)
""",
        guided=[
            dict(kind="mcq", q="After sorting by start, the current block is [1, 6]. The next booking is [6, 9]. What happens?",
                 options=["New block [6, 9]", "Block becomes [1, 9]", "Block stays [1, 6]", "Block becomes [6, 6]"],
                 answer=1, explain="6 <= 6, so they touch, which counts as overlapping here. The end becomes max(6, 9) = 9."),
            dict(kind="mcq", q="The current block is [1, 10] and the next booking is [2, 5]. What should the block be after it?",
                 options=["[1, 5]", "[1, 10]", "[2, 10]", "Two blocks"],
                 answer=1, explain="The booking is fully inside. Using max(10, 5) keeps 10; plain assignment would shrink it to 5."),
            dict(kind="fill", q="Fill in the overlap test and the update.",
                 code="for start, end in bookings[1:]:\n    last = merged[-1]\n    if start ___ last[1]:\n        last[1] = ___(last[1], end)\n    else:\n        merged.append([start, end])",
                 blanks=["<=", "max"],
                 explain="Inclusive overlap uses <=, and max keeps the farther end."),
        ],
        mistake_hints={"wrong": "Sort first, compare with merged[-1] (not the previous input booking), use <= so touching blocks merge, and extend with max.",
                       "IndexError": "Seed merged with the first booking before the loop."},
    ),
    dict(
        id="iv-insert-slot",
        title="Add a Shift to the Schedule",
        difficulty="Medium",
        tags=["Intervals", "Array"],
        statement="""`shifts` is a list of work shifts `[start, end]` (inclusive), sorted by start and with no two overlapping or touching. A new shift `extra` must be added.

Return the new schedule: still sorted by start, with any shifts that overlap or touch `extra` combined into one.""",
        fn="add_shift",
        params=[("shifts", "List[List[int]]"), ("extra", "List[int]")],
        ret="List[List[int]]",
        examples=[
            dict(args=[[[1, 2], [4, 6], [9, 11]], [5, 9]], explain="[5, 9] overlaps [4, 6] and touches [9, 11], so they become [4, 11]."),
            dict(args=[[[3, 5], [8, 10]], [0, 1]], explain="It fits before everything."),
            dict(args=[[], [2, 7]], explain="Empty schedule: just the new shift."),
        ],
        constraints=["0 <= len(shifts) <= 10^4", "0 <= start <= end <= 10^5", "`shifts` is sorted by start and has no overlaps or touches.", "len(extra) == 2"],
        hints=[
            "The schedule is already sorted. Can you avoid sorting again?",
            "Split the shifts into three groups: completely before `extra`, overlapping it, and completely after it.",
            "Before: end < extra start. After: start > extra end. Everything else overlaps: widen extra with min of starts and max of ends.",
        ],
        solution="""class Solution:
    def add_shift(self, shifts: List[List[int]], extra: List[int]) -> List[List[int]]:
        result = []
        i, n = 0, len(shifts)
        new_start, new_end = extra
        while i < n and shifts[i][1] < new_start:
            result.append(shifts[i])
            i += 1
        while i < n and shifts[i][0] <= new_end:
            new_start = min(new_start, shifts[i][0])
            new_end = max(new_end, shifts[i][1])
            i += 1
        result.append([new_start, new_end])
        result.extend(shifts[i:])
        return result
""",
        walkthrough=[
            ["result = []; i, n = 0, len(shifts)", "Build a new list while walking the old one with index i."],
            ["new_start, new_end = extra", "Unpack the new shift. These grow as we absorb overlapping shifts."],
            ["while i < n and shifts[i][1] < new_start:", "Phase 1: shifts that end strictly before the new one starts (no touch), so they come first unchanged."],
            ["while i < n and shifts[i][0] <= new_end:", "Phase 2: this shift starts at or before the new one ends, and (from phase 1) ends at or after it starts, so they overlap or touch."],
            ["new_start = min(...); new_end = max(...)", "Absorb it: the combined shift spans both."],
            ["result.append([new_start, new_end])", "Place the combined shift once."],
            ["result.extend(shifts[i:])", "Phase 3: everything left starts after the new end, so append them as they are."],
        ],
        approach="One linear pass in three phases: copy shifts entirely before the new one, absorb every shift that overlaps it into one widened interval, then copy the rest.",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[], [0, 0]], note="empty schedule"),
            dict(args=[[[1, 3]], [5, 7]], note="goes after the only shift"),
            dict(args=[[[5, 7]], [1, 3]], note="goes before the only shift"),
            dict(args=[[[1, 3]], [3, 5]], note="touches at the end"),
            dict(args=[[[1, 2], [4, 5], [7, 8]], [0, 10]], note="swallows every shift"),
            dict(args=[[[1, 5]], [2, 3]], note="new shift is inside an existing one"),
            dict(args=[[[1, 2], [6, 7]], [3, 4]], note="fits in a gap without touching"),
            dict(args=[[[0, 0], [100000, 100000]], [0, 100000]], note="boundary values"),
        ],
        gen=_gen_insert,
        brute="""class Solution:
    def add_shift(self, shifts, extra):
        ivs = sorted([list(s) for s in shifts] + [list(extra)])
        out = []
        for s, e in ivs:
            if out and s <= out[-1][1]:
                out[-1][1] = max(out[-1][1], e)
            else:
                out.append([s, e])
        return out
""",
        mistake_hints={"wrong": "Touching counts as overlap here: phase 1 uses end < new_start (strict) and phase 2 uses start <= new_end.",
                       "IndexError": "Check i < n before reading shifts[i] in each while loop."},
    ),
    dict(
        id="iv-fewest-removals",
        title="Cancel the Fewest Classes",
        difficulty="Medium",
        tags=["Intervals", "Greedy", "Sorting"],
        statement="""A student signed up for classes `classes[i] = [start, end]`. Two classes clash if they share any time; a class ending at 3 and one starting at 3 do **not** clash.

Return the minimum number of classes to drop so that no two remaining classes clash.""",
        fn="fewest_drops",
        params=[("classes", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[1, 3], [2, 4], [3, 5], [1, 5]]], explain="Keep [1,3] and [3,5]; drop [2,4] and [1,5]. Answer 2."),
            dict(args=[[[1, 2], [1, 2], [1, 2]]], explain="Keep one copy, drop the other two."),
            dict(args=[[[1, 2], [2, 3]]], explain="They only touch. Nothing to drop."),
        ],
        constraints=["1 <= len(classes) <= 10^4", "-5 * 10^4 <= start < end <= 5 * 10^4"],
        hints=[
            "Dropping the fewest is the same as keeping the most. Which class is the safest to keep first?",
            "Keep the class that **ends** earliest; it leaves the most time for the rest.",
            "Sort by end. Track the end of the last kept class. If the next class starts before it, drop it (count + 1); otherwise keep it.",
        ],
        solution="""class Solution:
    def fewest_drops(self, classes: List[List[int]]) -> int:
        classes = sorted(classes, key=lambda c: c[1])
        drops = 0
        last_end = float("-inf")
        for start, end in classes:
            if start >= last_end:
                last_end = end
            else:
                drops += 1
        return drops
""",
        walkthrough=[
            ["classes = sorted(classes, key=lambda c: c[1])", "Sort by END time. This is the classic greedy: the class that finishes first is always a safe choice to keep."],
            ["drops = 0", "How many we cancel."],
            ["last_end = float(\"-inf\")", "End time of the last class we kept. Negative infinity means nothing kept yet, so the first class always fits."],
            ["if start >= last_end: last_end = end", "No clash (touching is fine, hence >=). Keep it; it becomes the new last kept class."],
            ["else: drops += 1", "It clashes with the class we kept. Since that one ends no later (sorted by end), keeping it is at least as good, so drop this one."],
            ["return drops", "n minus the maximum number of classes we could keep."],
        ],
        approach="Greedy: sort by end, keep every class that starts at or after the last kept class ends, and count the rest as drops.",
        complexity=["O(n log n)", "O(n)"],
        tests=[
            dict(args=[[[1, 2]]], note="single class"),
            dict(args=[[[1, 10], [2, 3], [4, 5], [6, 7]]], note="one long class blocks many short ones"),
            dict(args=[[[1, 5], [1, 5]]], note="two identical classes"),
            dict(args=[[[-5, -1], [-3, 0], [0, 2]]], note="negative times"),
            dict(args=[[[1, 2], [3, 4], [5, 6]]], note="no clashes"),
            dict(args=[[[1, 100], [1, 100], [1, 100], [1, 100]]], note="all the same"),
            dict(args=[[[2, 3], [1, 2], [3, 4], [1, 3]]], note="touching chain plus one clash"),
            dict(args=[[[-50000, 50000], [0, 1]]], note="boundary values"),
        ],
        gen=lambda r: [_rand_ivs(r, r.randint(1, 10), -20, 20, 8, 1)],
        brute="""class Solution:
    def fewest_drops(self, classes):
        n = len(classes)
        best = n
        for mask in range(1 << n):
            kept = sorted(classes[i] for i in range(n) if mask >> i & 1)
            if all(kept[i][0] >= kept[i - 1][1] for i in range(1, len(kept))):
                best = min(best, n - len(kept))
        return best
""",
        mistake_hints={"wrong": "Sort by end, not start. Sorting by start would keep a long early class that blocks everything. Touching classes don't clash, so compare with >=."},
    ),
    dict(
        id="iv-arrows",
        title="Fewest Laser Shots to Pop Balloons",
        difficulty="Medium",
        tags=["Intervals", "Greedy", "Sorting"],
        statement="""Balloons are taped to a wall. Balloon `i` spans horizontally from `balloons[i][0]` to `balloons[i][1]` (inclusive). A laser fired straight up at position `x` pops every balloon with `start <= x <= end`.

Return the minimum number of laser shots needed to pop all the balloons.""",
        fn="fewest_shots",
        params=[("balloons", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[10, 16], [2, 8], [1, 6], [7, 12]]], explain="A shot at 6 pops [2,8] and [1,6]. A shot at 12 pops [10,16] and [7,12]."),
            dict(args=[[[1, 2], [3, 4], [5, 6]]], explain="No two balloons share a point, so 3 shots."),
            dict(args=[[[1, 2], [2, 3]]], explain="A shot at 2 hits both, because ends are inclusive."),
        ],
        constraints=["1 <= len(balloons) <= 10^5", "-2^31 <= start <= end < 2^31"],
        hints=[
            "Look at the balloon that ends first. A shot must hit it somewhere in its span. Where is the best place?",
            "Shoot at its end: that hits it and as many later balloons as possible.",
            "Sort by end. Shoot at the first end; skip every balloon that starts at or before that point; then shoot at the end of the next one.",
        ],
        solution="""class Solution:
    def fewest_shots(self, balloons: List[List[int]]) -> int:
        balloons = sorted(balloons, key=lambda b: b[1])
        shots = 0
        shot_at = float("-inf")
        for start, end in balloons:
            if start > shot_at:
                shots += 1
                shot_at = end
        return shots
""",
        walkthrough=[
            ["balloons = sorted(balloons, key=lambda b: b[1])", "Sort by end, the same greedy as keeping the most non-overlapping intervals."],
            ["shots = 0; shot_at = float(\"-inf\")", "No shots yet. shot_at is the position of the latest shot."],
            ["for start, end in balloons:", "Visit balloons in order of where they end."],
            ["if start > shot_at:", "The latest shot is left of this balloon, so it is still intact. (If start <= shot_at, the shot is inside it: since this balloon ends at or after shot_at, it is already popped.)"],
            ["shots += 1; shot_at = end", "Fire a new shot at this balloon's end, the rightmost point that still hits it, so it reaches as many later balloons as possible."],
            ["return shots", "Each shot was forced, so this is the minimum."],
        ],
        approach="Greedy on end points: sort by end, shoot at the end of the first unpopped balloon, and skip every balloon that starts at or before that shot.",
        complexity=["O(n log n)", "O(n)"],
        tests=[
            dict(args=[[[1, 1]]], note="single zero-width balloon"),
            dict(args=[[[1, 5], [1, 5], [1, 5]]], note="all the same"),
            dict(args=[[[1, 10], [2, 3], [4, 5]]], note="wide balloon covers two that don't touch"),
            dict(args=[[[-5, -1], [-1, 0]]], note="touching at a negative point"),
            dict(args=[[[1, 2], [4, 5], [7, 8], [10, 11]]], note="all separate"),
            dict(args=[[[3, 9], [7, 12], [3, 8], [6, 8], [9, 10], [2, 9], [0, 9], [3, 9], [0, 6], [2, 8]]], note="many overlaps"),
            dict(args=[[[-2147483648, 2147483647]]], note="extreme values"),
            dict(args=[[[-2147483648, -2147483648], [2147483647, 2147483647]]], note="two balloons at the extremes"),
        ],
        gen=lambda r: [_rand_ivs(r, r.randint(1, 12), -20, 20, 6)],
        brute="""class Solution:
    def fewest_shots(self, balloons):
        # try candidate shot points (every end) by brute search over counts
        pts = sorted({b[1] for b in balloons})
        n = len(balloons)
        for k in range(1, n + 1):
            for combo in itertools.combinations(pts, k):
                if all(any(s <= x <= e for x in combo) for s, e in balloons):
                    return k
        return n
""",
        mistake_hints={"wrong": "Ends are inclusive: [1, 2] and [2, 3] share point 2, so use start > shot_at for a new shot. Sort by end.",
                       "TypeError": "Compare with float('-inf') or use the first balloon to seed shot_at."},
    ),
    dict(
        id="iv-rooms-needed",
        title="How Many Interview Rooms?",
        difficulty="Medium",
        tags=["Intervals", "Heap", "Sorting"],
        statement="""A recruiting day has interviews `interviews[i] = [start, end]`. Each interview needs a room for its whole duration. A room freed at time `t` can be used by an interview starting at time `t`.

Return the minimum number of rooms needed so every interview gets a room.""",
        fn="rooms_needed",
        params=[("interviews", "List[List[int]]")],
        ret="int",
        examples=[
            dict(args=[[[0, 30], [5, 10], [15, 20]]], explain="[0,30] runs the whole time; [5,10] and [15,20] can share a second room."),
            dict(args=[[[7, 10], [2, 4]]], explain="They never overlap, so 1 room."),
            dict(args=[[[1, 5], [5, 9], [1, 9]]], explain="[1,5] and [5,9] share a room (back to back); [1,9] needs its own. 2 rooms."),
        ],
        constraints=["1 <= len(interviews) <= 10^4", "0 <= start < end <= 10^6"],
        hints=[
            "The answer is the largest number of interviews happening at the same moment.",
            "Process interviews by start time. When one starts, is any room free? Which room frees up first?",
            "Keep a min-heap of end times for rooms in use. If the smallest end is <= the new start, pop it (reuse the room). Always push the new end. The heap size at the end is the answer.",
        ],
        solution="""class Solution:
    def rooms_needed(self, interviews: List[List[int]]) -> int:
        interviews = sorted(interviews)
        ends = []
        for start, end in interviews:
            if ends and ends[0] <= start:
                heapq.heappop(ends)
            heapq.heappush(ends, end)
        return len(ends)
""",
        walkthrough=[
            ["interviews = sorted(interviews)", "Handle interviews in the order they start."],
            ["ends = []", "A min-heap of the end times of rooms that are in use. ends[0] is the room that frees up soonest."],
            ["if ends and ends[0] <= start: heapq.heappop(ends)", "The soonest-free room is free by now (<= because back to back is allowed). Reuse it by removing its old end time. If even that room is busy, every room is busy."],
            ["heapq.heappush(ends, end)", "This interview occupies a room (reused or new) until `end`."],
            ["return len(ends)", "We only ever pop when we reuse, so the heap grows exactly when a new room is opened. Its final size is the number of rooms opened."],
        ],
        approach="Sort by start and keep a min-heap of end times. Reuse the earliest-ending room when it is free, otherwise open a new one; the heap size is the room count.",
        complexity=["O(n log n)", "O(n)"],
        tests=[
            dict(args=[[[1, 2]]], note="single interview"),
            dict(args=[[[1, 5], [1, 5], [1, 5]]], note="all identical, 3 rooms"),
            dict(args=[[[1, 2], [2, 3], [3, 4]]], note="back to back, one room"),
            dict(args=[[[1, 10], [2, 9], [3, 8], [4, 7]]], note="fully nested"),
            dict(args=[[[5, 8], [1, 3], [2, 6], [7, 9]]], note="unsorted"),
            dict(args=[[[0, 1000000], [999999, 1000000]]], note="boundary values"),
            dict(args=[[[1, 4], [2, 3], [3, 5], [4, 6]]], note="rooms freed and reused"),
            dict(args=[[[0, 10], [10, 20], [5, 15], [15, 25]]], note="two staggered chains"),
        ],
        gen=lambda r: [_rand_ivs(r, r.randint(1, 15), 0, 30, 8, 1)],
        brute="""class Solution:
    def rooms_needed(self, interviews):
        best = 0
        for t in {s for s, _ in interviews}:
            best = max(best, sum(1 for s, e in interviews if s <= t < e))
        return best
""",
        mistake_hints={"wrong": "Back-to-back interviews can share a room: pop when ends[0] <= start (not <). Sort by start before the loop.",
                       "TLE": "Don't scan every room for each interview; the heap gives the earliest free room in O(log n)."},
    ),
    dict(
        id="iv-smallest-covering",
        title="Smallest Window Covering Each Timestamp",
        difficulty="Hard",
        tags=["Intervals", "Heap", "Sorting"],
        statement="""A server log contains time windows `windows[i] = [left, right]` (inclusive). The **size** of a window is `right - left + 1`.

For each timestamp in `queries`, find the size of the **smallest** window that contains it (`left <= q <= right`), or `-1` if no window contains it. Return the answers in the same order as `queries`.""",
        fn="smallest_covering",
        params=[("windows", "List[List[int]]"), ("queries", "List[int]")],
        ret="List[int]",
        examples=[
            dict(args=[[[1, 4], [2, 4], [3, 6], [4, 4]], [2, 3, 4, 5]], explain="2: [2,4] size 3. 3: [2,4] size 3. 4: [4,4] size 1. 5: [3,6] size 4."),
            dict(args=[[[2, 3], [5, 9]], [1, 4, 9]], explain="1 and 4 are in no window. 9 is in [5,9], size 5."),
        ],
        constraints=["1 <= len(windows), len(queries) <= 10^4", "1 <= left <= right <= 10^7", "1 <= queries[j] <= 10^7"],
        hints=[
            "Checking every window for every query is O(n * q). What if you answered the queries in sorted order instead?",
            "As the query value grows, windows become 'started' (left <= q) one by one. Some started windows have already ended.",
            "Sort windows by left and queries by value. For each query, push every window with left <= q into a min-heap of (size, right). Pop from the top while its right < q. The top is the answer.",
            "Remember the original index of each query so you can put answers back in order.",
        ],
        solution="""class Solution:
    def smallest_covering(self, windows: List[List[int]], queries: List[int]) -> List[int]:
        windows = sorted(windows)
        answer = [-1] * len(queries)
        heap = []
        i = 0
        for q, idx in sorted((q, idx) for idx, q in enumerate(queries)):
            while i < len(windows) and windows[i][0] <= q:
                left, right = windows[i]
                heapq.heappush(heap, (right - left + 1, right))
                i += 1
            while heap and heap[0][1] < q:
                heapq.heappop(heap)
            if heap:
                answer[idx] = heap[0][0]
        return answer
""",
        walkthrough=[
            ["windows = sorted(windows)", "Sort by left so windows can be added in the order they start."],
            ["answer = [-1] * len(queries)", "Default -1 for queries that no window covers."],
            ["heap = []; i = 0", "Min-heap of (size, right) for windows that have started. i points to the next window to add."],
            ["for q, idx in sorted((q, idx) for idx, q in enumerate(queries)):", "Answer queries from smallest to largest, but remember each one's original position idx. This trick is called processing queries offline."],
            ["while i < len(windows) and windows[i][0] <= q: ...push (size, right)...", "Every window that starts at or before q becomes a candidate. Since later queries are bigger, it stays started for them too, so each window is pushed once."],
            ["while heap and heap[0][1] < q: heapq.heappop(heap)", "The smallest candidate already ended before q. Later queries are even bigger, so it can never help again; throw it away. We only clean the top, which is all we need (lazy deletion)."],
            ["if heap: answer[idx] = heap[0][0]", "The top window started at or before q and ends at or after q, and it is the smallest such. Store its size at the query's original spot."],
        ],
        approach="Offline sweep: sort windows by left and queries by value. Push started windows into a min-heap keyed by size, lazily pop windows that ended before the query, and read the top.",
        complexity=["O(n log n + q log q)", "O(n + q)"],
        tests=[
            dict(args=[[[1, 1]], [1]], note="single point window, hit"),
            dict(args=[[[1, 1]], [2]], note="single point window, miss"),
            dict(args=[[[1, 10]], [5, 5, 5]], note="repeated queries"),
            dict(args=[[[5, 6]], [10, 1, 5]], note="queries unsorted, before and after"),
            dict(args=[[[1, 10], [3, 4], [3, 3]], [3, 4, 10]], note="nested windows"),
            dict(args=[[[1, 3], [1, 3]], [2]], note="identical windows"),
            dict(args=[[[2, 5], [7, 9]], [6]], note="query in a gap"),
            dict(args=[[[1, 10000000]], [1, 10000000]], note="boundary values"),
        ],
        gen=lambda r: [_rand_ivs(r, r.randint(1, 12), 1, 30, 10), ints(r, r.randint(1, 10), 1, 42)],
        brute="""class Solution:
    def smallest_covering(self, windows, queries):
        out = []
        for q in queries:
            sizes = [r - l + 1 for l, r in windows if l <= q <= r]
            out.append(min(sizes) if sizes else -1)
        return out
""",
        mistake_hints={"TLE": "Checking every window per query is O(n * q). Sort both, sweep once, and use a heap.",
                       "wrong": "Answers must be in the original query order: carry each query's index. Size is right - left + 1 (inclusive)."},
    ),
]


# ---------- Learn walkthroughs and extra guided steps (second pass) ----------

_LEARN = {
    "iv-meeting-conflicts": dict(
        restate="""You get a list of meetings, each with a start and end time. Can one person go to all of them? That is, do any two meetings overlap? A meeting ending at 5 and one starting at 5 do not overlap.

Tiny example: [1, 4] and [4, 7] are fine back to back, so True.""",
        brute="""Compare every pair of meetings:

```python
class Solution:
    def can_attend_all(self, meetings: List[List[int]]) -> bool:
        n = len(meetings)
        for i in range(n):
            for j in range(i + 1, n):
                a_start, a_end = meetings[i]
                b_start, b_end = meetings[j]
                if max(a_start, b_start) < min(a_end, b_end):  # they overlap
                    return False
        return True
```

That is **O(n^2)**: with 10^4 meetings, about 5 * 10^7 pair checks. Slow in Python, and it doesn't scale.""",
        insight="""**Sort by start time.** After sorting, if meeting i clashes with any earlier meeting, it clashes with meeting i - 1 (as long as no earlier clash was found, the previous meeting is the one that ends latest). So one pass comparing **neighbors** is enough.

This is the lesson's "sort by start, compare with the last one" sweep. Because ends are exclusive here, the clash test is `start < previous end` (strict).""",
        trace="""Example 1: `[[9, 10], [1, 4], [4, 7]]`. Sorted: `[1, 4], [4, 7], [9, 10]`.

| i | meeting | previous end | start < previous end? |
| --- | --- | --- | --- |
| 1 | [4, 7] | 4 | 4 < 4? no |
| 2 | [9, 10] | 7 | 9 < 7? no |

No clash, return **True**.""",
        chunks=[
            dict(code="""class Solution:
    def can_attend_all(self, meetings: List[List[int]]) -> bool:
        meetings = sorted(meetings)""",
                 explain="""**Sort.** Python compares lists item by item, so this sorts by start time (ties broken by end). `sorted` returns a new list and leaves the input unchanged."""),
            dict(code="""        for i in range(1, len(meetings)):
            if meetings[i][0] < meetings[i - 1][1]:
                return False""",
                 explain="""**Check each neighbor pair.** Start at 1 so `meetings[i - 1]` exists (and with 0 or 1 meetings the loop simply doesn't run). `[0]` is a start, `[1]` is an end. If this meeting starts before the previous one ends, they overlap: answer False immediately."""),
            dict(code="""        return True""",
                 explain="""**No clashes found.** In a sorted list, checking neighbors covers every pair, so the person can attend everything."""),
        ],
    ),
    "iv-summary-ranges": dict(
        restate="""A sorted list of distinct numbers. Group runs of consecutive numbers (like 4, 5, 6) and write each run as "start->end", or just "x" if the run is one number.

Tiny example: [0, 1, 2, 4] becomes ["0->2", "4"].""",
        brute="""There is no slower obvious method worth using: you must look at each number at least once, so **O(n)** is already optimal. The challenge is the bookkeeping: knowing where a run starts and ends, and not reading past the end of the list.

In code:

```python
class Solution:
    def badge_ranges(self, badges: List[int]) -> List[str]:
        out = []
        i = 0
        while i < len(badges):
            start = badges[i]
            while i + 1 < len(badges) and badges[i + 1] == badges[i] + 1:  # the run continues
                i += 1
            end = badges[i]
            if start == end:
                out.append(str(start))
            else:
                out.append(str(start) + "->" + str(end))
            i += 1
        return out
```""",
        insight="""A run is a mini interval `[start, end]`. Like merging intervals, walk left to right and **extend the current run** while the next number is exactly `current + 1`; otherwise **close the run and start a new one**. The input is already sorted, which is the first step of the lesson's sweep done for you.""",
        trace="""Example 1: `[0, 1, 2, 4, 5, 7]`.

| i at run start | start | extend while next == current + 1 | end | output |
| --- | --- | --- | --- | --- |
| 0 | 0 | 1, 2 (then 4 != 3, stop) | 2 | "0->2" |
| 3 | 4 | 5 (then 7 != 6, stop) | 5 | "4->5" |
| 5 | 7 | end of list | 7 | "7" |""",
        chunks=[
            dict(code="""class Solution:
    def badge_ranges(self, badges: List[int]) -> List[str]:
        result = []
        i = 0""",
                 explain="""**Set up.** We use a `while` loop with our own index `i`, because the inner loop jumps `i` forward over a whole run."""),
            dict(code="""        while i < len(badges):
            start = badges[i]""",
                 explain="""**Begin a run** at the current number."""),
            dict(code="""            while i + 1 < len(badges) and badges[i + 1] == badges[i] + 1:
                i += 1
            end = badges[i]""",
                 explain="""**Extend the run.** Check `i + 1 < len(badges)` first: `and` stops evaluating as soon as the left side is False, so we never read past the end. When the loop stops, `i` sits on the last number of the run."""),
            dict(code="""            result.append(str(start) if start == end else f"{start}->{end}")
            i += 1
        return result""",
                 explain="""**Write the run and move on.** A one-number run is written alone. Otherwise an f-string inserts the two values around the arrow. Then step past the run."""),
        ],
    ),
    "iv-merge-overlaps": dict(
        restate="""A list of time ranges [start, end]. Combine any ranges that overlap or touch into one bigger range, and return the result sorted.

Tiny example: [1, 4] and [4, 5] touch at 4, so they become [1, 5].""",
        brute="""Repeatedly scan all pairs; whenever two overlap, replace them with their union, and start over until no pair overlaps. Each full scan is O(n^2) and you may need up to n merges, so **O(n^3)** in the worst case: with 10^4 bookings, 10^12 steps.

In code:

```python
class Solution:
    def combine_bookings(self, bookings: List[List[int]]) -> List[List[int]]:
        merged = [list(b) for b in bookings]

        def merge_one_pair():  # finds one overlapping pair and joins it
            for i in range(len(merged)):
                for j in range(i + 1, len(merged)):
                    a, b = merged[i], merged[j]
                    if max(a[0], b[0]) <= min(a[1], b[1]):
                        merged[i] = [min(a[0], b[0]), max(a[1], b[1])]
                        merged.pop(j)
                        return True
            return False  # no pair overlaps any more

        while merge_one_pair():  # start over after every merge
            pass
        return sorted(merged)
```""",
        insight="""**Sort by start.** Then any booking that overlaps the current block must come right after it, so you only ever compare against the **last merged block**. This is exactly the lesson's template.

Overlap test with inclusive ends (touching counts): `start <= last_end`. Extend with `max(last_end, end)` because a booking can sit fully inside the block.""",
        trace="""Example 1: sorted `[1,3], [2,6], [6,7], [8,10], [9,12], [15,18]`.

| booking | last block | start <= last end? | merged after |
| --- | --- | --- | --- |
| [1, 3] | | seed | [1,3] |
| [2, 6] | [1, 3] | 2 <= 3 yes | [1,6] |
| [6, 7] | [1, 6] | 6 <= 6 yes | [1,7] |
| [8, 10] | [1, 7] | 8 <= 7 no | [1,7], [8,10] |
| [9, 12] | [8, 10] | 9 <= 10 yes | [1,7], [8,12] |
| [15, 18] | [8, 12] | 15 <= 12 no | [1,7], [8,12], [15,18] |""",
        chunks=[
            dict(code="""class Solution:
    def combine_bookings(self, bookings: List[List[int]]) -> List[List[int]]:
        bookings = sorted(bookings, key=lambda b: b[0])""",
                 explain="""**Sort by start.** `key=lambda b: b[0]` tells `sorted` to compare only the start of each pair. A lambda is a tiny unnamed function."""),
            dict(code="""        merged = [bookings[0][:]]""",
                 explain="""**Seed** the result with a copy of the first booking. `[:]` copies it, so when we later change the block's end we don't edit the caller's input."""),
            dict(code="""        for start, end in bookings[1:]:
            last = merged[-1]
            if start <= last[1]:
                last[1] = max(last[1], end)""",
                 explain="""**Overlap: extend.** `bookings[1:]` is every booking after the first; each pair is unpacked into `start, end`. `merged[-1]` is the block we are growing. If the booking starts at or before that block's end, stretch the end. `max` keeps the block from shrinking when the booking is nested inside it."""),
            dict(code="""            else:
                merged.append([start, end])
        return merged""",
                 explain="""**Gap: new block.** The booking starts after the block ends, so it begins a new block. Because we processed bookings in start order, the output is already sorted."""),
        ],
    ),
    "iv-insert-slot": dict(
        restate="""A sorted list of non-overlapping shifts, plus one new shift. Add the new shift, merging it with any shifts it overlaps or touches, and keep the list sorted.

Tiny example: shifts [[3, 5], [8, 10]], new [0, 1]: it fits before everything, so [[0, 1], [3, 5], [8, 10]].""",
        brute="""Append the new shift, sort everything, and run the merge-intervals sweep. That is **O(n log n)**, which passes, but it throws away the fact that the input is already sorted. The intended answer is **O(n)**.

In code:

```python
class Solution:
    def add_shift(self, shifts: List[List[int]], extra: List[int]) -> List[List[int]]:
        everything = sorted(shifts + [extra])
        out = []
        for start, end in everything:
            if out and start <= out[-1][1]:  # overlaps the last one: stretch it
                out[-1][1] = max(out[-1][1], end)
            else:
                out.append([start, end])
        return out
```""",
        insight="""Since the shifts are sorted and separate, they fall into **three groups** relative to the new shift:
1. Shifts that **end before** it starts: copy them unchanged.
2. Shifts that **overlap** it: absorb them, widening the new shift with min of starts and max of ends.
3. Shifts that **start after** it ends: copy them unchanged.

One pointer walks through the three phases in order. It is the lesson's overlap test applied in a single sweep, without the sort.""",
        trace="""Example 1: shifts `[[1, 2], [4, 6], [9, 11]]`, new `[5, 9]`.

| Phase | Shift | Test | Action | new shift |
| --- | --- | --- | --- | --- |
| 1 | [1, 2] | 2 < 5 | copy | [5, 9] |
| 1 | [4, 6] | 6 < 5? no | move to phase 2 | |
| 2 | [4, 6] | 4 <= 9 | absorb | [4, 9] |
| 2 | [9, 11] | 9 <= 9 | absorb | [4, 11] |
| | | end of list | append [4, 11] | |

Result: `[[1, 2], [4, 11]]`.""",
        chunks=[
            dict(code="""class Solution:
    def add_shift(self, shifts: List[List[int]], extra: List[int]) -> List[List[int]]:
        result = []
        i, n = 0, len(shifts)
        new_start, new_end = extra""",
                 explain="""**Set up.** A new output list, an index into `shifts`, and the new shift unpacked into two variables that will widen as we absorb overlaps."""),
            dict(code="""        while i < n and shifts[i][1] < new_start:
            result.append(shifts[i])
            i += 1""",
                 explain="""**Phase 1: entirely before.** A shift whose end is strictly less than the new start doesn't touch it. Copy it. (Strict `<` because touching counts as overlapping here.)"""),
            dict(code="""        while i < n and shifts[i][0] <= new_end:
            new_start = min(new_start, shifts[i][0])
            new_end = max(new_end, shifts[i][1])
            i += 1""",
                 explain="""**Phase 2: overlapping.** We already know this shift ends at or after `new_start` (phase 1 stopped). If it also starts at or before `new_end`, they overlap or touch, so stretch the new shift to cover both."""),
            dict(code="""        result.append([new_start, new_end])
        result.extend(shifts[i:])
        return result""",
                 explain="""**Place the combined shift, then phase 3.** Everything left starts after `new_end`, so copy it as is. `extend` appends every item of a list."""),
        ],
    ),
    "iv-fewest-removals": dict(
        restate="""A list of classes with start and end times. Drop as few classes as possible so that the remaining ones don't overlap. Classes that only touch (one ends at 3, the next starts at 3) are fine.

Tiny example: [1, 2] and [2, 3] only touch, so drop 0.""",
        brute="""Try every subset of classes to keep, check that it has no overlaps, and take the largest. That is **O(2^n * n)**: 2^20 is already a million, and n can be 10^4.

In code:

```python
class Solution:
    def fewest_drops(self, classes: List[List[int]]) -> int:
        n = len(classes)
        most_kept = 0
        for mask in range(1 << n):  # every subset of classes to keep
            kept = sorted(classes[i] for i in range(n) if mask >> i & 1)
            ok = True
            for i in range(1, len(kept)):
                if kept[i][0] < kept[i - 1][1]:  # starts before the previous one ends
                    ok = False
                    break
            if ok:
                most_kept = max(most_kept, len(kept))
        return n - most_kept
```""",
        insight="""Dropping the fewest = **keeping the most**. Greedy: always keep the class that **ends earliest**. It leaves the most room for everything after it, and any other choice could only end later and block more.

So this problem **sorts by end**, not by start. Then sweep: keep a class if it starts at or after the last kept end; otherwise drop it. The lesson calls this out as the case where sorting by end is right.""",
        trace="""Example 1: `[[1, 3], [2, 4], [3, 5], [1, 5]]`. Sorted by end: `[1,3], [2,4], [3,5], [1,5]` (ends 3, 4, 5, 5).

| class | last kept end | start >= last end? | action | drops |
| --- | --- | --- | --- | --- |
| [1, 3] | -inf | yes | keep, last end 3 | 0 |
| [2, 4] | 3 | 2 >= 3 no | drop | 1 |
| [3, 5] | 3 | 3 >= 3 yes | keep, last end 5 | 1 |
| [1, 5] | 5 | 1 >= 5 no | drop | 2 |

Answer **2**.""",
        chunks=[
            dict(code="""class Solution:
    def fewest_drops(self, classes: List[List[int]]) -> int:
        classes = sorted(classes, key=lambda c: c[1])""",
                 explain="""**Sort by end time** (`c[1]`). The class that finishes first is always a safe one to keep."""),
            dict(code="""        drops = 0
        last_end = float("-inf")""",
                 explain="""**State.** `last_end` is the end of the last class we kept. `float("-inf")` is negative infinity, smaller than any number, so the first class is always kept."""),
            dict(code="""        for start, end in classes:
            if start >= last_end:
                last_end = end
            else:
                drops += 1""",
                 explain="""**Keep or drop.**
- `start >= last_end`: no clash (touching allowed), so keep it and update `last_end`.
- Otherwise it clashes with the class we kept. That one ends no later (we sorted by end), so it is the better one to keep: drop this one."""),
            dict(code="""        return drops""",
                 explain="""**Answer.** The number of classes we had to drop."""),
        ],
    ),
    "iv-arrows": dict(
        restate="""Balloons are horizontal ranges [start, end] (inclusive). A vertical shot at position x pops every balloon whose range contains x. What is the fewest number of shots that pops them all?

Tiny example: [1, 2] and [2, 3] both contain 2, so one shot.""",
        brute="""Try shooting at every combination of candidate positions (every balloon end), smallest combinations first, until one pops everything. That is exponential in the number of balloons; with 10^5 balloons it is impossible.

In code:

```python
class Solution:
    def fewest_shots(self, balloons: List[List[int]]) -> int:
        spots = sorted({end for _, end in balloons})  # shooting at balloon ends is enough
        for count in range(1, len(spots) + 1):  # fewest shots first
            for shots in combinations(spots, count):
                all_popped = True
                for start, end in balloons:
                    if not any(start <= x <= end for x in shots):
                        all_popped = False
                        break
                if all_popped:
                    return count
        return 0
```""",
        insight="""Look at the balloon that **ends first**. Some shot must hit it, so somewhere between its start and end. Shooting at its **end** is never worse than shooting earlier: every balloon that contains an earlier point inside it and is still unpopped also reaches its end (it ends no sooner). So:

**Sort by end**, shoot at the first end, skip every balloon that starts at or before that shot, then shoot at the end of the next unpopped balloon. It is the same greedy as fewest removals, with inclusive ends (`start > shot` means a new shot).""",
        trace="""Example 1: `[[10, 16], [2, 8], [1, 6], [7, 12]]`. Sorted by end: `[1,6], [2,8], [7,12], [10,16]`.

| balloon | last shot | start > shot? | action | shots |
| --- | --- | --- | --- | --- |
| [1, 6] | -inf | yes | shoot at 6 | 1 |
| [2, 8] | 6 | 2 > 6 no | already popped | 1 |
| [7, 12] | 6 | 7 > 6 yes | shoot at 12 | 2 |
| [10, 16] | 12 | 10 > 12 no | already popped | 2 |

Answer **2**.""",
        chunks=[
            dict(code="""class Solution:
    def fewest_shots(self, balloons: List[List[int]]) -> int:
        balloons = sorted(balloons, key=lambda b: b[1])""",
                 explain="""**Sort by end.** The balloon that ends first decides where the first shot should go."""),
            dict(code="""        shots = 0
        shot_at = float("-inf")""",
                 explain="""**State.** No shots fired yet. `shot_at` is the position of the latest shot; negative infinity means "none yet"."""),
            dict(code="""        for start, end in balloons:
            if start > shot_at:
                shots += 1
                shot_at = end""",
                 explain="""**Shoot only when needed.**
- If `start <= shot_at`, the latest shot is inside this balloon (it also ends at or after `shot_at`, thanks to the sort), so it is already popped.
- Otherwise fire a new shot at this balloon's end, the farthest right point that still hits it, so it can hit as many later balloons as possible."""),
            dict(code="""        return shots""",
                 explain="""**Answer.** Each shot was forced by a balloon no earlier shot could reach."""),
        ],
    ),
    "iv-rooms-needed": dict(
        restate="""Interviews have start and end times. Each needs a room for its whole duration, and a room freed at time t can be reused by an interview starting at t. What is the fewest rooms that works?

Tiny example: [2, 4] and [7, 10] never overlap, so 1 room.""",
        brute="""For each start time, count how many interviews are running at that moment, and take the maximum:

```python
class Solution:
    def rooms_needed(self, interviews: List[List[int]]) -> int:
        best = 0
        for t, _ in interviews:  # the busiest moment is always at some start time
            running = 0
            for s, e in interviews:
                if s <= t < e:
                    running += 1
            best = max(best, running)
        return best
```

That is **O(n^2)**: 10^8 checks with 10^4 interviews. Too slow in Python.""",
        insight="""Process interviews **in start order** (lesson step 1). When one starts, the only room that might be free is the one that **frees up earliest**. "The earliest end among the busy rooms, over and over" is a **min-heap of end times** (from the heap topic).

If the smallest end is <= the new start, reuse that room (pop it). Either way push the new end. The heap only grows when no room was free, so its final size is the number of rooms ever opened.""",
        trace="""Example 1: `[[0, 30], [5, 10], [15, 20]]` (already sorted).

| interview | heap before | ends[0] <= start? | heap after |
| --- | --- | --- | --- |
| [0, 30] | [] | (empty) | [30] |
| [5, 10] | [30] | 30 <= 5 no, new room | [10, 30] |
| [15, 20] | [10, 30] | 10 <= 15 yes, reuse | [20, 30] |

Heap size **2**.""",
        chunks=[
            dict(code="""class Solution:
    def rooms_needed(self, interviews: List[List[int]]) -> int:
        interviews = sorted(interviews)
        ends = []""",
                 explain="""**Sort by start and set up the heap.** `ends` is a min-heap of end times for the rooms in use. `ends[0]` is the room that frees up first."""),
            dict(code="""        for start, end in interviews:
            if ends and ends[0] <= start:
                heapq.heappop(ends)""",
                 explain="""**Free a room if possible.** If the earliest-ending room is done by `start` (`<=` because back-to-back is allowed), reuse it by popping its old end time. If even that room is busy, all rooms are busy."""),
            dict(code="""            heapq.heappush(ends, end)""",
                 explain="""**Occupy a room** (the reused one or a brand new one) until this interview ends."""),
            dict(code="""        return len(ends)""",
                 explain="""**Answer.** We pop only when reusing, so the heap gains one item exactly when a new room is opened. Its final size is the room count."""),
        ],
    ),
    "iv-smallest-covering": dict(
        restate="""You have time windows [left, right] and a list of query times. For each query, find the smallest window (size = right - left + 1) that contains it, or -1 if none does. Answers go in the original query order.

Tiny example: windows [2, 3] and [5, 9], query 9: only [5, 9] contains it, size 5.""",
        brute="""For each query, scan every window:

```python
class Solution:
    def smallest_covering(self, windows: List[List[int]], queries: List[int]) -> List[int]:
        out = []
        for q in queries:
            best = -1
            for l, r in windows:  # scan every window
                size = r - l + 1
                if l <= q <= r and (best == -1 or size < best):
                    best = size
            out.append(best)
        return out
```

That is **O(n * q)**: 10^4 * 10^4 = 10^8 checks. Too slow in Python.""",
        insight="""Answer the queries **in sorted order** instead of the given order (called processing queries offline). As the query value grows:
- Windows **start** being relevant once `left <= q`, and stay started. With windows sorted by left, one pointer adds them, each once.
- Some started windows have already **ended** (`right < q`). Since later queries are even bigger, an ended window can be thrown away forever.

Among started windows we want the **smallest size**, so keep them in a **min-heap of (size, right)**. Before answering, pop from the top while the top has ended (lazy deletion: we only clean the top, which is all we read). Record each query's original index to put answers back in order.""",
        trace="""Example 1: windows sorted `[1,4], [2,4], [3,6], [4,4]`; queries `[2, 3, 4, 5]` (already in order).

| q | windows pushed (size, right) | popped (ended) | top | answer |
| --- | --- | --- | --- | --- |
| 2 | (4, 4), (3, 4) | none | (3, 4) | 3 |
| 3 | (4, 6) | none | (3, 4) | 3 |
| 4 | (1, 4) | none | (1, 4) | 1 |
| 5 | none | (1, 4), (3, 4), (4, 4) | (4, 6) | 4 |

Answers `[3, 3, 1, 4]`.""",
        chunks=[
            dict(code="""class Solution:
    def smallest_covering(self, windows: List[List[int]], queries: List[int]) -> List[int]:
        windows = sorted(windows)
        answer = [-1] * len(queries)
        heap = []
        i = 0""",
                 explain="""**Set up.** Windows sorted by left. `answer` starts as all -1 (uncovered). `heap` holds `(size, right)` for windows that have started; `i` is the next window to add."""),
            dict(code="""        for q, idx in sorted((q, idx) for idx, q in enumerate(queries)):""",
                 explain="""**Queries in increasing order, remembering positions.** `enumerate` gives `(idx, q)` pairs; we flip them to `(q, idx)` so sorting orders by the query value, while `idx` tells us where to write the answer."""),
            dict(code="""            while i < len(windows) and windows[i][0] <= q:
                left, right = windows[i]
                heapq.heappush(heap, (right - left + 1, right))
                i += 1""",
                 explain="""**Add windows that have started.** Every window with `left <= q` is a candidate now and for all later (bigger) queries. The tuple sorts by size first, so the smallest window is on top."""),
            dict(code="""            while heap and heap[0][1] < q:
                heapq.heappop(heap)""",
                 explain="""**Drop ended windows from the top.** If the smallest candidate ends before q, it can't cover q or any later query. Ended windows deeper in the heap are left alone until they reach the top."""),
            dict(code="""            if heap:
                answer[idx] = heap[0][0]
        return answer""",
                 explain="""**Read the answer.** The top window started at or before q and ends at or after q, and it is the smallest such window. Write its size at the query's original position."""),
        ],
    ),
}

_EXTRA_GUIDED = {
    "iv-insert-slot": [
        dict(kind="mcq", q="The existing shifts are already sorted and separate. Do you need to sort again?",
             options=["Yes, always sort intervals", "No, one left-to-right pass can place the new shift", "Only if the new shift is the earliest", "Only to remove duplicates"],
             answer=1, explain="Sorting would cost O(n log n). Because the input is sorted, the shifts split into before, overlapping and after, in that order."),
        dict(kind="mcq", q="New shift [5, 9]. Which existing shift belongs to the 'entirely before' group?",
             options=["[4, 6]", "[1, 2]", "[9, 11]", "[2, 5]"], answer=1,
             explain="Only [1, 2] ends strictly before 5. [2, 5] touches at 5, which counts as overlapping here."),
        dict(kind="fill", q="Fill in the two loop conditions.",
             code="while i < n and shifts[i][1] ___ new_start:\n    result.append(shifts[i]); i += 1\nwhile i < n and shifts[i][0] ___ new_end:\n    new_start = min(new_start, shifts[i][0])\n    new_end = max(new_end, shifts[i][1])\n    i += 1",
             blanks=["<", "<="], explain="Before: ends strictly before the new start. Overlapping (touching included): starts at or before the new end."),
    ],
    "iv-fewest-removals": [
        dict(kind="mcq", q="Minimizing drops is the same as maximizing what?",
             options=["The total length kept", "The number of classes kept with no clashes", "The earliest start", "The number of touching pairs"],
             answer=1, explain="drops = n - kept, so keep as many non-clashing classes as possible."),
        dict(kind="mcq", q="To keep the most classes, which class should you keep first?",
             options=["The one that starts first", "The longest", "The one that ends first", "The one with the latest start"],
             answer=2, explain="Ending first leaves the most time for the rest. Starting first can pick a long class that blocks everything."),
        dict(kind="fill", q="Fill in the sort key and the keep condition.",
             code="classes = sorted(classes, key=lambda c: c[___])\nfor start, end in classes:\n    if start ___ last_end:\n        last_end = end\n    else:\n        drops += 1",
             blanks=["1", ">="], explain="Sort by end (index 1). Touching is allowed, so keep when start >= last_end."),
    ],
    "iv-arrows": [
        dict(kind="mcq", q="Where should the first shot go?",
             options=["At the start of the balloon that starts first", "At the end of the balloon that ends first", "In the middle of the widest balloon", "At 0"],
             answer=1, explain="The earliest-ending balloon must be hit somewhere; its end is the rightmost spot that still hits it, so it reaches the most other balloons."),
        dict(kind="mcq", q="The last shot was at 6. The next balloon (sorted by end) is [6, 9]. Is it popped?",
             options=["Yes, 6 is inside [6, 9] because ends are inclusive", "No, it starts at the shot", "Only if it is the last balloon", "Can't tell"],
             answer=0, explain="start <= shot means the shot is inside the balloon. A new shot is needed only when start > shot."),
        dict(kind="fill", q="Fill in when to fire and where.",
             code="for start, end in balloons:\n    if start ___ shot_at:\n        shots += 1\n        shot_at = ___",
             blanks=[">", "end"], explain="Fire only if the balloon starts strictly after the last shot, and aim at its end."),
    ],
    "iv-rooms-needed": [
        dict(kind="mcq", q="An interview starts at 15. Rooms in use end at 10 and 30. What happens?",
             options=["Open a third room", "Reuse the room that ended at 10", "Reuse the room that ends at 30", "Wait until 30"],
             answer=1, explain="The room that ended at 10 is free by 15. You only ever need to check the earliest-ending room."),
        dict(kind="mcq", q="Which structure gives the earliest end time among busy rooms quickly?",
             options=["A sorted list rebuilt each time", "A min-heap of end times", "A stack", "A set"],
             answer=1, explain="A min-heap keeps the earliest end at ends[0] with O(log n) updates."),
        dict(kind="fill", q="Fill in the reuse test and the push.",
             code="for start, end in interviews:\n    if ends and ends[0] ___ start:\n        heapq.heappop(ends)\n    heapq.heappush(ends, ___)",
             blanks=["<=", "end"], explain="Back to back is allowed, so <=. Then the interview occupies a room until its end."),
    ],
    "iv-smallest-covering": [
        dict(kind="mcq", q="Why answer the queries in sorted order instead of the given order?",
             options=["The statement requires it", "As q grows, started windows stay started and ended windows stay ended, so each window is added and removed once", "Sorting makes the answers smaller", "To avoid using a heap"],
             answer=1, explain="That monotonic behavior is what turns O(n * q) into a single sweep. Store each query's original index to put answers back."),
        dict(kind="mcq", q="The top of the heap is a window with right < q. What do you do?",
             options=["Use it anyway", "Pop it; it can't cover q or any later query", "Push it back with a bigger size", "Stop and return -1"],
             answer=1, explain="Later queries are larger, so an ended window is useless from now on. This is lazy deletion."),
        dict(kind="fill", q="Fill in the heap entry and the cleanup condition.",
             code="heapq.heappush(heap, (right - left + 1, ___))\n...\nwhile heap and heap[0][1] ___ q:\n    heapq.heappop(heap)",
             blanks=["right", "<"], explain="Store the right end so you can tell when a window has ended, and pop while it ends before q."),
    ],
}

for _p in PROBLEMS:
    _p["learn"] = _LEARN[_p["id"]]
    if _p["id"] in _EXTRA_GUIDED:
        _p["guided"] = (_p.get("guided") or []) + _EXTRA_GUIDED[_p["id"]]
