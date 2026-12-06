import random

GAME_DAYS = 30
STARTING_CASH = 15000

FIRST = ["John", "Brian", "Alex", "Chris", "Emily", "Bob", "David", "Jimmy", "Laura", "Sarah", "Bea", "Dev", "Beth", "Evelyn", "Charlie"]
LAST = ["Smith", "Johnson", "Patel", "Brown", "Liu", "Parker", "Miller", "Green", "Jones", "Garcia", "Potts", "Wilson", "Arthur", "Davis", "White"]

def make_id():
    return f"{random.randint(100, 999)}-{random.randint(1000, 9999)}"

def random_name():
    return f"{random.choice(FIRST)} {random.choice(LAST)}"

def similar_name(name):
    first, last = name.split(" ")
    if random.random() < 0.5:
        new_first = random.choice(FIRST)
        while new_first == first:
            new_first = random.choice(FIRST)
        return f"{new_first} {last}"
    else:
        new_last = random.choice(LAST)
        while new_last == last:
            new_last = random.choice(LAST)
        return f"{first} {new_last}"

def tweak_id(id_number):
    chars = list(id_number)
    i = random.randint(0, len(chars) - 1)
    while chars[i] == "-":
        i = random.randint(0, len(chars) - 1)
    new_digit = str(random.randint(0, 9))
    while new_digit == chars[i]:
        new_digit = str(random.randint(0, 9))
    chars[i] = new_digit
    return "".join(chars)


class Account:
    def __init__(self, name, balance, id_number):
        self.name = name
        self.balance = balance
        self.id_number = id_number

class Bank:
    def __init__(self):
        self.day = 1
        self.reputation = 50
        self.accounts = []
        self.loans = []
        self.complaints = []

        for i in range(10):
            acct = Account(random_name(), random.randint(1000, 8000), make_id())
            self.accounts.append(acct)

        self.cash = self.total_deposits() + STARTING_CASH

    def total_deposits(self):
        total = 0
        for acct in self.accounts:
            total += acct.balance
        return total

    def net_worth(self):
        return self.cash - self.total_deposits()

    def make_withdrawal(self):
        acct = random.choice(self.accounts)
        amount = min(acct.balance, random.randint(100, 3000))
        c = Customer("withdraw", acct.name, acct.name, acct.id_number, amount)
        c.account = acct

        roll = random.random()
        if roll < 0.1:
            c.imposter = True
            if random.random() < 0.5:
                c.id_name = similar_name(acct.name)
            else:
                c.id_number = tweak_id(acct.id_number)
        elif roll < 0.2:
            c.amount = acct.balance + random.randint(200, 2000)

        return c


    def make_deposit(self):
        amount = random.randint(100, 5000)
        if random.random() < 0.6:
            acct = random.choice(self.accounts)
            c = Customer("deposit", acct.name, acct.name, acct.id_number, amount)
            c.account = acct
        else:
            name = random_name()
            c = Customer("deposit", name, name, make_id(), amount)
        return c

    def todays_customers(self):
        customers = []
        count = random.randint(4, 6)
        for i in range(count):
            kind = random.choice(["deposit", "withdraw"])
            if kind == "withdraw" and len(self.accounts) > 0:
                customers.append(self.make_withdrawal())
            else:
                customers.append(self.make_deposit())

        return customers   

    def change_rep(self, amount):
        self.reputation = max(0, min(100, self.reputation + amount))

    def handle_deposit(self, c, approved):
        if approved:
            if c.account is None:
                acct = Account(c.name, 0, c.id_number)
                c.account = acct
                self.accounts.append(acct)
            c.account.balance += c.amount
            self.cash += c.amount
            self.change_rep(1)
            return f"Deposited ${c.amount:,} for {c.name}."
        else:
            self.change_rep(-2)
            return f"{c.name} takes their money to another bank."

    def handle_withdrawal(self, c, approved):
        has_enough = c.amount <= c.account.balance
        if not approved:
            if c.impostor:
                return "Good catch! The ID doesn't match. The impostor runs off."
            if not has_enough:
                return f"Correct! {c.name} only has ${c.account.balance:,}"
            self.change_rep(-6)
            return f"Your customers are angry you refused to pay someone back the money you owe them."
            
        if self.cash < c.amount:
            self.change_rep(-10)
            return "The vault doesn't have enough cash! Your other clients are worried..."
            
        self.cash -= c.amount

        if c.impostor:
            self.complaints.append((c.account.name, c.amount))
            return f"Paid out ${c.amount:,}"

        paid_from_account = min(c.amount, c.account.balance)
        c.account.balance -= paid_from_account
        lost = c.amount - paid_from_account
        if c.account.balance <= 0 and c.account in self.accounts:
            self.acounts.remove(c.account)

        if lost > 0:
            return f"Paid {c.name} ${c.amount:,}, but they only had #{paid_from_account:,}. You lost ${lost:,}!"

        return f"Paid {c.name} ${c.amount:,}."
        
    def start_day(self):
        messages = []
        for name, amount in self.complaints:
            messages.append(f"{name} says they never withdrew ${amount:,}! You paid an impostor!!")
            self.change_rep(-4)
        self.complaints = []
        return messages
        
    def show_ledger(self):
        print("----- LEDGER -----")
        print(f"Day:                    {self.day}/{GAME_DAYS}")
        print(f"Cash in vault:          ${self.cash:,}")
        print(f"Owed to depositors:     ${self.total_deposits():,}")
        print(f"Net worth:              ${self.net_worth():,}")
        print(f"Reputation:             {self.reputation}/100")


class Customer:
    def __init__(self, kind, name, id_name, id_number, amount):
        self.kind = kind
        self.name = name
        self.id_name = id_name
        self.id_number = id_number
        self.amount = amount
        self.impostor = False
        self.account = None

    def __str__(self):
        return f"{self.kind.upper()}: {self.name} wants ${self.amount:,}"
    
if __name__ == "__main__":  
    bank = Bank()
    bank.show_ledger()
    for c in bank.todays_customers():
        print(c, "| has account:", c.account is not None)

    