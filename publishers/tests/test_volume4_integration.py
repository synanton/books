import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "publishers"))

import audit_volume4_integration as integration  # noqa: E402


class Volume4IntegrationGateTests(unittest.TestCase):
    def test_final_integration_gate_passes(self) -> None:
        self.assertEqual(integration.collect_errors(), [])


if __name__ == "__main__":
    unittest.main()
