import tempfile
import unittest
from pathlib import Path
from preflight import probe


class PreflightTests(unittest.TestCase):
    def test_missing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = probe(Path(tmp), simulated=True)
            self.assertIsNone(result["memory_kib"])
            self.assertEqual(result["board_candidate"], "unknown")
            self.assertFalse(result["hardware_validated"])

    def test_fixture_privacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, value in {
                "proc/device-tree/model": "NVIDIA Jetson Nano\x00private-id",
                "proc/meminfo": "MemTotal: 4000000 kB\n",
                "etc/nv_tegra_release": "# R32 (release), REVISION: 7.6, SECRET",
                "etc/os-release": 'ID=ubuntu\nVERSION_ID="18.04"\nPRIVATE=secret',
            }.items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(value)
            result = probe(root, simulated=True)
            self.assertEqual(result["board_candidate"], "jetson_nano")
            self.assertEqual(result["memory_kib"], 4000000)
            self.assertEqual(result["l4t"], "32.7.6")
            self.assertEqual(result["os_version"], "18.04")
            self.assertEqual(result["evidence"], "simulation")
            self.assertNotIn("secret", str(result).lower())
            self.assertNotIn("private", str(result).lower())
            self.assertFalse(result["hardware_validated"])

    def test_alternate_root_is_always_simulation(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = probe(Path(tmp))
            self.assertEqual(result["evidence"], "simulation")
            self.assertIsNone(result["python"])
            self.assertIsNone(result["docker_available"])
            self.assertFalse(result["hardware_validated"])

    def test_model_after_null_is_not_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / "proc/device-tree/model"
            path.parent.mkdir(parents=True)
            path.write_bytes(b"Unknown board\x00NVIDIA Jetson Nano")
            self.assertEqual(probe(root)["board_candidate"], "unknown")
