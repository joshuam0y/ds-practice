# Builds lc/data/ds_lessons.js: lesson text (lessons1-3) plus in-lesson exercises ("Your turn"), labs and diagrams.
import json, os
from lessons3 import L
from sql_lesson import SQL_LAB
from pandas_lab import PD_TASKS

def svg(w, h, body):
    return f'<svg viewBox="0 0 {w} {h}" class="dg" role="img" xmlns="http://www.w3.org/2000/svg">{body}</svg>'
T = lambda x, y, s, a='middle', cls='': f'<text x="{x}" y="{y}" text-anchor="{a}" class="{cls}">{s}</text>'
R = lambda x, y, w, h, cls='': f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="{cls}"/>'
A = lambda x1, y1, x2, y2: f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="arrow" marker-end="url(#ah)"/>'
DEFS = '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" class="ahead"/></marker></defs>'

import math
def normal_svg():
    W, H, pts = 560, 190, []
    for i in range(0, 561, 4):
        z = (i - 280) / 70; y = 160 - 130 * math.exp(-z * z / 2); pts.append(f'{i},{y:.1f}')
    band = lambda k, cls: (lambda xs: f'<polygon points="{280-70*k},160 ' + ' '.join(p for p in pts if 280-70*k <= float(p.split(",")[0]) <= 280+70*k) + f' {280+70*k},160" class="{cls}"/>')(None)
    b = band(3, 'b3') + band(2, 'b2') + band(1, 'b1') + f'<polyline points="{" ".join(pts)}" class="curve"/>' + '<line x1="0" y1="160" x2="560" y2="160" class="axis"/>'
    for k, lab in [(-3, '-3 SD'), (-2, '-2 SD'), (-1, '-1 SD'), (0, 'mean'), (1, '+1 SD'), (2, '+2 SD'), (3, '+3 SD')]:
        b += T(280 + 70 * k, 178, lab, cls='sm')
    b += T(280, 95, '68%') + T(280 - 105, 140, '95%', cls='sm') + T(280 + 175, 150, '99.7%', cls='sm')
    return svg(W, 190, b)

