
import torch
import torch.nn as nn
import torch.optim as optim
from torch_geometric.nn import GCNConv
from torch_geometric.data import Data, DataLoader
from sklearn.metrics import r2_score
import numpy as np


def calculate_pollution_avg(oil_amount):
    pollution_data = {
        "原油开采": {
            "甲烷": [0.8, 1.6],
            "挥发性有机物": [0.2, 0.5],
            "颗粒物": [0.05, 0.1]
        },
        "原油精炼": {
            "蒸馏": {
                "二氧化硫": [0.3, 0.8],
                "氮氧化物": [0.2, 0.6],
                "挥发性有机物": [0.2, 0.5],
                "颗粒物": [0.02, 0.06]
            },
            "催化裂化（处理重油）": {
                "二氧化硫": [0.4, 1.2],
                "氮氧化物": [0.3, 0.8],
                "一氧化碳": [0.1, 0.3],
                "颗粒物": [0.03, 0.08]
            },
            "加氢裂化（处理重油）": {
                "二氧化硫": [0.3, 1.0],
                "氮氧化物": [0.2, 0.7],
                "一氧化碳": [0.08, 0.2],
                "颗粒物": [0.02, 0.07]
            },
            "重整（处理轻质油）": {
                "挥发性有机物": [0.2, 0.5],
                "氮氧化物": [0.1, 0.4],
                "二氧化硫": [0.05, 0.15]
            },
            "精制（处理各馏分）": {
                "二氧化硫": [0.2, 0.8],
                "氮氧化物": [0.1, 0.3],
                "挥发性有机物": [0.1, 0.3],
                "一氧化碳": [0.05, 0.15],
                "颗粒物": [0.01, 0.03]
            }
        },
        "调和成 95 号汽油": {
            "挥发性有机物": [0.3, 0.8],
            "二氧化硫": [0.05, 0.15]
        }
    }

    sums = {"CO": 0.0, "NOx": 0.0, "SO₂": 0.0, "VOCs": 0.0}
    counts = {"CO": 0, "NOx": 0, "SO₂": 0, "VOCs": 0}

    def add_avg(pollutant_key, val_range):
        avg = (val_range[0] + val_range[1]) / 2 * oil_amount
        sums[pollutant_key] += avg
        counts[pollutant_key] += 1

    for stage, content in pollution_data.items():
        if isinstance(content, dict) and all(isinstance(v, dict) for v in content.values()):
            for sub_stage in content.values():
                for pollutant, val_range in sub_stage.items():
                    if pollutant == "一氧化碳":
                        add_avg("CO", val_range)
                    elif pollutant == "氮氧化物":
                        add_avg("NOx", val_range)
                    elif pollutant == "二氧化硫":
                        add_avg("SO₂", val_range)
                    elif pollutant == "挥发性有机物":
                        add_avg("VOCs", val_range)
        else:
            for pollutant, val_range in content.items():
                if pollutant == "一氧化碳":
                    add_avg("CO", val_range)
                elif pollutant == "氮氧化物":
                    add_avg("NOx", val_range)
                elif pollutant == "二氧化硫":
                    add_avg("SO₂", val_range)
                elif pollutant == "挥发性有机物":
                    add_avg("VOCs", val_range)

    return [
        round(sums["CO"], 2),
        round(sums["NOx"], 2),
        round(sums["SO₂"], 2),
        round(sums["VOCs"], 2)
    ]


# 燃料占比
# 煤炭：占火力发电的 96%
# 天然气：占火力发电的 3.4%
# 石油：占火力发电的 0.6%
coal_ratio = 0.96
gas_ratio = 0.034
oil_ratio = 0.006

# 发电效率
coal_efficiency = 0.42
gas_efficiency = 0.6
oil_efficiency = 0.35

# 燃料热值（MJ/kg 或 MJ/m³）
coal_calorific_value = 24
gas_calorific_value = 38
oil_calorific_value = 42

# 排放因子（g/kg 或 g/m³）
# 天然气排放因子
gas_emission_factors = {
    "CO": 0.005,
    "NOx": 0.2,
    "SO2": 0.1,
    "VOCs": 0.0005
}
# 石油排放因子
oil_emission_factors = {
    "CO": 0.02,
    "NOx": 0.15,
    "SO2": 0.1,
    "VOCs": 0.002
}


