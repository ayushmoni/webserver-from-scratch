import socket
from pathlib import Path

PAGES = Path(__file__).parent / "pages"

routes = {
    "/": "index.html",
}

server = socket.socket()
server.bind(("127.0.0.1", 8000))
server.listen()
server.settimeout(1)
print("Listening on port 8000")

while True:
    try:
        conn, addr = server.accept()
    except TimeoutError:
        continue

    with conn:
        try:
            conn.settimeout(2)
            request = conn.recv(4096).decode(errors="replace")
            parts = request.split()
            if len(parts) < 2:
                continue
            path = parts[1].split("?")[0]

            # Cloudflare puts the real visitor address in this header
            visitor = addr[0]
            for line in request.split("\r\n"):
                name, _, value = line.partition(":")
                if name.lower() == "cf-connecting-ip":
                    visitor = value.strip()

            if path in routes:
                status, filename = "200 OK", routes[path]
            else:
                status, filename = "404 Not Found", "404.html"

            body = (PAGES / filename).read_bytes()
            headers = (
                f"HTTP/1.1 {status}\r\n"
                "Content-Type: text/html; charset=utf-8\r\n"
                f"Content-Length: {len(body)}\r\n"
                "Connection: close\r\n"
                "\r\n"
            )
            conn.sendall(headers.encode() + body)
            print(visitor, path, status)
        except OSError as e:
            print("Skipped:", e)
