import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei']  # 设置字体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 读取汽车保有量数据（基于脚本位置解析路径）
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / 'dataset' / 'interpolated_data.xlsx'
df_car = pd.read_excel(DATA_FILE)

# 将电动汽车和油电混合车的保有量单位从“万辆”转换为“亿辆”
df_car['纯电动汽车保有量(亿辆)'] = df_car['纯电动汽车保有量(万辆)'] / 10000
df_car['油电混合车保有量(亿辆)'] = df_car['油电混合车保有量(万辆)'] / 10000

# 堆叠面积图
plt.figure(figsize=(10, 6))
ax = df_car.set_index('时间')[['纯电动汽车保有量(亿辆)', '油电混合车保有量(亿辆)', '纯油车保有量(亿辆)']].plot(kind='area', stacked=True)

# 修改图例标签
ax.legend(['纯电动汽车', '油电混合车', '纯油车'], title='汽车类型')

# 设置标题和标签
ax.set_title('不同类型汽车保有量堆叠面积图', fontsize=14)
ax.set_xlabel('时间', fontsize=12)
ax.set_ylabel('保有量(亿辆)', fontsize=12)
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# 柱状图
df_car.set_index('时间', inplace=True)
plt.figure(figsize=(10, 6))
ax = df_car[['纯电动汽车保有量(亿辆)', '油电混合车保有量(亿辆)', '纯油车保有量(亿辆)']].iloc[-1].plot(kind='bar')

# 修改x轴标签
ax.set_xticklabels(['纯电动汽车', '油电混合车', '纯油车'], rotation=45)

# 设置标题和标签
ax.set_title('不同类型汽车最新保有量柱状图', fontsize=14)
ax.set_xlabel('汽车类型', fontsize=12)
ax.set_ylabel('保有量(亿辆)', fontsize=12)
plt.tight_layout()
plt.show()

# 比例饼图
latest_data = df_car[['纯电动汽车保有量(亿辆)', '油电混合车保有量(亿辆)', '纯油车保有量(亿辆)']].iloc[-1]
plt.figure(figsize=(6, 6))
latest_data.plot(kind='pie', autopct='%1.1f%%', startangle=90)

# 设置标题
plt.title('最新汽车保有量比例饼图', fontsize=14)
plt.ylabel('')
plt.tight_layout()
plt.show()
