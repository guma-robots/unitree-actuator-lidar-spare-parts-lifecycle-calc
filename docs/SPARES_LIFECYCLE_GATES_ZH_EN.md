# Unitree Fleet Spare-Parts Lifecycle Rules (EN / 中文)

Rules implemented in `unitree_spares_calc.calculator.calculate_spares_lifecycle`:

1. **No Fabricated Catalog Pricing**
   - Missing entries or `pricing_mode="custom_quote_only"` with `unit_price_usd=null` increment `custom_quote_only_lines` without inventing vendor MSRPs.
   - `pricing_mode="user_quote"` computes `unit_price_usd * max(projected_annual_replacements, deficit)` solely from user inputs.

2. **Surface, Dust & Duty Multipliers**
   - `surface_type`: `indoor_mat` (`0.70x`), `concrete` (`1.00x`), `gravel_outdoor` (`1.45x`).
   - `dust_tier`: `clean_lab` (`1.00x`), `venue_stage` (`1.15x`), `industrial_dust` (`1.40x`).
   - `industrial_dust` + active LiDAR issues `INDUSTRIAL_DUST_LIDAR_LENS_CARE` warning and reminds buyers that standard `B2` is `IP67` only (non-Ex/non-ATEX).

3. **Minimum Shelf Buffers & Strict Uptime**
   - `footpads`: `max(1, ceil(fleet_size / 2))`.
   - `actuators`: `2` if `fleet_size >= 5`, `1` if `fleet_size >= 2`, else `0`.
   - `lidar_modules`: `1` if `fleet_size >= 3` and `lidar_model != "none"`, else `0`.
   - `batteries`: `fleet_size` (`1` spare per unit). Under `strict_uptime=True`, deficits on `actuators` or `batteries` raise `REJECT`.

4. **UN38.3 >300 Wh Spare Pack Booking**
   - `battery_wh > 300` raises `HIGH_WH_SPARE_BATTERY_UN383_CAO` reminder for Class 9 `UN38.3 PI965 <= 30% SoC CAO` air-freight scheduling.
