import pandas as pd
import numpy as np
import os

# ============ 1. 加载数据 ============
folder_path = r'C:\Users\Administrator\Desktop\finance pre'
input_file = "60_40_portfolio_returns_final.csv"
risk_free_file = "risk_free_rate_real.csv"
input_path = os.path.join(folder_path, input_file)
risk_free_path = os.path.join(folder_path, risk_free_file)

print("=" * 70)
print("基准策略绩效计算（为动态策略对比做准备）")
print("=" * 70)

# 读取收益率数据
returns_df = pd.read_csv(input_path)
returns_df['Date'] = pd.to_datetime(returns_df['Date'])

# 读取无风险利率数据
print(f"读取无风险利率数据...")
risk_free_df = pd.read_csv(risk_free_path)
risk_free_df['Date'] = pd.to_datetime(risk_free_df['Date'])

print(f"数据加载成功！")
print(f"收益率数据时间范围：{returns_df['Date'].min().date()} 到 {returns_df['Date'].max().date()}")
print(f"收益率数据月数：{len(returns_df)}")
print(f"无风险利率数据时间范围：{risk_free_df['Date'].min().date()} 到 {risk_free_df['Date'].max().date()}")
print(f"无风险利率数据月数：{len(risk_free_df)}")

# ============ 2. 对齐无风险利率数据 ============
print("\n" + "=" * 70)
print("对齐无风险利率数据")
print("=" * 70)

# 将无风险利率转换为月度数据（如果原始是日度或季度数据）
# 这里假设risk_free_rate列已经是月度利率，直接合并
merged_df = pd.merge(returns_df, risk_free_df, on='Date', how='left')

# 检查无风险利率数据质量
print(f"合并后数据行数：{len(merged_df)}")
print(f"无风险利率缺失值数量：{merged_df['risk_free_rate'].isna().sum()}")

# 对于缺失的无风险利率，使用前向填充或默认值
if merged_df['risk_free_rate'].isna().any():
    print(f"存在缺失的无风险利率，使用前向填充处理...")
    merged_df['risk_free_rate'] = merged_df['risk_free_rate'].ffill()

# 确保无风险利率是年化利率，并转换为月利率
# 假设输入的是年化百分比（如2.0表示2%），需要转换为小数并除以12
merged_df['risk_free_rate_monthly'] = merged_df['risk_free_rate'] / 100 / 12

print(f"无风险利率统计：")
print(f"   最小值：{merged_df['risk_free_rate'].min():.4f}%")
print(f"   最大值：{merged_df['risk_free_rate'].max():.4f}%")
print(f"   平均值：{merged_df['risk_free_rate'].mean():.4f}%")
print(f"   月利率平均值：{merged_df['risk_free_rate_monthly'].mean():.6f}")


# ============ 3. 计算基准策略的4个核心指标 ============
def calculate_baseline_metrics(returns_series, risk_free_series):
    """
    计算基准策略的4个核心指标（用于与动态策略对比）：
    1. 年化收益率
    2. 年化波动率
    3. 最大回撤
    4. 夏普比率
    """

    # 确保收益率和无风险利率数据对齐
    aligned_data = pd.DataFrame({
        'returns': returns_series.values,
        'rf': risk_free_series.values
    }).dropna()

    returns = aligned_data['returns'].values
    rf_monthly = aligned_data['rf'].values

    if len(returns) < 12:
        return {}

    # 1. 年化收益率
    annual_return = (1 + returns.mean()) ** 12 - 1

    # 2. 年化波动率
    annual_volatility = np.std(returns) * np.sqrt(12)

    # 3. 最大回撤
    cumulative = np.cumprod(1 + returns)
    running_max = np.maximum.accumulate(cumulative)
    drawdowns = (cumulative - running_max) / running_max
    max_drawdown = np.min(drawdowns)

    # 4. 夏普比率（使用实际的无风险利率）
    # 平均月无风险利率
    avg_rf_monthly = rf_monthly.mean()
    avg_rf_annual = (1 + avg_rf_monthly) ** 12 - 1

    sharpe_ratio = (annual_return - avg_rf_annual) / annual_volatility if annual_volatility > 0 else 0

    return {
        '年化收益率': annual_return,
        '年化波动率': annual_volatility,
        '最大回撤': max_drawdown,
        '夏普比率': sharpe_ratio,
        '无风险利率（年化）': avg_rf_annual
    }


# ============ 4. 计算60/40基准策略指标 ============
print("\n" + "=" * 70)
print("静态60/40基准策略绩效")
print("=" * 70)

baseline_metrics = calculate_baseline_metrics(
    merged_df['Portfolio_Return'],
    merged_df['risk_free_rate_monthly']
)

print(f"基准策略（60/40静态再平衡）绩效：")
print(f"   1. 年化收益率：{baseline_metrics['年化收益率']:.4%}")
print(f"   2. 年化波动率：{baseline_metrics['年化波动率']:.4%}")
print(f"   3. 最大回撤：{baseline_metrics['最大回撤']:.4%}")
print(f"   4. 夏普比率：{baseline_metrics['夏普比率']:.4f}")
print(f"   5. 平均无风险利率：{baseline_metrics['无风险利率（年化）']:.4%}")

