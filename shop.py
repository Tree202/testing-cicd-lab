def calc_pay(price):
    """商城满减计算：满 100 元减 20 元（带完整防御校验）"""
    # 拦截空值或非数字（布尔值在 Python 里属于数字子类，也一并拦住）
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        raise ValueError("价格必须是数字")
    # 拦截负数
    if price < 0:
        raise ValueError("价格不能为负数")
    # 满 100 减 20（使用 round 规避二进制小数微误差）
    if price >= 100:
        return round(price - 20, 2)
    return round(price, 2)


def checkout(price, bank_pay_func):
    """下单结账：先算实付金额，再调用银行接口扣款"""
    amount = calc_pay(price)
    ok = bank_pay_func(amount)  # 调用传入的扣款函数（测试时可替换成 Mock 假银行！）
    if ok:
        return {"status": "已支付", "paid": amount}
    return {"status": "支付失败", "paid": 0}
# 经 PR 质量门禁验证通过
