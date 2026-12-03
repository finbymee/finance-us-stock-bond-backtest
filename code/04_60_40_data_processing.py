import pandas as pd
import numpy as np
import os

# ============ 1. 设置文件路径 ============
folder_path = r'C:\Users\Administrator\Desktop\finance pre'

# 文件配置
stock_file = "sp500 return yield_full_data(2).csv"  # 股票数据文件
bond_file = "3-1美国国债指数月度收益率.csv"  # 债券数据文件

stock_path = os.path.join(folder_path, stock_file)
bond_path = os.path.join(folder_path, bond_file)

print("=" * 70)
print("步骤1：读取股票和债券月度收益率数据")
print("=" * 70)
print(f"📈 股票文件：{stock_file} (日期列：date，收益率列：Monthly_Return_Total)")
print(f"📊 债券文件：{bond_file} (日期列：Date，收益率列：Bond_Return)")

# ============ 2. 读取数据 ============
print("\n" + "=" * 70)
print("读取数据文件")
print("=" * 70)

# 读取股票数据
print(f"\n1. 读取股票数据（标普500）...")
try:
    stock_df = pd.read_csv(stock_path, encoding='utf-8')
    print(f"   ✓ UTF-8编码成功")
except UnicodeDecodeError:
    try:
        stock_df = pd.read_csv(stock_path, encoding='gbk')
        print(f"   ✓ GBK编码成功")
    except:
        stock_df = pd.read_csv(stock_path, encoding='latin1')
        print(f"   ✓ Latin1编码成功")

print(f"   数据形状：{stock_df.shape}")
print(f"   列名：{[col for col in stock_df.columns]}")
print(f"   前2行预览：")
if 'date' in stock_df.columns:
    print(stock_df[['date', 'Monthly_Return_Total']].head(2))
else:
    print("   警告：未找到'date'列，显示前两列：")
    print(stock_df.iloc[:, :2].head(2))

# 读取债券数据
print(f"\n2. 读取债券数据（美国国债）...")
try:
    bond_df = pd.read_csv(bond_path, encoding='utf-8')
    print(f"   ✓ UTF-8编码成功")
except UnicodeDecodeError:
    try:
        bond_df = pd.read_csv(bond_path, encoding='gbk')
        print(f"   ✓ GBK编码成功")
    except:
        bond_df = pd.read_csv(bond_path, encoding='latin1')
        print(f"   ✓ Latin1编码成功")

print(f"   数据形状：{bond_df.shape}")
print(f"   列名：{[col for col in bond_df.columns]}")
print(f"   前2行预览：")
if 'Date' in bond_df.columns:
    print(bond_df[['Date', 'Bond_Return']].head(2))
else:
    print("   警告：未找到'Date'列，显示前两列：")
    print(bond_df.iloc[:, :2].head(2))

# ============ 3. 精确提取需要的列 ============
print("\n" + "=" * 70)
print("提取日期和收益率列")
print("=" * 70)

# 提取股票数据（标普500） - 使用小写date
if 'date' in stock_df.columns and 'Monthly_Return_Total' in stock_df.columns:
    stock_data = stock_df[['date', 'Monthly_Return_Total']].copy()
    stock_data.columns = ['Date', 'Stock_Return']  # 标准化为Date
    print("✓ 股票数据：成功提取 date 和 Monthly_Return_Total 列")
elif 'Date' in stock_df.columns and 'Monthly_Return_Total' in stock_df.columns:
    stock_data = stock_df[['Date', 'Monthly_Return_Total']].copy()
    stock_data.columns = ['Date', 'Stock_Return']
    print("✓ 股票数据：成功提取 Date 和 Monthly_Return_Total 列")
else:
    print("⚠ 股票数据：未找到指定列名，尝试查找相似列名...")
    # 查找日期列
    date_col = None
    for col in stock_df.columns:
        if col.lower() == 'date':
            date_col = col
            break

    # 查找收益率列
    return_col = None
    for col in stock_df.columns:
        if 'Monthly_Return_Total' in col:
            return_col = col
            break

    if date_col and return_col:
        stock_data = stock_df[[date_col, return_col]].copy()
        stock_data.columns = ['Date', 'Stock_Return']
        print(f"✓ 股票数据：找到列 '{date_col}' 和 '{return_col}'")
    else:
        print("⚠ 使用前两列作为股票数据")
        stock_data = stock_df.iloc[:, :2].copy()
        stock_data.columns = ['Date', 'Stock_Return']

