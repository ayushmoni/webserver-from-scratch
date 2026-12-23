# v1: My own web server, hosted from home

A web server written from scratch in Python with sockets, running on a second-hand laptop. It is reachable first on the laptop, then on my home network, then from the internet, and finally through my own subdomain.

No Flask, no nginx, no hosting company.

> The public demo is offline now. IP addresses that identify my home are covered in the screenshots.

## 1. What I used

| Part | Details |
|---|---|
| Server | HP ZBook Firefly 14 G7, i5-10210U, 16 GB RAM, Windows 11 Pro |
| Language | Python 3.13, standard library only |
| Network | Home fibre connection with a public IPv4 address |
| Domain | `ayushmoni.in`, using the subdomain `lab` |
| Test devices | The ZBook, a phone, a MacBook Air |

## 2. How a visit works

```
visitor
   |  1. DNS: which IP is lab.ayushmoni.in?
   v
my public IP
   |  2. the request arrives at my router on port 8000
   v
router (port forward)
   |  3. passes it to 192.168.1.52:8000
   v
server.py on the ZBook
      4. picks a page and sends it back
```

## 3. Project files

```
v1/
  README.md          this document
  server.py          the web server
  pages/
    index.html       home page
    404.html         shown when a page does not exist
  screenshots/       proof for every step
```

## 4. How server.py works

1. **Listen.** `bind(("0.0.0.0", 8000))` claims port 8000 on every network connection the laptop has, and `listen()` starts taking visitors.
2. **Accept.** `accept()` returns a connection to one visitor and their IP address.
3. **Read.** The browser sends plain text, starting with a line like `GET /banana HTTP/1.1`. The second word is the path.
4. **Choose.** If the path is in `routes`, the server uses that file with status `200 OK`. If not, it uses `404.html` with status `404 Not Found`.
5. **Reply.** It sends the status line, the headers, a blank line, and then the page.

**Why there is a fixed list of routes:** opening whatever file the URL names would let someone request `/../server.py` and read files outside `pages`. This attack is called path traversal. With a fixed list, they get a 404.

## 5. Addresses used

| Address | Meaning |
|---|---|
| `127.0.0.1` | This same computer |
| `192.168.1.52` | The ZBook inside my home network |
| `0.0.0.0` | Used by the server: listen on all connections |
| Public IP | My home as seen from the internet |

## 6. Steps and proof

### Step 1: Start the server

```powershell
py server.py
```

![Terminal showing the server running](screenshots/01-terminal-server-running.png)

### Step 2: Open it on the same laptop

![Home page on the ZBook](screenshots/02-zbook-localhost.png)

### Step 3: Look at the raw response

```powershell
curl.exe -i http://127.0.0.1:8000/banana
```

`/banana` does not exist, so this shows the `404 Not Found` status and the headers that a browser normally hides.

![Terminal showing the raw 404 response](screenshots/03-terminal-curl.png)

### Step 4: Find the laptop's local address

```powershell
ipconfig
```

![ipconfig output](screenshots/04-terminal-ipconfig.png)

### Step 5: Open it from other devices on the same Wi-Fi

Address used: `http://192.168.1.52:8000`

<img src="screenshots/05-phone-wifi.png" alt="Home page on a phone" width="300">

![Home page on a MacBook](screenshots/06-macbook-wifi.png)

Safari hides the port in its address bar until you click it.

### Step 6: Test a page that does not exist

I opened `/unknown` on the phone. It is not in `routes`, so the server sent `404.html`.

<img src="screenshots/07-404-page.png" alt="Custom 404 page on a phone" width="300">

### Step 7: Check the log

Each line shows the visitor's IP, the path and the status, so different devices show up with different addresses.

![Terminal log with several devices](screenshots/08-terminal-log-wifi.png)

| In the log | What it is |
|---|---|
| `127.0.0.1` | The ZBook visiting itself |
| `192.168.1.57` | The phone |
| `192.168.1.51` | The MacBook |
| `/favicon.ico` | Browsers ask for a tab icon on their own. There isn't one yet, so it gets a 404 |
| `Skipped: timed out` | A connection opened but sent no request, so the server gave up after 2 seconds |

