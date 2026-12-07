# CORE-03 — read-only supervisor and CLI (initial slice)
```sh
python3 -B hub_cli.py preflight
python3 -B hub_cli.py validate example.json
python3 -B hub_cli.py plan example.json
```
Use a manifest from the CORE-02 documentation. The CLI does not execute module
code, install packages, start containers, change services or invoke physical
devices. Planning validates architecture, declared memory, unique IDs, missing
dependencies, cycles and container detection. It returns deterministic order
and always marks execution unauthorized. Invalid, unknown or insufficient
inputs refuse planning. The conservative planning ceiling is 2048 MiB with
1024 MiB reserved for the OS, limited further by observed total memory. This
is an initial policy cap, not a hardware benchmark or available-memory claim.
Actual runtime admission, liveness and bounded recovery require later policy
and OPS work; a plan must never be treated as approval to launch.
Tests use synthetic host data; actual Nano deployment remains unverified.
