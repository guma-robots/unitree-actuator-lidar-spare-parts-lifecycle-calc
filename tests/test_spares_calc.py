import copy
import json
from pathlib import Path
import tempfile
import unittest

from unitree_spares_calc import DEFAULT_DEMO_FLEET, calculate_spares_lifecycle
from unitree_spares_calc.cli import main as cli_main


class TestSparesLifecycleCalc(unittest.TestCase):
    def test_01_demo_b2_fleet_warns_only_for_custom_quote_dust_and_un383(self) -> None:
        report = calculate_spares_lifecycle(copy.deepcopy(DEFAULT_DEMO_FLEET))
        self.assertEqual(report.status, "WARN")
        self.assertEqual(report.custom_quote_only_lines, 1)
        self.assertGreater(report.preowned_savings_usd, 0.0)
        codes = {f.code for f in report.findings}
        self.assertIn("CUSTOM_QUOTE_SPARES_PRESENT", codes)
        self.assertIn("INDUSTRIAL_DUST_LIDAR_LENS_CARE", codes)
        self.assertIn("HIGH_WH_SPARE_BATTERY_UN383_CAO", codes)

    def test_02_fully_stocked_clean_lab_sub300wh_passes_clean(self) -> None:
        cfg = {
            "fleet_id": "go2_clean_lab_01",
            "platform": "go2",
            "fleet_size": 2,
            "annual_operating_hours_per_unit": 400.0,
            "annual_cycles_per_unit": 150.0,
            "rated_battery_cycles": 500.0,
            "battery_wh": 295.0,
            "surface_type": "indoor_mat",
            "dust_tier": "clean_lab",
            "lidar_model": "l1_uart",
            "spares_on_hand": {"footpads": 2, "actuators": 1, "lidar_modules": 0, "batteries": 2},
            "part_quotes": {
                "footpads": {"pricing_mode": "user_quote", "unit_price_usd": 100.0},
                "actuators": {"pricing_mode": "user_quote", "unit_price_usd": 500.0},
                "lidar_modules": {"pricing_mode": "user_quote", "unit_price_usd": 400.0},
                "batteries": {"pricing_mode": "user_quote", "unit_price_usd": 500.0},
            },
        }
        report = calculate_spares_lifecycle(cfg)
        self.assertEqual(report.status, "PASS")
        self.assertEqual(report.findings, [])

    def test_03_missing_actuators_or_batteries_under_strict_uptime_rejected(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_FLEET)
        cfg["spares_on_hand"]["actuators"] = 0
        cfg["spares_on_hand"]["batteries"] = 1
        report = calculate_spares_lifecycle(cfg)
        self.assertEqual(report.status, "REJECT")
        codes = {f.code for f in report.findings}
        self.assertIn("SPARES_BUFFER_DEFICIT_ACTUATORS", codes)
        self.assertIn("SPARES_BUFFER_DEFICIT_BATTERIES", codes)

    def test_04_relaxed_uptime_turns_actuator_deficit_into_warn(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_FLEET)
        cfg["strict_uptime"] = False
        cfg["spares_on_hand"]["actuators"] = 0
        report = calculate_spares_lifecycle(cfg)
        self.assertEqual(report.status, "WARN")
        act = [f for f in report.findings if f.code == "SPARES_BUFFER_DEFICIT_ACTUATORS"][0]
        self.assertEqual(act.severity, "WARN")

    def test_05_gravel_surface_increases_footpad_replacements_vs_indoor_mat(self) -> None:
        base = copy.deepcopy(DEFAULT_DEMO_FLEET)
        base["surface_type"] = "indoor_mat"
        r_mat = calculate_spares_lifecycle(base)
        base["surface_type"] = "gravel_outdoor"
        r_gravel = calculate_spares_lifecycle(base)
        fp_mat = [s for s in r_mat.subsystems if s.subsystem == "footpads"][0].projected_annual_replacements
        fp_gravel = [s for s in r_gravel.subsystems if s.subsystem == "footpads"][0].projected_annual_replacements
        self.assertGreater(fp_gravel, fp_mat)

    def test_06_lidar_buffer_required_when_fleet_three_or_more(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_FLEET)
        cfg["spares_on_hand"]["lidar_modules"] = 0
        report = calculate_spares_lifecycle(cfg)
        self.assertIn("SPARES_BUFFER_DEFICIT_LIDAR_MODULES", {f.code for f in report.findings})

    def test_07_humanoid_g1_and_r1_supported(self) -> None:
        for plat in ("g1", "r1"):
            cfg = copy.deepcopy(DEFAULT_DEMO_FLEET)
            cfg["platform"] = plat
            report = calculate_spares_lifecycle(cfg)
            self.assertEqual(report.platform, plat)

    def test_08_custom_quote_only_never_invents_prices(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_FLEET)
        cfg["part_quotes"] = {}
        report = calculate_spares_lifecycle(cfg)
        self.assertEqual(report.quoted_annual_spares_usd, 0.0)
        self.assertEqual(report.preowned_alt_spares_usd, 0.0)
        self.assertEqual(report.custom_quote_only_lines, 4)

    def test_09_preowned_savings_computed_from_user_alt_quotes(self) -> None:
        report = calculate_spares_lifecycle(copy.deepcopy(DEFAULT_DEMO_FLEET))
        self.assertGreater(report.quoted_annual_spares_usd, report.preowned_alt_spares_usd)
        self.assertEqual(
            round(report.quoted_annual_spares_usd - report.preowned_alt_spares_usd, 2),
            report.preowned_savings_usd,
        )

    def test_10_lidar_none_sets_zero_lidar_demand_and_buffer(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_FLEET)
        cfg["lidar_model"] = "none"
        cfg["spares_on_hand"]["lidar_modules"] = 0
        report = calculate_spares_lifecycle(cfg)
        lid = [s for s in report.subsystems if s.subsystem == "lidar_modules"][0]
        self.assertEqual(lid.projected_annual_replacements, 0)
        self.assertEqual(lid.recommended_shelf_buffer, 0)

    def test_11_nan_hours_or_bad_fleet_size_fails_closed(self) -> None:
        cfg = copy.deepcopy(DEFAULT_DEMO_FLEET)
        cfg["annual_operating_hours_per_unit"] = float("nan")
        with self.assertRaises(ValueError):
            calculate_spares_lifecycle(cfg)

        cfg2 = copy.deepcopy(DEFAULT_DEMO_FLEET)
        cfg2["fleet_size"] = 0
        with self.assertRaises(ValueError):
            calculate_spares_lifecycle(cfg2)

    def test_12_cli_demo_audit_strict_and_json(self) -> None:
        self.assertEqual(cli_main(["demo", "--json"]), 0)
        self.assertEqual(cli_main(["demo", "--strict"]), 1)
        cfg = copy.deepcopy(DEFAULT_DEMO_FLEET)
        cfg["spares_on_hand"]["actuators"] = 0
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "reject_spares.json"
            p.write_text(json.dumps(cfg), encoding="utf-8")
            self.assertEqual(cli_main(["audit", str(p)]), 1)


if __name__ == "__main__":
    unittest.main()
