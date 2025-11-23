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


# 示例：如需独立运行本文件进行快速检查
if __name__ == "__main__":
    result = calculate_pollution_avg(1000)  # 单位：万吨
    print(result)
