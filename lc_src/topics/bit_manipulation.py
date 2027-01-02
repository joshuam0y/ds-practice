"""Patterns: Bit Manipulation."""
from lc_helpers import frame, array, text, ints, distinct_ints

# ---------- Visualizer traces ----------


def _bits(x, width):
    return [int(c) for c in format(x, f"0{width}b")]


XOR_CODE = """def lone_value(nums):
    acc = 0
    for x in nums:
        acc ^= x        # a pair cancels: x ^ x == 0
    return acc          # only the unpaired value is left"""


def trace_xor():
    nums = [5, 3, 6, 3, 5]
    w = 3
    acc = 0
    frames = [frame("Every value appears twice except one. acc starts at 0 (binary 000). XOR with 0 changes nothing, so 0 is a safe start.",
                    array(nums, "nums"), array(_bits(acc, w), "acc in binary"), line=2, vars={"x": "-", "acc": 0, "acc (bin)": "000"})]
    for i, x in enumerate(nums):
        old = acc
        acc ^= x
        changed = [k for k in range(w) if _bits(old, w)[k] != _bits(acc, w)[k]]
        frames.append(frame(f"x = {x} = {format(x, '03b')}. XOR flips each bit of acc where x has a 1: {format(old, '03b')} ^ {format(x, '03b')} = {format(acc, '03b')} (acc = {acc}).",
                            array(nums, "nums", {"i": i}, highlight=[i], done=list(range(i))),
                            array(_bits(x, w), f"x = {x} in binary", highlight=[k for k in range(w) if _bits(x, w)[k]]),
                            array(_bits(acc, w), "acc in binary", highlight=changed),
                            line=4, vars={"x": x, "acc": acc, "acc (bin)": format(acc, "03b")}))
    frames.append(frame(f"The two 5s flipped the same bits twice (back to where they were), same for the two 3s. Only 6 = 110 is left. Return {acc}.",
                        array(nums, "nums", highlight=[2]), array(_bits(acc, w), "acc in binary"), text(acc, "return"),
                        line=5, vars={"x": "-", "acc": acc, "acc (bin)": format(acc, "03b")}))
    return frames


POP_CODE = """def count_ones(n):
    count = 0
    while n:
        n &= n - 1      # erase the lowest 1 bit
        count += 1
    return count"""


def trace_popcount():
    n = 44
    w = 6
    count = 0
    frames = [frame(f"n = {n} = {format(n, '06b')} in binary. We'll erase one 1 bit per loop, so the loop runs once per 1 bit.",
                    array(_bits(n, w), "n", highlight=[k for k in range(w) if _bits(n, w)[k]]), line=2,
                    vars={"n": n, "n (bin)": format(n, "06b"), "count": 0})]
    while n:
        m = n - 1
        low = w - 1 - (n & -n).bit_length() + 1
        frames.append(frame(f"n - 1 = {m} = {format(m, '06b')}. Subtracting 1 turns the lowest 1 into 0 and every 0 to its right into 1. Everything to its left stays the same.",
                            array(_bits(n, w), "n", highlight=[low]), array(_bits(m, w), "n - 1", highlight=list(range(low, w))),
                            line=4, vars={"n": n, "n (bin)": format(n, "06b"), "count": count}))
        n &= m
        count += 1
        frames.append(frame(f"n & (n - 1) keeps only bits that are 1 in both, so the lowest 1 is gone: n = {format(n, '06b')} ({n}). count = {count}.",
                            array(_bits(n, w), "n", highlight=[k for k in range(w) if _bits(n, w)[k]]),
                            line=5, vars={"n": n, "n (bin)": format(n, "06b"), "count": count}))
    frames.append(frame(f"n is 0, no 1 bits left. 44 had {count} ones. Return {count}.", array(_bits(n, w), "n"), text(count, "return"),
                        line=6, vars={"n": 0, "n (bin)": "000000", "count": count}))
    return frames


LESSON = dict(
    title="Bit Manipulation",
    summary="Work directly on the 0s and 1s inside an integer. A few operators (&, |, ^, ~, <<, >>) and one or two tricks solve a family of problems in O(1) extra space.",
    signals=[
        "\"Every element appears twice (or three times) except one.\" Think XOR or counting bits.",
        "\"Without using + or -\", \"without extra memory\", \"in O(1) space\" on integers.",
        "The statement talks about binary, bits, 32-bit integers, powers of two, or flipping/reversing bits.",
        "Counting 1 bits, or anything about subsets of a small set (each bit = in or out).",
        "A missing number from a range 0..n (XOR the indexes with the values).",
    ],
    idea="""**Binary from zero.** A computer stores an integer as bits (binary digits), each 0 or 1. Each position is worth a power of 2, counting from the right: 1, 2, 4, 8, 16, ...

| decimal | binary | why |
| --- | --- | --- |
| 5 | 101 | 4 + 1 |
| 6 | 110 | 4 + 2 |
| 13 | 1101 | 8 + 4 + 1 |

In Python: `bin(13)` gives `'0b1101'`, `int('1101', 2)` gives 13, and `format(5, '08b')` gives `'00000101'` (padded to 8 bits).

**The operators** compare numbers bit by bit, position by position:

| op | name | rule per bit | 6 op 3 (110, 011) |
| --- | --- | --- | --- |
| `a & b` | AND | 1 only if both are 1 | 010 = 2 |
| `a \\| b` | OR | 1 if either is 1 | 111 = 7 |
| `a ^ b` | XOR | 1 if they differ | 101 = 5 |
| `~a` | NOT | flips every bit; in Python `~a == -a - 1` | ~6 = -7 |
| `a << k` | left shift | move bits left k places = multiply by 2^k | 6 << 1 = 12 |
| `a >> k` | right shift | move bits right k places = floor divide by 2^k | 6 >> 1 = 3 |

**Tricks worth memorizing:**

- `x & 1` is the last bit: 1 if x is odd, 0 if even.
- `(x >> k) & 1` reads bit k. `x | (1 << k)` sets bit k. `x & ~(1 << k)` clears it.
- `x ^ x == 0` and `x ^ 0 == x`, and XOR doesn't care about order. So XOR-ing a list where everything comes in pairs leaves only the unpaired value.
- `n & (n - 1)` erases the lowest 1 bit of n. `n & (n - 1) == 0` means n is a power of two (for n > 0).
- A **mask** is a number used to select bits. `x & 0xFF` keeps the low 8 bits. `0xFFFFFFFF` is 32 ones, the mask for a 32-bit value.

**Python's integers are unlimited.** In C or Java an int has exactly 32 bits, and adding past the top wraps around. A Python int grows as big as needed, and a negative number behaves as if it had infinitely many 1s on the left. That's why `~5` is `-6`, and why a loop like `while b != 0` can run forever on negative numbers. When a problem says "32-bit", you have to fake the width yourself: apply `& 0xFFFFFFFF` to keep 32 bits, and convert back to a signed value at the end (if the top bit, bit 31, is set, the real value is `x - 2**32`).""",
    template="""def bit_tools(x, k):
    last = x & 1                  # 1 if x is odd
    bit_k = (x >> k) & 1          # read bit k
    set_k = x | (1 << k)          # turn bit k on
    clear_k = x & ~(1 << k)       # turn bit k off
    flip_k = x ^ (1 << k)         # toggle bit k
    drop_low = x & (x - 1)        # erase the lowest 1 bit
    is_pow2 = x > 0 and x & (x - 1) == 0
    return last, bit_k, set_k, clear_k, flip_k, drop_low, is_pow2


def xor_all(nums):
    acc = 0                       # x ^ 0 == x, so 0 is neutral
    for x in nums:
        acc ^= x                  # pairs cancel because x ^ x == 0
    return acc                    # whatever had no partner


MASK = 0xFFFFFFFF                 # 32 ones: keep only the low 32 bits
def to_signed32(x):
    x &= MASK                     # fake a 32-bit register
    return x - (1 << 32) if x >> 31 else x   # top bit set means negative""",
    example=dict(
        title="Find the value that has no partner",
        problem="`nums = [5, 3, 6, 3, 5]`. Every value appears twice except one. Find it with O(1) extra space.",
        walkthrough="""A set would work but uses O(n) space. XOR does it with one integer.

1. acc = 0 = `000`.
2. x = 5 = `101`: acc = `000 ^ 101` = `101` (5).
3. x = 3 = `011`: acc = `101 ^ 011` = `110` (6).
4. x = 6 = `110`: acc = `110 ^ 110` = `000` (0).
5. x = 3 = `011`: acc = `000 ^ 011` = `011` (3).
6. x = 5 = `101`: acc = `011 ^ 101` = `110` (6).

Answer 6. Why it works: XOR is order-independent, so you can imagine regrouping as `(5 ^ 5) ^ (3 ^ 3) ^ 6 = 0 ^ 0 ^ 6 = 6`. Each pair flips the same bits twice, which undoes itself.""",
        visual=0,
    ),
    visuals=[
        dict(title="XOR cancels pairs", code=XOR_CODE, trace=trace_xor),
        dict(title="n & (n - 1) erases the lowest 1 bit", code=POP_CODE, trace=trace_popcount),
    ],
    complexity="""- Most bit tricks are **O(1)** per operation on fixed-size (32 or 64 bit) numbers.
- Looping over the bits of a 32-bit number is **O(32) = O(1)**, but say "O(number of bits)" or "O(log n)" if the interviewer asks what it depends on.
- XOR over a list is **O(n) time, O(1) space**, which is usually the whole point: it beats a hash set's O(n) space.
- `n & (n - 1)` loops run once per **1 bit**, which can be much less than 32.""",
    interview="""Explain the property you rely on, not just the operator: "XOR of a number with itself is 0 and XOR is order-independent, so every pair cancels and the single value is what's left."

For 32-bit problems in Python, say out loud: "Python ints don't overflow, so I'll mask with 0xFFFFFFFF to simulate 32 bits and convert the top bit back to a sign at the end." Interviewers like that you know the language difference.

Write small binary examples on the board (4 bits is enough) and trace them. It's much easier to get right than reasoning in your head.""",
    mistakes=[
        "Operator precedence: `+` and `-` bind tighter than shifts and `&`, so `1 << k - 1` is `1 << (k - 1)` and `a + b & 1` is `(a + b) & 1`. When in doubt, add parentheses. (Coming from C or Java: there `x & 1 == 0` is a trap, but in Python comparisons bind loosest, so it means `(x & 1) == 0`.)",
        "Forgetting Python ints are unbounded, so a carry loop with negative numbers never ends without a mask.",
        "Reading `bin(-5)` as two's complement. Python prints `'-0b101'`; use `format(x & 0xFFFFFFFF, '032b')` to see the 32-bit pattern.",
        "Shifting the wrong way: `x << 1` doubles, `x >> 1` halves.",
        "Using `~x` expecting a 32-bit flip. In Python `~x` is `-x - 1`; for a 32-bit flip use `x ^ 0xFFFFFFFF`.",
        "Forgetting to convert back to signed after masking (a 32-bit result with bit 31 set is negative).",
    ],
    quiz=[
        dict(q="What is `12 ^ 10`? (12 = 1100, 10 = 1010)",
             options=["8", "14", "6", "2"],
             answer=2, explain="XOR keeps bits where they differ: 1100 ^ 1010 = 0110 = 6. (8 is AND, 14 is OR.)"),
        dict(q="What does `n & (n - 1)` do?",
             options=["Doubles n", "Erases the lowest 1 bit of n", "Flips every bit", "Keeps only the lowest 1 bit"],
             answer=1, explain="n - 1 flips the lowest 1 and the zeros below it; AND with n wipes them. (Keeping only the lowest 1 bit is `n & -n`.)"),
        dict(q="In Python, what is `~5`?",
             options=["2", "-5", "-6", "4294967290"],
             answer=2, explain="Python's ~x equals -x - 1 because ints act like infinitely wide two's complement. 4294967290 would be the 32-bit unsigned view, which you only get with masking."),
        dict(q="Why do bit problems in Python often use `& 0xFFFFFFFF`?",
             options=["To make the code faster", "To simulate a fixed 32-bit integer, since Python ints never overflow", "To convert to a string", "To remove negative numbers from a list"],
             answer=1, explain="The mask keeps only the low 32 bits, mimicking how C or Java integers wrap around."),
        dict(q="Which expression is True exactly when a positive n is a power of two?",
             options=["n % 2 == 0", "n & (n - 1) == 0", "n ^ 1 == 0", "n >> 1 == 0"],
             answer=1, explain="A power of two has a single 1 bit. Erasing it leaves 0. (In Python, `==` binds more loosely than `&`, so this parses as `(n & (n - 1)) == 0`. Adding the parentheses yourself is still a good habit.)"),
    ],
    order=["bit-lone-value", "bit-count-ones", "bit-ones-table", "bit-missing-id", "bit-flip-32", "bit-binary-add",
           "bit-add-no-plus", "bit-reverse-signed", "bit-range-and", "bit-lone-among-triples"],
)


