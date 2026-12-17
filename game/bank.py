import random

GAME_DAYS = 30
STARTING_CASH = 15000

LOAN_SPREAD = 0.06
STAFF_WAGES = 100

FIRST = ["John", "Brian", "Alex", "Chris", "Emily", "Bob", "David", "Jimmy", "Laura", "Sarah", "Bea", "Dev", "Beth", "Evelyn", "Charlie"]
LAST = ["Smith", "Johnson", "Patel", "Brown", "Liu", "Parker", "Miller", "Green", "Jones", "Garcia", "Potts", "Wilson", "Arthur", "Davis", "White"]
JOBS = {
    "Teacher": (3200, 4500), 
    "Nurse": (4000, 6000), 
    "Factory worker": (2800, 4000),
    "Software developer": (6000, 10000),
    "Retail clerk": (2000, 2800),
    "Delivery driver": (2200, 3200),
    }
PURPOSES = {
    "Buy a car": 0.0,
    "Home repairs": 0.0,
    "College tuition": 0.02,
    "Start a food truck business": 0.06,
    "Pay off other debts": 0.08,
    "Rather not say": 0.12,
    }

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
        self.reserve_ratio = 0.1
        self.base_rate = 0.05
        self.accounts = []
        self.loans = []
        self.complaints = []
        self.default_mult = 1.0
        self.deposit_mult = 1.0
        self.withdraw_mult = 1.0
        self.loan_mult = 1.0
        self.next_news_day = 3
        self.failed_payments = 0
        self.stats = {
            "loans_made": 0,
            "loans_repaid": 0,
            "defaults": 0,
            "interest_earned": 0,
            "losses": 0,
            "fines": 0,
            "frauds_caught": 0,
            "frauds_missed": 0,
            }

        for i in range(10):
            acct = Account(random_name(), random.randint(1000, 8000), make_id())
            self.accounts.append(acct)

        self.cash = self.total_deposits() + STARTING_CASH

    def total_deposits(self):
        total = 0
        for acct in self.accounts:
            total += acct.balance
        return total



    def make_withdrawal(self):
        acct = random.choice(self.accounts)
        amount = int(min(acct.balance, int(random.randint(100, 3000)) * self.chaos_scale()))
        c = Customer("withdraw", acct.name, acct.name, acct.id_number, amount)
        c.account = acct

        roll = random.random()
        if roll < 0.1:
            c.impostor = True
            if random.random() < 0.5:
                c.id_name = similar_name(acct.name)
            else:
                c.id_number = tweak_id(acct.id_number)
        elif roll < 0.2:
            c.amount = acct.balance + random.randint(200, 2000)

        return c


    def make_deposit(self):
        amount = int(random.randint(100, 5000) * self.chaos_scale())
        if len(self.accounts) > 0 and random.random() < 0.6:
            acct = random.choice(self.accounts)
            c = Customer("deposit", acct.name, acct.name, acct.id_number, amount)
            c.account = acct
        else:
            name = random_name()
            c = Customer("deposit", name, name, make_id(), amount)
        return c

    def make_loan(self):
        job = random.choice(list(JOBS))
        low, high = JOBS[job]
        income = random.randint(low, high)

        stated = income
        if random.random() < 0.2:
            stated = int(income * random.uniform(1.3, 2.0))

        score = int(random.gauss(670, 85))
        score = max(350, min(850, score))

        amount = int(random.randrange(1000, 12001, 500) * self.chaos_scale())
        purpose = random.choice(list(PURPOSES))
        term = random.choice([10, 12, 15, 20])
        rate = self.base_rate + LOAN_SPREAD + max(0, 760 - score) / 1500

        risk = 0.03 + max(0, 720 - score) / 400 * 0.45
        if amount / income > 2:
            risk += min(0.4, 0.06 * (amount / income - 2))
        if stated > income * 1.15:
            risk += 0.20
        risk += PURPOSES[purpose]
        risk = max(0.01, min(0.9, risk))

        name = random_name()
        c = Customer("loan", name, name, make_id(), amount)
        c.job = job
        c.stated_income = stated
        c.paystub_income = income
        c.credit_score = score
        c.purpose = purpose
        c.term = term
        c.rate = rate
        c.risk = risk
        return c

    def todays_customers(self):
        customers = []
        count = random.randint(4, 6) + self.chaos() // 3
        for i in range(count):
            weights = [3 * self.deposit_mult, 2.5 * self.withdraw_mult, 2.5 * self.loan_mult]
            kind = random.choices(["deposit", "withdraw", "loan"], weights = weights)[0]
            if kind == "withdraw" and len(self.accounts) > 0:
                customers.append(self.make_withdrawal())
            elif kind == "loan":
                customers.append(self.make_loan())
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
                self.stats["frauds_caught"] += 1
                return "Good catch! The ID doesn't match. The impostor runs off."
            if not has_enough:
                return f"Correct! {c.name} only has ${c.account.balance:,}"
            self.change_rep(-6)
            return f"Your customers are angry you refused to pay someone back the money you owe them."
            
        if self.cash < c.amount:
            self.change_rep(-10)
            self.failed_payments += 1
            return "The vault doesn't have enough cash! Your other clients are worried..."
            
        self.cash -= c.amount

        if c.impostor:
            self.complaints.append((c.account.name, c.amount))
            self.stats["frauds_missed"] += 1
            self.stats["losses"] += c.amount
            return f"Paid out ${c.amount:,}"

        paid_from_account = min(c.amount, c.account.balance)
        c.account.balance -= paid_from_account
        lost = c.amount - paid_from_account
        if c.account.balance <= 0 and c.account in self.accounts:
            self.accounts.remove(c.account)

        if lost > 0:
            self.stats["losses"] += lost
            return f"Paid {c.name} ${c.amount:,}, but they only had ${paid_from_account:,}. You lost ${lost:,}!"

        return f"Paid {c.name} ${c.amount:,}."

    def handle_loan(self, c, choice):
        if choice == "d":
            if c.risk < 0.12:
                self.change_rep(-2)
                return f"{c.name} looked like a safe borrower. They go to a rival bank instead."
            return f"Loan denied. {c.name} leaves."
    
        amount = c.amount
        risk = c.risk
        if choice == "h":
            amount = c.amount // 2
            risk = c.risk * 0.8

        if self.cash < amount:
            return "You don't have enough cash in the vault to lend that!"

        self.cash -= amount
        self.loans.append(Loan(c.name, amount, c.rate, c.term, risk))
        self.stats["loans_made"] += 1
        self.change_rep(1)
        return f"Lent ${amount:,} to {c.name} at {c.rate:.1%} over {c.term} days."

    def loan_book(self):
        total = 0
        for loan in self.loans:
            total += loan.amount_left()
        return total

    def net_worth(self):
        return self.cash + self.loan_book() - self.total_deposits()

    def start_day(self):
        self.todays_news = []
        messages = []
        for name, amount in self.complaints:
            messages.append(f"{name} says they never withdrew ${amount:,}! You paid an impostor!!")
            self.change_rep(-4)
        self.complaints = []

        paid_today = 0
        for loan in self.loans[:]:
            chance = min(0.95, loan.risk * self.default_mult)
            daily_chance = 1 - (1 - chance) ** (1 / loan.term)
            if random.random() < daily_chance:
                lost = loan.amount_left()
                self.stats["defaults"] += 1
                self.stats["losses"] += lost
                self.loans.remove(loan)
                messages.append(f"{loan.borrower} defaulted! You lost ${lost:,.0f}.")
            else:
                pay = loan.payment()
                self.cash += pay
                paid_today += pay
                self.stats["interest_earned"] += pay - loan.principal / loan.term
                loan.days_paid += 1
                if loan.is_paid_off():
                    self.stats["loans_repaid"] += 1
                    self.loans.remove(loan)
                    self.change_rep(1)
                    messages.append(f"{loan.borrower} paid off their loan!")
        if paid_today > 0:
            messages.insert(0, f"Loan payments received ${paid_today:,.0f}")

        if self.day >= self.next_news_day:
            events = [self.news_recession, self.news_expansion, self.news_reserve_up, self.news_reserve_down, self.news_rate_hike, self.news_rate_cut, self.news_inflation, self.news_bank_run]
            if self.chaos() >= 7:
                events += [self.news_hyperinflation, self.news_gold_rush, self.news_pet_takeover]
            event = random.choice(events)
            self.todays_news = event()

            boost = 1 + self.chaos() / 10
            self.default_mult = 1 + (self.default_mult - 1) * boost
            self.withdraw_mult = 1 + (self.withdraw_mult - 1) * boost
            self.deposit_mult = 1 + (self.deposit_mult - 1) * boost
            self.loan_mult = 1 + (self.loan_mult - 1) * boost
            self.default_mult = max(0.3, min(2.2, self.default_mult))
            self.withdraw_mult = max(0.3, min(4, self.withdraw_mult))
            self.deposit_mult = max(0.3, min(4, self.deposit_mult))
            self.loan_mult = max(0.3, min(4, self.loan_mult))
            self.base_rate = min(0.15, self.base_rate)
            self.next_news_day = self.day + max(1, 4 - self.chaos() // 3)

        return messages

    def required_reserves(self):
        return self.reserve_ratio * self.total_deposits()

    def end_day(self):
        messages = []

        interest = self.total_deposits() * self.base_rate * 0.01
        self.cash -= STAFF_WAGES + interest
        messages.append(f"Paid staff ${STAFF_WAGES} and depositor interest ${interest:,.0f}.")

        need = self.required_reserves()
        if self.cash < need:
            fine = 50 + 0.1 * (need - self.cash)
            self.cash -= fine
            self.stats["fines"] += fine
            self.change_rep(-3)
            messages.append(f"RESERVE VIOLATION! You needed ${need:,.0f}, but only had ${self.cash:,.0f}. You were fined ${fine:,.0f}.")
        else:
            messages.append(f"Reserves OK (${self.cash:,.0f} in vault, ${need:,.0f} required).")

        self.default_mult += (1 - self.default_mult) * 0.15
        self.withdraw_mult += (1 - self.withdraw_mult) * 0.15
        self.deposit_mult += (1 - self.deposit_mult) * 0.15
        self.loan_mult += (1 - self.loan_mult) * 0.15

        return messages

    def news_recession(self):
        self.default_mult *= 1.8
        self.withdraw_mult *= 1.3
        self.deposit_mult *= 0.7
        return ["NEWS FLASH: RECESSION HITS THE REGION", "Layoffs everywhere. Borrowers are much more likely to default."]

    def news_expansion(self):
        self.default_mult *= 0.6
        self.loan_mult *= 1.3
        self.deposit_mult *= 1.4
        return ["NEWS FLASH: ECONOMY IS BOOMING!", "People are making a lot of money and want to put more money in the bank and apply for loans."]

    def news_reserve_up(self):
        old = self.reserve_ratio
        self.reserve_ratio = min(0.3, self.reserve_ratio + 0.05)
        return ["NEWS FLASH: FED RAISES RESERVE REQUIREMENT: WHAT DOES THIS MEAN FOR BANKS?", f"Banks must now keep {self.reserve_ratio:.0%} of deposits in the vault (was {old:.0%} before)."]

    def news_reserve_down(self):
        old = self.reserve_ratio
        self.reserve_ratio = max(0.05, self.reserve_ratio - 0.05)
        return ["NEWS FLASH: FED LOWERS RESERVE REQUIREMENT: WHAT HAPPENS TO THE BANKS?", f"Banks must now keep {self.reserve_ratio:.0%} of deposits in the vault (was {old:.0%} before)."]
        
    def news_rate_hike(self):
        self.base_rate += 0.02
        self.loan_mult *= 0.7
        self.deposit_mult *= 1.4
        return ["NEWS FLASH: CENTRAL BANK HIKES INTEREST RATES: ECONOMISTS ADVISE AGAINST BORROWING", f"Base rate is now {self.base_rate:.0%}. New loans will earn more, but less people want to borrow."]

    def news_rate_cut(self):
        self.base_rate = max(0.01, self.base_rate - 0.02)
        self.loan_mult *= 1.5
        self.deposit_mult *= 0.8
        return ["NEWS FLASH: CENTRAL BANK LOWERS INTEREST RATES: BORROWERS OVERJOYED", f"Base rate is now {self.base_rate:.0%}. New loans will earn less, but more people want to borrow."]

    def news_inflation(self):
        self.withdraw_mult *= 1.6
        self.loan_mult *= 1.3
        self.base_rate += 0.01
        return ["NEWS FLASH: INFLATION ARRIVES! HOW WILL THIS AFFECT YOUR MONEY?", "Prices rise, so people pull cash out and borrow more."]

    def news_bank_run(self):
        self.withdraw_mult *= 2.5
        return ["NEWS FLASH: A BANK'S WORST NIGHTMARE!? PEOPLE RUSH TO BANKS TO TAKE OUT THEIR MONEY", "Panic! Everyone wants their money."]

    def news_hyperinflation(self):
        self.withdraw_mult *= 2.5
        self.loan_mult *= 2
        self.base_rate += 0.05
        return ["NEWS FLASH: HYPERINFLATION! A LOAF OF BREAD NOW COSTS $700", "Everyone wants cash NOW and loans NOW to afford to buy stuff."]

    def news_gold_rush(self):
        self.deposit_mult *= 3
        return ["NEWS FLASH: GOLD FOUND UNDER TOWN HALL", "Nearly half the towns residents are rich now and want to deposit their money."]

    def news_pet_takeover(self):
        old = self.reserve_ratio
        self.reserve_ratio = random.choice([0.05, 0.15, 0.25, 0.3])
        return ["NEWS FLASH: CENTRAL BANK FIRES ALL ITS ECONOMISTS AND REPLACES THEM WITH CATS AND DOGS", f"A poodle has set the reserve ratio to {self.reserve_ratio:.0%}. Who's a good boy?"]

    def check_game_over(self):
        if self.net_worth() < 0:
            return "insolvent"
        if self.reputation <= 0:
            return "reputation"
        if self.failed_payments >= 3:
            return "bank_run"
        return None

    def chaos(self):
        return min(11, 1 + (self.day - 1) * 10 // (GAME_DAYS - 1))

    def chaos_scale(self):
        return 1 + (self.chaos() - 1) * 0.1
    
    def show_ledger(self):
        print("----- LEDGER -----")
        print(f"Day:                    {self.day}/{GAME_DAYS}")
        print(f"Cash in vault:          ${self.cash:,.0f}")
        print(f"Owed to depositors:     ${self.total_deposits():,}")
        print(f"Net worth:              ${self.net_worth():,.0f}")
        print(f"Reputation:             {self.reputation}/100")
        print(f"Loans outstanding:      ${self.loan_book():,.0f}  ({len(self.loans)} loans)")
        print(f"Reserves needed:        ${self.required_reserves():,.0f}   ({self.reserve_ratio:.0%} of deposits)")


class Customer:
    def __init__(self, kind, name, id_name, id_number, amount):
        self.kind = kind
        self.name = name
        self.id_name = id_name
        self.id_number = id_number
        self.amount = amount
        self.impostor = False
        self.account = None
        self.job = ""
        self.stated_income = 0
        self.paystub_income = 0
        self.credit_score = 0
        self.purpose = ""
        self.term = 0
        self.rate = 0.0
        self.risk = 0.0

    def __str__(self):
        return f"{self.kind.upper()}: {self.name} wants ${self.amount:,}"


class Loan:
    def __init__(self, borrower, principal, rate, term, risk):
        self.borrower = borrower
        self.principal = principal
        self.rate = rate
        self.term = term
        self.risk = risk
        self.days_paid = 0

    def payment(self):
        one_day_payment = self.principal * (1 + self.rate) / self.term
        return one_day_payment

    def amount_left(self):
        principal_owed = self.principal * (self.term - self.days_paid) / self.term
        return principal_owed

    def is_paid_off(self):
        return self.days_paid >= self.term


def final_rank(growth):
    if growth >= 15000:
        return "Brilliant Banker"
    elif growth >= 8000:
        return "Pillar of the Community"
    elif growth >= 3000:
        return "Solid Banker"
    elif growth >= 0:
        return "Making Ends Meets"
    else:
        return "Barely Afloat"


