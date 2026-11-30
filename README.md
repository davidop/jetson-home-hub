# Jetson Home Hub

Edge AI, Smart Energy & Network Security for NVIDIA Jetson Nano 4 GB (original).

**Status: design phase. No hardware validation yet.**

## Goals
- Local-first Enphase telemetry and EV charging monitoring.
- AdGuard Home DNS filtering with staged rollout and recovery.
- Lightweight mission control, optional Azure and agent integrations.
- Support original ARM64 Jetson Nano within verified JetPack 4 constraints.

## Roadmap
- P0: hardware diagnostics, threat model, DNS pilot, read-only Enphase collector, EV metering adapter, dashboard.
- P1: energy recommendations, family dashboard.
- P2: voice agent, MCP gateway, on-demand vision lab.

## Safety and privacy
JetPack 4 is legacy: isolate the device, do not expose inbound internet ports, do not store confidential client data. Never switch EV charging through a conventional smart plug. Require qualified electrical installation and supported charger controls. Keep DNS recovery independent of the Jetson. Never commit household identifiers, tokens, credentials or telemetry.

## Validation
All compatibility and resource budgets must be tested on the original 4 GB board. No production deployment is claimed.


## Visual prototypes / Prototipos visuales

Conceptual designs, not screenshots of working software. / Diseños conceptuales, no capturas de software operativo.

![Mission Control prototype](docs/screenshots/mission-control.svg)

![Agentic Workflow prototype](docs/screenshots/agentic-workflow.svg)

[Explore all 12 visual prototypes / Ver galería completa](docs/screenshots/README.md)
