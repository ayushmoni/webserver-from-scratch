"""One visitor connects and says nothing. Then 20 normal visitors arrive together."""
import socket
import sys
import threading
import time

RELAY = sys.argv[1]
VISITORS = 20
times = []

def visit():
    start = time.time()
    try:
        with socket.create_connection((RELAY, 8080), timeout=30) as conn:
            conn.sendall(b"GET / HTTP/1.1\r\nHost: test\r\n\r\n")
            reply = conn.recv(4096)
        if b"200 OK" in reply:
            times.append(time.time() - start)
    except OSError as e:
        print("Failed:", e)

silent = socket.create_connection((RELAY, 8080))   # says nothing
time.sleep(0.2)

threads = [threading.Thread(target=visit) for _ in range(VISITORS)]
for t in threads:
    t.start()
for t in threads:
    t.join()
silent.close()

print("Pages received:", len(times), "of", VISITORS)
if times:
    print("Fastest:", round(min(times), 2), "seconds")
    print("Slowest:", round(max(times), 2), "seconds")
