# The SQL lesson: teaching text plus the playground database and challenges.
# build.py imports this after lessons2 and checks every reference query in sqlite3.
from lessons1 import L

# ---- Playground database: a tiny bank. Small on purpose so you can check answers by eye.
# It has NULLs, ties and customers with no rows elsewhere, because interviews test exactly those.
DB = [
 dict(name='customers', columns=[['id', 'INTEGER'], ['name', 'TEXT'], ['city', 'TEXT'], ['signup_date', 'TEXT']], rows=[
  [1, 'Ana', 'Boston', '2026-01-05'], [2, 'Ben', 'Austin', '2026-01-20'], [3, 'Cara', 'Boston', '2026-02-11'],
  [4, 'Dev', None, '2026-03-02'], [5, 'Eli', 'Austin', '2026-03-15'], [6, 'Fay', 'Denver', '2026-04-01']]),
 dict(name='accounts', columns=[['id', 'INTEGER'], ['customer_id', 'INTEGER'], ['type', 'TEXT'], ['balance', 'REAL']], rows=[
  [10, 1, 'checking', 1200], [11, 1, 'savings', 5000], [12, 2, 'checking', 300],
  [13, 3, 'checking', 800], [14, 3, 'savings', None], [15, 5, 'checking', 0]]),
 dict(name='transactions', columns=[['id', 'INTEGER'], ['account_id', 'INTEGER'], ['tx_date', 'TEXT'], ['amount', 'REAL']], rows=[
  [100, 10, '2026-03-01', 500], [101, 10, '2026-03-03', -200], [102, 10, '2026-04-02', 300],
  [103, 11, '2026-03-10', 1000], [104, 12, '2026-03-05', 300], [105, 12, '2026-04-07', -50],
  [106, 13, '2026-04-01', 800], [107, 13, '2026-04-02', 800], [108, 13, '2026-04-03', 200],
  [109, 15, '2026-05-01', 100], [110, 11, '2026-05-04', 1000]]),
 dict(name='loans', columns=[['id', 'INTEGER'], ['customer_id', 'INTEGER'], ['branch', 'TEXT'], ['amount', 'REAL'], ['status', 'TEXT']], rows=[
  [1, 1, 'Downtown', 20000, 'paid'], [2, 2, 'Downtown', 15000, 'late'], [3, 2, 'Uptown', 5000, 'paid'],
  [4, 3, 'Uptown', 30000, 'open'], [5, 5, 'Downtown', 15000, 'open'], [6, 6, 'Airport', 8000, 'late']]),
]