# 计算各资产表现，为分析动态策略表现做铺垫
print("\n" + "=" * 70)
print("各资产独立表现（用于理解市场环境）")
print("=" * 70)

# 计算纯股票和纯债券表现
stock_metrics = calculate_baseline_metrics(
    merged_df['Stock_Return'],
    merged_df['risk_free_rate_monthly']
)
bond_metrics = calculate_baseline_metrics(
    merged_df['Bond_Return'],
    merged_df['risk_free_rate_monthly']
)

print(f"\n股票独立表现：")
print(f"   年化收益率：{stock_metrics['年化收益率']:.4%}")
print(f"   年化波动率：{stock_metrics['年化波动率']:.4%}")
print(f"   最大回撤：{stock_metrics['最大回撤']:.4%}")
print(f"   夏普比率：{stock_metrics['夏普比率']:.4f}")

print(f"\n债券独立表现：")
print(f"   年化收益率：{bond_metrics['年化收益率']:.4%}")
print(f"   年化波动率：{bond_metrics['年化波动率']:.4%}")
print(f"   最大回撤：{bond_metrics['最大回撤']:.4%}")
print(f"   夏普比率：{bond_metrics['夏普比率']:.4f}")

# ============ 5. 市场环境分析（为动态策略分析做准备） ============
print("\n" + "=" * 70)
print("市场环境分析（用于后续解释动态策略表现）")
print("=" * 70)

# 1. 股票债券相关性（影响分散化效果）
correlation = merged_df['Stock_Return'].corr(merged_df['Bond_Return'])
print(f"\n1. 资产相关性：")
print(f"   股票-债券月度收益率相关系数：{correlation:.4f}")

if correlation < -0.2:
    print("   强负相关：分散化效果很好")
elif correlation < 0:
    print("   负相关：分散化效果较好")
elif correlation < 0.3:
    print("   低正相关：有一定分散化效果")
else:
    print("   正相关较高：分散化效果有限")

# 2. 不同市场阶段表现
print(f"\n2. 不同市场阶段基准策略表现：")

# 计算滚动12个月收益率（观察年化表现）
rolling_12m_return = ((1 + merged_df['Portfolio_Return']).rolling(12).apply(np.prod, raw=True) - 1)

# 找出表现最好和最差的年度
best_year_idx = rolling_12m_return.idxmax()
worst_year_idx = rolling_12m_return.idxmin()

best_year_return = rolling_12m_return.iloc[best_year_idx]
worst_year_return = rolling_12m_return.iloc[worst_year_idx]

print(f"   最佳12个月收益率：{best_year_return:.2%}（截止{merged_df.loc[best_year_idx, 'Date'].date()}）")
print(f"   最差12个月收益率：{worst_year_return:.2%}（截止{merged_df.loc[worst_year_idx, 'Date'].date()}）")

# 3. 波动性分析
print(f"\n3. 市场波动性分析：")
high_vol_periods = merged_df['Stock_Return'].rolling(12).std() * np.sqrt(12) > 0.20  # 年化波动率>20%
high_vol_count = high_vol_periods.sum()
high_vol_pct = high_vol_count / len(merged_df) * 100

print(f"   高波动期（年化波动率>20%）占比：{high_vol_pct:.1f}%")

# 4. 无风险利率环境分析
print(f"\n4. 利率环境分析：")
print(f"   无风险利率范围：{merged_df['risk_free_rate'].min():.2f}% 到 {merged_df['risk_free_rate'].max():.2f}%")
print(f"   无风险利率平均值：{merged_df['risk_free_rate'].mean():.2f}%")

# ============ 6. 预测动态策略可能的表现 ============
print("\n" + "=" * 70)
print("对动态策略表现的预期分析")
print("=" * 70)

print(f"\n基于基准策略表现，预期估值驱动动态策略：")

# 分析基准策略的优缺点
if correlation < 0:
    print(f"1. 当前市场：股票债券负相关，分散化效果好")
    print(f"   预期：动态策略通过择时可能获得更高收益")
else:
    print(f"1. 当前市场：股票债券正相关，分散化效果有限")
    print(f"   预期：动态策略调整权重的价值更大")

if stock_metrics['年化收益率'] > bond_metrics['年化收益率']:
    print(f"2. 股票长期收益高于债券")
    print(f"   预期：高配股票的时期可能获得更高收益")
else:
    print(f"2. 债券收益高于股票（不常见）")
    print(f"   预期：需要谨慎调整股票配置")

# 计算股票市场波动性
stock_up_months = (merged_df['Stock_Return'] > merged_df['risk_free_rate_monthly']).sum()
stock_up_pct = stock_up_months / len(merged_df) * 100
print(f"3. 股票市场特征：")
print(f"   跑赢无风险利率的月份比例：{stock_up_pct:.1f}%")

