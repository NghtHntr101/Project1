class Account:
    def __init__(self, name, balance=0):
        self.__account_name = name
        self.__account_balance = balance
        self.set_balance(self.__account_balance)

    def deposit(self, amount):
        if amount <= 0:
            return False
        self.__account_balance += amount
        return True

    def withdraw(self, amount):
        if amount <= 0 or amount > self.__account_balance:
            return False
        self.__account_balance -= amount
        return True

    def get_balance(self):
        return self.__account_balance

    def get_name(self):
        return self.__account_name

    def set_balance(self, value):
        if value < 0:
            self.__account_balance = 0
        else:
            self.__account_balance = value   # FIXED TYPO

    def set_name(self, value):
        self.__account_name = value

    def __str__(self):
        return f'Account name = {self.get_name()}, Account balance = {self.get_balance():.2f}'


class SavingAccount(Account):
    MINIMUM = 100
    RATE = 0.02

    def __init__(self, name):
        super().__init__(name, SavingAccount.MINIMUM)
        self.__deposit_count = 0

    def get_available_balance(self):
        return max(0, self.get_balance() - SavingAccount.MINIMUM)

    def apply_interest(self):
        if self.__deposit_count >= 5:
            interest = self.get_balance() * SavingAccount.RATE
            self.set_balance(self.get_balance() + interest)
            self.__deposit_count = 0
        else:
            self.__deposit_count += 1

    def deposit(self, amount):
        if amount > 0:
            super().deposit(amount)
            self.__deposit_count += 1

            if self.__deposit_count == 5:
                self.apply_interest()

            return True
        return False

    def withdraw(self, amount):
        if amount > 0 and (self.get_balance() - amount) >= SavingAccount.MINIMUM:
            return super().withdraw(amount)
        return False

    def set_balance(self, value):
        if value < SavingAccount.MINIMUM:
            super().set_balance(SavingAccount.MINIMUM)
        else:
            super().set_balance(value)

    def __str__(self):
        return f'SAVING ACCOUNT: {super().__str__()}'