### Step 8: Forward the port on the router

The router drops connections that strangers start. This rule sends port 8000 to the ZBook.

| Field | Value |
|---|---|
| Protocol | TCP |
| External port | 8000 |
| Internal address | 192.168.1.52 |
| Internal port | 8000 |

![Router port forwarding rule](screenshots/09-router-port-forward.png)

### Step 9: Open it from the internet

Tested with the phone on mobile data, so the request came from outside my home.

<img src="screenshots/10-phone-public-ip.png" alt="Home page over mobile data" width="300"> <img src="screenshots/10b-phone-public-404.png" alt="404 page over mobile data" width="300">

![Terminal log of the outside visit](screenshots/11-terminal-log-public.png)

`192.168.1.51` is the MacBook at home. The `223.184...` address is the phone on 5G, now showing the mobile carrier's public address instead of its home one.

### Step 10: Connect the subdomain

I added an `A` record named `lab` that points to my public IP. The existing records for my website and email were not changed.

![DNS record](screenshots/12-dns-record.png)

An A record can only hold an IP address, not a port, which is why the address still needs `:8000`.

```powershell
nslookup lab.ayushmoni.in
```

![Terminal showing the name resolving](screenshots/13-terminal-nslookup.png)

<img src="screenshots/14-phone-subdomain.png" alt="Home page through the subdomain" width="300"> <img src="screenshots/14b-phone-subdomain-404.png" alt="404 page through the subdomain" width="300">

### Step 11: Strangers found it

Within minutes of opening the port, two addresses I don't know connected. I had not shared the link with anyone.

![Terminal log showing two unknown visitors](screenshots/15-terminal-strangers.png)

They were probably automated scanners, which constantly check public IP addresses for open ports. The unreadable text is most likely an attempt to speak HTTPS or another protocol that this server does not understand. It treated the text as an unknown path and replied with a 404.

## 7. Test results

| Device | Network | Address | Result |
|---|---|---|---|
| ZBook | Same machine | `127.0.0.1:8000` | Works |
| Phone | Home Wi-Fi | `192.168.1.52:8000` | Works |
| MacBook | Home Wi-Fi | `192.168.1.52:8000` | Works |
| Phone | Mobile data | Public IP, port 8000 | Works |
| Phone | Mobile data | `lab.ayushmoni.in:8000` | Works |

## 8. Problems I ran into

| Problem | Cause | Fix |
|---|---|---|
| `py` is not recognized | Python was not installed | Installed it, then opened a new terminal so it reloaded PATH |
| The phone said "took too long to respond" | I left out `:8000`, so the browser tried port 80 | Added the port to the address |
| My public IP was different the next day | My ISP gave my router a new IP overnight | Looked up the current IP on the router's status page |

**How I read errors now:**

- **404:** the server answered, but that page does not exist
- **Connection refused:** the computer answered, but nothing is running on that port
- **Timed out:** no answer at all, often a firewall or a wrong address

## 9. Limits of v1

- **No HTTPS**, so traffic can be read on the way.
- **One visitor at a time**, so a slow visitor makes others wait.
- **It exposes my home IP address.**
- **It depends on my home router.** If I take the laptop elsewhere, it stops working.
- **My home IP changes.** It was different the morning after my first test, so a DNS record pointing to it would have stopped working.

The last three are why v2 uses a tunnel.

## 10. What I learned

- **A web server is just a program that waits, reads text and sends text back.** When I stopped it with Ctrl+C, the site was gone.
- **The type of error tells me where to look.** A 404 means my server answered. A timeout means the request never got a reply. When my phone timed out, the cause was only a missing `:8000`.
- **A private address only works inside my home.** `192.168.1.52` means nothing on someone else's network, so the router had to forward a port before anyone outside could reach the laptop.
- **DNS only turns a name into an IP address.** My server does not know about `lab.ayushmoni.in`. The phone looked up the name, got my IP, and connected to that.
- **Home IP addresses change.** Mine changed overnight, so a domain pointing at a home connection needs a way to keep up.
- **Being unknown is not security.** Two strangers connected within minutes, without me sharing the address. They got a 404 because the server only sends pages from a fixed list.
