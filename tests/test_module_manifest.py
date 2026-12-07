import copy
import json
import unittest

from module_manifest import ManifestError, parse_manifest, validate_manifest


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.valid = {
            "schema_version": 1, "id": "energy-fixture", "version": "0.1.0",
            "runtime": "native", "architectures": ["aarch64", "x86_64"],
            "memory_mib": 32, "dependencies": ["core"], "capabilities": ["fixture-read"],
        }

    def test_valid_and_detached(self):
        result = parse_manifest(json.dumps(self.valid).encode("utf-8"))
        self.assertEqual(result, self.valid)
        result = validate_manifest(self.valid)
        result["dependencies"].append("other")
        self.assertEqual(self.valid["dependencies"], ["core"])

    def test_fail_closed(self):
        cases = [
            ("schema_version", True), ("schema_version", 2), ("id", "../secret"),
            ("id", "core\n"), ("version", "01.0.0"), ("version", "v1.2.3"),
            ("runtime", ["native"]), ("runtime", "shell"), ("architectures", []),
            ("architectures", ["arm64"]), ("architectures", ["aarch64", "aarch64"]),
            ("memory_mib", True), ("memory_mib", 0), ("memory_mib", 4097),
            ("memory_mib", 32.0), ("dependencies", ["energy-fixture"]),
            ("dependencies", ["core", "core"]), ("dependencies", [{}]),
            ("dependencies", ["x%d" % i for i in range(33)]),
            ("capabilities", ["physical-write"]), ("capabilities", ["network"]),
            ("capabilities", [{}]), ("capabilities", ["local-read", "local-read"]),
        ]
        for key, value in cases:
            with self.subTest(key=key, value=value):
                bad = copy.deepcopy(self.valid)
                bad[key] = value
                with self.assertRaises(ManifestError):
                    validate_manifest(bad)

    def test_unknown_and_missing_fields(self):
        for bad in (dict(self.valid, command="private-secret"), {}, []):
            with self.assertRaises(ManifestError) as error:
                validate_manifest(bad)
            self.assertNotIn("private-secret", str(error.exception))

    def test_bounded_json(self):
        for data in (b'{"id":"a","id":"b"}', b'\xff', b" " * 16385,
                     b"[" * 2000 + b"]" * 2000, b"null", "not bytes"):
            with self.subTest(size=len(data)):
                with self.assertRaises(ManifestError):
                    parse_manifest(data)
