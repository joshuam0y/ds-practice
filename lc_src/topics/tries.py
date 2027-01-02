"""Patterns: Tries (prefix trees)."""
from lc_helpers import frame, graph, hashmap, text, word

# ---------- Visualizer traces ----------
# Trie nodes are drawn as a graph. Each node is labeled by the prefix that leads to it ("" is the root, shown as "*").


def _label(prefix):
    return prefix if prefix else "*"


INSERT_CODE = """class TrieNode:
    def __init__(self):
        self.children = {}      # letter -> TrieNode
        self.end = False        # True if a word ends here

def insert(root, word):
    node = root
    for ch in word:
        if ch not in node.children:
            node.children[ch] = TrieNode()   # new branch
        node = node.children[ch]             # step down
    node.end = True                          # mark the word's last letter"""


def trace_insert():
    words = ["car", "cat", "cart", "dog"]
    nodes, edges, ends = ["*"], [], []
    frames = [frame("The trie starts as a single empty root node (*). Every word will be a path of letters going down from it.",
                    graph(nodes, edges, "trie", directed=True, current="*"), text("", "inserting"), hashmap({}, "children of current node"),
                    line=7, vars={"word": "-", "ch": "-", "node": "*"})]
    children = {"": set()}
    for w in words:
        prefix = ""
        for ch in w:
            nxt = prefix + ch
            if nxt not in children:
                children[nxt] = set()
                children[prefix].add(ch)
                nodes.append(nxt)
                edges.append([_label(prefix), nxt])
                note = f"'{ch}' is not a child of {_label(prefix)}, so create a new node {nxt} and step into it."
                line = 10
            else:
                note = f"'{ch}' already exists under {_label(prefix)}. Reuse it: words that share a prefix share these nodes."
                line = 11
            frames.append(frame(note, graph(nodes, edges, "trie", directed=True, current=nxt, highlight=list(ends)),
                                text(f"{w}  (at '{ch}')", "inserting"),
                                hashmap({c: None for c in sorted(children[prefix])}, f"children of {_label(prefix)}", highlight=[ch]),
                                line=line, vars={"word": w, "ch": ch, "node": nxt}))
            prefix = nxt
        ends.append(prefix)
        frames.append(frame(f"Last letter of '{w}'. Set end = True on node {prefix} (highlighted), so the trie knows a whole word stops here.",
                            graph(nodes, edges, "trie", directed=True, current=prefix, highlight=list(ends)),
                            text(w, "inserting"), hashmap({c: None for c in sorted(children[prefix])}, f"children of {prefix}"),
                            line=12, vars={"word": w, "ch": "-", "node": prefix}))
    frames.append(frame("Done. 'car' and 'cat' share c and ca, and 'cart' only added one node. Highlighted nodes are word ends.",
                        graph(nodes, edges, "trie", directed=True, highlight=list(ends)), text("", "inserting"),
                        hashmap({}, "children of current node"), line=12, vars={"word": "-", "ch": "-", "node": "-"}))
    return frames


SEARCH_CODE = """def walk(root, s):
    node = root
    for ch in s:
        if ch not in node.children:
            return None          # path breaks: nothing starts with s
        node = node.children[ch]
    return node

def search(root, word):          # whole word?
    node = walk(root, word)
    return node is not None and node.end

def starts_with(root, prefix):   # any word with this prefix?
    return walk(root, prefix) is not None"""


def trace_search():
    words = ["car", "cat", "cart", "dog"]
    children, ends = {"": set()}, set()
    nodes, edges = ["*"], []
    for w in words:
        p = ""
        for ch in w:
            if p + ch not in children:
                children[p + ch] = set()
                children[p].add(ch)
                nodes.append(p + ch)
                edges.append([_label(p), p + ch])
            p += ch
        ends.add(p)
    frames = []
    for q, kind in [("ca", "search"), ("ca", "starts_with"), ("cap", "starts_with"), ("cart", "search")]:
        p, path = "", []
        frames.append(frame(f"{kind}('{q}'): start at the root and follow one letter at a time.",
                            graph(nodes, edges, "trie", directed=True, current="*", visited=[]), text(f"{kind}('{q}')", "query"),
                            line=2, vars={"query": q, "ch": "-", "node": "*"}))
        broke = False
        for ch in q:
            if ch not in children[p]:
                frames.append(frame(f"'{ch}' is not a child of {_label(p)}. The path breaks, so no word starts with '{q}'. Return False.",
                                    graph(nodes, edges, "trie", directed=True, current=_label(p), visited=path), text(f"{kind}('{q}') -> False", "query"),
                                    line=5, vars={"query": q, "ch": ch, "node": _label(p)}))
                broke = True
                break
            p += ch
            path.append(p)
            frames.append(frame(f"Follow '{ch}' down to {p}. Each step is one dict lookup, O(1).",
                                graph(nodes, edges, "trie", directed=True, current=p, visited=list(path)), text(f"{kind}('{q}')", "query"),
                                line=6, vars={"query": q, "ch": ch, "node": p}))
        if broke:
            continue
        if kind == "search":
            ok = p in ends
            why = "it is marked as a word end" if ok else "the path exists but no word ENDS here (end is False)"
            frames.append(frame(f"Reached {p}. search returns {ok} because {why}.",
                                graph(nodes, edges, "trie", directed=True, current=p, visited=list(path), highlight=[p] if ok else []),
                                text(f"{kind}('{q}') -> {ok}", "query"), line=11, vars={"query": q, "ch": "-", "node": p}))
        else:
            frames.append(frame(f"Reached {p}. starts_with only needs the path to exist, so it returns True.",
                                graph(nodes, edges, "trie", directed=True, current=p, visited=list(path)),
                                text(f"{kind}('{q}') -> True", "query"), line=14, vars={"query": q, "ch": "-", "node": p}))
    return frames


