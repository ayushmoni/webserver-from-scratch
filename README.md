# Web server from scratch

I built a web server using only Python sockets, ran it on my own laptop, and put it on the internet at my own subdomain. The goal is to understand how hosting works by building each part myself.

**[Read v1](v1/README.md)** | **[Read v2](v2/README.md)** | **[Read v3](v3/README.md)**

<a href="v1/README.md"><img src="v1/screenshots/14-phone-subdomain.png" alt="My page opened on a phone over 5G" width="300"></a>

*A phone on 5G opening a page served by the laptop in my home.*

## Versions

| Version | How visitors reach the server | Status |
|---|---|---|
| [v1: hosted from home](v1/README.md) | Port forwarding on my home router, plus a DNS record | Done |
| [v2: my own tunnel](v2/README.md) | A tunnel I wrote myself, with a second laptop as the relay | Done |
| [v3: commercial tunnel](v3/README.md) | Cloudflare Tunnel, compared with mine | Done |

Each version has its own code, explanation and screenshots.

## Run v1

Needs Python 3.10 or newer. Nothing else to install.

```
cd v1
python server.py
```

Then open `http://127.0.0.1:8000`.

The steps for v2 and v3 are in their own guides.

This is a learning project. It has no HTTPS, so don't use it for a real site.
