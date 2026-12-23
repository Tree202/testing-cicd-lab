from shop import calc_pay

# 用例 1：消费 120 元，预期确定结果应该是 100 元
assert calc_pay(120) == 100

# 用例 2：刚好消费 100 元，预期确定结果应该是 80 元
assert calc_pay(100) == 80

print("全部回归测试用例通过！")
