import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

from hub_cli import main
from module_supervisor import PlanError, plan_modules


def module(mid, dependencies=None, memory=32, runtime="native"):
    return {"schema_version": 1, "id": mid, "version": "0.1.0",
            "runtime": runtime, "architectures": ["aarch64"],
            "memory_mib": memory, "dependencies": dependencies or [],
            "capabilities": ["fixture-read"]}


class SupervisorTests(unittest.TestCase):
    def setUp(self):
        self.host = {"evidence": "simulation", "architecture": "arm64",
                     "memory_kib": 4000000, "docker_available": False}

    def test_order_and_provenance(self):
        result = plan_modules([module("b", ["a"]), module("a")], self.host)
        self.assertEqual(result["order"], ["a", "b"])
        self.assertEqual(result["evidence"], "simulation")
        self.assertEqual(result["declared_mib"], 64)
        self.assertFalse(result["hardware_validated"])
        self.assertFalse(result["execution_authorized"])

    def test_denials(self):
        cases = [[module("a"), module("a")], [module("a", ["missing"])],
                 [module("a", ["b"]), module("b", ["a"])],
                 [module("a", memory=2049)], [module("a", runtime="container")]]
        for modules in cases:
            with self.assertRaises(PlanError):
                plan_modules(modules, self.host)
        for key, value in (("architecture", "unknown"), ("architecture", "x86_64"),
                           ("memory_kib", None), ("memory_kib", 1024),
                           ("evidence", "certified")):
            with self.assertRaises(PlanError):
                plan_modules([module("a")], dict(self.host, **{key: value}))

    def test_cli_and_privacy(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "private-name.json"
            path.write_text(json.dumps(module("a")), encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(main(["validate", str(path)]), 0)
            self.assertEqual(json.loads(output.getvalue())["count"], 1)
            path.write_text("private-secret", encoding="utf-8")
            link = Path(tmp) / "private-link"
            link.symlink_to(path)
            fifo = Path(tmp) / "private-fifo"
            os.mkfifo(str(fifo))
            for bad in (path, link, fifo, Path(tmp) / "missing"):
                error = io.StringIO()
                with contextlib.redirect_stderr(error):
                    self.assertEqual(main(["validate", str(bad)]), 2)
                self.assertNotIn("private", error.getvalue())
