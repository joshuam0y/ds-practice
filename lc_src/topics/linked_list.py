"""Patterns: Linked List."""
from lc_helpers import frame, array, text, hashmap, ints, distinct_ints

# ---------- Visualizer traces ----------


class _N:
    """A tiny node class used only to trace the visuals with real pointer code."""

    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def _make(values):
    nodes = [_N(v) for v in values]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    return nodes


def _links(nodes):
    return "   ".join(f"{n.val} -> {n.next.val if n.next else 'None'}" for n in nodes)


def _chain(start, limit=12):
    out, n = [], start
    while n is not None and len(out) < limit:
        out.append(str(n.val))
        n = n.next
    return " -> ".join(out + ["None"])


REV_CODE = """def reverse_list(head):
    prev = None              # the reversed part starts empty
    curr = head              # the node we are about to flip
    while curr:
        nxt = curr.next      # 1. save the rest of the list
        curr.next = prev     # 2. flip curr's arrow backward
        prev = curr          # 3. reversed part now starts at curr
        curr = nxt           # 4. step into the saved rest
    return prev              # prev is the new head"""


def trace_reverse():
    nodes = _make([1, 2, 3, 4, 5])
    vals = [n.val for n in nodes]
    idx = {id(n): i for i, n in enumerate(nodes)}

    def ptrs(**kw):
        return {k: idx[id(v)] for k, v in kw.items() if v is not None}

    def show(note, line, prev, curr, nxt):
        return frame(note, array(vals, "nodes (in original order)", ptrs(prev=prev, curr=curr, nxt=nxt),
                                 highlight=[idx[id(curr)]] if curr else [],
                                 done=[i for i in range(len(nodes)) if prev is not None and i <= idx[id(prev)]]),
                     text(_links(nodes), "every node's next pointer"),
                     text(f"reversed: {_chain(prev)}      still to do: {_chain(curr)}", "two lists"),
                     line=line, vars={"prev": prev.val if prev else None, "curr": curr.val if curr else None,
                                      "nxt": nxt.val if nxt else "-"})

    prev, curr, nxt = None, nodes[0], None
    frames = [show("Draw it first. prev is None (empty reversed part). curr is the head. Each loop moves ONE arrow.", 3, prev, curr, nxt)]
    while curr:
        nxt = curr.next
        frames.append(show(f"Save nxt = {nxt.val if nxt else 'None'} BEFORE touching curr.next. Without it, flipping the arrow would lose the rest of the list.", 5, prev, curr, nxt))
        curr.next = prev
        frames.append(show(f"Flip: {curr.val}.next now points to {prev.val if prev else 'None'}.", 6, prev, curr, nxt))
        prev = curr
        curr = nxt
        frames.append(show(f"Move both forward: prev = {prev.val}, curr = {curr.val if curr else 'None'}.", 8, prev, curr, None))
    frames.append(show(f"curr is None, so every arrow is flipped. Return prev ({prev.val}), the new head.", 9, prev, curr, None))
    return frames


MID_CODE = """def middle(head):
    slow = fast = head             # both start at the head
    while fast and fast.next:      # fast can take two steps
        slow = slow.next           # slow: one step
        fast = fast.next.next      # fast: two steps
    return slow                    # fast hit the end: slow is halfway"""


def trace_middle():
    nodes = _make([10, 20, 30, 40, 50, 60])
    vals = [n.val for n in nodes]
    idx = {id(n): i for i, n in enumerate(nodes)}
    slow = fast = nodes[0]

    def show(note, line):
        p = {"slow": idx[id(slow)]}
        if fast is not None:
            p["fast"] = idx[id(fast)]
        return frame(note, array(vals, "list", p, highlight=[idx[id(slow)]]),
                     text(_chain(nodes[0]), "links"), line=line,
                     vars={"slow": slow.val, "fast": fast.val if fast else None})

    frames = [show("Both pointers start at the head. fast moves twice as fast, so when it reaches the end, slow has gone half as far.", 2)]
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        where = f"fast is at {fast.val}" if fast else "fast walked off the end (None)"
        frames.append(show(f"slow steps to {slow.val}, fast jumps two to the right: {where}.", 5))
    frames.append(show(f"fast cannot take two more steps, so stop. slow is at {slow.val}, the middle (for an even length this is the second of the two middles).", 6))
    return frames


CYCLE_CODE = """def has_cycle(head):
    slow = fast = head
    while fast and fast.next:
        slow = slow.next           # 1 step
        fast = fast.next.next      # 2 steps
        if slow is fast:           # same node object: they met
            return True
    return False                   # fast reached the end: no loop"""


def trace_cycle():
    nodes = _make([1, 2, 3, 4, 5, 6])
    nodes[-1].next = nodes[2]
    vals = [n.val for n in nodes]
    idx = {id(n): i for i, n in enumerate(nodes)}
    slow = fast = nodes[0]
    links = _links(nodes) + "   (6 loops back to 3)"

    def show(note, line, hl=None):
        return frame(note, array(vals, "nodes", {"slow": idx[id(slow)], "fast": idx[id(fast)]}, highlight=hl or []),
                     text(links, "links"), line=line, vars={"slow": slow.val, "fast": fast.val, "same node?": slow is fast})

    frames = [show("Node 6 points back to node 3, so this list never ends. Walking it with one pointer would loop forever.", 2)]
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            frames.append(show(f"slow and fast are both on node {slow.val}. Inside a loop, fast gains one node per step on slow, so it must land on it. Return True.",
                               7, [idx[id(slow)]]))
            return frames
        frames.append(show(f"slow -> {slow.val}, fast -> {fast.val}. Not the same node yet.", 5))
    return frames


LESSON = dict(
    title="Linked List",
    summary="A chain of nodes where each node knows only the next one. Most problems come down to re-pointing `next` arrows in the right order, often with a dummy node and two pointers moving at different speeds.",
    signals=[
        "The input is a `ListNode` head (a **singly linked list**: each node has `val` and `next`).",
        "You must reverse, reorder, merge or split a list **in place**, with O(1) extra space.",
        "Something about the **middle**, the **k-th from the end**, or a **cycle**: think fast and slow pointers.",
        "The head itself might be removed or change: use a **dummy node**.",
        "An array problem says 'values are in 1..n and you may not modify the array' (find the duplicate): the array can be read as a linked list where `i -> nums[i]`.",
    ],
    idea="""A **node** is a small object with two fields: `val` (the data) and `next` (a reference to the next node, or `None` at the end). The list is just the **head** node; you reach everything else by following `next`.

There is no indexing. To reach the 5th node you walk 4 steps. In exchange, inserting or removing a node is O(1) once you stand next to it: you only change one or two arrows.

### Draw before you code
Linked list bugs are almost always "I changed an arrow and lost the rest of the list". So before writing code, draw boxes and arrows for a 3 or 4 node example, and for every line ask: *which arrow changes, and do I still have a way to reach every node?* Name the pointers on your drawing (`prev`, `curr`, `nxt`). Then translate each drawn step into one line of code. Do the same in an interview, out loud.

The golden rule when re-pointing: **save `curr.next` in a variable before you overwrite it.**

### The dummy node trick
Many problems have an annoying special case: the head might be deleted, or the answer list starts empty. A **dummy** (also called a sentinel) is a fake node you put in front of the head: `dummy = ListNode(0, head)`. Now every real node, even the head, has a node before it, so one piece of code handles every position. At the end you return `dummy.next`, which is the real (possibly new) head.

Use it whenever you build a new list (merge, partition, add numbers) or delete nodes (remove n-th from end, remove duplicates).

### Fast and slow pointers
Move `slow` one step and `fast` two steps per loop.
- When `fast` reaches the end, `slow` is in the **middle**.
- If there is a **cycle** (a node points back to an earlier node), `fast` laps `slow` and they land on the same node. If there is no cycle, `fast` reaches `None`.
- To find the **n-th from the end**, give one pointer an n-step head start, then move both one step at a time. This is called a gap or offset.""",
    template="""# Reverse a list (the most reused building block)
def reverse(head):
    prev, curr = None, head
    while curr:
        nxt = curr.next          # save the rest before breaking the link
        curr.next = prev         # flip the arrow
        prev, curr = curr, nxt   # step forward
    return prev                  # new head


# Build or edit a list with a dummy node
def build_with_dummy(head):
    dummy = ListNode(0, head)    # fake node before the real head
    tail = dummy                 # tail = last node of the answer so far
    # ... attach nodes with tail.next = node; tail = tail.next ...
    # ... or delete with prev.next = prev.next.next ...
    return dummy.next            # the real head (may have changed)


# Fast and slow pointers
def middle(head):
    slow = fast = head
    while fast and fast.next:    # fast needs two more nodes to jump
        slow = slow.next         # one step
        fast = fast.next.next    # two steps
    return slow                  # middle (second middle if even length)""",
    example=dict(
        title="Reverse 1 -> 2 -> 3",
        problem="Reverse the list `1 -> 2 -> 3` in place and return the new head.",
        walkthrough="""Draw three boxes with arrows. Start with `prev = None`, `curr = 1`.

1. Save `nxt = 2`. Flip `1.next = None`. Move: `prev = 1`, `curr = 2`. Reversed part: `1 -> None`. Rest: `2 -> 3`.
2. Save `nxt = 3`. Flip `2.next = 1`. Move: `prev = 2`, `curr = 3`. Reversed: `2 -> 1 -> None`.
3. Save `nxt = None`. Flip `3.next = 2`. Move: `prev = 3`, `curr = None`. Reversed: `3 -> 2 -> 1 -> None`.
4. `curr` is None, so stop and return `prev`, which is node 3.

If you skipped saving `nxt` in step 1, then after `1.next = None` nothing points at node 2 any more, and the rest of the list is lost.""",
        visual=0,
    ),
    visuals=[
        dict(title="Reversing a list: prev, curr, nxt", code=REV_CODE, trace=trace_reverse),
        dict(title="Fast and slow pointers find the middle", code=MID_CODE, trace=trace_middle),
        dict(title="Fast and slow pointers detect a cycle", code=CYCLE_CODE, trace=trace_cycle),
    ],
    complexity="""- Most linked list solutions are **O(n) time**: each node is visited a constant number of times.
- They are usually **O(1) extra space**: only a few pointer variables, because you re-point existing nodes instead of copying them.
- A dummy node is O(1) space too (one extra node).
- Merging k lists with a heap is O(N log k), where N is the total number of nodes.""",
    interview="""1. Draw a 3 or 4 node example on the whiteboard and say which pointers you will keep (`prev`, `curr`, `dummy`, `slow`, `fast`).
2. Say the special cases out loud: empty list, one node, the head changing. Then say "a dummy node removes the head special case."
3. Narrate each pointer change in order: "first I save next, then I flip the arrow, then I advance."
4. Finish with "O(n) time, O(1) extra space since I only re-point existing nodes."

Interviewers care that you do not lose nodes. Showing the drawing first is a strong signal.""",
    mistakes=[
        "Overwriting `curr.next` before saving it, which loses the rest of the list.",
        "Forgetting the head can change (deleting the first node, merging into an empty list). A dummy node fixes this.",
        "Reading `fast.next.next` without checking `fast and fast.next` first: `AttributeError: 'NoneType' object has no attribute 'next'`.",
        "Comparing nodes with `==` on values when you need the same node object. Use `is` for identity in cycle checks.",
        "Not cutting the end of a list (setting `.next = None`), which creates an accidental cycle and an infinite loop.",
        "Returning `head` after a reversal instead of `prev` (the old head is now the tail).",
    ],
    quiz=[
        dict(q="While reversing, why do we write `nxt = curr.next` before `curr.next = prev`?",
             options=["It is faster", "After the flip, nothing points to the rest of the list, so we would lose it", "Python requires it", "To handle an empty list"],
             answer=1, explain="`curr.next` was the only reference to the remaining nodes. Save it, then flip."),
        dict(q="What does a dummy node buy you when deleting nodes?",
             options=["Faster deletes", "The head gets a node before it, so deleting the head needs no special case", "It sorts the list", "It detects cycles"],
             answer=1, explain="Every deletion is `prev.next = prev.next.next`. A dummy gives the head a `prev`. Return `dummy.next` at the end."),
        dict(q="slow moves 1 step and fast moves 2. fast reaches the end of a 7-node list. Where is slow?",
             options=["Node 3", "Node 4 (the middle)", "Node 7", "Node 1"], answer=1,
             explain="fast travels twice as far, so slow has covered half: node 4 of 7."),
        dict(q="You need the 2nd node from the END in one pass. Which idea works?",
             options=["Reverse then index", "Move a lead pointer 2 steps ahead, then move both until the lead hits the end", "Use binary search", "Sort the list"],
             answer=1, explain="A fixed gap between two pointers means when the lead reaches the end, the trailing pointer is that many steps from the end."),
    ],
    order=["ll-reverse", "ll-merge-two", "ll-middle", "ll-has-loop", "ll-mirror-check", "ll-remove-from-end",
           "ll-split-around", "ll-drop-repeats", "ll-rotate-right", "ll-reverse-span", "ll-add-digits",
           "ll-interleave", "ll-repeated-number", "ll-clone-random", "ll-recent-cache", "ll-merge-many", "ll-reverse-groups"],
)


# ---------- Generators and helpers ----------

def _vals(r, lo=0, hi=12, a=-50, b=50):
    return ints(r, r.randint(lo, hi), a, b)


def _gen_merge2(r):
    return [sorted(_vals(r)), sorted(_vals(r))]


def _gen_cycle(r):
    v = _vals(r, 0, 15)
    pos = r.randrange(len(v)) if v and r.random() < 0.5 else -1
    return [v, pos]


def _gen_pal(r):
    half = ints(r, r.randint(0, 6), 0, 3)
    mid = [r.randint(0, 3)] if r.random() < 0.5 else []
    v = half + mid + half[::-1]
    if v and r.random() < 0.4:
        v[r.randrange(len(v))] = r.randint(0, 3)
    return [v or [1]]


def _gen_nth(r):
    v = _vals(r, 1, 15)
    return [v, r.randint(1, len(v))]


def _gen_split(r):
    return [_vals(r, 0, 15, -10, 10), r.randint(-10, 10)]


def _gen_repeats(r):
    return [sorted(_vals(r, 0, 15, -5, 5))]


def _gen_rotate(r):
    return [_vals(r, 0, 10), r.randint(0, 30)]


def _gen_span(r):
    v = _vals(r, 1, 12)
    a, b = sorted([r.randint(1, len(v)), r.randint(1, len(v))])
    return [v, a, b]


def _gen_digits(r):
    def num():
        n = r.randint(1, 10)
        d = [r.randint(0, 9) for _ in range(n)]
        if n > 1 and d[-1] == 0:
            d[-1] = r.randint(1, 9)
        return d
    return [num(), num()]


def _gen_dup(r):
    n = r.randint(1, 30)
    d = r.randint(1, n)
    nums = list(range(1, n + 1)) + [d]
    for i in range(len(nums)):
        if nums[i] != d and r.random() < 0.2:
            nums[i] = d
    r.shuffle(nums)
    return [nums]


def _gen_random_list(r):
    n = r.randint(0, 10)
    return [[[r.randint(-20, 20), (r.randrange(n) if r.random() < 0.7 else None)] for _ in range(n)]]


def _gen_cache(r):
    ops, args = ["RecentCache"], [[r.randint(1, 3)]]
    for _ in range(r.randint(5, 25)):
        if r.random() < 0.5:
            ops.append("put")
            args.append([r.randint(1, 5), r.randint(0, 99)])
        else:
            ops.append("get")
            args.append([r.randint(1, 5)])
    return [ops, args]


def _gen_many(r):
    return [[sorted(_vals(r, 0, 6, -20, 20)) for _ in range(r.randint(0, 6))]]


def _gen_groups(r):
    v = _vals(r, 1, 15)
    return [v, r.randint(1, len(v))]


CYCLE_ADAPTER = """def call(fn, values, pos):
    head = build_list(values)
    if pos >= 0:
        nodes = []
        node = head
        while node is not None:
            nodes.append(node)
            node = node.next
        nodes[-1].next = nodes[pos]
    return fn(head)
"""