LESSON = dict(
    title="Tries",
    summary="A trie (prefix tree, pronounced 'try') stores many strings as paths of letters from one root, so strings with the same beginning share nodes. It answers 'is there a word starting with ...?' in time proportional to the prefix length.",
    signals=[
        "The problem asks about **prefixes**: starts with, autocomplete, shortest root, longest common prefix.",
        "Many lookups against the **same dictionary of words**, especially letter by letter.",
        "A search that walks letters on a board or grid and must stop early when no word can match.",
        "Wildcards like `.` matching any single letter.",
        "You need to insert words and query them repeatedly (a design problem with `insert` and `search`).",
    ],
    idea="""A **trie** is a tree where each edge is one letter. The path from the root to a node spells a **prefix**. A flag on the node says whether a whole word **ends** there.

Insert `car`, `cat`, `cart`: they all start at the root, share `c` and `ca`, then split into `car` and `cat`, and `cart` adds one node under `car`. The nodes `car`, `cat`, and `cart` are marked as word ends.

In Python a node is simply a dict of children plus a flag:

```python
class TrieNode:
    def __init__(self):
        self.children = {}   # letter -> TrieNode
        self.end = False     # does a word end here?
```

**When does a trie beat a set of strings?** A `set` answers "is this exact word present?" in O(L) (hashing a string of length L). That is just as good for exact lookups. But a set **cannot** answer "does any word start with `ca`?" without checking every word. A trie answers that in O(L) by walking the prefix. Tries also let a search **stop early**: on a board, if the letters you have so far are not a prefix of any word, you can abandon that path at once. And wildcard search (`c.t`) only branches where needed instead of testing every word.

Use a set when you only need exact membership. Use a trie when prefixes, early stopping, or letter-by-letter matching matter.""",
    template="""class TrieNode:
    def __init__(self):
        self.children = {}            # letter -> child node
        self.end = False              # True if a word ends at this node


class Trie:
    def __init__(self):
        self.root = TrieNode()        # empty root, no letter

    def insert(self, word):
        node = self.root
        for ch in word:
            if ch not in node.children:          # no branch yet
                node.children[ch] = TrieNode()   # create it
            node = node.children[ch]             # step down one letter
        node.end = True                          # mark the end of the word

    def _walk(self, s):
        node = self.root
        for ch in s:
            if ch not in node.children:          # path breaks
                return None
            node = node.children[ch]
        return node                              # node reached by s

    def search(self, word):
        node = self._walk(word)
        return node is not None and node.end     # path exists AND a word ends here

    def starts_with(self, prefix):
        return self._walk(prefix) is not None    # path exists is enough""",
    example=dict(
        title="Building a trie and asking questions",
        problem="Insert `car`, `cat`, `cart`, `dog`. Then ask: is `ca` a word? Does any word start with `ca`? With `cap`? Is `cart` a word?",
        walkthrough="""1. Insert `car`: create c, ca, car. Mark car as an end.
2. Insert `cat`: c and ca already exist, reuse them. Create cat, mark it.
3. Insert `cart`: walk c, ca, car (all exist), create cart, mark it.
4. Insert `dog`: a new branch d, do, dog from the root.
5. `search("ca")`: the path c -> ca exists, but ca is not marked as an end. **False.**
6. `starts_with("ca")`: the path exists. **True.**
7. `starts_with("cap")`: at ca there is no child p. **False**, after only 3 steps, no matter how many words are stored.
8. `search("cart")`: the path exists and cart is marked. **True.**""",
        visual=1,
    ),
    visuals=[
        dict(title="Inserting words into a trie", code=INSERT_CODE, trace=trace_insert),
        dict(title="search vs starts_with", code=SEARCH_CODE, trace=trace_search),
    ],
    complexity="""- **insert, search, starts_with: O(L)** where L is the length of the word or prefix. It does not depend on how many words are stored.
- **Space: O(total letters inserted)** in the worst case, less when words share prefixes.
- Say it like this: "Each operation walks one node per character, so it's O(L) time. The trie uses at most one node per inserted character."
- For board search, the trie is what lets you prune: a path whose letters are not a prefix of any word stops immediately.""",
    interview="""1. "I need fast prefix checks across many words, so I'll store them in a trie: a tree where each edge is a letter and nodes mark where words end."
2. Write the TrieNode class first (dict of children and an end flag). It is short and shows structure.
3. "Insert and lookup are O(L) per word." Mention that a hash set would handle exact matches but not prefixes.
4. For backtracking on a grid, say: "I walk the trie alongside the DFS, so I stop as soon as the current letters aren't a prefix of any word.\"""",
    mistakes=[
        "Forgetting the `end` flag, so `search('ca')` returns True just because `car` was inserted.",
        "Creating a new node even when the child already exists, which wipes out words inserted earlier.",
        "Returning True from `search` when the path exists, instead of checking `node.end`.",
        "In wildcard search, returning after checking only the first matching child instead of trying all of them.",
        "In board word search, adding the same word twice to the answer. Clear the word (or the end flag) after finding it.",
    ],
    quiz=[
        dict(q="You inserted only `apple`. What does `search('app')` return?",
             options=["True, because the letters are there", "False, because no word ends at the 'app' node", "It raises an error", "True only if starts_with is also True"],
             answer=1, explain="The path a-p-p exists, but its end flag is False. `starts_with('app')` would be True."),
        dict(q="What is the time to check whether any stored word starts with a prefix of length L?",
             options=["O(1)", "O(L)", "O(number of words)", "O(L * number of words)"], answer=1,
             explain="Walk one node per letter. The number of stored words does not matter."),
        dict(q="When is a plain `set` of words just as good as a trie?",
             options=["When you need autocomplete", "When you only check whether exact words are present", "When words share long prefixes", "When you search a letter grid"],
             answer=1, explain="A set handles exact membership in O(L). Tries pay off for prefix questions and early stopping."),
        dict(q="In wildcard search, the query letter is `.`. What do you do at the current node?",
             options=["Skip the dot", "Try every child and return True if any of them leads to a match", "Go to the first child only", "Return False"],
             answer=1, explain="The dot can be any letter, so each child is a possible match. This branching is DFS."),
    ],
    order=["trie-basic", "trie-common-prefix", "trie-wildcard", "trie-board"],
)


# ---------- Problems ----------

def _gen_basic(r):
    ops, args = ["PrefixTree"], [[]]
    for _ in range(r.randint(3, 25)):
        op = r.choice(["insert", "insert", "search", "starts_with"])
        ops.append(op)
        args.append([word(r, r.randint(1, 4), "abc")])
    return [ops, args]


