"""Patterns: Trees."""
from collections import deque

from lc_helpers import frame, array, stack, queue, hashmap, text, tree, random_tree

# ---------- Python-side tree helpers (used only by trace and gen functions, not by the judge) ----------
# A node here is a small list [val, left, right]; None is a missing child.


def _nest(values):
    """Level-order list (None for gaps) -> nested [val, left, right] nodes. Same rules as the judge's build_tree."""
    if not values or values[0] is None:
        return None
    root = [values[0], None, None]
    q = deque([root])
    i = 1
    while q and i < len(values):
        node = q.popleft()
        if i < len(values) and values[i] is not None:
            node[1] = [values[i], None, None]
            q.append(node[1])
        i += 1
        if i < len(values) and values[i] is not None:
            node[2] = [values[i], None, None]
            q.append(node[2])
        i += 1
    return root


def _level(root):
    """Nested nodes -> level-order list with trailing Nones removed."""
    out, q = [], deque([root])
    while q:
        node = q.popleft()
        if node is None:
            out.append(None)
            continue
        out.append(node[0])
        q.append(node[1])
        q.append(node[2])
    while out and out[-1] is None:
        out.pop()
    return out


def _nodes(root):
    """Every node in preorder."""
    if root is None:
        return []
    return [root] + _nodes(root[1]) + _nodes(root[2])


def _mirror(root):
    if root is None:
        return None
    return [root[0], _mirror(root[2]), _mirror(root[1])]


def _copy(root):
    if root is None:
        return None
    return [root[0], _copy(root[1]), _copy(root[2])]


def _leaf_sums(root, acc=0):
    if root is None:
        return []
    acc += root[0]
    if root[1] is None and root[2] is None:
        return [acc]
    return _leaf_sums(root[1], acc) + _leaf_sums(root[2], acc)


def _preorder(root):
    return [] if root is None else [root[0]] + _preorder(root[1]) + _preorder(root[2])


def _inorder(root):
    return [] if root is None else _inorder(root[1]) + [root[0]] + _inorder(root[2])


def _rt(rng, lo_n, hi_n, lo=-100, hi=100, **kw):
    return random_tree(rng, rng.randint(lo_n, hi_n), lo, hi, **kw)


# ---------- Visualizer traces ----------

DFS_CODE = """def max_depth(node):
    if node is None:          # base case: an empty spot has depth 0
        return 0
    left = max_depth(node.left)     # trust the call: depth of the left side
    right = max_depth(node.right)   # depth of the right side
    return 1 + max(left, right)     # this node adds one level"""


def trace_dfs_depth():
    values = [1, 2, 3, 4, 5, None, 6, None, None, 7]
    root = _nest(values)
    frames = []
    calls, visited, results = [], [], {}

    def snap(note, line, cur, left="-", right="-"):
        frames.append(frame(note, tree(values, "tree", current=cur, visited=list(visited)),
                            stack(list(calls), "call stack (top = running now)"),
                            hashmap(dict(results), "returned so far"), line=line,
                            vars={"node": cur if cur is not None else "None", "left": left, "right": right}))

    def depth(node):
        if node is None:
            return 0
        v = node[0]
        calls.append(f"max_depth({v})")
        kids = [c[0] for c in (node[1], node[2]) if c is not None]
        if kids:
            snap(f"Call max_depth({v}). The node is not None, so before answering it asks its left child. "
                 f"This call now waits on the stack.", 4, v)
        else:
            snap(f"Call max_depth({v}). Node {v} is a leaf: both children are None, so both calls hit the base case and return 0.", 4, v, 0, 0)
        left = depth(node[1])
        if kids:
            snap(f"Back in max_depth({v}): the left side answered {left}. Now ask the right side.", 5, v, left)
        right = depth(node[2])
        ans = 1 + max(left, right)
        visited.append(v)
        results[v] = ans
        snap(f"max_depth({v}) returns 1 + max({left}, {right}) = {ans}. It pops off the stack and hands {ans} to its caller.", 6, v, left, right)
        calls.pop()
        return ans

    frames.append(frame("We want the depth of this tree. The call stack is empty. Watch how each call waits for its children.",
                        tree(values, "tree"), stack([], "call stack (top = running now)"), hashmap({}, "returned so far"),
                        line=1, vars={"node": "-", "left": "-", "right": "-"}))
    ans = depth(root)
    frames.append(frame(f"The first call finished, so the answer is {ans}. Every node was visited once (O(n)), and the stack "
                        f"never got taller than the tree (O(h) space).", tree(values, "tree", visited=list(visited)),
                        stack([], "call stack (top = running now)"), hashmap(dict(results), "returned so far"),
                        text(ans, "answer"), line=6, vars={"node": "-", "left": "-", "right": "-"}))
    return frames


BFS_CODE = """def level_order(root):
    if root is None:
        return []
    out, q = [], deque([root])         # queue starts with the root
    while q:
        level = []
        for _ in range(len(q)):        # exactly the nodes of this level
            node = q.popleft()         # take from the front
            level.append(node.val)
            if node.left: q.append(node.left)     # children go to the back
            if node.right: q.append(node.right)
        out.append(level)
    return out"""


def trace_bfs():
    values = [3, 9, 20, None, None, 15, 7]
    root = _nest(values)
    frames = []
    out, q, visited = [], deque([root]), []
    frames.append(frame("Put the root in the queue. The queue always holds the nodes we have discovered but not processed yet.",
                        tree(values, "tree", current=3), queue([n[0] for n in q], "queue (front first)"), text(out, "out"),
                        line=4, vars={"level size": "-", "node": "-", "level": "-"}))
    while q:
        size = len(q)
        level = []
        frames.append(frame(f"A new level starts. The queue has {size} node(s), and those are exactly this level. Freeze that count with len(q).",
                            tree(values, "tree", visited=list(visited), highlight=[n[0] for n in q]),
                            queue([n[0] for n in q], "queue (front first)"), text(out, "out"),
                            line=7, vars={"level size": size, "node": "-", "level": level}))
        for _ in range(size):
            node = q.popleft()
            level.append(node[0])
            visited.append(node[0])
            kids = [c for c in (node[1], node[2]) if c is not None]
            q.extend(kids)
            add = ", ".join(str(c[0]) for c in kids) or "nothing (no children)"
            frames.append(frame(f"Pop {node[0]} from the front and add it to this level. Push its children to the back: {add}.",
                                tree(values, "tree", current=node[0], visited=list(visited)),
                                queue([n[0] for n in q], "queue (front first)"), text(out, "out"),
                                line=8, vars={"level size": size, "node": node[0], "level": list(level)}))
        out.append(level)
        frames.append(frame(f"This level is done: {level}. Append it to out.",
                            tree(values, "tree", visited=list(visited)), queue([n[0] for n in q], "queue (front first)"),
                            text(out, "out"), line=12, vars={"level size": size, "node": "-", "level": list(level)}))
    frames.append(frame("The queue is empty, so every node was processed level by level. Return out.",
                        tree(values, "tree", visited=list(visited)), queue([], "queue (front first)"), text(out, "out"),
                        line=13, vars={"level size": "-", "node": "-", "level": "-"}))
    return frames


INORDER_CODE = """def inorder(node, out):
    if node is None:
        return
    inorder(node.left, out)    # everything smaller first
    out.append(node.val)       # then this node
    inorder(node.right, out)   # then everything bigger"""


def trace_inorder():
    values = [8, 4, 12, 2, 6, 10, 14]
    root = _nest(values)
    frames, out, visited = [], [], []
    frames.append(frame("This is a binary search tree: left side smaller, right side bigger, at every node. Inorder means left, node, right.",
                        tree(values, "BST"), array([], "out"), line=1, vars={"node": "-"}))

    def go(node):
        if node is None:
            return
        go(node[1])
        out.append(node[0])
        visited.append(node[0])
        frames.append(frame(f"The left side of {node[0]} is fully done, so write {node[0]} now, then go right.",
                            tree(values, "BST", current=node[0], visited=list(visited)), array(out, "out", highlight=[len(out) - 1]),
                            line=5, vars={"node": node[0]}))
        go(node[2])

    go(root)
    frames.append(frame("The output is sorted. Inorder on a BST always gives the values in increasing order, which is the key to many BST problems.",
                        tree(values, "BST", visited=list(visited)), array(out, "out"), line=6, vars={"node": "-"}))
    return frames


LESSON = dict(
    title="Trees",
    summary="A binary tree is a set of nodes where each node has at most two children. Almost every tree problem is solved by visiting the nodes with depth-first search (recursion) or breadth-first search (a queue, level by level).",
    signals=[
        "The input is a `root` of type `TreeNode` (each node has `val`, `left`, `right`).",
        "The question asks about **depth**, **height**, **levels**, **paths** from root to leaf, or **ancestors**.",
        "Words like **level by level**, **row**, **left to right**, or **seen from the side** point to BFS.",
        "Words like **binary search tree (BST)**, **sorted**, **kth smallest** point to the BST property and inorder traversal.",
        "The answer for a node can be built from the answers for its left and right subtrees (postorder DFS).",
    ],
    idea="""A **tree** is made of **nodes**. The top node is the **root**. Each node can have a **left** and a **right** child. A node with no children is a **leaf**. The **depth** of a node is how many steps it is below the root, and the **height** of a tree is the number of levels.

Here is the node class the judge gives you (you never have to paste it):

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val        # the number stored here
        self.left = left      # another TreeNode, or None
        self.right = right    # another TreeNode, or None
```

In tests a tree is written as a **level-order list**: row by row, left to right, with `None` for a missing child. `[1, 2, 3, None, 4]` means 1 is the root, 2 and 3 are its children, 2 has no left child and has 4 as its right child.

The big idea: **each child is itself the root of a smaller tree** (a **subtree**). So a tree question about the whole tree usually becomes "answer it for the left subtree, answer it for the right subtree, combine." That is recursion.

There are two ways to walk a tree:

- **DFS (depth-first search):** go all the way down one branch before backing up. Usually written as recursion.
- **BFS (breadth-first search):** visit the tree one level at a time using a queue.""",
    sections=[
        dict(heading="How to think recursively: trust the call", body="""Beginners try to follow every recursive call in their head and get lost. Don't. Use this recipe instead:

1. **Define what the function returns** for any subtree, in one sentence. Example: "`max_depth(node)` returns the number of levels in the tree rooted at `node`."
2. **Base case:** what is the answer for an empty tree (`node is None`)? For depth it is 0.
3. **Trust the call:** assume `max_depth(node.left)` already gives the right answer for the left subtree. You do not check how. You just use it.
4. **Combine:** with the left answer and the right answer in hand, what is the answer for this node? `1 + max(left, right)`.

If steps 1 to 4 are right, the whole function is right. This is the same logic as a proof by induction.

When the answer you return is **different** from the answer the problem asks for (like diameter, where you return a height but track the longest path), keep the real answer in a variable outside the recursion (`self.best` or a `nonlocal`)."""),
        dict(heading="Preorder, inorder, postorder", body="""These are the three DFS orders. They differ only in **when** you handle the current node compared to its children:

| Order | Visit order | Use it when |
| --- | --- | --- |
| Preorder | node, left, right | you pass information **down** (the path so far, the max seen so far, copying a tree) |
| Inorder | left, node, right | the tree is a BST and you want values in **sorted** order |
| Postorder | left, right, node | you need the children's answers **first** (height, balanced, diameter, path sums) |

```python
def dfs(node):
    if node is None:
        return
    # preorder work goes here
    dfs(node.left)
    # inorder work goes here
    dfs(node.right)
    # postorder work goes here
```""", visual=2),
        dict(heading="BFS with a deque", body="""BFS uses a **queue**: first in, first out. In Python use `collections.deque`, because `popleft()` is O(1). A plain list's `pop(0)` is O(n) since every item shifts.

The trick for level-by-level answers: at the start of each level, `len(q)` is exactly the number of nodes on that level. Loop that many times, and the children you add go to the **next** level.

```python
q = deque([root])
while q:
    for _ in range(len(q)):   # one level
        node = q.popleft()
        if node.left: q.append(node.left)
        if node.right: q.append(node.right)
```

Pick BFS when the question is about levels, rows, the first node you can see from a side, or the shortest number of steps.""", visual=1),
        dict(heading="The BST property", body="""A **binary search tree (BST)** is a binary tree where, for **every** node, all values in its left subtree are smaller and all values in its right subtree are bigger.

Two consequences you will use again and again:

- **Search like binary search:** if the target is smaller than `node.val`, go left; if bigger, go right. On a balanced BST that is O(log n).
- **Inorder gives sorted order.** So "kth smallest" is "the kth value in an inorder walk", and "is this a valid BST" is "is the inorder walk strictly increasing".

Careful: it is not enough that each node is bigger than its left child and smaller than its right child. The rule is about the **whole** subtree. In `[5, 1, 6, None, None, 3, 7]`, 3 is less than its parent 6, but it sits in the right subtree of 5, so it must be bigger than 5. Not a BST."""),
    ],
    template="""# DFS (recursive): answer for a node = combine answers of its children
def dfs(node):
    if node is None:                 # base case: empty subtree
        return BASE_VALUE            # 0 for counts/heights, True for checks...
    left = dfs(node.left)            # trust it: answer for the left subtree
    right = dfs(node.right)          # answer for the right subtree
    return combine(node.val, left, right)   # answer for this subtree


# DFS passing information down (preorder): e.g. the max value on the path so far
def dfs_down(node, info):
    if node is None:
        return
    new_info = update(info, node.val)   # include this node in the info
    dfs_down(node.left, new_info)       # each child gets its own copy
    dfs_down(node.right, new_info)


# BFS (level by level)
def bfs(root):
    if root is None:                 # nothing to visit
        return []
    out, q = [], deque([root])       # deque gives O(1) popleft
    while q:
        level = []
        for _ in range(len(q)):      # nodes currently in q = one full level
            node = q.popleft()       # oldest node first
            level.append(node.val)   # do the work for this node
            if node.left:
                q.append(node.left)  # next level, left to right
            if node.right:
                q.append(node.right)
        out.append(level)            # one finished level
    return out""",
    example=dict(
        title="Depth of a tree, one call at a time",
        problem="Find the number of levels in `[1, 2, 3, 4, 5, None, 6, None, None, 7]`. The deepest path is 1 -> 2 -> 5 -> 7.",
        walkthrough="""1. `max_depth(1)` cannot answer yet. It calls `max_depth(2)` and waits.
2. `max_depth(2)` calls `max_depth(4)`. Node 4 is a leaf: both children are None and return 0, so it returns `1 + max(0, 0) = 1`.
3. Back in `max_depth(2)`, the left side is 1. It now calls `max_depth(5)`, which calls `max_depth(7)`. Node 7 is a leaf and returns 1, so node 5 returns `1 + max(1, 0) = 2`.
4. `max_depth(2)` returns `1 + max(1, 2) = 3`.
5. `max_depth(1)` now calls the right side: node 3 has only a right child 6 (a leaf, returns 1), so node 3 returns 2.
6. `max_depth(1)` returns `1 + max(3, 2) = 4`.

Notice that no call needed to know how its children computed their answers. Each one just trusted them.""",
        visual=0,
    ),
    visuals=[
        dict(title="DFS recursion: max depth and the call stack", code=DFS_CODE, trace=trace_dfs_depth),
        dict(title="BFS level order with a queue", code=BFS_CODE, trace=trace_bfs),
        dict(title="Inorder traversal of a BST gives sorted values", code=INORDER_CODE, trace=trace_inorder),
    ],
    complexity="""- **Time O(n):** DFS and BFS each visit every node once and do O(1) work there. n is the number of nodes.
- **Space O(h) for DFS:** the call stack holds one call per level of the current path. h is the height: about log n for a balanced tree, but up to n for a tree that is a straight line.
- **Space O(w) for BFS:** the queue holds at most one level, and the widest level w can be about n/2.
- **BST search:** O(h), which is O(log n) when the tree is balanced.""",
    interview="""A good script for tree questions:

1. "I'll solve this with DFS because the answer for a node depends on its children's answers." (or "BFS because it asks about levels")
2. "My helper returns X for a subtree. Base case: an empty tree gives Y."
3. "For a node I combine the left and right answers like this..."
4. "Every node is visited once, so O(n) time, and the recursion uses O(h) space, which is O(n) in the worst case for a skewed tree."

Always mention the skewed tree case for space, and ask whether the tree is a BST, whether values can repeat, and whether it can be empty.""",
    mistakes=[
        "Forgetting the `if node is None` base case, which gives `AttributeError: 'NoneType' object has no attribute 'left'`.",
        "Treating a leaf check (`not node.left and not node.right`) and an empty check (`node is None`) as the same thing. Root-to-leaf path problems need the leaf check.",
        "Calling the recursion but not using or returning its result, like writing `self.dfs(node.left)` when you meant `left = self.dfs(node.left)`.",
        "Checking only parent and child for a BST instead of carrying the allowed (low, high) range down the tree.",
        "Using `list.pop(0)` for BFS. It is O(n) per pop. Use `deque.popleft()`.",
        "Sharing one mutable list across recursive calls by accident, so values from one branch leak into another. Append before the calls and pop after (backtrack), or pass a new value.",
    ],
    quiz=[
        dict(q="Which traversal of a binary search tree visits the values in sorted order?",
             options=["Preorder", "Inorder", "Postorder", "Level order"], answer=1,
             explain="Inorder is left, node, right. In a BST everything on the left is smaller and everything on the right is bigger, so this order is sorted."),
        dict(q="To compute the height of a tree you need the children's heights first. Which DFS order is that?",
             options=["Preorder", "Inorder", "Postorder", "It has to be BFS"], answer=2,
             explain="Postorder handles the node after both children return, so their answers are ready to combine."),
        dict(q="Why use `collections.deque` instead of a list for BFS?",
             options=["Lists cannot hold TreeNode objects", "`deque.popleft()` is O(1) while `list.pop(0)` is O(n)", "deque sorts the nodes", "deque removes duplicates"],
             answer=1, explain="Removing the first item of a list shifts every other item. A deque removes from the front in constant time."),
        dict(q="What is the space complexity of recursive DFS on a tree that is a straight line of n nodes?",
             options=["O(1)", "O(log n)", "O(n)", "O(n^2)"], answer=2,
             explain="The call stack holds one call per level, and a straight line has n levels."),
        dict(q="In a BST, node 10 has a right child 15, and 15 has a left child 8. Is that valid?",
             options=["Yes, 8 < 15", "No, 8 is in 10's right subtree so it must be bigger than 10", "Yes, BSTs only compare parent and child", "Only if 8 is a leaf"],
             answer=1, explain="The BST rule applies to whole subtrees. Everything to the right of 10 must be bigger than 10."),
    ],
    order=["tr-mirror", "tr-max-depth", "tr-same", "tr-symmetric", "tr-path-sum", "tr-diameter", "tr-balanced", "tr-subtree",
           "tr-level-order", "tr-level-avg", "tr-right-view", "tr-zigzag", "tr-good-nodes", "tr-bst-min-gap", "tr-validate-bst",
           "tr-kth-smallest", "tr-lca-bst", "tr-lca-binary", "tr-root-leaf-numbers", "tr-count-complete", "tr-flatten",
           "tr-build-pre-in", "tr-bst-iterator", "tr-max-path", "tr-codec"],
)


# ---------- Problems ----------

PROBLEMS = []

# Shared edge-case trees
EMPTY = []
ONE = [7]
LEFT_CHAIN = [1, 2, None, 3, None, 4]
RIGHT_CHAIN = [1, None, 2, None, 3, None, 4]
FULL7 = [4, 2, 6, 1, 3, 5, 7]
NEG = [-3, -9, -20, None, None, -15, -7]
SAME_VALS = [5, 5, 5, 5, None, None, 5]

# ===== Easy =====

PROBLEMS.append(dict(
    id="tr-mirror",
    title="Flip a Tree Left to Right",
    difficulty="Easy",
    tags=["Tree", "DFS", "Recursion"],
    statement="""A photo editor stores a family chart as a binary tree. To print it mirrored, every node's left and right children must swap places, at every level.

Given the `root` of a binary tree, mirror it (swap the left and right child of every node) and return the root of the mirrored tree.""",
    fn="mirror_tree",
    params=[("root", "Optional[TreeNode]")],
    ret="Optional[TreeNode]",
    examples=[
        dict(args=[[4, 2, 7, 1, 3, 6, 9]], explain="Every pair of children swaps. Level 2 becomes 7, 2 and level 3 becomes 9, 6, 3, 1."),
        dict(args=[[1, 2]], explain="2 was the left child of 1. Now it is the right child, so the level-order list has a None gap first."),
        dict(args=[[]], explain="An empty tree mirrors to an empty tree."),
    ],
    constraints=["0 <= number of nodes <= 100", "-100 <= Node.val <= 100"],
    hints=[
        "Define the job for one node: what should happen to its two children?",
        "After swapping the two children of the root, are the subtrees themselves mirrored yet?",
        "Mirror the left subtree and the right subtree with the same function, then attach them swapped. An empty tree is the base case.",
    ],
    solution="""class Solution:
    def mirror_tree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        if root is None:
            return None
        root.left, root.right = self.mirror_tree(root.right), self.mirror_tree(root.left)
        return root
""",
    walkthrough=[
        ["def mirror_tree(self, root):", "Promise: this returns the root of the mirrored version of the subtree starting at `root`."],
        ["if root is None: return None", "Base case. The mirror of nothing is nothing. This also stops the recursion at missing children."],
        ["self.mirror_tree(root.right), self.mirror_tree(root.left)", "Trust the call: these give back the mirrored right subtree and the mirrored left subtree. Python evaluates the whole right side first."],
        ["root.left, root.right = ...", "Tuple assignment puts the mirrored right subtree on the left and the mirrored left subtree on the right, in one step, so nothing is overwritten too early."],
        ["return root", "The node itself stays the root, only its children moved."],
    ],
    approach="Postorder-style recursion: mirror both subtrees, then attach them in swapped positions. Each node is touched once.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[EMPTY], note="empty tree"),
        dict(args=[ONE], note="single node"),
        dict(args=[[1, None, 2]], note="only a right child"),
        dict(args=[LEFT_CHAIN], note="left-leaning chain becomes right-leaning"),
        dict(args=[FULL7], note="full tree of 7 nodes"),
        dict(args=[NEG], note="negative values"),
        dict(args=[SAME_VALS], note="all values equal: shape still must flip"),
        dict(args=[[1, 2, 3, None, 4, 5]], note="uneven gaps"),
    ],
    gen=lambda r: [_rt(r, 0, 20)],
    brute="""class Solution:
    def mirror_tree(self, root):
        q = deque([root])
        while q:
            node = q.popleft()
            if node is None:
                continue
            node.left, node.right = node.right, node.left
            q.append(node.left)
            q.append(node.right)
        return root
""",
    guided=[
        dict(kind="mcq", q="What should `mirror_tree(None)` return?",
             options=["0", "None", "An empty TreeNode()", "It raises an error"], answer=1,
             explain="An empty tree mirrored is still empty, so return None. This base case is what stops the recursion at missing children."),
        dict(kind="mcq", q="You swap only the root's two children. Is the tree mirrored now?",
             options=["Yes, that's all there is", "No, every node below also needs its children swapped", "Only if the tree has 3 nodes", "Only for a BST"],
             answer=1, explain="Swapping the root only moves whole subtrees. Inside them nothing changed. So mirror each subtree too, which is the same problem on a smaller tree: recursion."),
        dict(kind="mcq", q="Trust the recursive call: `self.mirror_tree(root.left)` returns...",
             options=["The left subtree, unchanged", "The mirrored left subtree", "The number of nodes swapped", "The right subtree"], answer=1,
             explain="That is the promise of the function. You don't need to trace how it does it."),
        dict(kind="fill", q="Fill in the swap so the mirrored right subtree goes on the left.",
             code="root.left, root.right = self.mirror_tree(root.___), self.mirror_tree(root.___)",
             blanks=["right", "left"], explain="The new left is the mirrored old right, and the new right is the mirrored old left. The tuple assignment evaluates both calls before assigning."),
    ],
    mistake_hints={"AttributeError": "You touched `.left` or `.right` on None. Return early when `root is None`.",
                   "wrong": "If you wrote `root.left = ...` and then `root.right = ...` on two lines, the second line uses the already-changed left. Use one tuple assignment or a temp variable."},
))