D = {
 'normal': (normal_svg(), 'Normal curve: about 68% of values are within 1 SD of the mean, 95% within 2, 99.7% within 3.'),
 'box': (svg(560, 110, '<line x1="40" y1="50" x2="120" y2="50" class="ln"/><line x1="40" y1="35" x2="40" y2="65" class="ln"/>' + R(120, 25, 180, 50, 'box') + '<line x1="200" y1="25" x2="200" y2="75" class="ln thick"/><line x1="300" y1="50" x2="420" y2="50" class="ln"/><line x1="420" y1="35" x2="420" y2="65" class="ln"/><circle cx="500" cy="50" r="5" class="dot"/>'
   + T(40, 95, 'min (within fence)', cls='sm') + T(120, 18, 'Q1', cls='sm') + T(200, 18, 'median', cls='sm') + T(300, 18, 'Q3', cls='sm') + T(210, 95, 'IQR = Q3 - Q1 (middle 50%)', cls='sm') + T(500, 95, 'outlier: > Q3 + 1.5 IQR', cls='sm')),
   'Box plot: the box is the middle 50% of the data; points beyond 1.5 x IQR past a quartile are drawn as outliers.'),
 'errors': (svg(560, 170, R(140, 20, 200, 60, 'good') + R(340, 20, 200, 60, 'bad') + R(140, 85, 200, 60, 'bad') + R(340, 85, 200, 60, 'good')
   + T(240, 12, 'Truth: no effect (H0 true)', cls='sm') + T(440, 12, 'Truth: real effect', cls='sm') + T(70, 55, 'Reject H0', cls='sm') + T(70, 120, 'Keep H0', cls='sm')
   + T(240, 48, 'Type I error') + T(240, 66, 'false positive, rate = alpha', cls='sm') + T(440, 48, 'Correct') + T(440, 66, 'power = 1 - beta', cls='sm')
   + T(240, 113, 'Correct') + T(240, 131, 'rate = 1 - alpha', cls='sm') + T(440, 113, 'Type II error') + T(440, 131, 'false negative, rate = beta', cls='sm')),
   'The four outcomes of a hypothesis test.'),
 'bayes_tree': (svg(560, 200, DEFS + R(10, 80, 110, 40, 'node') + T(65, 105, '10,000') + A(120, 95, 200, 45) + A(120, 105, 200, 155)
   + R(200, 25, 130, 40, 'node') + T(265, 50, '100 fraud (1%)', cls='sm') + R(200, 135, 130, 40, 'node') + T(265, 160, '9,900 normal', cls='sm')
   + A(330, 40, 400, 15) + A(330, 50, 400, 70) + A(330, 150, 400, 125) + A(330, 160, 400, 180)
   + T(470, 18, '90 flagged (90%)', cls='sm ok') + T(470, 74, '10 missed', cls='sm') + T(470, 128, '495 flagged (5%)', cls='sm badt') + T(470, 184, '9,405 not flagged', cls='sm')),
   'Bayes with counts: flagged = 90 + 495 = 585, and only 90 of them are fraud, so P(fraud | flagged) is about 15%.'),
 'ab_flow': (svg(560, 150, DEFS + R(10, 55, 100, 40, 'node') + T(60, 80, 'Users', cls='sm') + A(110, 70, 170, 35) + A(110, 80, 170, 115)
   + R(170, 15, 140, 40, 'node') + T(240, 40, 'A: control (50%)', cls='sm') + R(170, 95, 140, 40, 'node') + T(240, 120, 'B: new version (50%)', cls='sm')
   + A(310, 35, 370, 70) + A(310, 115, 370, 80) + R(370, 55, 180, 40, 'box') + T(460, 80, 'compare metric, CI, p', cls='sm')),
   'Randomly split users, change one thing for B, compare the primary metric (and guardrails).'),
 'join': (svg(560, 150, DEFS + R(5, 10, 120, 92, 'node') + T(65, 28, 'customers', cls='b') + T(65, 50, 'Ana', cls='sm') + T(65, 70, 'Ben', cls='sm') + T(65, 90, 'Dev', cls='sm')
   + R(170, 10, 140, 92, 'node') + T(240, 28, 'accounts', cls='b') + T(240, 50, '10 (Ana)', cls='sm') + T(240, 70, '11 (Ana)', cls='sm') + T(240, 90, '12 (Ben)', cls='sm')
   + A(312, 56, 350, 56) + R(355, 10, 200, 132, 'node hi') + T(455, 28, 'LEFT JOIN result', cls='b') + T(455, 50, 'Ana | 10', cls='sm') + T(455, 70, 'Ana | 11', cls='sm') + T(455, 90, 'Ben | 12', cls='sm') + T(455, 110, 'Dev | NULL', cls='sm') + T(455, 132, 'inner join drops Dev', cls='sm')),
   'Ana matches two accounts, so she appears twice. Dev matches none: LEFT JOIN keeps him with NULLs, an inner join drops him.'),
 'sql_order': (svg(560, 70, DEFS + ''.join(R(5 + i * 79, 15, 72, 36, 'node') + T(41 + i * 79, 38, s, cls='sm') + (A(77 + i * 79, 33, 84 + i * 79, 33) if i < 6 else '') for i, s in enumerate(['FROM/JOIN', 'WHERE', 'GROUP BY', 'HAVING', 'SELECT', 'ORDER BY', 'LIMIT']))),
   'The order SQL actually runs a query in. Anything later in the chain can use what came before, not after.'),
 'window': (svg(560, 150, '<g class="sm">' + T(60, 20, 'branch') + T(150, 20, 'amount') + T(260, 20, 'ROW_NUMBER') + T(360, 20, 'RANK') + T(470, 20, 'DENSE_RANK') + '</g>'
   + ''.join(f'<g>{T(60, 45 + 22*i, b, cls="sm")}{T(150, 45 + 22*i, a, cls="sm")}{T(260, 45 + 22*i, rn, cls="sm")}{T(360, 45 + 22*i, rk, cls="sm")}{T(470, 45 + 22*i, dr, cls="sm")}</g>'
     for i, (b, a, rn, rk, dr) in enumerate([('A', '900', '1', '1', '1'), ('A', '900', '2', '1', '1'), ('A', '700', '3', '3', '2'), ('B', '500', '1', '1', '1'), ('B', '300', '2', '2', '2')]))
   + '<line x1="20" y1="100" x2="540" y2="100" class="ln dash"/>'),
   'PARTITION BY branch ORDER BY amount DESC: numbering restarts for each branch. Ties: ROW_NUMBER breaks them, RANK leaves a gap, DENSE_RANK doesn\'t.'),
 'split': (svg(560, 80, R(10, 20, 340, 36, 'b1') + R(350, 20, 100, 36, 'b2') + R(450, 20, 100, 36, 'b3') + T(180, 43, 'train 60-70%: fit the model', cls='sm') + T(400, 43, 'validation', cls='sm') + T(500, 43, 'test (once)', cls='sm')),
   'Fit on train, tune choices on validation (or cross-validation), and touch the test set only once at the end.'),
 'biasvar': (svg(560, 200, '<line x1="40" y1="170" x2="540" y2="170" class="axis"/><line x1="40" y1="10" x2="40" y2="170" class="axis"/>'
   + '<path d="M50,40 C150,120 300,155 530,160" class="curve2"/><path d="M50,60 C170,140 250,150 300,135 C380,110 470,60 530,25" class="curve"/>'
   + '<line x1="270" y1="20" x2="270" y2="170" class="ln dash"/>' + T(290, 188, 'model complexity', cls='sm') + T(470, 155, 'train error', cls='sm') + T(470, 40, 'test error', cls='sm')
   + T(150, 30, 'underfit (high bias)', cls='sm') + T(400, 100, 'overfit (high variance)', cls='sm') + T(270, 15, 'sweet spot', cls='sm')),
   'Train error keeps falling as the model gets more complex; test error falls, then rises. Pick the complexity at the bottom of the test curve.'),
 'confusion': (svg(560, 150, R(150, 25, 180, 55, 'good') + R(330, 25, 180, 55, 'bad') + R(150, 80, 180, 55, 'bad') + R(330, 80, 180, 55, 'good')
   + T(240, 18, 'Predicted fraud', cls='sm') + T(420, 18, 'Predicted normal', cls='sm') + T(75, 57, 'Actual fraud', cls='sm') + T(75, 112, 'Actual normal', cls='sm')
   + T(240, 57, 'TP') + T(420, 57, 'FN (missed)') + T(240, 112, 'FP (false alarm)') + T(420, 112, 'TN')),
   'Precision = TP / (TP + FP), the left column. Recall = TP / (TP + FN), the top row.'),
 'star': (svg(560, 220, DEFS + R(200, 85, 160, 50, 'box') + T(280, 107, 'fact_transactions') + T(280, 124, 'amount, date_key, cust_key...', cls='sm')
   + ''.join(R(x, y, 130, 36, 'node') + T(x + 65, y + 23, n, cls='sm') for x, y, n in [(20, 10, 'dim_customer'), (410, 10, 'dim_date'), (20, 175, 'dim_branch'), (410, 175, 'dim_product')])
   + A(200, 100, 150, 45) + A(360, 100, 410, 45) + A(200, 125, 150, 178) + A(360, 125, 410, 178)),
   'Star schema: one fact table of events in the middle, joined to small descriptive dimension tables.'),
 'axis': (svg(560, 150, ''.join(R(150 + c * 60, 20 + r * 30, 56, 26, 'node') + T(178 + c * 60, 38 + r * 30, str(r * 4 + c + 1), cls='sm') for r in range(3) for c in range(4))
   + '<line x1="120" y1="20" x2="120" y2="106" class="ln thick" marker-end="url(#ah)"/>' + T(70, 66, 'axis=0', cls='sm') + T(70, 82, '(down)', cls='sm')
   + '<line x1="150" y1="125" x2="386" y2="125" class="ln thick" marker-end="url(#ah)"/>' + T(268, 145, 'axis=1 (across)', cls='sm') + DEFS
   + T(470, 40, 'sum(axis=0)', cls='sm') + T(470, 56, '= [15, 18, 21, 24]', cls='sm') + T(470, 90, 'sum(axis=1)', cls='sm') + T(470, 106, '= [10, 26, 42]', cls='sm')),
   'A (3, 4) array. axis=0 collapses the rows (one result per column); axis=1 collapses the columns (one result per row).'),
}

