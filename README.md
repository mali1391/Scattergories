# اسم‌فامیل چندنفره (Windows / Linux)

## اجرا
Python 3.10 یا جدیدتر نصب باشد.

```bash
python -m venv .venv
```

Linux:
```bash
source .venv/bin/activate
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

نصب وابستگی‌ها:
```bash
python -m pip install -r requirements.txt
```

اجرا:
```bash
python main.py
```

## اتصال بازیکنان
- میزبان روی «ساخت اتاق» کلیک می‌کند.
- میزبان کد دعوت، آدرس IP و پورت را برای دیگران می‌فرستد.
- مهمان‌ها هر سه مورد را در «ورود به اتاق» وارد می‌کنند.
- برای شبکه محلی، دستگاه‌ها باید روی یک شبکه باشند.
- برای اینترنت، میزبان باید پورت TCP انتخاب‌شده (پیش‌فرض 45821) را در روتر به رایانه خود هدایت کند و فایروال اجازه اتصال بدهد. بعضی اینترنت‌ها CGNAT دارند و در آن‌ها Port Forwarding کار نمی‌کند؛ در آن حالت بدون سرویس واسط اتصال مستقیم ممکن نیست.

## نقش میزبان
در صفحه ساخت اتاق:
- تیک «من هم به‌عنوان میزبان بازی می‌کنم» روشن: میزبان هم بازیکن است.
- تیک خاموش: میزبان فقط مدیر است و می‌تواند پاسخ‌ها را ببیند و امتیازها را تغییر دهد.

## محدودیت نسخه اولیه
این یک نمونه اولیه قابل اجرا برای تست شبکه و گردش کلی بازی است، نه نسخه نهایی انتشار:
- فعلاً امتیازدهی خودکار و اعتبارسنجی واژه‌ها پیاده‌سازی نشده و میزبان امتیازها را دستی تنظیم می‌کند.
- ظرفیت مهمان‌ها در سرور فعلاً تا ۵ نفر است؛ برای بازی با میزبانِ غیرشرکت‌کننده، حداکثر پنج مهمان مجازند.
- در نسخه بعدی باید مدیریت ظرفیت دقیق، جلوگیری از نام‌های تکراری، امن‌سازی اتصال، تایمر و پایان خودکار دور کامل‌تر شود.
- کد دعوت به تنهایی برای پیدا کردن میزبان در اینترنت کافی نیست؛ آدرس و پورت هم لازم است.

# Esm Famil Multiplayer Game (Windows / Linux)

A desktop prototype of the Persian word game **Esm Famil**, built with Python and PySide6. It supports a host-created room and direct TCP connections from other players.

## Features

- Create a room or join an existing room.
- Invite players using a six-character room code.
- Support for 2–6 total participants (depending on whether the host plays).
- Choose whether the host participates:
  - **Play as Host**: the host also submits answers and receives points.
  - **Watch as Host**: the host manages the room, views submitted answers, and can edit player scores.
- Start rounds with a randomly selected Persian letter.
- Enter answers for the configured categories.
- View answers received from connected players.
- Manually adjust player scores as the host.

## Requirements

- Python 3.10 or newer
- pip
- Windows or Linux

## Installation

### 1. Create a virtual environment

**Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 3. Run the application

```bash
python main.py
```

## How to Play

### Create a room

1. Open the app and select **Create Room**.
2. Enter the host's name.
3. Choose the room capacity.
4. Choose whether the host will play:
   - Leave **I will play as the host** checked to participate.
   - Uncheck it to manage the game without submitting answers.
5. Select **Create Room**.
6. Share the room code, host IP address, and port with the other players.

### Join a room

1. Open the app and select **Join Room**.
2. Enter your display name.
3. Enter the host's IP address and port.
4. Enter the six-character invitation code.
5. Select **Join**.

### Start a round

The host selects **Start Game**. The app chooses a Persian letter and sends the round information to connected players. Players enter answers and select **Finish My Answers** when they are done.

When the host is not playing, the host can view submitted answers and manually adjust scores in the score table.

## Networking and Connection Notes

This prototype uses direct TCP connections. It does **not** use a central game server or a matchmaking service.

- **Local network:** all computers should be connected to the same Wi-Fi or LAN. The host shares their local IP address and the configured port (default: `45821`).
- **Over the internet:** the host generally needs to configure TCP port forwarding on their router and allow the app through the computer's firewall.
- Some internet providers use CGNAT or other network restrictions. In those cases, port forwarding may not work, and a direct connection may not be possible without an external relay or coordination service.
- The invitation code identifies the room, but it does not locate the host on the internet. Players also need the host's reachable IP address and port.

## Project Structure

```text
esm_famil/
├── main.py
├── core/
│   └── game.py
├── networking/
│   ├── client.py
│   ├── host.py
│   └── protocol.py
├── gui/
│   └── main_window.py
└── requirements.txt
```

## Current Prototype Limitations

This is an early prototype intended for testing the desktop interface and basic room connectivity. It is not yet a finished or production-ready game.

- Automatic score calculation has not been implemented; the host changes scores manually.
- A round timer and automatic round-ending logic are not implemented yet.
- Word validation is limited to checking whether a non-empty answer starts with the selected letter.
- The current networking implementation is basic and should be improved before public release, including stronger room-capacity checks, reconnection handling, input validation, and connection security.
- The room code is not an internet matchmaking system.

## License

No license has been specified for this project yet.