def _gen_wild(r):
    ops, args = ["WildcardDictionary"], [[]]
    for _ in range(r.randint(3, 25)):
        if r.random() < 0.45:
            ops.append("add_word")
            args.append([word(r, r.randint(1, 4), "abc")])
        else:
            ops.append("search")
            args.append([word(r, r.randint(1, 4), "abc..")])
    return [ops, args]


def _gen_prefix(r):
    base = word(r, r.randint(0, 5), "ab")
    return [[base + word(r, r.randint(0, 4), "ab") for _ in range(r.randint(1, 6))]]


def _gen_board(r):
    rows, cols = r.randint(1, 4), r.randint(1, 4)
    board = [[r.choice("abc") for _ in range(cols)] for _ in range(rows)]
    words = sorted({word(r, r.randint(1, 5), "abc") for _ in range(r.randint(1, 10))})
    return [board, words]


PROBLEMS = [
    dict(
        id="trie-basic",
        title="Build an Autocomplete Index",
        difficulty="Medium",
        tags=["Trie", "Design", "String"],
        statement="""A search box needs a word index that supports three operations. Implement the class `PrefixTree`:

- `PrefixTree()` creates an empty index.
- `insert(word)` adds `word`.
- `search(word)` returns `True` if `word` was inserted before (the whole word), else `False`.
- `starts_with(prefix)` returns `True` if some inserted word begins with `prefix`, else `False`.

Each test is two lists: the operations (the first is the constructor) and their arguments. The output is what each returns (`None` for the constructor and for `insert`).""",
        design="PrefixTree",
        starter="""class PrefixTree:
    def __init__(self):


    def insert(self, word: str) -> None:


    def search(self, word: str) -> bool:


    def starts_with(self, prefix: str) -> bool:

""",
        examples=[
            dict(args=[["PrefixTree", "insert", "search", "search", "starts_with", "insert", "search"],
                       [[], ["cart"], ["cart"], ["car"], ["car"], ["car"], ["car"]]],
                 explain="'car' is a prefix of 'cart' but not a word until it is inserted."),
            dict(args=[["PrefixTree", "starts_with", "insert", "starts_with", "starts_with"], [[], ["a"], ["dog"], ["d"], ["dot"]]],
                 explain="Nothing starts with 'a' in an empty index. After inserting 'dog', 'd' is a prefix but 'dot' is not."),
        ],
        constraints=["1 <= len(word), len(prefix) <= 50", "Lowercase English letters only.", "At most 3000 calls in total."],
        hints=[
            "A set of words handles `search`, but `starts_with` would have to scan every word. Store the letters so shared prefixes share storage.",
            "Each node is a dict from letter to child node, plus a flag saying whether a word ends there.",
            "`search` and `starts_with` both walk the letters from the root. They differ only in the last check: `search` also needs the end flag.",
        ],
        solution="""class TrieNode:
    def __init__(self):
        self.children = {}
        self.end = False


class PrefixTree:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()
            node = node.children[ch]
        node.end = True

    def _walk(self, s):
        node = self.root
        for ch in s:
            if ch not in node.children:
                return None
            node = node.children[ch]
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.end

    def starts_with(self, prefix: str) -> bool:
        return self._walk(prefix) is not None
""",
        walkthrough=[
            ["class TrieNode: children = {}; end = False", "One node: a dict of letter -> child, and a flag for 'a word ends here'. Defining it as its own class keeps the code readable."],
            ["self.root = TrieNode()", "The root stands for the empty prefix. It holds no letter itself."],
            ["for ch in word: if ch not in node.children: node.children[ch] = TrieNode()", "Create a branch only when it is missing, so earlier words that share this prefix stay intact."],
            ["node = node.children[ch]", "Step down one letter."],
            ["node.end = True", "After the last letter, mark that a complete word stops here."],
            ["def _walk(self, s): ... return None", "Shared helper: follow the letters of s and return the node reached, or None as soon as a letter is missing."],
            ["return node is not None and node.end", "search: the path must exist AND end at a word."],
            ["return self._walk(prefix) is not None", "starts_with: the path existing is enough."],
        ],
        approach="A trie of dict-based nodes with an end flag. All three operations walk one node per character.",
        complexity=["O(L) per call", "O(total inserted letters)"],
        tests=[
            dict(args=[["PrefixTree", "search", "starts_with"], [[], ["a"], ["a"]]], note="queries on an empty trie"),
            dict(args=[["PrefixTree", "insert", "search", "starts_with"], [[], ["a"], ["a"], ["a"]]], note="single letter word"),
            dict(args=[["PrefixTree", "insert", "insert", "search"], [[], ["ab"], ["ab"], ["ab"]]], note="inserting the same word twice"),
            dict(args=[["PrefixTree", "insert", "search", "starts_with"], [[], ["apple"], ["apples"], ["apples"]]], note="query longer than any word"),
            dict(args=[["PrefixTree", "insert", "insert", "search", "search"], [[], ["car"], ["cart"], ["car"], ["cart"]]], note="a word that is a prefix of another"),
            dict(args=[["PrefixTree", "insert", "insert", "search"], [[], ["cart"], ["car"], ["cart"]]], note="inserting a shorter word must not erase the longer one"),
            dict(args=[["PrefixTree", "insert", "starts_with", "starts_with"], [[], ["zebra"], ["zebra"], ["zeb"]]], note="prefix equal to the whole word"),
            dict(args=[["PrefixTree", "insert", "insert", "search", "starts_with"], [[], ["ab"], ["ba"], ["b"], ["b"]]], note="two branches from the root"),
        ],
        gen=_gen_basic,
        brute="""class PrefixTree:
    def __init__(self):
        self.words = set()
    def insert(self, word):
        self.words.add(word)
    def search(self, word):
        return word in self.words
    def starts_with(self, prefix):
        return any(w.startswith(prefix) for w in self.words)
""",
        guided=[
            dict(kind="mcq", q="You store words in a Python `set`. Which operation becomes slow?",
                 options=["insert", "search for an exact word", "starts_with", "None of them"], answer=2,
                 explain="A set hashes whole strings, so exact lookups are fast. To find any word with a given prefix, you would have to check every word."),
            dict(kind="mcq", q="You inserted `cart`. Why does `search('car')` need to return False?",
                 options=["Because 'car' is shorter", "Because no word ENDS at the 'car' node, so we need an end flag", "Because tries can't store prefixes", "It should return True"],
                 answer=1, explain="The letters c-a-r are on the path to 'cart', but 'car' was never inserted. The end flag tells the two situations apart."),
            dict(kind="fill", q="Complete insert.",
                 code="node = self.root\nfor ch in word:\n    if ch not in node.___:\n        node.children[ch] = TrieNode()\n    node = node.children[___]\nnode.___ = True",
                 blanks=["children", "ch", "end"], explain="Create a child only if it is missing, step into it, and mark the last node as a word end."),
        ],
        mistake_hints={"wrong": "Does `search` check the end flag? Does `insert` reuse existing children instead of replacing them?",
                       "AttributeError": "Make sure every node is a TrieNode with both `children` and `end` set in `__init__`."},
    ),
    dict(
        id="trie-common-prefix",
        title="Shared Start of Every Code",
        difficulty="Easy",
        tags=["Trie", "String"],
        statement="""A warehouse labels products with codes. Given a list of codes `words`, return the longest string that every code starts with. If they share nothing, return the empty string `""`.""",
        fn="shared_prefix",
        params=[("words", "List[str]")],
        ret="str",
        examples=[
            dict(args=[["shelf", "shell", "shed"]], explain="All three start with 'she'. The fourth letters are l, l, d, which differ."),
            dict(args=[["box", "crate"]], explain="The first letters already differ."),
            dict(args=[["pallet", "pal"]], explain="'pal' is a whole code, so the prefix cannot be longer than it."),
        ],
        constraints=["1 <= len(words) <= 200", "0 <= len(words[i]) <= 200", "Lowercase English letters only."],
        hints=[
            "Put every word into a trie. What does the shared prefix look like in the trie?",
            "From the root, the shared prefix is a single path with no branching.",
            "Walk down while the current node has exactly one child and no word ends there. The letters you pass form the answer.",
        ],
        solution="""class Solution:
    def shared_prefix(self, words: List[str]) -> str:
        root = {}
        END = "$"
        for w in words:
            node = root
            for ch in w:
                node = node.setdefault(ch, {})
            node[END] = True

        out = []
        node = root
        while len(node) == 1 and END not in node:
            ch = next(iter(node))
            out.append(ch)
            node = node[ch]
        return "".join(out)
""",
        walkthrough=[
            ["root = {}; END = '$'", "A compact trie: each node is a plain dict of letter -> child dict. The special key '$' marks a word end (it can't clash with a lowercase letter)."],
            ["node = node.setdefault(ch, {})", "`setdefault` returns the child for ch, creating an empty dict first if it is missing. Same as the if/create/step lines of the template."],
            ["node[END] = True", "Mark the end of this word."],
            ["while len(node) == 1 and END not in node:", "Keep going only while every word continues with the same single letter. Two keys means the words split, and END means some word stopped here."],
            ["ch = next(iter(node))", "The one key in the dict: the shared next letter."],
            ["out.append(ch); node = node[ch]", "Add it to the answer and step down."],
            ["return ''.join(out)", "Join the collected letters into a string."],
        ],
        approach="Insert all words into a trie, then walk from the root while there is exactly one child and no word ends. (A direct column-by-column comparison works too; the trie version shows how the shared prefix is literally the unbranched top of the trie.)",
        complexity=["O(total letters)", "O(total letters)"],
        tests=[
            dict(args=[["solo"]], note="one word: the whole word"),
            dict(args=[[""]], note="single empty word"),
            dict(args=[["abc", ""]], note="an empty word ends the prefix immediately"),
            dict(args=[["same", "same", "same"]], note="all words identical"),
            dict(args=[["a", "b"]], note="first letters differ"),
            dict(args=[["ab", "a"]], note="shorter word is the prefix"),
            dict(args=[["prefix", "prefixes", "prefixed"]], note="one word is the prefix of the others"),
            dict(args=[["aaa", "aa", "aaaa"]], note="repeated letters"),
        ],
        gen=_gen_prefix,
        brute="""class Solution:
    def shared_prefix(self, words):
        out = ""
        for i in range(min(len(w) for w in words)):
            if len({w[i] for w in words}) != 1:
                break
            out += words[0][i]
        return out
""",
        guided=[
            dict(kind="mcq", q="After inserting all the words into a trie, where is their shared prefix?",
                 options=["At the deepest leaf", "On the path from the root down to the first node that branches or ends a word", "At the node with the most children", "Nowhere, tries can't show it"],
                 answer=1, explain="While all words agree, the trie has exactly one path. The first branch (or word end) is where they stop agreeing."),
            dict(kind="mcq", q="Words are `['pal', 'pallet']`. The walk reaches the node for 'pal', which has one child 'l'. Should it continue?",
                 options=["Yes, there is only one child", "No, a word ends at 'pal'", "Yes, if 'pallet' is longer", "No, because 'l' repeats"], answer=1,
                 explain="'pal' itself is a word, so no prefix can be longer than 'pal'. That is why the loop also checks the end marker."),
            dict(kind="fill", q="Complete the walk condition.",
                 code="while len(node) == ___ and END not in ___:",
                 blanks=["1", "node"], explain="Continue only on a single, unbranched path where no word has ended."),
        ],
        mistake_hints={"wrong": "Stop when a word ends (the end marker), not only when the path branches. Check the empty-string case too.",
                       "IndexError": "If you compared letters by position, stop at the length of the shortest word."},
    ),
    dict(
        id="trie-wildcard",
        title="Crossword Helper With Blanks",
        difficulty="Medium",
        tags=["Trie", "Design", "DFS"],
        statement="""A crossword helper stores words and answers questions with blank squares. Implement `WildcardDictionary`:

- `WildcardDictionary()` creates an empty dictionary.
- `add_word(word)` stores `word`.
- `search(pattern)` returns `True` if some stored word has the same length as `pattern` and matches it letter by letter, where `.` in the pattern matches any single letter. Otherwise `False`.

Each test is two lists: operations (the first is the constructor) and their arguments. The output is each call's return value (`None` for the constructor and `add_word`).""",
        design="WildcardDictionary",
        starter="""class WildcardDictionary:
    def __init__(self):


    def add_word(self, word: str) -> None:


    def search(self, pattern: str) -> bool:

""",
        examples=[
            dict(args=[["WildcardDictionary", "add_word", "add_word", "search", "search", "search", "search"],
                       [[], ["bad"], ["mad"], ["pad"], [".ad"], ["b.."], ["b."]]],
                 explain="'pad' was never added. '.ad' matches bad and mad. 'b..' matches bad. 'b.' has the wrong length."),
            dict(args=[["WildcardDictionary", "search", "add_word", "search"], [[], ["."], ["a"], ["."]]],
                 explain="Nothing matches in an empty dictionary. After adding 'a', a single dot matches it."),
        ],
        constraints=["1 <= len(word), len(pattern) <= 25", "Words use lowercase letters. Patterns use lowercase letters and '.'.",
                     "At most 2 dots per pattern.", "At most 10^4 calls."],
        hints=[
            "Without dots, this is exactly the search of a basic trie.",
            "A dot could be any letter. At that point, which children could lead to a match?",
            "Write a recursive `dfs(node, i)`: for a letter, follow that one child; for a dot, try every child and return True if any works. At the end of the pattern, check the end flag.",
        ],
        solution="""class TrieNode:
    def __init__(self):
        self.children = {}
        self.end = False


class WildcardDictionary:
    def __init__(self):
        self.root = TrieNode()

    def add_word(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.end = True

    def search(self, pattern: str) -> bool:
        def dfs(node, i):
            if i == len(pattern):
                return node.end
            ch = pattern[i]
            if ch == ".":
                return any(dfs(child, i + 1) for child in node.children.values())
            child = node.children.get(ch)
            return child is not None and dfs(child, i + 1)

        return dfs(self.root, 0)
""",
        walkthrough=[
            ["node = node.children.setdefault(ch, TrieNode())", "Insert like the basic trie: reuse the child if it exists, otherwise create it, then step down."],
            ["def dfs(node, i):", "Promise: True if the rest of the pattern, from position i, can be matched starting at this node."],
            ["if i == len(pattern): return node.end", "All characters matched. It counts only if a word ends exactly here (same length)."],
            ["if ch == '.': return any(dfs(child, i + 1) for child in node.children.values())", "A dot matches any letter, so try every child. `any` stops at the first True."],
            ["child = node.children.get(ch)", "A normal letter: `.get` returns None instead of raising if the child is missing."],
            ["return child is not None and dfs(child, i + 1)", "Follow that single child, if it exists."],
        ],
        approach="Trie for storage. Search is DFS through the trie that branches into all children only at dots.",
        complexity=["O(L) per add, O(26^d * L) per search with d dots", "O(total letters)"],
        tests=[
            dict(args=[["WildcardDictionary", "search"], [[], ["a"]]], note="empty dictionary"),
            dict(args=[["WildcardDictionary", "add_word", "search", "search"], [[], ["a"], ["a"], ["."]]], note="one letter word"),
            dict(args=[["WildcardDictionary", "add_word", "search", "search"], [[], ["ab"], [".."], ["..."]]], note="dots with the wrong length"),
            dict(args=[["WildcardDictionary", "add_word", "search"], [[], ["abc"], ["ab"]]], note="prefix of a word is not a match"),
            dict(args=[["WildcardDictionary", "add_word", "add_word", "search", "search"], [[], ["at"], ["and"], ["a.d"], [".t"]]], note="dot in the middle and at the start"),
            dict(args=[["WildcardDictionary", "add_word", "add_word", "search"], [[], ["xa"], ["yb"], [".b"]]], note="first branch fails, a later branch matches"),
            dict(args=[["WildcardDictionary", "add_word", "search", "search"], [[], ["word"], ["wor."], ["w..."]]], note="dot at the end"),
            dict(args=[["WildcardDictionary", "add_word", "add_word", "search"], [[], ["aa"], ["aa"], ["a."]]], note="duplicate words"),
        ],
        gen=_gen_wild,
        brute="""import re
class WildcardDictionary:
    def __init__(self):
        self.words = []
    def add_word(self, word):
        self.words.append(word)
    def search(self, pattern):
        return any(re.fullmatch(pattern, w) for w in self.words)
""",
        guided=[
            dict(kind="mcq", q="The pattern is `.ad` and the root has children `b`, `m`, `p`. Which children should you explore?",
                 options=["Only `b`, the first", "All of them, since a dot matches any letter", "None, dots are skipped", "Only children that end a word"],
                 answer=1, explain="Any of them might continue into 'ad'. Try each one; if any returns True, the answer is True."),
            dict(kind="mcq", q="You matched all characters of the pattern and reached a node. What decides the answer?",
                 options=["Always True", "Whether the node has children", "The node's end flag", "Whether the pattern had a dot"], answer=2,
                 explain="The stored word must have exactly this length, so a word must end at this node."),
            dict(kind="fill", q="Complete the dot case.",
                 code="if ch == '.':\n    return ___(dfs(child, i + 1) for child in node.children.___())",
                 blanks=["any", "values"], explain="`any` returns True as soon as one child leads to a match. `.values()` gives the child nodes."),
        ],
        mistake_hints={"wrong": "For a dot, return True if ANY child matches, not just the first. And at the end of the pattern return the end flag, not True.",
                       "TLE": "Scanning every stored word for each search is too slow. Store words in a trie and only branch at dots."},
    ),
    dict(
        id="trie-board",
        title="Hunt Words on a Letter Grid",
        difficulty="Hard",
        tags=["Trie", "Backtracking", "Matrix"],
        statement="""A word game shows a grid of letters `board` and a list of distinct `words`. A word can be traced on the board by starting at any cell and moving to a neighboring cell up, down, left, or right for each next letter. A single cell cannot be used twice in the same word.

Return every word from `words` that can be traced on the board. Order does not matter.""",
        fn="find_words",
        params=[("board", "List[List[str]]"), ("words", "List[str]")],
        ret="List[str]",
        compare="unordered",
        examples=[
            dict(args=[[["c", "a", "t"], ["x", "r", "s"], ["e", "a", "t"]], ["cat", "car", "cart", "rat", "tsar", "eat"]],
                 explain="cat runs across the top row. car is c, a, then down to r. rat is r, down to a, right to t. eat is the bottom row. cart fails because no t touches that r, and tsar fails because the only a cells are not next to s (diagonals do not count)."),
            dict(args=[[["a", "b"], ["c", "d"]], ["abdc", "abcd", "aa"]],
                 explain="abdc goes around the square. abcd would need b next to c, but they are diagonal. aa would reuse the only a."),
        ],
        constraints=["1 <= rows, cols <= 12", "1 <= len(words) <= 3000", "1 <= len(words[i]) <= 10", "Lowercase letters only. All words are distinct."],
        hints=[
            "Searching the board once per word repeats a lot of work. Can you search for all words at the same time?",
            "Put all words in a trie. Do a DFS from every cell, walking down the trie as you add letters.",
            "If the current letter is not a child of the current trie node, stop that path right away: no word continues this way.",
            "Mark a cell as used while exploring from it and restore it afterward (backtracking). Store the full word at its end node so you can add it to the answer, then clear it so it is not added twice.",
        ],
        solution="""class Solution:
    def find_words(self, board: List[List[str]], words: List[str]) -> List[str]:
        root = {}
        for w in words:
            node = root
            for ch in w:
                node = node.setdefault(ch, {})
            node["$"] = w

        rows, cols = len(board), len(board[0])
        found = []

        def dfs(r, c, parent):
            ch = board[r][c]
            node = parent[ch]
            if "$" in node:
                found.append(node.pop("$"))
            board[r][c] = "#"
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] in node:
                    dfs(nr, nc, node)
            board[r][c] = ch
            if not node:
                parent.pop(ch)

        for r in range(rows):
            for c in range(cols):
                if board[r][c] in root:
                    dfs(r, c, root)
        return found
""",
        walkthrough=[
            ["node = node.setdefault(ch, {}); node['$'] = w", "Build a dict trie. Instead of a True flag, store the whole word at its end, so we know which word we found without rebuilding it."],
            ["def dfs(r, c, parent):", "We are entering cell (r, c), and we already know its letter is a child of `parent` in the trie."],
            ["node = parent[ch]", "Step down the trie by this cell's letter."],
            ["if '$' in node: found.append(node.pop('$'))", "A word ends here. Record it and remove the marker so the same word is not recorded twice from another path."],
            ["board[r][c] = '#'", "Mark the cell as used on the current path. '#' is never a trie key, so neighbors won't step back into it."],
            ["if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] in node:", "Stay on the board, and only move to a neighbor whose letter continues some word. This is the trie pruning."],
            ["board[r][c] = ch", "Backtrack: restore the letter so other paths can use this cell."],
            ["if not node: parent.pop(ch)", "Optional speedup: if this trie branch has no words left, delete it so later searches skip it."],
            ["for r ...: for c ...: if board[r][c] in root: dfs(r, c, root)", "Start a search from every cell whose letter begins some word."],
        ],
        approach="Insert all words into a trie, then backtrack from every cell, moving down the trie with each letter. Paths whose letters are not a trie prefix stop immediately, and found words are removed so each is reported once.",
        complexity=["O(cells * 3^L)", "O(total letters in words)"],
        tests=[
            dict(args=[[["a"]], ["a"]], note="1x1 board, word found"),
            dict(args=[[["a"]], ["b"]], note="1x1 board, word missing"),
            dict(args=[[["a"]], ["aa"]], note="a cell cannot be reused"),
            dict(args=[[["a", "a"]], ["aa", "aaa"]], note="duplicate letters on the board"),
            dict(args=[[["a", "b", "c"]], ["abc", "cba", "ac"]], note="single row, both directions, no skipping cells"),
            dict(args=[[["a"], ["b"], ["c"]], ["abc", "bc", "cb"]], note="single column"),
            dict(args=[[["o", "a", "b"], ["e", "t", "a"], ["i", "h", "k"]], ["oath", "eat", "bat", "tab", "hit"]], note="mixed hits and misses"),
            dict(args=[[["a", "b"], ["c", "d"]], ["ab", "abd", "abdc", "abdca"]], note="words that are prefixes of each other"),
        ],
        gen=_gen_board,
        brute="""class Solution:
    def find_words(self, board, words):
        R, C = len(board), len(board[0])
        def can(w):
            def go(r, c, i, used):
                if board[r][c] != w[i]:
                    return False
                if i == len(w) - 1:
                    return True
                used.add((r, c))
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in used and go(nr, nc, i + 1, used):
                        used.discard((r, c))
                        return True
                used.discard((r, c))
                return False
            return any(go(r, c, 0, set()) for r in range(R) for c in range(C))
        return [w for w in words if can(w)]
""",
        mistake_hints={"wrong": "Restore each cell after exploring from it, and make sure a word found twice is only added once.",
                       "TLE": "Searching the board separately for every word is slow. Use one trie and stop as soon as the letters aren't a prefix of any word.",
                       "IndexError": "Check the bounds `0 <= nr < rows and 0 <= nc < cols` before reading `board[nr][nc]`."},
    ),
]


