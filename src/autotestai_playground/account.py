from __future__ import annotations
from decimal import Decimal, ROUND_HALF_UP, getcontext

getcontext().prec = 28  # default precision

def to_cents(x) -> Decimal:
    d = Decimal(str(x))
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

class InsufficientFunds(Exception):
    pass

class Account:
    def __init__(self, owner: str, opening_balance=0):
        self.owner = owner
        self._balance = to_cents(opening_balance)
        if self._balance < Decimal("0.00"):
            raise ValueError("Opening balance cannot be negative")

    @property
    def balance(self) -> Decimal:
        return self._balance

    def deposit(self, amount) -> None:
        amount = to_cents(amount)
        if amount <= Decimal("0.00"):
            raise ValueError("Deposit must be positive")
        self._balance = to_cents(self._balance + amount)

    def withdraw(self, amount) -> None:
        amount = to_cents(amount)
        if amount <= Decimal("0.00"):
            raise ValueError("Withdrawal must be positive")
        if self._balance - amount < Decimal("0.00"):
            raise InsufficientFunds("Not enough balance")
        self._balance = to_cents(self._balance - amount)

    def transfer(self, other: 'Account', amount) -> None:
        if not isinstance(other, Account):
            raise TypeError("other must be an Account")
        # withdraw first (may raise)
        self.withdraw(amount)
        # then deposit
        other.deposit(amount)

    def __repr__(self):
        return f"Account(owner={self.owner!r}, balance={str(self._balance)})"