def calculate_fuel_consumption(efficiency, calorific_value):
    """
    计算每发 1kWh 电的燃料消耗量
    :param efficiency: 发电效率
    :param calorific_value: 燃料热值
    :return: 燃料消耗量（kg/kWh 或 m³/kWh）
    """
    return 3.6 / (efficiency * calorific_value)

# 煤炭开采阶段排放计算
def coal_mining_emissions(coal_used):
    # 开采阶段排放因子（g/kg 煤炭）
    mining_emission_factors = {
        "CO": 0.005,
        "NOx": 0.003,
        "SO2": 0.002,
        "VOCs": 0.0005
    }
    return {pollutant: factor * coal_used for pollutant, factor in mining_emission_factors.items()}


# 煤炭运输阶段排放计算
def coal_transport_emissions(coal_used):
    # 假设运输距离 500 公里，排放因子（g/kg·km 煤炭）
    transport_distance = 500
    transport_emission_factors = {
        "CO": 0.0002,
        "NOx": 0.0003,
        "SO2": 0.0001,
        "VOCs": 0.00005
    }
    return {pollutant: factor * coal_used * transport_distance for pollutant, factor in
            transport_emission_factors.items()}


# 煤炭加工预处理阶段排放计算
def coal_processing_emissions(coal_used):
    # 加工预处理阶段排放因子（g/kg 煤炭）
    processing_emission_factors = {
        "CO": 0.001,
        "NOx": 0.0005,
        "SO2": 0.001,
        "VOCs": 0.0002
    }
    return {pollutant: factor * coal_used for pollutant, factor in processing_emission_factors.items()}


# 煤炭发电阶段排放计算
def coal_power_generation_emissions(coal_used):
    # 发电阶段排放因子（g/kg 煤炭）
    power_generation_emission_factors = {
        "CO": 0.01,
        "NOx": 0.012,
        "SO2": 0.008,
        "VOCs": 0.001
    }
    return {pollutant: factor * coal_used for pollutant, factor in power_generation_emission_factors.items()}

# 煤炭废弃物处理阶段排放计算
def coal_waste_treatment_emissions(coal_used):
    # 废弃物处理阶段排放因子（g/kg 煤炭）
    waste_treatment_emission_factors = {
        "CO": 0.0005,
        "NOx": 0.0002,
        "SO2": 0.0001,
        "VOCs": 0.00005
    }
    return {pollutant: factor * coal_used for pollutant, factor in waste_treatment_emission_factors.items()}


# ===============================
# 天然气多阶段排放计算（新增）
# 阶段：开采/生产、加工处理、长输与配气、发电、废弃物/泄漏处理
def gas_extraction_emissions(gas_used):
    # 开采/生产阶段排放因子（g/标准立方米 天然气）
    extraction_emission_factors = {
        "CO": 0.0005,
        "NOx": 0.0015,
        "SO2": 0.0002,
        "VOCs": 0.0030
    }
    return {pollutant: factor * gas_used for pollutant, factor in extraction_emission_factors.items()}


def gas_processing_emissions(gas_used):
    # 加工处理阶段排放因子（g/标方）
    processing_emission_factors = {
        "CO": 0.0003,
        "NOx": 0.0010,
        "SO2": 0.0001,
        "VOCs": 0.0015
    }
    return {pollutant: factor * gas_used for pollutant, factor in processing_emission_factors.items()}


def gas_transport_emissions(gas_used):
    # 长输与配气（压缩机、管道放空等），设等效输送距离 800 km，按（g/标方·km）
    transport_distance = 800
    transport_emission_factors = {
        "CO": 0.00001,
        "NOx": 0.00005,
        "SO2": 0.000005,
        "VOCs": 0.00002
    }
    return {pollutant: factor * gas_used * transport_distance for pollutant, factor in transport_emission_factors.items()}


def gas_power_generation_emissions(gas_used):
    # 发电燃烧阶段排放因子（g/标方）
    power_generation_emission_factors = {
        "CO": 0.004,
        "NOx": 0.18,
        "SO2": 0.05,
        "VOCs": 0.0003
    }
    return {pollutant: factor * gas_used for pollutant, factor in power_generation_emission_factors.items()}


def gas_waste_treatment_emissions(gas_used):
    # 废弃物/泄漏处理阶段（火炬、微泄漏等）（g/标方）
    waste_treatment_emission_factors = {
        "CO": 0.0002,
        "NOx": 0.0004,
        "SO2": 0.00005,
        "VOCs": 0.0008
    }
    return {pollutant: factor * gas_used for pollutant, factor in waste_treatment_emission_factors.items()}