# ---------- Test generators ----------

def _gen_pairs(r):
    vals = distinct_ints(r, r.randint(1, 8), -50, 50)
    nums = [vals[0]] + [v for v in vals[1:] for _ in range(2)]
    r.shuffle(nums)
    return [nums]


def _gen_triples(r):
    vals = distinct_ints(r, r.randint(1, 6), -2**31, 2**31 - 1) if r.random() < 0.5 else distinct_ints(r, r.randint(1, 6), -40, 40)
    nums = [vals[0]] + [v for v in vals[1:] for _ in range(3)]
    r.shuffle(nums)
    return [nums]


def _gen_missing(r):
    n = r.randint(1, 15)
    nums = list(range(n + 1))
    nums.remove(r.randint(0, n))
    r.shuffle(nums)
    return [nums]


def _gen_binary(r):
    def b():
        if r.random() < 0.1:
            return "0"
        return "1" + "".join(r.choice("01") for _ in range(r.randint(0, 20)))
    return [b(), b()]


def _gen_range(r):
    if r.random() < 0.5:
        lo = r.randint(0, 2**31 - 1)
        return [lo, min(2**31 - 1, lo + r.randint(0, 2**r.randint(0, 20)))]
    lo = r.randint(0, 200)
    return [lo, lo + r.randint(0, 40)]


def _gen_reverse_signed(r):
    k = r.choice([1, 3, 6, 9, 10])
    v = r.randint(0, 10**k - 1)
    if k == 10:
        v = min(v, 2**31 - 1)
    return [v if r.random() < 0.5 else -v]


# ---------- Problems ----------

PROBLEMS = [
    dict(
        id="bit-lone-value",
        title="The Value Without a Twin",
        difficulty="Easy",
        tags=["Bit Manipulation", "Array"],
        statement="""In the list `nums`, every value appears **exactly twice** except for one value that appears once. Return that value.

Use O(n) time and **O(1) extra space**.""",
        fn="lone_value",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[5, 3, 6, 3, 5]], explain="5 and 3 each have a twin. 6 does not."),
            dict(args=[[-4, 9, 9]], explain="Negative values work too."),
            dict(args=[[12]], explain="A single value is alone."),
        ],
        constraints=["1 <= len(nums) <= 3 * 10^4 (odd length)", "-3 * 10^4 <= nums[i] <= 3 * 10^4"],
        hints=[
            "A set or Counter works but uses O(n) space. Which operator makes a pair disappear?",
            "x ^ x == 0 and x ^ 0 == x.",
            "XOR every value together. Order doesn't matter, so the twins cancel.",
        ],
        solution="""class Solution:
    def lone_value(self, nums: List[int]) -> int:
        acc = 0
        for x in nums:
            acc ^= x
        return acc
""",
        walkthrough=[
            ["acc = 0", "Start at 0 because XOR with 0 leaves a number unchanged (like adding 0)."],
            ["for x in nums:", "Look at every value once."],
            ["acc ^= x", "Flip the bits of acc wherever x has a 1. When the twin of x shows up later, it flips the same bits back. Order doesn't matter."],
            ["return acc", "All twins cancelled to 0, so acc is the lone value. This also works for negative numbers, because XOR just works bit by bit."],
        ],
        approach="""XOR is like a toggle for each bit. Toggling twice undoes itself (`x ^ x == 0`), toggling with 0 does nothing (`x ^ 0 == x`), and the order of toggles doesn't matter. So XOR-ing the whole list cancels every pair and leaves the single value. One integer of extra space.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[0]], note="single zero"),
            dict(args=[[7, 0, 7]], note="the lone value is zero"),
            dict(args=[[1, 1, 2]], note="twins first"),
            dict(args=[[2, 1, 1]], note="lone value first"),
            dict(args=[[-1, -1, -2]], note="all negative"),
            dict(args=[[30000, -30000, 30000]], note="boundary values"),
            dict(args=[[4, 8, 4, 8, 16]], note="powers of two"),
            dict(args=[[3, 5, 6, 5, 3]], note="lone value in the middle"),
        ],
        gen=_gen_pairs,
        brute="""class Solution:
    def lone_value(self, nums):
        from collections import Counter
        return [v for v, c in Counter(nums).items() if c == 1][0]
""",
        guided=[
            dict(kind="mcq", q="What is `9 ^ 9`, and what is `9 ^ 0`?",
                 options=["18 and 9", "0 and 9", "0 and 0", "1 and 9"],
                 answer=1, explain="XOR is 1 only where bits differ. A number never differs from itself, so x ^ x is 0. Nothing differs from 0 except x's own 1 bits, so x ^ 0 is x."),
            dict(kind="mcq", q="Does `a ^ b ^ a` equal `b`?",
                 options=["Yes, because XOR order doesn't matter and a ^ a is 0", "No, XOR depends on order", "Only if a is 0", "Only for positive numbers"],
                 answer=0, explain="Regroup to (a ^ a) ^ b = 0 ^ b = b. That's exactly why twins anywhere in the list cancel."),
            dict(kind="fill", q="Fill in the loop.",
                 code="acc = ___\nfor x in nums:\n    acc ___ x\nreturn acc",
                 blanks=["0", "^="], explain="Start at 0 (neutral for XOR) and XOR every value in."),
        ],
        mistake_hints={"wrong": "Start acc at 0, not at nums[0] plus a loop over all of nums (that XORs the first value twice).",
                       "TLE": "Don't call nums.count(x) inside a loop, that's O(n^2). XOR everything in one pass."},
    ),
    dict(
        id="bit-count-ones",
        title="Count the 1 Bits",
        difficulty="Easy",
        tags=["Bit Manipulation"],
        statement="""Given a non-negative integer `n` that fits in 32 bits, return how many of its binary digits are 1 (this is called the **population count** or **Hamming weight**).""",
        fn="count_ones",
        params=[("n", "int")],
        ret="int",
        examples=[
            dict(args=[44], explain="44 is 101100 in binary, which has three 1s."),
            dict(args=[255], explain="255 is 11111111: eight 1s."),
            dict(args=[0], explain="0 has no 1 bits."),
        ],
        constraints=["0 <= n <= 2^32 - 1"],
        hints=[
            "`n & 1` tells you whether the last bit is 1. `n >> 1` drops the last bit.",
            "Loop: add `n & 1`, then shift right, until n is 0.",
            "Faster trick: `n & (n - 1)` erases the lowest 1 bit. Count how many times you can do it before n is 0.",
        ],
        solution="""class Solution:
    def count_ones(self, n: int) -> int:
        count = 0
        while n:
            n &= n - 1
            count += 1
        return count
