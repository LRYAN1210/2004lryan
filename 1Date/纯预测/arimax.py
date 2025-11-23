import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error
from scipy.stats import pearsonr
from pmdarima.arima import auto_arima
import warnings
from pathlib import Path

# 忽略 FutureWarning 警告
warnings.filterwarnings("ignore", category=FutureWarning)

# 重新加载数据并设置年份为索引（基于脚本位置解析路径）
PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / '大气环境.xlsx'
df = pd.read_excel(DATA_FILE, index_col=0, header=0)

# 划分特征和目标变量
X = df.index.values
y = df.values

# 对数据进行归一化
scaler = MinMaxScaler(feature_range=(0, 1))  # 设置归一化的范围为[0, 1]
y_scaled = scaler.fit_transform(y)  # 归一化数据

# 划分训练集和测试集
train_size = int(len(y_scaled) * 0.8)
y_train = y_scaled[:train_size]
y_test = y_scaled[train_size:]

# 定义计算 MRE 的函数
def mean_relative_error(y_true, y_pred):
    non_zero_indices = y_true != 0
    y_true_non_zero = y_true[non_zero_indices]
    y_pred_non_zero = y_pred[non_zero_indices]
    return np.mean(np.abs((y_true_non_zero - y_pred_non_zero) / y_true_non_zero))

# 对每个特征分别建模
arima_forecasts_train = []
arima_forecasts_test = []
for i in range(y_scaled.shape[1]):
    model = auto_arima(y_train[:, i], seasonal=False, suppress_warnings=True)
    # 训练集预测
    train_forecast = model.predict_in_sample()
    arima_forecasts_train.append(train_forecast)
    # 测试集预测
    test_forecast = model.predict(n_periods=len(y_test))
    arima_forecasts_test.append(test_forecast)

arima_forecasts_train = np.array(arima_forecasts_train).T
arima_forecasts_test = np.array(arima_forecasts_test).T

# 计算训练集指标
train_mse = mean_squared_error(y_train, arima_forecasts_train)
train_mae = mean_absolute_error(y_train, arima_forecasts_train)
train_mre = mean_relative_error(y_train, arima_forecasts_train)
train_scc = pearsonr(y_train.flatten(), arima_forecasts_train.flatten())[0]

# 计算测试集指标
test_mse = mean_squared_error(y_test, arima_forecasts_test)
test_mae = mean_absolute_error(y_test, arima_forecasts_test)
test_mre = mean_relative_error(y_test, arima_forecasts_test)
test_scc = pearsonr(y_test.flatten(), arima_forecasts_test.flatten())[0]

print(f"训练集 MSE: {train_mse}")
print(f"训练集 MAE: {train_mae}")
print(f"训练集 MRE: {train_mre}")
print(f"训练集 SCC: {train_scc}")

print(f"测试集 MSE: {test_mse}")
print(f"测试集 MAE: {test_mae}")
print(f"测试集 MRE: {test_mre}")
print(f"测试集 SCC: {test_scc}")

# 反归一化预测结果
arima_forecasts_train = scaler.inverse_transform(arima_forecasts_train)
arima_forecasts_test = scaler.inverse_transform(arima_forecasts_test)

# 对整个数据集进行预测
arima_forecasts = []
for i in range(y_scaled.shape[1]):
    model = auto_arima(y_scaled[:, i], seasonal=False, suppress_warnings=True)
    forecast = model.predict(n_periods=1)
    arima_forecasts.append(forecast[0])

# 将 arima_forecasts 转换为 DataFrame
arima_forecasts_df = pd.DataFrame(arima_forecasts, index=df.columns, columns=['ARIMAX预测值']).T

print(f'2025 年 ARIMAX 的预测值：\n', arima_forecasts_df)