PROBLEMS.append(dict(
    id="tr-max-depth",
    title="How Many Levels Deep",
    difficulty="Easy",
    tags=["Tree", "DFS", "BFS", "Recursion"],
    statement="""A company's reporting chart is a binary tree with the CEO at the root. Management wants to know how many levels the chart has.

Given the `root` of a binary tree, return the number of nodes on the longest path from the root down to a leaf. An empty tree has 0 levels.""",
    fn="deepest_level",
    params=[("root", "Optional[TreeNode]")],
    ret="int",
    examples=[
        dict(args=[[3, 9, 20, None, None, 15, 7]], explain="The longest paths are 3 -> 20 -> 15 and 3 -> 20 -> 7, which have 3 nodes."),
        dict(args=[[1, None, 2]], explain="1 -> 2 has 2 nodes."),
    ],
    constraints=["0 <= number of nodes <= 1000", "-100 <= Node.val <= 100"],
    hints=[
        "If you knew the depth of the left subtree and of the right subtree, could you answer for the root?",
        "The root adds one level on top of the deeper of its two subtrees.",
        "Base case: the depth of an empty tree is 0. Then return `1 + max(left, right)`.",
    ],
    solution="""class Solution:
    def deepest_level(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        left = self.deepest_level(root.left)
        right = self.deepest_level(root.right)
        return 1 + max(left, right)
""",
    walkthrough=[
        ["if root is None: return 0", "Base case: an empty subtree has no levels. Leaves reach this for both children."],
        ["left = self.deepest_level(root.left)", "Trust the call: this is the depth of the left subtree."],
        ["right = self.deepest_level(root.right)", "And the depth of the right subtree."],
        ["return 1 + max(left, right)", "The root is one more level on top of the deeper side. A leaf gets 1 + max(0, 0) = 1."],
    ],
    approach="Postorder DFS: each node's depth is 1 plus the larger depth of its children. See the DFS visual in the lesson.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[EMPTY], note="empty tree has depth 0"),
        dict(args=[ONE], note="single node has depth 1"),
        dict(args=[LEFT_CHAIN], note="left chain: depth equals node count"),
        dict(args=[RIGHT_CHAIN], note="right chain"),
        dict(args=[FULL7], note="full balanced tree"),
        dict(args=[[1, 2, 3, 4, None, None, None, 5]], note="deepest leaf is on the far left"),
        dict(args=[NEG], note="negative values do not matter"),
        dict(args=[list(range(1, 101))], note="100-node complete tree"),
    ],
    gen=lambda r: [_rt(r, 0, 40)],
    brute="""class Solution:
    def deepest_level(self, root):
        if root is None:
            return 0
        q, levels = deque([root]), 0
        while q:
            levels += 1
            for _ in range(len(q)):
                n = q.popleft()
                if n.left: q.append(n.left)
                if n.right: q.append(n.right)
        return levels
""",
    guided=[
        dict(kind="mcq", q="What does a function `depth(node)` need to return for `node = None`?",
             options=["1", "0", "-1", "None"], answer=1,
             explain="An empty tree has no levels. With 0 here, a leaf correctly gets 1 + max(0, 0) = 1."),
        dict(kind="mcq", q="The left subtree has depth 3 and the right subtree has depth 5. What is the depth of the whole tree?",
             options=["5", "6", "8", "9"], answer=1,
             explain="The longest path goes down the deeper side (5) plus the root itself: 1 + max(3, 5) = 6."),
        dict(kind="fill", q="Complete the recursive case.",
             code="left = self.deepest_level(root.left)\nright = self.deepest_level(root.right)\nreturn ___ + max(___, ___)",
             blanks=["1", "left", "right"], explain="Count the root (the 1) on top of the deeper subtree."),
    ],
    mistake_hints={"wrong": "Did you return `max(left, right)` without the `1 +`? Or return 1 for an empty tree? The empty tree must give 0.",
                   "RecursionError": "Make sure the base case `if root is None: return 0` comes before any recursive call."},
))

PROBLEMS.append(dict(
    id="tr-same",
    title="Identical Twin Trees",
    difficulty="Easy",
    tags=["Tree", "DFS", "Recursion"],
    statement="""Two backup servers each store a binary tree. The backup is healthy only if both trees are exactly the same: same shape and the same value in every matching position.

Given the roots `p` and `q` of two binary trees, return `True` if they are identical and `False` otherwise.""",
    fn="same_tree",
    params=[("p", "Optional[TreeNode]"), ("q", "Optional[TreeNode]")],
    ret="bool",
    examples=[
        dict(args=[[1, 2, 3], [1, 2, 3]], explain="Same shape and same values."),
        dict(args=[[1, 2], [1, None, 2]], explain="The values match, but 2 is a left child in one tree and a right child in the other."),
        dict(args=[[1, 2, 1], [1, 1, 2]], explain="Same shape, but the children's values are in different places."),
    ],
    constraints=["0 <= number of nodes in each tree <= 100", "-10^4 <= Node.val <= 10^4"],
    hints=[
        "Compare the roots first. What are all the ways two roots can differ?",
        "There are three quick cases: both None, exactly one None, or values differ.",
        "If the roots match, the trees are the same only if the left subtrees are the same AND the right subtrees are the same.",
    ],
    solution="""class Solution:
    def same_tree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        if p is None and q is None:
            return True
        if p is None or q is None or p.val != q.val:
            return False
        return self.same_tree(p.left, q.left) and self.same_tree(p.right, q.right)
""",
    walkthrough=[
        ["if p is None and q is None: return True", "Two empty trees are identical. This is the base case that ends every successful branch."],
        ["if p is None or q is None", "Exactly one is empty (we know they are not both empty), so the shapes differ."],
        ["or p.val != q.val: return False", "Both exist but hold different values. Python checks the None tests first, so `.val` is safe here."],
        ["return self.same_tree(p.left, q.left) and self.same_tree(p.right, q.right)", "Roots match, so compare left with left and right with right. `and` stops early if the left side already failed."],
    ],
    approach="Walk both trees together. At each pair of positions, handle the None cases, compare values, then recurse on the matching children.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[[], []], note="both empty"),
        dict(args=[[1], []], note="one empty, one not"),
        dict(args=[[], [1]], note="other one empty"),
        dict(args=[[1], [2]], note="single nodes with different values"),
        dict(args=[FULL7, FULL7], note="identical full trees"),
        dict(args=[[1, 2, 3, 4], [1, 2, 3, None, 4]], note="differ only at the deepest level"),
        dict(args=[[0, -1], [0, -1]], note="zero and negative values"),
        dict(args=[[5, 5, 5, 5], [5, 5, 5, None, 5]], note="all values equal, shape differs"),
    ],
    gen=lambda r: _gen_same(r),
    brute="""class Solution:
    def same_tree(self, p, q):
        return tree_values(p) == tree_values(q)
""",
    guided=[
        dict(kind="mcq", q="`p` is None and `q` is a node with value 3. What should you return?",
             options=["True", "False", "Recurse on the children", "Compare 3 with 0"], answer=1,
             explain="One tree has a node where the other has nothing, so the shapes differ."),
        dict(kind="mcq", q="Both roots have value 1. What decides the answer now?",
             options=["Nothing, return True", "Whether the left subtrees match AND the right subtrees match", "Whether the left subtrees OR the right subtrees match", "The number of nodes"], answer=1,
             explain="Both sides must be identical, so combine the two recursive answers with `and`."),
        dict(kind="fill", q="Fill in the recursive line.",
             code="return self.same_tree(p.___, q.left) ___ self.same_tree(p.right, q.___)",
             blanks=["left", "and", "right"], explain="Compare matching positions: left with left, right with right, and both must be True."),
    ],
    mistake_hints={"AttributeError": "Check for None before reading `.val`. Handle 'both None' and 'one None' first.",
                   "wrong": "Comparing only the lists of values (like an inorder walk) misses shape differences. Compare position by position."},
))


def _gen_same(r):
    t = _rt(r, 0, 12, -5, 5)
    roll = r.random()
    if roll < 0.4:
        return [t, list(t)]
    root = _nest(t)
    if root is not None and roll < 0.7:
        n = r.choice(_nodes(root))
        n[0] += r.choice([-1, 1])
        return [t, _level(root)]
    return [t, _rt(r, 0, 12, -5, 5)]


PROBLEMS.append(dict(
    id="tr-symmetric",
    title="Mirror-Balanced Tree",
    difficulty="Easy",
    tags=["Tree", "DFS", "Recursion"],
    statement="""A designer wants a tree-shaped logo that looks the same in a mirror. Given the `root` of a binary tree, return `True` if the tree is a mirror image of itself around its center line, and `False` otherwise.

That means the left subtree must be the mirror image of the right subtree: same shape flipped, and the same values in mirrored positions.""",
    fn="is_mirror_symmetric",
    params=[("root", "Optional[TreeNode]")],
    ret="bool",
    examples=[
        dict(args=[[1, 2, 2, 3, 4, 4, 3]], explain="Each value on the left is matched by the same value in the mirrored spot on the right."),
        dict(args=[[1, 2, 2, None, 3, None, 3]], explain="Both 3s are right children. In a mirror one would be a left child."),
    ],
    constraints=["0 <= number of nodes <= 1000", "-100 <= Node.val <= 100", "An empty tree counts as symmetric."],
    hints=[
        "This is like the identical-trees problem, but with two subtrees compared in a crossed way.",
        "Write a helper `mirror(a, b)` that says whether tree a is the mirror of tree b.",
        "For a and b to be mirrors: values equal, a.left mirrors b.right, and a.right mirrors b.left.",
    ],
    solution="""class Solution:
    def is_mirror_symmetric(self, root: Optional[TreeNode]) -> bool:
        def mirror(a, b):
            if a is None and b is None:
                return True
            if a is None or b is None or a.val != b.val:
                return False
            return mirror(a.left, b.right) and mirror(a.right, b.left)

        return root is None or mirror(root.left, root.right)
""",
    walkthrough=[
        ["def mirror(a, b):", "Helper with a clear promise: True when subtree a is the mirror image of subtree b."],
        ["if a is None and b is None: return True", "Two empty spots mirror each other."],
        ["if a is None or b is None or a.val != b.val: return False", "One side has a node and the other doesn't, or the values differ."],
        ["return mirror(a.left, b.right) and mirror(a.right, b.left)", "The crossing is the whole trick: outer children compare with outer children, inner with inner."],
        ["return root is None or mirror(root.left, root.right)", "An empty tree is symmetric. Otherwise the root's two subtrees must mirror each other."],
    ],
    approach="Compare the left and right subtrees with a helper that walks them in mirrored order (left with right, right with left).",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[EMPTY], note="empty tree is symmetric"),
        dict(args=[ONE], note="single node is symmetric"),
        dict(args=[[1, 2]], note="only one child"),
        dict(args=[[1, 2, 2]], note="two equal children"),
        dict(args=[[1, 2, 3]], note="two different children"),
        dict(args=[[1, 2, 2, 2, None, 2]], note="all values equal but shape not mirrored"),
        dict(args=[[1, -2, -2, 3, None, None, 3]], note="negative values, mirrored shape"),
        dict(args=[[1, 2, 2, 3, 4, 4, 3, 5, 6, 7, 8, 8, 7, 6, 5]], note="deeper full symmetric tree"),
    ],
    gen=lambda r: [_gen_sym(r)],
    brute="""class Solution:
    def is_mirror_symmetric(self, root):
        def flip(n):
            if n is None:
                return None
            return TreeNode(n.val, flip(n.right), flip(n.left))
        if root is None:
            return True
        return tree_values(root.left) == tree_values(flip(root.right))
""",
))


def _gen_sym(r):
    left = _nest(_rt(r, 0, 8, -3, 3))
    root = [r.randint(-3, 3), left, _mirror(left)]
    if r.random() < 0.5 and left is not None:
        n = r.choice(_nodes(root))
        if r.random() < 0.5:
            n[0] += 1
        else:
            n[1], n[2] = n[2], n[1]
    return _level(root)


PROBLEMS.append(dict(
    id="tr-path-sum",
    title="Exact Budget Route",
    difficulty="Easy",
    tags=["Tree", "DFS"],
    statement="""A hiking map is a binary tree: each node is a stop with a cost, and you always start at the root and walk down until you reach a leaf (a stop with no children).

Given the `root` and an integer `target`, return `True` if some root-to-leaf route has costs that add up to exactly `target`. An empty tree has no routes.""",
    fn="has_target_path",
    params=[("root", "Optional[TreeNode]"), ("target", "int")],
    ret="bool",
    examples=[
        dict(args=[[5, 4, 8, 11, None, 13, 4, 7, 2], 22], explain="5 + 4 + 11 + 2 = 22, and 2 is a leaf."),
        dict(args=[[1, 2, 3], 5], explain="The routes are 1 -> 2 (sum 3) and 1 -> 3 (sum 4). Neither is 5."),
        dict(args=[[1, 2], 1], explain="The root alone sums to 1, but the root is not a leaf, so it does not count."),
    ],
    constraints=["0 <= number of nodes <= 1000", "-1000 <= Node.val <= 1000", "-10^5 <= target <= 10^5"],
    hints=[
        "As you walk down, what is left of the budget after paying for the current node?",
        "Pass `target - node.val` to the children.",
        "Only a leaf can finish a route. At a leaf, check whether the remaining budget is exactly its value.",
    ],
    solution="""class Solution:
    def has_target_path(self, root: Optional[TreeNode], target: int) -> bool:
        if root is None:
            return False
        if root.left is None and root.right is None:
            return root.val == target
        rest = target - root.val
        return self.has_target_path(root.left, rest) or self.has_target_path(root.right, rest)
""",
    walkthrough=[
        ["if root is None: return False", "No node, no route. This also covers a node with only one child: the missing side simply fails."],
        ["if root.left is None and root.right is None:", "This is a leaf, the only place a route can end."],
        ["return root.val == target", "The route works if this last cost uses exactly the remaining budget."],
        ["rest = target - root.val", "Pay for this stop. The children must make up what is left. This is information passed down (preorder)."],
        ["return ... or ...", "A valid route exists if either side has one. `or` stops as soon as one side says True."],
    ],
    approach="DFS that carries the remaining budget down. Check the budget only at leaves.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[[], 0], note="empty tree with target 0 has no route"),
        dict(args=[[3], 3], note="single node equal to target"),
        dict(args=[[3], 4], note="single node not equal"),
        dict(args=[[1, 2], 1], note="root alone is not a leaf"),
        dict(args=[[-2, None, -3], -5], note="negative values"),
        dict(args=[[1, -1, None, 1, None, -1], 0], note="partial sums hit the target before the leaf"),
        dict(args=[[0, 0, 0, 0], 0], note="zeros everywhere"),
        dict(args=[LEFT_CHAIN, 10], note="long chain whose full sum is the target"),
    ],
    gen=lambda r: _gen_path_sum(r),
    brute="""class Solution:
    def has_target_path(self, root, target):
        sums = []
        def walk(n, acc):
            if n is None:
                return
            acc += n.val
            if not n.left and not n.right:
                sums.append(acc)
            walk(n.left, acc)
            walk(n.right, acc)
        walk(root, 0)
        return target in sums
""",
    mistake_hints={"wrong": "Did you return True when the budget hits zero at a node that is not a leaf? Or treat a None child as a finished route? Only leaves end a route."},
))


def _gen_path_sum(r):
    t = _rt(r, 0, 15, -10, 10)
    sums = _leaf_sums(_nest(t))
    target = r.choice(sums) if sums and r.random() < 0.5 else r.randint(-20, 20)
    return [t, target]


PROBLEMS.append(dict(
    id="tr-diameter",
    title="Longest Trail Between Two Stops",
    difficulty="Easy",
    tags=["Tree", "DFS"],
    statement="""A park's trails form a binary tree. Rangers want the length of the longest trail between any two stops, measured as the number of edges (links between a parent and a child) on the path. The path does not have to pass through the root.

Given the `root`, return that length. A tree with 0 or 1 nodes has length 0.""",
    fn="longest_path_edges",
    params=[("root", "Optional[TreeNode]")],
    ret="int",
    examples=[
        dict(args=[[1, 2, 3, 4, 5]], explain="4 -> 2 -> 1 -> 3 (or 5 -> 2 -> 1 -> 3) uses 3 edges."),
        dict(args=[[1, 2, None, 3, 4, 5, None, None, 6]], explain="The longest path is 5 -> 3 -> 2 -> 4 -> 6, 4 edges, and it never touches the root."),
    ],
    constraints=["0 <= number of nodes <= 1000", "-100 <= Node.val <= 100"],
    hints=[
        "Any path has one highest node where it turns. At that node, how long can the path be?",
        "Through a node, the longest path goes down the left as far as possible and down the right as far as possible: left height + right height.",
        "Write a height function, and while it runs, update a best-so-far answer with left + right at every node.",
    ],
    solution="""class Solution:
    def longest_path_edges(self, root: Optional[TreeNode]) -> int:
        best = 0

        def height(node):
            nonlocal best
            if node is None:
                return 0
            left = height(node.left)
            right = height(node.right)
            best = max(best, left + right)
            return 1 + max(left, right)

        height(root)
        return best
""",
    walkthrough=[
        ["best = 0", "The real answer lives here. The helper returns something else (a height), so we track the answer on the side."],
        ["def height(node):", "Promise: number of nodes on the longest downward path from `node`. That is also the number of edges from the node's parent down."],
        ["nonlocal best", "Lets the inner function change `best` from the outer function. Without it, `best = ...` would make a new local variable."],
        ["left = height(node.left); right = height(node.right)", "Postorder: get both children's heights first."],
        ["best = max(best, left + right)", "The longest path that turns at this node goes `left` edges down the left and `right` edges down the right."],
        ["return 1 + max(left, right)", "What the parent needs: how far down it can go through this node."],
        ["height(root); return best", "Run the walk for its side effect, then return the tracked answer."],
    ],
    approach="Compute heights with postorder DFS. At every node, left height + right height is the longest path that bends there. Keep the maximum.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[EMPTY], note="empty tree"),
        dict(args=[ONE], note="single node has no edges"),
        dict(args=[[1, 2]], note="two nodes, one edge"),
        dict(args=[LEFT_CHAIN], note="chain: path is the whole chain"),
        dict(args=[FULL7], note="full tree: path goes through the root"),
        dict(args=[[1, 2, None, 3, 4, 5, None, None, 6, 7, None, None, 8]], note="best path stays inside the left subtree"),
        dict(args=[NEG], note="values do not matter, only shape"),
        dict(args=[[1, 2, 3, None, None, 4, 5, 6, None, None, 7]], note="best path inside the right subtree"),
    ],
    gen=lambda r: [_rt(r, 0, 30)],
    brute="""class Solution:
    def longest_path_edges(self, root):
        adj = defaultdict(list)
        nodes = []
        q = deque([root] if root else [])
        while q:
            n = q.popleft()
            nodes.append(n)
            for c in (n.left, n.right):
                if c:
                    adj[id(n)].append(c)
                    adj[id(c)].append(n)
                    q.append(c)
        best = 0
        for s in nodes:
            dist = {id(s): 0}
            q = deque([s])
            while q:
                n = q.popleft()
                for m in adj[id(n)]:
                    if id(m) not in dist:
                        dist[id(m)] = dist[id(n)] + 1
                        q.append(m)
            best = max(best, max(dist.values()))
        return best
""",
    mistake_hints={"wrong": "The longest path might not pass through the root. Update the best answer at every node, not just at the root. Also count edges, not nodes.",
                   "UnboundLocalError": "Add `nonlocal best` inside the helper, or store it as `self.best`."},
))

PROBLEMS.append(dict(
    id="tr-balanced",
    title="Evenly Built Tree",
    difficulty="Easy",
    tags=["Tree", "DFS"],
    statement="""A tree is **height-balanced** if, at every node, the heights of its left and right subtrees differ by at most 1.

Given the `root` of a binary tree, return `True` if it is height-balanced and `False` otherwise. An empty tree is balanced.""",
    fn="is_height_balanced",
    params=[("root", "Optional[TreeNode]")],
    ret="bool",
    examples=[
        dict(args=[[3, 9, 20, None, None, 15, 7]], explain="At the root, heights are 1 and 2. At 20 they are 1 and 1. Every node is fine."),
        dict(args=[[1, 2, 2, 3, 3, None, None, 4, 4]], explain="At the root the left height is 3 and the right height is 1."),
        dict(args=[[1, 2, 3, 4, None, None, 5, 6, None, None, 7]], explain="The root looks fine (3 and 3), but node 2 has heights 2 and 0."),
    ],
    constraints=["0 <= number of nodes <= 1000", "-10^4 <= Node.val <= 10^4"],
    hints=[
        "Checking the root alone is not enough: every node must pass.",
        "Calling a separate height function at every node is O(n^2). Can one pass compute heights and check balance together?",
        "Return the height from the helper, and return -1 as a signal that some subtree is already unbalanced.",
    ],
    solution="""class Solution:
    def is_height_balanced(self, root: Optional[TreeNode]) -> bool:
        def height(node):
            if node is None:
                return 0
            left = height(node.left)
            if left == -1:
                return -1
            right = height(node.right)
            if right == -1 or abs(left - right) > 1:
                return -1
            return 1 + max(left, right)

        return height(root) != -1
""",
    walkthrough=[
        ["def height(node):", "Promise: the height of the subtree, or -1 if any node inside it is unbalanced."],
        ["if node is None: return 0", "Empty subtree: height 0 and balanced."],
        ["left = height(node.left); if left == -1: return -1", "If the left side already failed, pass the failure up and skip the rest."],
        ["right = height(node.right)", "Height of the right side."],
        ["if right == -1 or abs(left - right) > 1: return -1", "Fail if the right side failed or if this node itself is lopsided."],
        ["return 1 + max(left, right)", "This subtree is balanced. Report its real height."],
        ["return height(root) != -1", "The whole tree is balanced exactly when no failure reached the top."],
    ],
    approach="One postorder DFS that returns the height, using -1 as a failure signal so each node is visited once.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[EMPTY], note="empty tree"),
        dict(args=[ONE], note="single node"),
        dict(args=[[1, 2]], note="two nodes is balanced"),
        dict(args=[[1, 2, None, 3]], note="chain of 3 is not balanced"),
        dict(args=[FULL7], note="full tree"),
        dict(args=[[1, 2, 3, 4, None, None, 5, 6, None, None, 7]], note="root fine but a child is unbalanced"),
        dict(args=[[1, 2, 3, 4, 5, None, None, 6]], note="left subtree is fine inside but the root heights differ by 2"),
        dict(args=[list(range(1, 32))], note="31-node full tree"),
    ],
    gen=lambda r: [list(range(1, r.randint(1, 30))) if r.random() < 0.3 else _rt(r, 0, 12)],
    brute="""class Solution:
    def is_height_balanced(self, root):
        def h(n):
            return 0 if n is None else 1 + max(h(n.left), h(n.right))
        def ok(n):
            if n is None:
                return True
            return abs(h(n.left) - h(n.right)) <= 1 and ok(n.left) and ok(n.right)
        return ok(root)
""",
    mistake_hints={"wrong": "Only checking the root's two heights misses unbalanced nodes deeper down. Every node must pass.",
                   "TLE": "Calling a height function from every node repeats work. Return the height and the balanced result from one pass."},
))