# ===============================
# 石油多阶段排放计算（新增）
# 阶段：勘探/开采、运输（海运/管道/公路）、炼制、发电燃烧、废弃物处理
def oil_extraction_emissions(oil_used):
    # 开采阶段排放因子（g/kg 原油）
    extraction_emission_factors = {
        "CO": 0.01,
        "NOx": 0.02,
        "SO2": 0.015,
        "VOCs": 0.005
    }
    return {pollutant: factor * oil_used for pollutant, factor in extraction_emission_factors.items()}


def oil_transport_emissions(oil_used):
    # 运输阶段排放因子（g/kg·km 原油），设等效 1000 km
    transport_distance = 1000
    transport_emission_factors = {
        "CO": 0.00005,
        "NOx": 0.0002,
        "SO2": 0.0001,
        "VOCs": 0.00003
    }
    return {pollutant: factor * oil_used * transport_distance for pollutant, factor in transport_emission_factors.items()}


def oil_refining_emissions(oil_used):
    # 炼制综合排放因子（蒸馏/裂化/加氢/重整/精制加权）（g/kg 原油）
    refining_emission_factors = {
        "CO": 0.015,
        "NOx": 0.035,
        "SO2": 0.03,
        "VOCs": 0.01
    }
    return {pollutant: factor * oil_used for pollutant, factor in refining_emission_factors.items()}


def oil_power_generation_emissions(oil_used):
    # 发电燃烧阶段排放因子（g/kg）
    power_generation_emission_factors = {
        "CO": 0.03,
        "NOx": 0.12,
        "SO2": 0.08,
        "VOCs": 0.003
    }
    return {pollutant: factor * oil_used for pollutant, factor in power_generation_emission_factors.items()}


def oil_waste_treatment_emissions(oil_used):
    # 废弃物处理（含污泥/含油水/火炬等）（g/kg）
    waste_treatment_emission_factors = {
        "CO": 0.001,
        "NOx": 0.002,
        "SO2": 0.0015,
        "VOCs": 0.0006
    }
    return {pollutant: factor * oil_used for pollutant, factor in waste_treatment_emission_factors.items()}


def calculate_emissions_for_power_generation(power_generation):
    """
    根据发电量（kWh）计算污染物排放量
    :param power_generation: 发电量（kWh）
    :return: 四种污染物的排放量（万吨），以数组形式返回
    """

    # 计算煤炭使用量
    coal_used = calculate_fuel_consumption(coal_efficiency, coal_calorific_value) * coal_ratio * power_generation

    # 计算煤炭各阶段的污染物排放量
    coal_mining = coal_mining_emissions(coal_used)
    coal_transport = coal_transport_emissions(coal_used)
    coal_processing = coal_processing_emissions(coal_used)
    coal_power_generation = coal_power_generation_emissions(coal_used)
    coal_waste_treatment = coal_waste_treatment_emissions(coal_used)

    # 汇总煤炭各阶段的污染物排放量
    total_coal_emissions = {
        pollutant: coal_mining[pollutant] + coal_transport[pollutant] + coal_processing[pollutant] +
                   coal_power_generation[pollutant] + coal_waste_treatment[pollutant]
        for pollutant in coal_mining
    }

    # 计算天然气与石油使用量（标方/m³ 或 kg）
    gas_used = calculate_fuel_consumption(gas_efficiency, gas_calorific_value) * gas_ratio * power_generation
    oil_used = calculate_fuel_consumption(oil_efficiency, oil_calorific_value) * oil_ratio * power_generation

    # 计算天然气各阶段排放
    gas_extraction = gas_extraction_emissions(gas_used)
    gas_processing = gas_processing_emissions(gas_used)
    gas_transport = gas_transport_emissions(gas_used)
    gas_power = gas_power_generation_emissions(gas_used)
    gas_waste = gas_waste_treatment_emissions(gas_used)
    total_gas_emissions = {
        pollutant: gas_extraction[pollutant] + gas_processing[pollutant] + gas_transport[pollutant] +
                   gas_power[pollutant] + gas_waste[pollutant]
        for pollutant in gas_extraction
    }

    # 计算石油各阶段排放
    oil_extraction = oil_extraction_emissions(oil_used)
    oil_transport = oil_transport_emissions(oil_used)
    oil_refining = oil_refining_emissions(oil_used)
    oil_power = oil_power_generation_emissions(oil_used)
    oil_waste = oil_waste_treatment_emissions(oil_used)
    total_oil_emissions = {
        pollutant: oil_extraction[pollutant] + oil_transport[pollutant] + oil_refining[pollutant] +
                   oil_power[pollutant] + oil_waste[pollutant]
        for pollutant in oil_extraction
    }

    # 汇总四种污染物的总排放量
    total_emissions = {
        pollutant: (total_coal_emissions[pollutant] + total_gas_emissions[pollutant] + total_oil_emissions[
            pollutant])*1e3
        for pollutant in total_coal_emissions
    }

    # 返回污染物排放量，按顺序存储在数组中
    emissions_array = [
        total_emissions["CO"],
        total_emissions["NOx"],
        total_emissions["SO2"],
        total_emissions["VOCs"]
    ]
    # 输出当期总排放结果，顺序为 [CO, NOx, SO2, VOCs]，单位：吨
    print("当期总排放量 [CO, NOx, SO2, VOCs] (吨):", emissions_array)

    return emissions_array


