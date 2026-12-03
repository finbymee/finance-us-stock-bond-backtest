import pandas as pd
import numpy as np
import os
from datetime import datetime

# ============ 1. 加载数据 ============
folder_path = r'C:\Users\Administrator\Desktop\finance pre'

print("=" * 70)
print("动态策略：基于CAPE的估值驱动策略")
print("=" * 70)

# 1.1 加载收益率数据
returns_file = "60_40_portfolio_returns_final.csv"
returns_path = os.path.join(folder_path, returns_file)
returns_df = pd.read_csv(returns_path)
returns_df['Date'] = pd.to_datetime(returns_df['Date'])

print(f"收益率数据：")
print(f"   日期范围：{returns_df['Date'].min().date()} 到 {returns_df['Date'].max().date()}")
print(f"   日期格式：每月第一天")
print(f"   示例：{returns_df['Date'].head(3).tolist()}")

# 1.2 加载CAPE数据
cape_file = "sp500 return yield_full_data(2).csv"
cape_path = os.path.join(folder_path, cape_file)

try:
    cape_df = pd.read_csv(cape_path, encoding='utf-8')
except:
    try:
        cape_df = pd.read_csv(cape_path, encoding='gbk')
    except:
        cape_df = pd.read_csv(cape_path, encoding='latin1')

print(f"\nCAPE数据：")
print(f"   原始形状：{cape_df.shape}")

# 1.3 加载无风险利率数据
risk_free_file = "risk_free_rate_real.csv"
risk_free_path = os.path.join(folder_path, risk_free_file)

print(f"\n无风险利率数据：")
try:
    risk_free_df = pd.read_csv(risk_free_path)
    print(f"   成功读取CSV文件")
except Exception as e:
    print(f"   直接读取失败：{e}")
    # 尝试不同编码
    try:
        risk_free_df = pd.read_csv(risk_free_path, encoding='gbk')
        print(f"   使用GBK编码成功")
    except:
        try:
            risk_free_df = pd.read_csv(risk_free_path, encoding='utf-8-sig')
            print(f"   使用UTF-8-SIG编码成功")
        except:
            print(f"   所有编码尝试失败，使用默认无风险利率2%")
            # 创建默认数据
            dates = returns_df['Date'].copy()
            risk_free_df = pd.DataFrame({
                'Date': dates,
                'risk_free_rate': [2.0] * len(dates)
            })

# 检查列名
print(f"   无风险利率数据列名：{list(risk_free_df.columns)}")

# 清理列名
risk_free_df.columns = risk_free_df.columns.str.strip()

# 检查需要的列是否存在
if 'Date' not in risk_free_df.columns:
    # 尝试找到日期列
    for col in risk_free_df.columns:
        if 'date' in col.lower():
            risk_free_df = risk_free_df.rename(columns={col: 'Date'})
            print(f"   将列'{col}'重命名为'Date'")
            break

if 'risk_free_rate' not in risk_free_df.columns:
    # 尝试找到利率列
    for col in risk_free_df.columns:
        col_lower = col.lower()
        if 'rate' in col_lower or 'risk' in col_lower or 'free' in col_lower:
            risk_free_df = risk_free_df.rename(columns={col: 'risk_free_rate'})
            print(f"   将列'{col}'重命名为'risk_free_rate'")
            break

# 转换日期格式
if 'Date' in risk_free_df.columns:
    try:
        risk_free_df['Date'] = pd.to_datetime(risk_free_df['Date'], format='%Y/%m/%d', errors='coerce')
    except:
        risk_free_df['Date'] = pd.to_datetime(risk_free_df['Date'], errors='coerce')
else:
    print("错误：未找到Date列")
    exit()

# 转换利率为数值类型
risk_free_df['risk_free_rate'] = pd.to_numeric(risk_free_df['risk_free_rate'], errors='coerce')

print(f"   无风险利率数据时间范围：{risk_free_df['Date'].min().date()} 到 {risk_free_df['Date'].max().date()}")

# ============ 2. 提取并修复CAPE数据日期 ============
print("\n" + "=" * 70)
print("修复CAPE数据日期格式")
print("=" * 70)

# 查找日期列
date_col = None
for col in cape_df.columns:
    if 'date' in col.lower():
        date_col = col
        break
