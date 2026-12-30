# Recording Upbit notice arrival times: what it is, why it is safe, and how to set it up

English first, 한국어는 아래에 있습니다.

# English

## What this is

Thank you for helping me with this. I am studying how fast Upbit's notices (announcements) reach different channels after Upbit posts them. Upbit has an official notice feed that only people with a Korean Upbit account can connect to, so I cannot measure it myself. I am asking you to run a small program on your own computer for about a week. At the end you send me one text file.

It costs nothing. You do not need to deposit money or trade.

## What the program does, step by step

1. It reads the key you saved in a text file on your computer.
2. It opens one connection to Upbit (api.upbit.com) and proves it is you with a one-time signed code made from the key. The secret part of the key is never sent, not even to Upbit.
3. It tells Upbit: "send me new notices". Nothing else is requested.
4. It waits. Each time Upbit posts or edits a notice, it writes one line into a file named `announce_log.jsonl`: the time the notice arrived and the notice's title, category and link, exactly as Upbit sent it.
5. Every 10 minutes it asks three public clock services (Google, Cloudflare, Microsoft) what time it is, and writes down how far your PC's clock is off. That lets me correct the times later.
6. If the internet drops, it reconnects by itself.

That is everything. The whole program is one text file of about 200 lines (`upbit_announce_logger.py`); you or anyone you trust can open it in Notepad and read it.

## Why it is safe

- **The key you create cannot move money.** You will tick only the "asset inquiry" permission. A key like that cannot buy, sell or withdraw, even in the wrong hands.
- **The key only works from your own internet address.** Upbit refuses it from anywhere else.
- **The key stays on your computer.** The program sends it nowhere. **Never send the key to anyone, including me.** I only need the log file.
- **The program does not look at your account.** It never asks Upbit for your balance, orders or personal details.
- **It talks only to Upbit and the three clock services.** The clock services receive an empty "what time is it" request and nothing about you.
- **Nothing is installed into Windows.** There is no installer and no background service, and it needs no administrator rights. It runs only while its window is open; close the window and it is gone.
- **You can see exactly what I get.** The log file opens in Notepad. It contains arrival times and public notice titles. It has no key, no internet address and no computer name. Look at it before you send it.
- **Afterwards you delete the key** on Upbit's website, and it stops existing.
- The notices themselves are public; anyone can read them on Upbit's website. I only want to know the exact moment they arrive on this feed.

You need: a Windows PC that can stay on for a week, the Upbit phone app, and about 30 to 40 minutes for setup.

## Part 1. Open an Upbit account (skip if you already have one)

1. Install the Upbit app (업비트) on your phone from the App Store or Google Play.
2. Sign up and follow the steps the app shows: phone identity verification, then customer verification (고객확인) with your ID card.
3. Set up 2-channel authentication (2채널 인증) when the app or website asks for it. It is needed to create a key.

The app guides you through each screen; the exact screens change from time to time. The account is yours, in your own name. Do not give anyone your login.

## Part 2. Create the API key (on a PC, in a web browser)

Upbit only allows this on the PC website, not in the app.

1. On the PC that will run the program, open a browser and search for "내 IP 주소". Write down the address shown (four numbers with dots, for example 123.45.67.89).
2. Go to upbit.com and log in.
3. Click your nickname at the top right, then 마이페이지 (My page), then 인증/보안 관리, then Open API 관리.
4. Tick only one permission: 자산조회 (asset inquiry). Leave everything else unticked, especially 주문하기 (place orders) and 출금하기 (withdraw).
5. In the IP address box, type the address from step 1.
6. Tick the required personal-information consent box and click "Open API Key 발급받기".
7. Complete the 2-channel authentication popup.
8. The screen now shows an **Access key** and a **Secret key**. The Secret key is shown only this one time. Keep this page open for the next part.

## Part 3. Install and start the program

1. Go to python.org, download Python for Windows and install it. On the first installer screen, tick "Add python.exe to PATH".
2. Download the files (green Code button on the GitHub page, then Download ZIP) and unzip them to a folder, for example on the Desktop.
3. In that folder, create a new text file named `upbit_key.txt`. Paste the Access key on the first line and the Secret key on the second line. Save and close it.
4. Open the folder in File Explorer, click the address bar at the top, type `cmd` and press Enter. A black window opens.
5. Type `pip install websockets` and press Enter. Wait until it finishes.
6. Type `python upbit_announce_logger.py` and press Enter.
7. You should see: "Connected and subscribed. Waiting for notices (quiet is normal)." That means it works.

Leave the black window open. In Windows Settings, System, Power, set Sleep to "Never" so the PC stays awake. You can keep using the PC normally.

## Part 4. After about a week

