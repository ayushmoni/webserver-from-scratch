import socket
import sys
import time
from pathlib import Path

RELAY = sys.argv[1]
SECRET = (Path(__file__).parent / "secret.txt").read_bytes().strip()

while True:
    try:
        tunnel = socket.create_connection((RELAY, 9000), timeout=5)
        tunnel.sendall(SECRET + b"\n")
        print("Connected to the relay")

        tunnel.settimeout(1)
        while True:
            try:
                request = tunnel.recv(4096)
                break
            except TimeoutError:
                continue                  # no visitor yet, keep waiting

        if request:
            print("Visitor! Asking server.py")
            local = socket.create_connection(("127.0.0.1", 8000), timeout=5)
            local.sendall(request)
            while True:
                data = local.recv(4096)
                if not data:
                    break
                tunnel.sendall(data)
            local.close()
        else:
            print("The relay hung up. Is the password right?")
            time.sleep(2)
        tunnel.close()

    except OSError as e:
        print("Problem:", e, "- trying again in 2 seconds")
        time.sleep(2)