import pandas as pd
import numpy as np
import random
import torch
import torch.nn as nn
import torch.optim as optim
from torch_geometric.data import Data, DataLoader
from torch_geometric.nn import GCNConv
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
from sklearn.preprocessing import StandardScaler
from scipy.stats import pearsonr
from pathlib import Path

# 固定随机种子，保证结果可复现
torch.manual_seed(42)
np.random.seed(42)
random.seed(42)
try:
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
except Exception:
    pass

# ===============================
# 1. 数据读取与归一化处理
# ===============================
# 基于脚本位置解析 Excel 路径
PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "汽车变化.xlsx"
df = pd.read_excel(DATA_FILE)

# 特征：车辆数据；目标：污染物排放数据
feature_cols = ['纯电动汽车保有量(万辆)', '油电混合车保有量(万辆)', '纯油车保有量(万辆)']
target_cols = ['CO排放量(MKT)', 'Nox排放量（万吨）', 'SO排放量（万吨）', 'VOCS-易挥发性有机物（万吨）']

X = df[feature_cols].values.astype(np.float32)  # shape: (n_samples, 3)
y = df[target_cols].values.astype(np.float32)  # shape: (n_samples, 4)

# 对输入特征和目标数据进行标准化
feature_scaler = StandardScaler()
target_scaler = StandardScaler()
X_scaled = feature_scaler.fit_transform(X)
y_scaled = target_scaler.fit_transform(y)

# ===============================
# 2. 构造图数据
# ===============================
# 设想：每条样本构造成一个图，3个节点分别代表3种车辆，其节点特征为归一化后的保有量（1维），图结构构造为完全图（无自环）
data_list = []
for i in range(len(df)):
    # 将3个车辆数据构造为 (3,1) 的节点特征矩阵
    node_features = X_scaled[i].reshape(-1, 1)

    # 构造完全图（无自环）：3 个节点两两相连
    edge_list = []
    num_nodes = node_features.shape[0]
    for u in range(num_nodes):
        for v in range(num_nodes):
            if u != v:
                edge_list.append([u, v])
    edge_index = torch.tensor(edge_list, dtype=torch.long).t().contiguous()

    # 目标值：污染物排放数据（4维），归一化后的
    target_tensor = torch.tensor(y_scaled[i], dtype=torch.float)

    # 构造图数据对象
    data_list.append(Data(x=torch.tensor(node_features, dtype=torch.float),
                          edge_index=edge_index,
                          y=target_tensor))

# 这里假定总样本数不少于10条，为示例取前10条数据（实际使用可全部使用）
if len(data_list) > 10:
    data_list = data_list[:10]

# ===============================
# 3. 数据划分
# ===============================
# 例如：10条数据中前8条为训练集，后2条为测试集
train_data = data_list[:8]
test_data = data_list[8:]

# 为了实现单样本训练，将 DataLoader 的 batch_size 设置为 1
train_loader = DataLoader(train_data, batch_size=1, shuffle=True)
test_loader = DataLoader(test_data, batch_size=1, shuffle=False)


# ===============================
# 4. 定义结合 GNN 与 Transformer 的模型
# ===============================
class GNNTransformer(nn.Module):
    def __init__(self, in_channels, hidden_channels, out_channels,
                 num_transformer_layers=2, nhead=4, dropout=0.1):
        """
        :param in_channels: 节点输入特征维度（本例中为1）
        :param hidden_channels: 隐藏层维度
        :param out_channels: 预测输出维度（4种污染物排放值）
        :param num_transformer_layers: Transformer编码器层数
        :param nhead: 多头注意力头数
        :param dropout: dropout 概率
        """
        super(GNNTransformer, self).__init__()
        # 两层 GCN 提取节点特征
        self.conv1 = GCNConv(in_channels, hidden_channels)
        self.conv2 = GCNConv(hidden_channels, hidden_channels)

        # 定义 Transformer 编码器层（含 dropout）
        encoder_layer = nn.TransformerEncoderLayer(d_model=hidden_channels, nhead=nhead, dropout=dropout)
        self.transformer_encoder = nn.TransformerEncoder(encoder_layer, num_layers=num_transformer_layers)

        # 全连接层回归出最终输出
        self.fc = nn.Linear(hidden_channels, out_channels)

    def forward(self, data):
        # data 为 torch_geometric.data.Data，包含 x 和 edge_index
        x, edge_index = data.x, data.edge_index
        x = self.conv1(x, edge_index)
        x = torch.relu(x)
        x = self.conv2(x, edge_index)
        x = torch.relu(x)

        # Transformer 需要输入形状为 (sequence_length, batch_size, hidden_channels)
        # 将每个节点视作序列元素，单图中 batch_size = 1
        x = x.unsqueeze(1)  # 形状： (num_nodes, 1, hidden_channels)
        x = self.transformer_encoder(x)
        x = x.squeeze(1)  # 恢复为 (num_nodes, hidden_channels)

        # 全局平均池化，将所有节点特征聚合为图的表示
        x = torch.mean(x, dim=0, keepdim=True)  # 形状： (1, hidden_channels)
        out = self.fc(x)  # (1, out_channels)
        return out


# 模型参数设置
in_channels = 1  # 每个节点1维特征
hidden_channels = 32
out_channels = 4
model = GNNTransformer(in_channels, hidden_channels, out_channels)

# ===============================
# 5. 训练配置
# ===============================
criterion = nn.MSELoss()
optimizer = optim.Adam(model.parameters(), lr=0.001)
num_epochs =300

# ===============================
# 6. 单样本训练（不做批次目标平均）
# ===============================
model.train()
train_loss_history = []
for epoch in range(num_epochs):
    total_loss = 0.0
    for data in train_loader:  # 每次只取一个样本，batch_size=1
        optimizer.zero_grad()
        output = model(data)  # 输出形状: (1, out_channels)
        # data.y 的形状为 (out_channels,), 扩展为 (1, out_channels)
        loss = criterion(output, data.y.unsqueeze(0))
        loss.backward()
        optimizer.step()
        total_loss += loss.item()
    avg_loss = total_loss / len(train_loader)
    train_loss_history.append(avg_loss)
    print(f"Epoch {epoch + 1:03d}, Loss: {avg_loss:.4f}")

# ===============================
# 7. 预测与评估：对所有10条数据预测，输出真实值与预测值，并计算 R² 指标
# ===============================
model.eval()
all_predictions = []
all_ground_truths = []
with torch.no_grad():
    # 对全部10条数据（训练集和测试集）进行预测
    for data in data_list:
        pred = model(data)  # (1, out_channels)
        all_predictions.append(pred.squeeze(0).numpy())
        all_ground_truths.append(data.y.numpy())

all_predictions = np.array(all_predictions)
all_ground_truths = np.array(all_ground_truths)

# 如果需要将预测结果还原为原始尺度，进行逆归一化处理
all_predictions_original = target_scaler.inverse_transform(all_predictions)
all_ground_truths_original = target_scaler.inverse_transform(all_ground_truths)

print("\n所有10条记录的预测值（原始尺度）：")
print(all_predictions_original)
print("\n所有10条记录的真实值（原始尺度）：")
print(all_ground_truths_original)

print("\n各污染物的评估指标（归一化数据）：")
target_names = ['CO排放量', 'Nox排放量', 'SO排放量', 'VOCS排放量']
print(f"{'污染物':<12} {'MSE':<8} {'MAE':<8} {'MRE':<8} {'SCC':<8}")
print("-" * 50)
for i, name in enumerate(target_names):
    mse = mean_squared_error(all_ground_truths[:, i], all_predictions[:, i])
    mae = mean_absolute_error(all_ground_truths[:, i], all_predictions[:, i])
    # MRE = Mean Relative Error
    mre = np.mean(np.abs((all_ground_truths[:, i] - all_predictions[:, i]) / (all_ground_truths[:, i] + 1e-8)))
    # SCC = Spearman Correlation Coefficient
    scc, _ = pearsonr(all_ground_truths[:, i], all_predictions[:, i])
    print(f"{name:<12} {mse:.4f}  {mae:.4f}  {mre:.4f}  {scc:.4f}")