# ---------- Second pass: "Learn this problem" walkthroughs and guided steps ----------

def _c(code, explain):
    return dict(code=code, explain=explain)


LEARN = {}

LEARN["trie-basic"] = dict(
    restate="Build a little word index with three actions: add a word, ask whether an exact word was added, and ask whether any added word starts with some letters. Example: after adding 'cart', 'car' is a prefix but not a word.",
    brute="""Keep a Python `set` of words. `insert` and `search` are O(L) (hashing a word of length L). But `starts_with` has to check every stored word: `any(w.startswith(p) for w in words)`, which is O(number of words * L). With 3000 words and 3000 calls, that is millions of character checks for prefix queries alone.

In code:

```python
class PrefixTree:
    def __init__(self):
        self.words = set()

    def insert(self, word: str) -> None:
        self.words.add(word)

    def search(self, word: str) -> bool:
        return word in self.words

    def starts_with(self, prefix: str) -> bool:
        for w in self.words:  # checks every stored word
            if w.startswith(prefix):
                return True
        return False
```""",
    insight="The word **prefix** in the statement is the signal. Store letters as paths from a root so words with the same start share nodes (the lesson's **trie template**). Then every operation walks one node per letter: O(L), no matter how many words are stored. `search` and `starts_with` share the same walk and differ only in checking the `end` flag.",
    trace="""Example 1: insert 'cart', search 'cart', search 'car', starts_with 'car', insert 'car', search 'car'.

| call | walk | node reached | end flag | returns |
| --- | --- | --- | --- | --- |
| insert('cart') | creates c, a, r, t | t | set True | None |
| search('cart') | c, a, r, t | t | True | True |
| search('car') | c, a, r | r | False | False |
| starts_with('car') | c, a, r | r | - | True |
| insert('car') | reuses c, a, r | r | set True | None |
| search('car') | c, a, r | r | True | True |""",
    chunks=[
        _c("class TrieNode:\n    def __init__(self):\n        self.children = {}\n        self.end = False",
           "One trie node: `children` maps a letter to the next node, and `end` says whether a whole word stops here. A dict means any letter can branch off, and lookups are O(1)."),
        _c("class PrefixTree:\n    def __init__(self):\n        self.root = TrieNode()",
           "The root stands for the empty prefix. It holds no letter itself."),
        _c("    def insert(self, word: str) -> None:\n        node = self.root\n        for ch in word:\n            if ch not in node.children:\n                node.children[ch] = TrieNode()\n            node = node.children[ch]\n        node.end = True",
           "Walk the letters from the root. Create a child only if it is missing (so earlier words survive), step into it, and after the last letter mark `end = True`."),
        _c("    def _walk(self, s):\n        node = self.root\n        for ch in s:\n            if ch not in node.children:\n                return None\n            node = node.children[ch]\n        return node",
           "A shared helper for both queries: follow the letters and return the node reached, or None as soon as a letter is missing. Writing it once avoids duplicated code."),
        _c("    def search(self, word: str) -> bool:\n        node = self._walk(word)\n        return node is not None and node.end",
           "A whole word needs the path to exist AND a word to end exactly there."),
        _c("    def starts_with(self, prefix: str) -> bool:\n        return self._walk(prefix) is not None",
           "For a prefix, the path existing is enough."),
    ],
)

