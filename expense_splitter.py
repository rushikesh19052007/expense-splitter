#!/usr/bin/env python
# coding: utf-8

# In[ ]:


import tkinter as tk
from tkinter import ttk, messagebox

class ExpenseSplitter:

    def __init__(self):
        self.people = []
        self.expenses = []

    def add_person(self, name):
        name = name.strip()
        if not name:
            raise ValueError("Name cannot be empty.")
        if name in self.people:
            raise ValueError(f"'{name}' is already added.")
        self.people.append(name)

    def remove_person(self, name):
        if name in self.people:
            self.people.remove(name)
            self.expenses = [e for e in self.expenses if e["paid_by"] != name]
            for e in self.expenses:
                if name in e["split_among"]:
                    e["split_among"].remove(name)

    def add_expense(self, paid_by, amount, split_among):
        if paid_by not in self.people:
            raise ValueError("Payer must be one of the added people.")
        if amount is None or amount <= 0:
            raise ValueError("Amount must be a positive number.")
        if not split_among:
            raise ValueError("Select at least one person to split the expense with.")

        self.expenses.append({
            "paid_by": paid_by,
            "amount": round(float(amount), 2),
            "split_among": list(split_among),
        })

    def calculate_balances(self):
        balances = {p: 0.0 for p in self.people}
        for e in self.expenses:
            share = e["amount"] / len(e["split_among"])
            balances[e["paid_by"]] += e["amount"]
            for person in e["split_among"]:
                balances[person] -= share

        for p in balances:
            balances[p] = round(balances[p], 2)
        return balances

    def settle_balances(self):
        balances = self.calculate_balances().copy()
        transactions = []

        while True:
            max_creditor = max(balances, key=lambda k: balances[k])
            max_debtor = min(balances, key=lambda k: balances[k])

            if balances[max_creditor] <= 0.01 and balances[max_debtor] >= -0.01:
                break

            settled_amount = min(balances[max_creditor], -balances[max_debtor])
            settled_amount = round(settled_amount, 2)

            balances[max_creditor] -= settled_amount
            balances[max_debtor] += settled_amount

            transactions.append((max_debtor, max_creditor, settled_amount))

        return transactions

class ExpenseSplitterGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Expense Splitter with Settlement Optimization")
        self.root.geometry("820x700")
        self.root.minsize(700, 400)
        self.root.resizable(True, True)

        self.splitter = ExpenseSplitter()
        self.split_vars = {}

        outer = tk.Frame(self.root)
        outer.pack(fill="both", expand=True)

        canvas = tk.Canvas(outer, borderwidth=0, highlightthickness=0)
        scrollbar = tk.Scrollbar(outer, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.root = tk.Frame(canvas)
        canvas_window = canvas.create_window((0, 0), window=self.root, anchor="nw")

        def _on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        self.root.bind("<Configure>", _on_frame_configure)

        def _on_canvas_resize(event):
            canvas.itemconfig(canvas_window, width=event.width)
        canvas.bind("<Configure>", _on_canvas_resize)

        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-1, "units"))
        canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(1, "units"))

        self._build_person_section()
        self._build_expense_section()
        self._build_action_buttons()
        self._build_results_section()

    def _build_person_section(self):
        frame = tk.LabelFrame(self.root, text="Step 1: Add Group Members", padx=10, pady=10)
        frame.pack(fill="x", padx=10, pady=5)

        self.name_entry = tk.Entry(frame, width=25)
        self.name_entry.grid(row=0, column=0, padx=5)

        tk.Button(frame, text="Add Person", command=self.add_person).grid(row=0, column=1, padx=5)
        tk.Button(frame, text="Remove Selected", command=self.remove_person).grid(row=0, column=2, padx=5)

        self.people_listbox = tk.Listbox(frame, height=4, width=70, selectmode=tk.SINGLE)
        self.people_listbox.grid(row=1, column=0, columnspan=3, pady=8)

    def _build_expense_section(self):
        frame = tk.LabelFrame(self.root, text="Step 2: Add Expenses", padx=10, pady=10)
        frame.pack(fill="x", padx=10, pady=5)

        tk.Label(frame, text="Paid by:").grid(row=0, column=0, sticky="w")
        self.payer_var = tk.StringVar()
        self.payer_menu = ttk.Combobox(frame, textvariable=self.payer_var, state="readonly", width=18)
        self.payer_menu.grid(row=0, column=1, padx=5)

        tk.Label(frame, text="Amount (Rs.):").grid(row=0, column=2, sticky="w")
        self.amount_entry = tk.Entry(frame, width=12)
        self.amount_entry.grid(row=0, column=3, padx=5)

        tk.Label(frame, text="Split among:").grid(row=1, column=0, sticky="nw", pady=5)
        self.split_frame = tk.Frame(frame)
        self.split_frame.grid(row=1, column=1, columnspan=3, sticky="w")

        tk.Button(frame, text="Add Expense", command=self.add_expense).grid(row=2, column=0, pady=8, sticky="w")

        self.expense_listbox = tk.Listbox(frame, height=5, width=80)
        self.expense_listbox.grid(row=3, column=0, columnspan=4, pady=5)

    def _build_action_buttons(self):
        frame = tk.Frame(self.root)
        frame.pack(fill="x", padx=10, pady=5)

        tk.Button(frame, text="Calculate Settlement", bg="#4CAF50", fg="white",
                  command=self.calculate_settlement, width=20).pack(side="left", padx=5)
        tk.Button(frame, text="Clear All", bg="#e53935", fg="white",
                  command=self.clear_all, width=12).pack(side="left", padx=5)

    def _build_results_section(self):
        frame = tk.LabelFrame(self.root, text="Results", padx=10, pady=10)
        frame.pack(fill="both", expand=True, padx=10, pady=5)

        tk.Label(frame, text="Net Balances:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky="w")
        self.balance_tree = ttk.Treeview(frame, columns=("person", "balance", "status"),
                                          show="headings", height=4)
        self.balance_tree.heading("person", text="Person")
        self.balance_tree.heading("balance", text="Amount (Rs.)")
        self.balance_tree.heading("status", text="Status")
        self.balance_tree.column("person", width=180)
        self.balance_tree.column("balance", width=150)
        self.balance_tree.column("status", width=150)
        self.balance_tree.grid(row=1, column=0, columnspan=3, pady=5)

        tk.Label(frame, text="Optimized Settlement Plan:", font=("Arial", 10, "bold")).grid(
            row=2, column=0, sticky="w", pady=(10, 0))
        self.settle_tree = ttk.Treeview(frame, columns=("payer", "receiver", "amount"),
                                         show="headings", height=5)
        self.settle_tree.heading("payer", text="Pays")
        self.settle_tree.heading("receiver", text="To")
        self.settle_tree.heading("amount", text="Amount (Rs.)")
        self.settle_tree.column("payer", width=180)
        self.settle_tree.column("receiver", width=180)
        self.settle_tree.column("amount", width=150)
        self.settle_tree.grid(row=3, column=0, columnspan=3, pady=5)

    def add_person(self):
        try:
            self.splitter.add_person(self.name_entry.get())
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return
        self.name_entry.delete(0, tk.END)
        self.refresh_people()

    def remove_person(self):
        selection = self.people_listbox.curselection()
        if not selection:
            messagebox.showwarning("No selection", "Select a person to remove.")
            return
        name = self.people_listbox.get(selection[0])
        self.splitter.remove_person(name)
        self.refresh_people()
        self.refresh_expenses()

    def refresh_people(self):
        self.people_listbox.delete(0, tk.END)
        for p in self.splitter.people:
            self.people_listbox.insert(tk.END, p)

        self.payer_menu["values"] = self.splitter.people

        for widget in self.split_frame.winfo_children():
            widget.destroy()
        self.split_vars = {}
        for i, p in enumerate(self.splitter.people):
            var = tk.BooleanVar(value=True)
            cb = tk.Checkbutton(self.split_frame, text=p, variable=var)
            cb.grid(row=i // 4, column=i % 4, sticky="w", padx=3)
            self.split_vars[p] = var

    def add_expense(self):
        payer = self.payer_var.get()
        amount_text = self.amount_entry.get()
        split_among = [p for p, v in self.split_vars.items() if v.get()]

        try:
            amount = float(amount_text)
        except ValueError:
            messagebox.showerror("Error", "Enter a valid numeric amount.")
            return

        try:
            self.splitter.add_expense(payer, amount, split_among)
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        self.expense_listbox.insert(
            tk.END,
            f"{payer} paid Rs.{amount:.2f}  |  split among: {', '.join(split_among)}"
        )
        self.amount_entry.delete(0, tk.END)

    def refresh_expenses(self):
        self.expense_listbox.delete(0, tk.END)
        for e in self.splitter.expenses:
            self.expense_listbox.insert(
                tk.END,
                f"{e['paid_by']} paid Rs.{e['amount']:.2f}  |  split among: {', '.join(e['split_among'])}"
            )

    def calculate_settlement(self):
        if len(self.splitter.people) < 2:
            messagebox.showwarning("Not enough people", "Add at least 2 people first.")
            return
        if not self.splitter.expenses:
            messagebox.showwarning("No expenses", "Add at least 1 expense first.")
            return

        balances = self.splitter.calculate_balances()
        transactions = self.splitter.settle_balances()

        for row in self.balance_tree.get_children():
            self.balance_tree.delete(row)
        for person, bal in balances.items():
            status = "Is owed" if bal > 0 else "Owes" if bal < 0 else "Settled"
            self.balance_tree.insert("", tk.END, values=(person, f"{abs(bal):.2f}", status))

        for row in self.settle_tree.get_children():
            self.settle_tree.delete(row)
        for debtor, creditor, amount in transactions:
            self.settle_tree.insert("", tk.END, values=(debtor, creditor, f"{amount:.2f}"))

    def clear_all(self):
        if messagebox.askyesno("Confirm", "Clear all people and expenses?"):
            self.splitter = ExpenseSplitter()
            self.refresh_people()
            self.refresh_expenses()
            for row in self.balance_tree.get_children():
                self.balance_tree.delete(row)
            for row in self.settle_tree.get_children():
                self.settle_tree.delete(row)

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseSplitterGUI(root)
    root.mainloop()


# In[ ]:




