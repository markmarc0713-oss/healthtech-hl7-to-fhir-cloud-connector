from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from datetime import datetime

RECEIVED_RESOURCES = []

class FHIRCloudHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "UP", "service": "Mock_FHIR_R4_Cloud_API"}).encode())
        elif self.path == "/fhir/summary":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"total_received": len(RECEIVED_RESOURCES), "resources": RECEIVED_RESOURCES}, indent=2).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path in ["/fhir/Patient", "/fhir/Observation"]:
            content_length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(content_length).decode("utf-8")
            try:
                payload = json.loads(raw_body)
                resource_type = payload.get("resourceType")
                expected_type = self.path.split("/")[-1]

                if resource_type != expected_type:
                    self.send_response(400)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    err = {"resourceType": "OperationOutcome", "issue": [{"severity": "error", "diagnostics": f"Expected {expected_type}, got {resource_type}"}]}
                    self.wfile.write(json.dumps(err).encode())
                    return

                record = {
                    "id": f"fhir-{len(RECEIVED_RESOURCES) + 1:04d}",
                    "receivedAt": datetime.utcnow().isoformat() + "Z",
                    "endpoint": self.path,
                    "resource": payload
                }
                RECEIVED_RESOURCES.append(record)
                print(f"\n[201 CREATED] {self.path} -> Assigned Cloud ID: {record['id']}")
                print(json.dumps(payload, indent=2))

                self.send_response(201)
                self.send_header("Content-Type", "application/fhir+json")
                self.end_headers()
                self.wfile.write(json.dumps(record).encode())
            except Exception as e:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(str(e).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return

if __name__ == "__main__":
    server = HTTPServer(("0.0.0.0", 8090), FHIRCloudHandler)
    print("Mock FHIR R4 Cloud API listening on http://0.0.0 (Endpoints: POST /fhir/Patient, POST /fhir/Observation)")
    server.serve_forever()
