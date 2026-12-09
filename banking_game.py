from bank import Bank, GAME_DAYS

def show_customer(c):
    print()
    if c.kind == "deposit":
        print(" [ DEPOSIT SLIP ] ")
        print(f"Name: {c.name}")
        print(f"Amount: ${c.amount}")
    elif c.kind == "withdraw":
        print(" [ WITHDRAWAL SLIP ] ")
        print(f"Name: {c.name}")
        print(f"Amount: ${c.amount}")
    else:
        print(" [ LOAN APPLICATION ]")
        print(f"Name: {c.name}")
        print(f"Job {c.job}")
        print(f"Income: ${c.stated_income} per month (they say)")
        print(f"Amount: ${c.amount}")
        print(f"Purpose: {c.purpose}")
        print(f"Terms: {c.rate:.1%} interest over {c.term} days")
        print(f"You'd earn ${c.amount * c.rate:,.0f} if they repay.")

    print(" [ ID CARD ] ")
    print(f"Name: {c.id_name}")
    print(f"ID #: {c.id_number}")

    if c.kind == "withdraw":
        print(" [ BANK RECORDS ]")
        print(f"Name: {c.account.name}")
        print(f"ID #: {c.account.id_number}")
        print(f"Balance: ${c.account.balance:,}")
    elif c.kind == "loan":
        print(" [PAY STUB ] ")
        print(f"Monthly pay: ${c.paystub_income}")
        print(" [ CREDIT REPORT ] ")
        print(f"Credit score: {c.credit_score} (300 = awful, 850 = perfect)")

def ask(prompt, valid):
    while True:
        choice = input(prompt).strip().lower()
        if choice in valid:
            return choice
        print("Please type one of: ", ", ".join(valid))

def play():
    bank = Bank()
    while bank.day <= GAME_DAYS:
        print(f"\n========== DAY {bank.day} ==========")
        for m in bank.start_day():
            print(m)
        for c in bank.todays_customers():
            show_customer(c)
            if c.kind == "loan":
                prompt = ask("approve[a] half[h]  deny[d]   ledger[l] >")
                options =  ["a", "h", "d", "l"]
            else:
                prompt = ask("approve[a]  deny[d]   ledger[l] >")
                options = ["a", "d", "l"]

            choice = ask(prompt, options)
            while choice == "l":
                bank.show_ledger()
                choice = ask(prompt, options)

            if c.kind == "loan":
                message = bank.handle_loan(c, choice)
            elif c.kind == "deposit":
                message = bank.handle_deposit(c, choice == "a")
            else:
                message = bank.handle_withdrawal(c, choice == "a")
            print(message)

        print("\n [ CLOSING TIME ] ")
        for m in bank.end_day():
            print(m)

        bank.show_ledger()
        input("\n[ENTER] for next day.")
        bank.day += 1
    print("\nThe 30 days are over!")

play()
            