def add(key, heading_prefix, tryit=None, lab=None, diagram=None):
    secs = L[key]['lesson']['sections']
    s = next(x for x in secs if x['heading'].startswith(heading_prefix))
    if tryit: s['tryit'] = tryit
    if lab: s['lab'] = lab
    if diagram: s['diagram'] = {'svg': D[diagram][0], 'caption': D[diagram][1]}

Y = lambda q, a: dict(q=q, a=a)
# ---- Statistics
add('ds_stats', '1.', diagram='box', lab='transform', tryit=[
  Y("Loan amounts: 5, 6, 6, 7, 8, 40 (thousands). Which better describes a typical loan, the mean or the median? Compute both.", "Mean = 72 / 6 = **12**. Median = (6 + 7) / 2 = **6.5**. The 40 drags the mean up, so the **median** is the better typical value. This data is right-skewed (mean > median)."),
  Y("Q1 = 20, Q3 = 40. Is a value of 75 an outlier by the 1.5 x IQR rule?", "IQR = 20. Upper fence = Q3 + 1.5 x 20 = **70**. 75 > 70, so **yes**, it's drawn as an outlier."),
  Y("Every salary is converted from dollars to thousands of dollars (divided by 1,000). The SD was 15,000. What is it now?", "Dividing every value by 1,000 divides the SD by 1,000: **15** (thousand).")])
add('ds_stats', '2.', tryit=[
  Y("A bank surveys customers who visit a branch on Saturday morning about online banking. What bias does this have?", "**Selection / convenience bias**: people who come to a branch in person are likely less into online banking than the average customer."),
  Y("You want to be sure each of 5 regions is represented in a survey. Stratified or cluster sampling?", "**Stratified**: sample randomly within every region. Cluster would pick whole regions and could miss some entirely."),
  Y("The standard error is 4 with n = 100. What n gives a standard error of 2?", "SE = SD / sqrt(n). Halving SE needs 4x the sample: **n = 400**.")])
add('ds_stats', '3.', lab='pvalue', tryit=[
  Y("Average approval time: old process 5.0 days, new 4.6 days, p = 0.20. Your manager says \"so the new process doesn't help.\" What do you say?", "Not quite. p = 0.20 means we **can't rule out noise**, not that there's no effect. The sample may be too small (low power). I'd report the difference with a confidence interval and maybe collect more data."),
  Y("Which test: comparing click-through rate (a proportion) between two email versions?", "A **two-proportion z-test** (or chi-square test on the 2 x 2 table)."),
  Y("Which test: comparing average balance across 4 account types?", "**One-way ANOVA** (3 or more group means).")])
add('ds_stats', '4.', diagram='errors', tryit=[
  Y("H0: a transaction is legitimate. The model blocks a legitimate purchase. Type I or II?", "Rejecting a true H0 = **Type I** (false positive)."),
  Y("You lower alpha from 0.05 to 0.01. What happens to Type I errors, Type II errors and power?", "Type I errors **go down**, Type II errors **go up**, so power **goes down** (with everything else fixed).")])
add('ds_stats', '5.', tryit=[
  Y("Ice cream sales and drownings are correlated (r = 0.8). Does ice cream cause drowning?", "No. A **confounder** (hot weather) drives both. Correlation alone can't show causation; you'd need an experiment or a careful causal design."),
  Y("Points lie exactly on y = x^2 for x from -3 to 3. Roughly what is r?", "About **0**: the relationship is perfect but not linear, and r only measures linear association."),
  Y("r between income and loan size is 0.8. What share of the variation in loan size does a one-feature regression on income explain?", "R^2 = r^2 = **0.64**, so 64%.")])
add('ds_stats', '6.', lab='clt', tryit=[
  Y("400 customers, average balance 2,000, SD 800. Give a 95% confidence interval for the mean balance.", "SE = 800 / sqrt(400) = **40**. CI = 2,000 +/- 1.96 x 40, about **1,922 to 2,078**."),
  Y("The CI for a difference in means (new minus old) is -0.3 to 1.5 days. Significant at 0.05?", "**No**: the interval includes 0, which matches p > 0.05 for a two-sided test. The true effect could be negative, zero or positive."),
  Y("A colleague says: \"There's a 95% probability the true mean is between 11 and 13.\" How would you correct it?", "The true mean is fixed, so it either is or isn't in this interval. The 95% describes the **method**: intervals built this way capture the true mean 95% of the time.")])
# ---- Probability
add('ds_prob', '1.', tryit=[
  Y("A login has a 2% chance of failing. Over 50 independent logins, P(at least one failure)?", "1 - 0.98^50, which is about **0.64**. (0.98^50 is about 0.364.)"),
  Y("P(A) = 0.5, P(B) = 0.4, P(A and B) = 0.2. P(A or B)? Are A and B independent?", "P(A or B) = 0.5 + 0.4 - 0.2 = **0.7**. Independent? 0.5 x 0.4 = 0.2 = P(A and B), so **yes**.")])
