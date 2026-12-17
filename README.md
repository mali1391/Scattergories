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

# Multiplayer "Name-Surname" Game (Windows / Linux)

## Execution
Requires Python 3.10 or newer.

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

Install dependencies:
```bash
python -m pip install -r requirements.txt
```

Run:
```bash
python main.py
```

## Connecting Players
- The host clicks "Create Room."
- The host shares the invitation code, IP address, and port with the other players.
- Guests enter these three details under "Join Room."
- For a local network (LAN), all devices must be on the same network.
- For internet play, the host must configure port forwarding on their router—directing the chosen TCP port (default: 45821) to their computer—and ensure the firewall allows the connection. Note that some internet service providers use CGNAT, which prevents port forwarding; in such cases, a direct connection is not possible without an intermediary service.

## Host Role
On the "Create Room" screen:
- If "I am also playing as a host" is checked: The host participates as a player.
- If unchecked: The host acts solely as an administrator, with the ability to view answers and adjust scores.

## Initial Version Limitations
This is a functional prototype intended for testing network connectivity and the general game flow; it is not a final release version:
- Automated scoring and word validation are not yet implemented; the host must manually assign scores.
- The server currently supports up to 5 guests; if the host is not participating, a maximum of five guests are allowed. - In the next version, features such as precise capacity management, prevention of duplicate names, connection security, timers, and automatic round termination need to be further refined.
- An invitation code alone is not sufficient to locate a host on the internet; the address and port are also required.
