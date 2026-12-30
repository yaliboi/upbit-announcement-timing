# Upbit announcement stream timing logger

A small Python script that records when each Upbit notice arrives on the official announcement WebSocket.

Not comfortable with the command line? Read `GUIDE.md` instead: a step-by-step walkthrough in English and Korean (한국어 안내는 `GUIDE.md` 아래쪽에 있습니다).

To get the files: click the green Code button on this page, then Download ZIP.

## What it does

1. Reads your API key from a local file and builds a signed login token (JWT, HS512) on your machine. The secret key itself is never transmitted.
2. Opens one WebSocket connection to `wss://api.upbit.com/websocket/v1/private` and sends one subscription: `{"type": "announcement", "include_body": false}`. It also sends one `LIST_SUBSCRIPTIONS` request to confirm the subscription registered.
3. For every message Upbit pushes, appends one line to `announce_log.jsonl`: the arrival time in milliseconds, a monotonic counter, and the message exactly as received.
4. Every 10 minutes sends an SNTP time request (UDP port 123) to time.google.com, time.cloudflare.com and time.windows.com and logs the clock offset, so arrival times can be corrected later. The computer's clock does not need to be accurate.
5. Keeps the connection alive with ping frames and reconnects with a growing wait (1 to 60 seconds) if it drops. On a refused key (HTTP 401) it stops instead of retrying.

## Why it is safe

- **No account access.** It never subscribes to `myOrder` or `myAsset` and makes no REST calls. The announcement stream needs no permission group, so the key can be the lowest-permission kind (asset inquiry only), which cannot trade or withdraw.
- **The key stays local.** It is read from `upbit_key.txt` or environment variables, used only in `make_token()`, and never written to the log or printed.
- **Only four hosts are contacted:** api.upbit.com and the three time servers. The time requests carry no data.
- **The log is anonymous.** It holds arrival times, the public notice fields, clock offsets, and the Python and package versions. No key, no IP address, no hostname, no username.
- **Small and readable.** One file, about 200 lines, standard library plus the `websockets` package. No installer, no background service, no administrator rights; it runs only while its window is open.
- **Light.** One idle connection and three small time requests every 10 minutes. A low-power PC is fine.
- **Within Upbit's limits.** One connection out of the 5 allowed per account, and two messages sent per connection.

## Setup (Windows)

1. Install Python 3.8 or newer from python.org. Tick "Add python.exe to PATH" in the installer.
2. Open Command Prompt in this folder and run: `pip install websockets`
3. Make an Upbit Open API key (My page, Open API management). The lowest permission is enough (for example asset inquiry only). Add this computer's public IP address to the key's allowed list.
4. Create a text file named `upbit_key.txt` in this folder: access key on line 1, secret key on line 2.
5. Run: `python upbit_announce_logger.py`
6. You should see "Connected and subscribed. Waiting for notices (quiet is normal)." Leave the window open.

Keep the computer awake: in Windows power settings set Sleep to "Never" while it runs. If the internet drops, the script reconnects by itself.

## How long

Upbit posts roughly 5 to 10 notices and edits on a weekday and few on weekends and holidays. Three or four weekdays give enough data; a week is better. Stop with Ctrl+C, then send the file `announce_log.jsonl`. Please also say roughly where the computer is (city or cloud region is enough) and whether it is on home internet or a server.

## Messages you may see

- "Upbit refused the key (HTTP 401)": the key file is wrong or this computer's IP is not on the key's allowed list. The script stops.
- "Could not connect ... HTTP 429": too many private connections on the account (Upbit allows 5 at once). It waits a minute and retries.
- "Connection closed. Reconnecting": normal now and then.

## Optional dry run without a key

`mock_server.py` is a fake Upbit server for a test on your own computer. In one window run `python mock_server.py`. Put `testaccess` and `testsecret` on the two lines of `upbit_key.txt`, then in a second window run `python upbit_announce_logger.py --url ws://127.0.0.1:8765 --log test_log.jsonl`. You should see four test notices and one reconnect.

## 빠른 시작 (한국어)

1. python.org에서 Python 3.8 이상 설치 ("Add python.exe to PATH" 체크).
2. 이 폴더에서 명령 프롬프트를 열고 `pip install websockets` 실행.
3. 업비트 Open API 키 발급(최소 권한이면 충분, 예: 자산조회). 이 PC의 공인 IP를 허용 목록에 등록.
4. 이 폴더에 `upbit_key.txt` 파일 생성: 첫 줄 Access Key, 둘째 줄 Secret Key.
5. `python upbit_announce_logger.py` 실행 후 창을 켜 둡니다. Windows 절전 모드는 "안 함"으로 설정해 주세요.
6. 평일 3~4일(가능하면 일주일) 뒤 Ctrl+C로 종료하고 `announce_log.jsonl` 파일을 보내 주세요.

스크립트는 공지 스트림만 구독하며 주문·잔고 조회를 하지 않습니다. Secret Key는 PC 밖으로 나가지 않고, 로그에는 키·IP·PC 이름이 기록되지 않습니다.