""",
        walkthrough=[
            ["count = 0", "Number of 1 bits erased so far."],
            ["while n:", "A non-zero n still has at least one 1 bit. (0 is falsy in Python.)"],
            ["n &= n - 1", "Erase the lowest 1 bit. n - 1 turns that 1 into 0 and the zeros below it into 1s; AND with n keeps only the bits both share, wiping that whole low part. Example: 101100 & 101011 = 101000."],
            ["count += 1", "One 1 bit removed."],
            ["return count", "The loop ran once per 1 bit."],
        ],
        approach="""Repeatedly erase the lowest 1 bit with `n & (n - 1)` and count the steps. The loop runs once per 1 bit (at most 32). The simpler version, checking `n & 1` and shifting right 32 times, is equally fine in an interview.

In real Python code: `bin(n).count('1')` or `n.bit_count()` (Python 3.10+).""",
        complexity=["O(number of 1 bits), at most 32", "O(1)"],
        tests=[
            dict(args=[1], note="one bit"),
            dict(args=[2], note="power of two"),
            dict(args=[3], note="two low bits"),
            dict(args=[1024], note="single high bit"),
            dict(args=[2**31], note="only bit 31 set"),
            dict(args=[2**32 - 1], note="all 32 bits set"),
            dict(args=[0b10101010101010101010101010101010], note="alternating bits"),
            dict(args=[1023], note="ten ones"),
        ],
        gen=lambda r: [r.randint(0, 2**r.randint(1, 32) - 1)],
        brute="""class Solution:
    def count_ones(self, n):
        return bin(n).count('1')
""",
        guided=[
            dict(kind="mcq", q="n = 12 = 1100. What is n - 1, and what is n & (n - 1)?",
                 options=["1011 and 1000", "1101 and 1100", "0011 and 0000", "1011 and 1011"],
                 answer=0, explain="12 - 1 = 11 = 1011: the lowest 1 (worth 4) became 0 and the bits below it became 1. AND keeps 1000. The lowest 1 bit is gone."),
            dict(kind="mcq", q="How many times does the loop `while n: n &= n - 1` run?",
                 options=["Always 32", "Once per binary digit of n", "Once per 1 bit in n", "log10(n) times"],
                 answer=2, explain="Each pass erases exactly one 1 bit, and the loop stops at 0."),
            dict(kind="fill", q="Fill in the loop.",
                 code="count = 0\nwhile n:\n    n ___ n - 1\n    count += 1",
                 blanks=["&="], explain="n &= n - 1 erases the lowest 1 bit."),
        ],
        mistake_hints={"TLE": "Make sure n changes every loop. `n & (n - 1)` must be stored back into n (use &=).",
                       "wrong": "If you shift and test bits, use (n & 1) with parentheses and shift with >>= 1."},
    ),
    dict(
        id="bit-ones-table",
        title="1-Bit Counts From 0 to n",
        difficulty="Easy",
        tags=["Bit Manipulation", "Dynamic Programming"],
        statement="""Given `n`, return a list `ans` of length `n + 1` where `ans[i]` is the number of 1s in the binary form of `i`, for every `i` from 0 to `n`.

Aim for O(n) total, not O(n log n).""",
        fn="ones_table",
        params=[("n", "int")],
        ret="List[int]",
        examples=[
            dict(args=[5], explain="0, 1, 10, 11, 100, 101 have 0, 1, 1, 2, 1, 2 ones."),
            dict(args=[0], explain="Just 0, which has no 1 bits."),
        ],
        constraints=["0 <= n <= 10^5"],
        hints=[
            "You could count bits for each number separately, but each answer can reuse an earlier one.",
            "`i >> 1` is i with its last bit removed, and it is smaller than i, so its answer is already known.",
            "ans[i] = ans[i >> 1] + (i & 1).",
        ],
        solution="""class Solution:
    def ones_table(self, n: int) -> List[int]:
        ans = [0] * (n + 1)
        for i in range(1, n + 1):
            ans[i] = ans[i >> 1] + (i & 1)
        return ans
""",
        walkthrough=[
            ["ans = [0] * (n + 1)", "One slot for each number 0..n. ans[0] = 0 is already right."],
            ["for i in range(1, n + 1):", "Fill in increasing order, so smaller answers are ready when needed."],
            ["ans[i] = ans[i >> 1] + (i & 1)", "i >> 1 drops i's last bit (for 13 = 1101 it gives 110 = 6). So i has the same 1s as i >> 1, plus one more if its last bit (i & 1) is 1. The parentheses matter: + binds tighter than &."],
            ["return ans", "The whole table."],
        ],
        approach="""Dynamic programming on bits. Removing the last bit of i gives `i >> 1`, a smaller number whose count we already have. Add back the removed bit with `i & 1`. One O(1) step per number.""",
        complexity=["O(n)", "O(n) for the output"],
        tests=[
            dict(args=[1], note="n = 1"),
            dict(args=[2], note="first power of two"),
            dict(args=[7], note="ends at all ones (111)"),
            dict(args=[8], note="ends at a power of two"),
            dict(args=[16], note="two full rounds"),
            dict(args=[31], note="ends at 11111"),
            dict(args=[100], note="medium n"),
            dict(args=[1000], note="larger n"),
        ],
        gen=lambda r: [r.randint(0, 300)],
        brute="""class Solution:
    def ones_table(self, n):
        return [bin(i).count('1') for i in range(n + 1)]
""",
        guided=[
            dict(kind="mcq", q="13 is 1101. What is `13 >> 1` and what does it have to do with 13's 1 count?",
                 options=["26, it has one more 1", "6 (110), it has the same 1s except 13's last bit", "3, it has half the 1s", "12, it has one fewer 1"],
                 answer=1, explain="Right shift drops the last bit: 1101 -> 110. 13 has the 1s of 6 plus its own last bit, which is 1. So ans[13] = ans[6] + 1 = 3."),
            dict(kind="mcq", q="Why can we safely read ans[i >> 1] while filling ans[i]?",
                 options=["Python fills lists automatically", "i >> 1 is smaller than i, and we fill in increasing order", "ans[i >> 1] is always 0", "Because i is even"],
                 answer=1, explain="For i >= 1, i >> 1 < i, so that slot was filled earlier in the loop."),
            dict(kind="fill", q="Fill in the recurrence.",
                 code="for i in range(1, n + 1):\n    ans[i] = ans[i ___ 1] + (i ___ 1)",
                 blanks=[">>", "&"], explain="ans[i] = ans[i >> 1] + (i & 1)."),
        ],
        mistake_hints={"wrong": "Write (i & 1) in parentheses. Without them, `ans[i >> 1] + i & 1` means `(ans[i >> 1] + i) & 1`.",
                       "IndexError": "The list needs n + 1 slots (0 through n)."},
    ),
    dict(
        id="bit-missing-id",
        title="The Missing Ticket Number",
        difficulty="Easy",
        tags=["Bit Manipulation", "Math", "Array"],
        statement="""Tickets numbered `0` to `n` were printed, and one was lost. `nums` holds the `n` remaining ticket numbers in any order, all different. Return the lost number.

Use O(1) extra space.""",
        fn="lost_ticket",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[3, 0, 1]], explain="n = 3, numbers 0..3. 2 is missing."),
            dict(args=[[0, 1]], explain="n = 2. 2 is missing (the top number can be the lost one)."),
            dict(args=[[1]], explain="n = 1. 0 is missing."),
        ],
        constraints=["1 <= n == len(nums) <= 10^4", "0 <= nums[i] <= n", "All values are different."],
        hints=[
            "If you XOR every number 0..n together with every value in nums, what happens to the numbers that are present?",
            "They appear twice and cancel. Only the missing one appears once.",
            "Loop with enumerate: XOR in both i and nums[i], and start with n (the one index that enumerate never reaches).",
        ],
        solution="""class Solution:
    def lost_ticket(self, nums: List[int]) -> int:
        acc = len(nums)
        for i, x in enumerate(nums):
            acc ^= i ^ x
        return acc
""",
        walkthrough=[
            ["acc = len(nums)", "We will XOR in every number 0..n. Indexes give 0..n-1, so start with n itself."],
            ["for i, x in enumerate(nums):", "i runs over 0..n-1 and x over the values present."],
            ["acc ^= i ^ x", "Add one copy of i (from the full range) and one copy of x (present value). Every present number ends up added twice and cancels."],
            ["return acc", "The missing number was added only once (from the range), so it is what's left."],
        ],
        approach="""XOR together the full range 0..n and every value in nums. Each present number appears twice and cancels; the missing number appears once. The sum formula `n(n+1)/2 - sum(nums)` also works in Python (no overflow), but XOR is the bit trick interviewers look for.""",
        complexity=["O(n)", "O(1)"],
        tests=[
            dict(args=[[0]], note="n = 1, top number missing"),
            dict(args=[[1, 2]], note="zero missing"),
            dict(args=[[1, 0]], note="top missing, reverse order"),
            dict(args=[[0, 2]], note="middle missing"),
            dict(args=[[4, 3, 2, 1, 0]], note="descending, top missing"),
            dict(args=[[5, 1, 0, 2, 3]], note="4 missing, shuffled"),
            dict(args=[list(range(1, 101))], note="zero missing, n = 100"),
            dict(args=[list(range(0, 50)) + list(range(51, 201))], note="n = 200, 50 missing"),
        ],
        gen=_gen_missing,
        brute="""class Solution:
    def lost_ticket(self, nums):
        s = set(nums)
        for v in range(len(nums) + 1):
            if v not in s:
                return v
