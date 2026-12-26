window.BANK = (window.BANK || []).concat(
[
  {
    "id": "np-reshape-quarters",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Easy",
    "topic": "Creating and reshaping",
    "title": "Quarterly totals from monthly fees",
    "prompt": [
      "`monthly` is a flat list of fee revenue, one number per month, covering whole years in order (January of year 1 first). Its length is always a multiple of 12.",
      "",
      "Return a NumPy array of shape `(n_years, 4)` where row `i` holds the four quarterly totals of year `i` (Q1 = Jan to Mar, Q2 = Apr to Jun, and so on). Do it with `reshape`, not a loop.",
      "",
      "```",
      "quarterly_totals([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12])",
      "# array([[ 6., 15., 24., 33.]])",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def quarterly_totals(monthly):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def quarterly_totals(monthly):",
      "    arr = np.asarray(monthly, dtype=float)",
      "    return arr.reshape(-1, 4, 3).sum(axis=2)",
      ""
    ],
    "tests": [
      {
        "name": "One year",
        "setup": "m = list(range(1, 13))",
        "expr": "quarterly_totals(m).tolist()",
        "expect": "[[6.0, 15.0, 24.0, 33.0]]"
      },
      {
        "name": "Shape for two years",
        "setup": "m = [10.0] * 24",
        "expr": "tuple(int(d) for d in quarterly_totals(m).shape)",
        "expect": "(2, 4)"
      },
      {
        "name": "Two years of values",
        "setup": "m = [10.0] * 12 + list(range(12))",
        "expr": "quarterly_totals(m).tolist()",
        "expect": "[[30.0, 30.0, 30.0, 30.0], [3.0, 12.0, 21.0, 30.0]]"
      },
      {
        "name": "Works on a NumPy input",
        "setup": "m = np.arange(36, dtype=float)",
        "expr": "quarterly_totals(m)[2].tolist()",
        "expect": "[75.0, 84.0, 93.0, 102.0]"
      },
      {
        "name": "Zeros and refunds",
        "setup": "m = [0, 0, 0, 5, -5, 0, 100, 0, -40, 0, 0, 0]",
        "expr": "quarterly_totals(m).tolist()",
        "expect": "[[0.0, 0.0, 60.0, 0.0]]"
      },
      {
        "name": "Grand total preserved",
        "setup": "m = [1.5] * 36",
        "expr": "round(float(quarterly_totals(m).sum()), 4)",
        "expect": "54.0"
      }
    ],
    "approach": [
      "Months are stored year by year, so reshape to (n_years, 12) gives one row per year.",
      "Go one step further: reshape to (n_years, 4, 3) so the last axis holds the three months of a quarter.",
      "Sum over axis=2 to collapse each quarter. The result has shape (n_years, 4), and no Python loop is needed.",
      "Use -1 for the year count so NumPy works it out from the length."
    ],
    "walkthrough": [
      "`np.asarray(monthly, dtype=float)`: turns a list (or array) into a float array without copying when it is already one.",
      "`arr.reshape(-1, 4, 3)`: row-major order means each run of 3 months becomes one quarter, each run of 4 quarters one year.",
      "`.sum(axis=2)`: adds the three months inside each quarter, leaving shape (n_years, 4)."
    ],
    "mistakes": [
      "Reshaping to (4, -1) or (-1, 3, 4): the numbers fit, but months get grouped into the wrong quarters.",
      "Summing over axis=1 instead of axis=2, which adds the same month across quarters.",
      "Hard-coding one year, so a 24 month input crashes or gets truncated.",
      "Returning a list of lists built with a for loop; the point is to let reshape do the grouping."
    ]
  },
  {
    "id": "np-boolean-mask",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Easy",
    "topic": "Boolean masks",
    "title": "Large withdrawals",
    "prompt": [
      "`amounts` is a NumPy array of account activity: positive values are deposits and negative values are withdrawals.",
      "",
      "Return a NumPy array of the **withdrawals** whose size is at least `limit`, written as positive numbers, in their original order. Use a boolean mask, not a loop.",
      "",
      "```",
      "amounts = np.array([500.0, -120.0, -800.0, 75.0, -300.0])",
      "large_withdrawals(amounts, 300)",
      "# array([800., 300.])",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def large_withdrawals(amounts, limit):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def large_withdrawals(amounts, limit):",
      "    amounts = np.asarray(amounts, dtype=float)",
      "    mask = (amounts < 0) & (-amounts >= limit)",
      "    return -amounts[mask]",
      ""
    ],
    "tests": [
      {
        "name": "Example",
        "setup": "a = np.array([500.0, -120.0, -800.0, 75.0, -300.0])",
        "expr": "large_withdrawals(a, 300).tolist()",
        "expect": "[800.0, 300.0]"
      },
      {
        "name": "Boundary is included",
        "setup": "a = np.array([-300.0, -299.99, -300.01])",
        "expr": "large_withdrawals(a, 300).tolist()",
        "expect": "[300.0, 300.01]"
      },
      {
        "name": "Big deposits are not withdrawals",
        "setup": "a = np.array([5000.0, -50.0, 2500.0])",
        "expr": "large_withdrawals(a, 100).tolist()",
        "expect": "[]"
      },
      {
        "name": "Limit of zero keeps every withdrawal",
        "setup": "a = np.array([10.0, -1.0, 0.0, -2.5])",
        "expr": "large_withdrawals(a, 0).tolist()",
        "expect": "[1.0, 2.5]"
      },
      {
        "name": "Count of flagged rows",
        "setup": "a = np.array([-1000.0, -2000.0, 3000.0, -999.0, -1000.0])",
        "expr": "int(large_withdrawals(a, 1000).size)",
        "expect": "3"
      },
      {
        "name": "Input is not changed",
        "setup": "a = np.array([-400.0, 100.0]); r = large_withdrawals(a, 100)",
        "expr": "(a.tolist(), r.tolist())",
        "expect": "([-400.0, 100.0], [400.0])"
      }
    ],
    "approach": [
      "Build two boolean arrays of the same shape as amounts and combine them with &.",
      "Indexing with a boolean mask returns only the True positions, in order, as a new 1D array.",
      "Negate the selected values so they come out positive. Everything is vectorized: one pass over the array, no Python loop."
    ],
    "walkthrough": [
      "`(amounts < 0)`: True where the row is a withdrawal.",
      "`(-amounts >= limit)`: True where the withdrawal is big enough. For deposits this is False because -amounts is negative.",
      "`&`: elementwise and. Each condition needs its own parentheses because & binds tighter than comparisons.",
      "`-amounts[mask]`: select the flagged rows and flip the sign. This makes a new array, so the input is untouched."
    ],
    "mistakes": [
      "Using `and` instead of `&`, which raises 'truth value of an array is ambiguous'.",
      "Writing `amounts < -limit` without the parentheses around each comparison when combining masks.",
      "Using np.abs(amounts) >= limit alone, which also flags large deposits.",
      "Changing amounts in place (for example amounts *= -1), which corrupts the caller's data."
    ]
  },
  {
    "id": "np-where-fees",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Easy",
    "topic": "np.where",
    "title": "Month end interest and overdraft fees",
    "prompt": [
      "`balances` is a NumPy array of account balances at month end. Apply this rule to every account at once:",
      "",
      "- If the balance is **negative**, subtract a flat `fee`.",
      "- Otherwise, add interest: `balance * (1 + rate)`.",
      "",
      "Return the new balances as a float array rounded to 2 decimals. Use `np.where`, not a loop.",
      "",
      "```",
      "month_end(np.array([1000.0, -50.0, 0.0]), fee=35, rate=0.01)",
      "# array([1010.,  -85.,    0.])",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def month_end(balances, fee, rate):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def month_end(balances, fee, rate):",
      "    b = np.asarray(balances, dtype=float)",
      "    return np.round(np.where(b < 0, b - fee, b * (1 + rate)), 2)",
      ""
    ],
    "tests": [
      {
        "name": "Example",
        "setup": "b = np.array([1000.0, -50.0, 0.0])",
        "expr": "month_end(b, 35, 0.01).tolist()",
        "expect": "[1010.0, -85.0, 0.0]"
      },
      {
        "name": "Zero balance earns no fee",
        "setup": "b = np.array([0.0, 0.0])",
        "expr": "month_end(b, 25, 0.05).tolist()",
        "expect": "[0.0, 0.0]"
      },
      {
        "name": "Rounding to cents",
        "setup": "b = np.array([123.45, -0.01])",
        "expr": "month_end(b, 10, 0.0125).tolist()",
        "expect": "[124.99, -10.01]"
      },
      {
        "name": "All overdrawn",
        "setup": "b = np.array([-1.0, -200.0, -35.5])",
        "expr": "month_end(b, 35, 0.02).tolist()",
        "expect": "[-36.0, -235.0, -70.5]"
      },
      {
        "name": "Integer input",
        "setup": "b = np.array([100, -100])",
        "expr": "month_end(b, 30, 0.1).tolist()",
        "expect": "[110.0, -130.0]"
      },
      {
        "name": "2D array keeps its shape",
        "setup": "b = np.array([[500.0, -20.0], [-5.0, 80.0]])",
        "expr": "month_end(b, 15, 0.02).tolist()",
        "expect": "[[510.0, -35.0], [-20.0, 81.6]]"
      }
    ],
    "approach": [
      "np.where(condition, a, b) picks from a where the condition is True and from b elsewhere, elementwise.",
      "Both branches are computed for every element as whole arrays, then combined, so the output has the same shape as balances (1D or 2D).",
      "Round once at the end with np.round(..., 2)."
    ],
    "walkthrough": [
      "`b = np.asarray(balances, dtype=float)`: makes integer input float so interest is not truncated.",
      "`b < 0`: a boolean array marking overdrawn accounts.",
      "`np.where(b < 0, b - fee, b * (1 + rate))`: overdrawn accounts get the fee, the rest get interest.",
      "`np.round(..., 2)`: round to cents."
    ],
    "mistakes": [
      "Using `b <= 0`, which charges an overdraft fee to an empty account.",
      "Looping with if/else over each element; it works but is slow and misses the point.",
      "Writing `b * rate` instead of `b * (1 + rate)`, which returns only the interest.",
      "Forgetting to round, so 81.6 comes back as 81.60000000000001."
    ]
  },
  {
    "id": "np-standardize",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Medium",
    "topic": "Broadcasting",
    "title": "Standardize credit features",
    "prompt": [
      "`X` is a 2D NumPy array: one row per applicant, one column per feature (income, debt, credit age, ...). Standardize **each column**: subtract that column's mean and divide by that column's standard deviation (population std, `ddof=0`).",
      "",
      "If a column is constant (std of 0), its standardized values should all be `0.0` instead of NaN. Return a float array with the same shape as `X`, and do not use a loop over columns.",
      "",
      "```",
      "X = np.array([[1.0, 10.0], [2.0, 10.0], [3.0, 10.0]])",
      "standardize(X)",
      "# array([[-1.2247,  0.    ],",
      "#        [ 0.    ,  0.    ],",
      "#        [ 1.2247,  0.    ]])",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def standardize(X):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def standardize(X):",
      "    X = np.asarray(X, dtype=float)",
      "    mean = X.mean(axis=0)",
      "    std = X.std(axis=0)",
      "    safe = np.where(std == 0, 1.0, std)",
      "    return (X - mean) / safe",
      ""
    ],
    "tests": [
      {
        "name": "Example",
        "setup": "X = np.array([[1.0, 10.0], [2.0, 10.0], [3.0, 10.0]])",
        "expr": "np.round(standardize(X), 4).tolist()",
        "expect": "[[-1.2247, 0.0], [0.0, 0.0], [1.2247, 0.0]]"
      },
      {
        "name": "Column means become 0",
        "setup": "X = np.array([[50000.0, 0.3], [72000.0, 0.1], [61000.0, 0.5], [90000.0, 0.2]])",
        "expr": "(bool(np.allclose(standardize(X).mean(axis=0), 0)), round(float(standardize(X)[0, 0]), 4))",
        "expect": "(True, -1.2355)"
      },
      {
        "name": "Column stds become 1",
        "setup": "X = np.array([[50000.0, 0.3], [72000.0, 0.1], [61000.0, 0.5], [90000.0, 0.2]])",
        "expr": "np.round(standardize(X).std(axis=0), 4).tolist()",
        "expect": "[1.0, 1.0]"
      },
      {
        "name": "Three columns",
        "setup": "X = np.array([[2.0, 4.0, 1.0], [4.0, 4.0, 3.0], [6.0, 4.0, 8.0], [8.0, 4.0, 0.0]])",
        "expr": "np.round(standardize(X), 4).tolist()",
        "expect": "[[-1.3416, 0.0, -0.6489], [-0.4472, 0.0, 0.0], [0.4472, 0.0, 1.6222], [1.3416, 0.0, -0.9733]]"
      },
      {
        "name": "Integer input, no NaN",
        "setup": "X = np.array([[1, 5], [1, 7]])",
        "expr": "np.round(standardize(X), 4).tolist()",
        "expect": "[[0.0, -1.0], [0.0, 1.0]]"
      },
      {
        "name": "Shape and input unchanged",
        "setup": "X = np.array([[1.0, 2.0], [3.0, 6.0], [5.0, 4.0]]); Z = standardize(X)",
        "expr": "(tuple(int(d) for d in Z.shape), X.tolist(), round(float(Z[0, 0]), 4))",
        "expect": "((3, 2), [[1.0, 2.0], [3.0, 6.0], [5.0, 4.0]], -1.2247)"
      }
    ],
    "approach": [
      "Column statistics come from reducing over axis=0: X.mean(axis=0) and X.std(axis=0) both have shape (n_features,).",
      "Broadcasting lines a shape (n_features,) array up with the last axis of an (n_rows, n_features) array, so X - mean subtracts each column's own mean from every row.",
      "Guard against division by zero by swapping std values of 0 for 1; the numerator is already 0 in a constant column.",
      "The whole thing is three vectorized lines with no loop over columns."
    ],
    "walkthrough": [
      "`mean = X.mean(axis=0)`: one mean per column, shape (n_features,).",
      "`std = X.std(axis=0)`: population standard deviation per column (NumPy's default ddof=0).",
      "`safe = np.where(std == 0, 1.0, std)`: replace zero stds so a constant column divides 0 by 1 instead of 0 by 0.",
      "`(X - mean) / safe`: broadcasting stretches the (n_features,) arrays across every row."
    ],
    "mistakes": [
      "Using axis=1, which standardizes each applicant across features instead of each feature across applicants.",
      "Using ddof=1 (sample std) when the question asks for population std, which shifts every value slightly.",
      "Letting a constant column turn into NaN from 0 / 0.",
      "Computing X.mean() with no axis, which gives one overall mean for the whole matrix.",
      "Writing X -= mean on the caller's array, which modifies the input in place."
    ]
  },
  {
    "id": "np-vectorize-growth",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Medium",
    "topic": "Vectorizing loops",
    "title": "Balance path without a loop",
    "prompt": [
      "A savings account starts at `start`. In month `i` it earns interest at `rates[i]`, and then the bank takes a management fee of `fee_pct` of the balance. In loop form:",
      "",
      "```",
      "balance = start",
      "path = []",
      "for r in rates:",
      "    balance = balance * (1 + r)",
      "    balance = balance * (1 - fee_pct)",
      "    path.append(balance)",
      "```",
      "",
      "Write `balance_path(start, rates, fee_pct)` that returns the same `path` as a NumPy float array rounded to 2 decimals, **without a Python loop**. If `rates` is empty, return an empty array.",
      "",
      "```",
      "balance_path(1000, [0.01, 0.02, -0.01], 0.0)",
      "# array([1010.  , 1030.2 , 1019.9 ])",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def balance_path(start, rates, fee_pct):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def balance_path(start, rates, fee_pct):",
      "    rates = np.asarray(rates, dtype=float)",
      "    factors = (1 + rates) * (1 - fee_pct)",
      "    return np.round(start * np.cumprod(factors), 2)",
      ""
    ],
    "tests": [
      {
        "name": "Example, no fee",
        "setup": "",
        "expr": "balance_path(1000, [0.01, 0.02, -0.01], 0.0).tolist()",
        "expect": "[1010.0, 1030.2, 1019.9]"
      },
      {
        "name": "Fee only",
        "setup": "",
        "expr": "balance_path(500, [0.0, 0.0, 0.0], 0.1).tolist()",
        "expect": "[450.0, 405.0, 364.5]"
      },
      {
        "name": "Interest and fee",
        "setup": "",
        "expr": "balance_path(1000, [0.05, 0.05], 0.01).tolist()",
        "expect": "[1039.5, 1080.56]"
      },
      {
        "name": "Matches the loop over 24 months",
        "setup": "rates = np.linspace(0.0, 0.023, 24)",
        "expr": "round(float(balance_path(2500, rates, 0.002)[-1]), 2)",
        "expect": "3133.36"
      },
      {
        "name": "Empty rates",
        "setup": "",
        "expr": "balance_path(1000, [], 0.01).tolist()",
        "expect": "[]"
      },
      {
        "name": "Length matches rates",
        "setup": "rates = np.full(12, 0.004)",
        "expr": "(int(balance_path(100, rates, 0.0).size), float(balance_path(100, rates, 0.0)[-1]))",
        "expect": "(12, 104.91)"
      }
    ],
    "approach": [
      "Each month multiplies the balance by the same kind of factor: (1 + rate) times (1 - fee_pct).",
      "Build all the factors at once as an array with the same shape as rates.",
      "The balance after month i is start times the product of the first i + 1 factors, which is exactly np.cumprod. This replaces the loop with one vectorized call.",
      "np.cumprod of an empty array is an empty array, so the edge case handles itself."
    ],
    "walkthrough": [
      "`rates = np.asarray(rates, dtype=float)`: works for lists, arrays and an empty list.",
      "`factors = (1 + rates) * (1 - fee_pct)`: one growth factor per month, computed elementwise.",
      "`np.cumprod(factors)`: running product, so entry i is factor 0 times factor 1 ... times factor i.",
      "`np.round(start * ..., 2)`: scale by the starting balance and round to cents."
    ],
    "mistakes": [
      "Using np.cumsum of the rates (simple interest) instead of a product (compound interest).",
      "Applying the fee as a subtraction of fee_pct * start every month instead of a share of the current balance.",
      "Rounding inside the loop logic each month, which can drift from the unrounded path the question describes.",
      "Returning only the final balance instead of the whole path."
    ]
  },
  {
    "id": "np-axis-aggregation",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Medium",
    "topic": "Aggregation by axis",
    "title": "Spending by customer and category",
    "prompt": [
      "`S` is a 2D NumPy array of card spend: one row per customer, one column per merchant category. Return a tuple of three plain Python lists:",
      "",
      "1. `row_totals`: total spend per customer.",
      "2. `col_totals`: total spend per category.",
      "3. `top_category`: for each customer, the column index of their largest category. On a tie, use the smallest index.",
      "",
      "```",
      "S = np.array([[120.0, 40.0, 300.0],",
      "              [ 80.0, 80.0,  10.0]])",
      "spend_summary(S)",
      "# ([460.0, 170.0], [200.0, 120.0, 310.0], [2, 0])",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def spend_summary(S):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def spend_summary(S):",
      "    S = np.asarray(S, dtype=float)",
      "    row_totals = S.sum(axis=1)",
      "    col_totals = S.sum(axis=0)",
      "    top_category = S.argmax(axis=1)",
      "    return row_totals.tolist(), col_totals.tolist(), top_category.tolist()",
      ""
    ],
    "tests": [
      {
        "name": "Example",
        "setup": "S = np.array([[120.0, 40.0, 300.0], [80.0, 80.0, 10.0]])",
        "expr": "spend_summary(S)",
        "expect": "([460.0, 170.0], [200.0, 120.0, 310.0], [2, 0])"
      },
      {
        "name": "Row totals",
        "setup": "S = np.array([[1.5, 2.5], [0.0, 0.0], [10.0, -4.0]])",
        "expr": "spend_summary(S)[0]",
        "expect": "[4.0, 0.0, 6.0]"
      },
      {
        "name": "Column totals",
        "setup": "S = np.array([[1.5, 2.5], [0.0, 0.0], [10.0, -4.0]])",
        "expr": "spend_summary(S)[1]",
        "expect": "[11.5, -1.5]"
      },
      {
        "name": "Ties go to the first column",
        "setup": "S = np.array([[5.0, 5.0, 5.0], [0.0, 7.0, 7.0], [1.0, 2.0, 3.0]])",
        "expr": "spend_summary(S)[2]",
        "expect": "[0, 1, 2]"
      },
      {
        "name": "Single customer",
        "setup": "S = np.array([[3.0, 9.0, 1.0, 9.5]])",
        "expr": "spend_summary(S)",
        "expect": "([22.5], [3.0, 9.0, 1.0, 9.5], [3])"
      },
      {
        "name": "Single category",
        "setup": "S = np.array([[4.0], [6.0]])",
        "expr": "spend_summary(S)",
        "expect": "([4.0, 6.0], [10.0], [0, 0])"
      }
    ],
    "approach": [
      "The axis you pass is the axis that disappears: axis=1 collapses columns (one value per row), axis=0 collapses rows (one value per column).",
      "For S of shape (n_customers, n_categories): sum(axis=1) has shape (n_customers,), sum(axis=0) has shape (n_categories,).",
      "argmax(axis=1) returns one index per row and already breaks ties by taking the first occurrence.",
      "Convert with .tolist() so the caller gets plain Python numbers. No loop over rows is needed."
    ],
    "walkthrough": [
      "`S.sum(axis=1)`: add across each row, giving each customer's total.",
      "`S.sum(axis=0)`: add down each column, giving each category's total.",
      "`S.argmax(axis=1)`: position of the largest value in each row; ties pick the lowest index.",
      "`.tolist()`: turn NumPy arrays into lists of Python floats and ints."
    ],
    "mistakes": [
      "Mixing up the axes, so row_totals has one value per category.",
      "Using S.max(axis=1), which returns the largest amount rather than its column index.",
      "Calling S.argmax() with no axis, which returns a single index into the flattened array.",
      "Returning NumPy arrays instead of lists, which compares differently from plain lists."
    ]
  },
  {
    "id": "np-moving-average",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Medium",
    "topic": "Moving average",
    "title": "Trailing average of daily balances",
    "prompt": [
      "`balances` is a 1D NumPy array of end of day balances. Return the **trailing moving average** with window `w`: entry `i` of the result is the mean of `balances[i : i + w]`. Only include full windows, so the result has length `len(balances) - w + 1`. If `w` is larger than the number of days, return an empty array.",
      "",
      "Round to 2 decimals. Use `np.convolve` or `np.cumsum`, not a loop.",
      "",
      "```",
      "moving_average(np.array([100.0, 200.0, 300.0, 400.0]), 2)",
      "# array([150., 250., 350.])",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def moving_average(balances, w):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def moving_average(balances, w):",
      "    x = np.asarray(balances, dtype=float)",
      "    if w > x.size:",
      "        return np.array([])",
      "    c = np.cumsum(np.concatenate(([0.0], x)))",
      "    return np.round((c[w:] - c[:-w]) / w, 2)",
      ""
    ],
    "tests": [
      {
        "name": "Example",
        "setup": "b = np.array([100.0, 200.0, 300.0, 400.0])",
        "expr": "moving_average(b, 2).tolist()",
        "expect": "[150.0, 250.0, 350.0]"
      },
      {
        "name": "Window of 3",
        "setup": "b = np.array([10.0, 20.0, 60.0, 0.0, 30.0])",
        "expr": "moving_average(b, 3).tolist()",
        "expect": "[30.0, 26.67, 30.0]"
      },
      {
        "name": "Window of 1 returns the data",
        "setup": "b = np.array([5.5, -2.0, 7.25])",
        "expr": "moving_average(b, 1).tolist()",
        "expect": "[5.5, -2.0, 7.25]"
      },
      {
        "name": "Window equals length",
        "setup": "b = np.array([1.0, 2.0, 3.0, 4.0])",
        "expr": "moving_average(b, 4).tolist()",
        "expect": "[2.5]"
      },
      {
        "name": "Window too large",
        "setup": "b = np.array([1.0, 2.0])",
        "expr": "moving_average(b, 5).tolist()",
        "expect": "[]"
      },
      {
        "name": "Length on 30 days",
        "setup": "b = np.arange(30, dtype=float)",
        "expr": "(int(moving_average(b, 7).size), float(moving_average(b, 7)[0]), float(moving_average(b, 7)[-1]))",
        "expect": "(24, 3.0, 26.0)"
      }
    ],
    "approach": [
      "A 'valid' moving average of window w over n points has n - w + 1 outputs.",
      "Cumsum trick: prepend a 0, take the running sum c, and then c[i + w] - c[i] is the sum of the window starting at i. Slicing c[w:] - c[:-w] does every window at once.",
      "Equivalent: np.convolve(x, np.ones(w) / w, mode='valid').",
      "Handle w > n first, since the slices would otherwise give a negative length result."
    ],
    "walkthrough": [
      "`x = np.asarray(balances, dtype=float)`: float array so the division is exact.",
      "`if w > x.size: return np.array([])`: no full window exists.",
      "`c = np.cumsum(np.concatenate(([0.0], x)))`: running totals with a leading 0, length n + 1.",
      "`(c[w:] - c[:-w]) / w`: each difference is one window's sum, so this is n - w + 1 window means computed together.",
      "`np.round(..., 2)`: round to cents."
    ],
    "mistakes": [
      "Using np.convolve with the default mode='full', which returns n + w - 1 values including partial windows at both ends.",
      "Forgetting the leading 0 in the cumsum trick, which drops the first window.",
      "Using mode='same', which keeps length n by averaging partial windows.",
      "Off by one in the slice, such as c[w:] - c[:-w-1], which gives arrays of different lengths."
    ]
  },
  {
    "id": "np-pairwise-distance",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Hard",
    "topic": "Broadcasting",
    "title": "Nearest peer customer",
    "prompt": [
      "`X` is a 2D NumPy array with one row per customer and one column per (already scaled) feature. A fraud team wants each customer's closest peer.",
      "",
      "Write `nearest_peers(X)` that returns a tuple `(D, nearest)`:",
      "",
      "- `D`: the `(n, n)` matrix of Euclidean distances, where `D[i, j]` is the distance between rows `i` and `j`.",
      "- `nearest`: a 1D integer array where `nearest[i]` is the index of the closest **other** row to row `i` (never `i` itself). On a tie, use the smallest index.",
      "",
      "Assume `n >= 2`. Use broadcasting, not nested loops.",
      "",
      "```",
      "X = np.array([[0.0, 0.0], [3.0, 4.0], [1.0, 0.0]])",
      "D, nearest = nearest_peers(X)",
      "# D = [[0.    , 5.    , 1.    ],",
      "#      [5.    , 0.    , 4.4721],",
      "#      [1.    , 4.4721, 0.    ]]",
      "# nearest = [2, 2, 0]",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def nearest_peers(X):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def nearest_peers(X):",
      "    X = np.asarray(X, dtype=float)",
      "    diff = X[:, None, :] - X[None, :, :]",
      "    D = np.sqrt((diff ** 2).sum(axis=2))",
      "    masked = D.copy()",
      "    np.fill_diagonal(masked, np.inf)",
      "    nearest = masked.argmin(axis=1)",
      "    return D, nearest",
      ""
    ],
    "tests": [
      {
        "name": "Distance matrix",
        "setup": "X = np.array([[0.0, 0.0], [3.0, 4.0], [1.0, 0.0]])",
        "expr": "np.round(nearest_peers(X)[0], 4).tolist()",
        "expect": "[[0.0, 5.0, 1.0], [5.0, 0.0, 4.4721], [1.0, 4.4721, 0.0]]"
      },
      {
        "name": "Nearest peers",
        "setup": "X = np.array([[0.0, 0.0], [3.0, 4.0], [1.0, 0.0]])",
        "expr": "nearest_peers(X)[1].tolist()",
        "expect": "[2, 2, 0]"
      },
      {
        "name": "Never picks itself",
        "setup": "X = np.array([[1.0, 1.0], [10.0, 10.0]])",
        "expr": "nearest_peers(X)[1].tolist()",
        "expect": "[1, 0]"
      },
      {
        "name": "Duplicate customers",
        "setup": "X = np.array([[2.0, 2.0], [5.0, 5.0], [2.0, 2.0]])",
        "expr": "(nearest_peers(X)[1].tolist(), round(float(nearest_peers(X)[0][0, 2]), 4))",
        "expect": "([2, 0, 0], 0.0)"
      },
      {
        "name": "Ties use the smallest index",
        "setup": "X = np.array([[0.0], [-1.0], [1.0], [5.0]])",
        "expr": "nearest_peers(X)[1].tolist()",
        "expect": "[1, 0, 0, 2]"
      },
      {
        "name": "Three features, symmetric with zero diagonal",
        "setup": "X = np.array([[1.0, 2.0, 2.0], [0.0, 0.0, 0.0], [4.0, 6.0, 2.0], [1.0, 0.0, 0.0]])",
        "expr": "(np.round(nearest_peers(X)[0][0], 4).tolist(), bool(np.allclose(nearest_peers(X)[0], nearest_peers(X)[0].T)), float(np.trace(nearest_peers(X)[0])), nearest_peers(X)[1].tolist())",
        "expect": "([0.0, 3.0, 5.0, 2.8284], True, 0.0, [3, 3, 0, 1])"
      }
    ],
    "approach": [
      "Shapes drive the trick: X[:, None, :] has shape (n, 1, d) and X[None, :, :] has shape (1, n, d). Subtracting broadcasts to (n, n, d), every pair of rows at once.",
      "Square, sum over the feature axis (axis=2) and take the square root to get the (n, n) distance matrix, fully vectorized.",
      "To exclude self matches, copy D and set the diagonal to infinity before argmin(axis=1). argmin returns the first minimum, which gives the smallest index on ties.",
      "Memory is O(n * n * d). For large n, the identity |a - b|^2 = |a|^2 + |b|^2 - 2 a.b avoids the 3D array (clip tiny negatives to 0 before sqrt)."
    ],
    "walkthrough": [
      "`X[:, None, :] - X[None, :, :]`: broadcasting gives diff[i, j] = X[i] - X[j], shape (n, n, d).",
      "`np.sqrt((diff ** 2).sum(axis=2))`: squared differences summed over features, then the root, shape (n, n).",
      "`masked = D.copy()`: keep the returned D intact with zeros on its diagonal.",
      "`np.fill_diagonal(masked, np.inf)`: a row can never be its own nearest peer.",
      "`masked.argmin(axis=1)`: index of the smallest distance in each row; ties go to the lowest index."
    ],
    "mistakes": [
      "Forgetting to mask the diagonal, so every row reports itself (distance 0) as nearest.",
      "Filling the diagonal of D itself with inf and returning that D, so the distance matrix is wrong.",
      "Summing over the wrong axis (axis=0 or 1), which mixes customers instead of features.",
      "Using the dot product identity without clipping, so tiny negative values make np.sqrt return NaN.",
      "Writing a double for loop over i and j, which is O(n^2) Python iterations and far too slow for interview expectations."
    ]
  },
  {
    "id": "np-ml-train-scaler",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Medium",
    "topic": "ML from scratch",
    "title": "Scale train and test with train statistics",
    "prompt": [
      "Standardizing features is the classic place to leak test data into a model. Write `scale_train_test(X_train, X_test)` that standardizes **both** arrays using the column means and standard deviations of **`X_train` only** (population SD, NumPy's default `ddof=0`).",
      "",
      "- If a training column has SD 0 (a constant column), divide by 1 instead, so that column just becomes `x - mean`.",
      "- Return a tuple `(train_scaled, test_scaled)` of NumPy arrays, each rounded to 4 decimals.",
      "",
      "```",
      "X_train = np.array([[1.0, 10.0], [3.0, 30.0]])",
      "X_test  = np.array([[5.0, 20.0]])",
      "scale_train_test(X_train, X_test)",
      "# (array([[-1., -1.], [ 1.,  1.]]), array([[3., 0.]]))",
      "```",
      "Train means are 2 and 20, SDs are 1 and 10, so the test row becomes ((5 - 2) / 1, (20 - 20) / 10)."
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def scale_train_test(X_train, X_test):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def scale_train_test(X_train, X_test):",
      "    X_train = np.asarray(X_train, dtype=float)",
      "    X_test = np.asarray(X_test, dtype=float)",
      "    mean = X_train.mean(axis=0)               # learned from train only",
      "    std = X_train.std(axis=0)",
      "    std = np.where(std == 0, 1.0, std)        # constant column: avoid dividing by 0",
      "    return np.round((X_train - mean) / std, 4), np.round((X_test - mean) / std, 4)",
      ""
    ],
    "tests": [
      {
        "name": "Example",
        "setup": "Xtr = np.array([[1.0, 10.0], [3.0, 30.0]])\nXte = np.array([[5.0, 20.0]])",
        "expr": "[a.tolist() for a in scale_train_test(Xtr, Xte)]",
        "expect": "[[[-1.0, -1.0], [1.0, 1.0]], [[3.0, 0.0]]]"
      },
      {
        "name": "Test uses train statistics, not its own",
        "setup": "Xtr = np.array([[0.0], [2.0], [4.0]])\nXte = np.array([[10.0], [12.0]])",
        "expr": "scale_train_test(Xtr, Xte)[1].tolist()",
        "expect": "[[4.899], [6.1237]]"
      },
      {
        "name": "Constant training column",
        "setup": "Xtr = np.array([[7.0, 1.0], [7.0, 3.0]])\nXte = np.array([[9.0, 2.0]])",
        "expr": "[a.tolist() for a in scale_train_test(Xtr, Xte)]",
        "expect": "[[[0.0, -1.0], [0.0, 1.0]], [[2.0, 0.0]]]"
      },
      {
        "name": "Train columns end up mean 0, SD 1",
        "setup": "rng = np.random.default_rng(0)\nXtr = rng.normal(50, 8, size=(200, 3))\nXte = rng.normal(50, 8, size=(20, 3))\ntr, te = scale_train_test(Xtr, Xte)",
        "expr": "(bool(np.allclose(tr.mean(axis=0), 0, atol=1e-3)), bool(np.allclose(tr.std(axis=0), 1, atol=1e-3)), tr.shape, te.shape)",
        "expect": "(True, True, (200, 3), (20, 3))"
      },
      {
        "name": "Rounded to 4 decimals",
        "setup": "Xtr = np.array([[0.0], [3.0]])\nXte = np.array([[1.0]])",
        "expr": "scale_train_test(Xtr, Xte)[1].tolist()",
        "expect": "[[-0.3333]]"
      },
      {
        "name": "Accepts lists",
        "setup": "Xtr = [[1, 2], [3, 6]]\nXte = [[2, 4]]",
        "expr": "[a.tolist() for a in scale_train_test(Xtr, Xte)]",
        "expect": "[[[-1.0, -1.0], [1.0, 1.0]], [[0.0, 0.0]]]"
      }
    ],
    "approach": [
      "Fit once, apply twice: compute mean and SD on X_train with axis=0 (one value per column).",
      "Replace SD 0 with 1 before dividing, using np.where.",
      "Broadcasting does the rest: (n, d) minus (d,) subtracts the column means from every row."
    ],
    "walkthrough": [
      "`mean = X_train.mean(axis=0)`: one mean per column, from training data only.",
      "`std = X_train.std(axis=0)`: population SD (ddof=0), the same as scikit-learn's StandardScaler.",
      "`np.where(std == 0, 1.0, std)`: a constant column would otherwise give 0 / 0 = NaN.",
      "`(X_test - mean) / std`: the test set reuses the training numbers, exactly like `scaler.transform(X_test)`."
    ],
    "mistakes": [
      "Standardizing X_test with its own mean and SD (or fitting on train and test stacked together). That is leakage, and it also changes what a test value means.",
      "Using axis=1, which standardizes each row instead of each column.",
      "Forgetting the constant column, which fills that column with NaN.",
      "Using ddof=1 when the prompt asks for the population SD."
    ]
  },
  {
    "id": "np-ml-classification-metrics",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Easy",
    "topic": "ML from scratch",
    "title": "Precision, recall and F1 from 0/1 labels",
    "prompt": [
      "Write `binary_metrics(y_true, y_pred)` for 0/1 labels (1 = fraud). Return a dict with these keys:",
      "",
      "- `tp`, `fp`, `fn`, `tn`: counts as Python ints",
      "- `precision` = tp / (tp + fp), `recall` = tp / (tp + fn), `f1` = 2 x precision x recall / (precision + recall)",
      "",
      "Round the three rates to 4 decimals. When a denominator is 0 (nothing predicted positive, no actual positives, or precision + recall = 0), that rate is `0.0` instead of an error. Use NumPy, not a loop.",
      "",
      "```",
      "binary_metrics([1, 0, 1, 1, 0], [1, 1, 0, 1, 0])",
      "# {'tp': 2, 'fp': 1, 'fn': 1, 'tn': 1, 'precision': 0.6667, 'recall': 0.6667, 'f1': 0.6667}",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def binary_metrics(y_true, y_pred):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def binary_metrics(y_true, y_pred):",
      "    t = np.asarray(y_true) == 1",
      "    p = np.asarray(y_pred) == 1",
      "    tp = int((t & p).sum())",
      "    fp = int((~t & p).sum())",
      "    fn = int((t & ~p).sum())",
      "    tn = int((~t & ~p).sum())",
      "    precision = tp / (tp + fp) if tp + fp else 0.0",
      "    recall = tp / (tp + fn) if tp + fn else 0.0",
      "    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0",
      "    return {'tp': tp, 'fp': fp, 'fn': fn, 'tn': tn,",
      "            'precision': round(precision, 4), 'recall': round(recall, 4), 'f1': round(f1, 4)}",
      ""
    ],
    "tests": [
      {
        "name": "Example",
        "setup": "",
        "expr": "binary_metrics([1, 0, 1, 1, 0], [1, 1, 0, 1, 0])",
        "expect": "{'tp': 2, 'fp': 1, 'fn': 1, 'tn': 1, 'precision': 0.6667, 'recall': 0.6667, 'f1': 0.6667}"
      },
      {
        "name": "Nothing predicted positive",
        "setup": "",
        "expr": "binary_metrics([1, 0, 1, 0], [0, 0, 0, 0])",
        "expect": "{'tp': 0, 'fp': 0, 'fn': 2, 'tn': 2, 'precision': 0.0, 'recall': 0.0, 'f1': 0.0}"
      },
      {
        "name": "No actual positives",
        "setup": "",
        "expr": "binary_metrics([0, 0, 0], [1, 0, 0])",
        "expect": "{'tp': 0, 'fp': 1, 'fn': 0, 'tn': 2, 'precision': 0.0, 'recall': 0.0, 'f1': 0.0}"
      },
      {
        "name": "Perfect model",
        "setup": "",
        "expr": "binary_metrics(np.array([1, 0, 1, 0, 0]), np.array([1, 0, 1, 0, 0]))",
        "expect": "{'tp': 2, 'fp': 0, 'fn': 0, 'tn': 3, 'precision': 1.0, 'recall': 1.0, 'f1': 1.0}"
      },
      {
        "name": "Imbalanced: accuracy hides misses",
        "setup": "y = np.array([1] * 10 + [0] * 990)\np = np.zeros(1000, dtype=int)\np[:2] = 1\np[10:14] = 1",
        "expr": "binary_metrics(y, p)",
        "expect": "{'tp': 2, 'fp': 4, 'fn': 8, 'tn': 986, 'precision': 0.3333, 'recall': 0.2, 'f1': 0.25}"
      },
      {
        "name": "Counts are Python ints",
        "setup": "",
        "expr": "[type(v).__name__ for v in list(binary_metrics([1, 0], [1, 1]).values())[:4]]",
        "expect": "['int', 'int', 'int', 'int']"
      }
    ],
    "approach": [
      "Turn both arrays into booleans, then each cell of the confusion matrix is one mask: t & p, ~t & p, t & ~p, ~t & ~p.",
      "Summing a boolean mask counts the Trues.",
      "Guard every division: if the denominator is 0, the rate is 0.0."
    ],
    "walkthrough": [
      "`t = np.asarray(y_true) == 1`: a boolean array, True for actual positives.",
      "`tp = int((t & p).sum())`: predicted positive and actually positive. int() turns the NumPy integer into a plain int.",
      "`precision = tp / (tp + fp) if tp + fp else 0.0`: the zero-division rule from the prompt.",
      "`f1`: the harmonic mean of precision and recall, also guarded."
    ],
    "mistakes": [
      "Mixing up FP and FN: FP is predicted positive but actually negative.",
      "Dividing by zero when the model predicts no positives (this is common on rare-event data).",
      "Using `and` instead of `&` on arrays, which raises 'truth value of an array is ambiguous'.",
      "Averaging precision and recall instead of taking the harmonic mean for F1."
    ]
  },
  {
    "id": "np-ml-kmeans-step",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Medium",
    "topic": "ML from scratch",
    "title": "One step of k-means",
    "prompt": [
      "Implement one iteration of k-means. `X` has shape `(n, d)` and `centroids` has shape `(k, d)`. Write `kmeans_step(X, centroids)` that returns a tuple `(labels, new_centroids)`:",
      "",
      "1. **Assign:** each point gets the index of its nearest centroid by Euclidean distance. If two centroids are equally close, pick the **lower** index.",
      "2. **Update:** each new centroid is the mean of the points assigned to it. If a centroid gets **no** points, it keeps its old position.",
      "",
      "Return `labels` as a list of ints and `new_centroids` as a nested list, rounded to 4 decimals. No Python loop over the points (a loop over the k centroids is fine).",
      "",
      "```",
      "X = np.array([[0.0, 0.0], [0.0, 2.0], [10.0, 0.0], [10.0, 2.0]])",
      "C = np.array([[1.0, 1.0], [9.0, 1.0]])",
      "kmeans_step(X, C)",
      "# ([0, 0, 1, 1], [[0.0, 1.0], [10.0, 1.0]])",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def kmeans_step(X, centroids):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def kmeans_step(X, centroids):",
      "    X = np.asarray(X, dtype=float)",
      "    C = np.asarray(centroids, dtype=float)",
      "    d2 = ((X[:, None, :] - C[None, :, :]) ** 2).sum(axis=2)   # (n, k) squared distances",
      "    labels = d2.argmin(axis=1)                                  # argmin keeps the first (lowest) index on ties",
      "    new = C.copy()",
      "    for j in range(len(C)):",
      "        members = X[labels == j]",
      "        if len(members):",
      "            new[j] = members.mean(axis=0)",
      "    return labels.tolist(), np.round(new, 4).tolist()",
      ""
    ],
    "tests": [
      {
        "name": "Example",
        "setup": "X = np.array([[0.0, 0.0], [0.0, 2.0], [10.0, 0.0], [10.0, 2.0]])\nC = np.array([[1.0, 1.0], [9.0, 1.0]])",
        "expr": "kmeans_step(X, C)",
        "expect": "([0, 0, 1, 1], [[0.0, 1.0], [10.0, 1.0]])"
      },
      {
        "name": "Tie goes to the lower index",
        "setup": "X = np.array([[5.0, 0.0], [0.0, 0.0]])\nC = np.array([[0.0, 0.0], [10.0, 0.0]])",
        "expr": "kmeans_step(X, C)",
        "expect": "([0, 0], [[2.5, 0.0], [10.0, 0.0]])"
      },
      {
        "name": "Empty cluster keeps its centroid",
        "setup": "X = np.array([[0.0], [1.0], [2.0]])\nC = np.array([[1.0], [50.0]])",
        "expr": "kmeans_step(X, C)",
        "expect": "([0, 0, 0], [[1.0], [50.0]])"
      },
      {
        "name": "Three clusters",
        "setup": "X = np.array([[1.0, 1.0], [1.5, 2.0], [8.0, 8.0], [9.0, 9.5], [0.5, 9.0], [1.0, 8.0]])\nC = np.array([[0.0, 0.0], [10.0, 10.0], [0.0, 10.0]])",
        "expr": "kmeans_step(X, C)",
        "expect": "([0, 0, 1, 1, 2, 2], [[1.25, 1.5], [8.5, 8.75], [0.75, 8.5]])"
      },
      {
        "name": "Means are rounded",
        "setup": "X = np.array([[0.0], [1.0], [1.0]])\nC = np.array([[0.0]])",
        "expr": "kmeans_step(X, C)",
        "expect": "([0, 0, 0], [[0.6667]])"
      },
      {
        "name": "Return types",
        "setup": "out = kmeans_step(np.array([[0.0, 0.0], [4.0, 4.0]]), np.array([[0.0, 0.0], [4.0, 4.0]]))",
        "expr": "(type(out[0][0]).__name__, type(out[1]).__name__, out)",
        "expect": "('int', 'list', ([0, 1], [[0.0, 0.0], [4.0, 4.0]]))"
      }
    ],
    "approach": [
      "Broadcast X to (n, 1, d) and the centroids to (1, k, d); subtracting gives every point-centroid difference at once, shape (n, k, d).",
      "Square and sum over the last axis to get an (n, k) distance table. Squared distance has the same nearest centroid as distance.",
      "argmin over axis=1 gives each point's cluster, and it returns the first index on ties.",
      "Update with a short loop over the k clusters, skipping empty ones."
    ],
    "walkthrough": [
      "`X[:, None, :] - C[None, :, :]`: shape (n, k, d), every point minus every centroid.",
      "`.sum(axis=2)`: squared Euclidean distance, shape (n, k).",
      "`d2.argmin(axis=1)`: nearest centroid per point; ties go to the lowest index.",
      "`members = X[labels == j]`: the points in cluster j; their mean is the new centroid unless there are none."
    ],
    "mistakes": [
      "Taking the mean of an empty cluster, which gives NaN (and a warning) instead of keeping the old centroid.",
      "Using argmax instead of argmin.",
      "Summing over the wrong axis and getting distances per coordinate instead of per centroid.",
      "In real work, running k-means on unscaled features, so the feature with the biggest numbers decides every distance. (Here the data is given as is.)"
    ]
  },
  {
    "id": "np-ml-least-squares",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Medium",
    "topic": "ML from scratch",
    "title": "Linear regression with least squares",
    "prompt": [
      "Fit a linear regression **with an intercept** by least squares. `X` has shape `(n, d)` and `y` has shape `(n,)`. Write `fit_linear(X, y)` that returns the weights as a list `[intercept, w1, ..., wd]`, rounded to 4 decimals.",
      "",
      "Add a column of ones to `X` for the intercept and solve with `np.linalg.lstsq(A, y, rcond=None)`. Don't invert `X.T @ X` yourself: that fails when two columns are identical, and `lstsq` doesn't.",
      "",
      "```",
      "X = np.array([[0.0], [1.0], [2.0], [3.0]])",
      "y = np.array([1.0, 3.0, 5.0, 7.0])",
      "fit_linear(X, y)",
      "# [1.0, 2.0]        (y = 1 + 2x)",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def fit_linear(X, y):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def fit_linear(X, y):",
      "    X = np.asarray(X, dtype=float)",
      "    y = np.asarray(y, dtype=float)",
      "    A = np.column_stack([np.ones(len(X)), X])        # intercept column first",
      "    w, *_ = np.linalg.lstsq(A, y, rcond=None)",
      "    return [round(float(v), 4) + 0.0 for v in w]     # + 0.0 turns -0.0 into 0.0",
      ""
    ],
    "tests": [
      {
        "name": "Example: y = 1 + 2x",
        "setup": "X = np.array([[0.0], [1.0], [2.0], [3.0]])\ny = np.array([1.0, 3.0, 5.0, 7.0])",
        "expr": "fit_linear(X, y)",
        "expect": "[1.0, 2.0]"
      },
      {
        "name": "Two features",
        "setup": "X = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0], [2.0, 3.0], [3.0, 1.0]])\ny = 4 + 2 * X[:, 0] - 1 * X[:, 1]",
        "expr": "fit_linear(X, y)",
        "expect": "[4.0, 2.0, -1.0]"
      },
      {
        "name": "Noisy points: best fit line",
        "setup": "X = np.array([[1.0], [2.0], [3.0], [4.0]])\ny = np.array([2.0, 3.0, 5.0, 6.0])",
        "expr": "fit_linear(X, y)",
        "expect": "[0.5, 1.4]"
      },
      {
        "name": "Flat data: zero slope",
        "setup": "X = np.array([[1.0], [2.0], [3.0]])\ny = np.array([5.0, 5.0, 5.0])",
        "expr": "fit_linear(X, y)",
        "expect": "[5.0, 0.0]"
      },
      {
        "name": "Duplicated column does not crash",
        "setup": "x = np.array([0.0, 1.0, 2.0, 3.0])\nX = np.column_stack([x, x])\ny = 1 + 2 * x",
        "expr": "fit_linear(X, y)",
        "expect": "[1.0, 1.0, 1.0]"
      },
      {
        "name": "Length is d + 1",
        "setup": "rng = np.random.default_rng(1)\nX = rng.normal(size=(30, 4))\ny = X @ np.array([1.0, -2.0, 0.5, 3.0]) + 7",
        "expr": "fit_linear(X, y)",
        "expect": "[7.0, 1.0, -2.0, 0.5, 3.0]"
      }
    ],
    "approach": [
      "Least squares picks the weights that minimize the sum of squared errors.",
      "The intercept is just a weight on a column of ones, so prepend that column with np.column_stack.",
      "np.linalg.lstsq returns (weights, residuals, rank, singular values); keep the first."
    ],
    "walkthrough": [
      "`A = np.column_stack([np.ones(len(X)), X])`: shape (n, d + 1), ones first so the intercept comes first.",
      "`w, *_ = np.linalg.lstsq(A, y, rcond=None)`: solves min ||A w - y||^2. With duplicated columns it returns the smallest-norm answer, splitting the weight evenly.",
      "`round(float(v), 4) + 0.0`: plain rounded floats; adding 0.0 cleans up a -0.0."
    ],
    "mistakes": [
      "Forgetting the intercept column, which forces the line through the origin.",
      "Using np.linalg.inv(X.T @ X): it fails or gives garbage when columns are collinear.",
      "Putting the ones column last, so the intercept ends up at the end of the list.",
      "Leaving out rcond=None, which triggers a FutureWarning in older NumPy versions."
    ]
  },
  {
    "id": "np-ml-log-loss",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Medium",
    "topic": "ML from scratch",
    "title": "Log loss with clipping",
    "prompt": [
      "Log loss (binary cross-entropy) is what logistic regression minimizes. For 0/1 labels `y` and predicted probabilities `p`:",
      "",
      "`loss = -mean( y * log(p) + (1 - y) * log(1 - p) )`",
      "",
      "Write `log_loss(y_true, p_pred, eps=1e-15)`. First **clip** the probabilities to `[eps, 1 - eps]` so that a confident wrong prediction (p = 0 for a real 1) gives a large but finite loss instead of infinity. Return a float rounded to 4 decimals.",
      "",
      "```",
      "log_loss([1, 0], [0.9, 0.1])",
      "# 0.1054       (both predictions are 90% confident and right: -ln 0.9)",
      "```"
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def log_loss(y_true, p_pred, eps=1e-15):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def log_loss(y_true, p_pred, eps=1e-15):",
      "    y = np.asarray(y_true, dtype=float)",
      "    p = np.clip(np.asarray(p_pred, dtype=float), eps, 1 - eps)",
      "    loss = -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))",
      "    return round(float(loss), 4)",
      ""
    ],
    "tests": [
      {
        "name": "Example",
        "setup": "",
        "expr": "log_loss([1, 0], [0.9, 0.1])",
        "expect": "0.1054"
      },
      {
        "name": "Coin-flip predictions cost ln 2",
        "setup": "",
        "expr": "log_loss([1, 0, 1, 0], [0.5, 0.5, 0.5, 0.5])",
        "expect": "0.6931"
      },
      {
        "name": "Confident and wrong is finite",
        "setup": "",
        "expr": "log_loss([1], [0.0])",
        "expect": "34.5388"
      },
      {
        "name": "Perfect predictions",
        "setup": "",
        "expr": "log_loss(np.array([1, 0, 1]), np.array([1.0, 0.0, 1.0]))",
        "expect": "0.0"
      },
      {
        "name": "Mixed predictions",
        "setup": "",
        "expr": "log_loss([1, 1, 0, 0], [0.8, 0.4, 0.3, 0.1])",
        "expect": "0.4004"
      },
      {
        "name": "Custom eps",
        "setup": "",
        "expr": "log_loss([1], [0.0], eps=0.01)",
        "expect": "4.6052"
      }
    ],
    "approach": [
      "Clip first with np.clip(p, eps, 1 - eps). That one line is what makes the function safe.",
      "Compute both terms for every row at once; y and 1 - y switch the right term on.",
      "Take the mean, then negate."
    ],
    "walkthrough": [
      "`np.clip(..., eps, 1 - eps)`: keeps log() away from 0.",
      "`y * np.log(p) + (1 - y) * np.log(1 - p)`: the log-likelihood of each row.",
      "`-np.mean(...)`: average negative log-likelihood. Lower is better; 0 is perfect."
    ],
    "mistakes": [
      "Not clipping, so p = 0 for a true 1 gives -inf, and 0 * log(0) gives nan.",
      "Forgetting the minus sign, so the loss comes out negative.",
      "Summing instead of averaging.",
      "Using np.log10 instead of the natural log."
    ]
  },
  {
    "id": "np-ml-kfold-indices",
    "section": "numpy",
    "type": "python",
    "packages": [
      "numpy"
    ],
    "difficulty": "Easy",
    "topic": "ML from scratch",
    "title": "k-fold cross-validation indices",
    "prompt": [
      "Write `kfold_indices(n, k)` that splits row indices `0 .. n-1` into `k` contiguous folds, in order and without shuffling (like scikit-learn's `KFold(n_splits=k)`). When `n` is not divisible by `k`, the **first** `n % k` folds get one extra row.",
      "",
      "Return a list of `k` pairs `[train, test]`, where `test` is that fold's indices and `train` is every other index, both sorted lists of ints.",
      "",
      "```",
      "kfold_indices(5, 2)",
      "# [[[3, 4], [0, 1, 2]], [[0, 1, 2], [3, 4]]]",
      "```",
      "Fold sizes are 3 and 2 because 5 % 2 = 1, so the first fold gets the extra row."
    ],
    "starter": [
      "import numpy as np",
      "",
      "",
      "def kfold_indices(n, k):",
      "    # Write your code here",
      "    pass",
      ""
    ],
    "solution": [
      "import numpy as np",
      "",
      "",
      "def kfold_indices(n, k):",
      "    idx = np.arange(n)",
      "    sizes = np.full(k, n // k)",
      "    sizes[: n % k] += 1                 # first n % k folds get one extra row",
      "    out, start = [], 0",
      "    for size in sizes:",
      "        test = idx[start:start + size]",
      "        train = np.concatenate([idx[:start], idx[start + size:]])",
      "        out.append([train.tolist(), test.tolist()])",
      "        start += size",
      "    return out",
      ""
    ],
    "tests": [
      {
        "name": "Example",
        "setup": "",
        "expr": "kfold_indices(5, 2)",
        "expect": "[[[3, 4], [0, 1, 2]], [[0, 1, 2], [3, 4]]]"
      },
      {
        "name": "Even split",
        "setup": "",
        "expr": "kfold_indices(6, 3)",
        "expect": "[[[2, 3, 4, 5], [0, 1]], [[0, 1, 4, 5], [2, 3]], [[0, 1, 2, 3], [4, 5]]]"
      },
      {
        "name": "Fold sizes with a remainder",
        "setup": "",
        "expr": "[len(test) for _, test in kfold_indices(10, 3)]",
        "expect": "[4, 3, 3]"
      },
      {
        "name": "Every index is tested exactly once",
        "setup": "folds = kfold_indices(23, 4)",
        "expr": "sorted(i for _, test in folds for i in test) == list(range(23))",
        "expect": "True"
      },
      {
        "name": "Train and test never overlap",
        "setup": "folds = kfold_indices(17, 5)",
        "expr": "all(not set(tr) & set(te) and len(tr) + len(te) == 17 for tr, te in folds)",
        "expect": "True"
      },
      {
        "name": "Leave one out (k = n)",
        "setup": "",
        "expr": "kfold_indices(3, 3)",
        "expect": "[[[1, 2], [0]], [[0, 2], [1]], [[0, 1], [2]]]"
      }
    ],
    "approach": [
      "Fold sizes: n // k each, plus 1 for the first n % k folds.",
      "Walk a start pointer through the indices; each fold's test block is idx[start:start + size].",
      "Train is everything before and after the block, joined with np.concatenate."
    ],
    "walkthrough": [
      "`sizes = np.full(k, n // k)` then `sizes[: n % k] += 1`: the sizes add up to n.",
      "`test = idx[start:start + size]`: one contiguous block.",
      "`train = np.concatenate([idx[:start], idx[start + size:]])`: all other rows, still sorted.",
      "`.tolist()`: plain Python ints for the output."
    ],
    "mistakes": [
      "Giving the extra rows to the last folds instead of the first (np.array_split and scikit-learn both put them first).",
      "Dropping the leftover n % k rows so some indices are never tested.",
      "Letting a test index appear in its own fold's train list (leakage across the split).",
      "Shuffling time-ordered data in real work: for time series use a forward-chaining split instead."
    ]
  }
]
);
