# Product specification — approved decisions
Status: design; all 15 choices D approved. Local-first, original Nano 4 GB first, Xavier/Orin later.
1. Modular platform: energy, DNS, home, family, AI, vision and optional modules.
2. Adaptive hybrid native/container runtime; detect hardware, OS, dependencies and resources.
3. Secure OS profiles; legacy JetPack 4 isolation, compatibility matrix, verified updates and rollback.
4. Mission Control responsive PWA, CLI, YAML, visual automation, profiles and optional assistant.
5. Multi-agent: deterministic offline rules, local inference when compatible, external MAF/Claude/Codex-compatible runtimes, MCP/UTCP, BYOK, budget and approvals.
6. EMS: Enphase read-only first, EV metering, forecasts, tariffs, battery ROI and outage planning; supported controls only.
7. Home SOC: AdGuard, encrypted upstream, profiles, inventory, authorized diagnostics, independent DNS recovery.
8. Marketplace: SDK, manifests, signed provenance, dependency and resource checks, isolation and rollback.
9. Data: SQLite, SSD/NAS, retention, encryption, verified backups, optional selective cloud sync.
10. Hybrid cloud: optional Azure Bicep, IoT Hub, Storage, ACA, Entra, Foundry, external providers; no mandatory cloud cost.
11. Smart home: Home Assistant, MQTT, Zigbee/Matter/Thread via compatible gateways, digital twin, simulation.
12. AIOps: tegrastats, health checks, bounded recovery, resource priorities, optional OpenTelemetry.
13. Governance: independent policy engine, least privilege, approvals, audit, dry-run, kill switch.
14. Software factory: SDD, CI ARM64/AMD64, tests, SBOM, signatures, accessibility, bilingual docs, OTA rollback.
15. Autonomous engineering: periodic backlog execution, verified deliverables only, escalate blockers.
Acceptance: local core works offline; simulation clearly labeled; real Nano validation required before claiming hardware support; no secrets or household identifiers in public repo. No physical control without supported hardware and explicit approval.
