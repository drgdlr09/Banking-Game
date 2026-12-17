from bank import Bank, GAME_DAYS, STARTING_CASH, final_rank

def show_customer(c):
    print()
    if c.kind == "deposit":
        print(" [ DEPOSIT SLIP ] ")
        print(f"Name: {c.name}")
        print(f"Amount: ${c.amount:,}")
    elif c.kind == "withdraw":
        print(" [ WITHDRAWAL SLIP ] ")
        print(f"Name: {c.name}")
        print(f"Amount: ${c.amount:,}")
    else:
        print(" [ LOAN APPLICATION ]")
        print(f"Name: {c.name}")
        print(f"Job: {c.job}")
        print(f"Income: ${c.stated_income:,} per month (they say)")
        print(f"Amount: ${c.amount:,}")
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
        print(f"Monthly pay: ${c.paystub_income:,}")
        print(" [ CREDIT REPORT ] ")
        print(f"Credit score: {c.credit_score} (300 = awful, 850 = perfect)")

def ask(prompt, valid):
    while True:
        choice = input(prompt).strip().lower()
        if choice in valid:
            return choice
        print("Please type one of: ", ", ".join(valid))

def show_ending(bank, reason):
    print("\n=========================")
    if reason == "insolvent":
        print("The bank owes more than it owns. Regulators shut you down!")
    elif reason == "reputation":
        print("Nobody in town trusts you with their money anymore. You are forced to shut down your bank.")
    elif reason == "bank_run":
        print("BANK RUN! Everyone wants their money and the vault is empty.")
    else:
        print("Congratulations! You made it through all 30 days!")

    bank.show_ledger()

    print("\n======== RUN SUMMARY ========")
    s = bank.stats
    print(f"Loans made / repaid / defaulted: {s['loans_made']} / {s['loans_repaid']} / {s['defaults']}")
    print(f"Interest earned: ${s['interest_earned']:,.0f}")
    print(f"Losses: ${s['losses']:,.0f}")
    print(f"Fines: ${s['fines']:,.0f}")
    print(f"Frauds Caught / Frauds Missed: {s['frauds_caught']} / {s['frauds_missed']}")

    if reason is None:
        growth = bank.net_worth() - STARTING_CASH
        print(f"\nRANK: {final_rank(growth)}")
    else:
        print("\nRANK: Shut Down")

def play():
    bank = Bank()
    reason = None
    while bank.day <= GAME_DAYS:
        print(f"\n========== DAY {bank.day} ==========")
        for m in bank.start_day():
            print(m)
        for m in bank.todays_news:
            print(m)
        for c in bank.todays_customers():
            show_customer(c)
            if c.kind == "loan":
                prompt = "approve[a] half[h]  deny[d]   ledger[l] > "
                options =  ["a", "h", "d", "l"]
            else:
                prompt = "approve[a]  deny[d]   ledger[l] > "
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

        reason = bank.check_game_over()
        if reason is not None:
            break

        bank.show_ledger()
        input("\n[ENTER] for next day.")
        bank.day += 1

    show_ending(bank, reason)

play()
            