LEARN["trie-common-prefix"] = dict(
    restate="Given some words, find the longest beginning that all of them share. If even the first letters differ, return an empty string.",
    brute="""Compare column by column: check letter 0 of every word, then letter 1, and so on until a mismatch or the shortest word ends. That is O(total letters), which is already optimal. The trie version has the same cost; it is here to show what a trie **looks like**: the shared prefix is the unbranched top of the trie.

In code:

```python
class Solution:
    def shared_prefix(self, words: List[str]) -> str:
        shortest = min(len(w) for w in words)
        out = ""
        for i in range(shortest):
            letter = words[0][i]
            for w in words:
                if w[i] != letter:  # first mismatch ends the shared prefix
                    return out
            out += letter
        return out
```""",
    insight="Insert every word into a trie. While all words agree, there is exactly one path from the root. The first node with two or more children (the words split) or with a word ending (a word stopped) is where the shared prefix ends.",
    trace="""Example 1: `['shelf', 'shell', 'shed']`.

| node | children | word ends here? | continue? | prefix so far |
| --- | --- | --- | --- | --- |
| root | s | no | yes | s |
| s | h | no | yes | sh |
| sh | e | no | yes | she |
| she | l, d | no | no, two children | she |

Answer: 'she'.""",
    chunks=[
        _c("class Solution:\n    def shared_prefix(self, words: List[str]) -> str:\n        root = {}\n        END = \"$\"",
           "A compact trie: every node is a plain dict from letter to child dict. The key '$' marks a word end; it can't clash with a lowercase letter."),
        _c("        for w in words:\n            node = root\n            for ch in w:\n                node = node.setdefault(ch, {})\n            node[END] = True",
           "Insert each word. `setdefault(ch, {})` returns the existing child or creates an empty one first, which is the template's 'create if missing, then step' in one line."),
        _c("        out = []\n        node = root\n        while len(node) == 1 and END not in node:",
           "Walk from the root while there is exactly one way to continue and no word has ended. Two keys means the words disagree on the next letter."),
        _c("            ch = next(iter(node))\n            out.append(ch)\n            node = node[ch]",
           "`next(iter(node))` gets the only key in the dict: the shared next letter. Record it and step down."),
        _c("        return \"\".join(out)",
           "Glue the letters into a string. If the loop never ran, this is ''."),
    ],
)

