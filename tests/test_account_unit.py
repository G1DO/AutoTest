import pytest
from decimal import Decimal
from autotestai_playground.account import Account, InsufficientFunds

def test_opening_balance_must_not_be_negative():
    with pytest.raises(ValueError):
        Account("Zeyad", opening_balance=-1)

def test_deposit_increases_balance():
    acc = Account("Zeyad", 10)
    acc.deposit(5.125)  # rounds to 5.13
    assert acc.balance == Decimal("15.13")

def test_withdraw_decreases_balance():
    acc = Account("Zeyad", 10)
    acc.withdraw(3.33)
    assert acc.balance == Decimal("6.67")

def test_cannot_overdraw():
    acc = Account("Zeyad", 5)
    with pytest.raises(InsufficientFunds):
        acc.withdraw(10)

@pytest.mark.parametrize("bad", [0, -1, -0.01])
def test_deposit_must_be_positive(bad):
    acc = Account("A")
    with pytest.raises(ValueError):
        acc.deposit(bad)

@pytest.mark.parametrize("bad", [0, -1, -0.01])
def test_withdraw_must_be_positive(bad):
    acc = Account("A", 10)
    with pytest.raises(ValueError):
        acc.withdraw(bad)