""",
        mistake_hints={"wrong": "Don't forget n itself: start acc at len(nums), because enumerate only gives indexes 0..n-1."},
    ),
    dict(
        id="bit-flip-32",
        title="Mirror the 32 Bits",
        difficulty="Easy",
        tags=["Bit Manipulation"],
        statement="""`n` is an unsigned 32-bit integer (0 to 2^32 - 1). Write its 32 bits, including leading zeros, then reverse their order: bit 0 swaps with bit 31, bit 1 with bit 30, and so on. Return the resulting number.""",
        fn="mirror_bits",
        params=[("n", "int")],
        ret="int",
        examples=[
            dict(args=[1], explain="000...0001 becomes 1000...000, which is 2^31 = 2147483648."),
            dict(args=[6], explain="...0110 becomes 0110...0, which is 2^30 + 2^29 = 1610612736."),
            dict(args=[0], explain="All zeros stay zeros."),
        ],
        constraints=["0 <= n <= 2^32 - 1"],
        hints=[
            "Build the answer one bit at a time.",
            "Each step: read n's last bit with `n & 1`, push it onto the answer with `(ans << 1) | bit`, then drop it from n with `n >>= 1`.",
            "Do exactly 32 steps, even when n becomes 0 early, so leading zeros of n become trailing zeros of the answer.",
        ],
        solution="""class Solution:
    def mirror_bits(self, n: int) -> int:
        ans = 0
        for _ in range(32):
            ans = (ans << 1) | (n & 1)
            n >>= 1
        return ans