if not date_col:
    date_col = cape_df.columns[0]

# 查找CAPE列
cape_col = None
for col in cape_df.columns:
    if 'CAPE' in col or 'cape' in col.lower():
        cape_col = col
        break
if not cape_col:
    for col in cape_df.columns:
        if 'pe' in col.lower() or 'ratio' in col.lower():
            cape_col = col
            break

print(f"   使用日期列：'{date_col}'")
print(f"   使用CAPE列：'{cape_col}'")

# ========== 2.x 进一步提取用于第二个估值信号的数据（盈利收益率 E/P） ==========
# 优先尝试使用“真实价格 + 真实盈利”，否则退回名义价格/盈利
earnings_col = None
price_col = None

for col in cape_df.columns:
    col_lower = col.lower()
    if 'earn' in col_lower:
        earnings_col = col
        break

# 优先找包含 'real' 和 'price' 的列
for col in cape_df.columns:
    col_lower = col.lower()
    if 'price' in col_lower and 'real' in col_lower:
        price_col = col
        break

# 如果没有找到真实价格列，退回其它价格相关列
if price_col is None:
    for col in cape_df.columns:
        col_lower = col.lower()
        if ('s&p' in col_lower and ('comp' in col_lower or 'p' in col_lower)) or 'price' in col_lower:
            price_col = col
            break

print(f"   使用盈利列：'{earnings_col}'")
print(f"   使用价格列：'{price_col}'")

if earnings_col is None or price_col is None:
    raise ValueError("无法在席勒数据中找到用于计算盈利收益率(E/P)的价格或盈利列，请检查列名。")

# 计算盈利收益率 E/P 作为第二个估值信号
cape_data = pd.DataFrame({
    'Date': cape_df[date_col],
    'CAPE': cape_df[cape_col],
    'Earnings_Yield': cape_df[earnings_col] / cape_df[price_col]
})


# 查看原始日期格式
sample_date = str(cape_data['Date'].iloc[0])
print(f"\n原始日期格式分析：")
print(f"   样本：'{sample_date}'")
print(f"   类型：{type(sample_date)}")


# 转换日期（处理席勒数据的 "YYYY.MM" 格式）
def convert_schiller_date(date_str):
    """转换席勒数据日期格式（如 2000.01）"""
    try:
        if isinstance(date_str, str) and '.' in date_str:
            # 处理 "2000.01" 格式
            parts = date_str.split('.')
            if len(parts) == 2:
                year = parts[0]
                month = parts[1]
                # 转换为月末日期
                return pd.Timestamp(f"{year}-{month}-01") + pd.offsets.MonthEnd(0)
    except:
        pass
    return pd.NaT


# 尝试不同格式
cape_data['Date_Formatted'] = pd.NaT

# 方法1：尝试直接转换
dates_direct = pd.to_datetime(cape_data['Date'], errors='coerce')
valid_count = dates_direct.notna().sum()
print(f"   直接转换有效：{valid_count}/{len(cape_data)}")

if valid_count > 0:
    cape_data['Date_Formatted'] = dates_direct
else:
    # 方法2：尝试席勒格式
    print(f"   尝试席勒格式转换...")
    schiller_dates = cape_data['Date'].apply(convert_schiller_date)
    valid_schiller = schiller_dates.notna().sum()
    print(f"   席勒格式转换有效：{valid_schiller}/{len(cape_data)}")

    if valid_schiller > 0:
        cape_data['Date_Formatted'] = schiller_dates

# 确保有有效日期
cape_data = cape_data.dropna(subset=['Date_Formatted'])
cape_data['Date'] = cape_data['Date_Formatted']
cape_data = cape_data.drop(columns=['Date_Formatted'])

print(f"\nCAPE数据处理完成：")
print(f"   有效数据：{len(cape_data)} 行")
print(f"   日期范围：{cape_data['Date'].min().date()} 到 {cape_data['Date'].max().date()}")

# ============ 3. 关键修复：对齐日期 ============
print("\n" + "=" * 70)
print("关键步骤：对齐收益率和CAPE日期")
print("=" * 70)

print(f"问题分析：")
print(f"   收益率数据日期：每月第一天（如 2000-02-01）")
print(f"   CAPE数据日期：每月最后一天（如 2000-01-31）")
print(f"   导致：2000年2月的收益率 vs 2000年1月的CAPE -> 不匹配")

print(f"\n解决方案：")
print(f"   将CAPE数据日期向前推一个月，使CAPE对应下个月的收益率")
print(f"   例如：2000-01-31的CAPE -> 用于预测2000-02-01到2000-02-28的收益率")

# 关键修复：将CAPE日期向前推一个月
cape_data['Date_Adjusted'] = cape_data['Date'] + pd.DateOffset(months=1)

print(f"\n日期调整后：")
print(f"   CAPE原始日期：{cape_data['Date'].iloc[0].date()}")
print(f"   CAPE调整后日期：{cape_data['Date_Adjusted'].iloc[0].date()}")
print(f"   对应收益率日期：{returns_df['Date'].iloc[0].date()}")

# 使用调整后的日期进行合并
cape_data_for_merge = cape_data.copy()
cape_data_for_merge['Date'] = cape_data_for_merge['Date_Adjusted']
cape_data_for_merge = cape_data_for_merge.drop(columns=['Date_Adjusted'])

# ============ 4. 合并数据 ============
print("\n" + "=" * 70)
print("合并数据")
print("=" * 70)

# 合并收益率和CAPE数据
merged_data = pd.merge(returns_df, cape_data_for_merge, on='Date', how='inner')

print(f"   合并后数据行数：{len(merged_data)}")
if len(merged_data) > 0:
    print(f"   时间范围：{merged_data['Date'].min().date()} 到 {merged_data['Date'].max().date()}")
    print(f"   CAPE范围：{merged_data['CAPE'].min():.1f} 到 {merged_data['CAPE'].max():.1f}")

    # 显示对齐示例
    print(f"\n数据对齐示例（前3个月）：")
    for i in range(min(3, len(merged_data))):
        print(f"   日期：{merged_data['Date'].iloc[i].date()} | CAPE：{merged_data['CAPE'].iloc[i]:.1f} | "
              f"股票收益：{merged_data['Stock_Return'].iloc[i]:.2%}")
else:
    print(f"合并失败！")
    print(f"   尝试备用方案：忽略具体日期，只按时间顺序匹配...")

    # 备用方案：如果日期完全无法匹配，按顺序匹配
    print(f"\n使用备用方案：按时间顺序匹配")

    # 确保两个数据集都按时间排序
    returns_sorted = returns_df.sort_values('Date').reset_index(drop=True)
    cape_sorted = cape_data.sort_values('Date').reset_index(drop=True)

    # 取两个数据集中较短的长度
    min_length = min(len(returns_sorted), len(cape_sorted))

    # 按顺序匹配
       # 按顺序匹配
    merged_data = pd.DataFrame({
        'Date': returns_sorted['Date'].iloc[:min_length],
        'Stock_Return': returns_sorted['Stock_Return'].iloc[:min_length],
        'Bond_Return': returns_sorted['Bond_Return'].iloc[:min_length],
        'Portfolio_Return': returns_sorted['Portfolio_Return'].iloc[:min_length],
        'CAPE': cape_sorted['CAPE'].iloc[:min_length],
        'Earnings_Yield': cape_sorted['Earnings_Yield'].iloc[:min_length]
    })


    print(f"   顺序匹配结果：{len(merged_data)} 行")

# ============ 5. 合并无风险利率数据 ============
print("\n" + "=" * 70)
print("合并无风险利率数据")
print("=" * 70)

# 将无风险利率数据合并到merged_data中
if 'risk_free_rate' in risk_free_df.columns:
    merged_data = pd.merge(merged_data, risk_free_df[['Date', 'risk_free_rate']], on='Date', how='left')

    # 检查合并结果
    missing_rf = merged_data['risk_free_rate'].isna().sum()
    print(f"   无风险利率缺失值数量：{missing_rf}/{len(merged_data)}")

    # 填充缺失值
    if missing_rf > 0:
        print(f"   填充缺失值...")
        merged_data['risk_free_rate'] = merged_data['risk_free_rate'].ffill().bfill()

        # 如果还有缺失，使用默认值2%
        if merged_data['risk_free_rate'].isna().any():
            merged_data['risk_free_rate'] = merged_data['risk_free_rate'].fillna(2.0)

    # 将年化利率转换为月利率
    merged_data['risk_free_rate_monthly'] = merged_data['risk_free_rate'] / 100 / 12

    print(f"   无风险利率范围：{merged_data['risk_free_rate'].min():.2f}% 到 {merged_data['risk_free_rate'].max():.2f}%")
else:
    print(f"   警告：未找到无风险利率数据，使用默认值2%")
    merged_data['risk_free_rate'] = 2.0
    merged_data['risk_free_rate_monthly'] = 2.0 / 100 / 12

# ============ 6. 执行动态策略 ============
# ============ 6. 执行动态策略（改为 z-score + 三档仓位） ============
if len(merged_data) == 0:
    print(f"\n错误：无法合并数据，请手动检查数据格式")
    exit()

print("\n" + "=" * 70)
print("执行估值驱动动态策略（双信号：CAPE + 盈利收益率 E/P）")
print("=" * 70)

# 1）按时间排序，保证滚动计算顺序正确
merged_data = merged_data.sort_values('Date').reset_index(drop=True)

# 2）计算两个估值信号的滚动均值和标准差（这里使用60个月窗口）
window = 60

# CAPE 的滚动统计
merged_data['CAPE_mean_rolling'] = merged_data['CAPE'].rolling(window=window, min_periods=24).mean()
merged_data['CAPE_std_rolling'] = merged_data['CAPE'].rolling(window=window, min_periods=24).std()
merged_data['CAPE_std_rolling'] = merged_data['CAPE_std_rolling'].replace(0, np.nan)
merged_data['CAPE_z'] = (merged_data['CAPE'] - merged_data['CAPE_mean_rolling']) / merged_data['CAPE_std_rolling']

# 盈利收益率 E/P 的滚动统计
if 'Earnings_Yield' not in merged_data.columns:
    raise ValueError("merged_data 中缺少 'Earnings_Yield' 列，请检查前面的数据处理步骤。")

merged_data['EY_mean_rolling'] = merged_data['Earnings_Yield'].rolling(window=window, min_periods=24).mean()
merged_data['EY_std_rolling'] = merged_data['Earnings_Yield'].rolling(window=window, min_periods=24).std()
merged_data['EY_std_rolling'] = merged_data['EY_std_rolling'].replace(0, np.nan)
merged_data['EY_z'] = (merged_data['Earnings_Yield'] - merged_data['EY_mean_rolling']) / merged_data['EY_std_rolling']

print(f"   CAPE z-score：最小 {merged_data['CAPE_z'].min():.2f}，最大 {merged_data['CAPE_z'].max():.2f}")
print(f"   盈利收益率 z-score：最小 {merged_data['EY_z'].min():.2f}，最大 {merged_data['EY_z'].max():.2f}")

# 3）根据两个 z-score 决定仓位：只有两个信号一致才大幅调整，否则保持 60/40
dynamic_returns = []
stock_weights = []
bond_weights = []
valuation_signals = []   # -1 = 双高估（防御 50/50），0 = 分歧/正常（60/40），1 = 双低估（进攻 70/30）
cape_signals = []
ey_signals = []

for i in range(len(merged_data)):
    z_cape = merged_data['CAPE_z'].iloc[i]
    z_ey = merged_data['EY_z'].iloc[i]

    # 默认信号：中性
    cape_sig = 0
    ey_sig = 0

    # 如果任一 z 无法计算（历史样本不够），则使用 60/40，不使用估值信号
    if pd.isna(z_cape) or pd.isna(z_ey):
        stock_weight = 0.6
        bond_weight = 0.4
        combined_signal = 0
    else:
        # CAPE：z 越低，越便宜；z 越高，越贵
        if z_cape <= -0.5:
            cape_sig = 1   # 低估
        elif z_cape >= 0.5:
            cape_sig = -1  # 高估

        # 盈利收益率：越高越便宜，越低越贵 —— 和 CAPE 的方向相反
        if z_ey >= 0.5:
            ey_sig = 1     # 低估
        elif z_ey <= -0.5:
            ey_sig = -1    # 高估

        # 双信号一致时才调整仓位
        if cape_sig == 1 and ey_sig == 1:
            # 两个信号都认为便宜：进攻型配置
            stock_weight = 0.7
            bond_weight = 0.3
            combined_signal = 1
        elif cape_sig == -1 and ey_sig == -1:
            # 两个信号都认为贵：防御型配置
            stock_weight = 0.5
            bond_weight = 0.5
            combined_signal = -1
        else:
            # 信号不一致或都接近中性：维持 60/40
            stock_weight = 0.6
            bond_weight = 0.4
            combined_signal = 0

    stock_return = merged_data['Stock_Return'].iloc[i]
    bond_return = merged_data['Bond_Return'].iloc[i]
    portfolio_return = stock_weight * stock_return + bond_weight * bond_return

    dynamic_returns.append(portfolio_return)
    stock_weights.append(stock_weight)
    bond_weights.append(bond_weight)
    valuation_signals.append(combined_signal)
    cape_signals.append(cape_sig)
    ey_signals.append(ey_sig)

