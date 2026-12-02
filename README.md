# Expense Splitter with Settlement Optimization

A Python desktop app that tracks shared expenses among group members, calculates each person's net balance, and generates the fewest payments needed to settle all debts.

## Features
- Add group members and log expenses with a payer, amount, and custom split
- Calculates net balance for each person (who is owed and who owes)
- Greedy settlement algorithm that minimizes the number of transactions
- Clean GUI built with Tkinter

## Tech Stack
- Python 3
- Tkinter
- Object-Oriented Design

## How to Run
Make sure Python 3 is installed, then run:

```
python expense_splitter.py
```

## How It Works
1. Add group members in Step 1
2. Log each expense with who paid, the amount, and who shares it
3. Click **Calculate Settlement** to see net balances and the optimized payment plan

## Future Improvements
- Unequal split amounts
- Export settlement plan to CSV or PDF