RANDOM_ADAPTER = """def call(fn, pairs):
    nodes = [Node(v) for v, _ in pairs]
    for i, node in enumerate(nodes):
        node.next = nodes[i + 1] if i + 1 < len(nodes) else None
        node.random = nodes[pairs[i][1]] if pairs[i][1] is not None else None
    before = [(n.val, n.next, n.random) for n in nodes]
    originals = {id(n) for n in nodes}
    head = fn(nodes[0] if nodes else None)
    if [(n.val, n.next, n.random) for n in nodes] != before:
        raise ValueError("The original list was changed. Leave it exactly as it was.")
    copies = []
    node = head
    while node is not None:
        if id(node) in originals:
            raise ValueError("Your answer reuses a node from the original list. A deep copy must create new Node objects.")
        copies.append(node)
        node = node.next
        if len(copies) > 100000:
            raise ValueError("The returned list never ends (it has a cycle).")
    where = {id(n): i for i, n in enumerate(copies)}
    out = []
    for n in copies:
        if n.random is None:
            out.append([n.val, None])
        elif id(n.random) in originals:
            raise ValueError(f"A copied node's random points into the ORIGINAL list (node with value {n.random.val}). Point it at the matching copy.")
        elif id(n.random) not in where:
            raise ValueError("A copied node's random points to a node that is not in the returned list.")
        else:
            out.append([n.val, where[id(n.random)]])
    return out
"""


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="ll-reverse",
        title="Reverse the Delivery Route",
        difficulty="Easy",
        tags=["Linked List"],
        statement="""A delivery route is stored as a singly linked list of stop numbers, starting at `head`. The driver wants to run the route backward.

Reverse the list in place and return the new head.""",
        fn="reverse_route",
        params=[("head", "Optional[ListNode]")],
        ret="Optional[ListNode]",
        examples=[
            dict(args=[[4, 8, 15, 16]], explain="4 -> 8 -> 15 -> 16 becomes 16 -> 15 -> 8 -> 4."),
            dict(args=[[7, 3]]),
            dict(args=[[]], explain="An empty route stays empty."),
        ],
        constraints=["0 <= number of nodes <= 5000", "-5000 <= Node.val <= 5000"],
        hints=[
            "Draw three boxes with arrows. To reverse, every arrow must point the other way.",
            "Walk the list once. At each node, flip its `next` to point at the node before it. What do you need to remember to do that?",
            "Keep `prev` and `curr`. Before flipping `curr.next`, save it in `nxt` so you can keep walking.",
        ],
        solution="""class Solution:
    def reverse_route(self, head: Optional[ListNode]) -> Optional[ListNode]:
        prev = None
        curr = head
        while curr:
            nxt = curr.next
            curr.next = prev
            prev = curr
            curr = nxt
        return prev
""",
        walkthrough=[
            ["prev = None", "The reversed part is empty at first. The old head will become the tail, and a tail points to None, so None is the right starting value."],
            ["curr = head", "The node we are about to flip."],
            ["while curr:", "Loop until we walk off the end. `while curr` is the same as `while curr is not None`."],
            ["nxt = curr.next", "Save the rest of the list. The next line overwrites curr.next, and without this we could never reach the remaining nodes."],
            ["curr.next = prev", "The actual reversal: point this node backward."],
            ["prev = curr", "The reversed part now starts at curr."],
            ["curr = nxt", "Step forward into the part we saved."],
            ["return prev", "When curr is None, prev is the last node we flipped, which is the new head."],
        ],
        approach="Walk the list once with `prev` and `curr`. For each node, save its next, point it back at `prev`, then move both pointers forward. Return `prev`.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[1]], note="single node"),
            dict(args=[[1, 2]], note="two nodes"),
            dict(args=[[5, 5, 5]], note="all the same value"),
            dict(args=[[-1, 0, 1]], note="negative values"),
            dict(args=[[1, 2, 3, 4, 5, 6, 7]], note="odd length"),
            dict(args=[list(range(2000))], note="long list"),
        ],
        gen=lambda r: [_vals(r, 0, 20)],
        brute="""class Solution:
    def reverse_route(self, head):
        vals = []
        while head:
            vals.append(head.val)
            head = head.next
        return build_list(vals[::-1])
""",
        guided=[
            dict(kind="mcq", q="You are at node `curr` and set `curr.next = prev` right away. What goes wrong?",
                 options=["Nothing", "The rest of the list after curr is no longer reachable", "prev becomes None", "It creates a sorted list"],
                 answer=1, explain="curr.next was the only arrow to the remaining nodes. Save it first: `nxt = curr.next`."),
            dict(kind="mcq", q="What should `prev` start as?",
                 options=["head", "head.next", "None", "ListNode(0)"],
                 answer=2, explain="The first node becomes the tail, and the tail must point to None. So the first flip sets head.next = None."),
            dict(kind="fill", q="Fill in the four steps of the loop body.",
                 code="while curr:\n    nxt = ___\n    curr.next = ___\n    prev = curr\n    curr = ___\nreturn prev",
                 blanks=["curr.next", "prev", "nxt"], explain="Save, flip, then move both pointers forward."),
        ],
        mistake_hints={"wrong": "Return prev, not head. After reversing, head is the last node.",
                       "TLE": "If the loop never ends you probably did not move curr forward (curr = nxt), or you made a cycle.",
                       "AttributeError": "You read .next on None. Loop with `while curr:` and only read curr.next inside it."},
    ),
    dict(
        id="ll-merge-two",
        title="Combine Two Sorted Queues",
        difficulty="Easy",
        tags=["Linked List", "Two Pointers"],
        statement="""Two checkout queues are linked lists of ticket numbers, each already sorted ascending. Merge them into one sorted linked list by re-linking the existing nodes, and return its head.""",
        fn="merge_queues",
        params=[("a", "Optional[ListNode]"), ("b", "Optional[ListNode]")],
        ret="Optional[ListNode]",
        examples=[
            dict(args=[[1, 4, 9], [2, 3, 10]], explain="Take the smaller front each time: 1, 2, 3, 4, 9, 10."),
            dict(args=[[], [0, 5]], explain="One queue is empty, so the answer is the other one."),
            dict(args=[[], []]),
        ],
        constraints=["0 <= length of each list <= 50", "-100 <= Node.val <= 100", "Both lists are sorted ascending."],
        hints=[
            "Look at the front of each list. Which node comes first in the answer?",
            "You will repeatedly attach the smaller front node to the end of the answer. Keep a pointer `tail` to the end of the answer.",
            "The very first node is a special case (the answer is empty). Start with a dummy node so `tail.next = ...` always works, and return `dummy.next`.",
        ],
        solution="""class Solution:
    def merge_queues(self, a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()
        tail = dummy
        while a and b:
            if a.val <= b.val:
                tail.next = a
                a = a.next
            else:
                tail.next = b
                b = b.next
            tail = tail.next
        tail.next = a if a else b
        return dummy.next
""",
        walkthrough=[
            ["dummy = ListNode()", "A fake node in front of the answer. Without it, attaching the first node would need its own if-statement."],
            ["tail = dummy", "tail always points to the last node of the answer so far."],
            ["while a and b:", "While both lists still have nodes, there is a real choice to make."],
            ["if a.val <= b.val: tail.next = a; a = a.next", "a's front is smaller (or equal), so attach it and advance a. Using <= keeps equal values from a first, which is stable."],
            ["else: tail.next = b; b = b.next", "Otherwise attach b's front."],
            ["tail = tail.next", "The node we just attached is the new end of the answer."],
            ["tail.next = a if a else b", "One list is empty. The other is already sorted and all its values are bigger, so attach the whole rest in one step."],
            ["return dummy.next", "Skip the fake node. This is the real head, even if both inputs were empty (then it is None)."],
        ],
        approach="Dummy node plus a tail pointer. Repeatedly attach the smaller of the two front nodes, then attach whatever remains.",
        complexity=["O(m + n)", "O(1)"],
        tests=[
            dict(args=[[1], []], note="second list empty"),
            dict(args=[[2], [1]], note="one node each, second smaller"),
            dict(args=[[1, 1, 1], [1, 1]], note="all equal values"),
            dict(args=[[1, 2, 3], [4, 5, 6]], note="all of a before b"),
            dict(args=[[4, 5, 6], [1, 2, 3]], note="all of b before a"),
            dict(args=[[-10, 0, 10], [-5, 5]], note="interleaved with negatives"),
            dict(args=[[1, 3, 5, 7], [2]], note="different lengths"),
            dict(args=[[-100], [100]], note="boundary values"),
        ],
        gen=_gen_merge2,
        brute="""class Solution:
    def merge_queues(self, a, b):
        vals = []
        for node in (a, b):
            while node:
                vals.append(node.val)
                node = node.next
        return build_list(sorted(vals))
""",
        guided=[
            dict(kind="mcq", q="Without a dummy node, what is awkward about the first attached node?",
                 options=["Nothing", "There is no tail yet to attach it to, so the head needs its own special case", "It must be the largest value", "You must sort first"],
                 answer=1, explain="With `dummy`, `tail.next = node` works for the first node too. Return `dummy.next`."),
            dict(kind="mcq", q="List a is used up but b still has `7 -> 9`. What now?",
                 options=["Loop over b one node at a time", "Attach the whole rest: `tail.next = b`", "Return dummy", "Reverse b"],
                 answer=1, explain="b is already sorted and every value in it is at least as big as what we placed. One link attaches all of it."),
            dict(kind="fill", q="Fill in the attach step and the return.",
                 code="if a.val <= b.val:\n    tail.next = a\n    a = a.next\nelse:\n    tail.next = b\n    b = b.next\ntail = ___\n...\nreturn ___",
                 blanks=["tail.next", "dummy.next"], explain="Advance tail onto the node just attached, and return the node after the dummy."),
        ],
        mistake_hints={"wrong": "Did you return dummy instead of dummy.next? Did you attach the leftover list at the end?",
                       "AttributeError": "Loop with `while a and b`, so you never read .val on None."},
    ),
    dict(
        id="ll-middle",
        title="Halfway Car of the Train",
        difficulty="Easy",
        tags=["Linked List", "Fast and Slow Pointers"],
        statement="""A train is a linked list of car numbers. Return the **middle car and everything after it** (that is, return the middle node; the judge prints the list from there).

If there are two middle cars (an even count), return the second one.""",
        fn="middle_car",
        params=[("head", "Optional[ListNode]")],
        ret="Optional[ListNode]",
        examples=[
            dict(args=[[3, 1, 4, 1, 5]], explain="5 cars: the middle is the 3rd car (value 4), so the answer prints [4, 1, 5]."),
            dict(args=[[2, 7, 1, 8]], explain="4 cars: the two middles are 7 and 1. Return the second one, 1."),
        ],
        constraints=["1 <= number of nodes <= 100", "1 <= Node.val <= 100"],
        hints=[
            "Counting the nodes and then walking half way works in two passes. Can you do it in one?",
            "Use two pointers that move at different speeds.",
            "Move `slow` one step and `fast` two steps. When `fast` cannot move two steps any more, where is `slow`?",
        ],
        solution="""class Solution:
    def middle_car(self, head: Optional[ListNode]) -> Optional[ListNode]:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        return slow
""",
        walkthrough=[
            ["slow = fast = head", "Both start on the first car."],
            ["while fast and fast.next:", "fast needs a next node to jump two steps. Checking `fast` first avoids reading `.next` on None."],
            ["slow = slow.next", "One step."],
            ["fast = fast.next.next", "Two steps. After k loops slow has moved k and fast 2k."],
            ["return slow", "fast is at (or just past) the end, so slow is halfway. For an even count this lands on the second middle."],
        ],
        approach="Fast and slow pointers: fast moves twice as fast, so when it reaches the end slow is in the middle.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[1]], note="single node"),
            dict(args=[[1, 2]], note="two nodes, second middle"),
            dict(args=[[1, 2, 3]], note="three nodes"),
            dict(args=[[9, 9, 9, 9]], note="all the same, even length"),
            dict(args=[[1, 2, 3, 4, 5, 6]], note="even length"),
            dict(args=[list(range(1, 101))], note="longest allowed"),
            dict(args=[list(range(1, 100))], note="odd, near the limit"),
            dict(args=[[5, 4, 3, 2, 1, 6, 7]], note="seven nodes"),
        ],
        gen=lambda r: [ints(r, r.randint(1, 30), 1, 100)],
        brute="""class Solution:
    def middle_car(self, head):
        nodes = []
        while head:
            nodes.append(head)
            head = head.next
        return nodes[len(nodes) // 2]
""",
        guided=[
            dict(kind="mcq", q="slow moves 1 node per loop and fast moves 2. When fast reaches the end of the list, how far has slow gone?",
                 options=["The whole list", "Half the list", "A quarter", "It depends on the values"],
                 answer=1, explain="Same number of loops, half the speed: half the distance."),
            dict(kind="mcq", q="Why the loop condition `fast and fast.next`?",
                 options=["Style only", "fast.next.next needs both fast and fast.next to exist, or you get AttributeError on None", "To skip the head", "To find the first middle"],
                 answer=1, explain="If either is None, the two-step jump would read .next on None."),
            dict(kind="fill", q="Fill in the moves.",
                 code="slow = fast = head\nwhile fast and fast.next:\n    slow = ___\n    fast = ___\nreturn slow",
                 blanks=["slow.next", "fast.next.next"], explain="One step for slow, two steps for fast."),
        ],
        mistake_hints={"wrong": "For an even count return the SECOND middle. Start both pointers at head and loop while fast and fast.next.",
                       "AttributeError": "Check `fast and fast.next` before jumping two steps."},
    ),
    dict(
        id="ll-has-loop",
        title="Is the Playlist on Repeat?",
        difficulty="Easy",
        tags=["Linked List", "Fast and Slow Pointers"],
        statement="""A playlist is a linked list of song ids. Because of a bug, the last song might point back to an earlier song, making the playlist loop forever.

Return `True` if the list has a cycle (some node can be reached again by following `next`), otherwise `False`. Try to use O(1) extra memory.

**About the input:** the tests show the values and `pos`, the index the last node points back to (`-1` means no cycle). `pos` is only used by the judge to build the list. Your function receives just `head`.""",
        fn="has_loop",
        params=[("head", "Optional[ListNode]"), ("pos", "int")],
        ret="bool",
        adapter=CYCLE_ADAPTER,
        starter="""# Definition for singly-linked list (provided by the judge, no need to paste it):
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

class Solution:
    def has_loop(self, head: Optional[ListNode]) -> bool:

""",
        examples=[
            dict(args=[[3, 8, 1, 6], 1], explain="The last node (6) points back to index 1 (8): 3 -> 8 -> 1 -> 6 -> 8 -> 1 -> ..."),
            dict(args=[[3, 8, 1, 6], -1], explain="The list ends normally."),
            dict(args=[[5], 0], explain="A single node pointing to itself is a cycle."),
        ],
        constraints=["0 <= number of nodes <= 10^4", "-10^5 <= Node.val <= 10^5", "pos is -1 or a valid index"],
        hints=[
            "A set of nodes you have visited works, but uses O(n) memory.",
            "Imagine two runners on a track, one twice as fast. If the track is a loop, what happens?",
            "Move slow by 1 and fast by 2. If they are ever the same node (`is`), there is a cycle. If fast hits None, there is not.",
        ],
        solution="""class Solution:
    def has_loop(self, head: Optional[ListNode]) -> bool:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:
                return True
        return False
""",
        walkthrough=[
            ["slow = fast = head", "Two runners at the start."],
            ["while fast and fast.next:", "If fast can reach the end, there is no cycle. This condition also keeps fast.next.next safe."],
            ["slow = slow.next; fast = fast.next.next", "One step and two steps."],
            ["if slow is fast: return True", "`is` checks they are the same node object, not just equal values (values can repeat). Inside a loop fast closes the gap by one node per step, so it cannot jump over slow."],
            ["return False", "fast reached None: the list ends, so no cycle."],
        ],
        approach="Floyd's cycle detection (tortoise and hare): a pointer moving two steps per loop catches a pointer moving one step if and only if there is a cycle.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[], -1], note="empty list"),
            dict(args=[[1], -1], note="single node, no cycle"),
            dict(args=[[1, 2], 0], note="two nodes, tail points to head"),
            dict(args=[[1, 2], -1], note="two nodes, no cycle"),
            dict(args=[[1, 2, 3, 4, 5], 4], note="tail points to itself"),
            dict(args=[[7, 7, 7, 7], -1], note="repeated values but no cycle (compare nodes, not values)"),
            dict(args=[[7, 7, 7, 7], 2], note="repeated values with a cycle"),
            dict(args=[list(range(2000)), 0], note="long cycle back to the head"),
        ],
        gen=_gen_cycle,
        brute="""class Solution:
    def has_loop(self, head):
        seen = set()
        while head:
            if id(head) in seen:
                return True
            seen.add(id(head))
            head = head.next
        return False
""",
        mistake_hints={"wrong": "Compare nodes with `is`, not values with `==`. Lists can repeat values without having a cycle.",
                       "TLE": "Walking until None never ends on a cyclic list. Use a second, faster pointer.",
                       "AttributeError": "Loop while `fast and fast.next`."},
    ),
    dict(
        id="ll-mirror-check",
        title="Does the Chain Read the Same Backward?",
        difficulty="Easy",
        tags=["Linked List", "Fast and Slow Pointers"],
        statement="""Given the head of a linked list of digits, return `True` if the values read the same forward and backward, and `False` otherwise.

Follow up: can you do it with O(1) extra space?""",
        fn="reads_same_backward",
        params=[("head", "Optional[ListNode]")],
        ret="bool",
        examples=[
            dict(args=[[1, 2, 2, 1]], explain="Forward 1 2 2 1, backward 1 2 2 1."),
            dict(args=[[1, 2, 3]], explain="Backward it is 3 2 1."),
            dict(args=[[4, 0, 4]]),
        ],
        constraints=["1 <= number of nodes <= 10^5", "0 <= Node.val <= 9"],
        hints=[
            "Copying the values into a Python list and comparing with its reverse works in O(n) space.",
            "For O(1) space: you can't walk backward, but you can reverse half the list.",
            "Find the middle with slow and fast pointers, reverse the second half, then walk both halves together comparing values.",
        ],
        solution="""class Solution:
    def reads_same_backward(self, head: Optional[ListNode]) -> bool:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        prev = None
        while slow:
            nxt = slow.next
            slow.next = prev
            prev = slow
            slow = nxt
        left, right = head, prev
        while right:
            if left.val != right.val:
                return False
            left = left.next
            right = right.next
        return True
""",
        walkthrough=[
            ["slow = fast = head / while fast and fast.next: ...", "Fast and slow pointers. slow ends at the middle (the second middle for even length)."],
            ["prev = None / while slow: (reverse)", "Reverse the list starting at slow, using the standard save, flip, move steps. prev ends as the head of the reversed second half."],
            ["left, right = head, prev", "left walks the first half from the front, right walks the second half from the back end (thanks to the reversal)."],
            ["while right:", "The second half is never longer than the first, so stop when it runs out."],
            ["if left.val != right.val: return False", "A mismatch between the i-th from the front and the i-th from the back."],
            ["left = left.next; right = right.next", "Step both inward."],
            ["return True", "Every pair matched."],
        ],
        approach="Find the middle with fast and slow pointers, reverse the second half in place, then compare the two halves node by node. (In real code you might reverse it back afterwards to leave the input unchanged.)",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[7]], note="single node"),
            dict(args=[[1, 1]], note="two equal nodes"),
            dict(args=[[1, 2]], note="two different nodes"),
            dict(args=[[1, 0, 1]], note="odd length palindrome"),
            dict(args=[[1, 2, 1, 2]], note="even length, not a palindrome"),
            dict(args=[[3, 3, 3, 3, 3]], note="all the same"),
            dict(args=[[1, 2, 3, 2, 2]], note="only the second position breaks it"),
            dict(args=[[i % 10 for i in range(1000)] + [i % 10 for i in range(999, -1, -1)]], note="long even palindrome"),
        ],
        gen=_gen_pal,
        brute="""class Solution:
    def reads_same_backward(self, head):
        v = []
        while head:
            v.append(head.val)
            head = head.next
        return v == v[::-1]
""",
        mistake_hints={"wrong": "Compare until the reversed half runs out (while right). Also double check the reversal returns prev.",
                       "AttributeError": "Use `while fast and fast.next` to find the middle safely."},
    ),
    dict(
        id="ll-remove-from-end",
        title="Drop the N-th Stop From the End",
        difficulty="Medium",
        tags=["Linked List", "Two Pointers", "Dummy Node"],
        statement="""A bus route is a linked list of stops. Remove the `n`-th stop counting from the **end** (n = 1 is the last stop) and return the head of the updated route. Try to do it in one pass.""",
        fn="drop_from_end",
        params=[("head", "Optional[ListNode]"), ("n", "int")],
        ret="Optional[ListNode]",
        examples=[
            dict(args=[[10, 20, 30, 40, 50], 2], explain="The 2nd from the end is 40."),
            dict(args=[[10], 1], explain="Removing the only stop leaves an empty route."),
            dict(args=[[10, 20], 2], explain="The 2nd from the end is the head itself."),
        ],
        constraints=["1 <= number of nodes <= 30", "0 <= Node.val <= 100", "1 <= n <= number of nodes"],
        hints=[
            "To delete a node you need the node BEFORE it, so you can do `before.next = before.next.next`.",
            "The head may be the one removed. Which trick gives the head a node before it?",
            "Start two pointers at a dummy node. Move `lead` n steps ahead, then move both until `lead.next` is None. The other pointer is now just before the node to delete.",
        ],
        solution="""class Solution:
    def drop_from_end(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        lead = trail = dummy
        for _ in range(n):
            lead = lead.next
        while lead.next:
            lead = lead.next
            trail = trail.next
        trail.next = trail.next.next
        return dummy.next
""",
        walkthrough=[
            ["dummy = ListNode(0, head)", "A fake node before the head. If the head is the one removed, the dummy is its 'before' node."],
            ["lead = trail = dummy", "Both start at the dummy."],
            ["for _ in range(n): lead = lead.next", "Give lead a head start of n nodes. Now lead and trail are exactly n apart."],
            ["while lead.next: lead = lead.next; trail = trail.next", "Move both together, keeping the gap. Stop when lead is on the last node."],
            ["trail.next = trail.next.next", "lead is the last node, so trail is n + 1 from the end: right before the n-th from the end. Skip over it to delete it."],
            ["return dummy.next", "The real head, which changed if we removed the first node."],
        ],
        approach="Dummy node plus two pointers with a fixed gap of n. When the lead pointer reaches the last node, the trailing pointer sits right before the node to delete.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[1, 2], 1], note="remove the last of two"),
            dict(args=[[1, 2, 3], 3], note="remove the head"),
            dict(args=[[1, 2, 3], 1], note="remove the tail"),
            dict(args=[[5, 5, 5, 5], 2], note="all the same value"),
            dict(args=[[0, 1, 2, 3, 4, 5], 4], note="remove from the middle"),
            dict(args=[list(range(30)), 30], note="max length, remove head"),
            dict(args=[list(range(30)), 15], note="max length, middle"),
            dict(args=[[7, 8], 2], note="two nodes, remove head"),
        ],
        gen=_gen_nth,
        brute="""class Solution:
    def drop_from_end(self, head, n):
        v = []
        while head:
            v.append(head.val)
            head = head.next
        del v[len(v) - n]
        return build_list(v)
""",
        mistake_hints={"AttributeError": "Without a dummy node, removing the head breaks. Start both pointers at a dummy before head.",
                       "wrong": "Check the gap: after moving lead n steps from the dummy, loop while lead.next, then delete trail.next."},
    ),
    dict(
        id="ll-split-around",
        title="Low Values First",
        difficulty="Medium",
        tags=["Linked List", "Dummy Node"],
        statement="""Given a linked list and a value `x`, rearrange it so every node with a value **less than** `x` comes before every node with a value **greater than or equal to** `x`.

Keep the original relative order inside each of the two groups. Return the new head.""",
        fn="split_around",
        params=[("head", "Optional[ListNode]"), ("x", "int")],
        ret="Optional[ListNode]",
        examples=[
            dict(args=[[5, 1, 8, 3, 6, 2], 4], explain="Smaller than 4 in order: 1, 3, 2. The rest in order: 5, 8, 6."),
            dict(args=[[2, 1], 2]),
        ],
        constraints=["0 <= number of nodes <= 200", "-100 <= Node.val, x <= 100"],
        hints=[
            "Build two separate lists as you walk: one for small values, one for the rest.",
            "Each new list needs a starting point even before it has any nodes. Two dummy nodes.",
            "At the end, link the end of the small list to the start of the big list, and cut the big list's end with `.next = None`.",
        ],
        solution="""class Solution:
    def split_around(self, head: Optional[ListNode], x: int) -> Optional[ListNode]:
        small_dummy, big_dummy = ListNode(), ListNode()
        small, big = small_dummy, big_dummy
        node = head
        while node:
            if node.val < x:
                small.next = node
                small = small.next
            else:
                big.next = node
                big = big.next
            node = node.next
        big.next = None
        small.next = big_dummy.next
        return small_dummy.next
""",
        walkthrough=[
            ["small_dummy, big_dummy = ListNode(), ListNode()", "Two dummy heads, one for each group. They make 'attach to an empty list' the same as any other attach."],
            ["small, big = small_dummy, big_dummy", "Tails of the two lists being built."],
            ["if node.val < x: small.next = node; small = small.next", "Attach to the small list and move its tail."],
            ["else: big.next = node; big = big.next", "Attach to the big list."],
            ["node = node.next", "Continue with the original order, which keeps each group stable."],
            ["big.next = None", "The last big node may still point at an old node (maybe a small one), which would form a cycle. Cut it."],
            ["small.next = big_dummy.next", "Glue: the end of the small list points to the first real big node."],
            ["return small_dummy.next", "The first real small node, or the big list if there were no small values."],
        ],
        approach="Two dummy-headed lists, one for values below x and one for the rest. Walk once, attach each node to the right list, then join them and cut the end.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[], 0], note="empty list"),
            dict(args=[[1], 5], note="single small node"),
            dict(args=[[9], 5], note="single big node"),
            dict(args=[[1, 2, 3], 10], note="all smaller than x"),
            dict(args=[[4, 5, 6], 0], note="all at least x"),
            dict(args=[[3, 3, 3], 3], note="all equal to x (equal goes in the second group)"),
            dict(args=[[6, 1, 6, 1], 2], note="alternating, last node is small (needs the cut)"),
            dict(args=[[-3, 5, -8, 0], -1], note="negatives"),
        ],
        gen=_gen_split,
        brute="""class Solution:
    def split_around(self, head, x):
        v = []
        while head:
            v.append(head.val)
            head = head.next
        return build_list([a for a in v if a < x] + [a for a in v if a >= x])
""",
        mistake_hints={"TLE": "You likely made a cycle. Set big.next = None before joining the lists.",
                       "wrong": "Values equal to x go in the SECOND group, and each group keeps its original order."},
    ),
    dict(
        id="ll-drop-repeats",
        title="Keep Only One-Time Readings",
        difficulty="Medium",
        tags=["Linked List", "Dummy Node"],
        statement="""A sensor log is a linked list sorted ascending. Some readings repeat. Delete **every** node whose value appears more than once, so only values that appeared exactly once remain. Return the head of the result (still sorted).""",
        fn="keep_unique",
        params=[("head", "Optional[ListNode]")],
        ret="Optional[ListNode]",
        examples=[
            dict(args=[[1, 2, 2, 3, 4, 4, 5]], explain="2 and 4 repeat, so all their copies go."),
            dict(args=[[1, 1, 1, 2, 3]], explain="The head itself is removed."),
        ],
        constraints=["0 <= number of nodes <= 300", "-100 <= Node.val <= 100", "The list is sorted ascending."],
        hints=[
            "Because the list is sorted, copies of a value sit next to each other.",
            "The head can be deleted. Use a dummy node, and keep `prev`, the last node you are sure to keep.",
            "When `curr.val == curr.next.val`, skip forward past every node with that value, then link `prev.next` to the first node after them.",
        ],
        solution="""class Solution:
    def keep_unique(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        curr = head
        while curr:
            if curr.next and curr.next.val == curr.val:
                repeated = curr.val
                while curr and curr.val == repeated:
                    curr = curr.next
                prev.next = curr
            else:
                prev = curr
                curr = curr.next
        return dummy.next
""",
        walkthrough=[
            ["dummy = ListNode(0, head)", "The head might be a repeat, so give it a node before it."],
            ["prev = dummy", "prev is the last node we have decided to keep."],
            ["if curr.next and curr.next.val == curr.val:", "curr starts a run of repeats (sorted, so copies are adjacent)."],
            ["while curr and curr.val == repeated: curr = curr.next", "Skip the whole run."],
            ["prev.next = curr", "Link the last kept node past the run. Do not move prev yet: the new curr might start another run."],
            ["else: prev = curr; curr = curr.next", "curr is unique, so keep it and move on."],
            ["return dummy.next", "Real head after deletions."],
        ],
        approach="Dummy node plus a `prev` pointer to the last kept node. When a run of equal values starts, skip all of it and link `prev` past it; otherwise keep the node.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[]], note="empty list"),
            dict(args=[[1]], note="single node"),
            dict(args=[[1, 1]], note="only a repeated pair"),
            dict(args=[[2, 2, 2, 2]], note="all the same"),
            dict(args=[[1, 2, 3]], note="no repeats"),
            dict(args=[[1, 2, 3, 3]], note="repeat at the tail"),
            dict(args=[[1, 1, 2, 2, 3, 3]], note="back to back runs"),
            dict(args=[[-5, -5, 0, 7, 7, 8]], note="negatives"),
        ],
        gen=_gen_repeats,
        brute="""class Solution:
    def keep_unique(self, head):
        v = []
        while head:
            v.append(head.val)
            head = head.next
        return build_list([a for a in v if v.count(a) == 1])
""",
        mistake_hints={"wrong": "Remove ALL copies of a repeated value, not all but one. After skipping a run, do not advance prev.",
                       "AttributeError": "Check `curr.next` exists before reading curr.next.val."},
    ),
    dict(
        id="ll-rotate-right",
        title="Shift the Carousel",
        difficulty="Medium",
        tags=["Linked List"],
        statement="""A carousel is a linked list of horse numbers. Rotate it to the right by `k` places: each step moves the last node to the front. Return the new head.""",
        fn="shift_carousel",
        params=[("head", "Optional[ListNode]"), ("k", "int")],
        ret="Optional[ListNode]",
        examples=[
            dict(args=[[1, 2, 3, 4, 5], 2], explain="After 1 step: 5 1 2 3 4. After 2 steps: 4 5 1 2 3."),
            dict(args=[[0, 1, 2], 4], explain="Rotating 3 places gets back to the start, so 4 places is the same as 1."),
        ],
        constraints=["0 <= number of nodes <= 500", "-100 <= Node.val <= 100", "0 <= k <= 2 * 10^9"],
        hints=[
            "Doing k single moves is far too slow when k is two billion. What happens after n rotations?",
            "Only `k % n` matters. Then the last `k % n` nodes move to the front as one block.",
            "Find the length and the tail. The new tail is node number n - k - 1 (0-based). Cut after it and attach the old tail to the old head.",
        ],
        solution="""class Solution:
    def shift_carousel(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if not head or not head.next:
            return head
        length, tail = 1, head
        while tail.next:
            tail = tail.next
            length += 1
        k %= length
        if k == 0:
            return head
        new_tail = head
        for _ in range(length - k - 1):
            new_tail = new_tail.next
        new_head = new_tail.next
        new_tail.next = None
        tail.next = head
        return new_head
""",
        walkthrough=[
            ["if not head or not head.next: return head", "Zero or one node looks the same after any rotation."],
            ["length, tail = 1, head / while tail.next: ...", "Walk to the end to learn the length and keep a pointer to the last node."],
            ["k %= length", "Rotating by the length is a full circle. `%` (remainder) throws away full circles."],
            ["if k == 0: return head", "Nothing moves."],
            ["for _ in range(length - k - 1): new_tail = new_tail.next", "The last k nodes move to the front, so the node just before them becomes the tail. It is at 0-based index length - k - 1."],
            ["new_head = new_tail.next", "The first of the moved block."],
            ["new_tail.next = None", "Cut the list so it has an end."],
            ["tail.next = head", "Old tail now leads into the old head."],
            ["return new_head", "Head of the rotated list."],
        ],
        approach="Get the length and tail, reduce k with modulo, then cut the list before its last k nodes and attach the old tail to the old head.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[], 3], note="empty list"),
            dict(args=[[1], 99], note="single node"),
            dict(args=[[1, 2], 0], note="k is zero"),
            dict(args=[[1, 2, 3], 3], note="k equals the length"),
            dict(args=[[1, 2, 3], 1], note="move one node"),
            dict(args=[[1, 2, 3], 2000000000], note="huge k"),
            dict(args=[[4, 4, 4, 4], 2], note="all the same"),
            dict(args=[list(range(500)), 499], note="long list"),
        ],
        gen=_gen_rotate,
        brute="""class Solution:
    def shift_carousel(self, head, k):
        v = []
        while head:
            v.append(head.val)
            head = head.next
        if not v:
            return None
        k %= len(v)
        return build_list(v[len(v) - k:] + v[:len(v) - k])
""",
        mistake_hints={"TLE": "Reduce k with k % length first. Rotating one step at a time is too slow for huge k.",
                       "wrong": "The new tail is at index length - k - 1. Remember to set new_tail.next = None.",
                       "ZeroDivisionError": "Handle the empty list before computing k % length."},
    ),
    dict(
        id="ll-reverse-span",
        title="Reverse One Stretch of the Chain",
        difficulty="Medium",
        tags=["Linked List", "Dummy Node"],
        statement="""Given the head of a linked list and two positions `left <= right` (counted from 1), reverse only the nodes from position `left` to position `right`, and return the head. The rest of the list stays in place. Do it in one pass.""",
        fn="reverse_span",
        params=[("head", "Optional[ListNode]"), ("left", "int"), ("right", "int")],
        ret="Optional[ListNode]",
        examples=[
            dict(args=[[1, 2, 3, 4, 5], 2, 4], explain="Positions 2..4 hold 2, 3, 4. Reversed: 1 4 3 2 5."),
            dict(args=[[6], 1, 1]),
            dict(args=[[1, 2, 3], 1, 3], explain="The whole list, including the head."),
        ],
        constraints=["1 <= number of nodes <= 500", "-500 <= Node.val <= 500", "1 <= left <= right <= number of nodes"],
        hints=[
            "You need the node just before position `left` so you can reconnect the reversed part. What if left is 1?",
            "Use a dummy node, and walk `before` left - 1 steps from it.",
            "Reverse by moving nodes one at a time to the front of the stretch: take the node after `curr` and insert it right after `before`. Repeat right - left times.",
        ],
        solution="""class Solution:
    def reverse_span(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        before = dummy
        for _ in range(left - 1):
            before = before.next
        curr = before.next
        for _ in range(right - left):
            moved = curr.next
            curr.next = moved.next
            moved.next = before.next
            before.next = moved
        return dummy.next
""",
        walkthrough=[
            ["dummy = ListNode(0, head)", "If left is 1 the head changes. The dummy gives position 1 a node before it."],
            ["for _ in range(left - 1): before = before.next", "before is now the node right before the stretch."],
            ["curr = before.next", "The first node of the stretch. It will end up as the LAST node of the stretch and stays our anchor."],
            ["for _ in range(right - left):", "Each pass moves one node to the front of the stretch. right - left moves reverse it."],
            ["moved = curr.next", "The node right after curr, which we will move to the front."],
            ["curr.next = moved.next", "Unhook moved: curr now skips over it."],
            ["moved.next = before.next", "moved points to the current front of the stretch."],
            ["before.next = moved", "moved becomes the new front. Draw this once with 1 2 3 4 5, left 2, right 4: after one pass 1 3 2 4 5, after two 1 4 3 2 5."],
            ["return dummy.next", "Real head."],
        ],
        approach="Dummy node, walk to the node before the stretch, then repeatedly take the node after the stretch's first node and insert it at the front of the stretch. Each move is three pointer changes.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[1], 1, 1], note="single node"),
            dict(args=[[1, 2], 1, 2], note="two nodes, whole list"),
            dict(args=[[1, 2, 3], 2, 2], note="left equals right, nothing changes"),
            dict(args=[[1, 2, 3, 4], 3, 4], note="stretch at the tail"),
            dict(args=[[1, 2, 3, 4], 1, 2], note="stretch at the head"),
            dict(args=[[9, 9, 1, 9], 1, 4], note="repeated values"),
            dict(args=[[-1, -2, -3, -4, -5], 2, 5], note="negatives to the end"),
            dict(args=[list(range(500)), 100, 400], note="long list"),
        ],
        gen=_gen_span,
        brute="""class Solution:
    def reverse_span(self, head, left, right):
        v = []
        while head:
            v.append(head.val)
            head = head.next
        v[left - 1:right] = v[left - 1:right][::-1]
        return build_list(v)
""",
        mistake_hints={"wrong": "Walk before exactly left - 1 steps from the dummy, and do right - left moves.",
                       "AttributeError": "Start before at a dummy node, not head, so left = 1 works."},
    ),
    dict(
        id="ll-add-digits",
        title="Add Two Backward Numbers",
        difficulty="Medium",
        tags=["Linked List", "Math", "Dummy Node"],
        statement="""Two non-negative integers are stored as linked lists of digits in **reverse** order: the head holds the ones digit. For example 342 is stored as `2 -> 4 -> 3`.

Return their sum, stored the same way. Neither number has leading zeros except the number 0 itself.""",
        fn="add_backward",
        params=[("a", "Optional[ListNode]"), ("b", "Optional[ListNode]")],
        ret="Optional[ListNode]",
        examples=[
            dict(args=[[2, 4, 3], [5, 6, 4]], explain="342 + 465 = 807, stored as 7 -> 0 -> 8."),
            dict(args=[[9, 9], [1]], explain="99 + 1 = 100, stored as 0 -> 0 -> 1."),
            dict(args=[[0], [0]]),
        ],
        constraints=["1 <= length of each list <= 100", "0 <= Node.val <= 9"],
        hints=[
            "This is grade school addition from right to left, and the lists already start at the rightmost digit.",
            "Keep a `carry`. Each step adds a digit from each list (0 if that list ran out) plus the carry.",
            "Keep going while either list has nodes OR carry is not 0. Build the answer with a dummy node.",
        ],
        solution="""class Solution:
    def add_backward(self, a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()
        tail = dummy
        carry = 0
        while a or b or carry:
            total = carry
            if a:
                total += a.val
                a = a.next
            if b:
                total += b.val
                b = b.next
            carry, digit = divmod(total, 10)
            tail.next = ListNode(digit)
            tail = tail.next
        return dummy.next
""",
        walkthrough=[
            ["dummy = ListNode(); tail = dummy", "We are building a new list, so start with a dummy and a tail pointer."],
            ["carry = 0", "Nothing carried into the ones place."],
            ["while a or b or carry:", "Continue while there are digits left in either number, or a final carry (99 + 1 needs an extra digit)."],
            ["if a: total += a.val; a = a.next", "Add a's digit if a still has one. A shorter number acts as if padded with zeros."],
            ["carry, digit = divmod(total, 10)", "total is at most 9 + 9 + 1 = 19. `divmod(17, 10)` gives (1, 7): write 7, carry 1."],
            ["tail.next = ListNode(digit); tail = tail.next", "Append the digit to the answer."],
            ["return dummy.next", "The ones digit of the sum."],
        ],
        approach="Simulate column addition with a carry, building the result with a dummy node. Missing digits count as 0 and the loop continues while a carry remains.",
        complexity=["O(max(m, n))", "O(max(m, n)) for the output"],
        tests=[
            dict(args=[[0], [5]], note="adding zero"),
            dict(args=[[5], [5]], note="single digits that carry"),
            dict(args=[[9, 9, 9, 9], [9, 9]], note="long carry chain, different lengths"),
            dict(args=[[1], [9, 9, 9]], note="short plus long with carry"),
            dict(args=[[1, 2, 3], [4, 5, 6]], note="no carry at all"),
            dict(args=[[9] * 100, [1]], note="100 digit carry chain"),
            dict(args=[[0, 0, 1], [0, 0, 9]], note="carry only at the top"),
            dict(args=[[3, 7], [7, 2]], note="carry in the middle"),
        ],
        gen=_gen_digits,
        brute="""class Solution:
    def add_backward(self, a, b):
        def num(node):
            s = ''
            while node:
                s = str(node.val) + s
                node = node.next
            return int(s)
        return build_list([int(c) for c in str(num(a) + num(b))[::-1]])
""",
        mistake_hints={"wrong": "Do not forget the final carry: loop while a or b or carry.",
                       "AttributeError": "Only read a.val when a is not None; treat a missing digit as 0."},
    ),
    dict(
        id="ll-interleave",
        title="Fold the Line in Half",
        difficulty="Medium",
        tags=["Linked List", "Fast and Slow Pointers"],
        statement="""A line of people is a linked list `L0 -> L1 -> ... -> Ln`. Rearrange it in place into `L0 -> Ln -> L1 -> Ln-1 -> L2 -> Ln-2 -> ...` (first, last, second, second to last, and so on).

Change the links, not the values. Return nothing; the judge reads the list starting from the original head.""",
        fn="fold_line",
        params=[("head", "Optional[ListNode]")],
        ret="None",
        inplace=0,
        examples=[
            dict(args=[[1, 2, 3, 4]], explain="1, 4, 2, 3."),
            dict(args=[[1, 2, 3, 4, 5]], explain="1, 5, 2, 4, 3."),
        ],
        constraints=["0 <= number of nodes <= 5000", "1 <= Node.val <= 1000"],
        hints=[
            "You need the last node, then the second to last... A singly linked list can't walk backward. What if the second half were reversed?",
            "Three steps you already know: find the middle, reverse the second half, merge the two halves by alternating.",
            "Cut the list at the middle (`slow.next = None`) so the first half ends cleanly.",
        ],
        solution="""class Solution:
    def fold_line(self, head: Optional[ListNode]) -> None:
        if not head:
            return
        slow = fast = head
        while fast.next and fast.next.next:
            slow = slow.next
            fast = fast.next.next
        second = slow.next
        slow.next = None
        prev = None
        while second:
            nxt = second.next
            second.next = prev
            prev = second
            second = nxt
        first, second = head, prev
        while second:
            n1, n2 = first.next, second.next
            first.next = second
            second.next = n1
            first, second = n1, n2
""",
        walkthrough=[
            ["if not head: return", "Nothing to fold."],
            ["while fast.next and fast.next.next: ...", "Find the middle. This version stops slow at the FIRST middle, so the first half is the same size or one longer."],
            ["second = slow.next; slow.next = None", "Split into two lists. Cutting avoids a cycle later."],
            ["prev = None / while second: (reverse)", "Reverse the second half: 4 -> 5 becomes 5 -> 4."],
            ["first, second = head, prev", "Front of each half."],
            ["n1, n2 = first.next, second.next", "Save both next nodes before re-linking (the same save-first rule as reversal)."],
            ["first.next = second; second.next = n1", "Insert the back node between first and the old first.next."],
            ["first, second = n1, n2", "Move to the next pair. The loop stops when the (shorter) second half is used up."],
        ],
        approach="Find the middle, cut, reverse the second half, then weave the two halves together. Each step is O(n) and uses O(1) space.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[]], note="empty list"),
            dict(args=[[1]], note="single node"),
            dict(args=[[1, 2]], note="two nodes, unchanged"),
            dict(args=[[1, 2, 3]], note="three nodes"),
            dict(args=[[7, 7, 7, 7, 7, 7]], note="all equal values"),
            dict(args=[[1, 2, 3, 4, 5, 6, 7, 8]], note="even length"),
            dict(args=[list(range(1, 1001))], note="long list"),
            dict(args=[[10, 20, 30, 40, 50, 60, 70]], note="odd length"),
        ],
        gen=lambda r: [ints(r, r.randint(0, 20), 1, 1000)],
        brute="""class Solution:
    def fold_line(self, head):
        nodes = []
        while head:
            nodes.append(head)
            head = head.next
        i, j = 0, len(nodes) - 1
        order = []
        while i <= j:
            order.append(nodes[i])
            if i != j:
                order.append(nodes[j])
            i += 1
            j -= 1
        for x, y in zip(order, order[1:]):
            x.next = y
        if order:
            order[-1].next = None
""",
        mistake_hints={"TLE": "You probably made a cycle. Cut the first half with slow.next = None before reversing.",
                       "wrong": "Modify the list in place starting from the original head; the judge reads from head."},
    ),
    dict(
        id="ll-repeated-number",
        title="Find the Duplicate Ticket",
        difficulty="Medium",
        tags=["Fast and Slow Pointers", "Array", "Linked List"],
        statement="""`nums` holds `n + 1` ticket numbers, each between 1 and n. Since there are more tickets than possible numbers, at least one number repeats. Exactly one number repeats (it may appear two or more times). Return it.

Do not modify `nums`, and use only O(1) extra space.""",
        fn="duplicate_ticket",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[1, 3, 4, 2, 2]], explain="2 appears twice."),
            dict(args=[[3, 1, 3, 4, 2]]),
            dict(args=[[2, 2, 2]], explain="2 can appear more than twice."),
        ],
        constraints=["1 <= n <= 10^5", "len(nums) == n + 1", "1 <= nums[i] <= n", "Exactly one value repeats."],
        hints=[
            "A set finds it in O(n) space; sorting modifies the list. Neither is allowed.",
            "Treat each index as a node and `nums[i]` as its `next` pointer. Start at index 0. What does a repeated value do to this 'list'?",
            "Two indexes point to the same place, so the walk enters a cycle, and the cycle's entrance is the duplicate. Use Floyd: find a meeting point, then restart one pointer at the start and move both one step at a time.",
        ],
        solution="""class Solution:
    def duplicate_ticket(self, nums: List[int]) -> int:
        slow = fast = nums[0]
        while True:
            slow = nums[slow]
            fast = nums[nums[fast]]
            if slow == fast:
                break
        slow = nums[0]
        while slow != fast:
            slow = nums[slow]
            fast = nums[fast]
        return slow
""",
        walkthrough=[
            ["slow = fast = nums[0]", "Think of `i -> nums[i]` as a next pointer. Index 0 is the head (no value points to 0 because values are 1..n), and both pointers take their first step from it."],
            ["slow = nums[slow]; fast = nums[nums[fast]]", "One step and two steps, exactly like a linked list."],
            ["if slow == fast: break", "They met inside the cycle. Here positions are plain ints, so == is the right comparison."],
            ["slow = nums[0]", "Restart slow at the first step from the head."],
            ["while slow != fast: slow = nums[slow]; fast = nums[fast]", "Move both one step at a time. A known property of Floyd's algorithm: the distance from the head to the cycle entrance equals the distance from the meeting point to the entrance (going around). So they meet at the entrance."],
            ["return slow", "The cycle entrance is the value two different indexes point to: the duplicate."],
        ],
        approach="Read the array as a linked list where index i points to nums[i]. The duplicate value is where two arrows enter the same node, the start of a cycle. Floyd's algorithm finds it with O(1) space.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[1, 1]], note="smallest case"),
            dict(args=[[1, 1, 2]], note="duplicate is 1"),
            dict(args=[[2, 1, 2]], note="duplicate at the ends"),
            dict(args=[[3, 3, 3, 3]], note="one value fills everything"),
            dict(args=[[1, 2, 3, 4, 4]], note="duplicate is n"),
            dict(args=[[4, 3, 1, 4, 2]], note="duplicate points to itself loop"),
            dict(args=[list(range(1, 1001)) + [500]], note="long list"),
            dict(args=[[2, 5, 9, 6, 9, 3, 8, 9, 7, 1]], note="value repeated three times"),
        ],
        gen=_gen_dup,
        brute="""class Solution:
    def duplicate_ticket(self, nums):
        seen = set()
        for x in nums:
            if x in seen:
                return x
            seen.add(x)
""",
        mistake_hints={"wrong": "Phase two must restart slow from nums[0] (the same place both started) and move BOTH pointers one step.",
                       "TLE": "Make sure phase one moves fast two steps: fast = nums[nums[fast]]."},
    ),
    dict(
        id="ll-clone-random",
        title="Clone a List With Shortcut Links",
        difficulty="Medium",
        tags=["Linked List", "Hash Map"],
        statement="""Each node of this linked list has `val`, `next`, and an extra pointer `random` that points to any node in the list or to `None`.

Return a **deep copy**: brand new nodes with the same values, where the copies' `next` and `random` pointers point to the matching **copies**, never to original nodes. Do not change the original list.

**Input and output format:** the list is written as `[[val, random_index], ...]`, where `random_index` is the 0-based position the node's random points to, or `None`.""",
        fn="clone_list",
        params=[("head", "Optional[Node]")],
        ret="Optional[Node]",
        adapter=RANDOM_ADAPTER,
        examples=[
            dict(args=[[[7, None], [13, 0], [11, 4], [10, 2], [1, 0]]], explain="Node 13's random points to node 7 (index 0), and so on. The copy has the same shape."),
            dict(args=[[[1, 1], [2, 1]]], explain="The second node's random points to itself."),
            dict(args=[[]]),
        ],
        constraints=["0 <= number of nodes <= 1000", "-10^4 <= Node.val <= 10^4", "random is None or points to a node in the list"],
        hints=[
            "Creating copies along `next` is easy. The hard part: when you copy a node, its random target may not be copied yet.",
            "Do it in two passes. First make a copy of every node and remember which copy belongs to which original.",
            "A dictionary `original -> copy`. Second pass: `copy.next = copies[orig.next]`, `copy.random = copies[orig.random]` (careful with None).",
        ],
        solution="""class Solution:
    def clone_list(self, head: Optional[Node]) -> Optional[Node]:
        if head is None:
            return None
        copies = {}
        node = head
        while node:
            copies[node] = Node(node.val)
            node = node.next
        node = head
        while node:
            copies[node].next = copies.get(node.next)
            copies[node].random = copies.get(node.random)
            node = node.next
        return copies[head]
""",
        walkthrough=[
            ["if head is None: return None", "An empty list copies to an empty list."],
            ["copies = {}", "Maps each ORIGINAL node object to its copy. Node objects can be dictionary keys (they hash by identity)."],
            ["while node: copies[node] = Node(node.val)", "Pass 1: make a fresh node for every original. Pointers are left empty for now, because their targets might not exist yet."],
            ["copies[node].next = copies.get(node.next)", "Pass 2: the copy's next is the copy of the original's next. `.get(None)` returns None, which handles the last node."],
            ["copies[node].random = copies.get(node.random)", "Same for random: point at the matching copy, never at the original."],
            ["return copies[head]", "The copy of the head is the head of the new list."],
        ],
        approach="Two passes with a hash map from original node to copy. Pass one creates all copies, pass two wires their `next` and `random` through the map. (An O(1) space trick interleaves each copy right after its original, but the map is clearer and fine in interviews.)",
        complexity=["O(n)", "O(n)"],
        tests=[
            dict(args=[[[5, None]]], note="single node, no random"),
            dict(args=[[[5, 0]]], note="single node pointing to itself"),
            dict(args=[[[1, None], [2, None], [3, None]]], note="no random pointers at all"),
            dict(args=[[[1, 2], [2, 2], [3, 2]]], note="every random points to the tail"),
            dict(args=[[[4, 0], [4, 0], [4, 0]]], note="duplicate values (match by node, not by value)"),
            dict(args=[[[-1, 1], [-2, 0]]], note="randoms point at each other"),
            dict(args=[[[i, (i * 7) % 50] for i in range(50)]], note="longer list"),
            dict(args=[[[9, None], [8, 0], [7, 1], [6, 2]]], note="each random points backward"),
        ],
        gen=_gen_random_list,
        brute="""class Solution:
    def clone_list(self, head):
        if head is None:
            return None
        node = head
        while node:
            node.next = Node(node.val, next=node.next)
            node = node.next.next
        node = head
        while node:
            node.next.random = node.random.next if node.random else None
            node = node.next.next
        new_head = head.next
        node = head
        while node:
            copy = node.next
            node.next = copy.next
            copy.next = copy.next.next if copy.next else None
            node = node.next
        return new_head
""",
        mistake_hints={"wrong": "Make sure each copy's random points to a COPY. Map original -> copy and wire random through the map.",
                       "ValueError": "The judge found your copy reusing or pointing into the original list. Create new Node objects for every node.",
                       "KeyError": "Use copies.get(node.random) so a None random does not crash."},
    ),
    dict(
        id="ll-recent-cache",
        title="Least Recently Used Cache",
        difficulty="Medium",
        tags=["Linked List", "Hash Map", "Design"],
        statement="""Design a cache `RecentCache` with a fixed capacity that evicts the **least recently used** key when full.

- `RecentCache(capacity)` creates an empty cache that holds at most `capacity` keys.
- `get(key)` returns the value for `key`, or `-1` if it is not in the cache. A successful get counts as a **use** of that key.
- `put(key, value)` inserts or updates the key, which also counts as a use. If this makes the cache hold more than `capacity` keys, remove the key that was used longest ago. Returns nothing.

Both operations must run in O(1) average time.

Input format: the first list holds method names, the second their arguments. Output lists each return value (`None` for the constructor and `put`).""",
        design="RecentCache",
        starter="""class RecentCache:

    def __init__(self, capacity: int):


    def get(self, key: int) -> int:


    def put(self, key: int, value: int) -> None:

""",
        examples=[
            dict(args=[["RecentCache", "put", "put", "get", "put", "get", "get", "get"],
                       [[2], [1, 10], [2, 20], [1], [3, 30], [2], [1], [3]]],
                 explain="After get(1), key 2 is the least recently used. put(3) evicts 2, so get(2) is -1."),
            dict(args=[["RecentCache", "put", "put", "get"], [[1], [5, 1], [5, 2], [5]]],
                 explain="Updating an existing key does not evict anything."),
        ],
        constraints=["1 <= capacity <= 3000", "0 <= key <= 10^4", "0 <= value <= 10^5", "At most 2 * 10^5 calls"],
        hints=[
            "A dict gives O(1) lookup, but which key is the oldest? Scanning for it is O(n).",
            "Keep keys in order of use, most recent at one end. You need to move a key from the middle to the end in O(1).",
            "A doubly linked list (each node has prev and next) can unlink a node in O(1) if you have a reference to it. Store the node in the dict: key -> node. Use two sentinel nodes, head and tail, to avoid edge cases.",
        ],
        solution="""class Entry:
    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class RecentCache:

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.where = {}
        self.head = Entry()
        self.tail = Entry()
        self.head.next = self.tail
        self.tail.prev = self.head

    def _unlink(self, e):
        e.prev.next = e.next
        e.next.prev = e.prev

    def _push_front(self, e):
        e.prev = self.head
        e.next = self.head.next
        self.head.next.prev = e
        self.head.next = e

    def get(self, key: int) -> int:
        if key not in self.where:
            return -1
        e = self.where[key]
        self._unlink(e)
        self._push_front(e)
        return e.value

    def put(self, key: int, value: int) -> None:
        if key in self.where:
            self._unlink(self.where[key])
        e = Entry(key, value)
        self.where[key] = e
        self._push_front(e)
        if len(self.where) > self.capacity:
            oldest = self.tail.prev
            self._unlink(oldest)
            del self.where[oldest.key]
""",
        walkthrough=[
            ["class Entry: key, value, prev, next", "A node of a DOUBLY linked list: it knows both neighbors, so it can remove itself in O(1). It stores its key so we can delete it from the dict on eviction."],
            ["self.where = {}", "key -> Entry. O(1) to find a key's node."],
            ["self.head = Entry(); self.tail = Entry(); link them", "Two sentinel (dummy) nodes. Real entries always sit between them, so unlink and insert never deal with None. Most recent is right after head, oldest right before tail."],
            ["_unlink: e.prev.next = e.next; e.next.prev = e.prev", "Make the neighbors skip e. Two arrow changes."],
            ["_push_front: four links", "Insert e right after head: set e's own arrows first, then point the neighbors at e."],
            ["get: if key missing return -1", "Not cached."],
            ["get: _unlink(e); _push_front(e); return e.value", "Mark as most recently used by moving it to the front."],
            ["put: if key in self.where: _unlink(old)", "Updating a key: remove its old node (the dict entry is overwritten next)."],
            ["e = Entry(key, value); self.where[key] = e; self._push_front(e)", "Insert as the most recent."],
            ["if len(self.where) > self.capacity: evict self.tail.prev", "Over capacity: the node before the tail sentinel is the least recently used. Unlink it and delete its key from the dict."],
        ],
        approach="A hash map from key to node plus a doubly linked list ordered by recency, with sentinel head and tail nodes. Every operation is a dict lookup plus a constant number of pointer changes. (Python's `OrderedDict` with `move_to_end` does the same thing, and is fine to mention.)",
        complexity=["O(1) per operation", "O(capacity)"],
        tests=[
            dict(args=[["RecentCache", "get"], [[1], [3]]], note="get on an empty cache"),
            dict(args=[["RecentCache", "put", "put", "get", "get"], [[1], [1, 1], [2, 2], [1], [2]]], note="capacity 1 evicts immediately"),
            dict(args=[["RecentCache", "put", "put", "put", "get", "get", "get"], [[2], [1, 1], [2, 2], [3, 3], [1], [2], [3]]], note="no gets, oldest put is evicted"),
            dict(args=[["RecentCache", "put", "put", "put", "put", "get", "get"], [[2], [1, 1], [2, 2], [1, 9], [3, 3], [1], [2]]], note="updating a key counts as a use"),
            dict(args=[["RecentCache", "put", "get", "put", "get"], [[2], [0, 0], [0], [0, 7], [0]]], note="key 0 and value 0, then overwrite"),
            dict(args=[["RecentCache", "put", "put", "get", "put", "get"], [[2], [1, 1], [2, 2], [9], [3, 3], [1]]], note="a missed get does not count as a use"),
        ],
        gen=_gen_cache,
        brute="""class RecentCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.items = []

    def get(self, key):
        for i, (k, v) in enumerate(self.items):
            if k == key:
                self.items.append(self.items.pop(i))
                return v
        return -1

    def put(self, key, value):
        self.items = [(k, v) for k, v in self.items if k != key]
        self.items.append((key, value))
        if len(self.items) > self.cap:
            self.items.pop(0)
""",
        mistake_hints={"wrong": "Both get (when found) and put must mark the key as most recently used. Evict only when the size goes OVER capacity.",
                       "TLE": "Finding the oldest key by scanning is O(n). Keep keys ordered by recency in a doubly linked list.",
                       "KeyError": "Store the key in each node so you can delete it from the dict when you evict."},
    ),
    dict(
        id="ll-merge-many",
        title="Merge Many Sorted Feeds",
        difficulty="Hard",
        tags=["Linked List", "Heap", "Divide and Conquer"],
        statement="""You receive `k` news feeds, each a linked list of timestamps sorted ascending. Merge all of them into one sorted linked list and return its head.""",
        fn="merge_feeds",
        params=[("lists", "List[Optional[ListNode]]")],
        ret="Optional[ListNode]",
        examples=[
            dict(args=[[[1, 4, 5], [1, 3, 4], [2, 6]]], explain="All values in order: 1 1 2 3 4 4 5 6."),
            dict(args=[[]], explain="No feeds at all."),
            dict(args=[[[], [3]]]),
        ],
        constraints=["0 <= k <= 1000", "0 <= length of each list <= 500", "-10^4 <= Node.val <= 10^4", "Total nodes at most 10^4"],
        hints=[
            "Merging the lists one after another works but can be O(k * N). Can you always pick the smallest front node quickly?",
            "At any time, the next node of the answer is the smallest among the k front nodes.",
            "Keep the front nodes in a min-heap (`heapq`). Pop the smallest, attach it, push its next. Put an index in each heap entry so Python never has to compare two ListNode objects.",
        ],
        solution="""class Solution:
    def merge_feeds(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        heap = []
        for i, node in enumerate(lists):
            if node:
                heapq.heappush(heap, (node.val, i, node))
        dummy = ListNode()
        tail = dummy
        while heap:
            val, i, node = heapq.heappop(heap)
            tail.next = node
            tail = node
            if node.next:
                heapq.heappush(heap, (node.next.val, i, node.next))
        return dummy.next
""",
        walkthrough=[
            ["heap = []", "A min-heap: a structure where the smallest item can be removed in O(log k). Python's `heapq` works on a plain list."],
            ["heapq.heappush(heap, (node.val, i, node))", "Push each list's front node. Tuples compare item by item: by value first, then by list index i. Because i is unique among entries in the heap, Python never needs to compare the ListNode objects (which would raise TypeError)."],
            ["dummy = ListNode(); tail = dummy", "We build the answer, so use a dummy and a tail."],
            ["val, i, node = heapq.heappop(heap)", "The smallest front node among all lists."],
            ["tail.next = node; tail = node", "Attach it to the answer."],
            ["if node.next: heapq.heappush(heap, (node.next.val, i, node.next))", "That list's next node becomes its new front."],
            ["return dummy.next", "Merged head (None if every list was empty)."],
        ],
        approach="Keep one front node per list in a min-heap keyed by value. Repeatedly pop the smallest, attach it, and push that list's next node. Each of the N nodes is pushed and popped once at O(log k) cost.",
        complexity=["O(N log k)", "O(k)"],
        tests=[
            dict(args=[[[]]], note="one empty list"),
            dict(args=[[[], [], []]], note="several empty lists"),
            dict(args=[[[5]]], note="one list with one node"),
            dict(args=[[[1, 1], [1, 1], [1]]], note="all equal values (ties in the heap)"),
            dict(args=[[[1, 2, 3], [4, 5, 6], [7, 8, 9]]], note="already in order list by list"),
            dict(args=[[[7, 8, 9], [1, 2, 3]]], note="reverse order of lists"),
            dict(args=[[[-10, 0, 10], [-5, 5], [-20]]], note="negatives"),
            dict(args=[[[i] for i in range(200, 0, -1)]], note="many single-node lists"),
        ],
        gen=_gen_many,
        brute="""class Solution:
    def merge_feeds(self, lists):
        vals = []
        for node in lists:
            while node:
                vals.append(node.val)
                node = node.next
        return build_list(sorted(vals))
""",
        mistake_hints={"TypeError": "Two heap entries had the same value and Python tried to compare ListNode objects. Put a unique tie-breaker (the list index) before the node in the tuple.",
                       "TLE": "Merging lists one at a time can be slow. Use a heap of front nodes."},
    ),
    dict(
        id="ll-reverse-groups",
        title="Reverse Every Block of K",
        difficulty="Hard",
        tags=["Linked List", "Dummy Node"],
        statement="""Given the head of a linked list and a positive integer `k`, reverse the nodes in each consecutive block of `k` nodes. If the last block has fewer than `k` nodes, leave it as it is. Change links, not values, and use O(1) extra space. Return the new head.""",
        fn="reverse_blocks",
        params=[("head", "Optional[ListNode]"), ("k", "int")],
        ret="Optional[ListNode]",
        examples=[
            dict(args=[[1, 2, 3, 4, 5], 2], explain="Blocks [1, 2] [3, 4] [5]. The last block is short, so: 2 1 4 3 5."),
            dict(args=[[1, 2, 3, 4, 5], 3], explain="Blocks [1, 2, 3] [4, 5]: 3 2 1 4 5."),
        ],
        constraints=["1 <= k <= number of nodes <= 5000", "0 <= Node.val <= 1000"],
        hints=[
            "Handle one block at a time. Before reversing a block, check that it really has k nodes.",
            "Keep `group_prev`, the node right before the current block (start it at a dummy). Find the block's k-th node by walking k steps.",
            "Reverse the block with the usual prev/curr loop, but start `prev` at the node AFTER the block so the reversed block's tail connects to the rest. Then reconnect `group_prev.next` to the old k-th node.",
        ],
        solution="""class Solution:
    def reverse_blocks(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        group_prev = dummy
        while True:
            kth = group_prev
            for _ in range(k):
                kth = kth.next
                if kth is None:
                    return dummy.next
            group_next = kth.next
            prev, curr = group_next, group_prev.next
            while curr is not group_next:
                nxt = curr.next
                curr.next = prev
                prev = curr
                curr = nxt
            first = group_prev.next
            group_prev.next = kth
            group_prev = first
""",
        walkthrough=[
            ["dummy = ListNode(0, head); group_prev = dummy", "group_prev is the node right before the block we are about to reverse. For the first block that is the dummy."],
            ["kth = group_prev; for _ in range(k): kth = kth.next", "Walk k steps to the last node of this block."],
            ["if kth is None: return dummy.next", "Fewer than k nodes left: leave them and finish."],
            ["group_next = kth.next", "The first node after the block. We must not lose it."],
            ["prev, curr = group_next, group_prev.next", "The usual reversal, except prev starts at group_next instead of None. That way the block's first node, once flipped, points to the rest of the list automatically."],
            ["while curr is not group_next: save, flip, move", "Reverse exactly the k nodes of this block."],
            ["first = group_prev.next", "Before reconnecting, remember the block's old first node. After reversal it is the block's LAST node."],
            ["group_prev.next = kth", "The node before the block now points to the old k-th node, the block's new front."],
            ["group_prev = first", "The old first node is right before the next block. Repeat."],
        ],
        approach="Dummy node, then process blocks: find the k-th node (stop if missing), reverse the block with `prev` starting at the node after it, and reattach the block between `group_prev` and the rest. Draw one block on paper before coding this.",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[1], 1], note="single node"),
            dict(args=[[1, 2, 3], 1], note="k = 1 changes nothing"),
            dict(args=[[1, 2, 3], 3], note="k equals the length"),
            dict(args=[[1, 2], 2], note="exactly one block of two"),
            dict(args=[[1, 2, 3, 4, 5, 6], 2], note="every block full"),
            dict(args=[[1, 2, 3, 4, 5, 6, 7], 3], note="one leftover node"),
            dict(args=[[4, 4, 4, 4, 4], 2], note="equal values"),
            dict(args=[list(range(1000)), 7], note="long list"),
        ],
        gen=_gen_groups,
        brute="""class Solution:
    def reverse_blocks(self, head, k):
        v = []
        while head:
            v.append(head.val)
            head = head.next
        out = []
        for i in range(0, len(v), k):
            block = v[i:i + k]
            out += block[::-1] if len(block) == k else block
        return build_list(out)
""",
        mistake_hints={"wrong": "Check the block has k nodes BEFORE reversing it, and leave a short last block alone.",
                       "TLE": "After reversing, move group_prev to the block's old first node; otherwise you reprocess the same block forever.",
                       "AttributeError": "Stop as soon as kth becomes None while counting k steps."},
    ),
]


