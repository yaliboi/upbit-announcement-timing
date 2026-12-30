#!/usr/bin/env python3
"""Fake Upbit private WebSocket, for testing upbit_announce_logger.py without a real key.

Run:   python mock_server.py
Then:  put  testaccess  on line 1 and  testsecret  on line 2 of upbit_key.txt and run
       python upbit_announce_logger.py --url ws://127.0.0.1:8765 --log test_log.jsonl
It checks the signed token, answers the subscription list request, sends two sample
notices, then drops the connection once to exercise the reconnect path.
"""
import asyncio, base64, hashlib, hmac, json, time
import websockets

ACCESS, SECRET = "testaccess", "testsecret"
state = {"conns": 0}

def token_ok(auth):
    try:
        h, b, s = auth.split(" ", 1)[1].split(".")
        want = base64.urlsafe_b64encode(hmac.new(SECRET.encode(), (h + "." + b).encode(), hashlib.sha512).digest()).rstrip(b"=").decode()
        body = json.loads(base64.urlsafe_b64decode(b + "=" * (-len(b) % 4)))
        return hmac.compare_digest(want, s) and body.get("access_key") == ACCESS and bool(body.get("nonce"))
    except Exception:
        return False

def sample(event_type, n):
    now = time.time()
    stamp = time.strftime("%Y-%m-%dT%H:%M:%S+09:00", time.gmtime(now + 9 * 3600))
    return {"type": "announcement", "event_type": event_type, "uuid": str(562593100 + n), "title": "[거래] 테스트 공지 %d" % n,
            "category": "trade", "url": "https://www.upbit.com/service_center/notice?id=%d&view=share" % (562593100 + n),
            "first_listed_at": stamp, "listed_at": stamp, "timestamp": int(now * 1000), "stream_type": "REALTIME"}

async def handler(ws, *_):
    req = getattr(ws, "request", None)
    headers = req.headers if req is not None else ws.request_headers
    if not token_ok(headers.get("Authorization", "")):
        await ws.send(json.dumps({"error": {"name": "INVALID_AUTH", "message": "bad token"}}))
        await ws.close()
        return
    state["conns"] += 1
    n = state["conns"]
    print("connection", n, "authenticated")
    subscribed = False
    async def feed():
        await asyncio.sleep(1); await ws.send(json.dumps(sample("CREATED", n * 10 + 1), ensure_ascii=False))
        await asyncio.sleep(1); await ws.send(json.dumps(sample("UPDATED", n * 10 + 1), ensure_ascii=False))
        if n == 1:
            await asyncio.sleep(1); print("dropping connection 1 to test reconnect"); await ws.close()
    task = None
    try:
        async for raw in ws:
            msg = json.loads(raw)
            if any(o.get("type") == "announcement" for o in msg):
                subscribed = True
                if task is None: task = asyncio.ensure_future(feed())
            if any(o.get("method") == "LIST_SUBSCRIPTIONS" for o in msg):
                await ws.send(json.dumps({"method": "LIST_SUBSCRIPTIONS", "result": [{"type": "announcement"}] if subscribed else [], "ticket": msg[0].get("ticket")}))
    except Exception:
        pass

async def main():
    async with websockets.serve(handler, "127.0.0.1", 8765):
        print("mock Upbit private WebSocket on ws://127.0.0.1:8765")
        await asyncio.Future()

asyncio.run(main())