add('ds_prob', "2.", lab='bayes', diagram='bayes_tree', tryit=[
  Y("2% of applicants default. A risk score flags 80% of defaulters and 10% of non-defaulters. Use 1,000 applicants: P(default | flagged)?", "Defaulters: 20, flagged 16. Non-defaulters: 980, flagged 98. Flagged total 114. P = 16 / 114, about **14%**."),
  Y("Same model, but defaults are 20%. Does P(default | flagged) go up or down? Compute it.", "200 defaulters, 160 flagged; 800 others, 80 flagged. 160 / 240 = **67%**. A higher base rate makes a flag much more meaningful.")])
add('ds_prob', '3.', tryit=[
  Y("A 4-digit PIN uses digits 0-9 with no repeats. How many PINs?", "Order matters: 10 x 9 x 8 x 7 = **5,040**."),
  Y("Pick 2 of 5 branches to audit. How many choices? What's P(a given branch is picked)?", "C(5,2) = **10**. A given branch is in C(4,1) = 4 of them: 4 / 10 = **0.4** (or 2 / 5).")])
add('ds_prob', '4.', tryit=[
  Y("A promo gives $20 to 30% of customers and $5 to the rest. Expected payout per customer?", "0.3 x 20 + 0.7 x 5 = 6 + 3.5 = **$6.50**."),
  Y("Roll a fair die. Expected value?", "(1 + 2 + 3 + 4 + 5 + 6) / 6 = **3.5**.")])
add('ds_prob', '5.', diagram='normal', tryit=[
  Y("Wait times: mean 10 min, SD 2. About what share wait more than 14 minutes?", "14 is z = 2. About 95% are within 2 SD, so 5% outside, half above: **about 2.5%**."),
  Y("A branch gets 4 fraud alerts per week on average (Poisson). P(zero alerts in a week)? Expected alerts in 2 weeks?", "P(0) = e^-4, about **0.018**. Two weeks: rate **8**.")])
add('ds_prob', '6.', tryit=[
  Y("4 transactions, each fraud with probability 0.5, independent. P(exactly 2 are fraud)?", "C(4,2) x 0.5^2 x 0.5^2 = 6 / 16 = **0.375**."),
  Y("Each cold call converts with probability 0.2. On average, how many calls until the first sale?", "Geometric: 1 / p = **5 calls**."),
  Y("X has SD 3. What are the SD of 2X + 7 and the variance of X + Y, if Y is independent of X with variance 16?", "SD(2X + 7) = 2 x 3 = **6** (the +7 does nothing). Var(X + Y) = 9 + 16 = **25**, so SD 5.")])
# ---- A/B
add('ds_ab', '1.', diagram='ab_flow', tryit=[
  Y("A bank tests a new loan application page. Name a primary metric and two guardrails.", "Primary: **completed applications per visitor**. Guardrails: **approval rate or default rate** (don't attract worse applicants) and **page load time / error rate**."),
  Y("Why randomize by user rather than by page view?", "So the same person always sees one version. Otherwise people see both, effects blur, and users' views aren't independent.")])
add('ds_ab', '2.', tryit=[
  Y("Result: +0.1% conversion, p = 0.001, with 5 million users. Ship it?", "It's significant but tiny. Check whether +0.1% is worth the cost and risk (practical significance) and look at guardrails before deciding."),
  Y("Treatment wins overall but loses for mobile users, who are 70% of future traffic. What now?", "Dig into the segment before shipping: the overall win may not hold for the traffic that matters. Maybe ship to desktop only or iterate on mobile.")])
add('ds_ab', '3.', lab='peeking', tryit=[
  Y("You test 10 metrics at alpha 0.05 and one is significant. How excited should you be?", "Not very: with 10 independent tests, P(at least one false positive) = 1 - 0.95^10, about **40%**. Use a correction (Bonferroni: 0.05 / 10) or a pre-picked primary metric."),
  Y("A rideshare company tests a new pricing algorithm, randomizing riders. What could go wrong?", "**Interference**: treated and control riders share the same drivers, so one group's behavior changes the other's experience. Randomize by city or time window instead.")])
add('ds_ab', '4.', lab='power', tryit=[
  Y("A test needs 20,000 users per group to detect a 10% lift. About how many for a 5% lift?", "Sample size ~ 1 / MDE^2: halving the lift needs **4x**, about 80,000 per group."),
  Y("Baseline conversion 5%. With n = 16 p(1 - p) / delta^2, how many users per group to detect 5% to 6%? With 5,000 eligible users a day split 50/50, how long?", "16 x 0.05 x 0.95 / 0.01^2 = 0.76 / 0.0001 = **7,600 per group**, 15,200 total. 15,200 / 5,000 is about 3 days, but round **up to a full week** to cover weekday and weekend behavior.")])
add('ds_ab', '5.', tryit=[
  Y("Pick a primary metric and two guardrails for a test of a new savings-goal feature in a banking app.", "Primary: **share of users who create a goal** (or deposits into savings per user). Guardrails: **app crash / error rate** and **checking balance outflows or support tickets** (the feature shouldn't confuse people or hurt other products)."),
  Y("Loan applications fell 20% week over week. List your first three checks, in order.", "1. **Is it real**: tracking or pipeline change, partial data, a dashboard definition change. 2. **Is it expected**: holiday, seasonality, an ended campaign. 3. **Segment it**: platform, app version, channel, region, new vs returning, to find where the drop lives.")])
# ---- SQL
add('sql', '1.', tryit=[
  Y("`WHERE city = 'Boston' OR city = 'Austin' AND signup_date >= '2026-03-01'`. Which customers come back?", "AND binds first, so it means Boston OR (Austin AND signed up in March or later): **Ana, Cara** (Boston) and **Eli** (Austin, March 15). Ben is Austin but signed up in January."),
  Y("Does `WHERE city <> 'Boston'` return Dev, whose city is NULL?", "**No.** NULL <> 'Boston' is unknown, not true, and WHERE only keeps true rows. Use `WHERE city <> 'Boston' OR city IS NULL`.")])