C = lambda q, hint, sol: dict(q=q, hint=hint, solution=sol)
SETS = {
 'basics': [
  C("Customers in Boston or Austin. Columns: name, city. Sort by name.",
    "WHERE city IN (...) is shorter than two ORs.",
    "SELECT name, city\nFROM customers\nWHERE city IN ('Boston', 'Austin')\nORDER BY name;"),
  C("Every loan with a size label. Columns: id, amount, size, where size is 'large' if amount >= 20000, 'medium' if amount >= 10000, otherwise 'small'. Sort by id.",
    "CASE WHEN checks conditions top to bottom and stops at the first true one, so put the biggest threshold first.",
    "SELECT id, amount,\n  CASE WHEN amount >= 20000 THEN 'large'\n       WHEN amount >= 10000 THEN 'medium'\n       ELSE 'small' END AS size\nFROM loans\nORDER BY id;"),
  C("Customers NOT in Boston, including customers whose city is unknown (NULL). Column: name. Sort by name.",
    "city <> 'Boston' is not true for a NULL city. Add OR city IS NULL.",
    "SELECT name\nFROM customers\nWHERE city <> 'Boston' OR city IS NULL\nORDER BY name;"),
  C("The 3 largest loans. Columns: id, amount. Largest first; if two amounts tie, lower id first.",
    "ORDER BY amount DESC, id, then LIMIT 3.",
    "SELECT id, amount\nFROM loans\nORDER BY amount DESC, id\nLIMIT 3;"),
 ],
 'joins': [
  C("Every customer and how many accounts they have (0 if none). Columns: name, n_accounts. Sort by name.",
    "LEFT JOIN keeps customers with no accounts. COUNT(a.id) counts only matches; COUNT(*) would give them 1.",
    "SELECT c.name, COUNT(a.id) AS n_accounts\nFROM customers c\nLEFT JOIN accounts a ON a.customer_id = c.id\nGROUP BY c.id, c.name\nORDER BY c.name;"),
  C("Customers with no account at all. Column: name. Sort by name.",
    "Anti-join: LEFT JOIN, then keep rows where the right side's id IS NULL.",
    "SELECT c.name\nFROM customers c\nLEFT JOIN accounts a ON a.customer_id = c.id\nWHERE a.id IS NULL\nORDER BY c.name;"),
  C("Every customer and their checking balance (NULL if they have no checking account). Columns: name, balance. Sort by name. All 6 customers must appear.",
    "If you put type = 'checking' in WHERE you lose customers. Put it in the ON clause.",
    "SELECT c.name, a.balance\nFROM customers c\nLEFT JOIN accounts a\n  ON a.customer_id = c.id AND a.type = 'checking'\nORDER BY c.name;"),
  C("Total deposits (transactions with amount > 0) per customer, only customers who made deposits. Columns: name, deposits. Largest first, ties by name.",
    "Three tables: customers -> accounts -> transactions. Filter amount > 0 in WHERE, then GROUP BY the customer.",
    "SELECT c.name, SUM(t.amount) AS deposits\nFROM customers c\nJOIN accounts a ON a.customer_id = c.id\nJOIN transactions t ON t.account_id = a.id\nWHERE t.amount > 0\nGROUP BY c.id, c.name\nORDER BY deposits DESC, c.name;"),
 ],
 'group': [
  C("Per branch: number of loans and total amount. Columns: branch, n_loans, total_amount. Sort by total_amount descending, then branch.",
    "GROUP BY branch with COUNT(*) and SUM(amount).",
    "SELECT branch, COUNT(*) AS n_loans, SUM(amount) AS total_amount\nFROM loans\nGROUP BY branch\nORDER BY total_amount DESC, branch;"),
  C("Branches with more than 1 loan, with how many of their loans are late. Columns: branch, n_loans, n_late. Sort by branch.",
    "Count late loans with SUM(CASE WHEN status = 'late' THEN 1 ELSE 0 END). Filter groups with HAVING.",
    "SELECT branch, COUNT(*) AS n_loans,\n       SUM(CASE WHEN status = 'late' THEN 1 ELSE 0 END) AS n_late\nFROM loans\nGROUP BY branch\nHAVING COUNT(*) > 1\nORDER BY branch;"),
  C("Late rate per branch as a decimal between 0 and 1. Columns: branch, late_rate. Sort by late_rate descending, then branch.",
    "AVG of a 1-or-0 column is a rate. THEN 1.0 (not 1) is a safe habit: SQL Server's AVG of whole numbers returns a whole number.",
    "SELECT branch,\n       AVG(CASE WHEN status = 'late' THEN 1.0 ELSE 0 END) AS late_rate\nFROM loans\nGROUP BY branch\nORDER BY late_rate DESC, branch;"),
  C("Average balance per account type, counting an unknown (NULL) balance as 0. Columns: type, avg_balance. Sort by type.",
    "AVG skips NULLs. COALESCE(balance, 0) turns NULL into 0 first. Compare with plain AVG(balance) to see the difference.",
    "SELECT type, AVG(COALESCE(balance, 0)) AS avg_balance\nFROM accounts\nGROUP BY type\nORDER BY type;"),
 ],
 'subq': [
  C("Loans larger than the average loan amount. Columns: id, amount. Sort by id.",
    "A subquery in WHERE: amount > (SELECT AVG(amount) FROM loans).",
    "SELECT id, amount\nFROM loans\nWHERE amount > (SELECT AVG(amount) FROM loans)\nORDER BY id;"),
  C("Customers whose total loan amount is over 15000, using a CTE. Columns: name, total. Sort by total descending, then name.",
    "WITH per_customer AS (SELECT customer_id, SUM(amount) AS total FROM loans GROUP BY customer_id), then join to customers.",
    "WITH per_customer AS (\n  SELECT customer_id, SUM(amount) AS total\n  FROM loans\n  GROUP BY customer_id\n)\nSELECT c.name, p.total\nFROM per_customer p\nJOIN customers c ON c.id = p.customer_id\nWHERE p.total > 15000\nORDER BY p.total DESC, c.name;"),
  C("Customers who have a checking account but no savings account. Column: name. Sort by name.",
    "EXISTS for 'has checking', NOT EXISTS for 'no savings'. Or GROUP BY customer with conditional sums in HAVING.",
    "SELECT c.name\nFROM customers c\nWHERE EXISTS (SELECT 1 FROM accounts a WHERE a.customer_id = c.id AND a.type = 'checking')\n  AND NOT EXISTS (SELECT 1 FROM accounts a WHERE a.customer_id = c.id AND a.type = 'savings')\nORDER BY c.name;"),
 ],
 'window': [
  C("Every transaction with its rank inside its account by amount (largest = 1, ties share a rank). Columns: id, account_id, amount, rnk. Sort by account_id, rnk, id.",
    "RANK() OVER (PARTITION BY account_id ORDER BY amount DESC).",
    "SELECT id, account_id, amount,\n       RANK() OVER (PARTITION BY account_id ORDER BY amount DESC) AS rnk\nFROM transactions\nORDER BY account_id, rnk, id;"),
  C("The single largest transaction per account; if two tie, keep the lower id. Columns: account_id, id, amount. Sort by account_id.",
    "ROW_NUMBER with ORDER BY amount DESC, id in a CTE, then WHERE rn = 1 outside it.",
    "WITH r AS (\n  SELECT account_id, id, amount,\n         ROW_NUMBER() OVER (PARTITION BY account_id ORDER BY amount DESC, id) AS rn\n  FROM transactions\n)\nSELECT account_id, id, amount\nFROM r\nWHERE rn = 1\nORDER BY account_id;"),
  C("Running balance per account in date order. Columns: account_id, tx_date, amount, running. Sort by account_id, tx_date.",
    "SUM(amount) OVER (PARTITION BY account_id ORDER BY tx_date).",
    "SELECT account_id, tx_date, amount,\n       SUM(amount) OVER (PARTITION BY account_id ORDER BY tx_date) AS running\nFROM transactions\nORDER BY account_id, tx_date;"),
  C("Change from the previous transaction in the same account (NULL for each account's first). Columns: id, account_id, amount, diff. Sort by account_id, tx_date.",
    "amount - LAG(amount) OVER (PARTITION BY account_id ORDER BY tx_date).",
    "SELECT id, account_id, amount,\n       amount - LAG(amount) OVER (PARTITION BY account_id ORDER BY tx_date) AS diff\nFROM transactions\nORDER BY account_id, tx_date;"),
 ],
 'classics': [
  C("The second highest distinct loan amount. One column: second_highest.",
    "The max of everything below the max. (Or DENSE_RANK = 2.)",
    "SELECT MAX(amount) AS second_highest\nFROM loans\nWHERE amount < (SELECT MAX(amount) FROM loans);"),
  C("Customers with more than one loan. Columns: name, n_loans. Sort by name.",
    "Duplicates pattern: GROUP BY the key, HAVING COUNT(*) > 1.",
    "SELECT c.name, COUNT(*) AS n_loans\nFROM loans l\nJOIN customers c ON c.id = l.customer_id\nGROUP BY c.id, c.name\nHAVING COUNT(*) > 1\nORDER BY c.name;"),
  C("Each branch's share of total loan amount, as a percent rounded to 1 decimal. Columns: branch, pct. Sort by pct descending.",
    "Group by branch, then divide by SUM(SUM(amount)) OVER () (the grand total), or by a subquery for the total. Multiply by 100.0.",
    "SELECT branch,\n       ROUND(100.0 * SUM(amount) / (SELECT SUM(amount) FROM loans), 1) AS pct\nFROM loans\nGROUP BY branch\nORDER BY pct DESC;"),
  C("Each customer's first transaction date (customers with transactions only). Columns: name, first_tx. Sort by first_tx, then name.",
    "Join customers, accounts and transactions, then MIN(tx_date) per customer.",
    "SELECT c.name, MIN(t.tx_date) AS first_tx\nFROM customers c\nJOIN accounts a ON a.customer_id = c.id\nJOIN transactions t ON t.account_id = a.id\nGROUP BY c.id, c.name\nORDER BY first_tx, c.name;"),
  C("Total deposits (amount > 0) per month. Columns: month (like '2026-03'), deposits. Sort by month.",
    "strftime('%Y-%m', tx_date) in SQLite. MySQL's DATE_FORMAT(tx_date, '%Y-%m') also works on this site.",
    "SELECT strftime('%Y-%m', tx_date) AS month, SUM(amount) AS deposits\nFROM transactions\nWHERE amount > 0\nGROUP BY month\nORDER BY month;"),
 ],
}
SQL_LAB = dict(tables=DB, sets=SETS)

