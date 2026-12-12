# HL7 v2.5 to HL7 FHIR R4 Interface Mapping Specification

## 1. Overview & Transport Protocol
- **Inbound Transport**: MLLP over TCP/IP (Port `6691`), HL7 v2.5 (`ADT^A01`, `ORU^R01`).
- **Outbound Transport**: HTTPS/HTTP RESTful POST (`Content-Type: application/fhir+json`).
- **Supported FHIR R4 Endpoints**: `POST /fhir/Patient`, `POST /fhir/Observation`.

## 2. ADT^A01 -> FHIR R4 `Patient` Mapping Table

| HL7 v2 Segment / Field | Description | FHIR R4 JSON Path | Transformation / Normalization Rule |
| :--- | :--- | :--- | :--- |
| `MSH-4.1` | Sending Facility | `meta.source` | Defaults to `UNKNOWN_HOSPITAL` if empty |
| `PID-3.1` | Patient MRN | `identifier[0].value` | Scoped to facility OID (`urn:oid:<facility>.mrn`) |
| `PID-5.1` | Family Name | `name[0].family` | Trimmed string |
| `PID-5.2` | Given Name | `name[0].given[0]` | Trimmed string |
| `PID-7.1` | Date of Birth | `birthDate` | Formatted from `YYYYMMDD` to ISO `YYYY-MM-DD` |
| `PID-8.1` | Administrative Sex | `gender` | Normalized across dialects (`M`/`MALE` -> `male`, `F`/`FEMALE` -> `female`) |
| `PID-13.1` | Home Phone | `telecom[0].value` | Mapped when present (`system: "phone"`) |

## 3. ORU^R01 -> FHIR R4 `Observation` Mapping Table

| HL7 v2 Segment / Field | Description | FHIR R4 JSON Path | Transformation / Normalization Rule |
| :--- | :--- | :--- | :--- |
| `OBX-3.1` / `3.2` | LOINC Code & Name | `code.coding[0].code` / `display` | System fixed to `http://loinc.org` |
| `OBX-5.1` | Observation Value | `valueQuantity.value` | Parsed as numeric float |
| `OBX-6.1` | Units of Measure | `valueQuantity.unit` / `code` | System fixed to `http://unitsofmeasure.org` |
| `OBX-8.1` | Abnormal Flag | `interpretation[0].coding[0].code` | Preserves `H`, `L`, `HH`, `LL`, `AA` |
| `OBX-11.1` | Result Status | `status` | `F` -> `final`; otherwise `preliminary` |
| `PID-3.1` | Patient Reference | `subject.reference` | Formatted as `Patient/<MRN>` |