add('sql', '2.', diagram='join', tryit=[
  Y("How many rows does `customers JOIN loans ON loans.customer_id = customers.id` return? Which customer is missing?", "**6 rows** (one per loan; Ben appears twice). **Dev** is missing: he has no loan, and an inner join drops him."),
  Y("Write a query: customers (id, name) with NO loans.", "```sql\nSELECT c.id, c.name\nFROM customers c\nLEFT JOIN loans l ON l.customer_id = c.id\nWHERE l.id IS NULL;\n```\nOn our data: Dev. `NOT EXISTS (SELECT 1 FROM loans l WHERE l.customer_id = c.id)` also works."),
  Y("You join customers to accounts AND to loans in one query, then SUM(loans.amount) per customer. Ana has 2 accounts and one 20000 loan. What total do you get, and why?", "**40000.** Her one loan row is paired with each of her 2 accounts, so it is counted twice. Sum loans per customer in a CTE first, then join.")])
add('sql', '3.', diagram='sql_order', tryit=[
  Y("On accounts (balances 1200, 5000, 300, 800, NULL, 0): what do COUNT(*), COUNT(balance) and AVG(balance) return?", "**6, 5, 1460.** COUNT(balance) and AVG skip the NULL: 7300 / 5 = 1460."),
  Y("Branches with average loan amount over 50,000, highest first. Table loans(branch, amount).", "```sql\nSELECT branch, AVG(amount) AS avg_amount\nFROM loans\nGROUP BY branch\nHAVING AVG(amount) > 50000\nORDER BY avg_amount DESC, branch;\n```\nHAVING, not WHERE: WHERE runs before the averages exist."),
  Y("`SELECT 2 / 3, 2 * 1.0 / 3`: what does each engine return?", "**MySQL (LeetCode) and this site: 0.6667 and 0.6667.** **Postgres, SQL Server and plain SQLite: 0 and 0.667**, because integer / integer is integer division there. Writing `1.0 *` works everywhere.")])
add('sql', '4.', tryit=[
  Y("The average loan is 93000 / 6 = 15500. Which loan ids does `WHERE amount > (SELECT AVG(amount) FROM loans)` return?", "Loans over 15500: **1** (20000) and **4** (30000)."),
  Y("Loans above their own branch's average: which ids? (Downtown: 20000, 15000, 15000. Uptown: 5000, 30000. Airport: 8000.)", "Downtown average 16667: **id 1**. Uptown average 17500: **id 4**. Airport's only loan equals its average, so it is not above it.")])
add('sql', '5.', diagram='window', tryit=[
  Y("Top 2 transactions by amount per account (keep both if tied for 2nd). Table transactions(account_id, id, amount).", "```sql\nWITH r AS (\n  SELECT *, RANK() OVER (PARTITION BY account_id ORDER BY amount DESC) AS rk\n  FROM transactions\n)\nSELECT account_id, id, amount FROM r WHERE rk <= 2;\n```\nRANK keeps ties; ROW_NUMBER would cut one."),
  Y("Month-over-month change in revenue from monthly(month, revenue).", "```sql\nSELECT month, revenue,\n       revenue - LAG(revenue) OVER (ORDER BY month) AS change\nFROM monthly;\n```\nThe first month's change is NULL."),
  Y("Each transaction's share of its account's total, as a percent.", "```sql\nSELECT id, account_id, amount,\n       100.0 * amount / SUM(amount) OVER (PARTITION BY account_id) AS pct\nFROM transactions;\n```\nNo ORDER BY inside OVER, so the SUM covers the whole account, not a running total.")])
add('sql', '6.', tryit=[
  Y("Total deposits (amount > 0) per month from transactions. What are the three totals?", "```sql\nSELECT DATE_FORMAT(tx_date, '%Y-%m') AS month, SUM(amount) AS deposits\nFROM transactions WHERE amount > 0\nGROUP BY month ORDER BY month;\n```\n2026-03: **1800**, 2026-04: **2100**, 2026-05: **1100**. (The withdrawals -200 and -50 are filtered out.)"),
  Y("Why is `ts BETWEEN '2026-03-01' AND '2026-03-31'` risky on a timestamp column?", "`'2026-03-31 14:00'` sorts after `'2026-03-31'`, so the whole last day is dropped. Use `ts >= '2026-03-01' AND ts < '2026-04-01'`.")])
add('sql', '7.', tryit=[
  Y("Third highest distinct loan amount? (Amounts: 20000, 15000, 5000, 30000, 15000, 8000.)", "Distinct amounts sorted: 30000, 20000, 15000, 8000, 5000. Third: **15000**. That's DENSE_RANK = 3."),
  Y("A user logged in on Jan 1, 2, 2, 3, 7, 8. Apply gaps and islands: what streaks come out?", "DISTINCT first: 1, 2, 3, 7, 8. Subtract row numbers 1 to 5: 0, 0, 0, 3, 3. Streaks: **Jan 1 to 3 (3 days)** and **Jan 7 to 8 (2 days)**. Without DISTINCT the duplicate Jan 2 would split the first streak."),
  Y("Which pattern: \"Find users who bought in January but not in February.\"", "**Did A but not B**: `WHERE EXISTS (January purchase) AND NOT EXISTS (February purchase)`, or GROUP BY user with `HAVING SUM(CASE WHEN jan ...) > 0 AND SUM(CASE WHEN feb ...) = 0`.")])
# ---- pandas
add('pandas', '1.', tryit=[
  Y("df has columns branch, amount. Get average amount per branch as a DataFrame with columns branch, avg_amount, sorted by avg_amount descending.", "```python\nout = (df.groupby('branch', as_index=False)\n        .agg(avg_amount=('amount', 'mean'))\n        .sort_values('avg_amount', ascending=False))\n```"),
  Y("Translate: `SELECT * FROM loans WHERE status = 'late' AND amount > 1000`.", "```python\nloans[(loans.status == 'late') & (loans.amount > 1000)]\n```\nParentheses and `&` are required.")])
