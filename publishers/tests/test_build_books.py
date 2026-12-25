import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "publishers"))

import build_books  # noqa: E402


class VerificationDateValidationTests(unittest.TestCase):
    def _write_record(self, root: Path, recorded: str) -> None:
        example_dir = root / "examples" / "sample"
        example_dir.mkdir(parents=True)
        (example_dir / "VERIFICATION.md").write_text(
            f"# Verification\n\n**Recorded:** {recorded}  \n",
            encoding="utf-8",
        )

    def test_rejects_future_verification_date(self) -> None:
        future = date.today() + timedelta(days=1)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_record(root, future.isoformat())
            errors = build_books.validate_verification_dates(root)
        self.assertEqual(len(errors), 1)
        self.assertIn("later than the build date", errors[0])

    def test_accepts_current_verification_date(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_record(root, date.today().isoformat())
            self.assertEqual(build_books.validate_verification_dates(root), [])

    def test_accepts_earlier_verification_date(self) -> None:
        earlier = date.today() - timedelta(days=10)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_record(root, earlier.isoformat())
            self.assertEqual(build_books.validate_verification_dates(root), [])


if __name__ == "__main__":
    unittest.main()
