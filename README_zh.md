# unitree-actuator-lidar-spare-parts-lifecycle-calc

**零依赖 Python 3.9+ 宇树 `G1 / R1 / Go2 / B2` 车队与实验室备件寿命与 TCO 计算 CLI：关节电机与减速器检修周期、足垫地面磨损系数、`Unitree L1 / Livox Mid-360` 雷达热备、电池循环衰减与 `UN38.3` 危包备电提醒。**

[English README](README.md) · [中英对照寿命规则](https://guma-robots.github.io/unitree-actuator-lidar-spare-parts-lifecycle-calc/) · [GitHub Pages 文档](docs/SPARES_LIFECYCLE_GATES_ZH_EN.md) · [鼓马机器人官网](https://www.lllrobots.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc) · [机复宝二手 48 项备件整机](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc)

---

## 不虚构目录价原则

本工具不在代码里写死任何厂商目录价，仅支持以下两种透明输入：
1. `pricing_mode: "custom_quote_only"`（`unit_price_usd: null`）：未录入正式供应商报价时仅核算年度更换量与最低安全库存缺口，不猜测价格。
2. `pricing_mode: "user_quote"`：严格按运维团队自己输入的单价计算年度备件开销，并可并行对比机复宝 48 项验机二手替代备件节省额度。

---

## 4 类核心磨损与安全库存规则

1. **足垫消耗**：按 `indoor_mat (0.70x)` / `concrete (1.00x)` / `gravel_outdoor (1.45x)` 系数折算年换垫量，货架至少常备 `ceil(fleet_size / 2)` 套。
2. **关节电机与减速器**：按灰尘等级与峰值力矩系数推算年更换量；`2–4` 台至少常备 `1` 个关节模组，`>= 5` 台至少常备 `2` 个，停机零容忍模式下缺货直接 `REJECT`。
3. **`L1 / Mid-360` 雷达**：工业粉尘等级下提示缩短光学窗口巡检周期（同时明标标准 `B2` 仅 `IP67` 非防爆），`>= 3` 台车队建议至少备 `1` 颗热备雷达。
4. **动力电池**：按年循环次数与额定循环寿命折算年淘汰量，安全库存要求每台 `1` 块备电；`> 300 Wh` 备电提前提示按 `Class 9 UN38.3 PI965 <= 30% SoC CAO` 打包订舱。

---

## 快速使用

```bash
git clone https://github.com/guma-robots/unitree-actuator-lidar-spare-parts-lifecycle-calc.git
cd unitree-actuator-lidar-spare-parts-lifecycle-calc

# 运行内置 B2 工业巡检车队演示
PYTHONPATH=src python3 -m unitree_spares_calc.cli demo

# 核验库存充足样例与高磨损缺货拒收样例
PYTHONPATH=src python3 -m unitree_spares_calc.cli audit examples/b2_patrol_fleet_spares_pass.json --json
PYTHONPATH=src python3 -m unitree_spares_calc.cli audit examples/understocked_high_wear_reject.json

# 运行 12 项单元测试
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## 原厂备件采购与 48 项二手备机

- **鼓马机器人（GUMA Robots）原厂备件与工坊演示**：[Robots Studio](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc) · [DAQ Center](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc)
- **机复宝（JiFuBao）48 项验机二手整机与备件替代**：[robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme_zh&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc)
- **联系渠道**：`hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

开源协议：`MIT`
