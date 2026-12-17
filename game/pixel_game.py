import textwrap
import pyxel
from bank import Bank, GAME_DAYS, STARTING_CASH, final_rank

W, H = 320, 240
PAPER_X, PAPER_W, PAPER_H = 90, 140, 170
PAPER_CLOSED = -(PAPER_H - 16)

def wrap(lines, width):
    out = []
    for line in lines:
        out += textwrap.wrap(line, width) or [""]
    return out

def draw_lines(x, y, lines, color):
    for i, line in enumerate(lines):
        pyxel.text(x, y + i * 8, line, color)

def center_x(x, w, text):
    return x + (w - len(text) * 4) // 2

def draw_card(x, y, w, h, color, title, lines):
    pyxel.rect(x, y, w, h, color)
    pyxel.rectb(x, y, w, h, 0)
    pyxel.text(x + 6, y + 6, title, 1)
    draw_lines(x + 6, y + 18, lines, 0)

def rrect(x, y, w, h, r, col):
    """Filled rectangle with rounded corners of radius r."""
    pyxel.rect(x + r, y, w - 2 * r, h, col)
    pyxel.rect(x, y + r, w, h - 2 * r, col)
    pyxel.circ(x + r, y + r, r, col)
    pyxel.circ(x + w - 1 - r, y + r, r, col)
    pyxel.circ(x + r, y + h - 1 - r, r, col)
    pyxel.circ(x + w - 1 - r, y + h - 1 - r, r, col)

def big_text_image(text, color, bg=15):
    """Draw text once onto a small image so it can be blown up with blt."""
    img = pyxel.Image(len(text) * 4, 6)
    img.cls(bg)
    img.text(0, 0, text, color)
    return img

def draw_big_text(cx, cy, img, scale, bg=15):
    """Draw img scaled up, centered on (cx, cy). bg is see-through."""
    pyxel.blt(cx - img.width / 2, cy - img.height / 2, img, 0, 0,
              img.width, img.height, bg, scale=scale)

def draw_id_card(x, y, name, id_number):
    w, h = 120, 64
    pyxel.rect(x, y, w, h, 7)
    pyxel.rectb(x, y, w, h, 0)
    pyxel.text(x + 6, y + 5, "ID CARD", 0)

    px, py, pw, ph = x + 6, y + 14, 30, 42
    pyxel.rect(px, py, pw, ph, 6)
    pyxel.clip(px, py, pw, ph)
    cx = px + pw // 2
    pyxel.circ(cx, py + 14, 8, 0)
    pyxel.elli(cx - 14, py + 26, 29, 30, 0)
    pyxel.clip()
    pyxel.rectb(px, py, pw, ph, 0)

    draw_lines(px + pw + 6, py + 4, [name, id_number, "", "EXP 12/29"], 0)

class Button:
    def __init__(self, x, y, w, h, label, color, inner=7, text_color=7):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.label = label
        self.color = color
        self.inner = inner
        self.text_color = text_color
        self.label_img = big_text_image(label, text_color)

    def hovered(self):
        return(self.x <= pyxel.mouse_x < self.x + self.w and self.y <= pyxel.mouse_y < self.y + self.h)

    def clicked(self):
        return pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT) and self.hovered()

    def draw(self):
        ring = 2 if self.hovered() else 1
        rrect(self.x, self.y, self.w, self.h, 6, self.color)
        rrect(self.x + 3, self.y + 3, self.w - 6, self.h - 6, 4, self.inner)
        rrect(self.x + 3 + ring, self.y + 3 + ring, self.w - 6 - 2 * ring,
              self.h - 6 - 2 * ring, 4 - ring, self.color)
        draw_big_text(self.x + self.w / 2, self.y + self.h / 2, self.label_img, 2)

