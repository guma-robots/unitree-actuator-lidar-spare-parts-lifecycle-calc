# unitree-actuator-lidar-spare-parts-lifecycle-calc

<!-- JIFUBAO_TOP_DESK:START -->
> **Overseas New Unitree / Event Rental (EXW-DDP, custom quote · `400-160-6010`)**: [**Wholesale Quote**](https://www.lllrobots.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc) | [**Event Rental**](https://www.lllrobots.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc) *(H1-2/H2/H2-X for research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export (`400-110-1606`)**: [**JiFuBao (`robotandpet.com`)**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc) — live Shanghai bench-test video & battery health logs
> **Custom Enterprise Dev & Shanghai Tech Tour**: [**Fleet Spare Parts & Maintenance Dev**](https://www.lllrobots.com/cases.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc) | [**Book Shanghai Showroom / Overseas Tech Tour**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc)
<!-- JIFUBAO_TOP_DESK:END -->

**Zero-dependency Python 3.9+ spare-parts lifecycle, actuator/reducer interval, rubber footpad wear, `Unitree L1` / `Livox Mid-360` LiDAR buffer, battery cycle retirement, and TCO calculator for `G1`, `R1`, `Go2`, and `B2` fleets.**

[中文说明 (README_zh.md)](README_zh.md) · [Bilingual Spares Rules](https://guma-robots.github.io/unitree-actuator-lidar-spare-parts-lifecycle-calc/) · [GitHub Pages Guide](docs/SPARES_LIFECYCLE_GATES_ZH_EN.md) · [GUMA Robots](https://www.lllrobots.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc) · [JiFuBao 48-Pt Spares & Pre-Owned Fleet](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc)

---


<!-- R48_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_g1_boxing_sparring.webp" alt="Unitree G1 actuator duty cycle hardware test 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_sgcc_substation_field.webp" alt="Unitree B2 LiDAR and patrol field service 2026"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-actuator-lidar-spare-parts-lifecycle-calc.git && cd unitree-actuator-lidar-spare-parts-lifecycle-calc && PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R48_2026_VISUAL_HERO:END -->
## No Fabricated Catalog Prices

This CLI embeds zero hardcoded vendor MSRP tables. Each spare-parts subsystem accepts either:
- `pricing_mode: "custom_quote_only"` (`unit_price_usd: null`), tracking required annual spare counts transparently without guessing catalog numbers, or
- `pricing_mode: "user_quote"`, multiplying user-entered unit quotes (and optional `JiFuBao` 48-point pre-owned alternative unit quotes) across `max(projected_annual_replacements, deficit)`.

---

## Evaluated Wear & Shelf-Buffer Gates

| Subsystem | Wear Drivers | Recommended Shelf Buffer & Gate |
|---|---|---|
| Rubber Footpads | `surface_type` (`indoor_mat` 0.70x / `concrete` 1.00x / `gravel_outdoor` 1.45x) & operating hours | `ceil(fleet_size / 2)` sets (minimum 1); deficit raises `WARN` |
| Joint Actuators & Reducers | `dust_tier` (`clean_lab` / `venue_stage` / `industrial_dust`), `torque_duty_factor`, platform hours | `2` spares for `>= 5` units, `1` for `2-4` units; deficit raises `REJECT` under `strict_uptime=True` |
| LiDAR (`L1` / `Mid-360`) | `dust_tier` optical wear & operating hours | `1` hot-spare LiDAR when `fleet_size >= 3`; `industrial_dust` flags optical guard interval + IP67 vs B2-Ex boundary |
| Battery Packs | `annual_cycles_per_unit / rated_battery_cycles` & `battery_wh` | `1` spare pack per robot unit; `> 300 Wh` flags `Class 9 UN38.3 PI965 <= 30% SoC CAO` air-freight booking |

---

## Quick Start

```bash
git clone https://github.com/guma-robots/unitree-actuator-lidar-spare-parts-lifecycle-calc.git
cd unitree-actuator-lidar-spare-parts-lifecycle-calc

# Run bundled B2 industrial patrol fleet demo
PYTHONPATH=src python3 -m unitree_spares_calc.cli demo

# Audit stocked clean-lab fleet & understocked high-wear gravel fleet
PYTHONPATH=src python3 -m unitree_spares_calc.cli audit examples/b2_patrol_fleet_spares_pass.json --json
PYTHONPATH=src python3 -m unitree_spares_calc.cli audit examples/understocked_high_wear_reject.json

# Run 12 unit tests
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## Spare Parts RFQ & 48-Point Pre-Owned Fleet Support

- **OEM Actuators, LiDAR & Fleet Maintenance (GUMA Robots)**: [Robots Studio Demo](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc) · [DAQ Center Demo](https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc) · [GoOM Robot](https://goomrobot.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc)
- **48-Point Inspected Pre-Owned Units & Backup Stock (JiFuBao)**: [robotandpet.com](https://robotandpet.com/?utm_source=github&utm_medium=readme&utm_campaign=unitree-actuator-lidar-spare-parts-lifecycle-calc)
- **Contact**: `hi@lllrobots.com` · `hello@info.robotandpet.com` · WhatsApp `+86 199 0379 9558`

License: `MIT`