import matplotlib.pyplot as plt

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']  # 黑体
plt.rcParams['axes.unicode_minus'] = False    # 正常显示负号
# ===============================
# 8. 模型参数分析
# ===============================



# 8.1 输出全连接层的权重和偏置
print("\n分析全连接层参数：")
print("全连接层权重 (shape: [out_channels, hidden_channels]):")
print(model.fc.weight.data)
print("全连接层偏置 (shape: [out_channels]):")
print(model.fc.bias.data)

# 8.2 基于梯度的敏感性分析
def elasticity_sensitivity_analysis(model, data_list, alpha=0.01):
    """
    对模型做基于弹性系数的敏感度分析 (不改变模型结构, 仅改变参照值).

    :param model: 已经训练好的 GNNTransformer 模型
    :param data_list: 全部样本(或你想分析的样本子集), 每个样本都是 PyG 的 Data 对象
    :param alpha: 扰动比例 (比如 0.01 表示 +1%)
    :return: 一个形状为 (3, 4) 的 Tensor, 表示三种车辆对四种污染物的平均弹性系数.
    """
    model.eval()

    # 三种车辆 × 4种污染物 的弹性结果累加
    aggregated_elasticity = torch.zeros(3, 4)
    num_samples = 0

    for data in data_list:
        # 保留原始节点特征
        baseline_x = data.x.clone()

        # 先得到基线输出 (1, 4)
        with torch.no_grad():
            baseline_output = model(data).squeeze(0)  # [4,]

        # 如果 baseline_output 中某些污染物预测值非常小(或接近0),
        # 可能需要做一下加一个很小的数防止分母为0.

        # 每条样本计算到的弹性矩阵(3个节点 × 4个污染物)
        sample_elasticity = torch.zeros(3, 4)

        # 逐个节点做扰动, 观察输出变化
        for i in range(3):  # 3个节点
            original_val = baseline_x[i, 0].item()
            # 定义新的值, 加 alpha 比例的扰动
            perturbed_val = original_val * (1 + alpha)

            # 将 data.x[i,0] 替换为扰动后数值
            data.x[i, 0] = perturbed_val

            # 再次前向计算
            with torch.no_grad():
                new_output = model(data).squeeze(0)  # [4,]

            # 恢复原始值
            data.x[i, 0] = original_val

            # 计算每个污染物的弹性
            # (new - baseline)/baseline  除以  (perturbed_val - original_val)/original_val = alpha
            delta_output = new_output - baseline_output
            relative_change_output = delta_output / baseline_output  # [4,]
            elasticity = relative_change_output / alpha  # [4,]

            # 可能某些 baseline_output[j] 为 0 或过小,
            # 可以手动判断, 防止 NaN 或无穷大的情况.

            sample_elasticity[i] = elasticity

        # 累加到全局
        aggregated_elasticity += sample_elasticity
        num_samples += 1

    # 对所有样本取平均
    aggregated_elasticity /= num_samples

    return aggregated_elasticity


# =========== 在你的脚本主流程最后，调用并可视化 ===========

# 示例：对全部 10 条数据进行弹性分析
alpha = 0.05  # 假设你想看 +5% 扰动
sensitivity_matrix = elasticity_sensitivity_analysis(model, data_list, alpha=alpha)
print(f"\n车辆对污染物的弹性系数敏感度矩阵 (+{alpha * 100:.0f}% 扰动)：")
print("行：车辆 (0:纯电动, 1:油电混合, 2:纯油车), 列：污染物 (CO, Nox, SO2, VOCs)")
print(sensitivity_matrix)

# 可视化
import matplotlib.pyplot as plt
import seaborn as sns

plt.figure(figsize=(8, 5))
ax = sns.heatmap(
    sensitivity_matrix.numpy(),
    annot=True,
    cmap="RdBu_r",
    center=0,
    fmt=".2f",
    linewidths=0.6,
    linecolor="white",
    cbar_kws={"label": "弹性系数"},
    xticklabels=["CO", "Nox", "SO2", "VOCs"],
    yticklabels=["纯电动", "油电混合", "纯油车"]
)
ax.set_title("车辆对污染物的弹性系数敏感度分析", pad=10)
ax.set_xlabel("污染物")
ax.set_ylabel("车辆类型")
for _, spine in ax.spines.items():
    spine.set_visible(True)
