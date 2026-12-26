# pandas playground tasks (same tiny bank as the SQL playground) plus two more pandas lesson sections.
# The reference solutions run in the browser (Pyodide) to grade answers; the headless test checks they pass.
from lessons1 import L

P = lambda q, hint, sol: dict(q=q, hint=hint, solution=sol)
PD_TASKS = [
 P("Customers in Boston or Austin. Columns: name, city. Sort by name.",
   "Boolean mask with `.isin([...])`, then pick columns, then `sort_values`.",
   "result = (customers[customers.city.isin(['Boston', 'Austin'])]\n          [['name', 'city']]\n          .sort_values('name'))"),
 P("Loans per branch. Columns: branch, n_loans, total_amount. Sort by total_amount descending, then branch.",
   "`groupby('branch', as_index=False).agg(n_loans=('id', 'size'), total_amount=('amount', 'sum'))`, then sort on two columns with `ascending=[False, True]`.",
   "result = (loans.groupby('branch', as_index=False)\n          .agg(n_loans=('id', 'size'), total_amount=('amount', 'sum'))\n          .sort_values(['total_amount', 'branch'], ascending=[False, True]))"),
 P("Late rate per branch (a decimal from 0 to 1). Columns: branch, late_rate. Sort by late_rate descending, then branch.",
   "Make a True/False column with `loans.status.eq('late')`; the mean of True/False is the rate.",
   "result = (loans.assign(late=loans.status.eq('late'))\n          .groupby('branch', as_index=False)\n          .agg(late_rate=('late', 'mean'))\n          .sort_values(['late_rate', 'branch'], ascending=[False, True]))"),
 P("Every customer and how many accounts they have (0 if none). Columns: name, n_accounts. Sort by name.",
   "Left merge customers to accounts (`left_on='id', right_on='customer_id'`, `suffixes=('', '_acct')`), then count the account id: `count` skips NaN, `size` doesn't.",
   "m = customers.merge(accounts, left_on='id', right_on='customer_id', how='left', suffixes=('', '_acct'))\nresult = (m.groupby('name', as_index=False)\n          .agg(n_accounts=('id_acct', 'count'))\n          .sort_values('name'))"),
 P("Customers with no account at all. Column: name. Sort by name.",
   "`~customers.id.isin(accounts.customer_id)` is the pandas anti-join.",
   "result = customers[~customers.id.isin(accounts.customer_id)][['name']].sort_values('name')"),
 P("The single largest transaction per account; if two tie, keep the lower id. Columns: account_id, id, amount. Sort by account_id.",
   "Sort so the winner comes first in each account (amount descending, id ascending), then `drop_duplicates('account_id')` keeps the first row of each.",
   "result = (transactions.sort_values(['account_id', 'amount', 'id'], ascending=[True, False, True])\n          .drop_duplicates('account_id')\n          [['account_id', 'id', 'amount']])"),
 P("Running balance per account in date order. Columns: account_id, tx_date, amount, running. Sort by account_id, tx_date.",
   "Sort first, then `groupby('account_id')['amount'].cumsum()`. Grouped cumsum keeps the original rows (like a window function).",
   "t = transactions.sort_values(['account_id', 'tx_date'])\nt['running'] = t.groupby('account_id')['amount'].cumsum()\nresult = t[['account_id', 'tx_date', 'amount', 'running']]"),
 P("Each transaction's share of its account's total, as a decimal. Columns: id, account_id, share. Sort by id.",
   "`groupby('account_id')['amount'].transform('sum')` gives each row its account's total, same length as the table.",
   "t = transactions.copy()\nt['share'] = t.amount / t.groupby('account_id')['amount'].transform('sum')\nresult = t[['id', 'account_id', 'share']].sort_values('id')"),
 P("Total deposits (amount > 0) per month. Columns: month (like '2026-03'), deposits. Sort by month.",
   "Dates are text here, so `tx_date.str[:7]` is the month. (With real dates: `pd.to_datetime(...).dt.strftime('%Y-%m')`.)",
   "d = transactions[transactions.amount > 0]\nresult = (d.assign(month=d.tx_date.str[:7])\n          .groupby('month', as_index=False)\n          .agg(deposits=('amount', 'sum')))"),
]