# ============ 7. 保存基准策略结果（用于后续对比） ============
print("\n" + "=" * 70)
print("保存基准策略结果")
print("=" * 70)

# 保存基准策略指标
baseline_results = {
    '基准策略（60/40）': baseline_metrics,
    '纯股票': stock_metrics,
    '纯债券': bond_metrics
}

baseline_df = pd.DataFrame(baseline_results).T
baseline_output = os.path.join(folder_path, "baseline_strategy_metrics_updated.csv")
baseline_df.to_csv(baseline_output)

print(f"基准策略指标已保存：{baseline_output}")

# 保存详细收益率数据（包含无风险利率）
detailed_df = merged_df[
    ['Date', 'Stock_Return', 'Bond_Return', 'Portfolio_Return', 'risk_free_rate', 'risk_free_rate_monthly']].copy()
detailed_output = os.path.join(folder_path, "baseline_returns_with_rf.csv")
detailed_df.to_csv(detailed_output, index=False)
print(f"详细收益率数据已保存：{detailed_output}")

# 生成基准策略报告
report_path = os.path.join(folder_path, "baseline_strategy_report_updated.txt")
with open(report_path, 'w', encoding='utf-8') as f:
    f.write("静态60/40基准策略绩效报告（包含实际无风险利率）\n")
    f.write("=" * 70 + "\n\n")

    f.write(f"分析时间：{pd.Timestamp.now().strftime('%Y-%m-%d')}\n")
    f.write(f"数据期间：{merged_df['Date'].min().date()} 到 {merged_df['Date'].max().date()}\n")
    f.write(f"数据月数：{len(merged_df)}\n\n")

    f.write("一、基准策略核心指标\n")
    f.write("-" * 70 + "\n")
    f.write(f"年化收益率：{baseline_metrics['年化收益率']:.4%}\n")
    f.write(f"年化波动率：{baseline_metrics['年化波动率']:.4%}\n")
    f.write(f"最大回撤：{baseline_metrics['最大回撤']:.4%}\n")
    f.write(f"夏普比率：{baseline_metrics['夏普比率']:.4f}\n")
    f.write(f"平均无风险利率：{baseline_metrics['无风险利率（年化）']:.4%}\n\n")

    f.write("二、市场环境特征\n")
    f.write("-" * 70 + "\n")
    f.write(f"股票-债券相关系数：{correlation:.4f}\n")
    f.write(f"股票年化收益率：{stock_metrics['年化收益率']:.4%}\n")
    f.write(f"债券年化收益率：{bond_metrics['年化收益率']:.4%}\n")
    f.write(f"股票跑赢无风险利率月份比例：{stock_up_pct:.1f}%\n")
    f.write(f"无风险利率范围：{merged_df['risk_free_rate'].min():.2f}% 到 {merged_df['risk_free_rate'].max():.2f}%\n")
    f.write(f"无风险利率平均值：{merged_df['risk_free_rate'].mean():.2f}%\n\n")

    f.write("三、对动态策略的预期\n")
    f.write("-" * 70 + "\n")
    f.write("估值驱动动态策略可能表现更好的情况：\n")
    if correlation < 0:
        f.write("1. 当前股票债券负相关，动态策略通过择时可获得超额收益\n")
    if stock_metrics['年化收益率'] > bond_metrics['年化收益率']:
        f.write("2. 股票长期收益更高，高配股票时期可能提升收益\n")
    f.write("\n需要关注的风险：\n")
    f.write("1. 择时错误可能导致收益低于基准\n")
    f.write("2. 频繁调整可能增加交易成本\n")
    f.write("3. 利率环境变化可能影响策略效果\n")

print(f"基准策略报告已保存：{report_path}")

# ============ 8. 为下一步准备的检查清单 ============
print("\n" + "=" * 70)
print("下一步：动态策略设计准备清单")
print("=" * 70)

print(f"\n已完成的准备工作：")
print(f"  1. 计算了基准策略的4个核心指标（使用实际无风险利率）")
print(f"  2. 分析了市场环境特征")
print(f"  3. 整合了无风险利率数据")
print(f"  4. 保存了包含无风险利率的对比数据")

print(f"\n下一步（动态策略）需要：")
print(f"  1. 获取市盈率（P/E）或CAPE数据")
print(f"  2. 计算历史估值中位数")
print(f"  3. 设计权重调整规则")
print(f"  4. 回测动态策略（需考虑无风险利率变化）")
print(f"  5. 与基准策略对比4个指标")

print(f"\n对比分析框架：")
print(f"  比较维度     | 基准策略 | 动态策略 | 优劣分析")
print(f"  -------------|----------|----------|----------")
print(f"  年化收益率   |          |          |")
print(f"  年化波动率   |          |          |")
print(f"  最大回撤     |          |          |")
print(f"  夏普比率     |          |          |")

print("\n" + "=" * 70)
print("基准策略分析完成！")
print("=" * 70)