# 4）整理为结果表
strategy_results = pd.DataFrame({
    'Date': merged_data['Date'],
    'CAPE': merged_data['CAPE'],
    'Earnings_Yield': merged_data['Earnings_Yield'],
    'CAPE_mean_rolling': merged_data['CAPE_mean_rolling'],
    'CAPE_std_rolling': merged_data['CAPE_std_rolling'],
    'CAPE_z': merged_data['CAPE_z'],
    'EY_mean_rolling': merged_data['EY_mean_rolling'],
    'EY_std_rolling': merged_data['EY_std_rolling'],
    'EY_z': merged_data['EY_z'],
    'Dynamic_Return': dynamic_returns,
    'Stock_Weight': stock_weights,
    'Bond_Weight': bond_weights,
    'Valuation_Signal': valuation_signals,
    'CAPE_Signal': cape_signals,
    'EY_Signal': ey_signals,
    'Stock_Return': merged_data['Stock_Return'],
    'Bond_Return': merged_data['Bond_Return'],
    'Baseline_Return': merged_data['Portfolio_Return'],
    'risk_free_rate': merged_data['risk_free_rate'],
    'risk_free_rate_monthly': merged_data['risk_free_rate_monthly']
})

print(f"\n策略执行完成！")
print(f"   总月份数：{len(strategy_results)}")

# 统计信号
signal_counts = strategy_results['Valuation_Signal'].value_counts()
print(f"策略信号统计：")
if 1 in signal_counts.index:
    print(f"   双低估月份（股票70%）：{signal_counts[1]} ({signal_counts[1] / len(strategy_results) * 100:.1f}%)")
if 0 in signal_counts.index:
    print(f"   中性 / 分歧月份（股票60%）：{signal_counts[0]} ({signal_counts[0] / len(strategy_results) * 100:.1f}%)")
if -1 in signal_counts.index:
    print(f"   双高估月份（股票50%）：{signal_counts[-1]} ({signal_counts[-1] / len(strategy_results) * 100:.1f}%)")


# ============ 7. 计算绩效指标 ============
print("\n" + "=" * 70)
print("计算绩效指标")
print("=" * 70)


def calculate_4_metrics(returns_series, risk_free_series):
    """计算4个核心指标，使用实际无风险利率"""
    returns = returns_series.dropna()
    rf_monthly = risk_free_series.dropna()

    if len(returns) < 12:
        return {}

    # 确保收益率和无风险利率数据对齐
    aligned_data = pd.DataFrame({
        'returns': returns.values,
        'rf': rf_monthly.values
    }).dropna()

    returns_aligned = aligned_data['returns'].values
    rf_aligned = aligned_data['rf'].values

    # 1. 年化收益率
    annual_return = (1 + returns_aligned.mean()) ** 12 - 1

    # 2. 年化波动率
    annual_vol = np.std(returns_aligned) * np.sqrt(12)

    # 3. 最大回撤
    cumulative = np.cumprod(1 + returns_aligned)
    running_max = np.maximum.accumulate(cumulative)
    drawdowns = (cumulative - running_max) / running_max
    max_dd = np.min(drawdowns)

    # 4. 夏普比率（使用实际无风险利率）
    # 平均月无风险利率
    avg_rf_monthly = rf_aligned.mean()
    avg_rf_annual = (1 + avg_rf_monthly) ** 12 - 1

    sharpe = (annual_return - avg_rf_annual) / annual_vol if annual_vol > 0 else 0

    return {
        '年化收益率': annual_return,
        '年化波动率': annual_vol,
        '最大回撤': max_dd,
        '夏普比率': sharpe,
        '无风险利率（年化）': avg_rf_annual
    }