PROBLEMS.append(dict(
    id="tr-subtree",
    title="Find the Pattern Branch",
    difficulty="Easy",
    tags=["Tree", "DFS"],
    statement="""Given the roots of two binary trees `root` and `sub`, return `True` if `root` contains a node whose whole subtree (that node and everything below it) is identical to `sub`, and `False` otherwise.

A tree counts as a subtree of itself.""",
    fn="contains_subtree",
    params=[("root", "Optional[TreeNode]"), ("sub", "Optional[TreeNode]")],
    ret="bool",
    examples=[
        dict(args=[[3, 4, 5, 1, 2], [4, 1, 2]], explain="The node 4 in root has children 1 and 2 and nothing else, exactly like sub."),
        dict(args=[[3, 4, 5, 1, 2, None, None, None, None, 0], [4, 1, 2]], explain="Node 2 has an extra child 0, so the subtree at 4 is not identical."),
    ],
    constraints=["1 <= number of nodes in root <= 1000", "1 <= number of nodes in sub <= 100", "-10^4 <= Node.val <= 10^4"],
    hints=[
        "You already know how to test whether two trees are identical.",
        "Try every node of `root` as a possible starting point.",
        "`contains(root, sub)` is: same(root, sub) or contains(root.left, sub) or contains(root.right, sub).",
    ],
    solution="""class Solution:
    def contains_subtree(self, root: Optional[TreeNode], sub: Optional[TreeNode]) -> bool:
        def same(a, b):
            if a is None and b is None:
                return True
            if a is None or b is None or a.val != b.val:
                return False
            return same(a.left, b.left) and same(a.right, b.right)

        if root is None:
            return False
        if same(root, sub):
            return True
        return self.contains_subtree(root.left, sub) or self.contains_subtree(root.right, sub)
""",
    walkthrough=[
        ["def same(a, b):", "The identical-trees check from an earlier problem, reused as a helper."],
        ["if root is None: return False", "No nodes left to try as a starting point (sub is never empty)."],
        ["if same(root, sub): return True", "Does the subtree starting right here match?"],
        ["return self.contains_subtree(root.left, sub) or ...", "If not, maybe the match starts somewhere in the left or right subtree."],
    ],
    approach="For each node of `root`, run the identical-trees check against `sub`. Simple and fast enough for these sizes.",
    complexity=["O(n * m)", "O(h)"],
    tests=[
        dict(args=[[1], [1]], note="single node equal"),
        dict(args=[[1], [2]], note="single node different"),
        dict(args=[[1, 1], [1]], note="duplicate values: the leaf 1 matches"),
        dict(args=[[2, 2, None, 2], [2, 2]], note="duplicates: [2, 2] is not a full subtree anywhere"),
        dict(args=[FULL7, FULL7], note="tree is a subtree of itself"),
        dict(args=[FULL7, [6, 5, 7]], note="right subtree"),
        dict(args=[[1, 2, 3], [1, 2]], note="prefix of the root is not a subtree"),
        dict(args=[[-1, -2, -3], [-3]], note="negative leaf"),
    ],
    gen=lambda r: _gen_subtree(r),
    brute="""class Solution:
    def contains_subtree(self, root, sub):
        want = tree_values(sub)
        stack = [root]
        while stack:
            n = stack.pop()
            if n is None:
                continue
            if tree_values(n) == want:
                return True
            stack += [n.left, n.right]
        return False
""",
))


def _gen_subtree(r):
    t = _rt(r, 1, 20, 0, 3)
    if r.random() < 0.5:
        return [t, _level(r.choice(_nodes(_nest(t))))]
    return [t, _rt(r, 1, 4, 0, 3)]


PROBLEMS.append(dict(
    id="tr-level-avg",
    title="Average Score per Floor",
    difficulty="Easy",
    tags=["Tree", "BFS"],
    statement="""A building's sensors are arranged as a binary tree: the root is the top floor, its children the floor below, and so on. Each node holds a reading.

Given the `root`, return a list with the average reading of each level, from the top level down. Answers within 10^-5 of the true value are accepted. An empty tree gives an empty list.""",
    fn="level_averages",
    params=[("root", "Optional[TreeNode]")],
    ret="List[float]",
    compare="float",
    examples=[
        dict(args=[[3, 9, 20, None, None, 15, 7]], explain="Level 0: 3. Level 1: (9 + 20) / 2 = 14.5. Level 2: (15 + 7) / 2 = 11."),
        dict(args=[[1, 2, 3, 4]], explain="Levels are [1], [2, 3], [4]."),
    ],
    constraints=["0 <= number of nodes <= 1000", "-2^31 <= Node.val <= 2^31 - 1"],
    hints=[
        "This is about levels, so think BFS.",
        "Inside the BFS loop, `len(q)` at the start of a level is the number of nodes on it.",
        "Sum the values of one level, then divide by that count with `/` (true division).",
    ],
    solution="""class Solution:
    def level_averages(self, root: Optional[TreeNode]) -> List[float]:
        if root is None:
            return []
        out, q = [], deque([root])
        while q:
            size = len(q)
            total = 0
            for _ in range(size):
                node = q.popleft()
                total += node.val
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
            out.append(total / size)
        return out
""",
    walkthrough=[
        ["if root is None: return []", "No levels at all."],
        ["out, q = [], deque([root])", "Answers so far, and the BFS queue starting with the root."],
        ["size = len(q)", "Freeze the level size now, because the loop below adds the next level's nodes to the same queue."],
        ["for _ in range(size): node = q.popleft(); total += node.val", "Take exactly this level's nodes off the front and add up their values."],
        ["if node.left: q.append(node.left) ...", "Children go to the back for the next round."],
        ["out.append(total / size)", "`/` always gives a float in Python 3. (`//` would round down.)"],
    ],
    approach="BFS level by level, summing each level and dividing by its size.",
    complexity=["O(n)", "O(w)"],
    tests=[
        dict(args=[EMPTY], note="empty tree"),
        dict(args=[ONE], note="single node"),
        dict(args=[[1, 2]], note="average of one child"),
        dict(args=[[0, -1, 2]], note="negative and positive cancel partly"),
        dict(args=[[2147483647, 2147483647, 2147483647]], note="very large values (no overflow in Python)"),
        dict(args=[[5, 1, 2]], note="non-integer average 1.5"),
        dict(args=[LEFT_CHAIN], note="one node per level"),
        dict(args=[NEG], note="all negative"),
    ],
    gen=lambda r: [_rt(r, 0, 30)],
    brute="""class Solution:
    def level_averages(self, root):
        sums, counts = defaultdict(int), defaultdict(int)
        def walk(n, d):
            if n is None:
                return
            sums[d] += n.val
            counts[d] += 1
            walk(n.left, d + 1)
            walk(n.right, d + 1)
        walk(root, 0)
        return [sums[d] / counts[d] for d in range(len(sums))]
""",
    mistake_hints={"wrong": "Use `len(q)` at the START of each level, before adding children. Also use `/`, not `//`."},
))

PROBLEMS.append(dict(
    id="tr-bst-min-gap",
    title="Closest Two Prices in a BST",
    difficulty="Easy",
    tags=["Tree", "BST", "DFS"],
    statement="""A store keeps its distinct prices in a binary search tree (for every node, smaller values are in the left subtree and bigger values in the right subtree).

Given the `root`, return the smallest difference between the values of any two different nodes.""",
    fn="smallest_gap",
    params=[("root", "Optional[TreeNode]")],
    ret="int",
    examples=[
        dict(args=[[4, 2, 6, 1, 3]], explain="Sorted values are 1, 2, 3, 4, 6. Neighbors differ by 1 at best."),
        dict(args=[[50, 10, 90, None, 40, 70]], explain="Sorted: 10, 40, 50, 70, 90. The smallest gap is 50 - 40 = 10."),
    ],
    constraints=["2 <= number of nodes <= 1000", "0 <= Node.val <= 10^5", "The tree is a valid BST with distinct values."],
    hints=[
        "In a sorted list, the closest pair is always two neighbors.",
        "Which traversal of a BST gives the values in sorted order?",
        "During an inorder walk, remember the previous value and compare each new value with it.",
    ],
    solution="""class Solution:
    def smallest_gap(self, root: Optional[TreeNode]) -> int:
        best = float("inf")
        prev = None

        def inorder(node):
            nonlocal best, prev
            if node is None:
                return
            inorder(node.left)
            if prev is not None:
                best = min(best, node.val - prev)
            prev = node.val
            inorder(node.right)

        inorder(root)
        return best
""",
    walkthrough=[
        ["best = float('inf'); prev = None", "Best gap so far starts at infinity. `prev` is the value visited just before the current one."],
        ["inorder(node.left)", "Visit everything smaller first."],
        ["if prev is not None: best = min(best, node.val - prev)", "Values arrive in increasing order, so the gap to the previous value is positive and only neighbors matter."],
        ["prev = node.val", "This node becomes the previous one for whoever comes next."],
        ["inorder(node.right)", "Then everything bigger."],
    ],
    approach="Inorder traversal visits BST values in sorted order. The minimum gap is between consecutive values in that order.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[[1, None, 3]], note="two nodes"),
        dict(args=[[5, 4]], note="two nodes, left child"),
        dict(args=[[0, None, 100000]], note="largest possible gap"),
        dict(args=[[10, 5, 15, 1, 9, 11, 20]], note="closest pair is across the root (9 and 10)"),
        dict(args=[[1, None, 2, None, 3, None, 4]], note="right chain"),
        dict(args=[[100, 50, None, 25, None, 24]], note="closest pair deep in a left chain"),
        dict(args=[FULL7], note="full tree with gaps of 1"),
        dict(args=[[30, 10, 60, None, 20, 40, None, None, None, None, 55]], note="closest pair inside the right subtree"),
    ],
    gen=lambda r: [random_tree(r, r.randint(2, 25), 0, 300, bst=True)],
    brute="""class Solution:
    def smallest_gap(self, root):
        vals = sorted(v for v in tree_values(root) if v is not None)
        return min(b - a for a, b in zip(vals, vals[1:]))
""",
))

# ===== Medium =====

PROBLEMS.append(dict(
    id="tr-level-order",
    title="Read the Tree Row by Row",
    difficulty="Medium",
    tags=["Tree", "BFS"],
    statement="""Given the `root` of a binary tree, return its values grouped by level: a list of lists where the first inner list is the root's level, the next is the level below, and so on. Inside each level, list values from left to right.""",
    fn="levels",
    params=[("root", "Optional[TreeNode]")],
    ret="List[List[int]]",
    examples=[
        dict(args=[[3, 9, 20, None, None, 15, 7]], explain="Rows are [3], [9, 20], [15, 7]."),
        dict(args=[[1, None, 2, 3]], explain="2 is the right child of 1 and 3 is the left child of 2. One node per row."),
        dict(args=[[]]),
    ],
    constraints=["0 <= number of nodes <= 2000", "-1000 <= Node.val <= 1000"],
    hints=[
        "Which search visits nodes in order of their distance from the root?",
        "BFS with a queue visits level by level. The hard part is knowing where one level ends.",
        "At the start of each round, `len(q)` nodes are in the queue, and they are exactly one level.",
    ],
    solution="""class Solution:
    def levels(self, root: Optional[TreeNode]) -> List[List[int]]:
        if root is None:
            return []
        out, q = [], deque([root])
        while q:
            level = []
            for _ in range(len(q)):
                node = q.popleft()
                level.append(node.val)
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
            out.append(level)
        return out
""",
    walkthrough=[
        ["if root is None: return []", "Nothing to read."],
        ["out, q = [], deque([root])", "A deque so `popleft()` is O(1)."],
        ["while q:", "Each pass of this loop handles one whole level."],
        ["for _ in range(len(q)):", "`range(len(q))` is computed once, before any children are added, so it covers only the current level."],
        ["node = q.popleft(); level.append(node.val)", "Oldest node first, which is left to right within the level."],
        ["if node.left: ... if node.right: ...", "Children join the back of the queue, left before right, ready for the next level."],
        ["out.append(level)", "Save the finished row."],
    ],
    approach="BFS with a deque, processing the queue one level at a time. This is the exact template from the lesson's BFS visual.",
    complexity=["O(n)", "O(w)"],
    tests=[
        dict(args=[ONE], note="single node"),
        dict(args=[LEFT_CHAIN], note="left chain, one node per level"),
        dict(args=[RIGHT_CHAIN], note="right chain"),
        dict(args=[FULL7], note="full tree"),
        dict(args=[[1, 2, 3, None, 4, None, 5]], note="gaps in the middle of a level"),
        dict(args=[SAME_VALS], note="duplicate values"),
        dict(args=[NEG], note="negative values"),
        dict(args=[list(range(1, 64))], note="63-node full tree"),
    ],
    gen=lambda r: [_rt(r, 0, 40)],
    brute="""class Solution:
    def levels(self, root):
        out = []
        def walk(n, d):
            if n is None:
                return
            if d == len(out):
                out.append([])
            out[d].append(n.val)
            walk(n.left, d + 1)
            walk(n.right, d + 1)
        walk(root, 0)
        return out
""",
    mistake_hints={"wrong": "If levels are mixed together, you are reading `len(q)` after adding children. Take the size first.",
                   "TLE": "`list.pop(0)` is slow. Use `deque` and `popleft()`."},
))

PROBLEMS.append(dict(
    id="tr-right-view",
    title="What You See From the Right",
    difficulty="Medium",
    tags=["Tree", "BFS", "DFS"],
    statement="""Imagine standing to the right of a binary tree and looking at it. On each level you can only see the rightmost node.

Given the `root`, return the values you can see, from the top level to the bottom.""",
    fn="right_view",
    params=[("root", "Optional[TreeNode]")],
    ret="List[int]",
    examples=[
        dict(args=[[1, 2, 3, None, 5, None, 4]], explain="Level by level the rightmost nodes are 1, 3, 4."),
        dict(args=[[1, 2, 3, 4]], explain="On the last level, 4 is the only node, so you see it even though it is on the left side."),
    ],
    constraints=["0 <= number of nodes <= 1000", "-100 <= Node.val <= 100"],
    hints=[
        "Going right as far as possible is not enough. Look at the second example.",
        "You need the last node of each level.",
        "BFS level by level and keep the last value of each level.",
    ],
    solution="""class Solution:
    def right_view(self, root: Optional[TreeNode]) -> List[int]:
        if root is None:
            return []
        out, q = [], deque([root])
        while q:
            size = len(q)
            for i in range(size):
                node = q.popleft()
                if i == size - 1:
                    out.append(node.val)
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
        return out
""",
    walkthrough=[
        ["out, q = [], deque([root])", "Standard BFS setup."],
        ["size = len(q)", "The number of nodes on this level."],
        ["for i in range(size):", "Walk the level from left to right, keeping the position i."],
        ["if i == size - 1: out.append(node.val)", "The last node of the level is the one visible from the right."],
        ["if node.left: ...; if node.right: ...", "Queue the children (left first) so the next level is also in left-to-right order."],
    ],
    approach="BFS by level; record the last node of each level.",
    complexity=["O(n)", "O(w)"],
    tests=[
        dict(args=[EMPTY], note="empty tree"),
        dict(args=[ONE], note="single node"),
        dict(args=[LEFT_CHAIN], note="left chain: every node is visible"),
        dict(args=[RIGHT_CHAIN], note="right chain"),
        dict(args=[FULL7], note="full tree"),
        dict(args=[[1, 2, 3, None, 5, None, None, 6]], note="deepest node hangs from the left side"),
        dict(args=[[1, 2, 3, 4, 5, 6]], note="last level is incomplete"),
        dict(args=[SAME_VALS], note="duplicates"),
    ],
    gen=lambda r: [_rt(r, 0, 30)],
    brute="""class Solution:
    def right_view(self, root):
        seen = {}
        def walk(n, d):
            if n is None:
                return
            seen[d] = n.val
            walk(n.left, d + 1)
            walk(n.right, d + 1)
        walk(root, 0)
        return [seen[d] for d in range(len(seen))]
""",
    mistake_hints={"wrong": "Following only right children misses levels where the deepest node is on the left. Use BFS and take the last node of every level."},
))

PROBLEMS.append(dict(
    id="tr-zigzag",
    title="Snake Through the Levels",
    difficulty="Medium",
    tags=["Tree", "BFS"],
    statement="""Given the `root` of a binary tree, return its values level by level, but alternate the direction: the first level left to right, the second right to left, the third left to right, and so on.""",
    fn="zigzag_levels",
    params=[("root", "Optional[TreeNode]")],
    ret="List[List[int]]",
    examples=[
        dict(args=[[3, 9, 20, None, None, 15, 7]], explain="[3], then [20, 9] read right to left, then [15, 7]."),
        dict(args=[[1, 2, 3, 4, 5, 6, 7]], explain="[1], [3, 2], [4, 5, 6, 7]."),
    ],
    constraints=["0 <= number of nodes <= 2000", "-100 <= Node.val <= 100"],
    hints=[
        "Start from normal level-order traversal.",
        "Keep a flag for the direction and flip it after each level.",
        "Collect a level normally, then reverse it on the right-to-left levels. Don't change the order you add children.",
    ],
    solution="""class Solution:
    def zigzag_levels(self, root: Optional[TreeNode]) -> List[List[int]]:
        if root is None:
            return []
        out, q = [], deque([root])
        left_to_right = True
        while q:
            level = []
            for _ in range(len(q)):
                node = q.popleft()
                level.append(node.val)
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
            out.append(level if left_to_right else level[::-1])
            left_to_right = not left_to_right
        return out
""",
    walkthrough=[
        ["left_to_right = True", "The direction for the current level. The root level is read left to right."],
        ["for _ in range(len(q)): ...", "Ordinary BFS for one level. Children are always added left then right."],
        ["out.append(level if left_to_right else level[::-1])", "Only the output is reversed. `level[::-1]` is a reversed copy."],
        ["left_to_right = not left_to_right", "Flip the direction for the next level."],
    ],
    approach="Level-order BFS with a direction flag. Reverse every second level before saving it.",
    complexity=["O(n)", "O(w)"],
    tests=[
        dict(args=[EMPTY], note="empty tree"),
        dict(args=[ONE], note="single node"),
        dict(args=[[1, 2]], note="second level has one node"),
        dict(args=[LEFT_CHAIN], note="chain"),
        dict(args=[list(range(1, 16))], note="full 4-level tree"),
        dict(args=[[1, 2, 3, 4, None, None, 5]], note="gaps on the third level"),
        dict(args=[NEG], note="negative values"),
        dict(args=[SAME_VALS], note="duplicates"),
    ],
    gen=lambda r: [_rt(r, 0, 40)],
    brute="""class Solution:
    def zigzag_levels(self, root):
        out = []
        def walk(n, d):
            if n is None:
                return
            if d == len(out):
                out.append([])
            out[d].append(n.val)
            walk(n.left, d + 1)
            walk(n.right, d + 1)
        walk(root, 0)
        return [row if i % 2 == 0 else row[::-1] for i, row in enumerate(out)]
""",
    mistake_hints={"wrong": "If you switched the order of adding children, the next level gets scrambled. Keep BFS normal and only reverse the saved level."},
))

PROBLEMS.append(dict(
    id="tr-good-nodes",
    title="Unbeaten Nodes",
    difficulty="Medium",
    tags=["Tree", "DFS"],
    statement="""Call a node **unbeaten** if no node on the path from the root down to it (including the root) has a value strictly bigger than its own. The root is always unbeaten.

Given the `root`, return how many unbeaten nodes the tree has.""",
    fn="count_unbeaten",
    params=[("root", "Optional[TreeNode]")],
    ret="int",
    examples=[
        dict(args=[[3, 1, 4, 3, None, 1, 5]], explain="Unbeaten: 3 (root), 4, the lower 3 (path 3 -> 1 -> 3, nothing bigger than 3), and 5. That is 4."),
        dict(args=[[3, 3, None, 4, 2]], explain="3, 3 and 4 are unbeaten. 2 is beaten by the 3s above it."),
    ],
    constraints=["1 <= number of nodes <= 1000", "-10^4 <= Node.val <= 10^4"],
    hints=[
        "What do you need to know about the path above a node to decide?",
        "Only the biggest value on the path so far matters.",
        "Pass that maximum down as a parameter (preorder). A node is unbeaten if `node.val >= best_so_far`.",
    ],
    solution="""class Solution:
    def count_unbeaten(self, root: Optional[TreeNode]) -> int:
        def dfs(node, best):
            if node is None:
                return 0
            good = 1 if node.val >= best else 0
            best = max(best, node.val)
            return good + dfs(node.left, best) + dfs(node.right, best)

        return dfs(root, root.val)
""",
    walkthrough=[
        ["def dfs(node, best):", "Promise: the number of unbeaten nodes in this subtree, given that `best` is the largest value on the path above it."],
        ["if node is None: return 0", "No nodes, nothing to count."],
        ["good = 1 if node.val >= best else 0", "Equal counts as unbeaten because the rule says strictly bigger."],
        ["best = max(best, node.val)", "Update the path maximum for the children. Each call has its own `best`, so siblings don't affect each other."],
        ["return good + dfs(node.left, best) + dfs(node.right, best)", "This node plus whatever both subtrees count."],
        ["return dfs(root, root.val)", "Start with the root's own value as the maximum, so the root counts."],
    ],
    approach="Preorder DFS that carries the maximum value seen on the current path.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[ONE], note="single node"),
        dict(args=[[1, 2, 3, 4, 5]], note="values increase downward: all unbeaten"),
        dict(args=[[5, 4, 3, 2, 1]], note="values decrease downward: only the root"),
        dict(args=[SAME_VALS], note="all equal: every node is unbeaten"),
        dict(args=[[-1, -5, -2, None, -4]], note="negative values"),
        dict(args=[[2, None, 4, 10, 8, None, None, 4]], note="lower 4 is beaten by 8 on its path"),
        dict(args=[[9, 1, 10, 2, None, None, 3]], note="a big value on one branch must not affect the other"),
        dict(args=[LEFT_CHAIN], note="increasing chain"),
    ],
    gen=lambda r: [_rt(r, 1, 30, -20, 20)],
    brute="""class Solution:
    def count_unbeaten(self, root):
        count = 0
        def walk(n, path):
            nonlocal count
            if n is None:
                return
            if all(v <= n.val for v in path):
                count += 1
            walk(n.left, path + [n.val])
            walk(n.right, path + [n.val])
        walk(root, [])
        return count
""",
    mistake_hints={"wrong": "Use `>=` (equal is still unbeaten), and make sure a max from one branch doesn't leak into the other. Pass it as a parameter instead of a shared variable."},
))

