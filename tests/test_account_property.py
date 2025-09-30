from decimal import Decimal
from hypothesis import given, strategies as st
from autotestai_playground.account import Account

money = st.decimals(min_value=0.01, max_value=1000, places=2)

@given(a=money, b=money)
def test_deposit_then_withdraw_returns_expected_balance(a, b):
    # Assume we never withdraw more than we deposit
    if b > a:
        b = a
    acc = Account("PBT", 0)
    acc.deposit(a)
    acc.withdraw(b)
    # Rounds to cents, but arithmetic is exact with Decimal
    assert acc.balance == (Decimal(str(a)) - Decimal(str(b))).quantize(Decimal("0.01"))

@given(money)
def test_balance_never_negative_after_valid_ops(amount):
    acc = Account("PBT", 0)
    acc.deposit(amount)
    if amount > 0:
        acc.withdraw(amount)
    assert acc.balance >= Decimal("0.00")