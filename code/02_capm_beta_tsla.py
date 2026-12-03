import pandas as pd
import numpy as np

# =======================
# 0. 基本设置：时间区间
# =======================
start_date = "2019-01-01"
end_date   = "2024-01-01"

# =======================
# 1. 读取宝洁 PG 数据，算月度收益 R_i
# =======================

# 这里假设你导出的 PG_monthly_price.csv 第一列是日期索引
pg = pd.read_csv("D:\虚拟C盘\TSLA_monthly_price.csv", parse_dates=[0], index_col=0)

# 只保留时间窗口
pg = pg.loc[(pg.index >= start_date) & (pg.index <= end_date)].copy()

# 选择价格列：优先用 Adj Close，没有就用 Close
if 'Adj Close' in pg.columns:
    pg_price = pg['Adj Close']
else:
    pg_price = pg['Close']

# 计算宝洁的月度收益率 R_i
pg_ret = pg_price.pct_change().dropna()
pg_ret.name = "R_i"

print("PG 月度收益（前几行）：")
print(pg_ret.head())

# =======================
# 2. 读取 S&P 500 数据，算月度收益 R_m
# =======================

# 假设你的标普数据在 sp500.csv 里：
#   - 有一列是日期：比如 'date'
#   - 有一列是价格：比如 'S&P Comp.P'
sp = pd.read_csv(r"D:\虚拟C盘\NASDAQ_monthly_price.csv")  # 如果文件名不同，在这里改

# 把日期转成 datetime，并设为 index
# 如果你的日期列叫别的名字，比如 'Date' 或 'DATE'，这里要改
sp['Date'] = pd.to_datetime(sp['Date'])
sp = sp.set_index('Date')

# 只保留时间窗口
sp = sp.loc[(sp.index >= start_date) & (sp.index <= end_date)].copy()

# 如果是日度数据，可以先转成月度：取每月最后一个交易日
# sp = sp.resample('M').last()

# 选择标普价格列（这里假设叫 'S&P Comp.P'，按你的实际列名改）
sp_price = sp['Close']

# 计算市场月度收益率 R_m
sp_ret = sp_price.pct_change().dropna()
sp_ret.name = "R_m"

print("\nNASDAQ 月度收益（前几行）：")
print(sp_ret.head())

# =======================
# 3. 对齐 R_i 和 R_m 的日期
# =======================

# 合并到一个 DataFrame，只保留都有数据的月份
rets = pd.concat([pg_ret, sp_ret], axis=1, join='inner').dropna()

print("\n对齐后的收益数据（前几行）：")
print(rets.head())

# =======================
# 4. 用协方差/方差公式计算 Beta
# =======================

Ri = rets['R_i'].values
Rm = rets['R_m'].values

# 样本协方差和样本方差（ddof=1 代表除以 n-1）
cov_im = np.cov(Ri, Rm, ddof=1)[0, 1]
var_m  = np.var(Rm, ddof=1)

beta_cov = cov_im / var_m

print("\n用协方差/方差公式算的 Beta =", beta_cov)

# =======================
# 5. 用线性回归（最小二乘）再算一次 Beta（可选）
# =======================

# 拟合：R_i = a + b * R_m
b, a = np.polyfit(Rm, Ri, 1)
beta_reg = b

print("用回归方法算的 Beta =", beta_reg)

Rm = rets['R_m']   # 合并后那张 rets 表里的市场收益
E_Rm = Rm.mean()
print("市场月度平均收益率 E[Rm] =", E_Rm)

rf = pd.read_excel("D:\虚拟C盘\TB3MS.csv.xlsx")
rf['observation_date'] = pd.to_datetime(rf['observation_date'])
rf = rf.set_index('observation_date')

# 保留 2019-2024 时间段
rf = rf.loc[(rf.index >= start_date) & (rf.index <= end_date)]

# 转月度（如果是日度）
# rf = rf.resample('M').last()

# 转成小数格式
rf_rate = rf['TB3MS'] / 100.0

# 月度无风险利率
Rf_monthly = rf_rate.mean()
print("无风险利率（月度） =", Rf_monthly)

beta = beta_reg  # 你算出来的 Beta 数值

# CAPM（月度）
r_monthly = Rf_monthly + beta * (E_Rm - Rf_monthly)
print("CAPM 月度必要回报率 =", r_monthly)

# 转成年化（重要！）
r_annual = (1 + r_monthly)**12 - 1
print("CAPM 年化必要回报率 = {:.4f}".format(r_annual))
