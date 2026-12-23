import unittest
from unittest.mock import Mock
from shop import calc_pay, checkout


class TestShop(unittest.TestCase):
    def test_normal_discount(self):
        """用例 1（正常流）：满 100 减 20"""
        self.assertEqual(calc_pay(120), 100)

    def test_boundary_100_and_99_99(self):
        """用例 2（边界值）：刚好 100 减 20，差一分钱 99.99 不减"""
        self.assertEqual(calc_pay(100), 80)
        self.assertEqual(calc_pay(99.99), 99.99)

    def test_decimal_precision(self):
        """用例 3（小数精度）：100.1 减 20 必须精准等于 80.1"""
        self.assertEqual(calc_pay(100.1), 80.1)

    def test_reject_negative_price(self):
        """用例 4（异常防呆）：负数价格必须主动报错，绝不能倒贴钱"""
        with self.assertRaises(ValueError):
            calc_pay(-50)

    def test_reject_string_and_none(self):
        """用例 5（异常防呆）：字符串和空值 None 必须主动报错"""
        with self.assertRaises(ValueError):
            calc_pay("abc")
        with self.assertRaises(ValueError):
            calc_pay(None)

    def test_checkout_with_mock_bank(self):
        """用例 6（Mock 假银行测试）：不连真银行、不真扣钱，分别演戏测试成功与失败"""
        # 剧本 A：让假银行演「扣款成功（返回 True）」
        fake_bank_ok = Mock(return_value=True)
        res_ok = checkout(120, fake_bank_ok)
        self.assertEqual(res_ok, {"status": "已支付", "paid": 100})
        # 还能验证：checkout 传给假银行的金额是不是刚好 100 元（而不是没减的原价 120）！
        fake_bank_ok.assert_called_once_with(100)

        # 剧本 B：让假银行演「余额不足（返回 False）」
        fake_bank_fail = Mock(return_value=False)
        res_fail = checkout(120, fake_bank_fail)
        self.assertEqual(res_fail, {"status": "支付失败", "paid": 0})


if __name__ == "__main__":
    unittest.main()
