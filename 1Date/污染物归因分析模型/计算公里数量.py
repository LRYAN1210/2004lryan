import pandas as pd
import numpy as np
from pathlib import Path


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


def calculate_energy_consumption_from_excel(file_path, a,b,sheet_name='Sheet3'):
    # 解析传入路径，若为相对路径则基于脚本目录解析
    input_path = Path(file_path)
    if not input_path.is_absolute():
        input_path = Path(__file__).resolve().parent / input_path
    # 读取 Excel 文件
    df = pd.read_excel(input_path, sheet_name=sheet_name)

    # 平均行驶里程（万公里）
    average_km = {
        '纯电动汽车保有量(万辆)': 1.2,
        '油电混合车保有量(万辆)': 1.5,
        '纯油车保有量(万辆)': 1.8
    }

    # 类型转换避免异常
    df['油电混合车保有量(万辆)'] = pd.to_numeric(df['油电混合车保有量(万辆)'], errors='coerce')

    # 计算每种车的行驶公里数（亿公里）
    for col in average_km:
        km_col = col.replace('保有量(万辆)', '行驶公里数(亿公里)')
        df[km_col] = df[col] * average_km[col] * 1e4 / 1e8

    # 单位能耗
    electric_car_power = 0.17  # kWh/km
    fuel_car_power = 0.00004125  # 吨/km

    # 电车能耗
    df['纯电动汽车每年消耗电量(亿千瓦时)'] = df['纯电动汽车行驶公里数(亿公里)'] * 1e8 * electric_car_power / 1e8

    # 油车能耗
    df['纯油车每年消耗油量(万吨)'] = df['纯油车行驶公里数(亿公里)'] * 1e8 * fuel_car_power / 1e4

    # 混动车行驶公里
    mixed_km = df['油电混合车行驶公里数(亿公里)']

    # 混动车电耗比例 sigmoid 模型
    def electric_ratio(km, a, b):
        return 1 / (1 + np.exp(a * (km - b)))

    ratio = electric_ratio(mixed_km,a,b)

    # 混动车能耗
    df['油电混合车每年消耗电量(亿千瓦时)'] = mixed_km * 1e8 * ratio * electric_car_power / 1e8
    df['油电混合车每年消耗油量(万吨)'] = mixed_km * 1e8 * (1 - ratio) * fuel_car_power / 1e4

    # 总电量 / 总油量
    df['总电量(亿千瓦时)'] = df['纯电动汽车每年消耗电量(亿千瓦时)'] + df['油电混合车每年消耗电量(亿千瓦时)']
    df['总油量(万吨)'] = df['纯油车每年消耗油量(万吨)'] + df['油电混合车每年消耗油量(万吨)']
    df[['CO(吨)', 'NOx(吨)', 'SO₂(吨)', 'VOCs(吨)']] = (df['总油量(万吨)'].apply(
        lambda x: pd.Series(calculate_pollution_avg(x))
    ) + df['总电量(亿千瓦时)'].apply(
        lambda x: pd.Series(calculate_emissions_for_power_generation(x))
    ))

    return df[['年份', '总电量(亿千瓦时)', '总油量(万吨)', 'CO(吨)', 'NOx(吨)', 'SO₂(吨)', 'VOCs(吨)']]


# ========== 🎯 使用演示 ==========

result_df = calculate_energy_consumption_from_excel('汽车变化.xlsx',1,1, sheet_name='Sheet3')
print(result_df)


def process_single_row(year, ev, hybrid, ice, a=1, b=1):
    """
    处理单行车辆保有量数据，计算能源消耗和污染物排放

    参数：
    year        : 年份（整数）
    ev          : 纯电动汽车保有量（万辆）
    hybrid      : 油电混合车保有量（万辆）
    ice         : 纯油车保有量（万辆）
    a, b        : sigmoid函数参数（默认值为1）

    返回：
    包含计算结果的字典
    """
    # 平均行驶里程（万公里）
    avg_km = {
        'ev': 1.2,
        'hybrid': 1.5,
        'ice': 1.8
    }

    # 单位能耗
    electric_power = 0.17  # kWh/km
    fuel_power = 0.00004125  # 吨/km

    # 计算各类车辆行驶公里数（亿公里）
    ev_km = ev * avg_km['ev'] * 1e4 / 1e8
    hybrid_km = hybrid * avg_km['hybrid'] * 1e4 / 1e8
    ice_km = ice * avg_km['ice'] * 1e4 / 1e8

    # 计算能源消耗
    # 纯电车
    ev_total_power = ev_km * 1e8 * electric_power / 1e8
    # 纯油车
    ice_total_oil = ice_km * 1e8 * fuel_power / 1e4
    # 混动车
    ratio = 1 / (1 + np.exp(a * (hybrid_km - b)))
    hybrid_power = hybrid_km * 1e8 * ratio * electric_power / 1e8
    hybrid_oil = hybrid_km * 1e8 * (1 - ratio) * fuel_power / 1e4

    # 总能耗
    total_power = ev_total_power + hybrid_power
    total_oil = ice_total_oil + hybrid_oil

    # 计算污染物排放
    # 燃油部分
    oil_emissions = calculate_pollution_avg(total_oil)
    # 电力部分
    power_emissions = calculate_emissions_for_power_generation(total_power)

    # 合并结果
    result = {
        '年份': year,
        '总电量(亿千瓦时)': total_power,
        '总油量(万吨)': total_oil,
        'CO(吨)': oil_emissions[0] + power_emissions[0],
        'NOx(吨)': oil_emissions[1] + power_emissions[1],
        'SO₂(吨)': oil_emissions[2] + power_emissions[2],
        'VOCs(吨)': oil_emissions[3] + power_emissions[3]
    }

    # 四舍五入保留两位小数
    for key in result:
        if isinstance(result[key], float):
            result[key] = round(result[key], 2)

    return result