# CORE-02 — module manifest v1
The JSON schema in `specs/module-manifest-v1.schema.json` describes the initial
declarative contract. The Python 3.6+ standard-library validator
`module_manifest.parse_manifest(bytes)` is authoritative: strict UTF-8, at most
16 KiB, no duplicate keys, no unknown fields, strict integer types and no
self-dependency. No installation, shell commands, network access or imports of
module code occur. All fields are required.

```json
{
  "schema_version": 1,
  "id": "energy-fixture",
  "version": "0.1.0",
  "runtime": "native",
  "architectures": ["aarch64", "x86_64"],
  "memory_mib": 32,
  "dependencies": [],
  "capabilities": ["fixture-read"]
}
```

Runtime and architecture are declarations, not verified compatibility.
Memory is a declared upper budget (1–4096 MiB), not a measured or guaranteed
allocation. Supervisors must account for OS overhead and total budgets before
admission. Only local-read and fixture-read capabilities are recognized; neither
grants access by itself. Unknown capabilities, including physical control,
network and cloud actions, are rejected. Future schema versions must explicitly
extend this allowlist and preserve policy approval boundaries.

Dependency graphs, version compatibility, signed provenance and actual
admission are subsequent backlog work. No claim of Nano hardware validation
is made; fixtures/tests are simulation or host-independent validation.
Run `python3 -B -m unittest discover -s tests -v` offline.