add('pandas', '2.', tryit=[
  Y("customers has 100 rows; after `customers.merge(orders, on='customer_id')` you get 340 rows. Bug?", "Not necessarily: customers with several orders appear once per order (one-to-many), and customers with no orders vanish (inner join). Decide the grain you want, aggregate orders first if needed, and use `how='left'` to keep everyone.")])
add('pandas', '6.', tryit=[
  Y("loans has columns branch, status, amount. Make one row per branch with columns late, open, paid holding total amount (0 if none).", "```python\nwide = loans.pivot_table(index='branch', columns='status', values='amount',\n                         aggfunc='sum', fill_value=0).reset_index()\n```\nThe SQL twin is `SUM(CASE WHEN status = 'late' THEN amount ELSE 0 END)` per column."),
  Y("tx_date is text like '2026-03-01'. Get total amount per calendar month as a DataFrame.", "```python\nt = transactions.assign(month=pd.to_datetime(transactions.tx_date).dt.strftime('%Y-%m'))\nout = t.groupby('month', as_index=False).agg(total=('amount', 'sum'))\n```")])
add('pandas', '4.', tryit=[
  Y("transactions has 11 rows across 5 accounts. How many rows do `groupby('account_id')['amount'].sum()` and `.transform('sum')` return?", "**5** and **11**. agg collapses to one row per group; transform hands each original row its group's value, so you can put it in a new column."),
  Y("`customers[customers.city != 'Boston']`: does Dev (city is None) come back? Would he in SQL with `WHERE city <> 'Boston'`?", "**pandas: yes.** NaN != 'Boston' is True in pandas. **SQL: no**, NULL <> 'Boston' is unknown. Same-looking code, different answer: say which one you mean."),
  Y("Write the pandas for: `SELECT branch, COUNT(*) AS n FROM loans GROUP BY branch HAVING COUNT(*) > 1`.", "```python\nout = loans.groupby('branch', as_index=False).agg(n=('id', 'size'))\nout = out[out.n > 1]\n```\nHAVING is just a filter after the groupby.")])
# ---- NumPy
add('ds_numpy', '1.', diagram='axis', tryit=[
  Y("a = np.arange(12).reshape(3, 4). What is a.sum(axis=1).shape and a.mean(axis=0).shape?", "sum over axis=1 collapses columns: shape **(3,)**. mean over axis=0 collapses rows: shape **(4,)**.")])
add('ds_numpy', '2.', lab='npaxis', tryit=[
  Y("X is (100, 3). Subtract each ROW's mean from that row.", "`X - X.mean(axis=1, keepdims=True)` (or `X.mean(axis=1)[:, None]`): the means have shape (100, 1), which broadcasts across the 3 columns.")])
add('ds_numpy', '3.', tryit=[
  Y("Replace negatives in x with 0 without a loop. Count how many values are above 10.", "`np.where(x < 0, 0, x)` (or `np.maximum(x, 0)`); `(x > 10).sum()`.")])
add('ds_numpy', '4.', tryit=[
  Y("Shuffle 100 row indices with a fixed seed and split them 80 / 20 into train and test.", "```python\nrng = np.random.default_rng(0)\nidx = rng.permutation(100)\ntrain_idx, test_idx = idx[:80], idx[80:]\n```"),
  Y("`a = np.array([1, 2, 3]); a[1] = 9.9`. What is a?", "**[1, 9, 3]**: a is an int array, so 9.9 is truncated to 9. Make it float first to keep decimals.")])
add('ds_numpy', '5.', tryit=[
  Y("prices = np.array([10, 12, 9, 15]). Daily change and the index of the biggest price, without a loop?", "`np.diff(prices)` gives **[2, -3, 6]**; `np.argmax(prices)` gives **3**."),
  Y("X is (6, 2) points, C is (3, 2) centers. Write one line giving each point's nearest center.", "`((X[:, None, :] - C[None, :, :]) ** 2).sum(axis=2).argmin(axis=1)`: the distance table is (6, 3), and argmin over axis 1 picks a center per point.")])
# ---- ML
add('ds_ml', '1.', diagram='split', tryit=[
  Y("You standardize all features, then split into train and test. What's wrong?", "**Leakage**: the scaler's mean and SD used test data. Fit the scaler on train only (a Pipeline does this for you inside cross-validation)."),
  Y("Predicting next month's loan default from history. How should you split?", "**By time**: train on earlier months, test on later months, like the model will be used.")])
add('ds_ml', '2.', lab='overfit', diagram='biasvar', tryit=[
  Y("Train error 0.30, test error 0.31, both much worse than you need. Over- or underfitting? Two fixes.", "**Underfitting** (high bias): both errors are high and close. Add features or use a more flexible model (e.g. boosting), or reduce regularization."),
  Y("L1 or L2 if you want the model to drop useless features?", "**L1 (lasso)**: it can push weights to exactly 0.")])
add('ds_ml', '3.', tryit=[
  Y("Random forest vs gradient boosting: which mainly reduces variance and which bias?", "Random forest averages many deep trees: **reduces variance**. Boosting adds small trees that fix errors: **reduces bias**."),
  Y("Segment customers into groups with no labels. Which model?", "**k-means** clustering (scale features first; pick k with the elbow method or silhouette score).")])
add('ds_ml', '4.', lab='threshold', diagram='confusion', tryit=[
  Y("TP = 40, FP = 10, FN = 60, TN = 890. Compute precision, recall and accuracy.", "Precision = 40 / 50 = **80%**. Recall = 40 / 100 = **40%**. Accuracy = 930 / 1000 = **93%**, which hides that we miss 60% of fraud."),
  Y("A cancer screening test: prefer high precision or high recall?", "**High recall**: missing a real case is far worse than a follow-up test on a false alarm.")])
add('ds_ml', '5.', tryit=[
  Y("A churn model uses the feature \"number of support calls in the 30 days after the prediction date.\" Problem?", "**Leakage**: that information isn't available at prediction time. Only use data from before the prediction date.")])