plt.tight_layout()
plt.savefig((PROJECT_DIR / "fig_sensitivity_heatmap.png").as_posix(), dpi=300)

# English version of sensitivity heatmap
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.figure(figsize=(8, 5))
ax = sns.heatmap(
    sensitivity_matrix.numpy(),
    annot=True,
    cmap="RdBu_r",
    center=0,
    fmt=".2f",
    linewidths=0.6,
    linecolor="white",
    cbar_kws={"label": "Elasticity"},
    xticklabels=["CO", "NOx", "SO2", "VOCs"],
    yticklabels=["BEV", "PHEV", "ICEV"]
)
ax.set_title("Elasticity sensitivity of vehicle types to pollutants", pad=10)
ax.set_xlabel("Pollutants")
ax.set_ylabel("Vehicle types")
for _, spine in ax.spines.items():
    spine.set_visible(True)
plt.tight_layout()
plt.savefig((PROJECT_DIR / "fig_sensitivity_heatmap_en.png").as_posix(), dpi=300)

# ===============================
# 7.1 训练损失曲线
# ===============================
plt.figure(figsize=(7, 4))
plt.plot(range(1, num_epochs + 1), train_loss_history, color="#1F77B4", linewidth=1.8)
plt.xlabel("Epoch")
plt.ylabel("训练损失 (MSE)")
plt.title("训练损失随 Epoch 变化")
plt.grid(True, linestyle=":", alpha=0.4)
plt.tight_layout()
plt.savefig((PROJECT_DIR / "fig_train_loss.png").as_posix(), dpi=300)

# English version of training loss
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.figure(figsize=(7, 4))
plt.plot(range(1, num_epochs + 1), train_loss_history, color="#1F77B4", linewidth=1.8)
plt.xlabel("Epoch")
plt.ylabel("Training loss (MSE)")
plt.title("Training loss over epochs")
plt.grid(True, linestyle=":", alpha=0.4)
plt.tight_layout()
plt.savefig((PROJECT_DIR / "fig_train_loss_en.png").as_posix(), dpi=300)


# ===============================
# 8. 模型参数分析（SHAP值分析部分）
# ===============================
import shap
from torch_geometric.data import Data

# 包装器类保持不变，用于将固定的 edge_index 与输入节点特征结合
class WrappedGNNTransformer(nn.Module):
    def __init__(self, model, fixed_edge_index):
        super(WrappedGNNTransformer, self).__init__()
        self.model = model
        self.fixed_edge_index = fixed_edge_index

    def forward(self, x):
        # 使用传入的节点特征 x 构造图数据，固定 edge_index
        data = Data(x=x, edge_index=self.fixed_edge_index)
        return self.model(data)

# 固定背景与解释样本，保证复现性
model.eval()
data_sample = train_data[0]

# 使用包装器，将模型改写为仅输入节点特征（tensor）
wrapped_model = WrappedGNNTransformer(model, data_sample.edge_index)

# 使用节点特征 tensor 作为 baselines 初始化 DeepExplainer
explainer = shap.DeepExplainer(wrapped_model, data_sample.x)

# 选择固定的测试样本
test_sample = test_data[0]

# 计算 SHAP 值；若未按多输出返回，则逐输出单独计算，确保包含 VOCs
shap_values_raw = explainer.shap_values(test_sample.x, check_additivity=False)
if isinstance(shap_values_raw, list) and len(shap_values_raw) == out_channels:
    shap_values_list = shap_values_raw
else:
    class SingleOutputWrapper(nn.Module):
        def __init__(self, base_model, fixed_edge_index, output_index):
            super(SingleOutputWrapper, self).__init__()
            self.base_model = base_model
            self.fixed_edge_index = fixed_edge_index
            self.output_index = output_index

        def forward(self, x):
            data = Data(x=x, edge_index=self.fixed_edge_index)
            out = self.base_model(data)  # (1, out_channels)
            # 保持二维输出形状 (batch, 1)，以满足 DeepExplainer 的期望
            return out[:, self.output_index:self.output_index + 1]

    shap_values_list = []
    for k in range(out_channels):
        expl_k = shap.DeepExplainer(SingleOutputWrapper(model, data_sample.edge_index, k), data_sample.x)
        shap_k = expl_k.shap_values(test_sample.x, check_additivity=False)
        # 单输出会返回 ndarray，加入列表
        shap_values_list.append(shap_k)

