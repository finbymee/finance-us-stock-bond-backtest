import pandas as pd
from pathlib import Path

file_path = Path(r"D:\虚拟C盘\ie_data.xlsx")

# ========== 1. 读原始表 ==========
df_raw = pd.read_excel(file_path, sheet_name="Data", header=None)

# 第 7 行是表头
header_row = 7
header = df_raw.iloc[header_row]
data = df_raw.iloc[header_row+1:].copy()
data.columns = header
data = data.reset_index(drop=True)

# ========== 2. 让列名唯一（你遇到的问题就在这里） ==========
def dedup_columns(cols):
    new_cols = []
    seen = {}
    for c in cols:
        if c not in seen:
            seen[c] = 0
            new_cols.append(c)
        else:
            seen[c] += 1
            new_cols.append(f"{c}_{seen[c]}")
    return new_cols

data.columns = dedup_columns(data.columns)

# ========== 3. 使用 Fraction 精确恢复年月（避免 10 月/11 月错误） ==========
data = data[~data["Date Fraction"].isna()].copy()

frac = pd.to_numeric(data["Date Fraction"], errors="coerce")
year = frac.astype(int)
month_float = ((frac - year.astype(float)) * 12 + 1).round()
month = month_float.astype(int).clip(1, 12)

data["date"] = pd.to_datetime(
    dict(year=year, month=month, day=1),
    errors="coerce"
)

data = data.sort_values("date").reset_index(drop=True)
data = data.set_index("date")

out_path = file_path.with_name("ie_data_cleaned.csv")
data.to_csv(out_path, encoding="utf-8-sig")


print("CSV 文件已成功输出到：", out_path)