S = lambda heading, body, lab=None: dict(heading=heading, body=body, **({'lab': 'sql-' + lab} if lab else {}))
L['sql']['lesson']['sections'] = [
 S("0. The practice database", """Every example and playground in this lesson uses the same tiny bank. Learn its shape once and the rest is easy:

| Table | One row is | Columns |
|---|---|---|
| customers | a person | id, name, city (Dev's is NULL), signup_date |
| accounts | a bank account | id, customer_id, type ('checking' / 'savings'), balance (one is NULL) |
| transactions | money in (+) or out (-) | id, account_id, tx_date, amount |
| loans | a loan | id, customer_id, branch, amount, status ('paid' / 'late' / 'open') |

Keys: `accounts.customer_id -> customers.id`, `transactions.account_id -> accounts.id`, `loans.customer_id -> customers.id`. Dev and Fay have no accounts; Dev has no loan.

**How to use the playgrounds:** click a table name to see its rows, read the task, write the query, press **Run and check** (or Cmd + Enter). It tells you exactly what is wrong: columns, row count, values or order. Try for 5 minutes before Hint, and 10 before Show solution."""),
 S("1. One table: SELECT, WHERE, ORDER BY, CASE", """A query describes the result you want, clause by clause:

```sql
SELECT name, city            -- which columns
FROM customers               -- which table
WHERE city = 'Boston'        -- which rows
ORDER BY name                -- in what order
LIMIT 10;                    -- how many
```

**WHERE tools:** `=  <>  <  >=`, `BETWEEN a AND b` (includes both ends), `IN ('Boston', 'Austin')`, `LIKE 'B%'` (`%` is any text, `_` is one character), `IS NULL` / `IS NOT NULL`.

**AND before OR.** `WHERE city = 'Boston' OR city = 'Austin' AND amount > 0` means Boston OR (Austin AND amount > 0). When you mix them, add parentheses.

**NULL means unknown.** Any comparison with NULL (`=`, `<>`, `>`) is unknown, and WHERE only keeps rows where the condition is true. So `city <> 'Boston'` silently drops Dev, whose city is NULL.

**CASE WHEN** builds a column from rules, checked top to bottom:
```sql
SELECT id, amount,
  CASE WHEN amount >= 20000 THEN 'large'
       WHEN amount >= 10000 THEN 'medium'
       ELSE 'small' END AS size
FROM loans;
```

**ORDER BY a DESC, b**: the second column breaks ties. Interview questions almost always specify a tie-break; if you skip it, a correct-looking answer gets marked wrong.""", 'basics'),
 S("2. Joins: combining tables", """A join lines up rows from two tables that match on a key.

| Join | Keeps |
|---|---|
| `JOIN` (inner) | only rows with a match on both sides |
| `LEFT JOIN` | every row of the left table; right-side columns are NULL when nothing matches |
| `RIGHT` / `FULL OUTER` | rarely needed; rewrite as LEFT (MySQL has no FULL) |
| self join | a table joined to itself, e.g. employee to their manager |

**Worked example.** `customers c LEFT JOIN accounts a ON a.customer_id = c.id` gives **8 rows**: Ana 2 (two accounts), Ben 1, Cara 2, Dev 1 (NULLs), Eli 1, Fay 1 (NULLs). The inner join gives 6: Dev and Fay vanish.

So: **a join can add rows** (one customer, many accounts) and **an inner join can drop rows**. Before you write a join, ask "what is one row of the result?"

**Anti-join ("customers with no ...")**: `LEFT JOIN ... WHERE right.id IS NULL`, or `WHERE NOT EXISTS (...)`.

**Trap 1, WHERE after LEFT JOIN:**
```sql
-- WRONG: Dev and Fay disappear (a.type is NULL for them)
SELECT c.name, a.balance FROM customers c
LEFT JOIN accounts a ON a.customer_id = c.id
WHERE a.type = 'checking';
-- RIGHT: filter the right table inside ON
LEFT JOIN accounts a ON a.customer_id = c.id AND a.type = 'checking'
```

**Trap 2, NOT IN with a NULL:** `WHERE id NOT IN (SELECT customer_id FROM x)` returns **no rows at all** if that subquery returns a NULL. NOT EXISTS doesn't have this problem.

**Trap 3, join then SUM:** joining loans and accounts to customers at the same time pairs every loan with every account, so sums double count. Aggregate each table first (in a CTE), then join.""", 'joins'),
 S("3. GROUP BY, HAVING and counting with CASE", """GROUP BY collapses rows into **one row per group**. Say the grain out loud: "one row per branch".

| Aggregate | Notes |
|---|---|
| `COUNT(*)` | rows, NULLs included |
| `COUNT(col)` | non-NULL values only |
| `COUNT(DISTINCT col)` | distinct non-NULL values |
| `SUM`, `AVG`, `MIN`, `MAX` | all skip NULLs |

Rules: every column in SELECT is either in GROUP BY or inside an aggregate. **WHERE filters rows before grouping; HAVING filters groups after.** The diagram shows the order SQL really runs in.

**Conditional aggregation** is the most useful trick in this lesson. A CASE inside SUM or AVG counts or rates any condition:
```sql
SELECT branch,
  COUNT(*) AS loans,
  SUM(CASE WHEN status = 'late' THEN 1 ELSE 0 END) AS late,
  AVG(CASE WHEN status = 'late' THEN 1.0 ELSE 0 END) AS late_rate
FROM loans
GROUP BY branch;
```
Result: Airport 1, 1, 1.0 / Downtown 3, 1, 0.33 / Uptown 2, 0, 0.0.

**Integer division:** in MySQL (what LeetCode runs, and a common HackerRank choice) and on this site, `1 / 3` is `0.3333`. In Postgres, SQL Server and plain SQLite it is `0`. Writing `1.0` or `100.0 *` is a habit that works everywhere.

**AVG and NULL:** account balances are 1200, 5000, 300, 800, NULL, 0. `AVG(balance)` = 7300 / 5 = 1460, but `AVG(COALESCE(balance, 0))` = 7300 / 6 = 1216.67. Which one is right depends on what NULL means; say it out loud in an interview.""", 'group'),
 S("4. Subqueries and CTEs", """A query can use another query's result.

- **Scalar subquery** (one value): `WHERE amount > (SELECT AVG(amount) FROM loans)`.
- **IN / EXISTS** (a list or a yes/no): `WHERE EXISTS (SELECT 1 FROM accounts a WHERE a.customer_id = c.id)`.
- **Correlated subquery**: refers to the outer row, so it runs once per row: loans above **their own branch's** average:
```sql
SELECT id, branch, amount FROM loans l
WHERE amount > (SELECT AVG(amount) FROM loans x WHERE x.branch = l.branch);
```
- **CTE** (`WITH name AS (...)`): a named step. Interviewers love CTEs because they can follow your thinking, and you can test each step alone.
```sql
WITH per_customer AS (
  SELECT customer_id, SUM(amount) AS total
  FROM loans GROUP BY customer_id
)
SELECT c.name, p.total
FROM per_customer p JOIN customers c ON c.id = p.customer_id
WHERE p.total > 15000
ORDER BY p.total DESC, c.name;
```
Result: Cara 30000, Ana 20000, Ben 20000 (Ben has two loans: 15000 + 5000). Eli's 15000 is not more than 15000.

**Default plan for anything hard:** one CTE per step (filter, aggregate, rank), then a short final SELECT.""", 'subq'),
 S("5. Window functions (the medium-question favorite)", """`func() OVER (PARTITION BY group ORDER BY col)` computes a value **for every row** without collapsing rows. GROUP BY gives one row per group; a window keeps all rows and adds a column. (MySQL has had window functions and CTEs since version 8.0, which is what LeetCode runs, so use them freely.)

**Ranking.** Account 13's transactions are 800, 800, 200:

| amount | ROW_NUMBER | RANK | DENSE_RANK |
|---|---|---|---|
| 800 | 1 | 1 | 1 |
| 800 | 2 | 1 | 1 |
| 200 | 3 | 3 | 2 |

Pick by what the question says about ties: "exactly one per group" is ROW_NUMBER with a tie-break; "ties share a rank" is RANK; "the Nth highest distinct value" is DENSE_RANK.

**Top N per group:** you can't use a window function in WHERE (WHERE runs first), so rank in a CTE and filter outside:
```sql
WITH r AS (
  SELECT *, RANK() OVER (PARTITION BY account_id ORDER BY amount DESC) AS rk
  FROM transactions
)
SELECT * FROM r WHERE rk <= 2;
```

**Running totals and previous values:**
- `SUM(amount) OVER (PARTITION BY account_id ORDER BY tx_date)`: running balance.
- `LAG(amount) OVER (PARTITION BY account_id ORDER BY tx_date)`: the previous row's value (NULL on the first). `LEAD` is the next one.
- `SUM(amount) OVER ()` with nothing inside: the grand total on every row, handy for percent of total.
- `AVG(amount) OVER (ORDER BY tx_date ROWS BETWEEN 2 PRECEDING AND CURRENT ROW)`: a 3-row moving average.

**Running total trap:** with `ORDER BY tx_date`, rows on the **same date** are added together at once. Add a tie-break (`ORDER BY tx_date, id`) if you need one row at a time.""", 'window'),
 S("6. Dates and text", """Dates stored as `'YYYY-MM-DD'` text sort and compare correctly as strings, so `tx_date >= '2026-04-01'` works.

| Need | MySQL (LeetCode) | SQLite | Postgres |
|---|---|---|---|
| year / month | `YEAR(d)`, `MONTH(d)` | `strftime('%Y', d)` | `EXTRACT(YEAR FROM d)` |
| month bucket | `DATE_FORMAT(d, '%Y-%m')` | `strftime('%Y-%m', d)` | `DATE_TRUNC('month', d)` |
| days between | `DATEDIFF(a, b)` | `julianday(a) - julianday(b)` | `a - b` |
| add a day | `DATE_ADD(d, INTERVAL 1 DAY)` | `date(d, '+1 day')` | `d + INTERVAL '1 day'` |

This site's SQL engine is SQLite with a MySQL layer on top: the MySQL column above works here (`YEAR`, `MONTH`, `DAY`, `DATE_FORMAT`, `DATEDIFF`, `DATE_ADD` / `DATE_SUB` with `INTERVAL`, `LAST_DAY`), and so do SQLite's `strftime` and `julianday`. Practice the MySQL forms: that is what LeetCode and most screens run.

**Date ranges:** prefer `d >= '2026-03-01' AND d < '2026-04-01'` over `BETWEEN '2026-03-01' AND '2026-03-31'`. On a timestamp column, `'2026-03-31 14:00'` is greater than `'2026-03-31'`, so BETWEEN silently drops the last day.

**Text:** `UPPER`, `LOWER`, `TRIM`, `LENGTH`, `SUBSTR(s, start, len)` (starts at 1, not 0), `REPLACE`, `LIKE`. Joining text: `CONCAT(a, b)` in MySQL, `a || b` in SQLite and Postgres."""),
 S("7. The interview classics", """Most SQL interview questions are one of these patterns in a costume. Learn to spot the signal.

| Signal in the question | Pattern |
|---|---|
| "second / Nth highest" | `MAX(x) WHERE x < (SELECT MAX(x) ...)` or DENSE_RANK = N |
| "duplicate", "more than once" | `GROUP BY key HAVING COUNT(*) > 1` |
| "top N per ..." | RANK / ROW_NUMBER in a CTE, filter outside |
| "never", "without", "no ..." | LEFT JOIN + IS NULL, or NOT EXISTS |
| "did A but not B" | EXISTS + NOT EXISTS, or conditional sums in HAVING |
| "rate", "percent", "share" | `AVG(CASE ...)`, or divide by `SUM(...) OVER ()`, times 100.0 |
| "first / latest per user" | `MIN(date)` per user, or ROW_NUMBER = 1 |
| "previous", "change", "growth" | LAG |
| "consecutive days", "streak" | gaps and islands (below) |
| "for each month / day" | GROUP BY a date bucket |
| "one column per category" | pivot with SUM(CASE ...) |
| "combine these two lists" | UNION ALL (UNION removes duplicates) |

**Gaps and islands (streaks).** Logins on days 1, 2, 3, 5, 6. Number them 1 to 5 and subtract: 0, 0, 0, 1, 1. Consecutive days get the **same** value, so grouping by it finds each streak (3 days, then 2).
```sql
WITH d AS (SELECT DISTINCT user_id, login_date FROM logins),
r AS (
  SELECT user_id, login_date,
         ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date) AS rn
  FROM d
)
SELECT user_id, MIN(login_date) AS start, COUNT(*) AS days
FROM r
GROUP BY user_id, DATE_SUB(login_date, INTERVAL rn DAY);
```
Subtracting rn days from each date gives the same "anchor" date for every day in a streak. (SQLite: `julianday(login_date) - rn`; Postgres: `login_date - rn`.) The DISTINCT matters: two logins on one day would break the streak math.

**Retention ("active this month and next")**: self join the activity table on the same user with the month one later, or use LEAD over each user's months.

**Three more you will meet:**
- **Stack two lists:** `UNION ALL` keeps every row; `UNION` also removes duplicates (slower). Columns must line up by position.
- **Pivot ("one column per status"):** conditional aggregation, `SUM(CASE WHEN status = 'late' THEN amount ELSE 0 END) AS late_amount`, one CASE per output column.
- **Self join ("pairs", "compared with another row of the same table"):** `FROM employees e JOIN employees m ON m.id = e.manager_id` finds each employee's manager.""", 'classics'),
 S("8. How to attack a SQL question", """1. **Read the output spec first:** which columns, in what order, what grain ("one row per ..."), the sort, the tie-break.
2. **Find the tables and keys.** Sketch the join path: customers -> accounts -> transactions.
3. **Name the pattern** from the table in section 7.
4. **Build it in CTEs**, one step each. Run each step and look at it.
5. **Check edge cases:** NULLs, ties, groups with zero rows (do they need to appear with 0?), joins that duplicate rows, integer division.
6. **Match the format:** column names, rounding, sort.

In a live interview, say step 1 out loud: *"The output is one row per branch, sorted by total descending with branch name as the tie-break, so I'll GROUP BY branch."*

**Your SQL path:** this lesson and its playgrounds, then the site's SQL problems (Practice it, below), then **LeetCode SQL 50** in order. Do each SQL 50 problem cold, then read one top solution and write down any new function in your notes.

**What changes on LeetCode (and HackerRank, CodeSignal):**
- **The engine is MySQL.** This site runs your SQL the MySQL way too, so the same habits work in both places: `/` is real division (`2 / 3` is 0.6667), `IF(cond, a, b)`, `IFNULL`, `DATE_ADD(d, INTERVAL 1 DAY)`, `DATE_SUB`, `DATEDIFF(later, earlier)`, `DATE_FORMAT(d, '%Y-%m')`, `LEFT(s, n)`, `REGEXP`, `GROUP_CONCAT(DISTINCT x ORDER BY x SEPARATOR ',')`, and text compares without caring about case (`'alice' = 'Alice'`).
- **"Return the result table in any order"** means the checker ignores row order, so ORDER BY is optional there. Here, and when a prompt names a sort, it is not.
- **Column names matter.** Alias every computed column exactly as the example output shows it (`AS fraction`).
- **The schema is a table of Column Name and Type**, with a line saying which column is the primary key. The key tells you the grain: one row per that key.
- **Read the example output before writing anything.** It answers most questions about NULLs, ties and rounding.
- **No visible sample tables when you submit:** LeetCode runs hidden tests. Before submitting, ask yourself the edge-case list in step 5."""),
]
