<div align="center">

```
██╗   ██╗███╗   ██╗███╗   ███╗    ██████╗  ██████╗ ████████╗
██║   ██║████╗  ██║████╗ ████║    ██╔══██╗██╔═══██╗╚══██╔══╝
██║   ██║██╔██╗ ██║██╔████╔██║    ██████╔╝██║   ██║   ██║   
╚██╗ ██╔╝██║╚██╗██║██║╚██╔╝██║    ██╔══██╗██║   ██║   ██║   
 ╚████╔╝ ██║ ╚████║██║ ╚═╝ ██║    ██████╔╝╚██████╔╝   ██║   
  ╚═══╝  ╚═╝  ╚═══╝╚═╝     ╚═╝    ╚═════╝  ╚═════╝    ╚═╝   
```

### 🤖 Full Android Remote Control via Telegram — No Server. No Root. Just Termux.

[![Python](https://img.shields.io/badge/Python-3.10+-FFD700?style=for-the-badge&logo=python&logoColor=black)](https://python.org)
[![Version](https://img.shields.io/badge/Version-v4.0-FFD700?style=for-the-badge)](https://github.com/VEDANTXVNM/vnm-bot)
[![Telegram Bot API](https://img.shields.io/badge/Telegram_Bot_API-Latest-0088cc?style=for-the-badge&logo=telegram&logoColor=white)](https://core.telegram.org/bots/api)
[![Termux](https://img.shields.io/badge/Termux-Android-black?style=for-the-badge&logo=android&logoColor=FFD700)](https://termux.dev)
[![Platform](https://img.shields.io/badge/Platform-Android-3DDC84?style=for-the-badge&logo=android)](https://android.com)
[![License](https://img.shields.io/badge/License-MIT-FFD700?style=for-the-badge)](LICENSE)

</div>

---

## ⚡ What is this?

**VNM BOT v4.0** turns your Android phone into a **fully remote-controllable device** — powered by [Termux](https://termux.dev) + [Termux:API](https://wiki.termux.com/wiki/Termux:API).

> No VPS. No cloud. No root needed. Runs 100% on-device.  
> Send a command on Telegram → your phone executes it. Anywhere in the world. 🌍

⚠️ **This bot is designed for Termux on Android only.**  
Windows/Linux don't support all features.

---

## 🎮 Features (25+)

<table>
<tr>
<td>

**📱 Device Info**
- 🔋 Battery status + temp
- 📶 WiFi info & scan
- 📊 System monitor (CPU/RAM)
- 💾 Storage info
- 📡 Sensors data
- 📍 GPS Location

</td>
<td>

**📸 Media**
- 📷 Front/Back camera capture
- 🖼️ Screenshot
- 🎙️ Audio recording
- 🎬 Screen recording
- 🔊 Text-to-Speech (TTS)
- 🍞 Toast notifications

</td>
<td>

**📬 Communication**
- 💬 Read/Send SMS
- 📞 Call logs
- 👥 Contacts list
- 🔔 Live notifications
- 📋 Clipboard read/write
- 💬 SMS Auto-reply

</td>
</tr>
<tr>
<td>

**🖥️ Terminal**
- 🔴 Real-time streaming output
- 📜 Command history (50 cmds)
- 🔖 Aliases support
- 📂 cd navigation
- 🦾 Root mode toggle
- 💀 Kill processes

</td>
<td>

**🛠️ Control**
- 🔦 Flashlight ON/OFF
- 🎵 Media controls (play/prev/next)
- 🔊 Volume control
- ☀️ Brightness control
- 📳 Vibrate
- 🔒 Lock/Wake screen
- 🔇 DND toggle

</td>
<td>

**🤖 Automation**
- 🚨 Smart alerts (charger/SMS/call/battery)
- ⏰ Cron job scheduler
- 📍 Geofencing
- 🌐 Open websites remotely
- 📱 Launch any installed app
- 📁 Full file manager + upload/download

</td>
</tr>
</table>

---

## 🌐 Network Tools

- 🏓 Ping
- 🗺️ Traceroute  
- 🔍 Nmap scan
- ⚡ Speedtest
- 📡 LAN device discovery
- 🌍 Public IP + geolocation
- 🔌 Port checker
- 📊 Net stats

---

## 📋 Requirements

| Item | Details |
|------|---------|
| Device | Android 8+ |
| App | [Termux (F-Droid)](https://f-droid.org/packages/com.termux/) |
| App | [Termux:API (F-Droid)](https://f-droid.org/packages/com.termux.api/) |
| Python | 3.10 – 3.13 |

> ❌ **DO NOT install Termux from Play Store** — it's outdated.  
> ✅ Always use **F-Droid** version.

---

## 🚀 Quick Setup (Recommended — 1 Command!)

### Automatic Setup (Easiest)

Just run this one command in Termux:

```bash
bash setup.sh
```

**Or** from internet (one-liner):

```bash
curl -sL https://raw.githubusercontent.com/YOUR_USERNAME/YOUR_REPO/main/setup.sh | bash
```

This will automatically:
- ✅ Update system packages
- ✅ Install Python dependencies
- ✅ Fix Python 3.13 compatibility issues
- ✅ Ready to run! 🎉

---

## 🔧 Manual Setup (Step-by-Step)

If automatic setup doesn't work, follow these steps manually:

### Step 1 — Install system packages

```bash
pkg update && pkg upgrade -y
pkg install python termux-api tzdata -y
```

### Step 2 — Install Python packages

```bash
pip uninstall -y telegram python-telegram-bot urllib3 APScheduler 2>/dev/null

pip install "python-telegram-bot==13.15" \
            "urllib3==1.26.18" \
            "APScheduler==3.10.4" \
            "tzdata" \
            "psutil" \
            --break-system-packages
```

### Step 3 — Fix Python 3.13 Compatibility (If needed)

```bash
cat > /data/data/com.termux/files/usr/lib/python3.13/site-packages/imghdr.py << 'EOF'
def what(file, h=None):
    from pathlib import Path
    if h is None:
        try:
            if hasattr(file, "read"):
                pos = file.tell() if hasattr(file, "tell") else None
                h = file.read(261)
                if pos is not None: file.seek(pos)
            else:
                h = Path(file).read_bytes()[:261]
        except: return None
    if not h: return None
    if h[:6] in (b'GIF87a', b'GIF89a'): return 'gif'
    if h[:8] == b'\x89PNG\r\n\x1a\n': return 'png'
    if h[:2] in (b'\xff\xd8',): return 'jpeg'
    if h[:4] == b'RIFF' and h[8:12] == b'WEBP': return 'webp'
    if h[:4] in (b'MM\x00*', b'II*\x00'): return 'tiff'
    if h[:2] == b'BM': return 'bmp'
    return None
EOF
```

### Step 4 — Configure Bot Token & Owner ID

Open `vnm-final.py` and edit these lines (near top):

```python
BOT_TOKEN    = "YOUR_BOT_TOKEN_HERE"   # @BotFather se lo
OWNER_ID     = 7082832660              # @userinfobot se apna ID lo
DEVICE_NAME  = "VNM's Android"         # Apna device ka naam dedo
```

### Step 5 — Run the Bot

```bash
# Foreground (direct output)
python vnm-final.py

# Background (persistent, runs after closing Termux)
nohup python vnm-final.py > /dev/null 2>&1 &
```

---

## 🤖 How to Get Bot Token

1. Open Telegram → search **@BotFather**
2. Send `/newbot`
3. Give it a name and unique username
4. Copy the token it gives you
5. Paste in `vnm-final.py` line 57

**Example token:** `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11`

---

## 🔑 How to Get Your Owner ID

1. Open Telegram → search **@userinfobot**
2. Send `/start`
3. Copy the **Id** number
4. Paste in `vnm-final.py` line 58

**Example ID:** `7082832660`

---

## 📋 Permissions Required

Give these permissions to **Termux** and **Termux:API** in Android Settings:

| Permission | For |
|-----------|-----|
| Camera | 📸 Photo capture |
| Microphone | 🎙️ Audio recording |
| SMS | 💬 Read/Send SMS |
| Contacts | 👥 Contact list |
| Location | 📍 GPS location |
| Storage | 📁 File browsing |
| Notifications | 🔔 Read notifications |
| Accessibility | 🖼️ Screenshots |

**Notification Access (special):**
Settings → Notifications → Notification Access → Termux:API → Enable

**Accessibility (for screenshot):**
Settings → Additional Settings → Accessibility → Downloaded Apps → Termux:API → Enable

---

## 📟 Main Commands

```
/start          Main menu with inline buttons
/dashboard      Live device stats (battery, wifi, cpu, ram)
/terminal       Enter interactive shell mode
/run <cmd>      Run single shell command
/photo          Take back camera photo
/screenshot     Capture screen
/record <secs>  Record audio for N seconds
/sms            Read inbox SMS
/send <num> msg Send SMS to number
/calllog        Recent call history
/contacts       Contact list
/notifs         Active notifications
/storage        Storage usage details
/clipboard      Read/write clipboard
/sensors        Sensor readings
/location       GPS location with Google Maps
/battery        Battery details & health
/wifi           WiFi connection info
/sysmon         CPU/RAM/disk monitor
/kill <pid>     Kill a process
/nettools       Network tools menu
/ping <host>    Ping a host
/scan <target>  Nmap scan
/torch on|off   Flashlight control
/media <action> Media controls (play/pause/next)
/note <text>    Save a note locally
/notes          View saved notes
/schedule       Cron job scheduler
/alert_on       Charger alert ON
/alert_off      Charger alert OFF
/alias n=cmd    Save shell alias
/root           Toggle root mode
/exit           Exit terminal mode
/help           All commands
```

---

## 🔐 Use Cases

| Use Case | How |
|----------|-----|
| 👨‍👩‍👧 Parental Control | Monitor kid's phone — SMS, call logs, location |
| 🔒 Anti-Theft | Camera, screenshot, WiFi scan if phone stolen |
| 🏠 Home Automation | Spare Android as smart home hub |
| 👴 Elder Care | Monitor parents' phone, battery alerts |
| 💼 Remote Access | Control your home device from anywhere |
| 🚨 Security Alerts | Get notified on SMS, calls, low battery, charger disconnect |
| 🔒 safe & secure  | no need to download external malware |

---

## ❗ Common Errors & Fixes

| Error | Quick Fix | Details |
|-------|-----------|---------|
| `No module named 'imghdr'` | Run Step 3 above | Python 3.13 issue |
| `No module named 'pkg_resources'` | `pip install "APScheduler==3.10.4" --break-system-packages` | APScheduler version issue |
| `No module named 'urllib3.contrib'` | `pip install "urllib3==1.26.18" --break-system-packages` | urllib3 version issue |
| `cannot import name 'ParseMode'` | `pip uninstall telegram` then reinstall ptb | Wrong package name |
| `ZoneInfoNotFoundError Asia/Kolkata` | `pip install tzdata && pkg install tzdata` | Missing timezone data |
| `termux-screenshot: not found` | Install Termux:API from F-Droid | Play Store version outdated |
| `Can't parse entities` | Special characters in text — use `safe()` function | Already handled in v4.0 |
| `Photo_invalid_dimensions` | Grant Camera permission to Termux:API | Permission issue |

> 📄 **Full Error Explanation**: See [errors_explained.txt](errors_explained.txt) for detailed troubleshooting

---

## 🛠️ Stack

```
Android Phone
    └── Termux (Linux environment on Android)
            ├── Termux:API  ←  hardware bridge
            ├── Python 3.10-3.13
            ├── python-telegram-bot==13.15
            ├── APScheduler==3.10.4
            └── psutil
                    └── Telegram Bot API  →  Your Telegram
```

---

## 📂 Project Files

```
vnm-final.py              ← Main bot script (25+ features)
setup.sh                  ← Automatic setup script (run this first!)
README.md                 ← This file
requirements.txt          ← Python dependencies
errors_explained.txt      ← Detailed troubleshooting guide
LICENSE                   ← MIT License
```

---

## 🚀 Running in Background (Persistent)

Keep the bot running even after closing Termux:

```bash
# Start in background
nohup python vnm-final.py > vnm-bot.log 2>&1 &

# Check if running
ps aux | grep vnm-final.py

# View logs
tail -f vnm-bot.log

# Kill if needed
pkill -f vnm-final.py
```

Or use **termux-boot** to auto-start on device reboot:

```bash
mkdir -p ~/.termux/boot
echo '#!/bin/bash' > ~/.termux/boot/vnm-bot
echo 'cd ~/vnm-bot && python vnm-final.py' >> ~/.termux/boot/vnm-bot
chmod +x ~/.termux/boot/vnm-bot
```

---

## 🔒 Security Notes

- **Bot token is sensitive** — don't share it publicly
- **Owner ID is secret** — only you should have access
- Bot has full device access — only install on trusted networks
- Consider enabling 2FA on your Telegram account
- This bot is for **personal use, automation, and ethical monitoring** only

---

## ⚠️ Disclaimer

> Built for **personal use, automation, and ethical monitoring** only.  
> Do NOT use on devices you don't own or without consent.  
> Author is not responsible for any misuse or privacy violations.

---

## 📖 Getting Help

1. **Bot won't start?** → Check [errors_explained.txt](errors_explained.txt)
2. **Permission issues?** → See "Permissions Required" section above
3. **Command not working?** → Make sure Termux:API is installed from F-Droid
4. **Still stuck?** → Review the setup.sh script logs

---

## 👤 Author

**VNM** — `cyber.vnm`

[![Portfolio](https://img.shields.io/badge/Portfolio-BIOVNM-FFD700?style=for-the-badge)](https://httpvnm.github.io/BIOVNM)
[![Telegram](https://img.shields.io/badge/Telegram-@VNMHERE-0088cc?style=for-the-badge&logo=telegram)](https://t.me/VNMHERE)
[![Reddit](https://img.shields.io/badge/Reddit-vnmishere-FF4500?style=for-the-badge&logo=reddit)](https://reddit.com/user/vnmishere)

---

<div align="center">

**Built with 💛 and vibe code on Android — v4.0**

⭐ Star this repo if it helped you!

</div>

---

