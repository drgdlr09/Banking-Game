import random

GAME_DAYS = 30
STARTING_CASH = 15000

FIRST = ["John", "Brian", "Alex", "Chris", "Emily", "Bob", "David", "Jimmy", "Laura", "Sarah", "Bea", "Dev", "Beth", "Evelyn", "Charlie"]
LAST = ["Smith", "Johnson", "Patel", "Brown", "Liu", "Parker", "Miller", "Green", "Jones", "Garcia", "Potts", "Wilson", "Arthur", "Davis", "White"]

def make_id():
    return f"{random.randint(100, 999)}-{random.randint(1000, 9999)}"

def random_name():
    return f"{random.choice(FIRST)} {random.choice(LAST)}"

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
            if kind == "withdraw":
                customers.append(self.make_withdrawal())
            else:
                customers.append(self.make_deposit())

        return customers   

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
        self.account = None

    def __str__(self):
        return f"{self.kind.upper()}: {self.name} wants ${self.amount:,}"
    
if __name__ == "__main__":  
    bank = Bank()
    bank.show_ledger()
    for c in bank.todays_customers():
        print(c, "| has account:", c.account is not None)

    