from ex1 import Account


def test_new_account_has_holder_and_zero_balance():
    a = Account('Kirk')
    assert a.holder == 'Kirk'
    assert a.balance == 0


def test_new_account_stores_holder_and_balance_in_its_own_attribute_table():
    a = Account('Kirk')
    assert vars(a) == {'holder': 'Kirk', 'balance': 0}


def test_each_new_account_gets_its_own_holder_and_balance_entry():
    a = Account('Kirk')
    b = Account('Spock')
    assert vars(a) == {'holder': 'Kirk', 'balance': 0}
    assert vars(b) == {'holder': 'Spock', 'balance': 0}


def test_init_creates_balance_on_each_instance_not_on_the_class():
    assert 'balance' not in vars(Account)
    assert 'balance' in vars(Account('Kirk'))


def test_deposit_returns_the_new_balance():
    a = Account('Kirk')
    assert a.deposit(20) == 20
    assert a.balance == 20
    assert a.deposit(5) == 25


def test_withdraw_returns_the_rest():
    a = Account('Kirk')
    a.deposit(100)
    assert a.withdraw(90) == 10
    assert a.balance == 10


def test_withdraw_more_than_balance_keeps_balance_and_returns_message():
    a = Account('Kirk')
    a.deposit(100)
    assert a.withdraw(101) == 'Insufficient funds'
    assert a.balance == 100


def test_withdraw_exactly_all_the_money_leaves_zero():
    a = Account('Kirk')
    a.deposit(50)
    assert a.withdraw(50) == 0
    assert a.balance == 0


def test_two_accounts_do_not_share_balance():
    kirk = Account('Kirk')
    spock = Account('Spock')
    kirk.deposit(100)
    assert kirk.balance == 100
    assert spock.balance == 0


def test_touching_one_instance_does_not_change_another():
    a = Account('Kirk')
    b = Account('Spock')
    a.balance = 7
    assert b.balance == 0


def test_both_instances_keep_their_own_balance_entry_after_deposits():
    kirk = Account('Kirk')
    spock = Account('Spock')
    kirk.deposit(30)
    spock.deposit(3)
    assert vars(kirk) == {'holder': 'Kirk', 'balance': 30}
    assert vars(spock) == {'holder': 'Spock', 'balance': 3}
