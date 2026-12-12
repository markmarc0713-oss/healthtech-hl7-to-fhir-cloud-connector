import socket
import urllib.request
import json
from datetime import datetime

MLLP_START = b'\x0b'
MLLP_END = b'\x1c\x0d'

HOSPITAL_A_ADT = (
    "MSH|^~\\&|EPIC|METRO_HEALTH_NY|REDOX_CLOUD|HEALTH_PLATFORM|20261211201500||ADT^A01|MSG_FHIR_001|P|2.5\r"
    "EVN|A01|20261211201500\r"
    "PID|1||SYNTH_MRN_8001^^^METRO^MR||TEST^DONALD||19800512|M|||123 MAIN ST^^NEW YORK^NY^10001||(555)234-5678\r"
    "PV1|1|I|ED^101^01\r"
)

HOSPITAL_B_ORU = (
    "MSH|^~\\&|CERNER|HUDSON_GENERAL_HOSP|REDOX_CLOUD|HEALTH_PLATFORM|20261211201600||ORU^R01|MSG_FHIR_002|P|2.5\r"
    "PID|1||SYNTH_MRN_8001^^^HUDSON^MR||TEST^DONALD||19800512|MALE\r"
    "OBR|1|ORD_9001||4548-4^Hemoglobin A1c^LN|||20261211201600\r"
    "OBX|1|NM|4548-4^Hemoglobin A1c^LN||7.8|%|4.0-5.6|H|||F\r"
)

def check_tcp_port(host, port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(3)
        return s.connect_ex((host, port)) == 0

def send_mllp_message(host, port, hl7_msg):
    payload = MLLP_START + hl7_msg.encode("utf-8") + MLLP_END
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(5)
        s.connect((host, port))
        s.sendall(payload)
        ack = s.recv(4096).decode("utf-8", errors="ignore")
    return ack.strip("\x0b\x1c\r\n")

def run_uat():
    print("=" * 72)
    print(f"HEALTHTECH HL7-TO-FHIR UAT CONNECTIVITY & SMOKE TEST ({datetime.now().strftime('%Y-%m-%d %H:%M:%S')})")
    print("=" * 72)

    mllp_ok = check_tcp_port("127.0.0.1", 6691)
    api_ok = check_tcp_port("127.0.0.1", 8090)
    print(f"[1/4] Mirth MLLP Listener (Port 6691) : {'PASS (OPEN)' if mllp_ok else 'FAIL'}")
    print(f"[2/4] Cloud FHIR R4 API   (Port 8090) : {'PASS (OPEN)' if api_ok else 'FAIL'}")

    if not (mllp_ok and api_ok):
        print("Aborting UAT: Ensure both Mirth channel and mock_fhir_server.py are running.")
        return

    print("\n[3/4] Sending Hospital A Dialect (ADT^A01 -> FHIR R4 Patient)...")
    ack_a = send_mllp_message("127.0.0.1", 6691, HOSPITAL_A_ADT)
    print(f"      MLLP Response: {ack_a.splitlines()[-1] if ack_a else 'SENT'}")

    print("[4/4] Sending Hospital B Dialect (ORU^R01 -> FHIR R4 Observation)...")
    ack_b = send_mllp_message("127.0.0.1", 6691, HOSPITAL_B_ORU)
    print(f"      MLLP Response: {ack_b.splitlines()[-1] if ack_b else 'SENT'}")

    with urllib.request.urlopen("http://127.0.0.1:8090/fhir/summary") as resp:
        summary = json.loads(resp.read().decode("utf-8"))
        print("\n" + "=" * 72)
        print(f"CLOUD FHIR SERVER VERIFICATION: {summary['total_received']} FHIR R4 RESOURCES CREATED (HTTP 201)")
        for item in summary["resources"]:
            print(f"  - Cloud ID: {item['id']} | Endpoint: {item['endpoint']} | Source: {item['resource']['meta']['source']}")
        print("=" * 72)

if __name__ == "__main__":
    run_uat()