PROBLEMS.append(dict(
    id="tr-validate-bst",
    title="Is the Search Tree Honest?",
    difficulty="Medium",
    tags=["Tree", "BST", "DFS"],
    statement="""Given the `root` of a binary tree, return `True` if it is a valid binary search tree and `False` otherwise.

Valid means: for every node, every value in its left subtree is strictly smaller than the node's value, and every value in its right subtree is strictly bigger. (So duplicate values make it invalid.) An empty tree is valid.""",
    fn="is_valid_bst",
    params=[("root", "Optional[TreeNode]")],
    ret="bool",
    examples=[
        dict(args=[[2, 1, 3]], explain="1 < 2 < 3."),
        dict(args=[[5, 1, 6, None, None, 3, 7]], explain="3 is smaller than its parent 6, but it is in the right subtree of 5, so it must be bigger than 5."),
        dict(args=[[2, 2]], explain="Duplicates are not allowed."),
    ],
    constraints=["0 <= number of nodes <= 1000", "-2^31 <= Node.val <= 2^31 - 1"],
    hints=[
        "Comparing each node only with its children is not enough (see example 2).",
        "Every node has a range of allowed values that depends on all its ancestors.",
        "Carry (low, high) down: going left, the high bound becomes the node's value. Going right, the low bound becomes the node's value.",
        "Another way: an inorder walk of a valid BST is strictly increasing.",
    ],
    solution="""class Solution:
    def is_valid_bst(self, root: Optional[TreeNode]) -> bool:
        def ok(node, low, high):
            if node is None:
                return True
            if not (low < node.val < high):
                return False
            return ok(node.left, low, node.val) and ok(node.right, node.val, high)

        return ok(root, float("-inf"), float("inf"))
""",
    walkthrough=[
        ["def ok(node, low, high):", "Promise: True if this subtree is a valid BST and all its values are strictly between low and high."],
        ["if node is None: return True", "An empty subtree breaks no rules."],
        ["if not (low < node.val < high): return False", "Python allows chained comparisons. This node must fit inside the range set by its ancestors."],
        ["ok(node.left, low, node.val)", "Everything to the left must also be below this node, so the upper bound tightens to node.val."],
        ["ok(node.right, node.val, high)", "Everything to the right must be above this node, so the lower bound rises to node.val."],
        ["return ok(root, float('-inf'), float('inf'))", "The root can be anything, so start with an unlimited range."],
    ],
    approach="DFS passing down the allowed (low, high) range. Each node narrows the range for its children.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[EMPTY], note="empty tree"),
        dict(args=[ONE], note="single node"),
        dict(args=[[1, 1]], note="duplicate as left child"),
        dict(args=[[1, None, 1]], note="duplicate as right child"),
        dict(args=[[10, 5, 15, None, None, 6, 20]], note="grandchild violates the root's bound"),
        dict(args=[[-2147483648, None, 2147483647]], note="extreme 32-bit values"),
        dict(args=[FULL7], note="valid full BST"),
        dict(args=[[3, 1, 5, 0, 4]], note="4 is in the left subtree of 3"),
    ],
    gen=lambda r: [_gen_maybe_bst(r)],
    brute="""class Solution:
    def is_valid_bst(self, root):
        vals = []
        def walk(n):
            if n:
                walk(n.left); vals.append(n.val); walk(n.right)
        walk(root)
        return all(a < b for a, b in zip(vals, vals[1:]))
""",
    mistake_hints={"wrong": "Checking only `node.left.val < node.val < node.right.val` misses deeper violations. Carry a (low, high) range down. Also remember duplicates are invalid."},
))


def _gen_maybe_bst(r):
    t = random_tree(r, r.randint(1, 20), -50, 50, bst=True)
    roll = r.random()
    if roll < 0.4:
        return t
    root = _nest(t)
    nodes = _nodes(root)
    if roll < 0.8 and len(nodes) >= 2:
        a, b = r.sample(nodes, 2)
        a[0], b[0] = b[0], a[0]
    else:
        r.choice(nodes)[0] = r.choice(nodes)[0]
    return _level(root)


PROBLEMS.append(dict(
    id="tr-kth-smallest",
    title="The kth Cheapest Item",
    difficulty="Medium",
    tags=["Tree", "BST", "DFS"],
    statement="""A shop stores its distinct prices in a binary search tree. Given the `root` and an integer `k`, return the kth smallest value in the tree (k = 1 means the smallest).""",
    fn="kth_smallest",
    params=[("root", "Optional[TreeNode]"), ("k", "int")],
    ret="int",
    examples=[
        dict(args=[[3, 1, 4, None, 2], 1], explain="Sorted: 1, 2, 3, 4. The 1st is 1."),
        dict(args=[[5, 3, 6, 2, 4, None, None, 1], 3], explain="Sorted: 1, 2, 3, 4, 5, 6. The 3rd is 3."),
    ],
    constraints=["1 <= k <= number of nodes <= 1000", "0 <= Node.val <= 10^4", "The tree is a valid BST."],
    hints=[
        "Which traversal of a BST visits values from smallest to largest?",
        "You don't need to list all values. Count as you go and stop at k.",
        "Iterative inorder with an explicit stack lets you stop early: go left as far as you can, pop, count, then go right.",
    ],
    solution="""class Solution:
    def kth_smallest(self, root: Optional[TreeNode], k: int) -> int:
        stack = []
        node = root
        while True:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            k -= 1
            if k == 0:
                return node.val
            node = node.right
""",
    walkthrough=[
        ["stack = []; node = root", "We do the recursion by hand with our own stack, so we can stop the moment we have the answer."],
        ["while node: stack.append(node); node = node.left", "Slide down to the smallest unvisited value, remembering every node we pass so we can come back."],
        ["node = stack.pop()", "The top of the stack is the next value in sorted order."],
        ["k -= 1; if k == 0: return node.val", "Count it. When the count reaches k, this is the answer."],
        ["node = node.right", "Values just bigger than this node live in its right subtree, so continue there."],
    ],
    approach="Inorder traversal with an explicit stack, stopping at the kth visited node.",
    complexity=["O(h + k)", "O(h)"],
    tests=[
        dict(args=[[1], 1], note="single node"),
        dict(args=[[2, 1], 2], note="k equals the number of nodes"),
        dict(args=[[2, None, 3], 1], note="smallest is the root"),
        dict(args=[FULL7, 7], note="largest value"),
        dict(args=[FULL7, 4], note="middle value is the root"),
        dict(args=[[5, 4, None, 3, None, 2, None, 1], 2], note="left chain"),
        dict(args=[[1, None, 2, None, 3, None, 4], 3], note="right chain"),
        dict(args=[[0, None, 10000], 2], note="boundary values"),
    ],
    gen=lambda r: (lambda t: [t, r.randint(1, len([v for v in t if v is not None]))])(random_tree(r, r.randint(1, 40), 0, 500, bst=True)),
    brute="""class Solution:
    def kth_smallest(self, root, k):
        return sorted(v for v in tree_values(root) if v is not None)[k - 1]
""",
))

LCA_ADAPTER = """def call(fn, values, p, q):
    root = build_tree(values)
    node = fn(root, find_tree_node(root, p), find_tree_node(root, q))
    return node.val if node is not None else None
"""

