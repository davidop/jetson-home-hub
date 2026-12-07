"""Declarative module manifest validation; offline, stdlib-only (Python 3.6+)."""
import json
import re

MAX_BYTES = 16384
MAX_DEPENDENCIES = 32
ID = re.compile(r"[a-z][a-z0-9-]{0,47}\Z")
VERSION = re.compile(r"(?:0|[1-9][0-9]{0,5})\.(?:0|[1-9][0-9]{0,5})\.(?:0|[1-9][0-9]{0,5})\Z")
FIELDS = {"schema_version", "id", "version", "runtime", "architectures",
          "memory_mib", "dependencies", "capabilities"}
ARCHITECTURES = {"aarch64", "x86_64"}
CAPABILITIES = {"local-read", "fixture-read"}


class ManifestError(ValueError):
    """Invalid or unsupported manifest; messages never include input values."""


def _reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ManifestError("Duplicate JSON field")
        result[key] = value
    return result


def _identifier(value):
    return isinstance(value, str) and ID.fullmatch(value) is not None


def _enumeration(values, allowed, field, required=False):
    if (not isinstance(values, list) or len(values) > len(allowed)
            or (required and not values)
            or any(not isinstance(v, str) or v not in allowed for v in values)
            or len(set(values)) != len(values)):
        raise ManifestError("Invalid " + field)


def validate_manifest(document):
    """Validate a v1 manifest and return a detached, normalized declaration.

    Validation is not authorization, compatibility verification or execution.
    """
    if not isinstance(document, dict) or set(document) != FIELDS:
        raise ManifestError("Invalid manifest fields")
    if type(document["schema_version"]) is not int or document["schema_version"] != 1:
        raise ManifestError("Unsupported schema version")
    if not _identifier(document["id"]):
        raise ManifestError("Invalid module id")
    version = document["version"]
    if not isinstance(version, str) or not VERSION.fullmatch(version):
        raise ManifestError("Invalid module version")
    if document["runtime"] not in ("native", "container"):
        raise ManifestError("Invalid runtime")
    _enumeration(document["architectures"], ARCHITECTURES, "architectures", True)
    memory = document["memory_mib"]
    if type(memory) is not int or not 1 <= memory <= 4096:
        raise ManifestError("Invalid memory budget")
    dependencies = document["dependencies"]
    if (not isinstance(dependencies, list) or len(dependencies) > MAX_DEPENDENCIES
            or any(not _identifier(v) or v == document["id"] for v in dependencies)
            or len(set(dependencies)) != len(dependencies)):
        raise ManifestError("Invalid dependencies")
    _enumeration(document["capabilities"], CAPABILITIES, "capabilities")
    return {key: list(value) if isinstance(value, list) else value
            for key, value in document.items()}


def parse_manifest(data):
    """Parse bounded UTF-8 JSON; reject ambiguous duplicate keys."""
    if not isinstance(data, bytes) or len(data) > MAX_BYTES:
        raise ManifestError("Invalid manifest size or encoding")
    try:
        document = json.loads(data.decode("utf-8"), object_pairs_hook=_reject_duplicates)
    except ManifestError:
        raise
    except (ValueError, RecursionError):
        raise ManifestError("Invalid manifest JSON") from None
    return validate_manifest(document)
