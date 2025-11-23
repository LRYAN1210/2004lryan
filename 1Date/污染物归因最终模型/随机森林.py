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

    # 计算天然气和石油每发 1kWh 电的污染物排放量
    gas_pollutant_emissions = {
        pollutant: calculate_fuel_consumption(gas_efficiency, gas_calorific_value) * factor
        for pollutant, factor in gas_emission_factors.items()
    }
    oil_pollutant_emissions = {
        pollutant: calculate_fuel_consumption(oil_efficiency, oil_calorific_value) * factor
        for pollutant, factor in oil_emission_factors.items()
    }

    # 计算天然气和石油的污染物总排放量
    total_gas_emissions = {
        pollutant: gas_pollutant_emissions[pollutant] * gas_ratio * power_generation
        for pollutant in gas_pollutant_emissions
    }
    total_oil_emissions = {
        pollutant: oil_pollutant_emissions[pollutant] * oil_ratio * power_generation
        for pollutant in oil_pollutant_emissions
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

    return emissions_array




import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error
from sklearn.metrics import mean_squared_error, r2_score
from pathlib import Path
# 读取 Excel 数据（基于脚本位置解析路径）
PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "汽车变化.xlsx"
df = pd.read_excel(DATA_FILE)

# 提取输入特征和污染物排放目标值
# 输入特征：纯电动汽车、油电混合车、纯油车保有量（单位：万辆）
X = df[['纯电动汽车保有量(万辆)', '油电混合车保有量(万辆)', '纯油车保有量(万辆)']].values

# 目标值：各污染物排放量（单位：MKT 或 万吨，注意实际单位需与数据一致）
y = df[['CO排放量(MKT)', 'Nox排放量（万吨）', 'SO排放量（万吨）', 'VOCS-易挥发性有机物（万吨）']].values

# 划分训练集与测试集（80% 训练，20% 测试）
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 构建随机森林回归模型（多目标回归）
rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
rf_model.fit(X_train, y_train)

# 对测试集进行预测
y_pred = rf_model.predict(X_test)

# 计算均方误差（MSE）
mse = mean_squared_error(y_test, y_pred)
print(f"测试集均方误差: {mse:.4f}\n")

# 输出测试样本的预测值和真实值
print("预测值：")
for i, pred in enumerate(y_pred):
    print(f"样本 {i+1}: {np.round(pred, 4)}")

print("\n真实值：")
for i, true_val in enumerate(y_test):
    print(f"样本 {i+1}: {np.round(true_val, 4)}")
# ---------------------------------------------------------------------------
# 针对测试集中选取10条记录，计算各污染物的 R² 系数
# 如果测试集不足10条，则全部计算
n_records = 10 if len(X_test) >= 10 else len(X_test)
X_test_10 = X_test[:n_records]
y_test_10 = y_test[:n_records]
y_pred_10 = rf_model.predict(X_test_10)

# 分别计算每个污染物（目标）的 R²
# r2_score 返回的数组中，顺序与目标的列顺序一致
r2_per_target = r2_score(y_test_10, y_pred_10, multioutput='raw_values')
print("\n选取的10条记录中各污染物的 R² 系数：")
target_names = ['CO排放量', 'Nox排放量', 'SO2排放量', 'VOCS排放量']
for name, r2_val in zip(target_names, r2_per_target):
    print(f"{name} 的 R²: {r2_val:.4f}")

# 计算整体R²（multioutput 默认均值）
r2_overall = r2_score(y_test_10, y_pred_10)
print(f"\n选取的10条记录整体 R²: {r2_overall:.4f}")