LEARN["trie-wildcard"] = dict(
    restate="Store words, then answer pattern questions where '.' can be any single letter. The pattern must match a stored word of exactly the same length.",
    brute="""Keep a list of words, and for each search compare the pattern against every word of the same length, letter by letter. That is O(number of words * L) per search. With 10^4 calls and many stored words, this can reach 10^8 steps.

In code:

```python
class WildcardDictionary:
    def __init__(self):
        self.words = []

    def add_word(self, word: str) -> None:
        self.words.append(word)

    def search(self, pattern: str) -> bool:
        for w in self.words:  # compare against every word
            if len(w) != len(pattern):
                continue
            matches = True
            for a, b in zip(pattern, w):
                if a != "." and a != b:  # "." matches any letter
                    matches = False
                    break
            if matches:
                return True
        return False
```""",
    insight="Store words in a **trie** (lesson template). A normal letter follows one child. A dot means 'any letter', so try **every** child: that is a small DFS that branches only at dots. With at most 2 dots, the branching stays small.",
    trace="""Example 1: added 'bad' and 'mad'. Search '.ad'.

1. At the root, the pattern letter is '.', so try every child: b and m.
2. Child b: next letter 'a' exists, then 'd' exists. End of pattern: is 'bad' marked as an end? Yes. Return True.
3. `any` stops; m is never explored.

Search 'b.': b, then '.' tries child a. End of pattern at 'ba', which is not a word end. False.""",
    chunks=[
        _c("class TrieNode:\n    def __init__(self):\n        self.children = {}\n        self.end = False\n\n\nclass WildcardDictionary:\n    def __init__(self):\n        self.root = TrieNode()",
           "The same node class as the basic trie, and an empty root."),
        _c("    def add_word(self, word: str) -> None:\n        node = self.root\n        for ch in word:\n            node = node.children.setdefault(ch, TrieNode())\n        node.end = True",
           "Ordinary trie insert. `setdefault` reuses the child if it exists, otherwise stores a new TrieNode and returns it."),
        _c("    def search(self, pattern: str) -> bool:\n        def dfs(node, i):\n            if i == len(pattern):\n                return node.end",
           "`dfs(node, i)` asks: can `pattern[i:]` be matched starting at this node? When every character is matched, it counts only if a word ends here (same length)."),
        _c("            ch = pattern[i]\n            if ch == \".\":\n                return any(dfs(child, i + 1) for child in node.children.values())",
           "A dot can be any letter, so try every child. `any` returns True at the first success and False if there are no children."),
        _c("            child = node.children.get(ch)\n            return child is not None and dfs(child, i + 1)\n\n        return dfs(self.root, 0)",
           "A normal letter has only one possible child. `.get` returns None if it is missing, in which case there is no match. Start the search at the root with position 0."),
    ],
)