# 计算动态策略指标
dynamic_metrics = calculate_4_metrics(
    strategy_results['Dynamic_Return'],
    strategy_results['risk_free_rate_monthly']
)

print(f"动态策略绩效：")
print(f"   1. 年化收益率：{dynamic_metrics['年化收益率']:.4%}")
print(f"   2. 年化波动率：{dynamic_metrics['年化波动率']:.4%}")
print(f"   3. 最大回撤：{dynamic_metrics['最大回撤']:.4%}")
print(f"   4. 夏普比率：{dynamic_metrics['夏普比率']:.4f}")
print(f"   5. 平均无风险利率：{dynamic_metrics['无风险利率（年化）']:.4%}")

# ============ 8. 与基准策略对比 ============
print("\n" + "=" * 70)
print("与基准策略对比")
print("=" * 70)

# 计算基准策略指标
baseline_metrics = calculate_4_metrics(
    strategy_results['Baseline_Return'],
    strategy_results['risk_free_rate_monthly']
)

print(f"基准策略（60/40）绩效：")
print(f"   1. 年化收益率：{baseline_metrics['年化收益率']:.4%}")
print(f"   2. 年化波动率：{baseline_metrics['年化波动率']:.4%}")
print(f"   3. 最大回撤：{baseline_metrics['最大回撤']:.4%}")
print(f"   4. 夏普比率：{baseline_metrics['夏普比率']:.4f}")
print(f"   5. 平均无风险利率：{baseline_metrics['无风险利率（年化）']:.4%}")

print(f"\n对比分析：")
print("-" * 60)

# 创建对比表格
comparison_data = {
    '基准策略': baseline_metrics,
    '动态策略': dynamic_metrics
}

comparison_df = pd.DataFrame(comparison_data).T

# 计算差异
for col in ['年化收益率', '年化波动率', '最大回撤', '夏普比率', '无风险利率（年化）']:
    comparison_df[f'{col}_差异'] = comparison_df[col] - baseline_metrics[col]

# 格式化显示
display_df = comparison_df.copy()
for col in ['年化收益率', '年化波动率', '最大回撤', '无风险利率（年化）',
            '年化收益率_差异', '年化波动率_差异', '最大回撤_差异', '无风险利率（年化）_差异']:
    display_df[col] = display_df[col].apply(lambda x: f"{x:.4%}")
for col in ['夏普比率', '夏普比率_差异']:
    display_df[col] = display_df[col].apply(lambda x: f"{x:.4f}")

print(display_df)

# ============ 9. 保存结果 ============
print("\n" + "=" * 70)
print("保存结果")
print("=" * 70)

# 保存策略结果
output_file = "dynamic_strategy_fixed_results.csv"
output_path = os.path.join(folder_path, output_file)
strategy_results.to_csv(output_path, index=False)
print(f"动态策略结果已保存：{output_path}")

# 保存对比指标
comparison_output = os.path.join(folder_path, "strategy_comparison_fixed.csv")
comparison_df.to_csv(comparison_output)
print(f"策略对比指标已保存：{comparison_output}")

print("\n" + "=" * 70)
print("动态策略回测完成！")
print("=" * 70)
print(f"\n核心发现：")
if dynamic_metrics['夏普比率'] > baseline_metrics['夏普比率']:
    print(f"   动态策略表现更优（夏普比率更高）")
    print(f"       收益率变化：{dynamic_metrics['年化收益率'] - baseline_metrics['年化收益率']:+.4%}")
    print(f"       风险调整：夏普比率 +{dynamic_metrics['夏普比率'] - baseline_metrics['夏普比率']:.3f}")
else:
    print(f"   动态策略未优于基准策略")
    print(f"       夏普比率：{dynamic_metrics['夏普比率']:.3f} vs {baseline_metrics['夏普比率']:.3f}")