# 打印 SHAP 值的信息，便于确认输出结构
print(f"Number of outputs: {len(shap_values_list)}")
for i, sv in enumerate(shap_values_list):
    try:
        print(f"Output {i}: shape {np.asarray(sv).shape}")
    except Exception:
        pass

import matplotlib.pyplot as plt
import numpy as np

# 处理特征：原始 test_sample.x shape 为 (3,1)，
# 这里把 3 个节点视为 3 个特征，即变成 shape (1,3)
node_features = test_sample.x.detach().cpu().numpy()
node_features = np.squeeze(node_features)
node_features = node_features.reshape(1, -1)  # shape (1, num_features)

# 定义每个节点对应的名称（特征名），确保长度与 feature 轴一致
feature_names = ["纯电动汽车", "油电混合车", "纯油车"]

# 将四个输出的 SHAP 值汇总到一张散点图中
pollutant_names = ["CO", "Nox", "SO2", "VOCs"]

# 收集散点数据：x(车辆索引)、y(SHAP值)、颜色(污染物)
points = []
for i, sv in enumerate(shap_values_list):
    sv_np = np.asarray(sv)
    sv_np = np.squeeze(sv_np)
    if sv_np.ndim > 1:
        sv_np = sv_np.reshape(-1)
    # 若存在偏置列，去掉末列
    if sv_np.shape[0] == len(feature_names) + 1:
        sv_np = sv_np[:-1]
    # 对齐至特征数
    if sv_np.shape[0] != len(feature_names):
        min_feat = min(sv_np.shape[0], len(feature_names))
        print(f"警告：第{i}个输出的SHAP长度({sv_np.shape[0]})与特征数({len(feature_names)})不一致，按最小值对齐为 {min_feat}")
        sv_np = sv_np[:min_feat]
    for j in range(len(sv_np)):
        points.append((j, float(sv_np[j]), pollutant_names[i]))

# 绘图
color_map = {"CO": "#D62728", "Nox": "#2CA02C", "SO2": "#1F77B4", "VOCs": "#FFB000"}
plt.figure(figsize=(8, 5))

# 为避免遮挡：不同污染物在同一x上做细微水平抖动
offsets = {"CO": -0.18, "Nox": -0.06, "SO2": 0.06, "VOCs": 0.18}
for pol in pollutant_names:
    xs = [p[0] + offsets[pol] for p in points if p[2] == pol]
    ys = [p[1] for p in points if p[2] == pol]
    plt.scatter(xs, ys, s=70, color=color_map[pol], edgecolor="white", linewidth=0.6, alpha=0.9, label=pol)

plt.axhline(0, color="#666", linewidth=1, linestyle="--", alpha=0.7)
plt.grid(axis="y", linestyle=":", alpha=0.4)
plt.xticks(ticks=list(range(len(feature_names))), labels=feature_names, rotation=0)
plt.xlabel("车辆变量")
plt.ylabel("SHAP值")
plt.title("车辆变量对各污染物输出的SHAP影响")

# 图例移到右侧，避免遮挡作图区
plt.legend(title="污染物", loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False)
plt.tight_layout()
plt.savefig((PROJECT_DIR / "fig_shap_scatter.png").as_posix(), dpi=300, bbox_inches="tight")

# English version of SHAP scatter plot
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
feature_names_en = ["BEV", "PHEV", "ICEV"]
plt.figure(figsize=(8, 5))
for pol in pollutant_names:
    xs = [p[0] + offsets[pol] for p in points if p[2] == pol]
    ys = [p[1] for p in points if p[2] == pol]
    plt.scatter(xs, ys, s=70, color=color_map[pol], edgecolor="white", linewidth=0.6, alpha=0.9, label=pol)
plt.axhline(0, color="#666", linewidth=1, linestyle="--", alpha=0.7)
plt.grid(axis="y", linestyle=":", alpha=0.4)
plt.xticks(ticks=list(range(len(feature_names_en))), labels=feature_names_en, rotation=0)
plt.xlabel("Vehicle variables")
plt.ylabel("SHAP value")
plt.title("SHAP impact of vehicle variables on pollutant outputs")
plt.legend(title="Pollutant", loc="center left", bbox_to_anchor=(1.02, 0.5), frameon=False)
plt.tight_layout()
plt.savefig((PROJECT_DIR / "fig_shap_scatter_en.png").as_posix(), dpi=300, bbox_inches="tight")