LEARN["trie-board"] = dict(
    restate="A grid of letters and a list of words. A word is found if you can spell it by moving up, down, left, or right between cells, never reusing a cell within one word. Return every word you can find.",
    brute="""For each word separately, start a backtracking search from every cell. Each search can branch 3 ways per letter, so one word costs O(cells * 3^L), and you repeat it for every word: with 3000 words, the same board paths get explored thousands of times.

In code:

```python
class Solution:
    def find_words(self, board: List[List[str]], words: List[str]) -> List[str]:
        rows, cols = len(board), len(board[0])

        def search(r, c, word, i, used):  # can word[i:] be traced starting at (r, c)?
            if r < 0 or r >= rows or c < 0 or c >= cols:
                return False
            if (r, c) in used or board[r][c] != word[i]:
                return False
            if i == len(word) - 1:
                return True
            used.add((r, c))
            found = (search(r + 1, c, word, i + 1, used) or search(r - 1, c, word, i + 1, used) or
                     search(r, c + 1, word, i + 1, used) or search(r, c - 1, word, i + 1, used))
            used.remove((r, c))  # undo, so other paths can use this cell
            return found

        def on_board(word):
            for r in range(rows):
                for c in range(cols):
                    if search(r, c, word, 0, set()):
                        return True
            return False

        return [word for word in words if on_board(word)]  # a fresh search for every word
```""",
    insight="Search for **all words at once**. Put them in a **trie**, then backtrack from each cell while walking down the trie with each letter. If the current letters are not a prefix of any word (no trie child), stop immediately. The statement's 'list of words' plus 'trace on a grid' is the classic trie-plus-backtracking signal.",
    trace="""Example 2: board `[['a','b'],['c','d']]`, words `['abdc', 'abcd', 'aa']`.

1. Trie: a -> b -> d -> c (word abdc), a -> b -> c -> d (word abcd), a -> a (word aa).
2. Start at a (0,0). Mark it used. Neighbors: b (0,1) is a trie child, c (1,0) is not a child of 'a'.
3. At b: neighbors d (1,1) is a child of 'ab'. (c is not adjacent to b.)
4. At d: neighbor c (1,0) is a child of 'abd'. At c the word 'abdc' ends: record it.
5. 'abcd' would need c right after b, but c is not next to b. 'aa' needs a second a; there is none. Answer: ['abdc'].""",
    chunks=[
        _c("class Solution:\n    def find_words(self, board: List[List[str]], words: List[str]) -> List[str]:\n        root = {}\n        for w in words:\n            node = root\n            for ch in w:\n                node = node.setdefault(ch, {})\n            node[\"$\"] = w",
           "Build a dict trie of all words. At each word's end, store the whole word under '$' so we know which word we found without rebuilding it from the path."),
        _c("        rows, cols = len(board), len(board[0])\n        found = []",
           "Board size for bounds checks, and the answer list."),
        _c("        def dfs(r, c, parent):\n            ch = board[r][c]\n            node = parent[ch]\n            if \"$\" in node:\n                found.append(node.pop(\"$\"))",
           "We enter cell (r, c), whose letter we already know is a child of `parent`. Step down the trie. If a word ends here, record it and remove the marker (`pop`) so it is never added twice."),
        _c("            board[r][c] = \"#\"\n            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):\n                nr, nc = r + dr, c + dc\n                if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] in node:\n                    dfs(nr, nc, node)",
           "Mark the cell used ('#' is never a trie key, so no path re-enters it). Try the four neighbors, but only if they are on the board AND their letter continues some word. This is the pruning that makes the trie worth it."),
        _c("            board[r][c] = ch\n            if not node:\n                parent.pop(ch)",
           "Backtrack: put the letter back so other paths can use the cell. If this trie branch has no words left, delete it so future searches skip it."),
        _c("        for r in range(rows):\n            for c in range(cols):\n                if board[r][c] in root:\n                    dfs(r, c, root)\n        return found",
           "Try every cell whose letter starts some word, then return everything found."),
    ],
)