# 提取债券数据（美国国债） - 使用大写Date
if 'Date' in bond_df.columns and 'Bond_Return' in bond_df.columns:
    bond_data = bond_df[['Date', 'Bond_Return']].copy()
    bond_data.columns = ['Date', 'Bond_Return']  # 保持原列名
    print("✓ 债券数据：成功提取 Date 和 Bond_Return 列")
elif 'date' in bond_df.columns and 'Bond_Return' in bond_df.columns:
    bond_data = bond_df[['date', 'Bond_Return']].copy()
    bond_data.columns = ['Date', 'Bond_Return']  # 标准化为Date
    print("✓ 债券数据：成功提取 date 和 Bond_Return 列")
else:
    print("⚠ 债券数据：未找到指定列名，尝试查找相似列名...")
    # 查找日期列
    date_col = None
    for col in bond_df.columns:
        if col == 'Date' or col.lower() == 'date':
            date_col = col
            break

    # 查找收益率列
    return_col = None
    for col in bond_df.columns:
        if 'Bond_Return' in col:
            return_col = col
            break

    if date_col and return_col:
        bond_data = bond_df[[date_col, return_col]].copy()
        bond_data.columns = ['Date', 'Bond_Return']
        print(f"✓ 债券数据：找到列 '{date_col}' 和 '{return_col}'")
    else:
        print("⚠ 使用前两列作为债券数据")
        bond_data = bond_df.iloc[:, :2].copy()
        bond_data.columns = ['Date', 'Bond_Return']

# ============ 4. 修复日期解析 ============
print("\n" + "=" * 70)
print("修复日期解析")
print("=" * 70)


def parse_date_robustly(date_series):
    """稳健地解析日期"""

    # 查看原始数据
    sample = str(date_series.iloc[0]) if len(date_series) > 0 else ""
    print(f"   样本原始值：'{sample}'")
    print(f"   原始数据类型：{date_series.dtype}")

    # 尝试直接解析
    dates = pd.to_datetime(date_series, errors='coerce')

    # 检查是否都是1970-01-01
    valid_dates = dates.dropna()
    if len(valid_dates) > 0 and valid_dates.min().year == 1970 and valid_dates.max().year == 1970:
        print(f"   ⚠ 检测到1970-01-01问题，尝试其他格式...")

        # 检查常见格式
        if '.' in sample and len(sample.split('.')) == 2:
            print(f"   尝试 'YYYY.MM' 格式...")
            try:
                # 处理"1970.01"格式
                years = date_series.astype(str).str.split('.').str[0]
                months = date_series.astype(str).str.split('.').str[1].str[:2]  # 取前两位
                dates = pd.to_datetime(years + '-' + months + '-01')
                print(f"   ✓ 成功解析 'YYYY.MM' 格式")
                return dates
            except Exception as e:
                print(f"   ✗ 解析失败：{e}")

        # 如果是数值，可能是Excel日期
        if date_series.dtype in ['int64', 'float64']:
            print(f"   尝试 Excel 日期格式...")
            try:
                dates = pd.to_datetime('1899-12-30') + pd.to_timedelta(date_series, unit='D')
                print(f"   ✓ 成功解析 Excel 日期格式")
                return dates
            except Exception as e:
                print(f"   ✗ 解析失败：{e}")

    # 检查解析结果
    valid_count = dates.notna().sum()
    print(f"   有效日期数量：{valid_count}/{len(dates)}")

    if valid_count > 0:
        print(f"   日期范围：{dates.min()} 到 {dates.max()}")

    return dates


print(f"\n📅 解析股票日期列...")
stock_data['Date'] = parse_date_robustly(stock_data['Date'])

print(f"\n📅 解析债券日期列...")
bond_data['Date'] = parse_date_robustly(bond_data['Date'])

# 移除无效日期
stock_data = stock_data.dropna(subset=['Date'])
bond_data = bond_data.dropna(subset=['Date'])

print(f"\n📅 股票数据期间：{stock_data['Date'].min().date()} 到 {stock_data['Date'].max().date()}")
print(f"   股票数据行数：{len(stock_data)}")
print(f"📅 债券数据期间：{bond_data['Date'].min().date()} 到 {bond_data['Date'].max().date()}")
print(f"   债券数据行数：{len(bond_data)}")

# ============ 5. 数据清洗 ============
print("\n" + "=" * 70)
print("数据清洗")
print("=" * 70)

# 确保收益率是数值类型
stock_data['Stock_Return'] = pd.to_numeric(stock_data['Stock_Return'], errors='coerce')
bond_data['Bond_Return'] = pd.to_numeric(bond_data['Bond_Return'], errors='coerce')

# 移除无效收益率
stock_data = stock_data.dropna(subset=['Stock_Return'])
bond_data = bond_data.dropna(subset=['Bond_Return'])

