import socket
import sys
import threading
import time
from pathlib import Path

RELAY = sys.argv[1]
SECRET = (Path(__file__).parent / "secret.txt").read_bytes().strip()
LINES = 5                     # calls kept open to the relay

def keep_line_open(number):
    while True:
        try:
            with socket.create_connection((RELAY, 9000), timeout=5) as tunnel:
                tunnel.sendall(SECRET + b"\n")
                tunnel.settimeout(None)       # a visitor may take hours
                request = tunnel.recv(4096)

                if not request:
                    print("Line", number, "- relay hung up. Is the password right?")
                    time.sleep(2)
                    continue

                print("Line", number, "- visitor! Asking server.py")
                with socket.create_connection(("127.0.0.1", 8000), timeout=5) as local:
                    local.sendall(request)
                    while data := local.recv(4096):
                        tunnel.sendall(data)
        except OSError as e:
            print("Line", number, "- problem:", e)
            time.sleep(2)

for number in range(1, LINES + 1):
    threading.Thread(target=keep_line_open, args=(number,), daemon=True).start()
print("Keeping", LINES, "lines open to", RELAY)

while True:
    time.sleep(1)             # lets Ctrl+C work
