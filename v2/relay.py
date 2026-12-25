import hmac
import socket
from pathlib import Path

SECRET = (Path(__file__).parent / "secret.txt").read_bytes().strip()

def open_door(port):
    door = socket.socket()
    door.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    door.bind(("0.0.0.0", port))
    door.listen()
    return door

agents = open_door(9000)      # the ZBook calls here
visitors = open_door(8080)    # browsers come here

while True:
    print("Waiting for the ZBook...")
    agent, addr = agents.accept()

    agent.settimeout(5)
    try:
        password = agent.recv(1024).strip()
    except OSError:
        password = b""
    if not hmac.compare_digest(password, SECRET):
        print("REJECTED", addr[0], "- wrong password")
        agent.close()
        continue
    print("ZBook connected from", addr[0])

    request = b""
    while not request:                    # skip visitors who say nothing
        visitor, addr = visitors.accept()
        visitor.settimeout(2)
        try:
            request = visitor.recv(4096)
        except OSError:
            pass
        if not request:
            visitor.close()

    print("Visitor from", addr[0])
    try:
        agent.sendall(request)
        while True:
            data = agent.recv(4096)
            if not data:
                break
            visitor.sendall(data)
    except OSError as e:
        print("Connection lost:", e)

    visitor.close()
    agent.close()
