class Account:
    """一个账户：余额和能改余额的操作打包在一起。

    - __init__(self, holder)：把 self.holder 设成 holder，self.balance 设成 0
    - deposit(self, amount)：把 amount 加进 self.balance，返回新的 balance
    - withdraw(self, amount)：如果 amount 比 self.balance 大，余额不变并返回字符串 'Insufficient funds'；
      否则从 self.balance 里减掉 amount，返回新的 balance
    """

    def __init__(self, holder):
        raise NotImplementedError

    def deposit(self, amount):
        raise NotImplementedError

    def withdraw(self, amount):
        raise NotImplementedError
