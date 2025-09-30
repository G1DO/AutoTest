from decimal import Decimal
from autotestai_playground.account import Account

def test_transfer_between_accounts():
    a = Account("Alice", 20)
    b = Account("Bob", 5)
    a.transfer(b, 7.25)  # 7.25

    assert a.balance == Decimal("12.75")
    assert b.balance == Decimal("12.25")