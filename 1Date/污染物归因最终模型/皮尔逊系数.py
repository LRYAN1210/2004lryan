import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False    # 正常显示负号

# 读取Excel表格（基于脚本位置解析路径）
PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "汽车变化.xlsx"
df = pd.read_excel(DATA_FILE, engine='openpyxl')

# 设置自定义列中文标签（如果不是Excel表头中已有中文）
df.columns = [
    "年份", "新能源汽车保有量(万辆)", "纯电动汽车保有量(万辆)", "油电混合车保有量(万辆)",
    "纯油车保有量(万辆)", "总汽车保有量(万辆)", "新能源车渗透率",
    "CO排放量(MKT)", "NOx排放量(万吨)", "SO排放量(万吨)", "VOCS排放量(万吨)"
]

# 选取数值型变量计算相关系数
numeric_df = df.drop(columns=["年份"])  # 去掉“年份”避免干扰
corr = numeric_df.corr(method='pearson')  # 皮尔逊相关系数

# 绘制热力图
plt.figure(figsize=(12, 8))
sns.heatmap(corr, annot=True, cmap='YlGnBu', fmt=".2f", square=True,
            linewidths=0.5, linecolor='gray', cbar_kws={'label': '皮尔逊相关系数'})

plt.title("新能源汽车与污染物排放的皮尔逊相关性热力图", fontsize=16)
plt.tight_layout()
plt.show()
##🔋 纯电动汽车：对污染物抑制效果最好，尤其对 VOCs（-0.85）、NOx（-0.82）影响最大；
#
# ♻️ 油电混合汽车：也有积极作用，主要体现在降低 VOCs 和 NOx，但不如纯电动；
#
# ⛽ 纯油车：强烈正相关，是主要污染源，尤其对 NOx、SO₂、CO 贡献显著；
#
# 📉 总体趋势：随着纯电动和油混比例提升，污染物排放呈下降趋势；而纯油车保有量越高，污染越严重。