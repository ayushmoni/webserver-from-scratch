# v3: A commercial tunnel

In v2, I wrote my own tunnel. In v3, I replaced my relay and agent with Cloudflare Tunnel, kept my own web server, and compared the two.

## 1. How it works

```
phone on 5G
   |  1. opens https://something.trycloudflare.com
   v
Cloudflare
   |  2. sends the request down a connection that is already open
   v
cloudflared on the ZBook
   |  3. asks the local server
   v
server.py on the ZBook (127.0.0.1:8000)
      4. the page travels back the same way
```

This is the same shape as v2. `cloudflared` does the job of my `agent.py`, and Cloudflare does the job of my `relay.py`. The ZBook still calls out, so there is no port forward.

## 2. Run it

You need Python 3.10 or newer and [cloudflared](https://developers.cloudflare.com/tunnel/downloads/). A quick tunnel needs no account and no domain.

```
winget install Cloudflare.cloudflared
```

Start the server, then the tunnel in a second terminal:

```
py server.py
cloudflared tunnel --url http://127.0.0.1:8000
```

`cloudflared` prints a public address. It works until you stop the program, and the next run gets a different one.

## 3. Steps and proof

### Step 1: Open the tunnel

![cloudflared printing the public address](screenshots/01-cloudflared-address.png)

### Step 2: Visit from outside

The phone was on 5G, not on my home Wi-Fi. The address uses HTTPS, although `server.py` has no HTTPS code. Cloudflare handles that part.

<img src="screenshots/02-phone-5g.png" alt="Home page over 5G" width="300"> <img src="screenshots/03-phone-5g-404.png" alt="404 page over 5G" width="300">

### Step 3: Find the real visitor

Behind a tunnel, the server only sees the program that connects to it. Every visitor looked like `127.0.0.1`, the same problem I had in v2:

![Log showing only 127.0.0.1](screenshots/04-server-log-localhost.png)

Cloudflare adds the visitor's address to each request in a header called `Cf-Connecting-Ip`. I changed `server.py` to read it, and the log now shows the phone's own IPv6 address:

![Log showing the real visitor](screenshots/05-server-log-real-visitor.png)

This header can be trusted here because only programs on the ZBook can reach `server.py`. If visitors could connect directly, as in v1, they could write any address they liked into it.

## 4. All three versions compared

| | v1: port forward | v2: my tunnel | v3: Cloudflare |
|---|---|---|---|
| Reachable from the internet | Yes | No, the relay was on my home network | Yes |
| Port opened on my router | Yes | No | No |
| Home IP address hidden from visitors | No | Yes | Yes |
| HTTPS | No | No | Yes |
| Still works if the server's address changes | No | Yes | Yes |
| Server sees the real visitor | Yes | No | Yes, from a header |
| Fixed address | My subdomain, until my home IP changed | The relay's local address | No, a new one each run |
| Written by me | The server | The server and the tunnel | The server |
| Who can read the traffic | Anyone on the path | Anyone on the path | Cloudflare |

**Where Cloudflare is better:** it is public, encrypted and needs one command.

**Where my tunnel is better:** I control every part of it and nobody else handles the traffic. With Cloudflare, the encryption ends at their servers, so I have to trust them.

## 5. Problems I ran into

| Problem | Cause | Fix |
|---|---|---|
| My first phone test proved nothing | The phone was still on Wi-Fi | Turned Wi-Fi off and tested again on 5G |
| The log still showed `127.0.0.1` after I changed the code | Python was running the old version | Restarted `server.py` |
| I could not use my own subdomain for free | Cloudflare needs to manage the domain's DNS, and mine is at GoDaddy, where it runs my website and email | Used the free random address and left my DNS alone |

## 6. Limits of v3

- **The address is random** and changes every time.
- **It depends on Cloudflare.** Quick tunnels are meant for testing and have no uptime guarantee.
- **`server.py` still handles one visitor at a time.** I added threads to the v2 relay, not to the server.

## 7. What I learned

- **Building it first made the real tool easy to understand.** When `cloudflared` said it had registered a connection, I knew what that meant, because my agent does the same thing.
- **HTTPS does not have to live in the server.** Something in front of it can handle the encryption.
- **A header is only as trustworthy as the path it came through.**
- **Easy tools have a price.** Here it is a random address and trusting another company with the traffic.
