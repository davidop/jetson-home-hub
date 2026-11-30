# Architecture
```mermaid
flowchart TD
 UI[Mission Control PWA / CLI] --> API[Local API]
 API --> Policy[Independent policy engine]
 Policy --> Runtime[Module supervisor]
 Runtime --> DNS[DNS adapter]
 Runtime --> EMS[Energy and EV adapters]
 Runtime --> HA[Home Assistant / MQTT]
 Runtime --> DB[SQLite / optional SSD]
 Runtime --> AI[Optional external agent runtime]
 AI --> Policy
 Runtime --> Obs[Health / tegrastats]
 DB --> Backup[Optional encrypted backup]
 AI --> Cloud[Optional Azure / providers]
```
Native essential services or compatible ARM64 containers, chosen by preflight. Prefer lightweight Python standard library core initially; validate Python version before choosing dependencies. No inbound public ports. External runtimes for incompatible SDKs. Separate DNS fallback, no network changes by installer default. Read-only adapters and fixtures before real integrations. Policy denies unknown actions; agents cannot change policy. Resource budgets measured on hardware, not invented. Legacy kernel is a residual risk; unsupported components disabled. Cloud opt-in, outbound TLS, no secrets in logs. No EV switching with conventional plugs; physical protections independent.
