import random

GAME_DAYS = 30
STARTING_CASH = 150000

FIRST = {"John", "Brian", "Alex", "Chris", "Emily", "Bob", "David", "Jimmy", "Laura", "Sarah", "Bea", "Dev", "Beth", "Evelyn", "Charlie"}
LAST = {"Smith", "Johnson", "Patel", "Brown", "Liu", "Parker", "Miller", "Green", "Jones", "Garcia", "Potts", "Wilson", "Arthur", "Davis", "Green"}

def make_id():
    return f"{random.randint(100, 999)}-{random.randint(1000, 9999)}"

def random_name():
    return f"{random.choice(FIRST)} {random.choice(LAST)}"