# ---------- Second pass: "Learn this problem" walkthroughs and guided steps for every problem ----------

LEARN = {
    "ll-reverse": dict(
        restate="""You get the first node (head) of a chain of nodes. Flip the chain so it runs the other way, and give back the new first node.

Tiny example: `4 -> 8 -> 15 -> 16` becomes `16 -> 15 -> 8 -> 4`, so you return the node holding 16.""",
        brute="""Copy the values into a Python list, reverse it, and build brand new nodes:

```python
class Solution:
    def reverse_route(self, head: Optional[ListNode]) -> Optional[ListNode]:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next

        # build brand new nodes in reverse order
        dummy = ListNode()
        tail = dummy
        for v in reversed(vals):
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next
```

This is O(n) time, which is already optimal, but it uses **O(n) extra space** for the copy and new nodes. Interviewers expect the in-place version that only re-points arrows, with O(1) extra space.""",
        insight="""Reversing = making every `next` arrow point backward. Walk the list once; at each node flip one arrow. The danger is losing the rest of the list when you overwrite `curr.next`, so you **save it first**. This is the first block of the lesson's template: `prev`, `curr`, `nxt`, in the order save, flip, move.""",
        trace="""Example 1: `4 -> 8 -> 15 -> 16`.

| step | prev | curr | nxt (saved) | arrow flipped | reversed part |
|---|---|---|---|---|---|
| start | None | 4 | - | - | (empty) |
| 1 | 4 | 8 | 8 | 4 -> None | 4 |
| 2 | 8 | 15 | 15 | 8 -> 4 | 8 -> 4 |
| 3 | 15 | 16 | 16 | 15 -> 8 | 15 -> 8 -> 4 |
| 4 | 16 | None | None | 16 -> 15 | 16 -> 15 -> 8 -> 4 |

curr is None, so return prev (16).""",
        chunks=[
            dict(code="""class Solution:
    def reverse_route(self, head: Optional[ListNode]) -> Optional[ListNode]:
        prev = None
        curr = head""",
                 explain="""**Set up two pointers.** `prev` is the head of the part already reversed, empty at first, so `None`. That is also exactly what the old head must point to once it becomes the tail. `curr` is the node we are about to flip."""),
            dict(code="""        while curr:
            nxt = curr.next""",
                 explain="""**Loop and save.** `while curr` runs until we walk off the end. Before changing anything, save `curr.next` in `nxt`: it is our only way to reach the rest of the list."""),
            dict(code="""            curr.next = prev""",
                 explain="""**Flip one arrow.** The current node now points backward, to the reversed part."""),
            dict(code="""            prev = curr
            curr = nxt""",
                 explain="""**Move forward.** The reversed part now starts at `curr`, and we step into the saved rest. Order matters: update `prev` before `curr`, or you lose the node you just flipped."""),
            dict(code="""        return prev""",
                 explain="""**New head.** When `curr` is None, `prev` is the last node we flipped, which is the old tail and the new head. Returning `head` would be a bug: it is now the tail."""),
        ],
    ),
    "ll-merge-two": dict(
        restate="""Two chains of nodes, each sorted small to large. Combine them into one sorted chain by re-linking the nodes you already have, and return its first node.

Tiny example: `1 -> 4 -> 9` and `2 -> 3 -> 10` become `1 -> 2 -> 3 -> 4 -> 9 -> 10`.""",
        brute="""Collect every value, sort, and build a new list:

```python
class Solution:
    def merge_queues(self, a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
        vals = []
        for node in (a, b):
            while node:
                vals.append(node.val)
                node = node.next
        vals.sort()

        dummy = ListNode()
        tail = dummy
        for v in vals:
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next
```

That is **O((m + n) log(m + n))** time and O(m + n) extra space, and it throws away the fact that both lists are already sorted. The merge below is O(m + n) time and O(1) extra space.""",
        insight="""The next node of the answer is always the **smaller of the two front nodes**, because each list is sorted. So repeatedly take the smaller front and attach it to the end of the answer.

The first attach is awkward (the answer is empty). That is the **dummy node trick** from the lesson: start with a fake node, keep a `tail` pointer, and return `dummy.next`.""",
        trace="""Example 1: a = `1 4 9`, b = `2 3 10`.

| step | a front | b front | take | answer so far |
|---|---|---|---|---|
| 1 | 1 | 2 | 1 (from a) | 1 |
| 2 | 4 | 2 | 2 (from b) | 1 2 |
| 3 | 4 | 3 | 3 (from b) | 1 2 3 |
| 4 | 4 | 10 | 4 (from a) | 1 2 3 4 |
| 5 | 9 | 10 | 9 (from a) | 1 2 3 4 9 |
| 6 | None | 10 | loop ends: attach rest of b | 1 2 3 4 9 10 |""",
        chunks=[
            dict(code="""class Solution:
    def merge_queues(self, a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()
        tail = dummy""",
                 explain="""**Dummy and tail.** `dummy` is a fake node that sits before the answer, so attaching the first real node works like any other attach. `tail` always points to the last node of the answer so far."""),
            dict(code="""        while a and b:
            if a.val <= b.val:
                tail.next = a
                a = a.next
            else:
                tail.next = b
                b = b.next""",
                 explain="""**Pick the smaller front.** While both lists have nodes, attach the smaller front node and advance that list. Using `<=` takes from `a` on ties, which keeps equal values in their original order (called a 'stable' merge)."""),
            dict(code="""            tail = tail.next""",
                 explain="""**Move the tail** onto the node we just attached, so the next attach goes after it."""),
            dict(code="""        tail.next = a if a else b
        return dummy.next""",
                 explain="""**Attach the leftovers and return.** One list is empty now; the other is sorted and all its values are at least as big as everything placed, so one link attaches all of it. Return `dummy.next`, the real head (None if both inputs were empty)."""),
        ],
    ),
    "ll-middle": dict(
        restate="""Given the first node of a chain, return the middle node (the judge prints from there to the end). For an even count, return the second of the two middle nodes.

Tiny example: `3 1 4 1 5` has 5 nodes; the 3rd one (value 4) is the middle, so the output is `[4, 1, 5]`.""",
        brute="""Two passes: count the nodes, then walk half way:

```python
class Solution:
    def middle_car(self, head: Optional[ListNode]) -> Optional[ListNode]:
        n = 0
        node = head
        while node:  # pass 1: count the nodes
            n += 1
            node = node.next
        node = head
        for _ in range(n // 2):  # pass 2: walk half way
            node = node.next
        return node
```

This is already **O(n)** time and O(1) space, so it is a fine answer. The fast and slow version does it in a single pass and is the pattern interviewers want to see, because it reappears in cycle detection and palindrome checks.""",
        insight="""Two pointers at different speeds: `slow` moves 1 step, `fast` moves 2. After k loops, slow has gone k steps and fast 2k. When fast hits the end, slow is half way. This is the **fast and slow pointers** template from the lesson.""",
        trace="""Example 1: `3 1 4 1 5`.

| step | slow | fast | can fast jump two? |
|---|---|---|---|
| start | 3 (1st) | 3 (1st) | yes |
| 1 | 1 (2nd) | 4 (3rd) | yes |
| 2 | 4 (3rd) | 5 (5th) | no, fast.next is None |

Return slow, the node with value 4.""",
        chunks=[
            dict(code="""class Solution:
    def middle_car(self, head: Optional[ListNode]) -> Optional[ListNode]:
        slow = fast = head""",
                 explain="""**Both start at the head.** `slow = fast = head` sets both names to the same node."""),
            dict(code="""        while fast and fast.next:""",
                 explain="""**Can fast jump two?** It needs both `fast` and `fast.next` to exist. Checking `fast` first matters: if `fast` is None, Python stops evaluating (short circuit) and never reads `None.next`."""),
            dict(code="""            slow = slow.next
            fast = fast.next.next""",
                 explain="""**Move at different speeds.** One step for slow, two for fast."""),
            dict(code="""        return slow""",
                 explain="""**slow is the middle.** With an even count, fast ends at None (one past the last node), which leaves slow on the second middle, as required."""),
        ],
    ),
    "ll-has-loop": dict(
        restate="""Given the head of a chain, say whether following `next` ever comes back to a node you already visited (a loop). Return True or False.

Tiny example: `3 -> 8 -> 1 -> 6 -> (back to 8)` loops forever, so True. `3 -> 8 -> 1 -> 6 -> None` ends, so False.""",
        brute="""Remember every node you visit in a set; if you see one again, there is a loop:

```python
class Solution:
    def has_loop(self, head: Optional[ListNode]) -> bool:
        seen = set()
        while head:
            if head in seen:  # the same node again, not just the same value
                return True
            seen.add(head)
            head = head.next
        return False
```

This is O(n) time, but **O(n) extra memory** (up to 10^4 nodes stored). The follow up asks for O(1) memory.""",
        insight="""Think of two runners on a track. If the track is a loop, the faster runner eventually laps the slower one and they meet. If the track has an end, the fast runner reaches it. This is the **fast and slow pointers** template: fast moves 2, slow moves 1. Inside a loop fast gains one node per step, so it cannot jump over slow; they must land on the same node.""",
        trace="""Example 1: `3 -> 8 -> 1 -> 6 -> back to 8`.

| step | slow | fast | same node? |
|---|---|---|---|
| start | 3 | 3 | (start, not checked) |
| 1 | 8 | 1 | no |
| 2 | 1 | 8 (6 then back to 8) | no |
| 3 | 6 | 6 (1 then 6) | yes: return True |""",
        chunks=[
            dict(code="""class Solution:
    def has_loop(self, head: Optional[ListNode]) -> bool:
        slow = fast = head""",
                 explain="""**Two runners at the start.**"""),
            dict(code="""        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next""",
                 explain="""**Run.** If fast can always take two steps, keep going. If it ever cannot, the list has an end. Slow moves one step, fast two."""),
            dict(code="""            if slow is fast:
                return True""",
                 explain="""**Did they meet?** `is` checks they are the same node object. Do not compare values with `==`: different nodes can hold equal values without any loop."""),
            dict(code="""        return False""",
                 explain="""**fast reached the end**, so the list ends and there is no loop."""),
        ],
    ),
    "ll-mirror-check": dict(
        restate="""A chain of digits. Does it read the same forward and backward? Return True or False.

Tiny example: `1 2 2 1` reads the same backward, so True. `1 2 3` backward is `3 2 1`, so False.""",
        brute="""Copy the values into a Python list and compare it with its reverse:

```python
class Solution:
    def reads_same_backward(self, head: Optional[ListNode]) -> bool:
        v = []
        while head:
            v.append(head.val)
            head = head.next
        return v == v[::-1]
```

O(n) time, which is optimal, but **O(n) extra space** for the copy (up to 10^5 values). The follow up asks for O(1) space.""",
        insight="""You cannot walk a singly linked list backward, but you can **reverse half of it**. Combine three lesson tools:

1. **fast and slow pointers** to find the middle,
2. the **reverse** template on the second half,
3. walk the first half and the reversed second half together, comparing values.""",
        trace="""Example 1: `1 2 2 1`.

1. Middle: slow ends on the 3rd node (the second 2).
2. Reverse from there: second half `2 1` becomes `1 2`.
3. Compare: left 1 vs right 1, equal. Left 2 vs right 2, equal. Right runs out: return True.""",
        chunks=[
            dict(code="""class Solution:
    def reads_same_backward(self, head: Optional[ListNode]) -> bool:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next""",
                 explain="""**Find the middle** with fast and slow pointers. For an even length slow lands on the start of the second half; for an odd length it lands on the exact middle, which simply gets compared with itself at the end."""),
            dict(code="""        prev = None
        while slow:
            nxt = slow.next
            slow.next = prev
            prev = slow
            slow = nxt""",
                 explain="""**Reverse the second half** with the save, flip, move steps. Afterwards `prev` is the head of the reversed half, which is the original last node."""),
            dict(code="""        left, right = head, prev""",
                 explain="""**Two walkers.** `left` starts at the front; `right` starts at the back (thanks to the reversal) and moves toward the middle."""),
            dict(code="""        while right:
            if left.val != right.val:
                return False
            left = left.next
            right = right.next
        return True""",
                 explain="""**Compare pairs.** The reversed half is never longer than the first half, so loop while `right` exists. One mismatch means not a palindrome. If every pair matched, return True."""),
        ],
    ),
    "ll-remove-from-end": dict(
        restate="""Remove the n-th node counting from the end of the chain (n = 1 is the last node), and return the head.

Tiny example: `10 20 30 40 50` with n = 2. The 2nd from the end is 40, so the result is `10 20 30 50`.""",
        brute="""Two passes: count the length L, then walk to node L - n - 1 and skip the next one:

```python
class Solution:
    def drop_from_end(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        L = 0
        node = head
        while node:  # pass 1: count the nodes
            L += 1
            node = node.next
        if n == L:  # special case: the head itself goes
            return head.next
        node = head
        for _ in range(L - n - 1):  # pass 2: stop just before the one to remove
            node = node.next
        node.next = node.next.next
        return head
```

This is O(n), already optimal in Big-O, but needs two passes and a special case for removing the head. The one-pass version below uses a gap between two pointers and a dummy node.""",
        insight="""To delete a node you must stand on the node **before** it. Two ideas from the lesson:

- **Dummy node**: gives the head a node before it, so deleting the head is not special.
- **Gap between pointers**: move `lead` n steps ahead, then move both together. When `lead` is on the last node, `trail` is just before the n-th node from the end.""",
        trace="""Example 1: `D 10 20 30 40 50` (D is the dummy), n = 2.

1. lead and trail start at D. Move lead 2 steps: lead = 20.
2. Move both until lead.next is None: (lead 30, trail 10), (lead 40, trail 20), (lead 50, trail 30).
3. trail = 30, so trail.next = 40 is the node to delete. Set `30.next = 50`.
4. Return D.next: `10 20 30 50`.""",
        chunks=[
            dict(code="""class Solution:
    def drop_from_end(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        lead = trail = dummy""",
                 explain="""**Dummy before the head.** `ListNode(0, head)` makes a node with value 0 whose next is head. Both pointers start there, so even the head has a 'before' node."""),
            dict(code="""        for _ in range(n):
            lead = lead.next""",
                 explain="""**Create the gap.** lead moves n steps ahead, so lead and trail are exactly n nodes apart."""),
            dict(code="""        while lead.next:
            lead = lead.next
            trail = trail.next""",
                 explain="""**Slide both.** Keep the gap and stop when lead is on the LAST node. trail is then n nodes before it, which is right before the n-th node from the end."""),
            dict(code="""        trail.next = trail.next.next
        return dummy.next""",
                 explain="""**Delete and return.** Skip over the target node. Return `dummy.next` because the head itself may have been removed."""),
        ],
    ),
    "ll-split-around": dict(
        restate="""Given a chain and a number x, rearrange so all nodes with values smaller than x come first, then all the others, keeping the original order inside each group.

Tiny example: `5 1 8 3 6 2` with x = 4 becomes `1 3 2 5 8 6`.""",
        brute="""Copy the values into a Python list, build `small + big` with list comprehensions, then build a new linked list. That is O(n) time but **O(n) extra space** and new nodes, while the problem is really about re-linking.

In code:

```python
class Solution:
    def split_around(self, head: Optional[ListNode], x: int) -> Optional[ListNode]:
        small, big = [], []
        while head:
            if head.val < x:
                small.append(head.val)
            else:
                big.append(head.val)
            head = head.next

        dummy = ListNode()
        tail = dummy
        for v in small + big:
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next
```""",
        insight="""Build **two separate lists** while walking once: one for small values and one for the rest. Each starts empty, so each gets its own **dummy node** (from the lesson). At the end, glue small's tail to big's first real node, and cut big's tail with `None` so no old arrow forms a loop.""",
        trace="""Example 1: `5 1 8 3 6 2`, x = 4.

| node | goes to | small list | big list |
|---|---|---|---|
| 5 | big | | 5 |
| 1 | small | 1 | 5 |
| 8 | big | 1 | 5 8 |
| 3 | small | 1 3 | 5 8 |
| 6 | big | 1 3 | 5 8 6 |
| 2 | small | 1 3 2 | 5 8 6 |

Cut 6.next = None, then link 2 -> 5. Result `1 3 2 5 8 6`.""",
        chunks=[
            dict(code="""class Solution:
    def split_around(self, head: Optional[ListNode], x: int) -> Optional[ListNode]:
        small_dummy, big_dummy = ListNode(), ListNode()
        small, big = small_dummy, big_dummy""",
                 explain="""**Two dummies, two tails.** Each group gets a fake head node so 'attach to an empty list' needs no special case. `small` and `big` are the tails we attach to."""),
            dict(code="""        node = head
        while node:
            if node.val < x:
                small.next = node
                small = small.next
            else:
                big.next = node
                big = big.next
            node = node.next""",
                 explain="""**Route each node.** Attach it to the right group's tail and move that tail. Walking the original order keeps each group in its original order. We re-use the existing nodes; no copies."""),
            dict(code="""        big.next = None""",
                 explain="""**Cut the end.** The last big node still points wherever it pointed in the original list (maybe at a small node). Without this line the result can contain a cycle."""),
            dict(code="""        small.next = big_dummy.next
        return small_dummy.next""",
                 explain="""**Glue and return.** The small list's tail points to the first real big node. Return the first real small node; if there were no small values, `small_dummy.next` is already the big list."""),
        ],
    ),
    "ll-drop-repeats": dict(
        restate="""A sorted chain where some values repeat. Delete every node whose value appears more than once (all copies), keeping only values that appear exactly once.

Tiny example: `1 2 2 3 4 4 5` becomes `1 3 5`.""",
        brute="""Count every value, then keep values with count 1:

```python
class Solution:
    def keep_unique(self, head: Optional[ListNode]) -> Optional[ListNode]:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next

        dummy = ListNode()
        tail = dummy
        for v in vals:
            if vals.count(v) == 1:  # O(n) scan for every value
                tail.next = ListNode(v)
                tail = tail.next
        return dummy.next
```

`v.count` inside a loop is **O(n^2)**, and it builds new nodes. A Counter makes it O(n) but still O(n) extra space. Because the list is sorted, we can do it in one pass with O(1) space.""",
        insight="""**Sorted** means copies sit next to each other, so a repeat is visible by comparing `curr` with `curr.next`. Since the head itself might be deleted, use a **dummy node** and a `prev` pointer to the last node you are sure to keep. When a run of copies starts, skip the entire run and link `prev` past it.""",
        trace="""Example 1: `D 1 2 2 3 4 4 5`.

| curr | curr.next same? | action | prev |
|---|---|---|---|
| 1 | no (2) | keep 1 | 1 |
| 2 | yes | skip both 2s, 1.next = 3 | 1 |
| 3 | no (4) | keep 3 | 3 |
| 4 | yes | skip both 4s, 3.next = 5 | 3 |
| 5 | no (None) | keep 5 | 5 |

Return D.next: `1 3 5`.""",
        chunks=[
            dict(code="""class Solution:
    def keep_unique(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        curr = head""",
                 explain="""**Set up.** The dummy protects against the head being deleted. `prev` is the last node we have decided to keep (the dummy at first). `curr` scans."""),
            dict(code="""        while curr:
            if curr.next and curr.next.val == curr.val:
                repeated = curr.val
                while curr and curr.val == repeated:
                    curr = curr.next
                prev.next = curr""",
                 explain="""**A run of copies starts here.** Check `curr.next` exists before reading its value. Remember the repeated value, walk curr past every node holding it, then link `prev` to the first node after the run. Do not move `prev`: the node after the run might start another run."""),
            dict(code="""            else:
                prev = curr
                curr = curr.next""",
                 explain="""**curr is unique.** Keep it: it becomes the new `prev`, and move on."""),
            dict(code="""        return dummy.next""",
                 explain="""**Real head** after all deletions (possibly None)."""),
        ],
    ),
    "ll-rotate-right": dict(
        restate="""Rotate a chain to the right k times: each rotation moves the last node to the front. Return the new head.

Tiny example: `1 2 3 4 5` rotated by 2 becomes `4 5 1 2 3`.""",
        brute="""Do exactly what the statement says, k times: walk to the second to last node, detach the last node, put it in front.

Each rotation is O(n), so this is **O(n * k)**. With k up to 2 * 10^9 that is billions of operations. Far too slow.

In code:

```python
class Solution:
    def shift_carousel(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if head is None or head.next is None:  # nothing to rotate
            return head
        for _ in range(k):
            node = head
            while node.next.next:  # stop at the second to last node
                node = node.next
            last = node.next
            node.next = None  # detach the last node
            last.next = head  # and put it in front
            head = last
        return head
```

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""Rotating n times (n = length) gives back the same list, so only **k % n** matters (`%` is the remainder). After that, rotating by k just moves the **last k nodes as one block** to the front: cut the list before that block and attach the old tail to the old head. Three pointer changes.""",
        trace="""Example 1: `1 2 3 4 5`, k = 2.

1. Walk to the tail: tail = 5, length = 5.
2. k = 2 % 5 = 2.
3. New tail is at index length - k - 1 = 2: the node 3. New head is 3.next = 4.
4. Cut: 3.next = None. Attach: 5.next = 1.
5. Return 4: `4 5 1 2 3`.""",
        chunks=[
            dict(code="""class Solution:
    def shift_carousel(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        if not head or not head.next:
            return head""",
                 explain="""**Trivial cases.** An empty list or a single node looks the same after any rotation. This also prevents `k % 0` later."""),
            dict(code="""        length, tail = 1, head
        while tail.next:
            tail = tail.next
            length += 1""",
                 explain="""**Length and tail in one walk.** We need the length to reduce k, and the tail to attach it to the old head."""),
            dict(code="""        k %= length
        if k == 0:
            return head""",
                 explain="""**Drop full circles.** `k %= length` keeps only the remainder. If nothing is left, the list is unchanged."""),
            dict(code="""        new_tail = head
        for _ in range(length - k - 1):
            new_tail = new_tail.next
        new_head = new_tail.next""",
                 explain="""**Find the cut.** The last k nodes move to the front, so the node just before them (0-based index `length - k - 1`) becomes the new tail, and the one after it is the new head."""),
            dict(code="""        new_tail.next = None
        tail.next = head
        return new_head""",
                 explain="""**Re-link.** Cut after the new tail so the list ends, connect the old tail to the old head, and return the new head."""),
        ],
    ),
    "ll-reverse-span": dict(
        restate="""Reverse only the part of the chain from position left to position right (counting from 1), leaving the rest alone. Return the head.

Tiny example: `1 2 3 4 5` with left = 2, right = 4: the part `2 3 4` flips, giving `1 4 3 2 5`.""",
        brute="""Copy values into a Python list, reverse the slice `v[left - 1:right]`, and build a new list. O(n) time but **O(n) extra space** and new nodes; the problem wants in-place re-linking in one pass.

In code:

```python
class Solution:
    def reverse_span(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next
        vals[left - 1:right] = vals[left - 1:right][::-1]  # positions are 1-based

        dummy = ListNode()
        tail = dummy
        for v in vals:
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next
```""",
        insight="""You need the node **before** the stretch to reconnect it, and when left = 1 that node does not exist: use a **dummy node**. Then reverse by 'moving to the front': the stretch's first node (`curr`) stays put while, one by one, the node after it is lifted out and inserted right after `before`. After right - left moves the stretch is reversed.""",
        trace="""Example 1: `D 1 2 3 4 5`, left = 2, right = 4. before = 1, curr = 2.

| move | moved node | list after the move |
|---|---|---|
| 1 | 3 | 1 3 2 4 5 |
| 2 | 4 | 1 4 3 2 5 |

right - left = 2 moves, done. Return D.next.""",
        chunks=[
            dict(code="""class Solution:
    def reverse_span(self, head: Optional[ListNode], left: int, right: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        before = dummy""",
                 explain="""**Dummy node.** If left = 1 the head changes; the dummy gives position 1 a node before it."""),
            dict(code="""        for _ in range(left - 1):
            before = before.next
        curr = before.next""",
                 explain="""**Walk to the stretch.** After left - 1 steps from the dummy, `before` is the node right before position left. `curr` is the first node of the stretch; it will end as the stretch's last node and never moves itself."""),
            dict(code="""        for _ in range(right - left):
            moved = curr.next
            curr.next = moved.next""",
                 explain="""**Lift out the next node.** `moved` is the node after curr. Making curr skip over it unhooks it from its spot."""),
            dict(code="""            moved.next = before.next
            before.next = moved""",
                 explain="""**Insert it at the front of the stretch.** moved points at the current front, and `before` points at moved. Draw it: these two lines plus the two above are four arrow changes per move."""),
            dict(code="""        return dummy.next""",
                 explain="""**Real head.**"""),
        ],
    ),
    "ll-add-digits": dict(
        restate="""Two numbers are stored digit by digit in chains, ones digit first. Add them and return the sum stored the same way.

Tiny example: 342 is `2 -> 4 -> 3` and 465 is `5 -> 6 -> 4`. 342 + 465 = 807, stored as `7 -> 0 -> 8`.""",
        brute="""Convert each list to a Python int, add, and convert back:

```python
class Solution:
    def add_backward(self, a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
        def to_int(node):
            digits = ""
            while node:
                digits = str(node.val) + digits  # the list is backward, so add at the front
                node = node.next
            return int(digits)

        total = to_int(a) + to_int(b)
        dummy = ListNode()
        tail = dummy
        for ch in reversed(str(total)):  # last digit first
            tail.next = ListNode(int(ch))
            tail = tail.next
        return dummy.next
```

Python's big ints make this work and it is O(n) here. But in most languages a 100 digit number overflows, so interviewers expect digit by digit addition. It also shows you can handle a carry.""",
        insight="""The digits are already in the order you add them by hand (ones place first), so walk both lists together like grade school addition, with a **carry**. You are building a new list, so use the **dummy node + tail** pattern. Keep going while either list has digits **or** a carry is left.""",
        trace="""Example 1: a = `2 4 3`, b = `5 6 4`.

| step | a digit | b digit | carry in | total | write | carry out |
|---|---|---|---|---|---|---|
| 1 | 2 | 5 | 0 | 7 | 7 | 0 |
| 2 | 4 | 6 | 0 | 10 | 0 | 1 |
| 3 | 3 | 4 | 1 | 8 | 8 | 0 |

Both lists and the carry are used up. Result `7 0 8`.""",
        chunks=[
            dict(code="""class Solution:
    def add_backward(self, a: Optional[ListNode], b: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode()
        tail = dummy
        carry = 0""",
                 explain="""**Set up.** A dummy and a tail to build the answer, and a carry that starts at 0."""),
            dict(code="""        while a or b or carry:
            total = carry""",
                 explain="""**Loop condition.** Continue while either number has digits left, or there is a leftover carry (99 + 1 needs a third digit). Each column starts with the carry from the previous column."""),
            dict(code="""            if a:
                total += a.val
                a = a.next
            if b:
                total += b.val
                b = b.next""",
                 explain="""**Add the available digits.** If one number is shorter, it simply stops contributing, which is the same as padding it with zeros."""),
            dict(code="""            carry, digit = divmod(total, 10)
            tail.next = ListNode(digit)
            tail = tail.next""",
                 explain="""**Split the column total.** `divmod(17, 10)` is `(1, 7)`: carry 1, write 7. Append a new node with the digit and move the tail."""),
            dict(code="""        return dummy.next""",
                 explain="""**The ones digit of the sum** is right after the dummy."""),
        ],
    ),
    "ll-interleave": dict(
        restate="""Rearrange the chain in place into first, last, second, second to last, and so on. Do not return anything; the list starting at the original head must end up in the new order.

Tiny example: `1 2 3 4 5` becomes `1 5 2 4 3`.""",
        brute="""Put all nodes in a Python list, then use two indexes from both ends to re-link them:

```python
class Solution:
    def fold_line(self, head: Optional[ListNode]) -> None:
        nodes = []
        while head:
            nodes.append(head)
            head = head.next

        # take one from the front, one from the back, and so on
        order = []
        i, j = 0, len(nodes) - 1
        while i <= j:
            order.append(nodes[i])
            if i != j:  # don't add the middle node twice
                order.append(nodes[j])
            i += 1
            j -= 1

        for k in range(len(order) - 1):  # re-link in the new order
            order[k].next = order[k + 1]
        if order:
            order[-1].next = None
```

O(n) time but **O(n) extra space** for the array of nodes. The in-place approach uses O(1).""",
        insight="""We need to walk from the back, which a singly linked list cannot do. So **reverse the second half** first. The problem then splits into three tools from the lesson:

1. **fast and slow pointers** to find the middle,
2. **reverse** the second half,
3. **merge** the two halves by alternating nodes.""",
        trace="""Example 2: `1 2 3 4 5`.

1. Middle: slow stops at 3 (this version stops at the first middle). Cut: first half `1 2 3`, second half `4 5`.
2. Reverse second half: `5 4`.
3. Weave: 1 -> 5, 5 -> 2; then 2 -> 4, 4 -> 3. Second half used up.

Result `1 5 2 4 3`.""",
        chunks=[
            dict(code="""class Solution:
    def fold_line(self, head: Optional[ListNode]) -> None:
        if not head:
            return""",
                 explain="""**Empty list:** nothing to do. The function returns None either way; the judge reads the list from the head."""),
            dict(code="""        slow = fast = head
        while fast.next and fast.next.next:
            slow = slow.next
            fast = fast.next.next""",
                 explain="""**Find the middle.** This loop condition stops slow at the FIRST middle, so the first half is equal to or one longer than the second half, which is what the weave needs."""),
            dict(code="""        second = slow.next
        slow.next = None""",
                 explain="""**Split in two.** `second` is the start of the back half. Cutting `slow.next` ends the first half; without it the result would contain a loop."""),
            dict(code="""        prev = None
        while second:
            nxt = second.next
            second.next = prev
            prev = second
            second = nxt""",
                 explain="""**Reverse the back half** with the standard save, flip, move steps. `prev` ends as its new head (the original last node)."""),
            dict(code="""        first, second = head, prev
        while second:
            n1, n2 = first.next, second.next
            first.next = second
            second.next = n1
            first, second = n1, n2""",
                 explain="""**Weave.** Save both next nodes first (the save-before-overwrite rule). Then put the back node between `first` and its old next. Move to the next pair. Stop when the shorter back half runs out."""),
        ],
    ),
    "ll-repeated-number": dict(
        restate="""A list of n + 1 numbers, each between 1 and n, with exactly one value repeated (maybe several times). Find that value without changing the list and with O(1) extra memory.

Tiny example: `[1, 3, 4, 2, 2]`: 2 appears twice, so the answer is 2.""",
        brute="""Remember what you have seen:

```python
class Solution:
    def duplicate_ticket(self, nums: List[int]) -> int:
        seen = set()
        for x in nums:
            if x in seen:
                return x
            seen.add(x)
```

O(n) time but **O(n) extra memory**, not allowed. Sorting finds it too, but sorting changes the list (also not allowed). Two nested loops use O(1) memory but are **O(n^2)**: 10^10 steps for n = 10^5.""",
        insight="""Read the array as a **linked list**: index i is a node, and `nums[i]` is its `next` pointer. Values are 1..n, so every pointer stays inside the array. The duplicate value is a node that **two different indexes point to**, which means the walk from index 0 enters a **cycle** and the cycle's entrance is the duplicate.

Finding a cycle's entrance with O(1) memory is **Floyd's algorithm** (fast and slow pointers, then a second phase).""",
        trace="""Example 1: `nums = [1, 3, 4, 2, 2]`. Pointers: 0 -> 1 -> 3 -> 2 -> 4 -> 2 -> 4 ... (cycle 2, 4, entrance 2).

Phase 1 (meet inside the cycle), starting at nums[0] = 1:

| step | slow = nums[slow] | fast = nums[nums[fast]] |
|---|---|---|
| 1 | 3 | 2 |
| 2 | 2 | 2 |

They meet at 2. Phase 2: slow restarts at nums[0] = 1, fast stays at 2, both move one step: slow 1 -> 3, fast 2 -> 4; slow 3 -> 2, fast 4 -> 2. Equal at **2**.""",
        chunks=[
            dict(code="""class Solution:
    def duplicate_ticket(self, nums: List[int]) -> int:
        slow = fast = nums[0]""",
                 explain="""**Start one step in from the head.** Index 0 is the head of our imaginary list (no value is 0, so nothing points back to it). Both pointers take their first step to `nums[0]`."""),
            dict(code="""        while True:
            slow = nums[slow]
            fast = nums[nums[fast]]
            if slow == fast:
                break""",
                 explain="""**Phase 1: meet inside the cycle.** `nums[slow]` is one step; `nums[nums[fast]]` is two steps. A cycle is guaranteed (there is a duplicate), so this loop always ends. Positions are plain ints here, so `==` is correct."""),
            dict(code="""        slow = nums[0]
        while slow != fast:
            slow = nums[slow]
            fast = nums[fast]""",
                 explain="""**Phase 2: find the entrance.** A proven property of Floyd's algorithm: the distance from the start to the cycle entrance equals the distance from the meeting point forward to the entrance. So restart slow at the start, move BOTH one step at a time, and they meet exactly at the entrance."""),
            dict(code="""        return slow""",
                 explain="""**The entrance is the duplicate value**, because two different indexes point to it."""),
        ],
    ),
    "ll-clone-random": dict(
        restate="""Each node has `next` and an extra `random` pointer to any node (or None). Build a completely separate copy with new nodes, where every copied pointer goes to the matching copied node. Do not touch the original.

Tiny example: `[[1, 1], [2, 1]]` means node 1's random points to node 2 and node 2's random points to itself. The copy must have the same shape, but made of new nodes.""",
        brute="""Copy along `next`, and for each node find its random target by walking the original list from the head to learn the target's position, then walk the copy to that position:

O(n) work per node, so **O(n^2)** overall: 10^6 steps for 1000 nodes. Works, but slow, and fiddly.

In code:

```python
class Solution:
    def clone_list(self, head: Optional[Node]) -> Optional[Node]:
        if head is None:
            return None

        # 1. Copy the chain of next pointers
        new_head = Node(head.val)
        tail = new_head
        node = head.next
        while node:
            tail.next = Node(node.val)
            tail = tail.next
            node = node.next

        # 2. For each node, find its random target by counting steps from the head
        node, copy = head, new_head
        while node:
            if node.random:
                steps = 0
                walker = head
                while walker is not node.random:
                    walker = walker.next
                    steps += 1
                target = new_head
                for _ in range(steps):  # the same number of steps in the copy
                    target = target.next
                copy.random = target
            node = node.next
            copy = copy.next
        return new_head
```""",
        insight="""The hard part: when you copy a node, its random target might not have a copy yet. Solve it with **two passes and a hash map** (dict) from original node to copy:

1. create every copy (no pointers yet) and store `copies[original] = copy`,
2. wire up: `copy.next = copies[original.next]`, `copy.random = copies[original.random]`.

This is the 'draw the pointers first' advice from the lesson: draw an arrow from each original to its copy and the wiring becomes obvious.""",
        trace="""Example 2: originals A(1) and B(2). A.next = B, A.random = B, B.random = B.

1. Pass 1: copies = {A: A', B: B'}.
2. Pass 2 at A: A'.next = copies[B] = B', A'.random = copies[B] = B'.
3. Pass 2 at B: B'.next = copies.get(None) = None, B'.random = copies[B] = B'.
4. Return A'. Output `[[1, 1], [2, 1]]`, made of new nodes.""",
        chunks=[
            dict(code="""class Solution:
    def clone_list(self, head: Optional[Node]) -> Optional[Node]:
        if head is None:
            return None""",
                 explain="""**Empty list** copies to an empty list."""),
            dict(code="""        copies = {}
        node = head
        while node:
            copies[node] = Node(node.val)
            node = node.next""",
                 explain="""**Pass 1: make every copy.** The dict maps each original node object to its new copy. Node objects can be dict keys because Python hashes them by identity. We do not set pointers yet, because their targets might not exist."""),
            dict(code="""        node = head
        while node:
            copies[node].next = copies.get(node.next)
            copies[node].random = copies.get(node.random)
            node = node.next""",
                 explain="""**Pass 2: wire the pointers through the map.** The copy's next is the copy of the original's next, and the same for random. `copies.get(None)` returns None, which handles the last node and empty random pointers without an if."""),
            dict(code="""        return copies[head]""",
                 explain="""**The copy of the head** is the head of the new list."""),
        ],
    ),
    "ll-recent-cache": dict(
        restate="""Build a cache that holds at most `capacity` keys. `get` returns a key's value (or -1); `put` adds or updates. Both count as 'using' the key. When adding makes it too full, throw out the key that was used longest ago. Both operations must be O(1).

Tiny example (capacity 2): put 1, put 2, get 1 (now 2 is the oldest), put 3 evicts 2, so get 2 returns -1.""",
        brute="""Keep a Python list of (key, value) in order of use. To use a key, find it, remove it, append it; evict from the front.

Finding and removing from a list is **O(capacity)** per call. With 3000 keys and 2 * 10^5 calls that is up to 6 * 10^8 steps, and it breaks the O(1) requirement.

In code:

```python
class RecentCache:
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.items = []  # [key, value] pairs, least recently used first

    def get(self, key: int) -> int:
        for i in range(len(self.items)):  # O(capacity) search
            if self.items[i][0] == key:
                item = self.items.pop(i)
                self.items.append(item)  # now the most recently used
                return item[1]
        return -1

    def put(self, key: int, value: int) -> None:
        for i in range(len(self.items)):
            if self.items[i][0] == key:
                self.items.pop(i)  # remove the old version
                break
        self.items.append([key, value])
        if len(self.items) > self.capacity:
            self.items.pop(0)  # evict the least recently used
```""",
        insight="""Two jobs, two structures:

- a **dict** finds a key's entry in O(1);
- a **doubly linked list** (each node has `prev` and `next`) keeps entries ordered by recency and can unlink a node in O(1) when you already hold it.

Store the list node in the dict. Use two **sentinel** nodes (dummy nodes, from the lesson) at both ends so insert and remove never hit None. Most recent sits right after `head`; the oldest sits right before `tail`.""",
        trace="""Example 1 (capacity 2), list shown from most to least recent:

| call | list after | output |
|---|---|---|
| put(1, 10) | 1 | None |
| put(2, 20) | 2 1 | None |
| get(1) | 1 2 | 10 |
| put(3, 30) | 3 1 2 -> too big, evict 2 -> 3 1 | None |
| get(2) | 3 1 | -1 |
| get(1) | 1 3 | 10 |
| get(3) | 3 1 | 30 |""",
        chunks=[
            dict(code="""class Entry:
    def __init__(self, key=0, value=0):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None""",
                 explain="""**A doubly linked node.** It knows both neighbors, so it can be removed in O(1). It also stores its key, because when we evict it we must delete that key from the dict."""),
            dict(code="""class RecentCache:

    def __init__(self, capacity: int):
        self.capacity = capacity
        self.where = {}
        self.head = Entry()
        self.tail = Entry()
        self.head.next = self.tail
        self.tail.prev = self.head""",
                 explain="""**State.** `where` maps key to its Entry. `head` and `tail` are sentinels (fake nodes) linked to each other, so the list is 'empty' but every real node will always have real neighbors."""),
            dict(code="""    def _unlink(self, e):
        e.prev.next = e.next
        e.next.prev = e.prev""",
                 explain="""**Remove a node in O(1):** its neighbors skip over it. Two arrow changes."""),
            dict(code="""    def _push_front(self, e):
        e.prev = self.head
        e.next = self.head.next
        self.head.next.prev = e
        self.head.next = e""",
                 explain="""**Insert right after head** (the most recent spot). Set e's own arrows first, then point the old first node and the head at e. Changing `self.head.next` last keeps the old first node reachable until we have linked it."""),
            dict(code="""    def get(self, key: int) -> int:
        if key not in self.where:
            return -1
        e = self.where[key]
        self._unlink(e)
        self._push_front(e)
        return e.value""",
                 explain="""**get.** Missing keys return -1 (and do not count as a use). A hit moves the entry to the front, marking it most recently used."""),
            dict(code="""    def put(self, key: int, value: int) -> None:
        if key in self.where:
            self._unlink(self.where[key])
        e = Entry(key, value)
        self.where[key] = e
        self._push_front(e)""",
                 explain="""**put.** If the key exists, unlink its old entry. Then create a fresh entry, store it in the dict (overwriting the old one), and put it at the front."""),
            dict(code="""        if len(self.where) > self.capacity:
            oldest = self.tail.prev
            self._unlink(oldest)
            del self.where[oldest.key]""",
                 explain="""**Evict if over capacity.** The node right before the tail sentinel is the least recently used. Unlink it and remove its key from the dict (that is why entries store their key)."""),
        ],
    ),
    "ll-merge-many": dict(
        restate="""You get k sorted chains. Merge them all into one sorted chain and return its head.

Tiny example: `1 4 5`, `1 3 4`, `2 6` merge into `1 1 2 3 4 4 5 6`.""",
        brute="""Option 1: collect every value, sort, build a new list: **O(N log N)** time and O(N) extra space (N = total nodes).

Option 2: merge list 1 with list 2, then the result with list 3, and so on. The growing result gets re-walked every time: **O(k * N)**, up to 1000 * 10^4 = 10^7 steps, and it does not use the sortedness well.

Option 1 in code:

```python
class Solution:
    def merge_feeds(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        vals = []
        for node in lists:
            while node:
                vals.append(node.val)
                node = node.next
        vals.sort()

        dummy = ListNode()
        tail = dummy
        for v in vals:
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next
```""",
        insight="""The next node of the answer is always the **smallest among the k front nodes**. Picking the smallest of k items repeatedly is what a **min-heap** is for: `heapq` gives the smallest in O(log k). It is the two-list merge from this topic (dummy + tail), with the 'compare two fronts' step replaced by a heap of k fronts.""",
        trace="""Example 1: lists A = `1 4 5`, B = `1 3 4`, C = `2 6`. Heap holds (value, list index, node).

| step | heap before pop | pop | push | answer |
|---|---|---|---|---|
| 1 | (1,A) (1,B) (2,C) | 1 from A | 4 from A | 1 |
| 2 | (1,B) (2,C) (4,A) | 1 from B | 3 from B | 1 1 |
| 3 | (2,C) (3,B) (4,A) | 2 from C | 6 from C | 1 1 2 |
| 4 | (3,B) (4,A) (6,C) | 3 from B | 4 from B | 1 1 2 3 |

...and so on until the heap is empty: `1 1 2 3 4 4 5 6`.""",
        chunks=[
            dict(code="""class Solution:
    def merge_feeds(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        heap = []
        for i, node in enumerate(lists):
            if node:
                heapq.heappush(heap, (node.val, i, node))""",
                 explain="""**Load the front nodes.** A min-heap is a list that `heapq` keeps arranged so the smallest item is always at index 0. Each entry is a tuple `(value, list index, node)`. Tuples compare item by item; the unique index `i` breaks ties between equal values so Python never compares two ListNode objects (which would raise TypeError). Empty lists are skipped."""),
            dict(code="""        dummy = ListNode()
        tail = dummy""",
                 explain="""**Build the answer** with the dummy and tail pattern."""),
            dict(code="""        while heap:
            val, i, node = heapq.heappop(heap)
            tail.next = node
            tail = node""",
                 explain="""**Take the smallest front node** and attach it to the answer. Each pop is O(log k)."""),
            dict(code="""            if node.next:
                heapq.heappush(heap, (node.next.val, i, node.next))
        return dummy.next""",
                 explain="""**Refill from the same list.** That list's next node is its new front. When the heap is empty every node has been placed; return the real head."""),
        ],
    ),
    "ll-reverse-groups": dict(
        restate="""Reverse the chain in blocks of k nodes. A final block with fewer than k nodes stays as it is. Re-link nodes only, O(1) extra space.

Tiny example: `1 2 3 4 5` with k = 2: blocks `[1 2] [3 4] [5]` become `2 1 4 3 5`.""",
        brute="""Copy values into a Python list, reverse each full slice of length k, and build a new list. O(n) time but **O(n) extra space** and new nodes, which the problem forbids.

In code:

```python
class Solution:
    def reverse_blocks(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        vals = []
        while head:
            vals.append(head.val)
            head = head.next

        out = []
        for i in range(0, len(vals), k):
            block = vals[i:i + k]
            if len(block) == k:  # only full blocks are reversed
                block = block[::-1]
            out += block

        dummy = ListNode()
        tail = dummy
        for v in out:
            tail.next = ListNode(v)
            tail = tail.next
        return dummy.next
```""",
        insight="""This is the **reverse** template applied block by block, plus a **dummy node** so the first block (which changes the head) is not special. For each block:

1. from `group_prev` (the node before the block), walk k steps to find the block's last node `kth`; if you fall off, stop;
2. reverse the block, starting `prev` at the node AFTER the block so the flipped block automatically connects to the rest;
3. point `group_prev` at `kth` (the block's new front) and move `group_prev` to the block's old first node (now its last).

Draw one block on paper; it is four pointers to track.""",
        trace="""Example 1: `D 1 2 3 4 5`, k = 2.

| block | group_prev | kth | group_next | after reversing | list now |
|---|---|---|---|---|---|
| 1 | D | 2 | 3 | 2 -> 1 -> 3 | 2 1 3 4 5 |
| 2 | 1 | 4 | 5 | 4 -> 3 -> 5 | 2 1 4 3 5 |
| 3 | 3 | walk falls off after 5 | - | stop | 2 1 4 3 5 |""",
        chunks=[
            dict(code="""class Solution:
    def reverse_blocks(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        group_prev = dummy""",
                 explain="""**Dummy node.** The first block's reversal changes the head; `group_prev` (the node before the current block) starts at the dummy."""),
            dict(code="""        while True:
            kth = group_prev
            for _ in range(k):
                kth = kth.next
                if kth is None:
                    return dummy.next""",
                 explain="""**Find the block's last node.** Walk k steps. If we fall off the end, fewer than k nodes remain: leave them alone and return the real head. This check happens BEFORE any reversal."""),
            dict(code="""            group_next = kth.next
            prev, curr = group_next, group_prev.next""",
                 explain="""**Prepare the reversal.** `group_next` is the first node after the block. Starting `prev` there (not at None) means the block's first node, once flipped, points to the rest of the list."""),
            dict(code="""            while curr is not group_next:
                nxt = curr.next
                curr.next = prev
                prev = curr
                curr = nxt""",
                 explain="""**Reverse exactly this block** with save, flip, move. Stop when curr reaches the node after the block (`is not` compares node identity)."""),
            dict(code="""            first = group_prev.next
            group_prev.next = kth
            group_prev = first""",
                 explain="""**Reconnect and advance.** `group_prev.next` still points to the block's old first node; remember it as `first`. Point `group_prev` at `kth`, the block's new front. The old first node is now the block's last node, so it is the 'node before' the next block."""),
        ],
    ),
}


