"""Local read-only CLI; Python 3.6+ standard library."""
import argparse
import json
import os
import stat
import sys

from module_manifest import MAX_BYTES, ManifestError, parse_manifest
from module_supervisor import MAX_MODULES, PlanError, plan_modules
from preflight import probe


def read_manifest(path):
    # Explicit paths only; no symlinks, devices, or blocking FIFO reads.
    if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_NONBLOCK"):
        raise ManifestError("Secure file open unavailable")
    if not stat.S_ISREG(os.lstat(path).st_mode):
        raise ManifestError("Manifest is not a regular file")
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ManifestError("Manifest is not a regular file")
        return parse_manifest(stream.read(MAX_BYTES + 1))


def main(argv=None):
    parser = argparse.ArgumentParser(description="Jetson Home Hub read-only core")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("preflight", help="Observe local host without changes")
    for name in ("validate", "plan"):
        sub = commands.add_parser(name)
        sub.add_argument("manifests", nargs="+", metavar="MANIFEST")
    args = parser.parse_args(argv)
    try:
        if args.command == "preflight":
            result = probe()
        elif args.command in ("validate", "plan"):
            if len(args.manifests) > MAX_MODULES:
                raise PlanError("Too many manifests")
            manifests = [read_manifest(path) for path in args.manifests]
            if args.command == "validate":
                result = {"mode": "validation_only", "valid": True,
                          "count": len(manifests), "execution_authorized": False}
            else:
                result = plan_modules(manifests, probe())
        else:
            parser.print_help()
            return 2
    except (OSError, ManifestError, PlanError):
        # Avoid paths, input values and host identifiers in diagnostics.
        print("Core request rejected; no modules executed.", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