""",
        walkthrough=[
            ["ans = 0", "The reversed number, built from its top bit downward."],
            ["for _ in range(32):", "Exactly 32 bits. `_` means we don't need the loop counter."],
            ["ans = (ans << 1) | (n & 1)", "Shift ans left to make room (like rev * 10 for decimal digits), then put n's last bit in the new empty spot with OR."],
            ["n >>= 1", "Drop the bit we just used. The next loop sees the next bit."],
            ["return ans", "The first bit taken from n (bit 0) has been shifted left 31 times, landing at bit 31. Mirror done."],
        ],
        approach="""Same as reversing a decimal number, but in base 2 and always 32 digits long: pop the last bit off `n`, push it onto `ans`, repeat 32 times. Because Python ints don't overflow, ans never wraps, and it fits in 32 bits since we do exactly 32 shifts.""",
        complexity=["O(32) = O(1)", "O(1)"],
        tests=[
            dict(args=[2**31], note="top bit becomes bottom bit"),
            dict(args=[2**32 - 1], note="all ones stay all ones"),
            dict(args=[3], note="two low bits"),
            dict(args=[0b10000000000000000000000000000001], note="symmetric pattern"),
            dict(args=[0xFFFF], note="low half set"),
            dict(args=[0xF0F0F0F0], note="nibble pattern"),
            dict(args=[123456789], note="arbitrary value"),
            dict(args=[2], note="bit 1"),
        ],
        gen=lambda r: [r.randint(0, 2**32 - 1)],
        brute="""class Solution:
    def mirror_bits(self, n):
        return int(format(n, '032b')[::-1], 2)
""",
        mistake_hints={"wrong": "Loop exactly 32 times. Stopping when n is 0 loses the trailing zeros of the answer.",
                       "TLE": "Shift n right each step (n >>= 1), or loop a fixed 32 times."},
    ),
    dict(
        id="bit-binary-add",
        title="Add Two Binary Strings",
        difficulty="Easy",
        tags=["Bit Manipulation", "Math", "String"],
        statement="""`a` and `b` are binary numbers written as strings of `'0'` and `'1'` (no leading zeros, except the number `"0"`). Return their sum as a binary string.

Don't convert the whole string with `int(a, 2)`; add digit by digit like on paper.""",
        fn="add_binary",
        params=[("a", "str"), ("b", "str")],
        ret="str",
        examples=[
            dict(args=["101", "11"], explain="5 + 3 = 8 = 1000."),
            dict(args=["1", "1"], explain="1 + 1 = 2 = 10: write 0, carry 1."),
            dict(args=["0", "110"], explain="0 + 6 = 6."),
        ],
        constraints=["1 <= len(a), len(b) <= 10^4", "Only '0' and '1', no leading zeros unless the number is 0."],
        hints=[
            "Start from the right end of both strings with a carry of 0.",
            "Column sum = digit from a + digit from b + carry, which is 0 to 3. Write `total % 2`, carry `total // 2`.",
            "Keep going while either string has digits left or the carry is 1. Collect digits in a list and reverse at the end.",
        ],
        solution="""class Solution:
    def add_binary(self, a: str, b: str) -> str:
        i, j = len(a) - 1, len(b) - 1
        carry = 0
        out = []
        while i >= 0 or j >= 0 or carry:
            total = carry
            if i >= 0:
                total += int(a[i])
                i -= 1
            if j >= 0:
                total += int(b[j])
                j -= 1
            out.append(str(total % 2))
            carry = total // 2
        return ''.join(reversed(out))
""",
        walkthrough=[
            ["i, j = len(a) - 1, len(b) - 1", "Pointers at the last (lowest) digit of each string."],
            ["carry = 0", "Carry into the current column."],
            ["out = []", "Result digits, lowest first. Appending to a list and joining once is faster than building a string with +=."],
            ["while i >= 0 or j >= 0 or carry:", "Continue while any digits or a carry remain. The carry check adds the final 1 in cases like 1 + 1."],
            ["total = carry", "Start the column with the carry."],
            ["if i >= 0: total += int(a[i]); i -= 1", "Add a's digit if a still has one, then move left. The shorter string simply runs out."],
            ["if j >= 0: total += int(b[j]); j -= 1", "Same for b."],
            ["out.append(str(total % 2))", "total is 0 to 3. In base 2 the column keeps total % 2..."],
            ["carry = total // 2", "...and carries total // 2 (1 when total is 2 or 3)."],
            ["return ''.join(reversed(out))", "We built lowest digit first, so reverse."],
        ],
        approach="""Grade-school addition in base 2. Walk both strings from the right with a carry. Each column's total is 0 to 3: write `total % 2`, carry `total // 2`. Stop when both strings and the carry are used up, then reverse the collected digits.""",
        complexity=["O(max(m, n))", "O(max(m, n))"],
        tests=[
            dict(args=["0", "0"], note="both zero"),
            dict(args=["1", "0"], note="add zero"),
            dict(args=["111", "1"], note="carry runs all the way"),
            dict(args=["1111", "1111"], note="carry every column"),
            dict(args=["1", "11111111"], note="very different lengths"),
            dict(args=["1010", "101"], note="no carries"),
            dict(args=["100000", "1"], note="long and short"),
            dict(args=["1" * 70, "1"], note="beyond 64 bits"),
        ],
        gen=_gen_binary,
        brute="""class Solution:
    def add_binary(self, a, b):
        return bin(int(a, 2) + int(b, 2))[2:]
""",
        mistake_hints={"wrong": "Keep looping while carry is 1 even after both strings end, and reverse the digits at the end.",
                       "IndexError": "Only read a[i] when i >= 0 (and b[j] when j >= 0). The strings can have different lengths."},
    ),
    dict(
        id="bit-add-no-plus",
        title="Add Without the Plus Sign",
        difficulty="Medium",
        tags=["Bit Manipulation", "Math"],
        statement="""Return `a + b` for two integers, **without using the `+` or `-` operators** (and without `sum`). The inputs and the answer fit in a signed 32-bit integer.""",
        fn="add_without_plus",
        params=[("a", "int"), ("b", "int")],
        ret="int",
        examples=[
            dict(args=[5, 3], explain="5 + 3 = 8."),
            dict(args=[-7, 4], explain="-7 + 4 = -3."),
            dict(args=[-2, -2], explain="-4."),
        ],
        constraints=["-1000 <= a, b <= 1000"],
        hints=[
            "Adding two bits: the sum bit is XOR, the carry is AND (1 + 1 = 10 in binary).",
            "a ^ b adds every column without carries. (a & b) << 1 is all the carries, moved one column left. Add those two the same way, until there are no carries.",
            "In Python, negative numbers have infinitely many 1 bits, so the carry never runs out. Mask with 0xFFFFFFFF to act like 32 bits, and convert back to signed at the end.",
        ],
        solution="""class Solution:
    def add_without_plus(self, a: int, b: int) -> int:
        mask = 0xFFFFFFFF
        a &= mask
        b &= mask
        while b:
            carry = ((a & b) << 1) & mask
            a = (a ^ b) & mask
            b = carry
        if a >> 31:
            return ~(a ^ mask)
        return a
""",
        walkthrough=[
            ["mask = 0xFFFFFFFF", "32 ones in binary. AND with it keeps only the low 32 bits, like a real 32-bit register."],
            ["a &= mask; b &= mask", "View both numbers as 32-bit patterns. For example -1 becomes 0xFFFFFFFF (32 ones), which is how C or Java store -1."],
            ["while b:", "b holds carries still to be added. When it is 0, we're done."],
            ["carry = ((a & b) << 1) & mask", "Columns where both have a 1 produce a carry into the next column left. Masking drops a carry that falls off bit 31, the way real 32-bit hardware does. Without the mask, Python would let it grow forever."],
            ["a = (a ^ b) & mask", "XOR adds each column ignoring carries (0+0=0, 0+1=1, 1+1=0)."],
            ["b = carry", "Now add the carries in the next round. Each round pushes carries at least one column left, so it ends within 32 rounds."],
            ["if a >> 31:", "Is bit 31 (the sign bit in 32-bit two's complement) set? Then the 32-bit answer represents a negative number."],
            ["return ~(a ^ mask)", "Convert back to a Python negative int. a ^ mask flips the low 32 bits; ~ then flips every bit (including Python's infinite left side), giving the value a - 2^32 without using minus."],
            ["return a", "Bit 31 clear: the number is non-negative and already correct."],
        ],
        approach="""Binary addition splits into two parts: `a ^ b` is the sum without carries and `(a & b) << 1` is the carries. Repeat with those two until no carries remain.

Python twist: ints are unbounded, so with a negative input the carry would keep moving left forever. Masking with `0xFFFFFFFF` simulates 32-bit wraparound. At the end, a set bit 31 means the result is negative; `~(a ^ mask)` turns the 32-bit pattern back into Python's negative int.""",
        complexity=["O(32) = O(1)", "O(1)"],
        tests=[
            dict(args=[0, 0], note="both zero"),
            dict(args=[0, -5], note="zero and a negative"),
            dict(args=[1, -1], note="sum is zero"),
            dict(args=[-1, -1], note="both minus one"),
            dict(args=[1000, 1000], note="largest positive inputs"),
            dict(args=[-1000, -1000], note="most negative inputs"),
            dict(args=[-1000, 999], note="sum is minus one"),
            dict(args=[15, 1], note="carry through several bits"),
            dict(args=[512, -513], note="opposite signs, close magnitudes"),
        ],
        gen=lambda r: [r.randint(-1000, 1000), r.randint(-1000, 1000)],
        brute="""class Solution:
    def add_without_plus(self, a, b):
        return a + b
""",
        mistake_hints={"TLE": "With a negative number, Python's carry keeps shifting left forever. Mask a, b and the carry with 0xFFFFFFFF.",
                       "wrong": "After masking, a result with bit 31 set is negative. Convert it back with ~(a ^ 0xFFFFFFFF)."},
    ),
    dict(
        id="bit-reverse-signed",
        title="Reverse the Digits of a 32-bit Integer",
        difficulty="Medium",
        tags=["Math", "Bit Manipulation"],
        statement="""Given a signed 32-bit integer `x`, reverse its decimal digits, keeping the sign (`-120` becomes `-21`).

If the reversed value is outside the signed 32-bit range `[-2^31, 2^31 - 1]`, return `0` instead.""",
        fn="reverse_digits",
        params=[("x", "int")],
        ret="int",
        examples=[
            dict(args=[4096], explain="Reversed digits: 6904."),
            dict(args=[-350], explain="Drop the sign, reverse 350 to 53 (leading zero disappears), put the sign back: -53."),
            dict(args=[1999999999], explain="9999999991 is bigger than 2^31 - 1 = 2147483647, so return 0."),
        ],
        constraints=["-2^31 <= x <= 2^31 - 1"],
        hints=[
            "Handle the sign separately: work with abs(x), then put the sign back.",
            "Peel digits with % 10 and // 10, building rev = rev * 10 + digit.",
            "At the end, check the 32-bit range. (In Python you can build the full number first, since ints never overflow.)",
        ],
        solution="""class Solution:
    def reverse_digits(self, x: int) -> int:
        sign = -1 if x < 0 else 1
        x = abs(x)
        rev = 0
        while x:
            rev = rev * 10 + x % 10
            x //= 10
        rev *= sign
        if rev < -2**31 or rev > 2**31 - 1:
            return 0
        return rev
""",
        walkthrough=[
            ["sign = -1 if x < 0 else 1", "Remember the sign. Python's % on negatives gives a positive remainder (-7 % 10 is 3), which would scramble digits, so we work with the absolute value."],
            ["x = abs(x)", "Now x is non-negative."],
            ["rev = 0", "Reversed number so far."],
            ["while x:", "Until all digits are used."],
            ["rev = rev * 10 + x % 10", "Shift rev's digits left and append x's last digit."],
            ["x //= 10", "Drop that digit from x."],
            ["rev *= sign", "Restore the sign."],
            ["if rev < -2**31 or rev > 2**31 - 1: return 0", "The problem simulates a 32-bit machine. Python would happily hold the big value, so we must check the range ourselves. `**` binds tighter than unary minus here: -2**31 is -(2**31)."],
            ["return rev", "In range, so it's the answer."],
        ],
        approach="""Strip the sign, reverse the digits with `% 10` and `// 10`, restore the sign, then check the 32-bit range. In C or Java you'd check before each multiply to avoid overflow; in Python ints are unbounded, so one check at the end is enough (mention this in the interview).""",
        complexity=["O(number of digits)", "O(1)"],
        tests=[
            dict(args=[0], note="zero"),
            dict(args=[-1], note="negative single digit"),
            dict(args=[10], note="trailing zero"),
            dict(args=[-2147483648], note="smallest 32-bit value overflows when reversed"),
            dict(args=[2147483647], note="largest 32-bit value overflows when reversed"),
            dict(args=[1463847412], note="reverses to exactly 2147483641, in range"),
            dict(args=[-1463847412], note="negative, in range"),
            dict(args=[1563847412], note="reverses just past the top"),
            dict(args=[1000000003], note="reverses to 3000000001, too big"),
        ],
        gen=_gen_reverse_signed,
        brute="""class Solution:
    def reverse_digits(self, x):
        s = str(abs(x))[::-1]
        v = int(s) * (-1 if x < 0 else 1)
        return v if -2**31 <= v <= 2**31 - 1 else 0
""",
        mistake_hints={"wrong": "Handle negatives with abs() and a separate sign (Python's % on negative numbers is not the last digit). Then return 0 when the result leaves [-2^31, 2^31 - 1]."},
    ),
    dict(
        id="bit-range-and",
        title="AND of Every Number in a Range",
        difficulty="Medium",
        tags=["Bit Manipulation"],
        statement="""Given `left <= right`, return the bitwise AND of **every** integer from `left` to `right`, inclusive: `left & (left + 1) & ... & right`.

The range can hold billions of numbers, so looping over it is too slow.""",
        fn="range_and",
        params=[("left", "int"), ("right", "int")],
        ret="int",
        examples=[
            dict(args=[12, 15], explain="1100 & 1101 & 1110 & 1111 = 1100 = 12."),
            dict(args=[6, 9], explain="0110 & 0111 & 1000 & 1001 = 0000. The jump from 7 to 8 clears everything."),
            dict(args=[42, 42], explain="One number ANDed with itself is itself."),
        ],
        constraints=["0 <= left <= right <= 2^31 - 1"],
        hints=[
            "Counting from left to right, the low bits change constantly. Which bits never change?",
            "A bit survives the AND only if it is 1 in every number. Any bit below the point where left and right start to differ flips to 0 somewhere in the range.",
            "The answer is the common binary prefix of left and right, followed by zeros. Shift both right until they're equal, counting shifts, then shift back.",
        ],
        solution="""class Solution:
    def range_and(self, left: int, right: int) -> int:
        shifts = 0
        while left != right:
            left >>= 1
            right >>= 1
            shifts += 1
        return left << shifts
""",
        walkthrough=[
            ["shifts = 0", "How many low bits we chop off."],
            ["while left != right:", "If left and right still differ, their lowest remaining bit position is not part of the common prefix."],
            ["left >>= 1; right >>= 1", "Drop the last bit from both."],
            ["shifts += 1", "Remember how many bits we removed."],
            ["return left << shifts", "left is now the common prefix. Shift it back into place; the chopped positions become 0, because some number in the range has a 0 there."],
        ],
        approach="""Between left and right, every bit below the highest position where they differ takes the value 0 somewhere (counting up must pass a number like ...0111 -> ...1000). So only the shared binary prefix survives. Shift both right until equal, then shift the prefix back.""",
        complexity=["O(31) = O(1)", "O(1)"],
        tests=[
            dict(args=[0, 0], note="zero range"),
            dict(args=[0, 2147483647], note="the whole range"),
            dict(args=[2147483647, 2147483647], note="single largest value"),
            dict(args=[1, 2], note="small range that crosses a power of two"),
            dict(args=[5, 7], note="shared top bit"),
            dict(args=[1073741824, 2147483647], note="huge range sharing bit 30"),
            dict(args=[1024, 2047], note="power of two to just below the next"),
            dict(args=[1023, 1024], note="crosses a power of two, answer 0"),
            dict(args=[600, 611], note="medium numbers"),
        ],
        gen=_gen_range,
        brute="""class Solution:
    def range_and(self, left, right):
        # Bit k survives only if left has it and the next number after left
        # with bit k cleared lies beyond right.
        ans = 0
        for k in range(32):
            if (left >> k) & 1:
                next_clear = ((left >> k) + 1) << k
                if next_clear > right:
                    ans |= 1 << k
        return ans
""",
        mistake_hints={"TLE": "Don't loop from left to right; the range can have 2^31 numbers. Find the common binary prefix instead."},
    ),
    dict(
        id="bit-lone-among-triples",
        title="The Value Without Two Twins",
        difficulty="Medium",
        tags=["Bit Manipulation", "Array"],
        statement="""In `nums`, every value appears **exactly three times** except one value that appears **once**. Return that value.

Use O(n) time and O(1) extra space. Values are signed 32-bit integers.""",
        fn="lone_among_triples",
        params=[("nums", "List[int]")],
        ret="int",
        examples=[
            dict(args=[[4, 9, 4, 4]], explain="4 appears three times, 9 once."),
            dict(args=[[-3, 7, 7, -3, 7, -3, 11]], explain="Only 11 is alone."),
            dict(args=[[-5]], explain="A single value."),
        ],
        constraints=["1 <= len(nums) <= 3 * 10^4", "-2^31 <= nums[i] <= 2^31 - 1"],
        hints=[
            "XOR alone won't work: three copies of x XOR to x, not 0.",
            "Look at one bit position at a time. Count how many numbers have a 1 there.",
            "Values that appear three times contribute a multiple of 3 to that count. If count % 3 is 1, the lone value has a 1 there. Watch out for bit 31, which means negative.",
        ],
        solution="""class Solution:
    def lone_among_triples(self, nums: List[int]) -> int:
        ans = 0
        for bit in range(32):
            ones = 0
            for x in nums:
                ones += (x >> bit) & 1
            if ones % 3:
                ans |= 1 << bit
        if ans >> 31:
            ans -= 1 << 32
        return ans
""",
        walkthrough=[
            ["ans = 0", "We'll set the lone value's bits one by one."],
            ["for bit in range(32):", "Look at each of the 32 bit positions separately."],
            ["ones = 0", "How many numbers have a 1 at this position."],
            ["for x in nums: ones += (x >> bit) & 1", "Shift x so this bit is last, then read it with & 1. For negative x, Python's >> behaves like two's complement, so bits of negatives come out right too."],
            ["if ones % 3:", "Tripled values add 0 or 3 each. A leftover of 1 must come from the lone value."],
            ["ans |= 1 << bit", "Set that bit in the answer."],
            ["if ans >> 31: ans -= 1 << 32", "We built a 32-bit pattern. Bit 31 set means the real value is negative: subtract 2^32 to get Python's negative int."],
            ["return ans", "The lone value."],
        ],
        approach="""Count 1s at each of the 32 bit positions. Everything that appears three times contributes a multiple of 3, so `count % 3` is exactly the lone value's bit. Rebuild the value from those bits and convert bit 31 into a negative sign. 32 passes over the list is still O(n).""",
        complexity=["O(32 n) = O(n)", "O(1)"],
        tests=[
            dict(args=[[0]], note="single zero"),
            dict(args=[[1, 1, 1, 0]], note="lone value is zero"),
            dict(args=[[-1, 2, 2, 2]], note="lone value is minus one (all bits set)"),
            dict(args=[[-2147483648, 5, 5, 5]], note="lone value is the smallest 32-bit int"),
            dict(args=[[2147483647, -1, -1, -1]], note="largest int alone, -1 tripled"),
            dict(args=[[3, 3, 3, 8, 8, 8, 6]], note="two tripled values"),
            dict(args=[[-4, -4, -4, -9]], note="all negative"),
            dict(args=[[1, 1, 1, 2, 2, 2, 4, 4, 4, 7]], note="lone value shares bits with the tripled values"),
        ],
        gen=_gen_triples,
        brute="""class Solution:
    def lone_among_triples(self, nums):
        from collections import Counter
        return [v for v, c in Counter(nums).items() if c == 1][0]
""",
        mistake_hints={"wrong": "Negative answers: after setting bits, if bit 31 is set subtract 2^32. And count bits with (x >> bit) & 1 in parentheses.",
                       "TLE": "32 passes over the list is fine. Make sure you don't call nums.count(x) for every x."},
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
    "bit-lone-value": dict(
        restate="""Every number in the list shows up twice, except one that shows up once. **In:** the list. **Out:** the lonely number, using only a constant amount of extra memory.

Tiny example: [7, 2, 7] -> 2.""",
        brute="""Count with a dict (or `Counter`) and return the value with count 1.

```python
class Solution:
    def lone_value(self, nums: List[int]) -> int:
        counts = Counter(nums)
        for value, count in counts.items():
            if count == 1:
                return value
```

That's O(n) time, but O(n) extra memory, which the problem forbids. Counting with `nums.count(x)` for each x avoids the dict but is O(n^2): 9 x 10^8 steps at the max size.""",
        insight="""**"Appears twice except one"** is the classic XOR signal from the lesson. XOR rules: `x ^ x == 0`, `x ^ 0 == x`, and order doesn't matter. So XOR-ing everything makes every pair cancel and leaves the lonely value, using one integer of memory. This is `xor_all` from the template.""",
        trace="""Example 1: nums = [5, 3, 6, 3, 5].

| x | x in binary | acc before | acc after |
| --- | --- | --- | --- |
| 5 | 101 | 000 | 101 (5) |
| 3 | 011 | 101 | 110 (6) |
| 6 | 110 | 110 | 000 (0) |
| 3 | 011 | 000 | 011 (3) |
| 5 | 101 | 011 | 110 (6) |

Return 6.""",
    ),
    "bit-count-ones": dict(
        restate="""Write the number in binary and count the 1s. **In:** a non-negative integer below 2^32. **Out:** how many 1 bits it has.

Tiny example: 5 is 101, so 2.""",
        brute="""`bin(n).count('1')`: convert to a binary string and count characters. Or check each of the 32 bits with `(n >> k) & 1`.

Both are O(32), already fast. The interview point is knowing how to do it with bit operators, and the neat trick that does one step per 1 bit instead of per bit.

Checking each of the 32 bits in code:

```python
class Solution:
    def count_ones(self, n: int) -> int:
        count = 0
        for k in range(32):  # check each of the 32 bits
            if (n >> k) & 1:
                count += 1
        return count
```""",
        insight="""The lesson's trick: **`n & (n - 1)` erases the lowest 1 bit.** Subtracting 1 flips the lowest 1 to 0 and the zeros below it to 1; ANDing with n wipes all of those. So the number of times you can do this before n is 0 is exactly the number of 1 bits.""",
        trace="""Example 1: n = 44 = 101100.

| step | n | n - 1 | n & (n - 1) | count |
| --- | --- | --- | --- | --- |
| 1 | 101100 | 101011 | 101000 | 1 |
| 2 | 101000 | 100111 | 100000 | 2 |
| 3 | 100000 | 011111 | 000000 | 3 |

n is 0. Return 3.""",
    ),
    "bit-ones-table": dict(
        restate="""For every number from 0 to n, count its 1 bits. **In:** n. **Out:** a list of n + 1 counts.

Tiny example: n = 3 -> 0 (0), 1 (1), 10 (1), 11 (2) -> [0, 1, 1, 2].""",
        brute="""Count each number separately: `[bin(i).count('1') for i in range(n + 1)]`.

Each count looks at about log2(n) bits, so O(n log n) total. That's fine in practice, but the problem asks for O(n): one O(1) step per number.

In code:

```python
class Solution:
    def ones_table(self, n: int) -> List[int]:
        out = []
        for i in range(n + 1):
            out.append(bin(i).count("1"))  # looks at every bit of i
        return out
```""",
        insight="""Reuse earlier answers (a tiny dynamic programming idea). `i >> 1` is i with its last bit chopped off, and it is smaller than i, so its count is already known. i has the same 1s as `i >> 1` plus its own last bit `i & 1`:

`ans[i] = ans[i >> 1] + (i & 1)`.""",
        trace="""Example 1: n = 5.

| i | binary | i >> 1 | ans[i >> 1] | i & 1 | ans[i] |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 | | | | 0 |
| 1 | 1 | 0 | 0 | 1 | 1 |
| 2 | 10 | 1 | 1 | 0 | 1 |
| 3 | 11 | 1 | 1 | 1 | 2 |
| 4 | 100 | 2 | 1 | 0 | 1 |
| 5 | 101 | 2 | 1 | 1 | 2 |

Return [0, 1, 1, 2, 1, 2].""",
    ),
    "bit-missing-id": dict(
        restate="""The numbers 0 to n should all be there, but one is missing. **In:** a list of n distinct numbers from 0..n. **Out:** the missing one.

Tiny example: [0, 2] (n = 2) -> 1.""",
        brute="""For each candidate v from 0 to n, check `v in nums`.

A list `in` check is O(n), so that's O(n^2): 10^8 steps at n = 10^4. A set fixes the speed but uses O(n) extra memory.

In code:

```python
class Solution:
    def lost_ticket(self, nums: List[int]) -> int:
        for v in range(len(nums) + 1):
            if v not in nums:  # O(n) search in a list
                return v
```""",
        insight="""Turn it into the lone-value problem: XOR together the full range 0..n **and** every value in the list. Every number that is present appears twice and cancels (`x ^ x == 0`); the missing number appears once and survives. `enumerate` gives indexes 0..n-1 for free, so start with n.""",
        trace="""Example 1: nums = [3, 0, 1], n = 3. Start acc = 3.

| i | x | acc ^ i ^ x | acc |
| --- | --- | --- | --- |
| 0 | 3 | 3 ^ 0 ^ 3 | 0 |
| 1 | 0 | 0 ^ 1 ^ 0 | 1 |
| 2 | 1 | 1 ^ 2 ^ 1 | 2 |

Return 2.""",
    ),
    "bit-flip-32": dict(
        restate="""Write the number as exactly 32 bits (with leading zeros), read the bits backward, and turn that back into a number. **In:** an integer from 0 to 2^32 - 1. **Out:** the mirrored number.

Tiny example: 1 is 31 zeros and a 1; mirrored it's a 1 followed by 31 zeros = 2^31.""",
        brute="""`int(format(n, '032b')[::-1], 2)`: make a 32-character string, reverse it, parse it.

That's O(32) and correct. Interviewers want the bit-operator version, which is also O(32) but shows you can move bits around.

In code:

```python
class Solution:
    def mirror_bits(self, n: int) -> int:
        bits = format(n, "032b")  # 32 characters of 0 and 1
        return int(bits[::-1], 2)  # reverse the text, read it as binary
```""",
        insight="""It's the same as reversing a decimal number (`rev = rev * 10 + x % 10`), but in base 2: **pop** the last bit with `n & 1`, **push** it onto the answer with `(ans << 1) | bit`, and drop it from n with `n >>= 1`. Do it exactly 32 times so leading zeros of n become trailing zeros of the answer.""",
        trace="""Example 2 on the low bits: n = 6 = ...0110.

| step | n & 1 | ans (binary) | n after >> 1 |
| --- | --- | --- | --- |
| 1 | 0 | 0 | 11 |
| 2 | 1 | 01 | 1 |
| 3 | 1 | 011 | 0 |
| 4 to 32 | 0 | 011 followed by 29 zeros | 0 |

The answer is 0110 followed by 28 zeros = 2^30 + 2^29 = 1610612736.""",
    ),
    "bit-binary-add": dict(
        restate="""Add two numbers written in binary, digit by digit. **In:** two strings of 0s and 1s. **Out:** their sum as a binary string.

Tiny example: "10" + "1" = "11".""",
        brute="""`bin(int(a, 2) + int(b, 2))[2:]`: convert, add, convert back.

In Python that's fine because ints are unbounded, but the problem forbids it: in other languages 10^4 binary digits overflow any built-in integer. Paper-style addition is O(n) anyway.

The shortcut in code (correct, but it breaks the rule):

```python
class Solution:
    def add_binary(self, a: str, b: str) -> str:
        total = int(a, 2) + int(b, 2)  # read both as binary numbers
        return bin(total)[2:]          # [2:] drops the "0b" at the front
```""",
        insight="""Grade-school addition with base 2. Walk both strings from the right, keeping a carry. A column adds up to 0, 1, 2 or 3: write `total % 2` and carry `total // 2`. Keep going while either string has digits left **or** the carry is 1. It's the same carry loop as the digit tools in Math & Geometry, just with 2 instead of 10.""",
        trace="""Example 1: a = "101", b = "11".

| column | a digit | b digit | carry in | total | write | carry out |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | 1 | 0 | 2 | 0 | 1 |
| 2 | 0 | 1 | 1 | 2 | 0 | 1 |
| 3 | 1 | - | 1 | 2 | 0 | 1 |
| 4 | - | - | 1 | 1 | 1 | 0 |

Digits written (lowest first): 0, 0, 0, 1. Reversed: "1000".""",
    ),
    "bit-add-no-plus": dict(
        restate="""Add two integers without using + or -. **In:** two integers (possibly negative). **Out:** their sum.

Tiny example: 2 and 3 -> 5.""",
        brute="""Count up one at a time with some other trick (like `len(range(...))` or incrementing with bit operators b times).

That's O(|b|) steps and dodges the point. The real question is: how does a computer add using only bit operations?

In code:

```python
class Solution:
    def add_without_plus(self, a: int, b: int) -> int:
        # ~a flips every bit, which equals -a - 1. So -~a is a plus one, and ~-a is a minus one.
        while b > 0:
            a = -~a
            b = ~-b
        while b < 0:
            a = ~-a
            b = -~b
        return a
```""",
        insight="""Adding two bits: the sum bit is **XOR** (1 + 1 gives 0 in that column) and the carry is **AND** (1 + 1 carries 1 to the next column). So:

- `a ^ b` = the sum ignoring carries.
- `(a & b) << 1` = the carries, moved one column left.

Add those two the same way, again and again, until the carry is 0.

**Python trap** (from the lesson): ints are unbounded and negatives have infinite 1s on the left, so with a negative number the carry marches left forever. Mask every step with `0xFFFFFFFF` to act like a 32-bit machine, then if bit 31 is set, turn the 32-bit pattern back into a negative Python int with `~(a ^ mask)`.""",
        trace="""Example 1: a = 5 (0101), b = 3 (0011).

| round | a | b | a ^ b | (a & b) << 1 |
| --- | --- | --- | --- | --- |
| 1 | 0101 | 0011 | 0110 | 0010 |
| 2 | 0110 | 0010 | 0100 | 0100 |
| 3 | 0100 | 0100 | 0000 | 1000 |
| 4 | 0000 | 1000 | 1000 | 0000 |

b is 0, a = 1000 = 8. Bit 31 is clear, so return 8.""",
    ),
    "bit-reverse-signed": dict(
        restate="""Reverse the digits of an integer, keeping its sign. If the result doesn't fit in a 32-bit signed integer, return 0. **In:** an integer. **Out:** the reversed integer or 0.

Tiny example: -12 -> -21. 1000000009 -> 9000000001 is too big -> 0.""",
        brute="""`int(str(abs(x))[::-1])` with the sign put back, then a range check.

That's O(digits), already optimal. The interview point is doing it with arithmetic and handling the sign and the 32-bit range correctly.

In code:

```python
class Solution:
    def reverse_digits(self, x: int) -> int:
        digits = str(abs(x))[::-1]
        value = int(digits)
        if x < 0:  # put the sign back
            value = -value
        if value < -2 ** 31 or value > 2 ** 31 - 1:  # doesn't fit in 32 bits
            return 0
        return value
```""",
        insight="""Use the digit tools: `% 10` for the last digit, `// 10` to drop it, `rev * 10 + digit` to build. Two traps:

1. Python's `%` on a negative number is not the last digit (`-7 % 10` is 3), so work with `abs(x)` and remember the sign.
2. Python ints never overflow, so the 32-bit limit must be checked by hand. In C or Java you'd check before each multiply; in Python one check at the end is fine (say so in the interview).""",
        trace="""Example 1: x = 4096. sign = 1.

| x | x % 10 | rev |
| --- | --- | --- |
| 4096 | 6 | 6 |
| 409 | 9 | 69 |
| 40 | 0 | 690 |
| 4 | 4 | 6904 |

rev = 6904, inside the 32-bit range. Return 6904.""",
    ),
    "bit-range-and": dict(
        restate="""AND together every whole number from left to right. **In:** two integers left <= right. **Out:** the AND of the whole range.

Tiny example: 4 & 5 = 100 & 101 = 100 = 4.""",
        brute="""```python
class Solution:
    def range_and(self, left: int, right: int) -> int:
        ans = left
        for v in range(left + 1, right + 1):
            ans &= v
        return ans
```

O(right - left). The range can hold about 2 x 10^9 numbers, far too many.

This code is correct and passes the examples, but the biggest hidden tests are too much for it, so Submit can time out. That is why the next steps look for a faster idea.""",
        insight="""AND keeps a bit only if **every** number has it. When you count from left to right, the low bits keep flipping: any position below the highest place where left and right differ hits a 0 somewhere. Only the **common binary prefix** of left and right survives.

So shift both right until they're equal (that's the common prefix), counting shifts, then shift back to fill the chopped positions with zeros.""",
        trace="""Example 1: left = 12 (1100), right = 15 (1111).

| shifts | left | right | equal? |
| --- | --- | --- | --- |
| 0 | 1100 | 1111 | no |
| 1 | 110 | 111 | no |
| 2 | 11 | 11 | yes |

Prefix 11 shifted back by 2: 1100 = 12.""",
    ),
    "bit-lone-among-triples": dict(
        restate="""Every value appears three times except one that appears once. **In:** the list. **Out:** the lonely value, using constant extra memory.

Tiny example: [2, 2, 3, 2] -> 3.""",
        brute="""Count with a dict and return the value with count 1: O(n) time but O(n) memory, which isn't allowed. XOR alone fails here: three copies of x XOR to x, not 0.

In code:

```python
class Solution:
    def lone_among_triples(self, nums: List[int]) -> int:
        counts = {}
        for x in nums:
            counts[x] = counts.get(x, 0) + 1
        for value, count in counts.items():
            if count == 1:
                return value
```""",
        insight="""Look at **one bit position at a time**. Count how many numbers have a 1 there. Each tripled value adds 0 or 3, so `count % 3` is exactly the lonely value's bit (0 or 1). Do this for all 32 positions and rebuild the number.

Negative numbers: Python's `>>` on negatives behaves like two's complement, so bit counting works. At the end, if bit 31 is set, the value is negative in 32-bit terms: subtract 2^32 (the lesson's `to_signed32` idea).""",
        trace="""Example 1: nums = [4, 9, 4, 4]. 4 = 0100, 9 = 1001.

| bit | how many have it | % 3 | set in ans? |
| --- | --- | --- | --- |
| 0 | 1 (only 9) | 1 | yes |
| 1 | 0 | 0 | no |
| 2 | 3 (the three 4s) | 0 | no |
| 3 | 1 (only 9) | 1 | yes |
| 4 to 31 | 0 | 0 | no |

ans = 1001 = 9. Bit 31 clear, return 9.""",
    ),
}