add('ds_ml', '6.', tryit=[
  Y("Fraud is 0.5% of rows. You oversample fraud with SMOTE, then run 5-fold cross-validation. CV recall is 0.95, production recall 0.55. What went wrong?", "Oversampling **before** the folds put synthetic copies of validation fraud cases into training, so CV scored the model on near-duplicates it had seen. Resample **inside** each training fold (an imblearn Pipeline does this), or use class_weight instead."),
  Y("A new state value shows up in production and the model crashes. Which OneHotEncoder setting prevents this?", "`handle_unknown='ignore'`: unseen categories become all zeros instead of raising an error.")])
add('ds_ml', '7.', tryit=[
  Y("A logistic regression has coefficient -0.5 on 'years as a customer'. Interpret it.", "Each extra year multiplies the odds of the outcome by e^-0.5, about **0.61** (a 39% drop in the odds), holding the other features fixed."),
  Y("p = 0.75. What are the odds and the log-odds?", "Odds = 0.75 / 0.25 = **3**. Log-odds = ln 3, about **1.1**.")])
# ---- DE
add('ds_de', '1.', diagram='star', tryit=[
  Y("Design a star schema for card transactions analytics: name the fact table and 3 dimensions.", "Fact: **fact_transactions** (amount, timestamps, keys). Dimensions: **dim_customer**, **dim_merchant**, **dim_date** (also dim_card, dim_location).")])
add('ds_de', '2.', tryit=[
  Y("Most queries filter `WHERE txn_date >= '2026-12-01'` on a 5 TB table. What two things speed this up?", "**Partition by date** (scan only recent partitions) and store it in a **columnar** format/warehouse; an index on txn_date helps in an OLTP database.")])
add('ds_de', '3.', lab='idempotent', tryit=[
  Y("A pipeline appends yesterday's rows. Sometimes it runs twice. Fix?", "Make it **idempotent**: delete-and-reload (overwrite) that date's partition, or MERGE/upsert on the primary key.")])
add('ds_de', '4.', tryit=[
  Y("Nightly you copy the full 200 GB customers table from the app database, but only about 1% of rows change. What's a better design?", "**CDC** (change data capture): read the database's change log and apply only inserts, updates and deletes with a MERGE. Or an incremental load on an updated_at column if deletes don't matter."),
  Y("Analysts query 3 of a table's 120 columns. CSV or Parquet in the lake, and why?", "**Parquet**: columnar, so the engine reads 3 compressed columns instead of every full row, and min/max stats let it skip chunks.")])
add('ds_de', '5.', tryit=[
  Y("Name four tests you'd put on fact_transactions.", "**transaction_id unique and not null**; **account_id exists in dim_account** (relationships); **amount not null**; **row count and freshness** within normal range (yesterday's data arrived). Status in an accepted set is a fifth."),
  Y("Yesterday's load had half the usual rows but finished without errors. What should the pipeline have done?", "A **volume check** should fail the run and alert the owner, and the bad load should **not replace** the last good table, so dashboards keep showing yesterday's correct numbers.")])

import sqlite3
def check_sql_lab():
    con = sqlite3.connect(':memory:')
    for t in SQL_LAB['tables']:
        con.execute(f"CREATE TABLE {t['name']} ({', '.join(n + ' ' + ty for n, ty in t['columns'])})")
        con.executemany(f"INSERT INTO {t['name']} VALUES ({', '.join('?' * len(t['columns']))})", t['rows'])
    n = 0
    for name, items in SQL_LAB['sets'].items():
        for i, it in enumerate(items):
            rows = con.execute(it['solution']).fetchall()
            assert rows, f'{name} {i + 1}: no rows'
            n += 1
            if os.environ.get('SHOW_SQL'): print(f'-- {name} {i + 1}:', rows)
    return n
n_sql = check_sql_lab()

