import unittest
import json
import tempfile
from pathlib import Path

from src.ephemeris import EphemerisError, _format_epoch, _parse_vector_payload, load_horizons_snapshot


class TestEphemerisParsing(unittest.TestCase):
    def test_datetime_is_normalized_to_utc(self):
        self.assertEqual(_format_epoch("2026-11-14T00:00:00"), "2026-11-14 00:00:00")

    def test_vector_table_is_converted_to_si(self):
        payload = {
            "signature": {"source": "NASA/JPL Horizons API", "version": "1.3"},
            "result": """Header
$$SOE
2461358.5, A.D. 2026-Nov-14 00:00:00.0000, 1, 2, 3, 4, 5, 6
$$EOE
Footer""",
        }

        state = _parse_vector_payload(payload, "Earth", "399")

        self.assertEqual(state["position_km"], [1.0, 2.0, 3.0])
        self.assertEqual(state["velocity_km_s"], [4.0, 5.0, 6.0])
        self.assertEqual(state["position_m"], [1000.0, 2000.0, 3000.0])
        self.assertEqual(state["velocity_m_s"], [4000.0, 5000.0, 6000.0])
        self.assertEqual(state["epoch_returned"], "A.D. 2026-Nov-14 00:00:00.0000")

    def test_horizons_error_field_is_rejected(self):
        with self.assertRaisesRegex(EphemerisError, "rejected target"):
            _parse_vector_payload({"error": "invalid target"}, "Earth", "999")

    def test_missing_table_is_rejected(self):
        with self.assertRaisesRegex(EphemerisError, "no data table markers"):
            _parse_vector_payload({"result": "not a vector table"}, "Earth", "399")

    def test_snapshot_file_is_validated_and_loaded(self):
        snapshot = {
            "metadata": {"source": "NASA/JPL Horizons API"},
            "states": {
                "Earth": {
                    "position_m": [1.0, 2.0, 3.0],
                    "velocity_m_s": [4.0, 5.0, 6.0],
                }
            },
        }
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "snapshot.json"
            path.write_text(json.dumps(snapshot), encoding="utf-8")

            loaded = load_horizons_snapshot(path)

        self.assertEqual(loaded, snapshot)


if __name__ == "__main__":
    unittest.main()