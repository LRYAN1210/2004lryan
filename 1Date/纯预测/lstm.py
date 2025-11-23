import numpy as np
import pandas as pd
from keras import Sequential
from tensorflow.keras.layers import LSTM, Dense
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error
from scipy.stats import pearsonr
from pathlib import Path

# 重新加载数据并设置年份为索引（基于脚本位置解析路径）
PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / '大气环境.xlsx'
df = pd.read_excel(DATA_FILE, index_col=0, header=0)

# 划分特征和目标变量
y = df.values

# 对数据进行归一化
scaler = MinMaxScaler(feature_range=(0, 1))
scaled_data = scaler.fit_transform(y)


# 准备 LSTM 数据
def create_dataset(dataset, look_back=1):
    dataX, dataY = [], []
    for i in range(len(dataset) - look_back - 1):
        a = dataset[i:(i + look_back), :]
        dataX.append(a)
        dataY.append(dataset[i + look_back, :])
    return np.array(dataX), np.array(dataY)


look_back = 1
X_lstm, y_lstm = create_dataset(scaled_data, look_back)

# 划分训练集和测试集
X_train, X_test, y_train, y_test = train_test_split(X_lstm, y_lstm, test_size=0.2, random_state=42)

# 构建 LSTM 模型
model = Sequential()
model.add(LSTM(50, input_shape=(X_train.shape[1], X_train.shape[2])))
model.add(Dense(y_train.shape[1]))
model.compile(loss='mean_squared_error', optimizer='adam')

# 训练模型
model.fit(X_train, y_train, epochs=100, batch_size=1, verbose=2)


# 定义计算 MRE 的函数
def mean_relative_error(y_true, y_pred):
    non_zero_indices = y_true != 0
    y_true_non_zero = y_true[non_zero_indices]
    y_pred_non_zero = y_pred[non_zero_indices]
    return np.mean(np.abs((y_true_non_zero - y_pred_non_zero) / y_true_non_zero))

# 训练集预测
train_pred = model.predict(X_train)
# 测试集预测
test_pred = model.predict(X_test)

# 计算训练集指标
train_mse = mean_squared_error(y_train, train_pred)
train_mae = mean_absolute_error(y_train, train_pred)
train_mre = mean_relative_error(y_train, train_pred)
train_scc = pearsonr(y_train.flatten(), train_pred.flatten())[0]

# 计算测试集指标
test_mse = mean_squared_error(y_test, test_pred)
test_mae = mean_absolute_error(y_test, test_pred)
test_mre = mean_relative_error(y_test, test_pred)
test_scc = pearsonr(y_test.flatten(), test_pred.flatten())[0]

print(f"训练集 MSE: {train_mse}")
print(f"训练集 MAE: {train_mae}")
print(f"训练集 MRE: {train_mre}")
print(f"训练集 SCC: {train_scc}")

print(f"测试集 MSE: {test_mse}")
print(f"测试集 MAE: {test_mae}")
print(f"测试集 MRE: {test_mre}")
print(f"测试集 SCC: {test_scc}")

# 进行预测
last_data = scaled_data[-look_back:, :].reshape(1, look_back, y.shape[1])
lstm_forecast_scaled = model.predict(last_data)
lstm_forecast = scaler.inverse_transform(lstm_forecast_scaled)

# 将 lstm_forecast 转换为 DataFrame
lstm_forecasts_df = pd.DataFrame(lstm_forecast, index=['LSTM预测值'], columns=df.columns)

print(f'2025 年 LSTM 的预测值：\n', lstm_forecasts_df)
OUTPUT_FILE = PROJECT_DIR / '2025_lstm_forecasts.xlsx'
lstm_forecasts_df.to_excel(OUTPUT_FILE)
