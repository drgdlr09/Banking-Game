from bank import Bank, GAME_DAYS

def show_customer(c):
    print()
    if c.kind == "deposit":
        print(" [ DEPOSIT SLIP ] ")
    else:
        print(" [ WITHDRAWAL SLIP ] ")
    print(f"Name: {c.name}")
    print(f"Amount: ${c.amount}")
    print("[ ID CARD ]")
    print(f"Name: {c.id_name}")
    print(f"ID #: {c.id_number}")
    if c.kind == "withdraw":
        print(" [ BANK RECORDS ]")
        print(f"Name: {c.account.name}")
        print(f"ID #: {c.account.id_number}")
        print(f"Balance: ${c.account.balance:,}")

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
            choice = ask("approve[a]   deny[d]   ledger[l] >", ["a", "d", "l"])
            while choice == "l":
                bank.show_ledger()
                choice = ask("approve[a]   deny[d]   ledger[l] >", ["a", "d", "l"])
            approved = (choice == "a")
            if c.kind == "deposit":
                message = bank.handle_deposit(c, approved)
            else:
                message = bank.handle_withdrawal(c, approved)
            print(message)
        bank.show_ledger()
        input("\n[ENTER] for next day.")
        bank.day += 1
    print("\nThe 30 days are over!")

play()
            