GUIDED = {
    "ll-has-loop": [
        dict(kind="mcq", q="A set of visited nodes detects a loop. Why is that not the final answer here?",
             options=["It is wrong", "It uses O(n) extra memory; the follow up wants O(1)", "Sets cannot hold nodes", "It is O(n^2)"], answer=1,
             explain="It is correct and O(n) time, but stores every node."),
        dict(kind="mcq", q="slow moves 1 step and fast moves 2. If there is a loop, what happens?",
             options=["fast reaches None", "fast eventually lands on the same node as slow", "They never meet", "slow overtakes fast"], answer=1,
             explain="Inside the loop fast gains one node per step, so the gap shrinks by one each time until it is zero."),
        dict(kind="mcq", q="Why `slow is fast` rather than `slow.val == fast.val`?",
             options=["Faster", "Different nodes can hold the same value without any loop", "== does not work on ints", "No difference"], answer=1,
             explain="`[7, 7, 7]` without a loop would wrongly report True with value comparison."),
        dict(kind="fill", q="Fill in the loop condition and the meeting check.",
             code="slow = fast = head\nwhile fast and ___:\n    slow = slow.next\n    fast = fast.next.next\n    if slow ___ fast:\n        return True\nreturn False",
             blanks=["fast.next", "is"], explain="fast needs two more nodes to jump; compare node identity with `is`."),
    ],
    "ll-mirror-check": [
        dict(kind="mcq", q="To compare the list with its reverse using O(1) space, what can you do?",
             options=["Walk backward with .prev", "Reverse the second half in place, then compare it with the first half", "Sort the list", "Use recursion (that is O(1) space)"], answer=1,
             explain="Singly linked lists have no .prev, and recursion uses O(n) call stack space."),
        dict(kind="mcq", q="How do you find where the second half starts in one pass?",
             options=["Count, then walk", "Fast and slow pointers", "Binary search", "A hash map"], answer=1,
             explain="When fast reaches the end, slow is in the middle."),
        dict(kind="fill", q="Fill in the comparison loop.",
             code="left, right = head, prev\nwhile ___:\n    if left.val != right.val:\n        return False\n    left = left.next\n    right = ___\nreturn True",
             blanks=["right", "right.next"], explain="The reversed half is the shorter one, so loop while it has nodes."),
    ],
    "ll-remove-from-end": [
        dict(kind="mcq", q="To delete a node, which node do you need to stand on?",
             options=["The node itself", "The node before it", "The tail", "The head"], answer=1,
             explain="Deletion is `before.next = before.next.next`."),
        dict(kind="mcq", q="n equals the list's length, so the head must be removed. What makes that case normal?",
             options=["A special if-statement", "A dummy node in front of the head", "Reversing the list", "Returning None"], answer=1,
             explain="With a dummy the head has a 'before' node, and you return dummy.next."),
        dict(kind="mcq", q="lead is n steps ahead of trail. Both move one step at a time until lead is on the last node. Where is trail?",
             options=["On the node to delete", "Right before the n-th node from the end", "On the head", "On the last node"], answer=1,
             explain="trail is n nodes behind the last node, so trail.next is n-th from the end."),
        dict(kind="fill", q="Fill in the slide loop condition and the deletion.",
             code="while lead.___:\n    lead = lead.next\n    trail = trail.next\ntrail.next = ___",
             blanks=["next", "trail.next.next"], explain="Stop with lead on the last node, then skip the target."),
    ],
    "ll-split-around": [
        dict(kind="mcq", q="What is the simplest way to keep both groups in their original order?",
             options=["Swap values", "Build two separate lists while walking once, then join them", "Sort the list", "Reverse the list"], answer=1,
             explain="Appending to two lists in the order you meet nodes keeps each group stable."),
        dict(kind="mcq", q="After building both lists, the last big node still points at an old node. What must you do?",
             options=["Nothing", "Set big.next = None", "Delete it", "Point it at the head"], answer=1,
             explain="Otherwise the result can loop back into the small list."),
        dict(kind="fill", q="Fill in the cut and the glue.",
             code="big.next = ___\nsmall.next = big_dummy.___\nreturn small_dummy.next",
             blanks=["None", "next"], explain="End the big list, then connect the small tail to the first real big node."),
    ],
    "ll-drop-repeats": [
        dict(kind="mcq", q="Why can you spot repeats by comparing curr with curr.next only?",
             options=["Linked lists are always unique", "The list is sorted, so copies are adjacent", "Python compares the whole list", "You cannot"], answer=1,
             explain="Sorted input puts every copy of a value next to each other."),
        dict(kind="mcq", q="After skipping a run of copies, should `prev` move forward?",
             options=["Yes, to curr", "No: the node after the run might start another run, so only set prev.next", "Yes, two steps", "Reset prev to dummy"], answer=1,
             explain="prev must stay on the last node we are sure to keep."),
        dict(kind="fill", q="Fill in the skip loop and the link.",
             code="repeated = curr.val\nwhile curr and curr.val == ___:\n    curr = curr.next\nprev.next = ___",
             blanks=["repeated", "curr"], explain="Walk past every copy, then link the last kept node to whatever comes after the run."),
    ],
    "ll-rotate-right": [
        dict(kind="mcq", q="The list has 5 nodes and k = 12. Rotating by 12 is the same as rotating by what?",
             options=["12", "2", "7", "0"], answer=1,
             explain="Every 5 rotations is a full circle. 12 % 5 = 2."),
        dict(kind="mcq", q="Rotating right by k moves which nodes to the front?",
             options=["The first k nodes, reversed", "The last k nodes, as one block in the same order", "Every k-th node", "The middle node"], answer=1,
             explain="So you only need to cut before the last k nodes and re-link."),
        dict(kind="fill", q="Fill in the reduction and the re-linking.",
             code="k ___ length\n...\nnew_head = new_tail.next\nnew_tail.next = None\ntail.next = ___",
             blanks=["%=", "head"], explain="Drop full circles with %=, then the old tail points to the old head."),
    ],
    "ll-reverse-span": [
        dict(kind="mcq", q="left = 1. Which node is 'before' the stretch?",
             options=["None exists, so use a dummy node", "The head", "The tail", "Position right"], answer=0,
             explain="A dummy gives position 1 a node before it, and you return dummy.next."),
        dict(kind="mcq", q="How many 'move to the front' operations reverse a stretch from left to right?",
             options=["right - left + 1", "right - left", "left", "right"], answer=1,
             explain="The first node of the stretch never moves; each of the other right - left nodes moves once."),
        dict(kind="fill", q="Fill in the four pointer changes of one move.",
             code="moved = curr.next\ncurr.next = moved.___\nmoved.next = before.___\nbefore.next = ___",
             blanks=["next", "next", "moved"], explain="Unhook moved, point it at the stretch's current front, then make it the front."),
    ],
    "ll-add-digits": [
        dict(kind="mcq", q="The digits are stored ones digit first. Why is that convenient?",
             options=["It is not", "Column addition starts at the ones digit, so you can add while walking forward", "It saves memory", "It sorts the digits"], answer=1,
             explain="You process digits in exactly the order you meet them."),
        dict(kind="mcq", q="a = 9 -> 9 and b = 1. When should the loop stop?",
             options=["When a ends", "When both lists end", "When both lists end AND the carry is 0", "After max(len) steps"], answer=2,
             explain="99 + 1 = 100 needs a third digit produced only by the final carry."),
        dict(kind="fill", q="Fill in the loop condition and the split of the column total.",
             code="while a or b or ___:\n    ...\n    carry, digit = ___(total, 10)",
             blanks=["carry", "divmod"], explain="Keep going while a carry is left; divmod gives (total // 10, total % 10)."),
    ],
    "ll-interleave": [
        dict(kind="mcq", q="You need the last node, then the second to last, and so on. How do you get them in order without extra space?",
             options=["Walk backward with .prev", "Reverse the second half", "Sort the nodes", "Recursion"], answer=1,
             explain="After reversing the second half, its nodes come in exactly the order you need."),
        dict(kind="mcq", q="Which three steps solve the problem?",
             options=["Sort, reverse, merge", "Find middle, reverse second half, weave the halves", "Reverse all, then merge", "Hash map, then rebuild"], answer=1,
             explain="Three building blocks from this topic."),
        dict(kind="fill", q="Fill in the cut after finding the middle, and the first link of the weave.",
             code="second = slow.next\nslow.next = ___\n...\nn1, n2 = first.next, second.next\nfirst.next = ___\nsecond.next = n1",
             blanks=["None", "second"], explain="Cut the first half so it ends, then put the back node right after first."),
    ],
    "ll-repeated-number": [
        dict(kind="mcq", q="Think of index i pointing to index nums[i]. What does a duplicate value do?",
             options=["Nothing special", "Two different indexes point to the same index, which creates a cycle", "It ends the list", "It sorts the array"], answer=1,
             explain="A node with two arrows coming in is where a loop closes. Its index is the duplicate value."),
        dict(kind="mcq", q="After slow and fast meet inside the cycle, how do you find the cycle's entrance?",
             options=["Return the meeting point", "Restart slow at the start, move both ONE step at a time until they meet", "Move fast three steps", "Sort"], answer=1,
             explain="This second phase of Floyd's algorithm meets exactly at the entrance."),
        dict(kind="fill", q="Fill in the two-step move for fast in phase 1, and the restart in phase 2.",
             code="slow = nums[slow]\nfast = ___\n...\nslow = ___\nwhile slow != fast:\n    slow = nums[slow]\n    fast = nums[fast]",
             blanks=["nums[nums[fast]]", "nums[0]"], explain="Two lookups is two steps. Phase 2 restarts slow where both started."),
    ],
    "ll-clone-random": [
        dict(kind="mcq", q="You copy node A, and A.random points to a node later in the list. What is the problem?",
             options=["None", "Its copy may not exist yet", "Random pointers cannot be copied", "You must sort first"], answer=1,
             explain="That is why we create all copies first and wire pointers in a second pass."),
        dict(kind="mcq", q="What should the copy's random point to?",
             options=["The original's random node", "The COPY of the original's random node", "None", "The copy's next"], answer=1,
             explain="Pointing into the original list is not a deep copy; the judge rejects it."),
        dict(kind="fill", q="Fill in the wiring pass.",
             code="copies[node].next = copies.get(node.___)\ncopies[node].random = copies.___(node.random)",
             blanks=["next", "get"], explain="Look up the copy of each target; .get returns None for a None target."),
    ],
    "ll-recent-cache": [
        dict(kind="mcq", q="A dict alone gives O(1) get and put. What can it not do in O(1)?",
             options=["Store values", "Tell which key was used longest ago", "Delete a key", "Check membership"], answer=1,
             explain="Finding the oldest key would need a scan. We need an order by recency."),
        dict(kind="mcq", q="Why a DOUBLY linked list instead of a singly linked one?",
             options=["Less memory", "To unlink a node in O(1) you need its previous node, and only a doubly linked node knows it", "It is sorted", "Python requires it"], answer=1,
             explain="With prev pointers, any node can remove itself in O(1)."),
        dict(kind="mcq", q="With the most recent entry right after head, where is the entry to evict?",
             options=["head.next", "tail.prev", "Any entry", "The entry with the smallest key"], answer=1,
             explain="The least recently used entry sits at the far end, right before the tail sentinel."),
        dict(kind="fill", q="Fill in the unlink helper.",
             code="def _unlink(self, e):\n    e.prev.next = ___\n    e.next.prev = ___",
             blanks=["e.next", "e.prev"], explain="The neighbors point past e in both directions."),
    ],
    "ll-merge-many": [
        dict(kind="mcq", q="Which node goes next in the merged answer?",
             options=["The first node of list 0", "The smallest among the k front nodes", "The largest front node", "Any front node"], answer=1,
             explain="Each list is sorted, so the overall next smallest is one of the fronts."),
        dict(kind="mcq", q="What data structure gives the smallest of k items quickly, with fast inserts?",
             options=["A sorted Python list", "A min-heap (heapq)", "A set", "A stack"], answer=1,
             explain="heappop and heappush are O(log k)."),
        dict(kind="mcq", q="Why put the list index i in the heap tuple `(val, i, node)`?",
             options=["For printing", "When two values tie, Python compares the next item; i avoids comparing ListNode objects", "To sort lists by index", "Required by heapq"], answer=1,
             explain="Without it, equal values make Python try `node < node`, which raises TypeError."),
        dict(kind="fill", q="Fill in the pop and the refill.",
             code="val, i, node = heapq.___(heap)\ntail.next = node\ntail = node\nif node.next:\n    heapq.heappush(heap, (node.next.val, ___, node.next))",
             blanks=["heappop", "i"], explain="Take the smallest, attach it, and push the next node from the same list with the same index."),
    ],
    "ll-reverse-groups": [
        dict(kind="mcq", q="Before reversing a block, what must you check?",
             options=["That its values are sorted", "That it really has k nodes", "That k is even", "Nothing"], answer=1,
             explain="A short last block must stay as it is, so count k nodes first."),
        dict(kind="mcq", q="When reversing a block, why start `prev` at the node AFTER the block instead of None?",
             options=["To save memory", "So the block's first node, once flipped, points to the rest of the list", "To detect cycles", "No reason"], answer=1,
             explain="That one choice connects the reversed block's tail to what follows."),
        dict(kind="fill", q="Fill in the reconnect step after reversing.",
             code="first = group_prev.next\ngroup_prev.next = ___\ngroup_prev = ___",
             blanks=["kth", "first"], explain="The block's new front is kth; the old first node is now the node before the next block."),
    ],
}

for _p in PROBLEMS:
    _p["learn"] = LEARN[_p["id"]]
    if _p["id"] in GUIDED:
        _p["guided"] = GUIDED[_p["id"]]
