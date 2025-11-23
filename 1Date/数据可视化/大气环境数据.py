import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei']  # 设置字体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 读取大气环境数据（基于脚本位置解析路径，避免工作目录影响）
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / 'dataset' / '大气环境.xlsx'
df_air = pd.read_excel(DATA_FILE)

# 时间序列图
plt.figure(figsize=(10, 6))
for column in df_air.columns[1:]:  # 假设第一列是时间，其他列是污染物
    plt.plot(df_air['时间'], df_air[column], label=column)
plt.title('大气环境污染物浓度随时间变化', fontsize=14)
plt.xlabel('时间', fontsize=12)
plt.ylabel('污染物浓度', fontsize=12)
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# 多变量对比图
df_air.set_index('时间', inplace=True)
plt.figure(figsize=(10, 6))
df_air.plot()
plt.title('大气环境多污染物浓度对比', fontsize=14)
plt.xlabel('时间', fontsize=12)
plt.ylabel('污染物浓度', fontsize=12)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# 热力图
plt.figure(figsize=(10, 6))
sns.heatmap(df_air.corr(), annot=True, cmap='coolwarm', fmt='.2f')
plt.title('大气环境污染物浓度相关性热力图', fontsize=14)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# 箱型图
plt.figure(figsize=(10, 6))
sns.boxplot(data=df_air.iloc[:, 1:])  # 忽略时间列，绘制污染物浓度的箱型图
plt.title('大气环境污染物浓度箱型图', fontsize=14)
plt.xlabel('污染物', fontsize=12)
plt.ylabel('浓度', fontsize=12)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()