L['pandas']['lesson']['sections'] += [
 dict(heading="4. groupby: agg vs transform vs filter", body="""Three things you can do after `groupby`, and they return different shapes:

| Method | Returns | Use it for | SQL twin |
|---|---|---|---|
| `.agg(...)` | one row per group | totals, counts, means | GROUP BY |
| `.transform('sum')` | one value per **original row** | share of group total, subtract the group mean | window function `SUM() OVER (PARTITION BY ...)` |
| `.filter(lambda g: ...)` | the original rows of groups that pass | keep groups with 2+ rows | HAVING (but rows, not groups) |

```python
g = transactions.groupby('account_id')['amount']
g.sum()                     # 5 rows, one per account
g.transform('sum')          # 11 rows, each with its account's total
g.cumsum()                  # 11 rows, running total within the account
g.rank(method='dense', ascending=False)   # DENSE_RANK within the account
transactions.groupby('account_id').filter(lambda x: len(x) >= 3)   # accounts with 3+ transactions
```

**Named aggregation** gives clean output columns: `.agg(total=('amount', 'sum'), n=('id', 'size'))`. Add `as_index=False` (or `.reset_index()`) so the group key is a normal column, which is what graders expect."""),
 dict(heading="5. Playground: the SQL bank, in pandas", body="""Same four tables as the SQL lesson, already loaded as DataFrames: `customers`, `accounts`, `transactions`, `loans` (and `pd`, `np`). Write code that sets a variable named `result` to your answer DataFrame, then press **Run and check**.

- The checker compares column names, row count, then values in order (numbers rounded to 2 decimals). The index is ignored unless it holds named group keys, so `reset_index()` habits are fine.
- The **first run downloads pandas** into your browser (about 10 to 30 seconds). After that it's quick.
- Doing the SQL playground task first and then the same task here is the fastest way to learn both.""", lab='pd-play'),
 dict(heading="6. Reshaping, dates and quick summaries", body="""**Long to wide and back:**
```python
# one row per (branch, status) -> one row per branch, one column per status
wide = loans.pivot_table(index='branch', columns='status', values='amount',
                         aggfunc='sum', fill_value=0).reset_index()
# wide -> long again
long = wide.melt(id_vars='branch', var_name='status', value_name='amount')
```
`pivot_table` aggregates duplicates (like GROUP BY plus SUM(CASE ...) per column); plain `pivot` raises an error if an (index, column) pair repeats. `pd.crosstab(df.a, df.b)` counts combinations.

**Dates:** convert first, then use the `.dt` accessor.
```python
t = transactions.assign(tx_date=pd.to_datetime(transactions.tx_date))
t['month'] = t.tx_date.dt.to_period('M')        # or .dt.strftime('%Y-%m')
t['weekday'] = t.tx_date.dt.day_name()
daily = t.set_index('tx_date').amount.resample('D').sum()   # fills missing days with 0
daily.rolling(7).mean()                         # 7-day moving average
t.tx_date.max() - t.tx_date.min()               # a Timedelta
```

**Quick summaries you'll reach for:** `df.value_counts('status', normalize=True)` (shares), `df.nlargest(3, 'amount')`, `df.describe()`, `df.amount.quantile([0.25, 0.5, 0.75])`, `pd.cut(df.amount, bins=[0, 10000, 20000, 50000])` for buckets.

**Combining tables:** `pd.concat([a, b], ignore_index=True)` stacks rows (UNION ALL). `DataFrame.append` was removed in pandas 2.0, so `concat` is the only way.

**Version notes:** pandas 3.0 turned on Copy-on-Write (chained assignment never modifies the original) and a dedicated string dtype for text columns. Code written with `.loc`, `assign` and method chains like the examples here behaves the same on 2.x and 3.x."""),
]
