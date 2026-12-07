"""Fail-closed read-only module admission planning (Python 3.6+)."""
from module_manifest import validate_manifest

MAX_MODULES = 32
# Conservative planning ceiling, not a measured allocation or hardware claim.
OS_RESERVE_MIB = 1024
MAX_MODULE_MIB = 2048


class PlanError(ValueError):
    """No plan can be produced; diagnostics do not include input values."""


def plan_modules(manifests, preflight):
    """Return deterministic dependency order only; never launch modules."""
    if not isinstance(manifests, list) or not 1 <= len(manifests) <= MAX_MODULES:
        raise PlanError("Invalid module count")
    modules = {}
    for manifest in manifests:
        module = validate_manifest(manifest)
        if module["id"] in modules:
            raise PlanError("Duplicate module id")
        modules[module["id"]] = module
    if not isinstance(preflight, dict):
        raise PlanError("Invalid preflight")
    if preflight.get("evidence") not in ("simulation", "local_observation"):
        raise PlanError("Unknown evidence")
    arch = preflight.get("architecture")
    if arch == "arm64":
        arch = "aarch64"
    elif arch == "AMD64":
        arch = "x86_64"
    if arch not in ("aarch64", "x86_64"):
        raise PlanError("Unknown architecture")
    memory = preflight.get("memory_kib")
    if type(memory) is not int or memory < 1:
        raise PlanError("Unknown memory")
    budget = min(MAX_MODULE_MIB, max(0, memory // 1024 - OS_RESERVE_MIB))
    declared = sum(module["memory_mib"] for module in modules.values())
    if declared > budget:
        raise PlanError("Declared memory exceeds planning ceiling")
    for module in modules.values():
        if arch not in module["architectures"]:
            raise PlanError("Architecture mismatch")
        if module["runtime"] == "container" and preflight.get("docker_available") is not True:
            raise PlanError("Container runtime not detected")
        if any(dep not in modules for dep in module["dependencies"]):
            raise PlanError("Missing dependency")
    order = []
    pending = set(modules)
    while pending:
        ready = sorted(mid for mid in pending
                       if all(dep in order for dep in modules[mid]["dependencies"]))
        if not ready:
            raise PlanError("Dependency cycle")
        order.extend(ready)
        pending.difference_update(ready)
    return {"schema_version": 1, "mode": "read_only_plan",
            "evidence": preflight["evidence"], "hardware_validated": False,
            "execution_authorized": False, "budget_mib": budget,
            "declared_mib": declared, "order": order}
