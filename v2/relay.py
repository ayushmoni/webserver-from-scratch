import hmac
import queue
import socket
import threading
from pathlib import Path

SECRET = (Path(__file__).parent / "secret.txt").read_bytes().strip()
free_lines = queue.Queue()    # calls from the ZBook, ready to use

def open_door(port):
    door = socket.socket()
    door.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    door.bind(("0.0.0.0", port))
    door.listen()
    return door

def check_agent(agent, addr):
    agent.settimeout(5)
    try:
        password = agent.recv(1024).strip()
    except OSError:
        password = b""
    if hmac.compare_digest(password, SECRET):
        free_lines.put(agent)
    else:
        print("REJECTED", addr[0], "- wrong password")
        agent.close()

def wait_for_agents():
    door = open_door(9000)
    while True:
        agent, addr = door.accept()
        threading.Thread(target=check_agent, args=(agent, addr), daemon=True).start()

def serve(visitor, addr):
    with visitor:
        try:
            visitor.settimeout(2)
            request = visitor.recv(4096)
            data = b""
            while request and not data:       # skip lines that went dead
                agent = free_lines.get(timeout=10)
                try:
                    agent.sendall(request)
                    data = agent.recv(4096)
                except OSError:
                    agent.close()
            if not data:
                return
            print("Visitor from", addr[0])
            with agent:
                while data:
                    visitor.sendall(data)
                    data = agent.recv(4096)
        except queue.Empty:
            print("No free line to the ZBook")
            visitor.sendall(b"HTTP/1.1 502 Bad Gateway\r\nConnection: close\r\n\r\nThe ZBook is offline")
        except OSError as e:
            print("Skipped", addr[0], "-", e)

threading.Thread(target=wait_for_agents, daemon=True).start()
visitors = open_door(8080)
print("Relay is running")

while True:
    visitor, addr = visitors.accept()
    threading.Thread(target=serve, args=(visitor, addr), daemon=True).start()
