# HealthTech HL7 v2 to FHIR R4 Cloud Connector

A vendor-grade clinical integration bridge that normalizes multi-hospital legacy **HL7 v2.5** dialects (`ADT^A01` & `ORU^R01`) into compliant **HL7 FHIR R4 JSON** resources (`Patient` & `Observation`) and delivers them to a cloud REST API (`HTTP 201 Created`).

## Core Capabilities
1. **Multi-Hospital HL7 v2 Dialect Normalization**: Handles formatting discrepancies across different hospital EHRs (e.g., Epic `M` vs. Cerner `MALE`, `YYYYMMDD` to ISO `YYYY-MM-DD`) inside Mirth Connect JavaScript transformers.
2. **Dynamic FHIR R4 REST Routing**: Routes normalized `Patient` and `Observation` JSON payloads via Mirth `HTTP Sender` (`application/fhir+json`) to `/fhir/Patient` and `/fhir/Observation`.
3. **Client UAT Connectivity & Smoke-Test CLI**: `scripts/uat_connectivity_check.py` verifies MLLP/REST port readiness, transmits end-to-end test payloads, and confirms `HTTP 201 Created` cloud persistence.
4. **Client-Facing Implementation Spec**: `docs/Interface_Mapping_Spec.md` provides complete field-level mapping tables and normalization rules for hospital IT onboarding.

## Repository Structure
- `docker-compose.yml` — Mirth Connect engine (`8447` admin, `6691` MLLP intake).
- `scripts/mock_fhir_server.py` — Lightweight FHIR R4 cloud REST server (`8090`).
- `scripts/uat_connectivity_check.py` — Automated UAT smoke-test CLI.
- `mirth-channels/HL7_to_FHIR_Cloud_Bridge.xml` — Exported Mirth Connect channel configuration.
- `docs/Interface_Mapping_Spec.md` — External hospital integration specification.
- `sample-payloads/` — Synthetic `ADT^A01` and `ORU^R01` test messages.

## Quick Start
```bash
docker-compose up -d
python scripts/mock_fhir_server.py
python scripts/uat_connectivity_check.py
```