CHUNK_PARTS = {
    "bit-lone-value": [
        (3, "Signature, then `acc = 0`, because XOR with 0 changes nothing (like starting a sum at 0)."),
        (2, "XOR every value into `acc`. A value's twin flips the same bits back later, so pairs cancel no matter the order."),
        (1, "Only the value without a twin is left."),
    ],
    "bit-count-ones": [
        (3, "Signature, a counter, and a loop that runs while n still has any 1 bit (0 is falsy)."),
        (3, "Erase the lowest 1 bit with `n &= n - 1` and count it. Each pass removes exactly one 1 bit."),
        (1, "The number of passes is the number of 1 bits."),
    ],
    "bit-ones-table": [
        (3, "Signature, a list of n + 1 zeros (ans[0] = 0 is already right), and a loop from 1 up to n so smaller answers are ready first."),
        (2, "`i >> 1` drops i's last bit, giving a smaller number whose answer we have. Add i's last bit `(i & 1)`. The parentheses matter because + binds tighter than &."),
        (1, "The finished table."),
    ],
    "bit-missing-id": [
        (3, "Signature, then start with n = len(nums): the full range 0..n needs n included, and the indexes below only go up to n - 1."),
        (2, "XOR in each index i (from the full range) and each value x (present). Numbers that are present show up twice and cancel."),
        (1, "The missing number showed up only once, so it's what remains."),
    ],
    "bit-flip-32": [
        (3, "Signature, an empty answer, and exactly 32 rounds (one per bit, including leading zeros). `_` means we don't need the counter."),
        (3, "Shift the answer left to make room and drop n's last bit into the gap with OR. Then remove that bit from n with `>>= 1`."),
        (1, "n's bit 0 was shifted left 31 times and now sits at bit 31: the bits are mirrored."),
    ],
    "bit-binary-add": [
        (5, "Signature, pointers at the last (lowest) digit of each string, a carry, and a list for result digits (cheaper than growing a string)."),
        (2, "Keep going while either string has digits or a carry is waiting. Each column starts with the carry."),
        (3, "If `a` still has a digit here, add it and move left."),
        (3, "Same for `b`. The shorter string simply runs out first."),
        (2, "The column total is 0 to 3. Write `total % 2` and carry `total // 2`."),
        (1, "Digits were collected lowest first, so reverse and join them."),
    ],
    "bit-add-no-plus": [
        (5, "Signature, the 32-bit mask (32 ones), and both inputs cut down to 32-bit patterns, like a real CPU register."),
        (4, "While carries remain: the carries are columns where both have a 1, moved one column left (masked so they fall off bit 31 instead of growing forever). The sum without carries is XOR. Then add the carries in the next round."),
        (3, "If bit 31 (the sign bit) is set, the 32-bit pattern is a negative number: `~(a ^ mask)` converts it to Python's negative int. Otherwise it's already the right non-negative value."),
    ],
    "bit-reverse-signed": [
        (4, "Signature, remember the sign, work with the absolute value (Python's % on negatives would scramble digits), and start the reversed number at 0."),
        (1, "Loop while digits remain."),
        (3, "Append x's last digit to `rev` and drop it from x. Then restore the sign."),
        (1, "Check the signed 32-bit range by hand, since Python itself never overflows."),
        (3, "Out of range means return 0; otherwise the reversed number is the answer."),
    ],
    "bit-range-and": [
        (3, "Signature, a shift counter, and a loop while left and right still differ."),
        (4, "Chop the last bit off both and count it. Those low positions are 0 for some number in the range, so they can't survive the AND."),
        (1, "left is now the shared prefix. Shift it back; the chopped positions become zeros."),
    ],
    "bit-lone-among-triples": [
        (3, "Signature, the answer we'll build bit by bit, and a loop over the 32 bit positions."),
        (4, "Count how many numbers have a 1 at this position: shift the bit to the end and read it with `& 1`."),
        (2, "Tripled values add a multiple of 3. A remainder of 1 means the lonely value has this bit, so set it with OR."),
        (2, "If bit 31 is set, the 32-bit pattern is negative: subtract 2^32 to get Python's negative int."),
        (1, "The lonely value."),
    ],
}