1. Click the black window and press Ctrl+C to stop the program.
2. Send me the file `announce_log.jsonl` from the folder. Send only this file, never `upbit_key.txt`.
3. Tell me which city the PC is in.
4. On upbit.com, go back to Open API 관리 and delete the key (삭제). Then delete `upbit_key.txt`.

## If something goes wrong

- "Upbit refused the key (HTTP 401)": the key file has a typo, or your internet address changed. Search "내 IP 주소" again; if the number is different, go to Open API 관리, click 변경 on your key and enter the new address. Then start the program again (step 6 of Part 3).
- "python is not recognized": Python was installed without the PATH tick. Run the installer again and tick it.
- The PC restarted: just do steps 4 and 6 of Part 3 again. The log file continues where it left off.
- Anything else: send me a photo of the black window.

---

# 한국어

## 무엇을 하는 건가요

도와주셔서 감사합니다. 저는 업비트가 공지사항을 올린 뒤 각 경로로 얼마나 빨리 전달되는지 연구하고 있습니다. 업비트에는 한국 업비트 계정이 있는 사람만 접속할 수 있는 공식 공지 피드가 있어서, 저는 직접 측정할 수가 없습니다. 그래서 본인 컴퓨터에서 작은 프로그램을 일주일 정도 켜 두시기를 부탁드립니다. 끝나면 텍스트 파일 하나만 저에게 보내 주시면 됩니다.

비용이 들지 않습니다. 입금이나 거래를 하실 필요가 없습니다.

## 프로그램이 하는 일 (순서대로)

1. 컴퓨터에 텍스트 파일로 저장해 둔 키를 읽습니다.
2. 업비트(api.upbit.com)에 연결을 하나 열고, 키로 만든 일회용 서명 코드로 본인임을 증명합니다. 키의 비밀 부분(Secret key)은 업비트에도 전송되지 않습니다.
3. 업비트에 "새 공지를 보내 달라"고 요청합니다. 그 외에는 아무것도 요청하지 않습니다.
4. 기다립니다. 업비트가 공지를 올리거나 수정할 때마다 `announce_log.jsonl` 파일에 한 줄을 기록합니다. 공지가 도착한 시각과 업비트가 보낸 공지 제목·분류·링크가 그대로 적힙니다.
5. 10분마다 공개 시계 서비스 세 곳(Google, Cloudflare, Microsoft)에 현재 시각을 물어보고, PC 시계가 얼마나 틀린지 기록합니다. 나중에 제가 시각을 보정하기 위한 것입니다.
6. 인터넷이 끊기면 스스로 다시 연결합니다.

이것이 전부입니다. 프로그램 전체가 약 200줄짜리 텍스트 파일 하나(`upbit_announce_logger.py`)이므로, 본인이나 믿을 만한 분이 메모장으로 열어 직접 읽어 볼 수 있습니다.

## 왜 안전한가요

- **만드실 키로는 돈을 움직일 수 없습니다.** "자산조회" 권한 하나만 체크합니다. 이런 키는 다른 사람 손에 들어가도 매수, 매도, 출금을 할 수 없습니다.
- **키는 본인의 인터넷 주소(IP)에서만 작동합니다.** 다른 곳에서 쓰면 업비트가 거부합니다.
- **키는 본인 컴퓨터에만 있습니다.** 프로그램은 키를 어디에도 보내지 않습니다. **키는 저를 포함해 누구에게도 보내지 마세요.** 저에게 필요한 것은 기록 파일뿐입니다.
- **프로그램은 계정을 들여다보지 않습니다.** 잔고, 주문 내역, 개인정보를 업비트에 요청하지 않습니다.
- **업비트와 시계 서비스 세 곳하고만 통신합니다.** 시계 서비스에는 "지금 몇 시인가"라는 빈 요청만 가고, 본인에 관한 정보는 가지 않습니다.
- **Windows에 아무것도 설치되지 않습니다.** 설치 프로그램도, 백그라운드 서비스도 없고 관리자 권한도 필요 없습니다. 창이 열려 있는 동안만 실행되며, 창을 닫으면 끝납니다.
- **제가 받는 내용을 직접 확인할 수 있습니다.** 기록 파일은 메모장으로 열립니다. 도착 시각과 공개된 공지 제목이 들어 있고, 키·인터넷 주소·컴퓨터 이름은 들어 있지 않습니다. 보내기 전에 열어 보세요.
- **끝난 뒤 업비트 웹사이트에서 키를 삭제하면** 그 키는 사라집니다.
- 공지 자체는 누구나 업비트 웹사이트에서 볼 수 있는 공개 정보입니다. 저는 이 피드에 공지가 도착하는 정확한 순간만 알고 싶습니다.

준비물: 일주일간 켜 둘 수 있는 Windows PC, 업비트 휴대폰 앱, 설정 시간 약 30~40분.