PROBLEMS.append(dict(
    id="tr-lca-bst",
    title="Lowest Shared Manager in a BST",
    difficulty="Medium",
    tags=["Tree", "BST"],
    statement="""Employees are stored in a binary search tree by ID. The **lowest common ancestor** of two nodes `p` and `q` is the deepest node that has both of them in its subtree. A node counts as being in its own subtree, so a node can be the ancestor of itself.

Given the `root` of a BST and two different nodes `p` and `q` that are both in it, return their lowest common ancestor node.

**How the tests work:** the judge builds the tree from the level-order list, then passes you the actual `TreeNode` objects whose values are `p` and `q`. Return a node. The judge shows the value of the node you return.""",
    fn="shared_ancestor_bst",
    params=[("root", "Optional[TreeNode]"), ("p", "TreeNode"), ("q", "TreeNode")],
    ret="TreeNode",
    adapter=LCA_ADAPTER,
    examples=[
        dict(args=[[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 8], explain="2 is on the left of 6 and 8 is on the right, so 6 is where their paths split."),
        dict(args=[[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 4], explain="4 is inside the subtree of 2, so 2 is the answer."),
        dict(args=[[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 3, 5], explain="Both are below 4, one on each side."),
    ],
    constraints=["2 <= number of nodes <= 1000", "All values are distinct.", "p != q, and both are in the tree."],
    hints=[
        "Use the BST property: from the root you know which side each target is on.",
        "If both values are smaller than the current node, where must the answer be?",
        "Walk down: both smaller, go left. Both bigger, go right. Otherwise they split here (or one of them is this node), so return it.",
    ],
    solution="""class Solution:
    def shared_ancestor_bst(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
        node = root
        while node:
            if p.val < node.val and q.val < node.val:
                node = node.left
            elif p.val > node.val and q.val > node.val:
                node = node.right
            else:
                return node
""",
    walkthrough=[
        ["node = root", "Start at the top. The root is an ancestor of everything."],
        ["if p.val < node.val and q.val < node.val: node = node.left", "Both are smaller, so both live in the left subtree. A deeper shared ancestor exists there."],
        ["elif p.val > node.val and q.val > node.val: node = node.right", "Both bigger: move right."],
        ["else: return node", "They are on different sides, or one of them is this node. Either way no deeper node contains both."],
    ],
    approach="Walk down from the root using the BST property until p and q stop being on the same side.",
    complexity=["O(h)", "O(1)"],
    tests=[
        dict(args=[[2, 1], 2, 1], note="two nodes: the root is the answer"),
        dict(args=[[2, 1], 1, 2], note="same, with p and q swapped"),
        dict(args=[FULL7, 1, 3], note="answer is an inner node"),
        dict(args=[FULL7, 1, 7], note="answer is the root"),
        dict(args=[FULL7, 5, 6], note="one node is the ancestor of the other"),
        dict(args=[[1, None, 2, None, 3, None, 4], 3, 4], note="right chain"),
        dict(args=[[-1, -5, 3, -8, -2], -8, -2], note="negative values"),
        dict(args=[[50, 20, 80, 10, 30, 70, 90, 5, 15, 25, 35], 5, 35], note="deeper split inside the left subtree"),
    ],
    gen=lambda r: (lambda t: [t] + r.sample([v for v in t if v is not None], 2))(random_tree(r, r.randint(2, 30), -100, 100, bst=True)),
    brute="""class Solution:
    def shared_ancestor_bst(self, root, p, q):
        def path(node, target, acc):
            if node is None:
                return None
            acc = acc + [node]
            if node is target:
                return acc
            return path(node.left, target, acc) or path(node.right, target, acc)
        a, b = path(root, p, []), path(root, q, [])
        last = None
        for x, y in zip(a, b):
            if x is y:
                last = x
        return last
""",
    mistake_hints={"wrong": "When one target is the current node, that node is the answer. Return it in the `else` branch.",
                   "AttributeError": "p and q are TreeNode objects, so compare `p.val`, not `p`."},
))

PROBLEMS.append(dict(
    id="tr-lca-binary",
    title="Lowest Shared Manager in Any Tree",
    difficulty="Medium",
    tags=["Tree", "DFS"],
    statement="""Same idea as before, but now the tree is an ordinary binary tree with no ordering rule. The **lowest common ancestor** of `p` and `q` is the deepest node that has both in its subtree (a node is in its own subtree).

Given the `root` and two different nodes `p` and `q` that are both in the tree, return their lowest common ancestor.

**How the tests work:** values are distinct. The judge builds the tree and passes you the `TreeNode` objects with values `p` and `q`, then shows the value of the node you return.""",
    fn="shared_ancestor",
    params=[("root", "Optional[TreeNode]"), ("p", "TreeNode"), ("q", "TreeNode")],
    ret="TreeNode",
    adapter=LCA_ADAPTER,
    examples=[
        dict(args=[[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 1], explain="5 and 1 are on opposite sides of 3."),
        dict(args=[[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 4], explain="4 is under 5, so 5 is the answer."),
        dict(args=[[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 7, 6], explain="Both are under 5, on different sides of it."),
    ],
    constraints=["2 <= number of nodes <= 1000", "All values are distinct.", "p != q, and both are in the tree."],
    hints=[
        "Without ordering you have to search both sides. What could each recursive call report back?",
        "Let the function return p or q if it finds one of them in the subtree, and None if it finds neither.",
        "If the left call and the right call both return something, the current node is where the paths meet.",
    ],
    solution="""class Solution:
    def shared_ancestor(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
        if root is None or root is p or root is q:
            return root
        left = self.shared_ancestor(root.left, p, q)
        right = self.shared_ancestor(root.right, p, q)
        if left and right:
            return root
        return left or right
""",
    walkthrough=[
        ["if root is None or root is p or root is q: return root", "Empty subtree: report None. Found p or q: report it right away. If the other target is below it, this node is the ancestor anyway."],
        ["left = self.shared_ancestor(root.left, p, q)", "What did the left side find? None, one target, or already the answer."],
        ["right = self.shared_ancestor(root.right, p, q)", "Same for the right side."],
        ["if left and right: return root", "One target on each side: this node is the lowest point that sees both."],
        ["return left or right", "Everything found is on one side (or nothing was found). Pass that result up unchanged."],
    ],
    approach="Postorder DFS that reports which target (if any) each subtree contains. The first node that hears from both sides is the answer.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[[1, 2], 1, 2], note="root and its child"),
        dict(args=[[1, 2], 2, 1], note="swapped order"),
        dict(args=[[1, 2, 3], 2, 3], note="two leaves under the root"),
        dict(args=[LEFT_CHAIN, 4, 2], note="chain: the higher node is the answer"),
        dict(args=[[1, 2, 3, 4, 5, 6, 7, 8, 9], 8, 5], note="answer is an inner node"),
        dict(args=[[10, -1, 20, -5, 4], -5, 4], note="negative values"),
        dict(args=[[5, 9, 1, None, 3, 2], 3, 2], note="no ordering: values are not a BST"),
        dict(args=[[0, 1, None, 2, None, 3, None, 4], 0, 4], note="root with the deepest node"),
    ],
    gen=lambda r: (lambda t: [t] + r.sample([v for v in t if v is not None], 2))(random_tree(r, r.randint(2, 30), -100, 100, distinct=True)),
    brute="""class Solution:
    def shared_ancestor(self, root, p, q):
        def path(node, target, acc):
            if node is None:
                return None
            acc = acc + [node]
            if node is target:
                return acc
            return path(node.left, target, acc) or path(node.right, target, acc)
        a, b = path(root, p, []), path(root, q, [])
        last = None
        for x, y in zip(a, b):
            if x is y:
                last = x
        return last
""",
    mistake_hints={"wrong": "Return the node itself as soon as you reach p or q, and return the current node only when BOTH sides found something."},
))

PROBLEMS.append(dict(
    id="tr-root-leaf-numbers",
    title="Add Up the Branch Codes",
    difficulty="Medium",
    tags=["Tree", "DFS"],
    statement="""Every node of a binary tree holds a single digit from 0 to 9. Reading the digits along a root-to-leaf path gives a number: the path 4 -> 9 -> 5 spells 495.

Given the `root`, return the sum of the numbers spelled by all root-to-leaf paths.""",
    fn="sum_path_numbers",
    params=[("root", "Optional[TreeNode]")],
    ret="int",
    examples=[
        dict(args=[[1, 2, 3]], explain="Paths spell 12 and 13. 12 + 13 = 25."),
        dict(args=[[4, 9, 0, 5, 1]], explain="495 + 491 + 40 = 1026."),
    ],
    constraints=["1 <= number of nodes <= 1000", "0 <= Node.val <= 9", "Depth of the tree <= 10"],
    hints=[
        "How do you add a digit to the end of a number? Think of 49 becoming 495.",
        "The number so far times 10, plus the new digit.",
        "Pass the number so far down the tree. At a leaf, that number is finished: return it. Otherwise return the sum from both children.",
    ],
    solution="""class Solution:
    def sum_path_numbers(self, root: Optional[TreeNode]) -> int:
        def dfs(node, so_far):
            if node is None:
                return 0
            so_far = so_far * 10 + node.val
            if node.left is None and node.right is None:
                return so_far
            return dfs(node.left, so_far) + dfs(node.right, so_far)

        return dfs(root, 0)
""",
    walkthrough=[
        ["def dfs(node, so_far):", "Promise: the total of all finished numbers in this subtree, given the digits above it spell `so_far`."],
        ["if node is None: return 0", "A missing child contributes nothing (it is not a leaf, so no number ends there)."],
        ["so_far = so_far * 10 + node.val", "Shift the digits left one place and put this digit at the end: 49 * 10 + 5 = 495."],
        ["if node.left is None and node.right is None: return so_far", "A leaf finishes the number."],
        ["return dfs(node.left, so_far) + dfs(node.right, so_far)", "Otherwise the numbers continue in both directions."],
    ],
    approach="Preorder DFS that builds the number on the way down and returns finished numbers from the leaves.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[[0]], note="single zero"),
        dict(args=[[9]], note="single digit"),
        dict(args=[[1, 0]], note="zero digit at a leaf"),
        dict(args=[[0, 1, 2]], note="leading zero"),
        dict(args=[[1, 2, None, 3, None, 4]], note="chain spells 1234"),
        dict(args=[[9, 9, 9, 9, 9, 9, 9]], note="all nines"),
        dict(args=[[1, None, 5, 6]], note="node with one child is not a leaf"),
        dict(args=[[1, 2, 3, 4, 5, 6, 7, 8, 9, 0]], note="many leaves"),
    ],
    gen=lambda r: [_rt(r, 1, 9, 0, 9)],
    brute="""class Solution:
    def sum_path_numbers(self, root):
        found = []
        def walk(n, s):
            if n is None:
                return
            s += str(n.val)
            if not n.left and not n.right:
                found.append(int(s))
            walk(n.left, s)
            walk(n.right, s)
        walk(root, "")
        return sum(found)
""",
    mistake_hints={"wrong": "Count a number only at a leaf (no children). A node with one child is not a leaf, and a None child should add 0."},
))

PROBLEMS.append(dict(
    id="tr-count-complete",
    title="Count a Packed Tree Fast",
    difficulty="Medium",
    tags=["Tree", "Binary Search"],
    statement="""A **complete** binary tree has every level full except possibly the last, and the last level's nodes are packed as far left as possible.

Given the `root` of a complete binary tree, return the number of nodes. Counting every node works, but try to do better than O(n).""",
    fn="count_nodes",
    params=[("root", "Optional[TreeNode]")],
    ret="int",
    examples=[
        dict(args=[[1, 2, 3, 4, 5, 6]], explain="Six nodes. The last level has 4, 5, 6 packed to the left."),
        dict(args=[[1, 2, 3, 4, 5, 6, 7]], explain="A perfect tree with 3 full levels: 2^3 - 1 = 7."),
        dict(args=[[]]),
    ],
    constraints=["0 <= number of nodes <= 2000", "The tree is complete."],
    hints=[
        "A perfect tree (every level full) of height h has 2^h - 1 nodes. How can you tell a subtree is perfect cheaply?",
        "Walk straight down the left edge and straight down the right edge. If both lengths match, the subtree is perfect.",
        "If not, count = 1 + count(left) + count(right), and at least one of those two is perfect, so the recursion is short.",
    ],
    solution="""class Solution:
    def count_nodes(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        left_h, node = 0, root
        while node:
            left_h += 1
            node = node.left
        right_h, node = 0, root
        while node:
            right_h += 1
            node = node.right
        if left_h == right_h:
            return (1 << left_h) - 1
        return 1 + self.count_nodes(root.left) + self.count_nodes(root.right)
""",
    walkthrough=[
        ["if root is None: return 0", "Empty tree."],
        ["while node: left_h += 1; node = node.left", "Height along the leftmost edge. In a complete tree this is the true height."],
        ["while node: right_h += 1; node = node.right", "Height along the rightmost edge."],
        ["if left_h == right_h: return (1 << left_h) - 1", "Equal edges mean every level is full. `1 << h` is 2 to the power h, so this is 2^h - 1 without visiting the nodes."],
        ["return 1 + self.count_nodes(root.left) + self.count_nodes(root.right)", "Not perfect: count the root and recurse. One child subtree is always perfect, so it returns after one edge walk."],
    ],
    approach="Use the complete-tree shape: compare the leftmost and rightmost depths. Perfect subtrees are counted with a formula; only one path needs deeper recursion.",
    complexity=["O((log n)^2)", "O(log n)"],
    tests=[
        dict(args=[[1]], note="single node"),
        dict(args=[[1, 2]], note="last level has one node"),
        dict(args=[[1, 2, 3]], note="perfect tree of 3"),
        dict(args=[[1, 2, 3, 4]], note="4 nodes"),
        dict(args=[list(range(1, 16))], note="perfect tree of 15"),
        dict(args=[list(range(1, 17))], note="16 nodes: one node on a new level"),
        dict(args=[[0] * 12], note="all values equal (values don't matter)"),
        dict(args=[list(range(1, 2001))], note="2000 nodes"),
    ],
    gen=lambda r: [[r.randint(-50, 50) for _ in range(r.randint(0, 300))]],
    brute="""class Solution:
    def count_nodes(self, root):
        return len([v for v in tree_values(root) if v is not None])
""",
))

PROBLEMS.append(dict(
    id="tr-flatten",
    title="Unroll a Tree Into a Chain",
    difficulty="Medium",
    tags=["Tree", "DFS", "In Place"],
    statement="""Given the `root` of a binary tree, rearrange it **in place** into a chain: every node's `left` becomes `None`, and the `right` pointers link the nodes in **preorder** (node, then its left subtree, then its right subtree).

Return nothing. The judge checks the tree you changed, shown as a level-order list.""",
    fn="flatten_to_chain",
    params=[("root", "Optional[TreeNode]")],
    ret="None",
    inplace=0,
    examples=[
        dict(args=[[1, 2, 5, 3, 4, None, 6]], explain="Preorder is 1, 2, 3, 4, 5, 6, so the chain is 1 -> 2 -> 3 -> 4 -> 5 -> 6 down the right side."),
        dict(args=[[0, 1]], explain="1 moves from the left to the right."),
        dict(args=[[]]),
    ],
    constraints=["0 <= number of nodes <= 2000", "-100 <= Node.val <= 100"],
    hints=[
        "Where should a node's right subtree end up after flattening? It comes after the whole left subtree.",
        "So the right subtree should hang off the **last** node of the left subtree in preorder, which is its rightmost node.",
        "For each node with a left child: find the rightmost node of the left subtree, attach the node's right subtree there, move the left subtree to the right, set left to None, then move on to node.right.",
    ],
    solution="""class Solution:
    def flatten_to_chain(self, root: Optional[TreeNode]) -> None:
        node = root
        while node:
            if node.left:
                tail = node.left
                while tail.right:
                    tail = tail.right
                tail.right = node.right
                node.right = node.left
                node.left = None
            node = node.right
""",
    walkthrough=[
        ["node = root", "Walk down what will become the chain."],
        ["if node.left:", "Only nodes with a left subtree need rewiring."],
        ["tail = node.left; while tail.right: tail = tail.right", "Find the rightmost node of the left subtree. In preorder it is the last node of that subtree."],
        ["tail.right = node.right", "Hang the old right subtree after it, because preorder visits the right subtree after the whole left one."],
        ["node.right = node.left; node.left = None", "Move the left subtree into the right slot and clear the left pointer."],
        ["node = node.right", "Step to the next node in the chain. Its own left subtree (if any) will be handled in a later loop."],
    ],
    approach="Iterative splice: for each node, put its right subtree after the rightmost node of its left subtree, then swing the left subtree to the right. O(1) extra space.",
    complexity=["O(n)", "O(1)"],
    tests=[
        dict(args=[EMPTY], note="empty tree"),
        dict(args=[ONE], note="single node"),
        dict(args=[RIGHT_CHAIN], note="already a right chain"),
        dict(args=[LEFT_CHAIN], note="left chain flips to the right"),
        dict(args=[FULL7], note="full tree"),
        dict(args=[[1, 2, None, None, 3, 4]], note="left subtree with a right branch"),
        dict(args=[SAME_VALS], note="duplicate values"),
        dict(args=[NEG], note="negative values"),
    ],
    gen=lambda r: [_rt(r, 0, 30)],
    brute="""class Solution:
    def flatten_to_chain(self, root):
        order = []
        def pre(n):
            if n:
                order.append(n); pre(n.left); pre(n.right)
        pre(root)
        for a, b in zip(order, order[1:] + [None]):
            a.left = None
            a.right = b
""",
    mistake_hints={"wrong": "Did you forget `node.left = None`? The judge sees leftover left pointers. Also the order must be preorder: node, left subtree, right subtree.",
                   "TLE": "A pointer loop can make the tree endless. Attach the old right subtree before overwriting `node.right`."},
))

PROBLEMS.append(dict(
    id="tr-build-pre-in",
    title="Rebuild a Tree From Two Walks",
    difficulty="Medium",
    tags=["Tree", "Hash Map", "Divide and Conquer"],
    statement="""You recorded two walks of a binary tree with distinct values: `preorder` (node, left, right) and `inorder` (left, node, right). The tree itself was lost.

Rebuild the tree and return its root.""",
    fn="rebuild_tree",
    params=[("preorder", "List[int]"), ("inorder", "List[int]")],
    ret="Optional[TreeNode]",
    examples=[
        dict(args=[[3, 9, 20, 15, 7], [9, 3, 15, 20, 7]], explain="3 is the root (first in preorder). In inorder, 9 is left of 3 and [15, 20, 7] is right of it. Repeat on each side."),
        dict(args=[[1, 2], [2, 1]], explain="2 comes before 1 in inorder, so 2 is the left child."),
    ],
    constraints=["0 <= len(preorder) == len(inorder) <= 2000", "All values are distinct.", "Both lists come from the same tree."],
    hints=[
        "Which list tells you the root right away?",
        "Find the root in `inorder`: everything before it is the left subtree, everything after is the right subtree. That also tells you the left subtree's size.",
        "Recurse on each side. To avoid slow `.index()` calls, store each value's inorder position in a dict, and read preorder with a moving pointer.",
    ],
    solution="""class Solution:
    def rebuild_tree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        where = {v: i for i, v in enumerate(inorder)}
        nxt = 0

        def build(lo, hi):
            nonlocal nxt
            if lo > hi:
                return None
            val = preorder[nxt]
            nxt += 1
            node = TreeNode(val)
            mid = where[val]
            node.left = build(lo, mid - 1)
            node.right = build(mid + 1, hi)
            return node

        return build(0, len(inorder) - 1)
""",
    walkthrough=[
        ["where = {v: i for i, v in enumerate(inorder)}", "Value -> position in inorder, so finding the root's position is O(1) instead of a scan."],
        ["nxt = 0", "Pointer into preorder. Preorder lists roots in exactly the order we build them (node, then left, then right)."],
        ["def build(lo, hi):", "Promise: build the subtree whose values are inorder[lo..hi], and return its root."],
        ["if lo > hi: return None", "An empty range is an empty subtree."],
        ["val = preorder[nxt]; nxt += 1", "The next unused preorder value is the root of this range."],
        ["mid = where[val]", "Its position splits the range: lo..mid-1 is the left subtree, mid+1..hi is the right."],
        ["node.left = build(lo, mid - 1)", "Build left first, because preorder lists the whole left subtree before the right one."],
        ["node.right = build(mid + 1, hi)", "Then the right."],
    ],
    approach="The first preorder value is the root. Its position in inorder splits the remaining values into left and right subtrees. Recurse, using a dict for positions and a pointer into preorder.",
    complexity=["O(n)", "O(n)"],
    tests=[
        dict(args=[[], []], note="empty tree"),
        dict(args=[[1], [1]], note="single node"),
        dict(args=[[1, 2], [1, 2]], note="right child only"),
        dict(args=[[1, 2, 3, 4], [4, 3, 2, 1]], note="left chain"),
        dict(args=[[1, 2, 3, 4], [1, 2, 3, 4]], note="right chain"),
        dict(args=[[4, 2, 1, 3, 6, 5, 7], [1, 2, 3, 4, 5, 6, 7]], note="full tree"),
        dict(args=[[-1, -2, -3], [-2, -1, -3]], note="negative values"),
        dict(args=[[5, 3, 4, 8, 6], [3, 4, 5, 6, 8]], note="uneven shape"),
    ],
    gen=lambda r: (lambda root: [_preorder(root), _inorder(root)])(_nest(random_tree(r, r.randint(0, 40), -500, 500, distinct=True))),
    brute="""class Solution:
    def rebuild_tree(self, preorder, inorder):
        if not preorder:
            return None
        root = TreeNode(preorder[0])
        m = inorder.index(preorder[0])
        root.left = self.rebuild_tree(preorder[1:m + 1], inorder[:m])
        root.right = self.rebuild_tree(preorder[m + 1:], inorder[m + 1:])
        return root
""",
    mistake_hints={"wrong": "Build the left subtree before the right one, since preorder lists left first. Check your split: the left side has `mid - lo` values.",
                   "TLE": "Calling `inorder.index()` and slicing at every level is O(n^2). Use a value -> index dict and index ranges."},
))

PROBLEMS.append(dict(
    id="tr-bst-iterator",
    title="Step Through a BST in Order",
    difficulty="Medium",
    tags=["Tree", "BST", "Stack", "Design"],
    statement="""Design a class `BSTIterator` that walks the values of a binary search tree in increasing order, one at a time, without first copying all values into a list.

- `BSTIterator(values)` builds the iterator. `values` is the tree as a **level-order list** with `None` for gaps (see the note below).
- `next()` returns the next smallest value. It is only called when a value is left.
- `has_next()` returns `True` if there are values left, else `False`.

**Note on the constructor:** design problems here receive plain lists, not `TreeNode` objects. Turn the list into a tree with `build_tree(values)`, which the judge provides (just like `TreeNode`). After that line you have a normal `root`.

Try for `next()` and `has_next()` in O(1) average time and O(h) memory, where h is the tree height.

Each test is two lists: the operations (the first is the constructor) and their arguments. The output is what each one returns (`None` for the constructor).""",
    design="BSTIterator",
    starter="""# build_tree(values) is provided by the judge: it turns a level-order list into a TreeNode root.
class BSTIterator:
    def __init__(self, values: List[Optional[int]]):
        root = build_tree(values)
        

    def next(self) -> int:
        

    def has_next(self) -> bool:
        
""",
    examples=[
        dict(args=[["BSTIterator", "next", "next", "has_next", "next", "has_next"], [[[7, 3, 15, None, None, 9, 20]], [], [], [], [], []]],
             explain="Sorted values are 3, 7, 9, 15, 20. We read 3 and 7, more are left, read 9, more are still left."),
        dict(args=[["BSTIterator", "has_next", "next", "has_next"], [[[1]], [], [], []]], explain="One value: True, 1, then False."),
    ],
    constraints=["1 <= number of nodes <= 1000", "At most 2000 calls to next and has_next.", "next is only called when has_next would be True."],
    hints=[
        "The easy version copies an inorder walk into a list. What would let you produce values lazily instead?",
        "Recursive inorder pauses on the call stack. Keep your own stack instead.",
        "Keep a stack of the left edge. `next()` pops the top (the smallest left), then pushes the left edge of its right subtree.",
    ],
    solution="""class BSTIterator:
    def __init__(self, values: List[Optional[int]]):
        self.stack = []
        self._push_left(build_tree(values))

    def _push_left(self, node):
        while node:
            self.stack.append(node)
            node = node.left

    def next(self) -> int:
        node = self.stack.pop()
        self._push_left(node.right)
        return node.val

    def has_next(self) -> bool:
        return len(self.stack) > 0
""",
    walkthrough=[
        ["self.stack = []", "Holds nodes whose left side we have already gone down but whose own value we have not returned yet."],
        ["self._push_left(build_tree(values))", "Turn the list into a tree, then slide down its left edge. The smallest value ends on top."],
        ["def _push_left(self, node): while node: ...", "Push a node and keep going left. This is the 'go left as far as you can' part of inorder."],
        ["node = self.stack.pop()", "The top is the smallest value not returned yet."],
        ["self._push_left(node.right)", "The next values after this node are in its right subtree, starting with that subtree's leftmost node."],
        ["return len(self.stack) > 0", "Anything still on the stack is a value we haven't returned."],
    ],
    approach="Controlled inorder traversal: the stack always holds the left edge of the unvisited part. Each node is pushed and popped once, so next() is O(1) on average and memory is O(h).",
    complexity=["O(1) average per call", "O(h)"],
    tests=[
        dict(args=[["BSTIterator", "next", "has_next"], [[[5]], [], []]], note="single node"),
        dict(args=[["BSTIterator", "next", "next", "next", "has_next"], [[[3, 2, None, 1]], [], [], [], []]], note="left chain"),
        dict(args=[["BSTIterator", "next", "next", "next", "has_next"], [[[1, None, 2, None, 3]], [], [], [], []]], note="right chain"),
        dict(args=[["BSTIterator", "has_next", "has_next", "next", "has_next"], [[[2, 1]], [], [], [], []]], note="has_next called twice must not consume a value"),
        dict(args=[["BSTIterator"] + ["next"] * 7 + ["has_next"], [[FULL7]] + [[]] * 8], note="full tree read completely"),
        dict(args=[["BSTIterator", "next", "next"], [[[-10, -20, 0]], [], []]], note="negative values"),
        dict(args=[["BSTIterator", "next", "has_next", "next", "has_next", "next", "has_next"], [[[2, 1, 4, None, None, 3]], [], [], [], [], [], []]], note="value deep in a right subtree's left side"),
        dict(args=[["BSTIterator", "has_next"], [[[8, 4, 12]], []]], note="no next calls"),
    ],
    gen=lambda r: _gen_iter(r),
    brute="""class BSTIterator:
    def __init__(self, values):
        self.vals = sorted(v for v in values if v is not None)
        self.i = 0
    def next(self):
        self.i += 1
        return self.vals[self.i - 1]
    def has_next(self):
        return self.i < len(self.vals)
""",
    mistake_hints={"wrong": "has_next must not change anything. And after popping a node, push the left edge of its right child, not the right child alone.",
                   "NameError": "Use `build_tree(values)` in the constructor to get the root. It is provided by the judge."},
))


def _gen_iter(r):
    t = random_tree(r, r.randint(1, 30), -200, 200, bst=True)
    n = len([v for v in t if v is not None])
    ops, args = ["BSTIterator"], [[t]]
    left = n
    while True:
        if left and r.random() < 0.65:
            ops.append("next")
            left -= 1
        else:
            ops.append("has_next")
        args.append([])
        if not left and r.random() < 0.5:
            break
    return [ops, args]


PROBLEMS.append(dict(
    id="tr-max-path",
    title="Richest Path Anywhere in the Tree",
    difficulty="Hard",
    tags=["Tree", "DFS", "Dynamic Programming"],
    statement="""A **path** in a binary tree is a sequence of nodes where each pair of neighbors is connected by an edge, and no node appears twice. A path has at least one node and does not have to pass through the root or end at a leaf.

The **path sum** is the sum of the values on it. Given the `root`, return the largest possible path sum. Values can be negative.""",
    fn="best_path_sum",
    params=[("root", "Optional[TreeNode]")],
    ret="int",
    examples=[
        dict(args=[[1, 2, 3]], explain="2 -> 1 -> 3 sums to 6."),
        dict(args=[[-10, 9, 20, None, None, 15, 7]], explain="15 -> 20 -> 7 sums to 42. Including -10 would only lower it."),
        dict(args=[[-3]], explain="A path needs at least one node, so the answer is -3."),
    ],
    constraints=["1 <= number of nodes <= 2000", "-1000 <= Node.val <= 1000"],
    hints=[
        "Like the longest-trail problem, every path has a highest node where it bends. What is the best path bending at a node?",
        "It is node.val plus the best downward path into the left child plus the best downward path into the right child.",
        "A downward branch that sums below zero only hurts, so use max(gain, 0). The helper returns the best ONE-sided downward sum, because a parent can only extend one side.",
    ],
    solution="""class Solution:
    def best_path_sum(self, root: Optional[TreeNode]) -> int:
        best = root.val

        def gain(node):
            nonlocal best
            if node is None:
                return 0
            left = max(gain(node.left), 0)
            right = max(gain(node.right), 0)
            best = max(best, node.val + left + right)
            return node.val + max(left, right)

        gain(root)
        return best
""",
    walkthrough=[
        ["best = root.val", "Any single node is a valid path, so this is a safe starting answer. Don't start at 0: all values might be negative."],
        ["def gain(node):", "Promise: the best sum of a path that starts at `node` and goes straight down (one direction only)."],
        ["if node is None: return 0", "Nothing below contributes nothing."],
        ["left = max(gain(node.left), 0)", "Best downward sum through the left child, but if it is negative, we just don't use that side (0)."],
        ["right = max(gain(node.right), 0)", "Same for the right."],
        ["best = max(best, node.val + left + right)", "The best path that bends here uses both sides. That is a candidate for the overall answer."],
        ["return node.val + max(left, right)", "To the parent we can only offer one side, because a path cannot split into a Y shape."],
    ],
    approach="Postorder DFS. Each node returns its best one-sided downward gain to its parent, while updating a global best with the two-sided path that bends at it.",
    complexity=["O(n)", "O(h)"],
    tests=[
        dict(args=[[5]], note="single positive node"),
        dict(args=[[-1, -2, -3]], note="all negative: best is the single largest node"),
        dict(args=[[2, -1]], note="negative child is skipped"),
        dict(args=[[-10, 5, 6]], note="negative root: best is the single child 6"),
        dict(args=[[1, -2, 3]], note="mixed signs"),
        dict(args=[[5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1]], note="best path bends below the root"),
        dict(args=[LEFT_CHAIN], note="chain: whole chain"),
        dict(args=[[0, 0, 0]], note="zeros"),
    ],
    gen=lambda r: [_rt(r, 1, 25, -30, 30)],
    brute="""class Solution:
    def best_path_sum(self, root):
        adj = defaultdict(list)
        nodes = []
        q = deque([root])
        while q:
            n = q.popleft()
            nodes.append(n)
            for c in (n.left, n.right):
                if c:
                    adj[id(n)].append(c); adj[id(c)].append(n); q.append(c)
        best = max(n.val for n in nodes)
        for s in nodes:
            stack = [(s, None, s.val)]
            while stack:
                n, parent, total = stack.pop()
                best = max(best, total)
                for m in adj[id(n)]:
                    if m is not parent:
                        stack.append((m, n, total + m.val))
        return best
""",
    mistake_hints={"wrong": "Start `best` at the root's value, not 0, since all values may be negative. And return only ONE side to the parent: `node.val + max(left, right)`.",
                   "UnboundLocalError": "Add `nonlocal best` in the helper, or use `self.best`."},
))

CODEC_ADAPTER = """def call(fn, values):
    root = build_tree(values)
    text = fn(root)
    if not isinstance(text, str):
        raise TypeError("serialize must return a str")
    return tree_values(type(fn.__self__)().deserialize(text))
"""

PROBLEMS.append(dict(
    id="tr-codec",
    title="Pack and Unpack a Tree as Text",
    difficulty="Hard",
    tags=["Tree", "DFS", "Design", "String"],
    statement="""You need to save a binary tree to a text file and load it back later. Write two methods in `class Solution`:

- `serialize(root)` turns the tree into a single string.
- `deserialize(data)` turns such a string back into the same tree and returns its root.

Any format is fine as long as the round trip gives back an identical tree (same shape, same values). Do not just keep the tree object around: `serialize` must return a `str`, and the judge calls `deserialize` on a fresh `Solution()`.

**How the tests work:** the judge builds the tree, calls `serialize`, then calls `deserialize` on the result and shows the rebuilt tree as a level-order list. A correct answer shows the input tree again.""",
    fn="serialize",
    params=[("root", "Optional[TreeNode]")],
    ret="Optional[TreeNode]",
    adapter=CODEC_ADAPTER,
    starter="""# Definition for a binary tree node (provided by the judge, no need to paste it):
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    def serialize(self, root: Optional[TreeNode]) -> str:
        

    def deserialize(self, data: str) -> Optional[TreeNode]:
        
""",
    examples=[
        dict(args=[[1, 2, 3, None, None, 4, 5]], explain="Any string works in the middle. The rebuilt tree must match the input."),
        dict(args=[[]], explain="An empty tree must survive the round trip too."),
        dict(args=[[-7, None, 12]], explain="Negative and multi-digit values must not be split or merged."),
    ],
    constraints=["0 <= number of nodes <= 2000", "-1000 <= Node.val <= 1000"],
    hints=[
        "A preorder walk alone is ambiguous. What extra information fixes that?",
        "Write a marker (like `#`) for every missing child. With markers, preorder alone describes the tree exactly.",
        "Join values with commas. To rebuild, read the tokens with an iterator: take one token; if it is `#` return None, otherwise make a node and build its left then its right from the following tokens.",
    ],
    solution="""class Solution:
    def serialize(self, root: Optional[TreeNode]) -> str:
        out = []

        def walk(node):
            if node is None:
                out.append("#")
                return
            out.append(str(node.val))
            walk(node.left)
            walk(node.right)

        walk(root)
        return ",".join(out)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        tokens = iter(data.split(","))

        def build():
            tok = next(tokens)
            if tok == "#":
                return None
            node = TreeNode(int(tok))
            node.left = build()
            node.right = build()
            return node

        return build()
""",
    walkthrough=[
        ["out = []", "Collect tokens in a list and join once at the end. Adding to a string in a loop is slower."],
        ["if node is None: out.append('#')", "Mark every missing child. These markers are what make the format unambiguous."],
        ["out.append(str(node.val)); walk(node.left); walk(node.right)", "Preorder: the node, then its full left subtree, then its full right subtree."],
        ["return ','.join(out)", "Commas separate tokens so -7 and 12 stay whole. `[1, 2]` becomes `1,2,#,#,#`."],
        ["tokens = iter(data.split(','))", "An iterator remembers its position, so each `next(tokens)` hands out the following token, shared by all recursive calls."],
        ["tok = next(tokens); if tok == '#': return None", "Read one token. A marker means an empty spot."],
        ["node = TreeNode(int(tok)); node.left = build(); node.right = build()", "Same order as serialize: node first, then rebuild the left subtree from the next tokens, then the right."],
    ],
    approach="Preorder with null markers, comma separated. Deserialize reads the tokens in the same preorder using a shared iterator.",
    complexity=["O(n)", "O(n)"],
    tests=[
        dict(args=[EMPTY], note="empty tree"),
        dict(args=[ONE], note="single node"),
        dict(args=[[1, 2]], note="left child only"),
        dict(args=[[1, None, 2]], note="right child only (shape must survive)"),
        dict(args=[[-1000, 1000, 0]], note="extreme and zero values"),
        dict(args=[SAME_VALS], note="duplicate values"),
        dict(args=[LEFT_CHAIN], note="chain"),
        dict(args=[[10, 2, 34, None, 5]], note="multi-digit values that could merge without separators"),
    ],
    gen=lambda r: [_rt(r, 0, 60, -1000, 1000)],
    brute="""import json
class Solution:
    def serialize(self, root):
        return json.dumps(tree_values(root))
    def deserialize(self, data):
        return build_tree(json.loads(data))
""",
    mistake_hints={"wrong": "Without markers for missing children, preorder cannot tell a left child from a right child. Also separate values so 1,2 is not read as 12.",
                   "TypeError": "serialize must return a str, not the tree."},
))


# ---------- Second pass: "Learn this problem" walkthroughs and guided steps for every problem ----------

def _mcq(q, options, answer, explain):
    return dict(kind="mcq", q=q, options=options, answer=answer, explain=explain)


def _fill(q, code, blanks, explain):
    return dict(kind="fill", q=q, code=code, blanks=blanks, explain=explain)


def _c(code, explain):
    return dict(code=code, explain=explain)


LEARN = {}
GUIDED = {}

LEARN["tr-mirror"] = dict(
    restate="You get a tree. Flip it like a reflection in a mirror: at **every** node, the left child and right child trade places. Return the same root. Tiny example: root 1 with left 2 and right 3 becomes root 1 with left 3 and right 2.",
    brute="""There is no really slow way here: any correct method must touch every node once to swap its children, so **O(n) is already optimal**. The only choice is how to visit the nodes: recursion (DFS) or a queue (BFS). Both are O(n) time.

In code:

```python
class Solution:
    def mirror_tree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        queue = deque([root])
        while queue:
            node = queue.popleft()
            if node is None:
                continue
            node.left, node.right = node.right, node.left  # swap the children
            queue.append(node.left)
            queue.append(node.right)
        return root
```""",
    insight="Mirroring a tree = mirror the left subtree, mirror the right subtree, then put them on opposite sides. The subtrees are smaller versions of the same problem, which is exactly the lesson's **DFS template** (base case for `None`, trust the two recursive calls, combine).",
    trace="""Example 1: `[4, 2, 7, 1, 3, 6, 9]`.

1. `mirror(4)` asks for `mirror(7)` and `mirror(2)` (right side first because of how the tuple is written).
2. `mirror(7)`: its children 6 and 9 are leaves. A leaf's children are None, so a leaf mirrors to itself. 7 gets left 9, right 6.
3. `mirror(2)`: children 1 and 3 swap. 2 gets left 3, right 1.
4. Back in `mirror(4)`: left becomes the mirrored 7, right becomes the mirrored 2.
5. Level order is now `[4, 7, 2, 9, 6, 3, 1]`.""",
    chunks=[
        _c("class Solution:\n    def mirror_tree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:",
           "The method takes the root of a tree (or None for an empty tree) and returns the root of the mirrored tree. Decide its promise first: *it mirrors the whole subtree starting at `root`*."),
        _c("        if root is None:\n            return None",
           "**Base case.** An empty tree mirrored is still empty. Every recursive branch eventually reaches a missing child, and this line stops it there. Without it you would read `.left` on None and crash."),
        _c("        root.left, root.right = self.mirror_tree(root.right), self.mirror_tree(root.left)",
           "**Trust the calls.** `self.mirror_tree(root.right)` gives back the right subtree already mirrored, and the same for the left. Python evaluates the whole right side of `=` before assigning, so both old children are read before either is overwritten. The mirrored right goes on the left, and the mirrored left goes on the right."),
        _c("        return root",
           "The root node itself does not move. Return it so the caller can attach it."),
    ],
)

LEARN["tr-max-depth"] = dict(
    restate="Count how many levels the tree has: the number of nodes on the longest path from the root straight down to a leaf. An empty tree has 0 levels, a single node has 1.",
    brute="""A clumsy way is to list every root-to-leaf path and take the longest. Listing paths copies them around, which can cost O(n^2) on a long chain. Any correct method must look at every node, so **O(n) is the best possible**, and the simple recursion below reaches it.

In code:

```python
class Solution:
    def deepest_level(self, root: Optional[TreeNode]) -> int:
        paths = []

        def walk(node, path):
            if node is None:
                return
            path = path + [node.val]  # copies the whole path at every node
            if node.left is None and node.right is None:
                paths.append(path)
            walk(node.left, path)
            walk(node.right, path)

        walk(root, [])
        return max((len(path) for path in paths), default=0)
```""",
    insight="If you knew the depth of the left subtree and of the right subtree, the answer would be `1 + max(left, right)`. You need the children's answers first, so this is **postorder DFS** from the lesson template. It is the exact code in the lesson's DFS visual.",
    trace="""Example 1: `[3, 9, 20, None, None, 15, 7]`.

| call | left | right | returns |
| --- | --- | --- | --- |
| depth(9) | 0 | 0 | 1 |
| depth(15) | 0 | 0 | 1 |
| depth(7) | 0 | 0 | 1 |
| depth(20) | 1 | 1 | 2 |
| depth(3) | 1 | 2 | 3 |""",
    chunks=[
        _c("class Solution:\n    def deepest_level(self, root: Optional[TreeNode]) -> int:",
           "Promise: returns the number of levels in the subtree that starts at `root`."),
        _c("        if root is None:\n            return 0",
           "**Base case.** An empty spot has zero levels. Leaves hit this for both their children, which makes a leaf return 1."),
        _c("        left = self.deepest_level(root.left)\n        right = self.deepest_level(root.right)",
           "**Trust the calls.** These are the depths of the two subtrees. You don't trace how they are computed: the promise says they are right."),
        _c("        return 1 + max(left, right)",
           "**Combine.** The longest path from here goes down the deeper side, plus this node itself (the `1 +`)."),
    ],
)

LEARN["tr-same"] = dict(
    restate="Two trees are given. Say True only if they match exactly: same shape and the same value at every matching position. Example: `[1, 2]` and `[1, None, 2]` hold the same values, but 2 is on different sides, so False.",
    brute="""You could write both trees out as level-order lists (with None gaps) and compare the lists. That is also O(n), so brute force is already about as fast as it gets. The recursive version is still worth learning because it is the base for symmetric tree and subtree problems, and it stops at the first difference.

In code:

```python
class Solution:
    def same_tree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        def level_list(root):
            out = []
            queue = deque([root])
            while queue:
                node = queue.popleft()
                if node is None:
                    out.append(None)  # keep the gap, or different shapes could look equal
                    continue
                out.append(node.val)
                queue.append(node.left)
                queue.append(node.right)
            return out

        return level_list(p) == level_list(q)
```""",
    insight="Two trees are identical when their roots match AND their left subtrees are identical AND their right subtrees are identical. That is the **DFS template** applied to two trees at once. The None cases (both None, or exactly one None) are the base cases.",
    trace="""Example 2: `p = [1, 2]`, `q = [1, None, 2]`.

1. `same(1, 1)`: neither is None, values equal. Check the left subtrees.
2. `same(2, None)`: exactly one is None, so return False.
3. `and` stops right away: `same(1, 1)` returns False without checking the right side.""",
    chunks=[
        _c("class Solution:\n    def same_tree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:",
           "Promise: True when the subtrees starting at `p` and `q` are identical."),
        _c("        if p is None and q is None:\n            return True",
           "Two empty spots match. This is where successful comparisons bottom out."),
        _c("        if p is None or q is None or p.val != q.val:\n            return False",
           "Now at least one exists. If only one exists, the shapes differ. If both exist but hold different values, they differ. `or` checks left to right, so `p.val` is only read once we know neither is None."),
        _c("        return self.same_tree(p.left, q.left) and self.same_tree(p.right, q.right)",
           "Roots match, so compare matching children: left with left, right with right. Both must be True, hence `and`."),
    ],
)

LEARN["tr-symmetric"] = dict(
    restate="Return True if the tree looks the same in a mirror held along its center line. The left half must be a flipped copy of the right half, values included.",
    brute="""One brute approach: build a mirrored copy of the right subtree and compare it to the left subtree with the identical-trees check. That works in O(n) but builds a whole extra tree (O(n) extra memory). Comparing the two halves directly avoids the copy.

In code:

```python
class Solution:
    def is_mirror_symmetric(self, root: Optional[TreeNode]) -> bool:
        def flip(node):  # builds a mirrored copy
            if node is None:
                return None
            return TreeNode(node.val, flip(node.right), flip(node.left))

        def same(a, b):  # the identical-trees check
            if a is None or b is None:
                return a is b  # True only if both are missing
            return a.val == b.val and same(a.left, b.left) and same(a.right, b.right)

        if root is None:
            return True
        return same(root.left, flip(root.right))
```""",
    insight="This is the identical-trees check with the children **crossed**: `a.left` must mirror `b.right` and `a.right` must mirror `b.left`. A helper that takes two nodes is the trick whenever a tree problem compares two places at once.",
    trace="""Example 1: `[1, 2, 2, 3, 4, 4, 3]`.

1. `mirror(left 2, right 2)`: values equal. Compare outer pair and inner pair.
2. Outer: `mirror(3, 3)`: equal, both have None children, True.
3. Inner: `mirror(4, 4)`: equal, True.
4. Both True, so the tree is symmetric.""",
    chunks=[
        _c("class Solution:\n    def is_mirror_symmetric(self, root: Optional[TreeNode]) -> bool:\n        def mirror(a, b):",
           "A helper with two nodes. Promise: True if subtree `a` is the mirror image of subtree `b`."),
        _c("            if a is None and b is None:\n                return True\n            if a is None or b is None or a.val != b.val:\n                return False",
           "Same base cases as the identical-trees problem: two empty spots match; one empty spot or different values do not."),
        _c("            return mirror(a.left, b.right) and mirror(a.right, b.left)",
           "The crossed comparison: outer children with outer children, inner with inner. Both must hold."),
        _c("        return root is None or mirror(root.left, root.right)",
           "An empty tree is symmetric. Otherwise compare the root's two subtrees with each other."),
    ],
)

LEARN["tr-path-sum"] = dict(
    restate="Starting at the root and walking down to a leaf, can the numbers along the way add up to exactly `target`? A leaf is a node with no children. Example: in `[1, 2, 3]` the routes sum to 3 and 4.",
    brute="""List every root-to-leaf path as a list, sum each one, and check. Copying paths can cost O(n * h) time and memory. A single DFS that carries a running number does it in O(n), visiting each node once.

In code:

```python
class Solution:
    def has_target_path(self, root: Optional[TreeNode], target: int) -> bool:
        paths = []

        def walk(node, path):
            if node is None:
                return
            path = path + [node.val]  # copies the whole path at every node
            if node.left is None and node.right is None:  # a leaf ends a path
                paths.append(path)
            walk(node.left, path)
            walk(node.right, path)

        walk(root, [])
        for path in paths:
            if sum(path) == target:
                return True
        return False
```""",
    insight="Information flows **down**: each node only needs to know how much budget is left. That is the 'DFS passing information down' template from the lesson (preorder): pass `target - node.val` to the children and decide at the leaves.",
    trace="""Example 1: target 22 on `[5, 4, 8, 11, None, 13, 4, 7, 2]`.

| node | remaining before | remaining after paying | leaf? |
| --- | --- | --- | --- |
| 5 | 22 | 17 | no |
| 4 | 17 | 13 | no |
| 11 | 13 | 2 | no |
| 7 | 2 | -5 | yes, 7 != 2, False |
| 2 | 2 | 0 | yes, 2 == 2, True |

`or` stops there and the answer is True.""",
    chunks=[
        _c("class Solution:\n    def has_target_path(self, root: Optional[TreeNode], target: int) -> bool:\n        if root is None:\n            return False",
           "Promise: True if some route from `root` down to a leaf sums to `target`. An empty spot has no route. This also handles a node with only one child: the missing side returns False."),
        _c("        if root.left is None and root.right is None:\n            return root.val == target",
           "A leaf is the only place a route ends. The route works if this last value uses up exactly the remaining budget."),
        _c("        rest = target - root.val",
           "Pay for this node. The children must make up what is left."),
        _c("        return self.has_target_path(root.left, rest) or self.has_target_path(root.right, rest)",
           "Either side may have a valid route. `or` stops as soon as one says True."),
    ],
)

LEARN["tr-diameter"] = dict(
    restate="Find the longest path between any two nodes, counting edges (the links between parent and child). The path may skip the root. A single node has length 0.",
    brute="""For every node, compute the height of its left and right subtrees with a separate height function, and take the best `left + right`. Each height call is O(n), done for n nodes: **O(n^2)**. With 10^4 nodes that is 10^8 steps.

In code:

```python
class Solution:
    def longest_path_edges(self, root: Optional[TreeNode]) -> int:
        def height(node):  # number of nodes on the longest way down
            if node is None:
                return 0
            return 1 + max(height(node.left), height(node.right))

        def best_from(node):
            if node is None:
                return 0
            through_here = height(node.left) + height(node.right)  # O(n) at every node
            return max(through_here, best_from(node.left), best_from(node.right))

        return best_from(root)
```""",
    insight="Every path has one highest node where it bends, and the longest path bending at a node is `height(left) + height(right)`. The height function already computes both numbers, so update a best-so-far **while** computing heights: one **postorder DFS**, O(n). The helper returns a height, but the answer is kept in a separate variable (the lesson's 'track the real answer outside the recursion' tip).",
    trace="""Example 1: `[1, 2, 3, 4, 5]`.

| node | left h | right h | best = max(best, l + r) | returns 1 + max |
| --- | --- | --- | --- | --- |
| 4 | 0 | 0 | 0 | 1 |
| 5 | 0 | 0 | 0 | 1 |
| 2 | 1 | 1 | 2 | 2 |
| 3 | 0 | 0 | 2 | 1 |
| 1 | 2 | 1 | 3 | 3 |

Answer: 3.""",
    chunks=[
        _c("class Solution:\n    def longest_path_edges(self, root: Optional[TreeNode]) -> int:\n        best = 0",
           "`best` holds the longest path found so far. It starts at 0, the answer for an empty tree or a single node."),
        _c("        def height(node):\n            nonlocal best\n            if node is None:\n                return 0",
           "The helper returns the height (number of nodes on the longest downward path). `nonlocal best` lets it update the outer variable. An empty spot has height 0."),
        _c("            left = height(node.left)\n            right = height(node.right)\n            best = max(best, left + right)",
           "Get both heights first (postorder). The longest path bending here goes `left` edges down one side and `right` edges down the other."),
        _c("            return 1 + max(left, right)",
           "What the parent needs: how far down it can reach through this node."),
        _c("        height(root)\n        return best",
           "Run the walk for its side effect on `best`, then return it."),
    ],
)

LEARN["tr-balanced"] = dict(
    restate="A tree is balanced if, at every node, the left and right heights differ by at most 1. Return True or False. Checking only the root is not enough.",
    brute="""For every node call a height function on both children and compare. Height is O(n) and you do it at every node: **O(n^2)** for a long chain. That recomputes the same heights again and again.

In code:

```python
class Solution:
    def is_height_balanced(self, root: Optional[TreeNode]) -> bool:
        def height(node):
            if node is None:
                return 0
            return 1 + max(height(node.left), height(node.right))

        def ok(node):
            if node is None:
                return True
            if abs(height(node.left) - height(node.right)) > 1:  # O(n) at every node
                return False
            return ok(node.left) and ok(node.right)

        return ok(root)
```""",
    insight="Compute heights bottom up once (postorder) and check balance at the same time. Use a special value, -1, to mean 'already unbalanced somewhere below', so the failure travels up without extra work.",
    trace="""Example 2: `[1, 2, 2, 3, 3, None, None, 4, 4]`.

| node | left | right | result |
| --- | --- | --- | --- |
| 4 (left) | 0 | 0 | 1 |
| 4 (right) | 0 | 0 | 1 |
| 3 (left) | 1 | 1 | 2 |
| 3 (right) | 0 | 0 | 1 |
| 2 (left) | 2 | 1 | 3 |
| 2 (right) | 0 | 0 | 1 |
| 1 | 3 | 1 | differ by 2, -1 |

Answer: False.""",
    chunks=[
        _c("class Solution:\n    def is_height_balanced(self, root: Optional[TreeNode]) -> bool:\n        def height(node):\n            if node is None:\n                return 0",
           "Helper promise: the height of the subtree, or -1 if it is unbalanced anywhere. An empty subtree has height 0 and is balanced."),
        _c("            left = height(node.left)\n            if left == -1:\n                return -1",
           "If the left side already failed, pass -1 up immediately. No need to look at the right side."),
        _c("            right = height(node.right)\n            if right == -1 or abs(left - right) > 1:\n                return -1",
           "Fail if the right side failed, or if this node's two heights differ by more than 1. `abs` gives the difference ignoring which side is taller."),
        _c("            return 1 + max(left, right)",
           "Balanced so far: report the real height."),
        _c("        return height(root) != -1",
           "The whole tree is balanced exactly when no -1 reached the top."),
    ],
)

LEARN["tr-subtree"] = dict(
    restate="Is there a node in the big tree `root` where, if you cut it out with everything below it, you get exactly the tree `sub`? Extra children anywhere make it not match.",
    brute="""Try every node of `root` as a starting point and run the identical-trees check. That costs O(n * m) for n nodes in root and m in sub. For these sizes (1000 by 100) that is at most 10^5 steps, which is fine, so the brute force **is** the expected solution here. (A faster O(n + m) version turns both trees into strings and does string matching, which is beyond what interviews usually expect.)

In code:

```python
class Solution:
    def contains_subtree(self, root: Optional[TreeNode], sub: Optional[TreeNode]) -> bool:
        def same(a, b):  # the identical-trees check
            if a is None or b is None:
                return a is b  # True only if both are missing
            return a.val == b.val and same(a.left, b.left) and same(a.right, b.right)

        def try_from(node):  # try every node as the starting point
            if node is None:
                return False
            return same(node, sub) or try_from(node.left) or try_from(node.right)

        return try_from(root)
```""",
    insight="Reuse a tool you already have: the identical-trees helper. The outer recursion just asks 'does it match here, or somewhere on the left, or somewhere on the right?'",
    trace="""Example 1: root `[3, 4, 5, 1, 2]`, sub `[4, 1, 2]`.

1. At 3: `same(3, 4)` fails on values. Try the left subtree.
2. At 4: `same(4, 4)` checks 1 vs 1 and 2 vs 2, both leaves. True.
3. Return True without trying 5.""",
    chunks=[
        _c("class Solution:\n    def contains_subtree(self, root: Optional[TreeNode], sub: Optional[TreeNode]) -> bool:\n        def same(a, b):\n            if a is None and b is None:\n                return True\n            if a is None or b is None or a.val != b.val:\n                return False\n            return same(a.left, b.left) and same(a.right, b.right)",
           "The identical-trees check, copied in as a helper. It compares two subtrees position by position."),
        _c("        if root is None:\n            return False",
           "No node left to start from. `sub` always has at least one node, so an empty spot can't match it."),
        _c("        if same(root, sub):\n            return True",
           "Does the subtree starting at this exact node match?"),
        _c("        return self.contains_subtree(root.left, sub) or self.contains_subtree(root.right, sub)",
           "If not, the match may start somewhere below. Search both sides; `or` stops at the first success."),
    ],
)

LEARN["tr-level-avg"] = dict(
    restate="For each level of the tree (top row, next row, ...), average the values on that level. Return the averages as floats from top to bottom.",
    brute="""You could compute each node's depth, then for each depth scan all nodes again to collect that level: O(n * h). Grouping the nodes by level in one pass is O(n), and BFS gives you levels for free.

In code:

```python
class Solution:
    def level_averages(self, root: Optional[TreeNode]) -> List[float]:
        nodes = []  # (depth, value) for every node

        def walk(node, depth):
            if node is None:
                return
            nodes.append((depth, node.val))
            walk(node.left, depth + 1)
            walk(node.right, depth + 1)

        walk(root, 0)
        out = []
        deepest = max((d for d, _ in nodes), default=-1)
        for depth in range(deepest + 1):
            level = [v for d, v in nodes if d == depth]  # scans every node for each level
            out.append(sum(level) / len(level))
        return out
```""",
    insight="'Each level' is the signal for **BFS** with the lesson's level loop: at the start of a level, `len(q)` is the number of nodes on it. Sum those, divide by the count.",
    trace="""Example 1: `[3, 9, 20, None, None, 15, 7]`.

| level | queue at start | size | sum | average |
| --- | --- | --- | --- | --- |
| 0 | [3] | 1 | 3 | 3.0 |
| 1 | [9, 20] | 2 | 29 | 14.5 |
| 2 | [15, 7] | 2 | 22 | 11.0 |""",
    chunks=[
        _c("class Solution:\n    def level_averages(self, root: Optional[TreeNode]) -> List[float]:\n        if root is None:\n            return []\n        out, q = [], deque([root])",
           "Empty tree: no levels. Otherwise `out` collects the answers and the BFS queue starts with the root. `deque` makes taking from the front fast."),
        _c("        while q:\n            size = len(q)\n            total = 0",
           "One pass of this loop is one level. Freeze the level size now, before children are added."),
        _c("            for _ in range(size):\n                node = q.popleft()\n                total += node.val",
           "Take exactly this level's nodes from the front and add their values."),
        _c("                if node.left:\n                    q.append(node.left)\n                if node.right:\n                    q.append(node.right)",
           "Queue the children; they form the next level."),
        _c("            out.append(total / size)\n        return out",
           "`/` is true division in Python 3, so 29 / 2 gives 14.5. Then return all averages."),
    ],
)

LEARN["tr-bst-min-gap"] = dict(
    restate="The tree is a binary search tree of distinct numbers. Find the smallest difference between any two of its values.",
    brute="""Compare every pair of values: **O(n^2)**. Or collect all values, sort them (O(n log n)), and compare neighbors. Both ignore the fact that a BST already stores values in order.

In code:

```python
class Solution:
    def smallest_gap(self, root: Optional[TreeNode]) -> int:
        vals = []

        def walk(node):
            if node is None:
                return
            vals.append(node.val)
            walk(node.left)
            walk(node.right)

        walk(root)
        best = inf
        for i in range(len(vals)):  # compare every pair
            for j in range(i + 1, len(vals)):
                best = min(best, abs(vals[i] - vals[j]))
        return best
```""",
    insight="In sorted order, the closest pair is always two neighbors. The lesson's **BST property** says an **inorder** walk visits values in sorted order, so remember the previous value during inorder and compare: O(n), no sorting.",
    trace="""Example 1: `[4, 2, 6, 1, 3]`. Inorder visits 1, 2, 3, 4, 6.

| visit | prev | gap | best |
| --- | --- | --- | --- |
| 1 | None | - | inf |
| 2 | 1 | 1 | 1 |
| 3 | 2 | 1 | 1 |
| 4 | 3 | 1 | 1 |
| 6 | 4 | 2 | 1 |""",
    chunks=[
        _c("class Solution:\n    def smallest_gap(self, root: Optional[TreeNode]) -> int:\n        best = float(\"inf\")\n        prev = None",
           "`best` starts at infinity so any real gap is smaller. `prev` remembers the value visited just before, None at the start."),
        _c("        def inorder(node):\n            nonlocal best, prev\n            if node is None:\n                return\n            inorder(node.left)",
           "Standard inorder: `nonlocal` lets the helper update the outer variables. Visit the smaller values (left side) first."),
        _c("            if prev is not None:\n                best = min(best, node.val - prev)\n            prev = node.val",
           "This is the 'inorder work' spot. Values arrive in increasing order, so `node.val - prev` is the gap to its sorted neighbor. Then this node becomes `prev`."),
        _c("            inorder(node.right)\n\n        inorder(root)\n        return best",
           "Finish with the bigger values, start the walk at the root, and return the best gap."),
    ],
)

LEARN["tr-level-order"] = dict(
    restate="Read the tree row by row, top to bottom, left to right, and return each row as its own list.",
    brute="""You could compute the depth of every node and then, for each depth, scan the whole tree again to collect that row: O(n * h), up to O(n^2) for a chain. BFS gets every row in one pass.

In code:

```python
class Solution:
    def levels(self, root: Optional[TreeNode]) -> List[List[int]]:
        nodes = []  # (depth, value) for every node, left to right

        def walk(node, depth):
            if node is None:
                return
            nodes.append((depth, node.val))
            walk(node.left, depth + 1)
            walk(node.right, depth + 1)

        walk(root, 0)
        out = []
        deepest = max((d for d, _ in nodes), default=-1)
        for depth in range(deepest + 1):
            row = [v for d, v in nodes if d == depth]  # scans every node for each row
            out.append(row)
        return out
```""",
    insight="'Row by row' is the classic **BFS** signal. This is the lesson's BFS template word for word: the trick is that `len(q)` at the start of each round is exactly one level.",
    trace="""Example 1: `[3, 9, 20, None, None, 15, 7]`.

| round | queue at start | popped | children added | level |
| --- | --- | --- | --- | --- |
| 1 | [3] | 3 | 9, 20 | [3] |
| 2 | [9, 20] | 9, 20 | 15, 7 | [9, 20] |
| 3 | [15, 7] | 15, 7 | none | [15, 7] |""",
    chunks=[
        _c("class Solution:\n    def levels(self, root: Optional[TreeNode]) -> List[List[int]]:\n        if root is None:\n            return []\n        out, q = [], deque([root])",
           "An empty tree has no rows. Otherwise start the queue with the root."),
        _c("        while q:\n            level = []\n            for _ in range(len(q)):",
           "Each pass of `while` builds one row. `range(len(q))` is computed once, before any children are added, so it covers only this level."),
        _c("                node = q.popleft()\n                level.append(node.val)",
           "Take the oldest node (front of the queue) and record its value."),
        _c("                if node.left:\n                    q.append(node.left)\n                if node.right:\n                    q.append(node.right)",
           "Children go to the back, left before right, so the next row comes out left to right."),
        _c("            out.append(level)\n        return out",
           "Save the finished row and, when the queue is empty, return all rows."),
    ],
)

LEARN["tr-right-view"] = dict(
    restate="Stand to the right of the tree. On each level you see only the last (rightmost) node. List those values from top to bottom.",
    brute="""A tempting shortcut is to follow `.right` pointers from the root. It is fast but **wrong**: if a level's only node is on the left, you miss it (Example 2). The correct simple approach is full BFS, which is O(n) and optimal, since every node might be the visible one.

In code:

```python
class Solution:
    def right_view(self, root: Optional[TreeNode]) -> List[int]:
        if root is None:
            return []
        rows = []  # every full row, using BFS
        queue = deque([root])
        while queue:
            row = []
            for _ in range(len(queue)):  # exactly the nodes on this level
                node = queue.popleft()
                row.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            rows.append(row)
        return [row[-1] for row in rows]  # the last value in each row is the visible one
```""",
    insight="'Each level' means **BFS by level**. In the level loop, the node at position `size - 1` is the last one, so it is the visible one.",
    trace="""Example 1: `[1, 2, 3, None, 5, None, 4]`.

| level | nodes left to right | last one |
| --- | --- | --- |
| 0 | 1 | 1 |
| 1 | 2, 3 | 3 |
| 2 | 5, 4 | 4 |

Answer: [1, 3, 4].""",
    chunks=[
        _c("class Solution:\n    def right_view(self, root: Optional[TreeNode]) -> List[int]:\n        if root is None:\n            return []\n        out, q = [], deque([root])",
           "Empty tree shows nothing. Otherwise set up BFS."),
        _c("        while q:\n            size = len(q)\n            for i in range(size):\n                node = q.popleft()",
           "Freeze the level size and walk the level with its position `i`."),
        _c("                if i == size - 1:\n                    out.append(node.val)",
           "The last node of the level is the one you can see from the right."),
        _c("                if node.left:\n                    q.append(node.left)\n                if node.right:\n                    q.append(node.right)\n        return out",
           "Queue the children left then right so each level stays in left-to-right order, and return the visible values at the end."),
    ],
)

LEARN["tr-zigzag"] = dict(
    restate="Like reading rows of the tree, but alternate direction: first row left to right, second right to left, and so on.",
    brute="""This is already O(n) with BFS. The 'brute' mistake is trying to change the order you add children to the queue, which scrambles the next level. Keep BFS normal and only reverse the output row.

In code:

```python
class Solution:
    def zigzag_levels(self, root: Optional[TreeNode]) -> List[List[int]]:
        if root is None:
            return []
        rows = []  # normal left-to-right rows first
        queue = deque([root])
        while queue:
            row = []
            for _ in range(len(queue)):  # exactly the nodes on this level
                node = queue.popleft()
                row.append(node.val)
                if node.left:
                    queue.append(node.left)
                if node.right:
                    queue.append(node.right)
            rows.append(row)
        for i in range(1, len(rows), 2):  # then flip every second row
            rows[i].reverse()
        return rows
```""",
    insight="Start from the **BFS level-order template** and add one boolean flag. Reversing a row with `level[::-1]` costs O(row size), so the total is still O(n).",
    trace="""Example 1: `[3, 9, 20, None, None, 15, 7]`.

| level | collected | left_to_right | saved |
| --- | --- | --- | --- |
| 0 | [3] | True | [3] |
| 1 | [9, 20] | False | [20, 9] |
| 2 | [15, 7] | True | [15, 7] |""",
    chunks=[
        _c("class Solution:\n    def zigzag_levels(self, root: Optional[TreeNode]) -> List[List[int]]:\n        if root is None:\n            return []\n        out, q = [], deque([root])\n        left_to_right = True",
           "BFS setup plus a flag for the direction of the current row. The first row reads left to right."),
        _c("        while q:\n            level = []\n            for _ in range(len(q)):\n                node = q.popleft()\n                level.append(node.val)\n                if node.left:\n                    q.append(node.left)\n                if node.right:\n                    q.append(node.right)",
           "Ordinary level-order BFS. Children are always added left then right; nothing changes here."),
        _c("            out.append(level if left_to_right else level[::-1])",
           "Only the saved row changes. `level[::-1]` makes a reversed copy."),
        _c("            left_to_right = not left_to_right\n        return out",
           "Flip the direction for the next row, and return all rows at the end."),
    ],
)

LEARN["tr-good-nodes"] = dict(
    restate="Walk from the root down to each node. If nothing on that walk is bigger than the node, count it. The root always counts. Equal values are fine.",
    brute="""For each node, rebuild its path from the root and check every value on it: O(n * h), up to O(n^2) on a chain.

In code:

```python
class Solution:
    def count_unbeaten(self, root: Optional[TreeNode]) -> int:
        count = 0

        def walk(node, path):  # path holds every value above this node
            nonlocal count
            if node is None:
                return
            if all(v <= node.val for v in path):  # checks the whole path again
                count += 1
            walk(node.left, path + [node.val])
            walk(node.right, path + [node.val])

        walk(root, [])
        return count
```""",
    insight="You don't need the whole path, only its **maximum**. Pass that maximum down as a parameter: the lesson's 'DFS passing information down' (preorder) template. Each call has its own copy, so siblings never interfere.",
    trace="""Example 1: `[3, 1, 4, 3, None, 1, 5]`.

| node | best above | good? | best for children |
| --- | --- | --- | --- |
| 3 (root) | 3 | yes | 3 |
| 1 | 3 | no | 3 |
| 3 (under 1) | 3 | yes | 3 |
| 4 | 3 | yes | 4 |
| 1 (under 4) | 4 | no | 4 |
| 5 | 4 | yes | 5 |

Count: 4.""",
    chunks=[
        _c("class Solution:\n    def count_unbeaten(self, root: Optional[TreeNode]) -> int:\n        def dfs(node, best):\n            if node is None:\n                return 0",
           "Helper promise: count of unbeaten nodes in this subtree, where `best` is the largest value on the path above it. An empty spot counts 0."),
        _c("            good = 1 if node.val >= best else 0",
           "Unbeaten if nothing above is strictly bigger. `>=` because ties are allowed."),
        _c("            best = max(best, node.val)",
           "Update the path maximum for the children. This only changes this call's local `best`."),
        _c("            return good + dfs(node.left, best) + dfs(node.right, best)",
           "This node's count plus both subtrees."),
        _c("        return dfs(root, root.val)",
           "Start with the root's own value as the maximum so the root counts."),
    ],
)

LEARN["tr-validate-bst"] = dict(
    restate="Check whether the tree follows the BST rule everywhere: everything in a node's left subtree is strictly smaller, and everything in its right subtree strictly bigger. Duplicates break it.",
    brute="""For every node, scan its whole left subtree and right subtree to check all values: **O(n^2)** on a chain. A common wrong shortcut is comparing only a node with its two children, which misses Example 2.

In code:

```python
class Solution:
    def is_valid_bst(self, root: Optional[TreeNode]) -> bool:
        def values(node):  # every value in this subtree
            if node is None:
                return []
            return values(node.left) + [node.val] + values(node.right)

        def ok(node):
            if node is None:
                return True
            for v in values(node.left):   # everything on the left must be smaller
                if v >= node.val:
                    return False
            for v in values(node.right):  # everything on the right must be bigger
                if v <= node.val:
                    return False
            return ok(node.left) and ok(node.right)

        return ok(root)
```""",
    insight="Every node has an allowed range `(low, high)` decided by its ancestors. Going left, the node's value becomes the new upper bound; going right, it becomes the new lower bound. That is preorder DFS **passing information down**, and it checks each node once: O(n). (Equivalent idea from the lesson: the inorder walk of a valid BST is strictly increasing.)",
    trace="""Example 2: `[5, 1, 6, None, None, 3, 7]`.

| node | low | high | fits? |
| --- | --- | --- | --- |
| 5 | -inf | inf | yes |
| 1 | -inf | 5 | yes |
| 6 | 5 | inf | yes |
| 3 | 5 | 6 | no, 3 is not above 5 |

Answer: False.""",
    chunks=[
        _c("class Solution:\n    def is_valid_bst(self, root: Optional[TreeNode]) -> bool:\n        def ok(node, low, high):\n            if node is None:\n                return True",
           "Helper promise: True if this subtree is a valid BST with all values strictly between `low` and `high`. An empty subtree breaks no rule."),
        _c("            if not (low < node.val < high):\n                return False",
           "Python chains comparisons: this reads 'low < val and val < high'. Strict `<` also rejects duplicates."),
        _c("            return ok(node.left, low, node.val) and ok(node.right, node.val, high)",
           "Left subtree: everything must also be below this node, so the upper bound becomes `node.val`. Right subtree: the lower bound becomes `node.val`."),
        _c("        return ok(root, float(\"-inf\"), float(\"inf\"))",
           "The root may hold any value, so start with an unlimited range."),
    ],
)

LEARN["tr-kth-smallest"] = dict(
    restate="In a BST, return the k-th smallest value (k = 1 is the smallest).",
    brute="""Collect every value, sort, and index `[k - 1]`: O(n log n) time and O(n) memory, even if k is 1. A full inorder walk avoids sorting (O(n)), but still visits everything.

In code:

```python
class Solution:
    def kth_smallest(self, root: Optional[TreeNode], k: int) -> int:
        vals = []

        def walk(node):
            if node is None:
                return
            vals.append(node.val)
            walk(node.left)
            walk(node.right)

        walk(root)
        vals.sort()
        return vals[k - 1]
```""",
    insight="The **BST property**: inorder is sorted order. Doing inorder with your own stack (instead of recursion) lets you **stop** as soon as you have counted k values: O(h + k).",
    trace="""Example 2: `[5, 3, 6, 2, 4, None, None, 1]`, k = 3.

1. Slide left from 5: stack [5, 3, 2, 1].
2. Pop 1, k becomes 2. 1 has no right child.
3. Pop 2, k becomes 1. 2 has no right child.
4. Pop 3, k becomes 0. Return 3.""",
    chunks=[
        _c("class Solution:\n    def kth_smallest(self, root: Optional[TreeNode], k: int) -> int:\n        stack = []\n        node = root",
           "We simulate recursion with our own `stack`, so we can quit early. `node` is where we are now."),
        _c("        while True:\n            while node:\n                stack.append(node)\n                node = node.left",
           "Go left as far as possible, saving each node to come back to. The smallest unvisited value ends up on top."),
        _c("            node = stack.pop()\n            k -= 1\n            if k == 0:\n                return node.val",
           "Pop the next value in sorted order and count it. When the count hits k, that is the answer."),
        _c("            node = node.right",
           "The next bigger values are in this node's right subtree. The loop will slide down its left edge next."),
    ],
)

LEARN["tr-lca-bst"] = dict(
    restate="Two nodes p and q are in a BST. Find the deepest node that has both below it (a node counts as below itself).",
    brute="""Find the path from the root to p and the path to q, then walk both paths together until they differ. That is O(h) time but O(h) memory for the paths, and it ignores the BST ordering, which tells you the direction immediately.

In code:

```python
class Solution:
    def shared_ancestor_bst(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
        def path_to(target):  # every node from the root down to target
            path = [root]
            node = root
            while node.val != target.val:
                if target.val < node.val:
                    node = node.left
                else:
                    node = node.right
                path.append(node)
            return path

        shared = None
        for a, b in zip(path_to(p), path_to(q)):
            if a is not b:  # the paths split here
                break
            shared = a
        return shared
```""",
    insight="The **BST property** tells you where p and q are: if both are smaller than the current node, both are on the left; if both are bigger, both on the right. The first node where they are not on the same side (or one of them is the node) is the answer. No recursion needed: O(h) time, O(1) memory.",
    trace="""Example 2: tree `[6, 2, 8, 0, 4, 7, 9, None, None, 3, 5]`, p = 2, q = 4.

1. At 6: both 2 and 4 are smaller. Go left.
2. At 2: p is this node, so they are not both on one side. Return 2.""",
    chunks=[
        _c("class Solution:\n    def shared_ancestor_bst(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:\n        node = root",
           "p and q are real nodes, so compare `p.val` and `q.val`. Start at the root, which is an ancestor of everything."),
        _c("        while node:\n            if p.val < node.val and q.val < node.val:\n                node = node.left",
           "Both smaller: both are in the left subtree, so a deeper common ancestor exists there."),
        _c("            elif p.val > node.val and q.val > node.val:\n                node = node.right",
           "Both bigger: move right."),
        _c("            else:\n                return node",
           "They split here, or one of them is this node. No deeper node contains both."),
    ],
)

LEARN["tr-lca-binary"] = dict(
    restate="Same question as the BST version, but the tree has no ordering. Find the deepest node that has both p and q in its subtree.",
    brute="""Record the root-to-p path and the root-to-q path (each found with a DFS), then walk them together and keep the last shared node. It is O(n), but needs two searches and extra lists. The one-pass recursion is shorter and what interviewers expect.

In code:

```python
class Solution:
    def shared_ancestor(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:
        def path_to(node, target):  # the list of nodes from node down to target, or None
            if node is None:
                return None
            if node is target:
                return [node]
            below = path_to(node.left, target) or path_to(node.right, target)
            if below is None:
                return None
            return [node] + below

        shared = None
        for a, b in zip(path_to(root, p), path_to(root, q)):
            if a is not b:  # the paths split here
                break
            shared = a
        return shared
```""",
    insight="Without ordering you search both sides. Make the function **report** what it found: p, q, the answer, or None. In **postorder**, a node whose left and right calls both report something is where the paths meet. If only one side reports, pass it up.",
    trace="""Example 3: tree `[3, 5, 1, 6, 2, 0, 8, None, None, 7, 4]`, p = 7, q = 6.

| call | left result | right result | returns |
| --- | --- | --- | --- |
| at 6 | - | - | 6 (it is q) |
| at 7 | - | - | 7 (it is p) |
| at 4 | None | None | None |
| at 2 | 7 | None | 7 |
| at 5 | 6 | 7 | 5 (both sides) |
| at 1 | None | None | None |
| at 3 | 5 | None | 5 |""",
    chunks=[
        _c("class Solution:\n    def shared_ancestor(self, root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode:\n        if root is None or root is p or root is q:\n            return root",
           "Empty spot: report None. Found p or q: report it immediately. If the other one is below it, this node is the ancestor anyway, so there is no need to look further. `is` compares node identity."),
        _c("        left = self.shared_ancestor(root.left, p, q)\n        right = self.shared_ancestor(root.right, p, q)",
           "Ask both subtrees what they found."),
        _c("        if left and right:\n            return root",
           "One target on each side: this node is the lowest point that sees both."),
        _c("        return left or right",
           "Otherwise pass up whatever was found (or None). `left or right` returns the first one that is not None."),
    ],
)

LEARN["tr-root-leaf-numbers"] = dict(
    restate="Each node holds one digit. Each root-to-leaf path spells a number (1 -> 2 spells 12). Add up all these numbers.",
    brute="""Build each path's digits as a string, convert with `int()` at each leaf, then sum. That copies strings at every step, O(n * h). Building the number arithmetically while walking down is O(n).

In code:

```python
class Solution:
    def sum_path_numbers(self, root: Optional[TreeNode]) -> int:
        numbers = []

        def walk(node, digits):
            if node is None:
                return
            digits = digits + str(node.val)  # copies the string at every step
            if node.left is None and node.right is None:
                numbers.append(int(digits))
            walk(node.left, digits)
            walk(node.right, digits)

        walk(root, "")
        return sum(numbers)
```""",
    insight="Appending a digit d to a number x is `x * 10 + d`. Carry the number so far **down** the tree (preorder DFS passing information down) and return it at the leaves.",
    trace="""Example 2: `[4, 9, 0, 5, 1]`.

| node | so_far | leaf? |
| --- | --- | --- |
| 4 | 4 | no |
| 9 | 49 | no |
| 5 | 495 | yes, return 495 |
| 1 | 491 | yes, return 491 |
| 0 | 40 | yes, return 40 |

Total: 495 + 491 + 40 = 1026.""",
    chunks=[
        _c("class Solution:\n    def sum_path_numbers(self, root: Optional[TreeNode]) -> int:\n        def dfs(node, so_far):\n            if node is None:\n                return 0",
           "Helper promise: total of all finished numbers in this subtree, given the digits above spell `so_far`. A missing child adds nothing."),
        _c("            so_far = so_far * 10 + node.val",
           "Shift the existing digits one place left and put this digit at the end."),
        _c("            if node.left is None and node.right is None:\n                return so_far",
           "A leaf finishes the number."),
        _c("            return dfs(node.left, so_far) + dfs(node.right, so_far)\n\n        return dfs(root, 0)",
           "Otherwise add up the numbers that continue on both sides. Start at the root with 0 digits so far."),
    ],
)

LEARN["tr-count-complete"] = dict(
    restate="The tree is complete: every row is full except maybe the last, which is packed to the left. Count the nodes, ideally faster than visiting all of them.",
    brute="""Visit every node and count: O(n). It is correct and passes, but it ignores the complete shape.

In code:

```python
class Solution:
    def count_nodes(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        return 1 + self.count_nodes(root.left) + self.count_nodes(root.right)
```""",
    insight="A **perfect** tree (all rows full) of height h has `2^h - 1` nodes. You can test 'perfect' cheaply by comparing the leftmost depth and the rightmost depth. If they differ, recurse on both children: in a complete tree at least one child is perfect, so it returns right away. Total O((log n)^2).",
    trace="""Example 1: `[1, 2, 3, 4, 5, 6]`.

1. At 1: left edge 1-2-4 has length 3, right edge 1-3 has length 2. Not perfect: 1 + count(2) + count(3).
2. At 2: left edge 2-4 is 2, right edge 2-5 is 2. Perfect: 2^2 - 1 = 3.
3. At 3: left edge 3-6 is 2, right edge 3 is 1. Not perfect: 1 + count(6) + count(None).
4. count(6) = 1 (edges 1 and 1), count(None) = 0, so count(3) = 2.
5. Total 1 + 3 + 2 = 6.""",
    chunks=[
        _c("class Solution:\n    def count_nodes(self, root: Optional[TreeNode]) -> int:\n        if root is None:\n            return 0",
           "Empty tree: 0 nodes."),
        _c("        left_h, node = 0, root\n        while node:\n            left_h += 1\n            node = node.left",
           "Walk straight down the left edge, counting levels."),
        _c("        right_h, node = 0, root\n        while node:\n            right_h += 1\n            node = node.right",
           "Same along the right edge."),
        _c("        if left_h == right_h:\n            return (1 << left_h) - 1",
           "Equal edges in a complete tree mean every row is full. `1 << h` shifts the bit 1 left h places, which is 2^h. So this is 2^h - 1 without visiting the nodes."),
        _c("        return 1 + self.count_nodes(root.left) + self.count_nodes(root.right)",
           "Not perfect: count this node and recurse. One side is always perfect and answers immediately."),
    ],
)

LEARN["tr-flatten"] = dict(
    restate="Rewire the tree so it becomes a single chain going right: every `left` is None, and following `right` visits the nodes in preorder (node, left subtree, right subtree). Change the tree itself; return nothing.",
    brute="""Do a preorder walk, store the nodes in a list, then relink them: `nodes[i].left = None; nodes[i].right = nodes[i + 1]`. That is O(n) time but O(n) extra memory for the list.

In code:

```python
class Solution:
    def flatten_to_chain(self, root: Optional[TreeNode]) -> None:
        nodes = []

        def preorder(node):
            if node is None:
                return
            nodes.append(node)
            preorder(node.left)
            preorder(node.right)

        preorder(root)
        for i in range(len(nodes)):
            nodes[i].left = None
            nodes[i].right = nodes[i + 1] if i + 1 < len(nodes) else None
```""",
    insight="In preorder, a node's right subtree comes right after the **last** node of its left subtree, which is the left subtree's rightmost node. So: hang the right subtree there, move the left subtree into the right slot, clear left, and step right. Repeat down the chain. O(n) time, O(1) extra memory.",
    trace="""Example 1: `[1, 2, 5, 3, 4, None, 6]`.

1. At 1: left subtree is 2 (with 3, 4). Its rightmost node is 4. Attach 5 (and 6) under 4's right. Move 2 to 1's right, clear 1's left. Chain: 1 -> 2, and 2 still has left 3, right 4 -> 5 -> 6.
2. At 2: left subtree is 3, its rightmost node is 3. Attach 4 under 3's right. Move 3 to the right. Chain: 1 -> 2 -> 3 -> 4 -> 5 -> 6.
3. At 3, 4, 5, 6: no left child, just step right. Done.""",
    chunks=[
        _c("class Solution:\n    def flatten_to_chain(self, root: Optional[TreeNode]) -> None:\n        node = root\n        while node:",
           "Walk down what will become the chain. The method returns None; the judge looks at the changed tree."),
        _c("            if node.left:\n                tail = node.left\n                while tail.right:\n                    tail = tail.right",
           "Only nodes with a left subtree need work. Find that subtree's rightmost node `tail`: it is the last one in preorder."),
        _c("                tail.right = node.right",
           "Hang the old right subtree after `tail`, because preorder visits it after the whole left subtree. Do this before overwriting `node.right` or it would be lost."),
        _c("                node.right = node.left\n                node.left = None",
           "Move the left subtree into the right slot and clear the left pointer."),
        _c("            node = node.right",
           "Step to the next node in the chain. Its own left subtree will be handled when we get there."),
    ],
)

LEARN["tr-build-pre-in"] = dict(
    restate="You have two lists from the same tree: preorder (node, left, right) and inorder (left, node, right). All values are distinct. Rebuild the tree.",
    brute="""Take `preorder[0]` as the root, find it in inorder with `.index()`, slice both lists into left and right parts, and recurse. `.index()` and slicing are O(n) at every node: **O(n^2)** for a skewed tree.

In code:

```python
class Solution:
    def rebuild_tree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        if not preorder:
            return None
        root = TreeNode(preorder[0])        # preorder always starts with the root
        m = inorder.index(preorder[0])      # O(n): everything before m is the left subtree
        root.left = self.rebuild_tree(preorder[1:m + 1], inorder[:m])
        root.right = self.rebuild_tree(preorder[m + 1:], inorder[m + 1:])
        return root
```""",
    insight="Preorder lists roots first; inorder splits around each root. Two speedups: a dict from value to inorder position (O(1) lookup instead of `.index()`), and index ranges plus a moving pointer into preorder instead of slicing. Together: O(n).",
    trace="""Example 1: preorder `[3, 9, 20, 15, 7]`, inorder `[9, 3, 15, 20, 7]`.

| step | preorder pointer value | inorder range | mid | result |
| --- | --- | --- | --- | --- |
| 1 | 3 | 0..4 | 1 | root 3; left range 0..0, right 2..4 |
| 2 | 9 | 0..0 | 0 | 9 is a leaf |
| 3 | 20 | 2..4 | 3 | 20; left 2..2, right 4..4 |
| 4 | 15 | 2..2 | 2 | leaf |
| 5 | 7 | 4..4 | 4 | leaf |""",
    chunks=[
        _c("class Solution:\n    def rebuild_tree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:\n        where = {v: i for i, v in enumerate(inorder)}\n        nxt = 0",
           "`where` maps each value to its inorder position, so finding a root is O(1). `nxt` points at the next unused preorder value."),
        _c("        def build(lo, hi):\n            nonlocal nxt\n            if lo > hi:\n                return None",
           "Helper promise: build the subtree whose values are `inorder[lo..hi]`. An empty range means an empty subtree."),
        _c("            val = preorder[nxt]\n            nxt += 1\n            node = TreeNode(val)",
           "The next preorder value is always the root of the range we are building, because preorder lists a node before its subtrees."),
        _c("            mid = where[val]\n            node.left = build(lo, mid - 1)\n            node.right = build(mid + 1, hi)\n            return node",
           "The root's inorder position splits the range. Build the left side first, since preorder lists the whole left subtree before the right."),
        _c("        return build(0, len(inorder) - 1)",
           "Build the whole range. For empty input the range is 0..-1, which returns None."),
    ],
)

LEARN["tr-bst-iterator"] = dict(
    restate="Make an object that hands out the BST's values in increasing order, one per `next()` call, with `has_next()` saying whether any are left. The constructor gets a level-order list; `build_tree(values)` turns it into a root.",
    brute="""In the constructor, do a full inorder walk into a list, then `next()` just reads the next index. Each call is O(1), but memory is O(n) for the whole list, more than the O(h) target.

In code:

```python
class BSTIterator:
    def __init__(self, values: List[Optional[int]]):
        self.vals = []
        self.i = 0  # position of the next value to return
        self._inorder(build_tree(values))

    def _inorder(self, node):  # left, node, right gives sorted order in a BST
        if node is None:
            return
        self._inorder(node.left)
        self.vals.append(node.val)
        self._inorder(node.right)

    def next(self) -> int:
        value = self.vals[self.i]
        self.i += 1
        return value

    def has_next(self) -> bool:
        return self.i < len(self.vals)
```""",
    insight="Recursive inorder 'pauses' on the call stack. Keep that pause yourself: a stack holding the left edge of the part not yet visited. `next()` pops the smallest, then pushes the left edge of its right child. Each node is pushed and popped once, so calls are O(1) on average and memory is O(h). Same moves as the iterative inorder in the kth-smallest problem.",
    trace="""Example 1: `[7, 3, 15, None, None, 9, 20]`.

| call | stack before (top last) | returns | stack after |
| --- | --- | --- | --- |
| constructor | - | None | [7, 3] |
| next | [7, 3] | 3 | [7] |
| next | [7] | 7 | [15, 9] |
| has_next | [15, 9] | True | [15, 9] |
| next | [15, 9] | 9 | [15] |
| has_next | [15] | True | [15] |""",
    chunks=[
        _c("class BSTIterator:\n    def __init__(self, values: List[Optional[int]]):\n        self.stack = []\n        self._push_left(build_tree(values))",
           "Build the tree from the list (the judge provides `build_tree`), then load the stack with the root's left edge. The smallest value ends up on top."),
        _c("    def _push_left(self, node):\n        while node:\n            self.stack.append(node)\n            node = node.left",
           "Push a node and keep going left until there is nothing left. This is the 'go left as far as you can' half of inorder."),
        _c("    def next(self) -> int:\n        node = self.stack.pop()\n        self._push_left(node.right)\n        return node.val",
           "The top of the stack is the next smallest. Before returning it, load the left edge of its right subtree: those are the values just bigger than it."),
        _c("    def has_next(self) -> bool:\n        return len(self.stack) > 0",
           "Anything on the stack has not been returned yet. This must not change the stack."),
    ],
)

LEARN["tr-max-path"] = dict(
    restate="A path is any chain of connected nodes (no repeats), at least one node, not necessarily through the root. Find the biggest possible sum of values on a path. Values may be negative.",
    brute="""Try every node as a starting point and explore every path from it: O(n^2) paths. With 2000 nodes that is millions of steps, and it doesn't scale.

In code:

```python
class Solution:
    def best_path_sum(self, root: Optional[TreeNode]) -> int:
        # 1. List every node and its neighbors (parent and children)
        neighbors = {root: []}
        queue = deque([root])
        while queue:
            node = queue.popleft()
            for child in (node.left, node.right):
                if child:
                    neighbors[node].append(child)
                    neighbors[child] = [node]
                    queue.append(child)

        # 2. From every node, walk every path and keep the best total
        best = -inf
        for start in neighbors:
            stack = [(start, None, start.val)]  # (node, where we came from, total so far)
            while stack:
                node, came_from, total = stack.pop()
                best = max(best, total)
                for other in neighbors[node]:
                    if other is not came_from:  # never turn back
                        stack.append((other, node, total + other.val))
        return best
```""",
    insight="Like the diameter problem: every path bends at one highest node, and the best path bending there is `node.val + best down-left + best down-right`. A branch with a negative sum only hurts, so use `max(gain, 0)`. The helper returns a **one-sided** gain (a parent can only extend one side), and a separate `best` tracks the two-sided answer: **postorder DFS**, O(n).",
    trace="""Example 2: `[-10, 9, 20, None, None, 15, 7]`.

| node | left gain | right gain | bend here | returns |
| --- | --- | --- | --- | --- |
| 9 | 0 | 0 | 9 | 9 |
| 15 | 0 | 0 | 15 | 15 |
| 7 | 0 | 0 | 7 (best stays 15) | 7 |
| 20 | 15 | 7 | 42 | 35 |
| -10 | 9 | 35 | 34 | 25 |

Best: 42.""",
    chunks=[
        _c("class Solution:\n    def best_path_sum(self, root: Optional[TreeNode]) -> int:\n        best = root.val",
           "Any single node is a valid path, so the root's value is a safe start. Starting at 0 would be wrong when all values are negative."),
        _c("        def gain(node):\n            nonlocal best\n            if node is None:\n                return 0",
           "Helper promise: the best sum of a path that starts at `node` and goes straight down. A missing child gives 0."),
        _c("            left = max(gain(node.left), 0)\n            right = max(gain(node.right), 0)",
           "Best downward sums from each child, but never below 0: a negative branch is simply not used."),
        _c("            best = max(best, node.val + left + right)",
           "The best path that bends at this node uses both sides. It might be the overall answer."),
        _c("            return node.val + max(left, right)\n\n        gain(root)\n        return best",
           "A parent can only continue one side, so report the better one. Run the walk, then return the best seen."),
    ],
)

LEARN["tr-codec"] = dict(
    restate="Write two methods: one turns a tree into a string, the other turns that string back into the same tree. Any format works if the round trip is exact.",
    brute="""A first idea: write just the preorder values. That loses the shape: `[1, 2]` and `[1, None, 2]` both give `1,2`. Writing the level-order list with None gaps works and is O(n), so the main task is choosing an unambiguous format, not speed.

In code:

```python
import json
class Solution:
    def serialize(self, root: Optional[TreeNode]) -> str:
        return json.dumps(tree_values(root))
    def deserialize(self, data):
        return build_tree(json.loads(data))
```""",
    insight="Preorder **with a marker for every missing child** describes the tree exactly. Reading it back follows the same preorder: take a token; a marker means None; otherwise make a node and build its left, then its right. A shared iterator over the tokens keeps track of the position across recursive calls.",
    trace="""Example 1: `[1, 2, 3, None, None, 4, 5]`.

1. Serialize in preorder: 1, 2, #, #, 3, 4, #, #, 5, #, # becomes `1,2,#,#,3,4,#,#,5,#,#`.
2. Deserialize: read 1 (node). Its left: read 2 (node); its left reads #, its right reads #. Back at 1, its right: read 3; left reads 4 with #, #; right reads 5 with #, #.
3. The rebuilt tree is `[1, 2, 3, None, None, 4, 5]`.""",
    chunks=[
        _c("class Solution:\n    def serialize(self, root: Optional[TreeNode]) -> str:\n        out = []",
           "Collect tokens in a list and join once at the end (faster than adding to a string in a loop)."),
        _c("        def walk(node):\n            if node is None:\n                out.append(\"#\")\n                return\n            out.append(str(node.val))\n            walk(node.left)\n            walk(node.right)\n\n        walk(root)\n        return \",\".join(out)",
           "Preorder with `#` for every empty spot. Commas separate tokens so `12` and `1,2` can't be confused."),
        _c("    def deserialize(self, data: str) -> Optional[TreeNode]:\n        tokens = iter(data.split(\",\"))",
           "Split back into tokens. `iter` makes an iterator: each `next(tokens)` hands out the following token, and every recursive call shares the same position."),
        _c("        def build():\n            tok = next(tokens)\n            if tok == \"#\":\n                return None",
           "Read one token. A marker means this spot is empty."),
        _c("            node = TreeNode(int(tok))\n            node.left = build()\n            node.right = build()\n            return node\n\n        return build()",
           "Otherwise make the node, then rebuild its left subtree and then its right subtree from the next tokens, in the same order serialize wrote them."),
    ],
)

GUIDED["tr-symmetric"] = [
    _mcq("Which two subtrees must be compared to decide if the whole tree is symmetric?",
         ["root.left with itself", "root.left with root.right", "root with root.left", "every node with its parent"], 1,
         "The left half must be the mirror image of the right half."),
    _mcq("Nodes `a` (on the left) and `b` (on the right) have equal values. Which pairs must mirror each other next?",
         ["a.left with b.left, a.right with b.right", "a.left with b.right, a.right with b.left", "a.left with a.right", "Only a.left with b.right"], 1,
         "In a mirror the outer children face each other and the inner children face each other."),
    _fill("Complete the crossed recursive call.", "return mirror(a.left, b.___) and mirror(a.___, b.left)", ["right", "right"],
          "Outer pair: a.left with b.right. Inner pair: a.right with b.left."),
]

GUIDED["tr-path-sum"] = [
    _mcq("Which kind of node can end a valid route?", ["Any node", "Only a leaf (no children)", "Only the root", "A node with one child"], 1,
         "Routes go from the root down to a leaf. A node with one child is not a leaf."),
    _mcq("At a node with value 4 and remaining target 10, what target do the children get?", ["10", "14", "6", "4"], 2,
         "Pay for this node: 10 - 4 = 6 is left for the rest of the route."),
    _fill("Complete the leaf check and the recursive step.",
          "if root.left is None and root.right is None:\n    return root.val ___ target\nrest = target ___ root.val",
          ["==", "-"], "At a leaf the remaining budget must equal its value. Otherwise subtract this node's value and pass the rest down."),
]

GUIDED["tr-diameter"] = [
    _mcq("The longest path through a node that bends there has how many edges?",
         ["height(left) + height(right) + 1", "height(left) + height(right)", "max(height(left), height(right))", "the number of nodes in the tree"], 1,
         "Going `left` edges down one side and `right` edges down the other, where height counts nodes on the downward path."),
    _mcq("Can the longest path skip the root?", ["No, every path goes through the root", "Yes, so update the best answer at every node", "Only if the tree is a BST", "Only in a full tree"], 1,
         "The bend can be at any node, so check `left + right` everywhere."),
    _fill("Complete the update and the return value of the height helper.",
          "best = max(best, left ___ right)\nreturn 1 + ___(left, right)", ["+", "max"],
          "Update the answer with the two-sided path, but return the one-sided height to the parent."),
]

GUIDED["tr-balanced"] = [
    _mcq("Is it enough to compare the heights of the root's two subtrees?", ["Yes", "No, every node must satisfy the rule", "Only for complete trees", "Only when the tree has more than 3 nodes"], 1,
         "A tree can look fine at the root while a node deeper down is lopsided."),
    _mcq("How can a height helper also report 'unbalanced' without a second pass?",
         ["Return a special value like -1", "Raise an exception every time", "Return None for balanced", "Print a message"], 0,
         "Heights are never negative, so -1 is free to mean 'unbalanced somewhere below'."),
    _fill("Complete the failure check.", "if right == -1 or ___(left - right) > ___:\n    return -1", ["abs", "1"],
          "Fail when the right side failed or the two heights differ by more than 1."),
]

GUIDED["tr-subtree"] = [
    _mcq("Which earlier problem gives you the building block here?", ["Max depth", "Identical trees", "Level order", "Path sum"], 1,
         "Checking whether the subtree at a node matches `sub` is exactly the identical-trees check."),
    _mcq("The subtree starting at the root does not match. Where can a match still be?", ["Nowhere", "In the left or right subtree", "Only in the left subtree", "Only at a leaf"], 1,
         "Any node below might be the start of a match, so search both sides."),
    _fill("Complete the outer search.", "if same(root, sub):\n    return True\nreturn self.contains_subtree(root.left, sub) ___ self.contains_subtree(root.___, sub)",
          ["or", "right"], "A match on either side is enough."),
]

GUIDED["tr-level-avg"] = [
    _mcq("The question asks for something per level. Which traversal fits best?", ["Inorder DFS", "BFS with a queue", "Postorder DFS", "Binary search"], 1,
         "BFS naturally visits the tree level by level."),
    _mcq("Why save `size = len(q)` before the inner loop?", ["It is faster to type", "Children are added to the same queue during the loop, so the size would change", "deque has no len", "To sort the level"], 1,
         "Freezing the size keeps exactly this level's nodes in the loop."),
    _fill("Complete the average for one level.", "out.append(total ___ size)", ["/"], "`/` gives a float in Python 3. `//` would round down."),
]

GUIDED["tr-bst-min-gap"] = [
    _mcq("In a sorted list, where is the smallest difference between two values?", ["First and last", "Between two neighbors", "Between the middle and the end", "Anywhere, you must check all pairs"], 1,
         "Any non-neighbor pair has a neighbor pair inside it that is at least as close."),
    _mcq("Which traversal of a BST visits values in sorted order?", ["Preorder", "Inorder", "Postorder", "Level order"], 1,
         "Left, node, right: smaller values first."),
    _fill("Complete the inorder step.", "if prev is not None:\n    best = min(best, node.val ___ prev)\nprev = ___", ["-", "node.val"],
          "Values arrive increasing, so the gap is node.val - prev. Then this value becomes prev."),
]

GUIDED["tr-level-order"] = [
    _mcq("Which data structure gives level-by-level order?", ["A stack", "A queue (deque)", "A set", "A heap"], 1,
         "First in, first out: nodes come out in the order they were discovered, level by level."),
    _mcq("How do you know where one level ends inside the queue?", ["Children have smaller values", "At the start of a round, len(q) is exactly the level size", "You can't, use DFS", "Push a marker after every node"], 1,
         "Before any children are added, the queue holds exactly one level."),
    _fill("Complete the level loop.", "for _ in range(___(q)):\n    node = q.___()", ["len", "popleft"],
          "Loop once per node in this level and take nodes from the front."),
]

GUIDED["tr-right-view"] = [
    _mcq("Why is following `.right` pointers from the root wrong?", ["It is too slow", "A level's only node might be a left child", "Right children are never visible", "It works fine"], 1,
         "In `[1, 2, 3, 4]` the node 4 is a left child but it is the only node on its level."),
    _mcq("Inside a BFS level of `size` nodes, which one is visible from the right?", ["Position 0", "Position size - 1", "The largest value", "The first leaf"], 1,
         "Nodes come out left to right, so the last one is the rightmost."),
    _fill("Record the visible node.", "for i in range(size):\n    node = q.popleft()\n    if i == size ___ 1:\n        out.append(node.___)", ["-", "val"],
          "The last index of the level is size - 1."),
]

GUIDED["tr-zigzag"] = [
    _mcq("To read a row right to left, what should change?", ["The order children are added to the queue", "Only the saved row: reverse it", "Use a stack instead of a queue for every level", "Sort the row"], 1,
         "Changing the queue order scrambles the next level. Keep BFS normal and reverse the output."),
    _mcq("How do you know which rows to reverse?", ["Rows with an even sum", "Keep a boolean flag and flip it after every row", "Rows with more than 2 nodes", "Every row"], 1,
         "A flag alternates True, False, True..."),
    _fill("Save the row and flip the flag.", "out.append(level if left_to_right else level[___])\nleft_to_right = ___ left_to_right", ["::-1", "not"],
          "`level[::-1]` is a reversed copy. `not` flips the flag."),
]

GUIDED["tr-good-nodes"] = [
    _mcq("What do you need to know about the path above a node to decide if it is unbeaten?", ["The whole path", "Only the largest value on it", "Only its parent", "The number of nodes above"], 1,
         "If the node is at least the maximum above, nothing above beats it."),
    _mcq("How should that information reach the children?", ["A global list shared by all calls", "As a parameter of the recursive call (passed down)", "Computed by BFS afterwards", "Stored on the node"], 1,
         "Passing it as a parameter gives each branch its own value, so siblings don't interfere."),
    _fill("Count and update.", "good = 1 if node.val ___ best else 0\nbest = ___(best, node.val)", [">=", "max"],
          "Ties are unbeaten (only strictly bigger beats), then the path maximum includes this node."),
]

GUIDED["tr-validate-bst"] = [
    _mcq("Is checking `left.val < node.val < right.val` at every node enough?", ["Yes", "No, a value deep in a subtree can break an ancestor's rule", "Only for balanced trees", "Only without duplicates"], 1,
         "In `[5, 1, 6, None, None, 3, 7]` every parent-child pair is fine, but 3 sits to the right of 5."),
    _mcq("Moving into a node's LEFT subtree, how does the allowed range change?", ["Its lower bound becomes node.val", "Its upper bound becomes node.val", "It resets to infinity", "It does not change"], 1,
         "Everything on the left must be smaller than this node."),
    _fill("Complete the recursive check.", "return ok(node.left, low, node.___) and ok(node.right, node.val, ___)", ["val", "high"],
          "Left: upper bound becomes node.val. Right: lower bound becomes node.val, upper bound stays."),
]

GUIDED["tr-kth-smallest"] = [
    _mcq("Which traversal gives BST values smallest first?", ["Preorder", "Inorder", "Postorder", "Level order"], 1, "Left, node, right is sorted order in a BST."),
    _mcq("Why use an explicit stack instead of recursion here?", ["Recursion is not allowed in Python", "You can stop as soon as you have counted k values", "Stacks use less time per node", "Recursion visits nodes twice"], 1,
         "A loop with your own stack can simply return in the middle."),
    _fill("Complete the inorder loop body.", "while node:\n    stack.append(node)\n    node = node.___\nnode = stack.pop()\nk -= 1\nif k == 0:\n    return node.val\nnode = node.___",
          ["left", "right"], "Slide left to the smallest, pop it, count it, then continue in its right subtree."),
]

GUIDED["tr-lca-bst"] = [
    _mcq("p and q are both smaller than the current node. Where is their lowest common ancestor?", ["The current node", "In the left subtree", "In the right subtree", "At the root"], 1,
         "Both live on the left, so a deeper shared ancestor exists there."),
    _mcq("p is smaller than the node and q is bigger. What is the answer?", ["Go left", "Go right", "The current node", "None"], 2,
         "They split here, so no deeper node holds both."),
    _fill("Complete the walk.", "if p.val < node.val and q.val < node.val:\n    node = node.___\nelif p.val > node.val and q.val > node.val:\n    node = node.___\nelse:\n    return node",
          ["left", "right"], "Follow the side that contains both."),
]

GUIDED["tr-lca-binary"] = [
    _mcq("What should the recursive function return when it reaches p itself?", ["None", "p, right away", "The root", "Keep searching below p first"], 1,
         "If q is below p, p is the answer; if not, p is what the parent needs to hear. Either way, return p."),
    _mcq("The left call returns a node and the right call returns a node. What is the answer at this node?", ["The left result", "The right result", "The current node", "None"], 2,
         "One target on each side means this node is where their paths meet."),
    _fill("Combine the two results.", "if left ___ right:\n    return root\nreturn left ___ right", ["and", "or"],
          "Both found: this node. Otherwise pass up whichever one is not None."),
]

GUIDED["tr-root-leaf-numbers"] = [
    _mcq("The digits so far spell 49 and the next digit is 5. What number is spelled now?", ["54", "495", "94", "4 + 9 + 5"], 1,
         "Appending a digit: 49 * 10 + 5 = 495."),
    _mcq("Where is a number finished and added to the total?", ["At every node", "Only at leaves", "At None children", "At the root"], 1,
         "A number is a full root-to-leaf path."),
    _fill("Build the number on the way down.", "so_far = so_far * ___ + node.val", ["10"], "Shift the digits left one place, then add the new digit."),
]

GUIDED["tr-count-complete"] = [
    _mcq("A perfect tree (every level full) of height h has how many nodes?", ["h", "2^h", "2^h - 1", "h^2"], 2, "1 + 2 + 4 + ... + 2^(h-1) = 2^h - 1."),
    _mcq("How can you tell cheaply that a complete subtree is perfect?", ["Count all its nodes", "Its leftmost and rightmost depths are equal", "Its root value is odd", "It has two children"], 1,
         "In a complete tree the last row fills from the left, so equal edge depths mean the last row is full."),
    _fill("Return the count for a perfect subtree.", "if left_h == right_h:\n    return (1 ___ left_h) - 1", ["<<"], "`1 << h` is 2 to the power h."),
]

GUIDED["tr-flatten"] = [
    _mcq("In preorder, which node comes right before a node's right subtree?", ["The node itself", "The last node of its left subtree (the rightmost one)", "Its parent", "The root"], 1,
         "Preorder is node, all of the left subtree, then the right subtree."),
    _mcq("Which must happen first?", ["node.right = node.left", "tail.right = node.right", "node.left = None", "node = node.right"], 1,
         "Save the old right subtree by attaching it to tail before overwriting node.right."),
    _fill("Complete the rewiring.", "tail.right = node.right\nnode.right = node.___\nnode.left = ___", ["left", "None"],
          "Move the left subtree to the right slot and clear the left pointer."),
]

GUIDED["tr-build-pre-in"] = [
    _mcq("Which list tells you the root right away?", ["inorder[0]", "preorder[0]", "inorder[-1]", "Neither"], 1, "Preorder visits the node before its subtrees."),
    _mcq("Once you find the root in inorder, what is to its left?", ["The right subtree", "All values of the left subtree", "Its parent", "Nothing useful"], 1,
         "Inorder is left, node, right, so the root splits the values into the two subtrees."),
    _fill("Split around the root.", "mid = where[val]\nnode.left = build(lo, mid ___ 1)\nnode.right = build(mid ___ 1, hi)", ["-", "+"],
          "Left range ends just before mid, right range starts just after."),
]

GUIDED["tr-bst-iterator"] = [
    _mcq("What should the stack hold so the top is always the next smallest value?", ["All nodes in level order", "The left edge of the part not yet visited", "Only leaves", "The right edge of the tree"], 1,
         "Sliding down left edges is how inorder finds the next smallest value."),
    _mcq("After popping node X in `next()`, what do you push?", ["Nothing", "X.right only", "The left edge starting at X.right", "X.left"], 2,
         "Values just bigger than X are in its right subtree, starting with that subtree's leftmost node."),
    _fill("Complete next().", "node = self.stack.___()\nself._push_left(node.___)\nreturn node.val", ["pop", "right"],
          "Pop the smallest, load its right subtree's left edge, return its value."),
]

GUIDED["tr-max-path"] = [
    _mcq("A downward branch sums to -7. Should a path include it?", ["Yes, always", "No, treat its gain as 0", "Only if it ends at a leaf", "Only for the root"], 1,
         "A negative branch only lowers the sum, so `max(gain, 0)` skips it."),
    _mcq("What should the helper return to its parent?", ["node.val + left + right", "node.val + max(left, right)", "max(left, right)", "The best answer so far"], 1,
         "A path can't split into a Y, so the parent can extend only one side."),
    _fill("Update the answer and return the gain.", "best = max(best, node.val + left ___ right)\nreturn node.val + ___(left, right)", ["+", "max"],
          "Two-sided for the answer, one-sided for the parent."),
]

GUIDED["tr-codec"] = [
    _mcq("Why is plain preorder (values only) not enough?", ["It is too long", "Different shapes give the same string, like [1, 2] and [1, None, 2]", "It can't hold negatives", "It is slower than BFS"], 1,
         "Without markers you can't tell a left child from a right child."),
    _mcq("How does deserialize know where it is in the token list across recursive calls?", ["A global index or a shared iterator", "It re-splits the string every time", "It counts commas", "It uses the node values"], 0,
         "An iterator from `iter(...)` keeps its place, and `next()` hands out the following token."),
    _fill("Read one token in deserialize.", "tok = ___(tokens)\nif tok == \"___\":\n    return None", ["next", "#"],
          "Take the next token; the marker means an empty spot."),
]

for _p in PROBLEMS:
    _p["learn"] = LEARN[_p["id"]]
    if not _p.get("guided"):
        _p["guided"] = GUIDED[_p["id"]]