# "Write down" prompts at the end of each section: what to put in your notes, as the lesson goes along
NOTES = {
 'ds_stats': ["Mean vs median: which one an outlier moves, plus the 2, 4, 4, 4, 5, 5, 7, 9 example (mean 5, SD 2). What adding or multiplying does to the SD.",
   "The bias you'd most likely miss (survivorship, selection, non-response) and a one-line example of it.",
   "The p-value definition in your own words, starting with \"If the null were true...\". Then what it is NOT.",
   "A 2 x 2 table: Type I = false alarm (alpha), Type II = miss (beta). Three ways to raise power.",
   "Correlation is unitless, from -1 to 1, and only measures straight-line relationships. One example where correlation isn't causation. R^2 = r^2 for one feature.",
   "The 95% CI recipe (mean +/- 1.96 x SD / sqrt(n)) with the loan example, and the correct sentence for what 95% means. What the CLT lab showed at n = 1 vs n = 30."],
 'ds_prob': ["The complement trick (P(at least one) = 1 - P(none)) and the independence check P(A and B) = P(A) P(B).",
   "Your Bayes setup with 1,000 people, using the numbers from the Your turn you did. Why a low base rate makes a positive flag weak.",
   "When order matters (permutation) vs not (combination), with one example of each.",
   "E[X] = sum of value x probability, plus the promo example ($6.50).",
   "68 / 95 / 99.7, and the Poisson P(0) = e^-rate. When to reach for each.",
   "Binomial formula with mean np and variance np(1 - p); geometric mean 1 / p; Var(aX + b) = a^2 Var(X); Var(X - Y) = Var(X) + Var(Y) when independent."],
 'ds_ab': ["The design framework as short bullets you could say out loud: goal, primary metric and guardrails, unit of randomization, sample size and duration, then the decision rule.",
   "Statistical vs practical significance, in one line each.",
   "Each pitfall as a one-line \"symptom -> fix\": peeking, many metrics, novelty effect, sample ratio mismatch, interference.",
   "Sample size grows like 1 / effect^2: halve the effect, 4x the users. The 16 p(1 - p) / delta^2 rule with one worked number, and CUPED's (1 - rho^2). Write the lab result you got.",
   "The 6-step \"why did this metric drop?\" order, short enough to say out loud. North star vs primary vs guardrail, one example each."],
 'sql': ["The 4 tables and their keys, from memory. Who has no account, and who has no loan?",
   "AND runs before OR, NULL comparisons are never true, and why the ORDER BY tie-break matters. Any playground task you missed, and the fix.",
   "LEFT vs INNER in one line, the anti-join pattern, and the 3 traps (WHERE after LEFT JOIN, NOT IN with NULL, join then SUM).",
   "WHERE vs HAVING, COUNT(*) vs COUNT(col), the SUM(CASE WHEN ...) trick, and the 1.0 fix for integer division.",
   "When you'd use a CTE, and the correlated subquery example (loans above their branch's average).",
   "ROW_NUMBER vs RANK vs DENSE_RANK on 800, 800, 200. The top N per group template from memory.",
   "How to bucket by month in MySQL (DATE_FORMAT) and why >= / < beats BETWEEN for dates.",
   "The signal -> pattern table, from memory. Write down the ones you couldn't recall.",
   "The 6-step attack, short enough to say before every SQL problem."],
 'pandas': ["The 3 patterns (groupby + agg + sort, top N per group, anti-join), written from memory.",
   "fillna vs dropna: when each one is right. Why you check the row count after merge.",
   "The SQL clause -> pandas translation for one query you know well.",
   "agg vs transform vs filter: the shape each one returns and its SQL twin.",
   "Every playground task you missed and what fixed it (count vs size, sort tie-breaks, reset_index).",
   "pivot_table vs melt in one line each, the to_datetime then .dt pattern, and pd.concat as UNION ALL (append is gone)."],
 'ds_numpy': ["axis=0 = down the rows (one value per column). Draw the 3 x 4 example.",
   "The broadcasting rule (compare shapes from the right; each pair equal or 1) and the [:, None] / keepdims fix.",
   "Masks with & and |, plus parentheses. np.where(cond, a, b). nanmean vs mean.",
   "default_rng(seed) and the permutation split. Slices are views; use .copy(). int arrays truncate floats.",
   "The loop -> vectorized table, from memory. The (n, 1, d) - (1, k, d) distance trick."],
 'ds_ml': ["The 6-step workflow as a list you could say in an interview.",
   "Overfit vs underfit: the train and test error pattern for each and 2 fixes each. The lab numbers you saw at d = 12.",
   "One line per model: how it works, when you'd pick it, one weakness.",
   "Precision and recall formulas with the TP 40 / FP 10 / FN 60 example. When each one matters more.",
   "Leakage: one example in your own words and the rule (only use data available at prediction time).",
   "The Pipeline + ColumnTransformer skeleton from memory. The 4 ways to handle imbalance, and where resampling must happen.",
   "Logistic coefficient -> odds multiplier (e^b). When you'd pick boosted trees vs logistic regression, and why permutation importance beats impurity importance."],
 'ds_de': ["Star schema: fact vs dimension table, with the card transactions example. OLTP vs OLAP in one line.",
   "Index vs partition vs columnar storage: what each speeds up.",
   "Idempotent in one sentence, and the fix (overwrite the partition or MERGE). What the lab showed when you appended twice.",
   "ETL vs ELT, what dbt does, why Parquet beats CSV for analytics, and what a table format (Delta, Iceberg) adds.",
   "The 4 dbt built-in tests plus volume and freshness checks. State the grain of one table you know."],
}
for k, notes_list in NOTES.items():
    secs = L[k]['lesson']['sections']
    assert len(secs) == len(notes_list), (k, len(secs), len(notes_list))
    for sec, n in zip(secs, notes_list):
        sec['note'] = n

# Short one-liners for the Learn hub cards (the full summary shows on the lesson page)
CARDS = {
 'ds_stats': 'Spread, sampling, tests, p-values, errors, confidence intervals.',
 'ds_prob': 'Bayes, counting, expected value and the core distributions.',
 'ds_ab': 'Design, size and read experiments; debug metric drops.',
 'sql': 'Joins, GROUP BY, window functions and the interview classics.',
 'pandas': 'SQL ideas in pandas: groupby, merge, pivot, dates.',
 'ds_numpy': 'Shapes, broadcasting, masks and vectorized code.',
 'ds_ml': 'Workflow, overfitting, models, metrics and leakage.',
 'ds_de': 'Schemas, ELT, Parquet, idempotent loads, data tests.',
}
ORDER = ['ds_stats', 'ds_prob', 'ds_ab', 'sql', 'pandas', 'ds_numpy', 'ds_ml', 'ds_de']
for k in ORDER:
    les = L[k]['lesson']
    les['card'] = CARDS[k]
    assert len(CARDS[k]) <= 64, (k, len(CARDS[k]))
    for i, q in enumerate(les['quiz']):
        assert len(q['options']) == 4 and len(set(q['options'])) == 4, (k, i)
        assert 0 <= q['answer'] < 4 and q['explain'], (k, i)
    assert len(les['quiz']) >= 5, (k, len(les['quiz']))
out = [dict(key=k, **L[k]) for k in ORDER]
txt = json.dumps(out, ensure_ascii=False)
assert '\u2014' not in txt, 'em dash found'
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lc', 'data', 'ds_lessons.js')
lab_txt = json.dumps(SQL_LAB, ensure_ascii=False)
assert '\u2014' not in lab_txt
open(p, 'w').write('window.LC_DS_LESSONS = ' + txt + '\nwindow.LC_SQL_LAB = ' + lab_txt + '\nwindow.LC_PD_LAB = ' + json.dumps(PD_TASKS, ensure_ascii=False) + '\n')
n_try = sum(len(s.get('tryit', [])) for k in ORDER for s in L[k]['lesson']['sections'])
print('wrote', os.path.normpath(p), len(txt), 'bytes;', n_try, 'exercises;', n_sql, 'SQL playground tasks')
