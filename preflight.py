"""Offline, read-only host capability probe; Python 3.6+ standard library."""
import json
import platform
import re
import shutil
import sys
from pathlib import Path


def read_small(path):
    try:
        with path.open("rb") as stream:
            return stream.read(16384).decode("utf-8", "replace")
    except OSError:
        return ""


def probe(root=Path("/"), simulated=False):
    model = read_small(root / "proc/device-tree/model").lower()
    memory = read_small(root / "proc/meminfo")
    match = re.search(r"^MemTotal:\s+(\d+)\s+kB$", memory, re.M)
    release = read_small(root / "etc/nv_tegra_release")
    l4t = re.search(r"^# R(\d+) \(release\), REVISION: ([0-9.]+)", release)
    os_release = read_small(root / "etc/os-release")
    ubuntu = re.search(r'^ID="?ubuntu"?$', os_release, re.M)
    version = re.search(r'^VERSION_ID="?(\d+\.\d+)"?$', os_release, re.M)
    arch = None if simulated else platform.machine()
    arch = arch if arch in ("aarch64", "arm64", "x86_64", "AMD64") else "unknown"
    return {
        "schema_version": 1,
        "evidence": "simulation" if simulated else "local_observation",
        "board_candidate": "jetson_nano" if "jetson nano" in model else "unknown",
        "architecture": arch,
        "memory_kib": int(match.group(1)) if match else None,
        "l4t": "{}.{}".format(*l4t.groups()) if l4t else None,
        "os": "ubuntu" if ubuntu else "unknown",
        "os_version": version.group(1) if ubuntu and version else None,
        "python": list(sys.version_info[:3]) if not simulated else None,
        "docker_available": bool(shutil.which("docker")) if not simulated else None,
        "tegrastats_available": bool(shutil.which("tegrastats")) if not simulated else None,
        "hardware_validated": False,
        "runtime_recommendation": "native_read_only",
    }


if __name__ == "__main__":
    print(json.dumps(probe(), sort_keys=True, indent=2))