class App:
    def __init__(self):
        pyxel.init(W, H, title="Daily Ledger")
        pyxel.mouse(True)
        self.setup_sounds()

        self.bank = Bank()
        self.reason = None
        self.message = ""
        self.report = []
        self.closing = []
        self.customers = []
        self.index = 0

        self.news_lines = ["Nothing much to report today.", "Enjoy this quiet day."]
        self.news_day = 1
        self.paper_open = False
        self.paper_y = PAPER_CLOSED

        self.approve_btn = Button(16, 176, 90, 44, "APPROVE", 3)
        self.half_btn = Button(115, 176, 90, 44, "HALF", 10, inner=0, text_color=0)
        self.deny_btn = Button(214, 176, 90, 44, "DENY", 8)

        self.state = "title"
        pyxel.run(self.update, self.draw)

    def setup_sounds(self):
        pyxel.sounds[0].set("c3e3g3", "ppp", "666", "nnf", 6)
        pyxel.sounds[1].set("f2c2", "ss", "55", "nf", 12)
        pyxel.sounds[2].set("e3g3c4", "ttt", "666", "nnn", 8)

    def start_new_day(self):
        self.report = self.bank.start_day()
        if self.bank.todays_news:
            self.news_lines = self.bank.todays_news
            self.news_day = self.bank.day
            self.paper_open = True
            pyxel.play(3, 2)
        self.customers = self.bank.todays_customers()
        self.index = 0
        self.state = "morning"

    def current(self):
        return self.customers[self.index]

    def update(self):
        target = 0 if self.paper_open else PAPER_CLOSED
        self.paper_y += (target - self.paper_y) * 0.25

        clicked = pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT)

        if self.state not in ("title", "gameover") and clicked and self.on_paper_tab():
            self.paper_open = not self.paper_open
            return
        if self.paper_open:
            return

        if self.state == "title":
            if clicked:
                self.start_new_day()
        elif self.state == "morning":
            if clicked:
                self.state = "customer"
        elif self.state == "customer":
            self.update_customer()
        elif self.state == "result":
            if clicked:
                self.next_customer()
        elif self.state == "closing":
            if clicked:
                self.after_closing()

    def on_paper_tab(self):
        tab_y = int(self.paper_y) + PAPER_H - 16
        return (PAPER_X <= pyxel.mouse_x < PAPER_X + PAPER_W and
                tab_y <= pyxel.mouse_y < tab_y + 16)

    def update_customer(self):
        c = self.current()
        choice = None
        if self.approve_btn.clicked():
            choice = "a"
        elif self.deny_btn.clicked():
            choice = "d"
        elif c.kind == "loan" and self.half_btn.clicked():
            choice = "h"
        if choice is None:
            return

        pyxel.play(3, 1 if choice == "d" else 0)
        if c.kind == "loan":
            self.message = self.bank.handle_loan(c, choice)
        elif c.kind == "deposit":
            self.message = self.bank.handle_deposit(c, choice == "a")
        else:
            self.message = self.bank.handle_withdrawal(c, choice == "a")
        self.state = "result"

    def next_customer(self):
        self.index += 1
        if self.index < len(self.customers):
            self.state = "customer"
        else:
            self.closing = self.bank.end_day()
            self.reason = self.bank.check_game_over()
            self.state = "closing"

    def after_closing(self):
        if self.reason is not None:
            self.state = "gameover"
            return
        self.bank.day += 1
        if self.bank.day > GAME_DAYS:
            self.state = "gameover"
        else:
            self.start_new_day()

    def draw(self):
        if self.state == "title":
            self.draw_title()
            return
        self.draw_table()
        if self.state == "morning":
            self.draw_panel("GOOD MORNING", self.report or ["A quiet night at the bank."])
        elif self.state == "customer":
            self.draw_customer()
        elif self.state == "result":
            self.draw_customer()
            self.draw_panel("RESULT", [self.message])
        elif self.state == "closing":
            self.draw_panel("CLOSING TIME", self.closing)
        elif self.state == "gameover":
            self.draw_gameover()
            return
        self.draw_paper()

    def draw_title(self):
        pyxel.cls(1)
        lines = [("THE DAILY LEDGER", 90, 10), ("A small-town banking game", 104, 7), ("Make transactions. Watch out for impostors.", 128, 6), ("Survive 30 days without going broke.", 138, 6)]
        for text, y, col, in lines:
            pyxel.text(center_x(0, W, text), y, text, col)
        hint = "CLICK TO OPEN THE BANK"
        if pyxel.frame_count % 30 < 20:
            pyxel.text(center_x(0, W, hint), 170, hint, 10)

    def draw_table(self):
        pyxel.cls(4)
        for y in range (40, H, 40):
            pyxel.rect(0, y, W, 2, 2)
        pyxel.rect(6, 6, 64, 14, 9)
        pyxel.rectb(6, 6, 64, 14, 0)
        pyxel.text(11, 10, f"DAY {self.bank.day}/{GAME_DAYS}", 0)
        level = self.bank.chaos()
        pyxel.text(6, 26, "CHAOS", 7)
        for i in range(11):
            color = 13
            if i < level:
                if i < 5:
                    color = 11
                elif i < 8:
                    color = 10
                else:
                    color = 8
            if level == 11 and pyxel.frame_count % 10 < 5:
                color = 7
            pyxel.rect(30 + i * 6, 24, 5, 10, color)
        status = f"${self.bank.cash:,.0f}    REP {self.bank.reputation}"
        sw = len(status) * 4 + 10
        pyxel.rect(W - sw - 6, 6, sw, 14, 1)
        pyxel.rectb(W - sw - 6, 6, sw, 14, 0)
        pyxel.text(W - sw - 1, 10, status, 7)

    def draw_customer(self):
        c = self.current()
        draw_id_card(14, 44, c.id_name, c.id_number)
        draw_card(140, 30, 168, 132, 7, self.card_title(c), self.card_lines(c))
        pyxel.text(14, 114, f"CUSTOMER {self.index + 1} OF {len(self.customers)}", 7)
        self.approve_btn.draw()
        self.deny_btn.draw()
        if c.kind == "loan":
            self.half_btn.draw()

    def card_title(self, c):
        titles = {"loan": "LOAN REQUEST", "withdraw": "WITHDRAWAL", "deposit": "DEPOSIT"}
        return titles[c.kind]

    def card_lines(self, c):
        if c.kind == "loan":
            return [
                f"NAME     {c.name}",
                f"JOB      {c.job}",
                f"SAYS     ${c.stated_income:,}/month",
                f"PAY STUB ${c.paystub_income:,}/month",
                f"CREDIT  {c.credit_score}/850",
                f"AMOUNT  ${c.amount:,}",
                f"PURPOSE {c.purpose}",
                f"TERMS   {c.rate:.1%}, {c.term} days",
                "",
                f"Earn ${c.amount * c.rate:,.0f} if repaid",
            ]
        elif c.kind == "withdraw":
            return [
                f"NAME     {c.name}",
                f"AMOUNT   ${c.amount:,}",
                "",
                "BANK RECORDS:",
                f"NAME     {c.account.name}",
                f"ID #     {c.account.id_number}",
                f"BALANCE: ${c.account.balance:,}",
            ]
        else:
            status = "Returning customer" if c.account else "New customer"
            return [
                f"NAME     {c.name}",
                f"AMOUNT   ${c.amount:,}",
                "",
                status,
            ]

    def draw_panel(self, title, lines, hint = "CLICK TO CONTINUE"):
        lines = wrap(lines, 54)[:22]
        h = 38 + len(lines) * 8
        x, y, w = 40, (H - h) // 2, 240
        pyxel.rect(x, y, w, h, 7)
        pyxel.rectb(x, y, w, h, 0)
        pyxel.text(x + 8, y + 8, title, 1)
        draw_lines(x + 8, y + 20, lines, 0)
        pyxel.text(x + 8, y + h - 12, hint, 13)

    def draw_paper(self):
        x, y, w, h = PAPER_X, int(self.paper_y), PAPER_W, PAPER_H
        pyxel.rect(x, y, w, h, 7)
        pyxel.rectb(x, y, w, h, 0)
        title = "THE DAILY LEDGER"
        pyxel.text(center_x(x, w, title), y + 8, title, 0)
        pyxel.line(x + 6, y + 17, x + w - 7, y + 17, 0)
        pyxel.text(x + 8, y + 21, f"DAY {self.news_day} EDITION", 13)
        headline = self.news_lines[0].replace("NEWS FLASH: ", "")
        body = wrap([headline], 31) + [""] + wrap(self.news_lines[1:], 31)
        draw_lines(x + 8, y + 33, body[:14], 0)
        label = "^ PUSH BACK UP ^" if self.paper_open else "v THE DAILY LEDGER v"
        pyxel.line(x + 6, y + h -17, x + w - 7, y + h -17, 13)
        pyxel.text(center_x(x, w, label), y + h - 11, label, 1)

    def draw_gameover(self):
        s = self.bank.stats
        if self.reason is None:
            growth = self.bank.net_worth() - STARTING_CASH
            title = "CONGRATS! YOU MADE IT! RANK: " + final_rank(growth)
        else:
            endings = {
                "insolvent": "SHUT DOWN: the bank owes more than it owns.",
                "reputation": "SHUT DOWN: nobody trusts you anymore.",
                "bank_run": "BANK RUN! The vault is empty.",
            }
            title = endings[self.reason]
        lines = [
            f"Net worth: ${self.bank.net_worth():,.0f}",
            f"Loans made/repaid/defaulted: {s['loans_made']}/{s['loans_repaid']}/{s['defaults']}",
            f"Interest earned: ${s['interest_earned']:,.0f}",
            f"Losses: ${s['losses']:,.0f}   Fines: ${s['fines']:,.0f}",
            f"Frauds caught/missed: {s['frauds_caught']}/{s['frauds_missed']}",
        ]
        self.draw_panel(title, lines, "THANKS FOR PLAYING!")

App()