# 排序
stock_data = stock_data.sort_values('Date').reset_index(drop=True)
bond_data = bond_data.sort_values('Date').reset_index(drop=True)

# ============ 6. 合并数据 ============
print("\n" + "=" * 70)
print("合并股票和债券数据")
print("=" * 70)

# 合并（只保留两个数据集都有的日期）
merged_data = pd.merge(stock_data, bond_data, on='Date', how='inner')

print(f"✅ 合并后数据：{len(merged_data)} 个月度数据点")
if len(merged_data) > 0:
    print(f"📅 合并后期间：{merged_data['Date'].min().date()} 到 {merged_data['Date'].max().date()}")

    # 检查数据质量
    print(f"\n📊 数据质量检查：")
    print(f"   股票收益率缺失值：{merged_data['Stock_Return'].isna().sum()}")
    print(f"   债券收益率缺失值：{merged_data['Bond_Return'].isna().sum()}")

    # 移除缺失值
    merged_data = merged_data.dropna()
    print(f"   清理后数据：{len(merged_data)} 行")
else:
    print(f"⚠ 警告：合并后数据为空！")
    print(f"   请检查日期格式和时间段重叠")
    exit()

# ============ 7. 计算60/40组合收益率 ============
print("\n" + "=" * 70)
print("计算60/40组合月度收益率")
print("=" * 70)

# 设置权重
w_stock = 0.6
w_bond = 0.4

print(f"⚖️ 权重配置：")
print(f"   股票权重：{w_stock:.0%}")
print(f"   债券权重：{w_bond:.0%}")

# 计算组合月度收益率
merged_data['Portfolio_Return'] = w_stock * merged_data['Stock_Return'] + w_bond * merged_data['Bond_Return']

# 创建最终的收益率DataFrame
returns_df = merged_data[['Date', 'Stock_Return', 'Bond_Return', 'Portfolio_Return']].copy()

print(f"\n✅ 计算完成！")
print(f"   总数据点数：{len(returns_df)} 个月")

# ============ 8. 显示统计信息 ============
print("\n" + "=" * 70)
print("月度收益率统计摘要")
print("=" * 70)

print("\n📈 股票（标普500）：")
print(f"   平均月度收益率：{returns_df['Stock_Return'].mean():.4%}")
print(f"   月度收益率标准差：{returns_df['Stock_Return'].std():.4%}")
print(f"   最小值：{returns_df['Stock_Return'].min():.4%}")
print(f"   最大值：{returns_df['Stock_Return'].max():.4%}")

print("\n📊 债券（美国国债）：")
print(f"   平均月度收益率：{returns_df['Bond_Return'].mean():.4%}")
print(f"   月度收益率标准差：{returns_df['Bond_Return'].std():.4%}")
print(f"   最小值：{returns_df['Bond_Return'].min():.4%}")
print(f"   最大值：{returns_df['Bond_Return'].max():.4%}")

print("\n⚖️ 60/40组合：")
print(f"   平均月度收益率：{returns_df['Portfolio_Return'].mean():.4%}")
print(f"   月度收益率标准差：{returns_df['Portfolio_Return'].std():.4%}")

# 计算相关系数
correlation = returns_df['Stock_Return'].corr(returns_df['Bond_Return'])
print(f"   股票-债券相关系数：{correlation:.4f}")

# ============ 9. 保存结果 ============
print("\n" + "=" * 70)
print("保存结果")
print("=" * 70)

# 保存合并后的收益率数据
output_file = "60_40_portfolio_returns_final.csv"
output_path = os.path.join(folder_path, output_file)
returns_df.to_csv(output_path, index=False)

print(f"💾 收益率数据已保存：{output_path}")
print(f"   文件包含 {len(returns_df)} 行数据")

# ============ 10. 预览结果 ============
print("\n" + "=" * 70)
print("数据预览")
print("=" * 70)

print(f"\n📅 前10个月收益率数据：")
print(returns_df.head(10).to_string(index=False))

print(f"\n📊 最近10个月收益率数据：")
print(returns_df.tail(10).to_string(index=False))

print(f"\n📈 年份统计：")
returns_df['Year'] = returns_df['Date'].dt.year
yearly_stats = returns_df.groupby('Year')[['Stock_Return', 'Bond_Return', 'Portfolio_Return']].mean()
print(yearly_stats.tail(5).applymap(lambda x: f"{x:.4%}"))

print("\n" + "=" * 70)
print("✅ 步骤1完成！")
print("=" * 70)
print("\n下一步：进行步骤2 - 计算绩效指标")
print("包括：年化收益率、波动率、夏普比率、最大回撤等")