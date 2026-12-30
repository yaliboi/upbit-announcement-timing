#!/usr/bin/env python3
"""Upbit announcement stream timing logger.

What it does: connects to Upbit's private WebSocket with YOUR API key, subscribes to the
"announcement" stream only, and writes one line to a log file for every notice that
arrives, with the exact time it arrived. It also measures how far this computer's clock
is from internet time servers, so the arrival times can be corrected later.

What it does NOT do: it places no orders, reads no balances or orders, and sends your key
nowhere except to Upbit (as a signed token, the secret itself never leaves this computer).
The log file contains no key, no IP address and no computer name.

Needs: Python 3.8+ and one package:  pip install websockets
Key:   a file named upbit_key.txt next to this script, access key on line 1, secret key
       on line 2 (or the environment variables UPBIT_ACCESS_KEY and UPBIT_SECRET_KEY).
Run:   python upbit_announce_logger.py
Stop:  Ctrl+C
"""
import argparse, asyncio, base64, hashlib, hmac, json, os, socket, struct, sys, time, uuid

try:
    import websockets
except ImportError:
    sys.exit("The 'websockets' package is missing. Install it with:  pip install websockets")

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "wss://api.upbit.com/websocket/v1/private"
TIME_SERVERS = ["time.google.com", "time.cloudflare.com", "time.windows.com"]
CLOCK_EVERY_S = 600          # measure the clock offset every 10 minutes
STATUS_EVERY_S = 3600        # print a "still running" line every hour


# ---------- precise wall clock (plain time.time() is coarse on older Windows Pythons) ----------
def _make_now_ns():
    if sys.platform == "win32":
        try:
            import ctypes
            fn = ctypes.windll.kernel32.GetSystemTimePreciseAsFileTime
            ft = ctypes.c_uint64()
            def now_ns():
                fn(ctypes.byref(ft))
                return (ft.value - 116444736000000000) * 100   # 100 ns ticks since 1601 -> ns since 1970
            now_ns()
            return now_ns
        except Exception:
            pass
    return time.time_ns
now_ns = _make_now_ns()


# ---------- log file ----------
class Log:
    def __init__(self, path):
        self.f = open(path, "a", encoding="utf-8")
    def write(self, ev, **kw):
        row = {"ev": ev, "wall_ms": round(now_ns() / 1e6, 3)}
        row.update(kw)
        self.f.write(json.dumps(row, ensure_ascii=False) + "\n")
        self.f.flush()

def say(msg):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), msg, flush=True)


# ---------- key and token ----------
def load_key():
    a, s = os.environ.get("UPBIT_ACCESS_KEY"), os.environ.get("UPBIT_SECRET_KEY")
    if a and s:
        return a.strip(), s.strip()
    path = os.path.join(HERE, "upbit_key.txt")
    try:
        lines = [l.strip() for l in open(path, encoding="utf-8-sig") if l.strip()]
    except OSError:
        sys.exit("Key file not found: %s\nCreate it with the access key on line 1 and the secret key on line 2." % path)
    if len(lines) < 2:
        sys.exit("upbit_key.txt must have two lines: access key, then secret key.")
    return lines[0], lines[1]

def _b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=")

def make_token(access, secret):
    """JWT signed with HS512, as Upbit's documentation recommends. A new nonce every time."""
    head = _b64(json.dumps({"alg": "HS512", "typ": "JWT"}, separators=(",", ":")).encode())
    body = _b64(json.dumps({"access_key": access, "nonce": str(uuid.uuid4())}, separators=(",", ":")).encode())
    sig = _b64(hmac.new(secret.encode(), head + b"." + body, hashlib.sha512).digest())
    return (head + b"." + body + b"." + sig).decode()


# ---------- clock offset against internet time servers (SNTP, UDP port 123) ----------
def sntp_offset(server, timeout=3.0):
    """Returns (offset_ms, round_trip_ms). offset = server time minus this computer's time."""
    NTP_DELTA = 2208988800
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    try:
        t1 = now_ns() / 1e9
        s.sendto(b"\x23" + 47 * b"\0", (server, 123))
        data, _ = s.recvfrom(64)
        t4 = now_ns() / 1e9
    finally:
        s.close()
    if len(data) < 48:
        raise ValueError("short reply")
    def ts(off):
        sec, frac = struct.unpack("!II", data[off:off + 8])
        return sec - NTP_DELTA + frac / 2**32
    t2, t3 = ts(32), ts(40)
    return round(((t2 - t1) + (t3 - t4)) / 2 * 1000, 3), round(((t4 - t1) - (t3 - t2)) * 1000, 3)

async def clock_loop(log):
    loop = asyncio.get_running_loop()
    while True:
        for server in TIME_SERVERS:
            try:
                off, rtt = await loop.run_in_executor(None, sntp_offset, server)
                log.write("clock", server=server, offset_ms=off, rtt_ms=rtt)
            except Exception as e:
                log.write("clock_err", server=server, err=type(e).__name__)
        await asyncio.sleep(CLOCK_EVERY_S)


# ---------- the stream ----------
def http_status(exc):
    r = getattr(exc, "response", None)
    return getattr(r, "status_code", None) or getattr(exc, "status_code", None)

async def connect(url, token):
    kw = dict(ping_interval=30, ping_timeout=15, max_size=2**22, open_timeout=20)
    hdr = {"Authorization": "Bearer " + token}
    try:
        return await websockets.connect(url, additional_headers=hdr, **kw)   # websockets 14 and later
    except TypeError:
        return await websockets.connect(url, extra_headers=hdr, **kw)        # older websockets

async def stream_loop(url, access, secret, log, stats):
    wait = 1
    while True:
        try:
            ws = await connect(url, make_token(access, secret))
        except Exception as e:
            code = http_status(e)
            log.write("connect_err", err=type(e).__name__, http=code)
            if code == 401:
                say("Upbit refused the key (HTTP 401). Check upbit_key.txt and that this computer's IP address "
                    "is on the key's allowed list. Stopping.")
                return
            say("Could not connect (%s%s). Trying again in %d s." % (type(e).__name__, " HTTP %s" % code if code else "", wait))
            await asyncio.sleep(60 if code == 429 else wait)
            wait = min(wait * 2, 60)
            continue
        try:
            await ws.send(json.dumps([{"ticket": str(uuid.uuid4())}, {"type": "announcement", "include_body": False}]))
            await ws.send(json.dumps([{"ticket": str(uuid.uuid4())}, {"method": "LIST_SUBSCRIPTIONS"}]))
            log.write("connected")
            say("Connected and subscribed. Waiting for notices (quiet is normal).")
            wait = 1
            async for raw in ws:
                t_ns, mono_ns = now_ns(), time.perf_counter_ns()
                if isinstance(raw, bytes):
                    raw = raw.decode("utf-8", "replace")
                try:
                    msg = json.loads(raw)
                except ValueError:
                    msg = None
                if isinstance(msg, dict) and msg.get("type") == "announcement":
                    log.write("notice", recv_ms=round(t_ns / 1e6, 3), mono_ns=mono_ns, msg=msg)
                    stats["notices"] += 1
                    say("Notice received (%s, %s). Total so far: %d" % (msg.get("event_type"), msg.get("category"), stats["notices"]))
                else:
                    log.write("other", recv_ms=round(t_ns / 1e6, 3), raw=raw[:2000])
                    if isinstance(msg, dict) and "error" in msg:
                        say("Upbit sent an error: %s" % json.dumps(msg["error"], ensure_ascii=True)[:200])
        except asyncio.CancelledError:
            raise
        except Exception as e:
            log.write("disconnected", err=type(e).__name__, detail=str(e)[:200])
        else:
            log.write("disconnected", err=None)
        say("Connection closed. Reconnecting in %d s." % wait)
        await asyncio.sleep(wait)
        wait = min(wait * 2, 60)

async def status_loop(stats):
    while True:
        await asyncio.sleep(STATUS_EVERY_S)
        say("Still running. Notices logged so far: %d" % stats["notices"])

async def main():
    ap = argparse.ArgumentParser(description="Log arrival times of Upbit announcement stream messages.")
    ap.add_argument("--url", default=URL, help="only for testing against the mock server")
    ap.add_argument("--log", default=os.path.join(HERE, "announce_log.jsonl"))
    a = ap.parse_args()
    access, secret = load_key()
    log, stats = Log(a.log), {"notices": 0}
    log.write("start", python=sys.version.split()[0], os=sys.platform, websockets=getattr(websockets, "__version__", "?"),
              precise_clock=now_ns is not time.time_ns or sys.platform != "win32")
    say("Logging to %s" % a.log)
    tasks = [asyncio.ensure_future(clock_loop(log)), asyncio.ensure_future(status_loop(stats))]
    try:
        await stream_loop(a.url, access, secret, log, stats)
    finally:
        for t in tasks:
            t.cancel()
        log.write("stop")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Stopped.")
