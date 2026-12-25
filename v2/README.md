# v2: My own tunnel

In v1, I opened a port on my router so visitors could reach my laptop. That exposed my home IP address, broke whenever an address changed, and only worked at home.

In v2, the server opens nothing to the network. It is hidden on my ZBook, and a small program there calls **out** to a second laptop, the relay. Visitors only ever talk to the relay.

This is the idea behind tools like ngrok and Cloudflare Tunnel, built with Python sockets only.

## 1. How it works

```
phone
   |  1. opens http://192.168.1.51:8080
   v
relay.py on the MacBook
   |  2. sends the request down a line that is already open
   v
agent.py on the ZBook
   |  3. asks the local server
   v
server.py on the ZBook (127.0.0.1:8000)
      4. the page travels back the same way
```

The important part is who calls whom. The ZBook starts the connection to the relay, so the ZBook needs no port forward and no public address.

## 2. Files

| File | Runs on | Job |
|---|---|---|
| `server.py` | ZBook | The web server from v1, now reachable only from the ZBook itself |
| `agent.py` | ZBook | Keeps 5 lines open to the relay and passes requests to `server.py` |
| `relay.py` | MacBook | Takes visitors on port 8080 and the ZBook's calls on port 9000 |
| `load_test.py` | Any device | Measures how visitors are served when many arrive together |
| `secret.txt` | Both | The shared password. Not in this repository |

## 3. Run it

You need two computers on the same network and Python 3.10 or newer.

Create `secret.txt` next to the code on both computers, with the same password in it. This makes a random one:

```
python3 -c "import secrets; print(secrets.token_hex(8))"
```

Then start the three programs:

```
python3 relay.py                 on the relay computer
py server.py                     on the hidden computer
py agent.py RELAY_IP_ADDRESS     on the hidden computer
```

Open `http://RELAY_IP_ADDRESS:8080` from any device on the network.

## 4. Building it, step by step

### Step 1: Hide the server

I changed one line in `server.py`, from `0.0.0.0` to `127.0.0.1`. The server now accepts connections only from the ZBook itself.

It still works on the ZBook:

![Page on the ZBook](screenshots/01-zbook-localhost.png)

The phone can no longer open it directly:

<img src="screenshots/02-phone-direct-fails.png" alt="Phone cannot reach the ZBook" width="300">

### Step 2: Make the first call

The agent called the relay and sent one line of text. No port was opened on the ZBook.

![The relay receives the message](screenshots/03-mac-relay-hello.png)

![The agent on the ZBook](screenshots/04-zbook-agent-call.png)

### Step 3: Send a real page through

The relay got a second door for visitors, and both programs learned to pass data along. The phone could not reach the ZBook before, but now it gets the page through the MacBook:

<img src="screenshots/05-phone-through-tunnel.png" alt="The page arriving through the tunnel" width="300">

![The relay sees the phone](screenshots/06-mac-relay-visitor.png)

![The agent connected to the relay](screenshots/07-zbook-agent-connected.png)

![The server's log](screenshots/08-zbook-server-log.png)

The relay saw the phone's address, but `server.py` saw `127.0.0.1`. Each program only sees whoever connected to it directly, and for the server that is the agent.

### Step 4: Keep it running

The first version stopped after one visit. I put the work in a loop and made the agent call again whenever a line closes.

To test it, I stopped the relay and started it again. The ZBook reconnected without any help:

![The relay before and after a restart](screenshots/09-mac-relay-reconnect.png)

![The agent retrying and reconnecting](screenshots/10-zbook-agent-reconnect.png)

![All visits in the server's log](screenshots/11-zbook-server-log-visits.png)

A missing page also travels through the tunnel. When the relay is stopped, the phone is refused:

<img src="screenshots/12-phone-tunnel-404.png" alt="404 through the tunnel" width="300"> <img src="screenshots/13-phone-relay-stopped.png" alt="Relay stopped" width="300">

### Step 5: Add a password

Until now, anyone who could reach port 9000 could pretend to be my ZBook. The agent now sends a password first, and the relay hangs up if it is wrong.

I tested it with a wrong password, then with the right one:

![The agent being refused, then accepted](screenshots/14-zbook-wrong-password.png)

![The relay rejecting, then accepting](screenshots/15-mac-relay-rejected.png)

The relay compares passwords with `hmac.compare_digest`. It takes the same time for any wrong password, so timing gives no hint about which letters are right.

### Step 6: Serve many visitors at once

The relay handled one visitor at a time. Someone who connected and said nothing held up everyone behind them.

`load_test.py` recreates this: one silent visitor connects, then 20 normal visitors arrive together.

| | One at a time | With threads |
|---|---|---|
| Pages received | 20 of 20 | 20 of 20 |
| Fastest visitor | 1.85 s | 0.05 s |
| Slowest visitor | 2.36 s | 0.79 s |

Before:

![Load test before threads](screenshots/16-load-test-before.png)

After (second run):

![Load test after threads](screenshots/17-load-test-after.png)

Each visitor now has their own thread, so a silent one only wastes their own time. Lowering the timeout would have made the wait shorter, but people would still have been waiting behind each other.

## 5. Test results

| Test | Result |
|---|---|
| Server opens on the ZBook | Works |
| Phone opens the ZBook directly | Fails, as intended |
| Phone opens the page through the relay | Works |
| Missing page through the relay | Shows the 404 page |
| Relay restarted | The ZBook reconnects by itself |
| Wrong password | Rejected |
| 20 visitors and one silent visitor | All 20 served, slowest 0.79 s |

## 6. Problems I ran into

| Problem | Cause | Fix |
|---|---|---|
| `127.0.0.0` in the bind line | A typo. That is the name of the whole range, not an address | Changed it to `127.0.0.1` |
| `agents` and `agent` mixed up | One is the socket that waits, the other is the connection that arrived | The waiting socket uses `bind`, `listen` and `accept`. The connection uses `recv` and `sendall` |
| `> relay.py` hung in the Mac terminal | In zsh it waits for typed input | Used `pbpaste > relay.py` |
| The ZBook's address changed during testing | My router hands out new addresses | Nothing to fix. The ZBook calls out, so its own address does not matter |

## 7. Limits of v2

- **No encryption.** The password and the pages can be read by someone watching the network.
- **Not on the internet yet.** The relay is on my home network. To be public, it would need to run on a computer with a public address.
- **The real visitor address is lost** before it reaches `server.py`.
- **Small requests only.** The relay reads up to 4096 bytes of a request, so uploads would not work.
- **No limit on visitors.** Every visitor gets a thread, so a flood of them could overload the relay.

v3 compares this with a commercial tunnel, which solves most of these.

## 8. What I learned

- **Calling out is easier than letting people in.** In v1 I had to change my router. In v2 the hidden server needs no changes to the network at all.
- **A tunnel is mostly copying.** The relay and the agent both read from one side and write to the other.
- **`127.0.0.1` and `0.0.0.0` decide who can connect.** One address in one line separates a private server from an open one.
- **Working once is not the same as working.** The first version served one visit and stopped. Most of the code came from handling restarts, silent visitors and wrong passwords.
- **Measure before fixing.** The server was never slow. The visitors were waiting in line, and the numbers showed it.
