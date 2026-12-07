# intended as companion code to gameplay_server.py -zay

import json
import socket
import threading

class GameplayClient:
    def __init__(self, host="127.0.0.1", port=5000):
        self.host = host
        self.port = port
        self.sock = None
        self.rfile = None
        self.wfile = None
        self.lock = threading.Lock()

    def connect(self):
        self.sock = socket.create_connection((self.host, self.port), timeout=5)
        self.rfile = self.sock.makefile("r", encoding="utf-8")
        self.wfile = self.sock.makefile("w", encoding="utf-8")

    def send_action(self, payload):
        """Send one JSON dict and wait for one JSON dict back."""
        with self.lock:
            if not self.sock:
                return {"ok": False, "error": "Not connected."}
            try:
                self.wfile.write(json.dumps(payload) + "\n")
                self.wfile.flush()
                line = self.rfile.readline()
                if not line:
                    return {"ok": False, "error": "Server disconnected."}
                return json.loads(line)
            except (OSError, json.JSONDecodeError) as e:
                return {"ok": False, "error": str(e)}

    def close(self):
        with self.lock:
            for handle in (self.rfile, self.wfile, self.sock):
                if handle:
                    try:
                        handle.close()
                    except OSError:
                        pass
            self.sock = self.rfile = self.wfile = None

# code to test client code by running directly
if __name__ == "__main__":
    client = GameplayClient()
    client.connect()

    print(client.send_action({"action": "JOIN"}))
    print(client.send_action({"action": "STATE"}))
    
    client.close()