GUIDED = {
    "bit-missing-id": [
        dict(kind="mcq", q="nums = [3, 0, 1], so n = 3. If you XOR 0, 1, 2, 3 together with 3, 0, 1, what's left?",
             options=["0", "2", "3", "6"],
             answer=1, explain="0, 1 and 3 each appear twice and cancel. 2 appears once."),
        dict(kind="mcq", q="Looping with `enumerate(nums)` gives indexes 0..n-1. Which number from the full range would be missing from the XOR?",
             options=["0", "n", "n - 1", "None"],
             answer=1, explain="Indexes stop at n - 1, so start acc at n to include it."),
        dict(kind="fill", q="Fill in the XOR loop.",
             code="acc = ___\nfor i, x in enumerate(nums):\n    acc ^= i ___ x",
             blanks=["len(nums)", "^"], explain="Start with n and XOR in each index and each value."),
    ],
    "bit-flip-32": [
        dict(kind="mcq", q="Reversing a decimal number uses `rev = rev * 10 + x % 10`. What's the base 2 version?",
             options=["ans = (ans << 1) | (n & 1)", "ans = ans * 10 + n % 2", "ans = ans >> 1", "ans = ans ^ n"],
             answer=0, explain="`<< 1` multiplies by 2 (makes room), and `| (n & 1)` drops n's last bit into the empty spot."),
        dict(kind="mcq", q="Why loop exactly 32 times instead of `while n`?",
             options=["Speed", "n's leading zeros must become trailing zeros in the answer; stopping early loses them", "Python requires it", "To avoid negative numbers"],
             answer=1, explain="For n = 1, `while n` would stop after one step with ans = 1, but the answer is 2^31."),
        dict(kind="fill", q="Fill in the loop.",
             code="for _ in range(32):\n    ans = (ans ___ 1) | (n & 1)\n    n ___ 1",
             blanks=["<<", ">>="], explain="Shift the answer left, add n's last bit, then shift n right."),
    ],
    "bit-binary-add": [
        dict(kind="mcq", q="A column has digits 1 and 1 and a carry of 1. What do you write and what do you carry?",
             options=["Write 1, carry 1", "Write 0, carry 1", "Write 3, carry 0", "Write 1, carry 0"],
             answer=0, explain="Total 3 = 11 in binary: write 3 % 2 = 1, carry 3 // 2 = 1."),
        dict(kind="mcq", q="Both strings are used up but carry is 1. What happens?",
             options=["Stop and ignore it", "Write one more digit, 1", "Write 0", "Return an error"],
             answer=1, explain="The loop condition includes `or carry` so the final carry becomes a leading 1."),
        dict(kind="fill", q="Fill in the column update.",
             code="out.append(str(total ___ 2))\ncarry = total ___ 2",
             blanks=["%", "//"], explain="The remainder is the digit, the integer quotient is the carry."),
    ],
    "bit-add-no-plus": [
        dict(kind="mcq", q="Adding single bits 1 + 1 gives binary 10. Which operators produce the sum bit and the carry bit?",
             options=["Sum = AND, carry = XOR", "Sum = XOR, carry = AND", "Sum = OR, carry = AND", "Sum = XOR, carry = OR"],
             answer=1, explain="1 ^ 1 = 0 is the column's digit, 1 & 1 = 1 is the carry into the next column."),
        dict(kind="mcq", q="Without a mask, what happens in Python with a = -1, b = 1?",
             options=["Returns 0 quickly", "The carry keeps moving left forever, because -1 has infinitely many 1 bits", "TypeError", "Returns -2"],
             answer=1, explain="Python ints are unbounded, so there's no top bit for the carry to fall off. Masking with 0xFFFFFFFF simulates 32 bits."),
        dict(kind="mcq", q="After masking, the result is 0xFFFFFFFD (bit 31 set). What value does it represent?",
             options=["4294967293", "-3", "3", "-4294967293"],
             answer=1, explain="In 32-bit two's complement, a set bit 31 means negative: 0xFFFFFFFD - 2^32 = -3. `~(a ^ mask)` performs that conversion."),
        dict(kind="fill", q="Fill in the loop body.",
             code="while b:\n    carry = ((a ___ b) << 1) & mask\n    a = (a ___ b) & mask\n    b = carry",
             blanks=["&", "^"], explain="Carries come from AND shifted left; the carry-free sum is XOR."),
    ],
    "bit-reverse-signed": [
        dict(kind="mcq", q="In Python, what is `-123 % 10`?",
             options=["-3", "3", "7", "Error"],
             answer=2, explain="Python's % takes the sign of the divisor, so -123 % 10 = 7. That's why we reverse abs(x) and reapply the sign."),
        dict(kind="mcq", q="Why does the code check the range at the end instead of before every multiply?",
             options=["Python ints never overflow, so the full value can be built safely and checked once", "It's a bug", "Multiplying is free", "The range check isn't needed"],
             answer=0, explain="In C or Java you'd need an early check to avoid overflow. Python can hold the big number, so one check is enough."),
        dict(kind="fill", q="Fill in the range check.",
             code="if rev < ___ or rev > 2**31 - 1:\n    return 0",
             blanks=["-2**31|-(2**31)|-2147483648"], explain="The signed 32-bit range is [-2^31, 2^31 - 1]."),
    ],
    "bit-range-and": [
        dict(kind="mcq", q="left = 6 (110), right = 9 (1001). Counting 6, 7, 8, 9, does any bit stay 1 in all of them?",
             options=["Yes, bit 1", "Yes, bit 3", "No, the answer is 0", "Yes, bit 0"],
             answer=2, explain="Crossing from 7 (0111) to 8 (1000) flips every low bit, and 6 and 7 don't have bit 3. Nothing survives."),
        dict(kind="mcq", q="Which bits of the answer can be 1?",
             options=["Any bit set in left", "Only the bits in the shared binary prefix of left and right", "Only bit 0", "Any bit set in right"],
             answer=1, explain="Below the first position where left and right differ, every bit takes the value 0 at some point in the range."),
        dict(kind="fill", q="Fill in the prefix loop and the return.",
             code="while left != right:\n    left >>= 1\n    right >>= 1\n    shifts += 1\nreturn left ___ shifts",
             blanks=["<<"], explain="Shift the common prefix back into place; the low bits are zeros."),
    ],
    "bit-lone-among-triples": [
        dict(kind="mcq", q="Why doesn't XOR-ing everything work when the others appear three times?",
             options=["XOR is too slow", "x ^ x ^ x equals x, not 0, so the triples don't cancel", "XOR doesn't work on negatives", "It does work"],
             answer=1, explain="Two copies cancel, the third remains. You'd get the XOR of all distinct values."),
        dict(kind="mcq", q="At some bit position, 7 numbers have a 1. Every value except one appears three times. Does the lonely value have this bit?",
             options=["Yes, because 7 % 3 = 1", "No, because 7 is odd", "Can't tell", "Yes, because 7 > 3"],
             answer=0, explain="Tripled values contribute 0 or 3 each, so the leftover after % 3 belongs to the lonely value."),
        dict(kind="fill", q="Fill in the bit count and the set step.",
             code="for x in nums:\n    ones += (x ___ bit) & 1\nif ones % 3:\n    ans ___ 1 << bit",
             blanks=[">>", "|="], explain="Shift the bit to the end and read it; if the count isn't a multiple of 3, set that bit in the answer."),
    ],
}

for _p in PROBLEMS:
    _p["learn"] = dict(LEARN[_p["id"]], chunks=_chunks(_p["solution"], CHUNK_PARTS[_p["id"]]))
    if not _p.get("guided"):
        _p["guided"] = GUIDED[_p["id"]]