BOARD_GUIDED = [
    dict(kind="mcq", q="Why insert all words into one trie instead of searching the board for each word separately?",
         options=["Tries use less memory than lists", "One board search can check all words at once and stop when no word has the current prefix", "Words must be sorted first", "It is required by Python"],
         answer=1, explain="Shared prefixes are explored once, and dead-end paths are cut as soon as the letters stop matching any word."),
    dict(kind="mcq", q="During the DFS, the neighbor's letter is not a child of the current trie node. What do you do?",
         options=["Visit it anyway", "Skip it: no word continues that way", "Restart from the root", "Add it to the answer"],
         answer=1, explain="That pruning is the whole speedup."),
    dict(kind="mcq", q="Why set `board[r][c] = '#'` before exploring neighbors, and restore it after?",
         options=["To save memory", "So the same cell is not used twice in one word, while other paths can still use it later", "To mark found words", "To speed up the trie"],
         answer=1, explain="Marking prevents reuse on the current path; restoring (backtracking) frees the cell for other paths."),
    dict(kind="fill", q="Record a found word only once, and backtrack.",
         code="if \"$\" in node:\n    found.append(node.___(\"$\"))\n...\nboard[r][c] = ___",
         blanks=["pop", "ch"], explain="`pop` returns the word and removes the marker. Restoring the original letter undoes the mark."),
]

for _p in PROBLEMS:
    _p["learn"] = LEARN[_p["id"]]
    if not _p.get("guided"):
        _p["guided"] = BOARD_GUIDED
