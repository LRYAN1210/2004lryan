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
            pollutant]) / 1e10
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


if __name__ == "__main__":
    # 示例输入：发电量（kWh）
    power_generation = 1e9  # 10 亿 kWh
    # 调用函数并输出结果
    emissions = calculate_emissions_for_power_generation(power_generation)
    print(emissions)
