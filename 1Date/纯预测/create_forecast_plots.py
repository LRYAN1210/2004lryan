import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from matplotlib import rcParams
import matplotlib.font_manager as fm
from pathlib import Path

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans', 'PingFang SC']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 300

def create_forecast_plots():
    """使用2025_forecasts.xlsx创建7个折线图"""
    
    # 读取预测数据
    try:
        df_forecasts = pd.read_excel('2025_forecasts.xlsx')
        print("成功读取2025_forecasts.xlsx文件")
        print("数据形状:", df_forecasts.shape)
        print("列名:", df_forecasts.columns.tolist())
        print("前几行数据:")
        print(df_forecasts.head())
    except Exception as e:
        print(f"读取文件时出错: {e}")
        return
    
    # 读取历史数据
    try:
        df_historical = pd.read_excel('大气环境.xlsx', index_col=0)
        print("成功读取大气环境.xlsx文件")
        print("历史数据形状:", df_historical.shape)
    except Exception as e:
        print(f"读取历史数据时出错: {e}")
        return
    
    # 获取污染物列表
    pollutants = df_historical.columns.tolist()
    print(f"污染物类型: {pollutants}")
    
    # 为每个污染物创建折线图
    for i, pollutant in enumerate(pollutants):
        create_single_plot(df_historical, df_forecasts, pollutant, i+1)
    
    print(f"已生成{len(pollutants)}个折线图")

def create_single_plot(df_historical, df_forecasts, pollutant, plot_num):
    """为单个污染物创建折线图"""
    
    # 创建图形
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # 获取历史数据
    years_historical = df_historical.index.tolist()
    values_historical = df_historical[pollutant].tolist()
    
    # 获取预测数据 - 修复数据获取方式
    # ARIMAX预测值在第一行（索引0）
    arimax_value = df_forecasts[pollutant].iloc[0] if pollutant in df_forecasts.columns else None
    
    # LSTM预测值在第二行（索引1）
    lstm_value = df_forecasts[pollutant].iloc[1] if pollutant in df_forecasts.columns else None
    
    # 调试信息（可选）
    # print(f"污染物: {pollutant}")
    # print(f"ARIMAX预测值: {arimax_value}")
    # print(f"LSTM预测值: {lstm_value}")
    
    # 绘制历史数据
    ax.plot(years_historical, values_historical, 
            marker='o', linewidth=2, markersize=6, 
            color='#1f77b4', label='Historical Data', alpha=0.8)
    
    # 绘制预测数据
    if arimax_value is not None:
        # 从最后一个历史数据点开始预测
        last_year = years_historical[-1]
        last_value = values_historical[-1]
        
        # ARIMAX预测线
        ax.plot([last_year, 2025], [last_value, arimax_value], 
                '--', marker='s', linewidth=2, markersize=6,
                color='#ff7f0e', label='ARIMAX Forecast', alpha=0.8)
    œ
    if lstm_value is not None:
        # LSTM预测线
        ax.plot([last_year, 2025], [last_value, lstm_value], 
                '--', marker='^', linewidth=2, markersize=6,
                color='#2ca02c', label='LSTM Forecast', alpha=0.8)
    
    # 设置图表属性
    ax.set_xlabel('Time', fontsize=18, fontweight='bold')
    ax.set_ylabel('Emission Level', fontsize=18, fontweight='bold')
    ax.set_title(f'{pollutant}', fontsize=16, fontweight='bold', pad=20)
    
    # 设置网格
    ax.grid(True, alpha=0.3, linestyle='--')
    
    # 设置图例
    ax.legend(fontsize=16, loc='upper right')
    
    # 设置x轴刻度
    all_years = years_historical + [2025]
    ax.set_xticks(all_years)
    ax.set_xticklabels([str(year) for year in all_years], rotation=45)
    
    # 调整布局
    plt.tight_layout()
    
    # 保存图片 - 使用安全的文件名
    safe_filename = pollutant.replace('（', '(').replace('）', ')').replace('/', '_').replace(' ', '_')
    filename = f'{safe_filename}.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"已保存: {filename}")
    
    plt.show()

def create_combined_plot():
    """创建所有污染物的综合对比图"""
    
    try:
        # 读取数据
        df_forecasts = pd.read_excel('2025_forecasts.xlsx')
        df_historical = pd.read_excel('大气环境.xlsx', index_col=0)
        
        # 创建子图
        fig, axes = plt.subplots(2, 4, figsize=(20, 12))
        fig.suptitle('2025 Pollutant Forecast Comparison', fontsize=18, fontweight='bold', y=0.95)
        
        pollutants = df_historical.columns.tolist()
        
        for i, pollutant in enumerate(pollutants):
            if i < 7:  # 最多7个子图
                row = i // 4
                col = i % 4
                ax = axes[row, col]
                
                # 绘制历史数据
                years_historical = df_historical.index.tolist()
                values_historical = df_historical[pollutant].tolist()
                
                ax.plot(years_historical, values_historical, 
                        marker='o', linewidth=2, markersize=4, 
                        color='#1f77b4', label='Historical Data', alpha=0.8)
                
                # 绘制预测数据
                arimax_value = df_forecasts[pollutant].iloc[0] if pollutant in df_forecasts.columns else None
                lstm_value = df_forecasts[pollutant].iloc[1] if pollutant in df_forecasts.columns else None
                
                if arimax_value is not None:
                    last_year = years_historical[-1]
                    last_value = values_historical[-1]
                    
                    ax.plot([last_year, 2025], [last_value, arimax_value], 
                            '--', marker='s', linewidth=2, markersize=4,
                            color='#ff7f0e', label='ARIMAX Forecast', alpha=0.8)
                
                if lstm_value is not None:
                    ax.plot([last_year, 2025], [last_value, lstm_value], 
                            '--', marker='^', linewidth=2, markersize=4,
                            color='#2ca02c', label='LSTM Forecast', alpha=0.8)
                
                # 设置子图属性
                ax.set_title(pollutant, fontsize=12, fontweight='bold')
                ax.grid(True, alpha=0.3)
                ax.legend(fontsize=8)
                
                # 设置x轴刻度
                all_years = years_historical + [2025]
                ax.set_xticks(all_years[::2])  # 每隔一年显示一个刻度
                ax.set_xticklabels([str(year) for year in all_years[::2]], rotation=45)
        
        # 隐藏多余的子图
        for i in range(len(pollutants), 8):
            row = i // 4
            col = i % 4
            axes[row, col].set_visible(False)
        
        plt.tight_layout()
        plt.savefig('预测结果汇总可视化.png', dpi=300, bbox_inches='tight')
        print("已保存综合对比图: 预测结果汇总可视化.png")
        plt.show()
        
    except Exception as e:
        print(f"创建综合对比图时出错: {e}")

if __name__ == "__main__":
    print("开始创建预测结果折线图...")
    create_forecast_plots()
    print("\n开始创建综合对比图...")
    create_combined_plot()
    print("所有图表生成完成！")