## 1부. 업비트 계정 만들기 (이미 있으면 건너뛰세요)

1. 휴대폰에 업비트 앱을 설치합니다 (App Store 또는 Google Play).
2. 회원가입 후 앱 안내에 따라 휴대폰 본인인증과 신분증을 이용한 고객확인을 완료합니다.
3. 앱이나 웹사이트에서 요청하면 2채널 인증을 설정합니다. 키를 만들 때 필요합니다.

화면은 앱이 순서대로 안내해 주며, 세부 화면은 수시로 바뀔 수 있습니다. 계정은 본인 명의의 본인 계정입니다. 로그인 정보를 누구에게도 알려주지 마세요.

## 2부. API 키 만들기 (PC 웹 브라우저에서)

업비트는 키 발급을 PC 웹에서만 허용합니다 (앱에서는 불가).

1. 프로그램을 실행할 PC에서 브라우저를 열고 "내 IP 주소"를 검색합니다. 표시된 주소(점으로 구분된 숫자 네 개, 예: 123.45.67.89)를 적어 둡니다.
2. upbit.com에 접속해 로그인합니다.
3. 오른쪽 위 닉네임 → 마이페이지 → 인증/보안 관리 → Open API 관리로 이동합니다.
4. 권한은 **자산조회** 하나만 체크합니다. 나머지는 모두 체크하지 마세요. 특히 주문하기와 출금하기는 절대 체크하지 않습니다.
5. IP 주소 입력란에 1번에서 적어 둔 주소를 입력합니다.
6. 개인정보 수집 및 이용 동의(필수)에 체크하고 "Open API Key 발급받기"를 누릅니다.
7. 2채널 인증 창에서 인증을 완료합니다.
8. 화면에 **Access key**와 **Secret key**가 표시됩니다. Secret key는 이때 한 번만 보여 줍니다. 다음 단계를 위해 이 화면을 열어 두세요.

## 3부. 프로그램 설치 및 실행

1. python.org에서 Windows용 Python을 내려받아 설치합니다. 설치 첫 화면에서 "Add python.exe to PATH"에 체크하세요.
2. GitHub 페이지의 초록색 Code 버튼 → Download ZIP으로 파일을 내려받아 압축을 풉니다 (예: 바탕화면).
3. 그 폴더 안에 `upbit_key.txt`라는 텍스트 파일을 새로 만듭니다. 첫째 줄에 Access key, 둘째 줄에 Secret key를 붙여 넣고 저장한 뒤 닫습니다.
4. 파일 탐색기에서 그 폴더를 열고, 위쪽 주소 표시줄을 클릭해 `cmd`를 입력한 뒤 Enter를 누릅니다. 검은 창이 열립니다.
5. `pip install websockets` 를 입력하고 Enter를 누릅니다. 끝날 때까지 기다립니다.
6. `python upbit_announce_logger.py` 를 입력하고 Enter를 누릅니다.
7. "Connected and subscribed. Waiting for notices (quiet is normal)." 라는 문장이 보이면 정상 작동 중입니다.

검은 창은 닫지 말고 그대로 두세요. Windows 설정 → 시스템 → 전원에서 절전 모드를 "안 함"으로 바꿔 PC가 꺼지지 않게 해 주세요. PC는 평소처럼 사용하셔도 됩니다.

## 4부. 일주일 정도 지난 뒤

1. 검은 창을 클릭하고 Ctrl+C를 눌러 프로그램을 종료합니다.
2. 폴더 안의 `announce_log.jsonl` 파일을 저에게 보내 주세요. 이 파일만 보내고, `upbit_key.txt`는 절대 보내지 마세요.
3. PC가 있는 도시를 저에게 알려 주세요.
4. upbit.com의 Open API 관리에서 키를 삭제합니다. 그다음 `upbit_key.txt` 파일도 삭제합니다.

## 문제가 생기면

- "Upbit refused the key (HTTP 401)": 키 파일에 오타가 있거나 인터넷 주소(IP)가 바뀐 경우입니다. "내 IP 주소"를 다시 검색해서 숫자가 달라졌다면, Open API 관리에서 해당 키의 [변경]을 눌러 새 주소를 입력하세요. 그런 다음 프로그램을 다시 실행합니다 (3부 6번).
- "python is not recognized" 또는 "python은(는) 내부 또는 외부 명령...이 아닙니다": PATH 체크 없이 Python이 설치된 경우입니다. 설치 프로그램을 다시 실행해 체크해 주세요.
- PC가 재부팅된 경우: 3부의 4번과 6번만 다시 하시면 됩니다. 기록 파일은 이어서 저장됩니다.
- 그 밖의 문제: 검은 창을 사진으로 찍어 저에게 보내 주세요.
