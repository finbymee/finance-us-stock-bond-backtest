# bond_valuation_basic.py
# 初学者友好版 - 债券理论价格计算

# 第1步：导入必要的库
import pandas as pd
import numpy as np

# 第2步：设置债券参数（根据题目要求）
print("=== 债券参数设置 ===")
face_value = 100        # 债券面值：$100
coupon_rate = 0.03      # 票面利率：3%（写为0.03）
years = 10              # 债券期限：10年
coupon_payment = face_value * coupon_rate  # 每年利息：$100 × 3% = $3
print(f"面值: ${face_value}")
print(f"票面利率: {coupon_rate*100}%")
print(f"期限: {years}年")
print(f"年利息: ${coupon_payment}")

# 第3步：输入2019年底的10年期国债收益率
print("\n=== 输入折现率 ===")
# 这是你从数据中找到的值，假设为1.92%
# 你需要用你实际找到的值替换下面的数字
discount_rate = 0.0192  # 1.92%转换为小数
print(f"10年期国债收益率（折现率）: {discount_rate*100}%")

# 第4步：计算债券理论价格（使用循环，易于理解）
print("\n=== 计算理论价格 ===")
print("计算方法：现金流折现")
print("每年现金流：利息$3（第1-10年）+ 面值$100（第10年）")

# 初始化总价格为0
total_price = 0

# 计算每年的现金流现值并累加
for year in range(1, years + 1):
    if year < years:
        # 第1-9年：只有利息
        cash_flow = coupon_payment
        present_value = cash_flow / ((1 + discount_rate) ** year)
        print(f"第{year}年：利息${cash_flow:.2f}，现值${present_value:.2f}")
        total_price += present_value
    else:
        # 第10年：利息 + 面值
        cash_flow = coupon_payment + face_value
        present_value = cash_flow / ((1 + discount_rate) ** year)
        print(f"第{year}年：利息${coupon_payment:.2f} + 面值${face_value} = ${cash_flow:.2f}，现值${present_value:.2f}")
        total_price += present_value

print(f"\n债券理论价格（10年期，3%票面利率）: ${total_price:.2f}")

# 第5步：与平价债券比较
# 平价债券：价格 = 面值
par_value = face_value
print(f"\n平价债券价格: ${par_value:.2f}")
difference = total_price - par_value

if difference > 0:
    print(f"该债券溢价：${difference:.2f} (溢价{difference/par_value*100:.2f}%)")
    print("原因：票面利率(3%) > 市场利率({:.2f}%)".format(discount_rate*100))
elif difference < 0:
    print(f"该债券折价：${abs(difference):.2f} (折价{abs(difference)/par_value*100:.2f}%)")
    print("原因：票面利率(3%) < 市场利率({:.2f}%)".format(discount_rate*100))
else:
    print("该债券平价交易")