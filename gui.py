from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QButtonGroup
from accounts import Account, SavingAccount
import sys


# -------------------------
# LOGIN WINDOW
# -------------------------
class LoginWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi("page1.ui", self)

        self.loginButton.clicked.connect(self.handle_login)

    def handle_login(self):
        name = self.userName.text()

        if not name:
            self.welcomeLabel.setText("Please enter a username.")
            return

        self.bank = BankingWindow(name)
        self.bank.show()
        self.close()


# -------------------------
# BANKING WINDOW
# -------------------------
class BankingWindow(QtWidgets.QWidget):
    def __init__(self, username):
        super().__init__()
        uic.loadUi("page2.ui", self)

        self.username = username

        self.checking = Account(username, 0)
        self.savings = SavingAccount(username)

        self.current_action = None

        # ACTION BUTTONS
        self.depositButton.setCheckable(True)
        self.withdrawButton.setCheckable(True)
        self.transferButton.setCheckable(True)

        self.actionGroup = QButtonGroup(self)
        self.actionGroup.setExclusive(True)
        self.actionGroup.addButton(self.depositButton)
        self.actionGroup.addButton(self.withdrawButton)
        self.actionGroup.addButton(self.transferButton)

        self.depositButton.clicked.connect(lambda: self.set_action("deposit"))
        self.withdrawButton.clicked.connect(lambda: self.set_action("withdraw"))
        self.transferButton.clicked.connect(lambda: self.set_action("transfer"))

        # FROM GROUP
        self.fromGroup = QButtonGroup(self)
        self.fromGroup.setExclusive(True)
        self.fromGroup.addButton(self.userChecking)
        self.fromGroup.addButton(self.userSavings)

        # TO GROUP
        self.toGroup = QButtonGroup(self)
        self.toGroup.setExclusive(True)
        self.toGroup.addButton(self.toChecking)
        self.toGroup.addButton(self.toSavings)

        self.submitButton.clicked.connect(self.handle_submit)
        self.logoutButton.clicked.connect(self.handle_logout)

        self.update_display()
        self.set_transfer_mode(False)

    def set_action(self, action):
        self.current_action = action
        self.set_transfer_mode(action == "transfer")

    def set_transfer_mode(self, enabled):
        self.toChecking.setEnabled(enabled)
        self.toSavings.setEnabled(enabled)
        self.toLabel.setEnabled(enabled)

        if not enabled:
            self.toChecking.setChecked(False)
            self.toSavings.setChecked(False)

    def update_display(self):
        self.liveChecking.setText(f"${self.checking.get_balance():.2f}")
        self.liveSavings.setText(f"${self.savings.get_balance():.2f}")

    def handle_submit(self):
        try:
            amount = float(self.userAmount.text())
        except ValueError:
            self.statusLabel.setText("Enter a valid number")
            return

        if amount <= 0 or self.current_action is None:
            self.statusLabel.setText("Select action + amount")
            return

        # FROM
        if self.userChecking.isChecked():
            sender = self.checking
        elif self.userSavings.isChecked():
            sender = self.savings
        else:
            self.statusLabel.setText("Select FROM account")
            return

        # -------------------------
        # DEPOSIT
        # -------------------------
        if self.current_action == "deposit":
            sender.deposit(amount)
            self.statusLabel.setText("Deposit successful")

        # -------------------------
        # WITHDRAW
        # -------------------------
        elif self.current_action == "withdraw":
            if sender.withdraw(amount):
                self.statusLabel.setText("Withdraw successful")
            else:
                self.statusLabel.setText("Insufficient funds")

        # -------------------------
        # TRANSFER
        # -------------------------
        elif self.current_action == "transfer":

            # TO ACCOUNT
            if self.toChecking.isChecked():
                receiver = self.checking
            elif self.toSavings.isChecked():
                receiver = self.savings
            else:
                self.statusLabel.setText("Select TO account")
                return

            # prevent same account transfer
            if sender == receiver:
                self.statusLabel.setText("Cannot transfer to same account")
                return

            # FIX: savings available balance check
            if isinstance(sender, SavingAccount):
                if amount > sender.get_available_balance():
                    self.statusLabel.setText("Insufficient available savings funds")
                    return

            # execute transfer
            if sender.withdraw(amount):
                receiver.deposit(amount)
                self.statusLabel.setText("Transfer successful")
            else:
                self.statusLabel.setText("Insufficient funds")

        self.update_display()

    def handle_logout(self):
        self.close()
        self.login = LoginWindow()
        self.login.show()


# -------------------------
# MAIN
# -------------------------
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())