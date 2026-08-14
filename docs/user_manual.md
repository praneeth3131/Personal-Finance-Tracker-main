# Personal Finance Tracker — User Manual

## 1. Getting Started

### 1.1 Creating an Account
To start using the Personal Finance Tracker, sign up with your name, email, and phone number. During signup, you can optionally set your monthly income, which is used later to calculate your savings rate and generate budget recommendations.

### 1.2 Logging In
Use your registered email and password to log in. The system issues a JWT token that authenticates all your requests. If your token expires, simply log in again to get a new one.

## 2. Managing Accounts

### 2.1 What is an Account?
An account represents a place where your money lives — for example, a savings account, a checking account, or a credit card. Every transaction you record belongs to exactly one account.

### 2.2 Account Types
The tracker supports three account types:
- **Savings** — for money you're setting aside
- **Checking** — for everyday spending
- **Credit** — for credit card balances

### 2.3 Adding a New Account
Go to the Accounts tab and click "Add Account." Enter an account name (e.g., "HDFC Savings"), select the account type, choose a currency, and set a starting balance. The account will now appear on your dashboard.

### 2.4 Viewing Account Balances
Your dashboard shows the current balance of every account. Balances update automatically whenever you record a transaction — you never need to manually adjust them.

## 3. Recording Transactions

### 3.1 What is a Transaction?
A transaction is any money movement — either a debit (money going out) or a credit (money coming in) — linked to one of your accounts.

### 3.2 Transaction Categories
Every transaction must be assigned a category:
- **Food** — groceries, dining out, food delivery
- **Transport** — fuel, cab fares, public transit, vehicle maintenance
- **Utilities** — electricity, water, internet, phone bills
- **Entertainment** — movies, subscriptions, hobbies
- **Health** — medical expenses, insurance, pharmacy
- **Salary** — income from employment
- **Other** — anything that doesn't fit the above categories

### 3.3 Adding a Transaction
Go to the Transactions tab, click "Add Transaction," and fill in:
- The account it belongs to
- The amount
- Whether it's a debit or credit
- The category
- A description and merchant name (optional but recommended)
- The transaction date

Once saved, the linked account's balance updates immediately — a debit decreases the balance, and a credit increases it.

### 3.4 Editing or Deleting a Transaction
You can edit or delete any transaction from the Transactions tab. Editing or deleting a transaction automatically recalculates the affected account's balance.

## 4. Setting Budgets

### 4.1 What is a Budget?
A budget is a spending limit you set for a specific category, for a specific month and year. For example, you might set a ₹6,000 budget for the "Food" category in July 2026.

### 4.2 How to Set a Monthly Budget
Go to the Budgets tab, click "Set Budget," choose a category, enter your monthly limit, and select the month and year. You can only have one budget per category per month — if you try to create a duplicate, the system will ask if you want to update the existing one instead.

### 4.3 Budget Alerts
The system automatically monitors your spending against your budgets and triggers two types of alerts:
- **Warning (80%)** — triggered when you've spent 80% of your budgeted amount for a category
- **Exceeded (100%)** — triggered when you've spent 100% or more of your budgeted amount

Alerts appear on your dashboard so you can adjust your spending before the month ends.

### 4.4 Editing a Budget
You can update a budget's limit at any time during the month. Updating the limit does not delete alert history — past alerts remain on record.

## 5. Understanding Your Dashboard

### 5.1 Income vs. Expenses
The dashboard shows a summary of total income (credits) versus total expenses (debits) for the current month, along with your net cash flow.

### 5.2 Spending by Category
A breakdown chart shows how much you've spent in each category this month, helping you spot where your money is going.

### 5.3 Budget Progress Bars
For each category with an active budget, a progress bar shows how much of your limit you've used, color-coded green (under 80%), yellow (80–99%), and red (100%+).

## 6. Key Financial Concepts

### 6.1 Savings Rate
Your savings rate is the percentage of your income you keep rather than spend, calculated as (income − expenses) ÷ income × 100. A higher savings rate means you're building wealth faster.

### 6.2 Discretionary vs. Fixed Expenses
Fixed expenses are recurring costs you can't easily change, like rent or loan EMIs. Discretionary expenses — like dining out or entertainment — are the easiest place to cut back if you're over budget.

### 6.3 Emergency Fund
Financial experts recommend keeping 3–6 months of expenses in an easily accessible account for emergencies, separate from your regular spending accounts.

### 6.4 The 50/30/20 Rule
A popular budgeting guideline: allocate 50% of income to needs, 30% to wants, and 20% to savings. You can use this as a reference point when setting your category budgets.

## 7. Frequently Asked Questions

**Q: Can I have more than one budget for the same category in the same month?**
A: No. The system enforces one budget per category per month per user.

**Q: What happens if I delete an account that has transactions?**
A: All transactions linked to that account are removed as well, since a transaction cannot exist without a parent account.

**Q: Does the app support multiple currencies?**
A: Each account has its own currency setting, but the dashboard currently aggregates totals assuming a single primary currency.

**Q: How is my account balance calculated?**
A: It starts from the balance you set when creating the account, then every credit transaction adds to it and every debit transaction subtracts from it, in chronological order.
