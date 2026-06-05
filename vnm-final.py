#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════╗
║    VNM TERMUX ULTRA BOT  v4.0  🔥                    ║
║    Telegram + Termux API | God Mode Edition          ║
║    Author: cyber.vnm | @VNMHERE | @VEDANTXVNM        ║
╚══════════════════════════════════════════════════════╝

INSTALL:
  pkg install python termux-api nmap traceroute
  pip install python-telegram-bot==13.15 APScheduler==3.10.4 psutil --break-system-packages

RUN:
  python vnm-final.py

  # Background (persistent):
  nohup python vnm-final.py > /dev/null 2>&1 &
"""

import os, json, time, threading, subprocess, shutil, zipfile
from datetime import datetime
from pathlib import Path

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

from apscheduler.schedulers.background import BackgroundScheduler
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ParseMode, ReplyKeyboardMarkup
)
from telegram.ext import (
    Updater, CommandHandler, CallbackQueryHandler,
    MessageHandler, Filters, CallbackContext
)

# ══════════════════════════════════════════
#  ⚙️  CONFIG  — edit these
# ══════════════════════════════════════════
BOT_TOKEN    = "YOUR_BOT_TOKEN_HERE"
OWNER_ID     = 7082832660
DEVICE_NAME  = "VNM's Android"
TMP          = "/data/data/com.termux/files/home"
NOTES_FILE   = f"{TMP}/.vnm_notes.txt"
ALIASES_FILE = f"{TMP}/.vnm_aliases.json"

# ══════════════════════════════════════════
#  🗃️  RUNTIME STATE
# ══════════════════════════════════════════
pending           = {}
terminal_mode     = set()
cmd_history       = {}
current_path      = {}
fm_path_cache     = {}
clipboard_hist    = []
applist_cache     = []
root_mode_users   = set()
alert_charger     = False
alert_sms_fwd     = False
alert_call_fwd    = False
alert_battery     = False
alert_battery_lvl = 20
geofence_active   = False
geofence_data     = None
sms_autoreplies   = {}
scheduled_jobs    = {}
_bot_ref          = None

def _load_json(path, default):
    try:
        with open(path) as f: return json.load(f)
    except: return default

def _save_json(path, data):
    try:
        with open(path, 'w') as f: json.dump(data, f, indent=2)
    except: pass

aliases = _load_json(ALIASES_FILE, {})

scheduler = BackgroundScheduler()
scheduler.start()

# ══════════════════════════════════════════
#  🌐  WEBSITES & APPS
# ══════════════════════════════════════════
WEBSITES = {
    "0":  ("🔍 Google",       "https://google.com"),
    "1":  ("▶️ YouTube",      "https://youtube.com"),
    "2":  ("📸 Instagram",    "https://instagram.com"),
    "3":  ("🐦 Twitter/X",    "https://x.com"),
    "4":  ("💬 WhatsApp Web", "https://web.whatsapp.com"),
    "5":  ("🎵 Spotify",      "https://open.spotify.com"),
    "6":  ("📰 Reddit",       "https://reddit.com"),
    "7":  ("🛒 Amazon",       "https://amazon.in"),
    "8":  ("🎬 Netflix",      "https://netflix.com"),
    "9":  ("📧 Gmail",        "https://mail.google.com"),
    "10": ("☁️ Drive",        "https://drive.google.com"),
    "11": ("🗺️ Maps",         "https://maps.google.com"),
    "12": ("📰 News",         "https://news.google.com"),
    "13": ("💼 LinkedIn",     "https://linkedin.com"),
}

POPULAR_APPS = {
    "0":  ("💬 WhatsApp",  "com.whatsapp",                   "com.whatsapp.HomeActivity"),
    "1":  ("📸 Instagram", "com.instagram.android",           "com.instagram.mainactivity.MainActivity"),
    "2":  ("▶️ YouTube",   "com.google.android.youtube",      "com.google.android.youtube.HomeActivity"),
    "3":  ("🐦 Twitter/X", "com.twitter.android",             "com.twitter.android.StartActivity"),
    "4":  ("📘 Facebook",  "com.facebook.katana",             "com.facebook.katana.LoginActivity"),
    "5":  ("🎵 Spotify",   "com.spotify.music",               "com.spotify.music.MainActivity"),
    "6":  ("📷 Camera",    "net.sourceforge.opencamera",      ""),
    "7":  ("📧 Gmail",     "com.google.android.gm",           "com.google.android.gm.ConversationListActivityGmail"),
    "8":  ("🗺️ Maps",      "com.google.android.apps.maps",    "com.google.android.maps.MapsActivity"),
    "9":  ("📱 Telegram",  "org.telegram.messenger",          "org.telegram.messenger.DefaultIcon"),
    "10": ("🔵 Chrome",    "com.android.chrome",              "com.google.android.apps.chrome.Main"),
    "11": ("🛒 Amazon",    "in.amazon.mShop.android.shopping","in.amazon.mShop.android.shopping.MainActivity"),
    "12": ("📷 Snapchat",  "com.snapchat.android",            "com.snap.mushroom.MainActivity"),
}

# ══════════════════════════════════════════
#  🔧  CORE HELPERS
# ══════════════════════════════════════════
def tx(cmd, timeout=30):
    try:
        r = subprocess.run(
            cmd if isinstance(cmd, list) else cmd,
            shell=isinstance(cmd, str),
            capture_output=True, text=True, timeout=timeout
        )
        return r.stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"

def txj(cmd, timeout=30):
    try: return json.loads(tx(cmd, timeout))
    except: return {}

def auth(update):
    return update.effective_user.id == OWNER_ID

def deny(update):
    update.message.reply_text("🚫 *Unauthorized!*", parse_mode=ParseMode.MARKDOWN)

def now_str():
    return datetime.now().strftime("%d %b %Y — %H:%M:%S")

def launch_app(pkg, activity=""):
    if activity:
        r = tx(f'am start -n "{pkg}/{activity}" 2>/dev/null')
        if "Error" not in r: return True
    detected = tx(f'cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.LAUNCHER "{pkg}" 2>/dev/null | tail -1').strip()
    if detected and "/" in detected:
        r = tx(f'am start -n "{detected}" 2>/dev/null')
        if "Error" not in r: return True
    tx(f'am start -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p "{pkg}" 2>/dev/null')
    return True

def get_installed_apps():
    raw = tx("pm list packages -3 2>/dev/null")
    return sorted([l.replace("package:", "").strip() for l in raw.splitlines() if l.startswith("package:")])

def file_size_str(sz):
    if sz < 1024: return f"{sz}B"
    if sz < 1024**2: return f"{sz//1024}K"
    if sz < 1024**3: return f"{sz//1024**2}M"
    return f"{sz//1024**3}G"

def fm_key(path):
    key = str(abs(hash(path)) % 99999).zfill(5)
    fm_path_cache[key] = path
    return key

# ══════════════════════════════════════════
#  🎨  UI HELPERS
# ══════════════════════════════════════════
def bat_bar(pct):
    filled = round(pct / 5)
    return "█" * filled + "░" * (20 - filled)

def bat_emoji(pct):
    if pct >= 80: return "🔋"
    if pct >= 40: return "🪫"
    return "❗"

def signal_bar(rssi):
    if rssi >= -50: return "▂▄▆█"
    if rssi >= -65: return "▂▄▆░"
    if rssi >= -75: return "▂▄░░"
    return "▂░░░"

def home_btn():
    return [[InlineKeyboardButton("🏠 Menu", callback_data="menu"),
             InlineKeyboardButton("🔄 Refresh", callback_data="menu")]]

def build_websites_kb():
    kb = []
    items = list(WEBSITES.items())
    for i in range(0, len(items), 2):
        row = [InlineKeyboardButton(items[i][1][0], callback_data=f"web_{items[i][0]}")]
        if i + 1 < len(items):
            row.append(InlineKeyboardButton(items[i+1][1][0], callback_data=f"web_{items[i+1][0]}"))
        kb.append(row)
    kb.append([InlineKeyboardButton("🌐 Custom URL", callback_data="ask_openurl"),
               InlineKeyboardButton("🏠 Menu",       callback_data="menu")])
    return InlineKeyboardMarkup(kb)

def build_popapps_kb():
    kb = []
    items = list(POPULAR_APPS.items())
    for i in range(0, len(items), 2):
        row = [InlineKeyboardButton(items[i][1][0], callback_data=f"papp_{items[i][0]}")]
        if i + 1 < len(items):
            row.append(InlineKeyboardButton(items[i+1][1][0], callback_data=f"papp_{items[i+1][0]}"))
        kb.append(row)
    kb.append([InlineKeyboardButton("📦 All Apps", callback_data="applist"),
               InlineKeyboardButton("🏠 Menu",     callback_data="menu")])
    return InlineKeyboardMarkup(kb)

def build_applist_kb(pkgs, page=0, page_size=20):
    kb = []
    start = page * page_size
    chunk = pkgs[start:start + page_size]
    for i, pkg in enumerate(chunk):
        name = pkg.split('.')[-1][:24]
        kb.append([InlineKeyboardButton(f"📱 {name}", callback_data=f"iapp_{start+i}")])
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton("◀️ Prev", callback_data=f"applist_pg_{page-1}"))
    if start + page_size < len(pkgs):
        nav.append(InlineKeyboardButton("▶️ Next", callback_data=f"applist_pg_{page+1}"))
    if nav: kb.append(nav)
    kb.append([InlineKeyboardButton("🏠 Menu", callback_data="menu")])
    return InlineKeyboardMarkup(kb)

# ══════════════════════════════════════════
#  ⌨️  REPLY KEYBOARD (bottom bar)
# ══════════════════════════════════════════
REPLY_KB = ReplyKeyboardMarkup([
    ["📊 Dashboard", "📸 Camera",   "🖥️ Terminal"],
    ["📁 Files",     "🌐 Network",  "⚙️ Control"],
    ["🚨 Alerts",    "🤖 Schedule", "📋 Menu"],
], resize_keyboard=True)

# ══════════════════════════════════════════
#  🏠  MAIN MENU
# ══════════════════════════════════════════
def build_menu_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 Dashboard",     callback_data="dashboard"),
         InlineKeyboardButton("📍 Location",      callback_data="location")],
        [InlineKeyboardButton("🔋 Battery",       callback_data="battery"),
         InlineKeyboardButton("📶 WiFi",          callback_data="wifi")],
        [InlineKeyboardButton("📸 Camera",        callback_data="photo"),
         InlineKeyboardButton("📷 Screenshot",    callback_data="screenshot")],
        [InlineKeyboardButton("🎙️ Audio Rec",     callback_data="ask_audio"),
         InlineKeyboardButton("💬 SMS",           callback_data="sms")],
        [InlineKeyboardButton("📞 Call Log",      callback_data="calllog"),
         InlineKeyboardButton("👥 Contacts",      callback_data="contacts")],
        [InlineKeyboardButton("🔔 Notifs",        callback_data="notifs"),
         InlineKeyboardButton("📡 WiFi Scan",     callback_data="wifi_scan")],
        [InlineKeyboardButton("💾 Storage",       callback_data="storage"),
         InlineKeyboardButton("📋 Clipboard",     callback_data="clipboard")],
        [InlineKeyboardButton("📁 File Manager",  callback_data="files_home"),
         InlineKeyboardButton("📝 Notes",         callback_data="notes_menu")],
        [InlineKeyboardButton("🖥️ Terminal",      callback_data="terminal_start"),
         InlineKeyboardButton("🌐 Net Tools",     callback_data="nettools")],
        [InlineKeyboardButton("📊 Sys Monitor",   callback_data="sysmon"),
         InlineKeyboardButton("⚙️ Dev Control",  callback_data="devctrl")],
        [InlineKeyboardButton("🚨 Smart Alerts",  callback_data="alerts_menu"),
         InlineKeyboardButton("🤖 Scheduler",     callback_data="scheduler_menu")],
        [InlineKeyboardButton("🌐 Websites",      callback_data="websites"),
         InlineKeyboardButton("📱 Apps",          callback_data="popapps")],
        [InlineKeyboardButton("🔊 TTS",           callback_data="ask_tts"),
         InlineKeyboardButton("📡 Sensors",       callback_data="sensors")],
        [InlineKeyboardButton("🚨 Alert ON",      callback_data="alert_on"),
         InlineKeyboardButton("🔕 Alert OFF",     callback_data="alert_off")],
    ])

MENU_TEXT = """
🤖 *VNM TERMUX ULTRA v4.0*
━━━━━━━━━━━━━━━━━━━━━━
📱 Device: `{device}`
🕐 `{time}`
🔐 Owner: ✅ Authorized
🦾 Root Mode: `{root}`
━━━━━━━━━━━━━━━━━━━━━━
"""

def start(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    uid = update.effective_user.id
    update.message.reply_text("⌨️ *Quick keys attached below!*",
        parse_mode=ParseMode.MARKDOWN, reply_markup=REPLY_KB)
    update.message.reply_text(
        MENU_TEXT.format(device=DEVICE_NAME, time=now_str(),
                         root="ON 🔴" if uid in root_mode_users else "OFF ⚪"),
        parse_mode=ParseMode.MARKDOWN, reply_markup=build_menu_kb()
    )

def cmd_help(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    update.message.reply_text("""
🖥️ *ALL COMMANDS*
━━━━━━━━━━━━━━━━━━━━━━
`/start`        — Main menu
`/dashboard`    — Live device stats
`/terminal`     — Enter shell mode
`/run <cmd>`    — Run single command
`/alias n=cmd`  — Save alias
`/aliases`      — List aliases
`/history`      — Last 50 commands
`/root`         — Toggle root mode
`/ping <host>`  — Ping a host
`/scan <target>`— Nmap scan
`/nettools`     — Network tools menu
`/sysmon`       — System monitor
`/kill <pid>`   — Kill a process
`/torch on|off` — Flashlight
`/media <act>`  — Media controls
`/note <text>`  — Save a quick note
`/notes`        — View notes
`/schedule`     — Scheduler menu
`/alert_on`     — Charger alert on
`/alert_off`    — Charger alert off
`/exit`         — Exit terminal mode
━━━━━━━━━━━━━━━━━━━━━━
_In terminal mode: every message runs as shell command_
""", parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menu", callback_data="menu")]]))

# ══════════════════════════════════════════
#  📊  DASHBOARD
# ══════════════════════════════════════════
def build_dashboard():
    bat  = txj("termux-battery-status")
    wifi = txj("termux-wifi-connectioninfo")
    df   = tx("df -h /sdcard 2>/dev/null | awk 'NR==2'").split()
    pct   = bat.get('percentage', 0)
    temp  = bat.get('temperature', 0)
    bstat = bat.get('status', 'N/A')
    ssid  = wifi.get('ssid', 'N/A')
    rssi  = wifi.get('rssi', -100)
    ip    = wifi.get('ip', 'N/A')
    speed = wifi.get('link_speed_mbps', 'N/A')
    total = df[1] if len(df) > 1 else 'N/A'
    used  = df[2] if len(df) > 2 else 'N/A'
    avail = df[3] if len(df) > 3 else 'N/A'
    if HAS_PSUTIL:
        cpu       = psutil.cpu_percent(interval=0.5)
        mem       = psutil.virtual_memory()
        ram_used  = f"{mem.used//1024//1024}MB"
        ram_total = f"{mem.total//1024//1024}MB"
        ram_pct   = mem.percent
    else:
        cpu = tx("top -bn1 2>/dev/null | grep -i cpu | head -1")[:20]
        ram_used = ram_total = ram_pct = "N/A"
    return f"""
📊 *LIVE DASHBOARD*
━━━━━━━━━━━━━━━━━━━━━━━━━
🕐 `{now_str()}`

🔋 *Battery*
`[{bat_bar(pct)}]` *{pct}%* {bat_emoji(pct)}
  ├ Status : `{bstat}`
  └ Temp   : `{temp}°C`

📶 *Network*
  ├ SSID   : `{ssid}`
  ├ Signal : `{signal_bar(rssi)}` `{rssi}dBm`
  ├ IP     : `{ip}`
  └ Speed  : `{speed} Mbps`

💻 *Performance*
  ├ CPU    : `{cpu}%`
  └ RAM    : `{ram_used}/{ram_total}` (`{ram_pct}%`)

💾 *Storage (/sdcard)*
  ├ Total  : `{total}` | Used: `{used}`
  └ Free   : `{avail}`
━━━━━━━━━━━━━━━━━━━━━━━━━
"""

def cmd_dashboard(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    def do():
        update.message.reply_text(build_dashboard(), parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔄 Refresh", callback_data="dashboard"),
                InlineKeyboardButton("📊 SysMon",  callback_data="sysmon"),
                InlineKeyboardButton("🏠 Menu",    callback_data="menu"),
            ]]))
    threading.Thread(target=do, daemon=True).start()

# ══════════════════════════════════════════
#  📍  LOCATION
# ══════════════════════════════════════════
def get_location(chat_id, bot):
    m = bot.send_message(chat_id, "📍 *Getting GPS...*", parse_mode=ParseMode.MARKDOWN)
    loc = txj("termux-location -r once -p gps", timeout=45)
    if not loc or 'latitude' not in loc:
        loc = txj("termux-location -r once", timeout=30)
    m.delete()
    if not loc or 'latitude' not in loc:
        bot.send_message(chat_id, "❌ *Location unavailable*", parse_mode=ParseMode.MARKDOWN); return
    lat, lon = loc.get('latitude', 0), loc.get('longitude', 0)
    acc, alt = loc.get('accuracy', 0), loc.get('altitude', 0)
    bot.send_location(chat_id=chat_id, latitude=lat, longitude=lon)
    bot.send_message(chat_id,
        f"📍 *LOCATION*\n━━━━━━━━━━━━━━━━━\n"
        f"🌐 Lat: `{lat:.6f}` | Lon: `{lon:.6f}`\n"
        f"⛰️ Alt: `{alt:.1f}m` | 🎯 Acc: `±{acc:.0f}m`",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🗺️ Google Maps", url=f"https://maps.google.com/?q={lat},{lon}"),
            InlineKeyboardButton("🏠 Menu",        callback_data="menu"),
        ]]))

def cmd_location(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    threading.Thread(target=get_location, args=(update.effective_chat.id, ctx.bot), daemon=True).start()

# ══════════════════════════════════════════
#  🔋  BATTERY + 📶  WIFI
# ══════════════════════════════════════════
def build_battery():
    b   = txj("termux-battery-status")
    pct = b.get('percentage', 0)
    return (f"🔋 *BATTERY*\n━━━━━━━━━━━━━━━━━\n\n"
            f"`[{bat_bar(pct)}]` *{pct}%* {bat_emoji(pct)}\n\n"
            f"⚡ Status  : `{b.get('status','N/A')}`\n"
            f"🔌 Plugged : `{b.get('plugged','N/A')}`\n"
            f"💚 Health  : `{b.get('health','N/A')}`\n"
            f"🌡️ Temp    : `{b.get('temperature',0)}°C`\n"
            f"⚗️ Tech    : `{b.get('technology','N/A')}`")

def build_wifi():
    w    = txj("termux-wifi-connectioninfo")
    rssi = w.get('rssi', -100)
    return (f"📶 *WiFi INFO*\n━━━━━━━━━━━━━━━━━\n\n"
            f"📡 SSID   : `{w.get('ssid','N/A')}`\n"
            f"📊 Signal : `{signal_bar(rssi)}` `{rssi}dBm`\n"
            f"🌐 IP     : `{w.get('ip','N/A')}`\n"
            f"🖥️ BSSID  : `{w.get('bssid','N/A')}`\n"
            f"🔧 MAC    : `{w.get('mac_address','N/A')}`\n"
            f"⚡ Speed  : `{w.get('link_speed_mbps','N/A')} Mbps`\n"
            f"📻 Freq   : `{w.get('frequency_mhz','N/A')} MHz`")

def build_wifi_scan():
    nets = txj("termux-wifi-scaninfo")
    if not nets: return "❌ *No networks found*"
    nets = sorted(nets, key=lambda x: -x.get('rssi', -100))
    text = f"📡 *WiFi SCAN — {len(nets)} networks*\n━━━━━━━━━━━━━━━━━\n\n"
    for n in nets[:20]:
        ssid = n.get('ssid', 'Hidden') or 'Hidden'
        rssi = n.get('rssi', -100)
        caps = n.get('capabilities', '')
        lock = "🔒" if any(x in caps for x in ['WPA', 'WEP', 'PSK']) else "🔓"
        text += f"{lock} `{ssid:<28}` `{rssi}dBm`\n"
    return text

def cmd_battery(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    update.message.reply_text(build_battery(), parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔄 Refresh", callback_data="battery"),
            InlineKeyboardButton("🏠 Menu",    callback_data="menu"),
        ]]))

def cmd_wifi(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    update.message.reply_text(build_wifi(), parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("📡 Scan",    callback_data="wifi_scan"),
            InlineKeyboardButton("🔄 Refresh", callback_data="wifi"),
            InlineKeyboardButton("🏠 Menu",    callback_data="menu"),
        ]]))

# ══════════════════════════════════════════
#  📸  CAMERA + SCREENSHOT
# ══════════════════════════════════════════
def send_photo(chat_id, bot, camera=0):
    path = f"{TMP}/bot_photo_{int(time.time())}.jpg"
    m = bot.send_message(chat_id, "📸 *Camera on...*", parse_mode=ParseMode.MARKDOWN)
    if os.path.exists(path): os.remove(path)
    tx(f"termux-camera-photo -c {camera} {path}", timeout=20)
    time.sleep(3)
    m.delete()
    if os.path.exists(path) and os.path.getsize(path) > 0:
        with open(path, 'rb') as f:
            bot.send_photo(chat_id=chat_id, photo=f,
                caption=f"📸 *Photo* `{now_str()}` — `{'Front' if camera else 'Back'}`",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("📷 Front", callback_data="photo_front"),
                    InlineKeyboardButton("📷 Back",  callback_data="photo"),
                    InlineKeyboardButton("🏠 Menu",  callback_data="menu"),
                ]]))
        os.remove(path)
    else:
        bot.send_message(chat_id, "❌ *Camera failed* — Grant camera permission", parse_mode=ParseMode.MARKDOWN)

def send_screenshot(chat_id, bot):
    path = f"{TMP}/bot_ss_{int(time.time())}.png"
    m = bot.send_message(chat_id, "📷 *Taking screenshot...*", parse_mode=ParseMode.MARKDOWN)
    tx(f"termux-screenshot -f {path}", timeout=15)
    time.sleep(2)
    m.delete()
    if os.path.exists(path) and os.path.getsize(path) > 0:
        with open(path, 'rb') as f:
            bot.send_photo(chat_id=chat_id, photo=f,
                caption=f"📷 *Screenshot* `{now_str()}`", parse_mode=ParseMode.MARKDOWN,
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🔄 Again", callback_data="screenshot"),
                    InlineKeyboardButton("🏠 Menu",  callback_data="menu"),
                ]]))
        os.remove(path)
    else:
        bot.send_message(chat_id, "❌ *Screenshot failed* — Enable Accessibility for Termux:API", parse_mode=ParseMode.MARKDOWN)

def cmd_photo(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    threading.Thread(target=send_photo, args=(update.effective_chat.id, ctx.bot, 0), daemon=True).start()

def cmd_screenshot(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    threading.Thread(target=send_screenshot, args=(update.effective_chat.id, ctx.bot), daemon=True).start()

# ══════════════════════════════════════════
#  🎙️  AUDIO
# ══════════════════════════════════════════
def record_audio(chat_id, bot, seconds=10):
    path = f"{TMP}/bot_audio_{int(time.time())}.m4a"
    m = bot.send_message(chat_id, f"🎙️ *Recording {seconds}s...*", parse_mode=ParseMode.MARKDOWN)
    tx(f"termux-microphone-record -l {seconds} -f {path} -e aac", timeout=seconds + 10)
    time.sleep(seconds + 2)
    tx("termux-microphone-record -q")
    m.delete()
    if os.path.exists(path) and os.path.getsize(path) > 0:
        with open(path, 'rb') as f:
            bot.send_audio(chat_id=chat_id, audio=f,
                title=f"Recording {now_str()}", caption=f"🎙️ `{seconds}s`",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🎙️ Again", callback_data="ask_audio"),
                    InlineKeyboardButton("🏠 Menu",  callback_data="menu"),
                ]]))
        os.remove(path)
    else:
        bot.send_message(chat_id, "❌ *Recording failed* — Grant microphone permission", parse_mode=ParseMode.MARKDOWN)

def cmd_record(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    try: secs = max(1, min(60, int(ctx.args[0]))) if ctx.args else 10
    except: secs = 10
    threading.Thread(target=record_audio, args=(update.effective_chat.id, ctx.bot, secs), daemon=True).start()

# ══════════════════════════════════════════
#  💬  SMS
# ══════════════════════════════════════════
def build_sms(box='inbox', limit=10):
    msgs = txj(f"termux-sms-list -l {limit} -t {box}")
    if not msgs: return f"📭 *{box.title()} empty*"
    text = f"💬 *SMS — {box.upper()}*\n━━━━━━━━━━━━━━━━━\n\n"
    for i, m in enumerate(msgs, 1):
        num  = m.get('number', '?')
        body = m.get('body', '')[:100].replace('`', '')
        date = m.get('received', '')[:16]
        text += f"*{i}.* 📱 `{num}`\n📅 `{date}`\n💬 {body}\n\n"
    return text

def cmd_sms(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    update.message.reply_text(build_sms(), parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("📤 Sent",  callback_data="sms_sent"),
            InlineKeyboardButton("✉️ Send",  callback_data="ask_sms"),
            InlineKeyboardButton("🏠 Menu",  callback_data="menu"),
        ]]))

def cmd_send_sms(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if len(ctx.args) < 2:
        update.message.reply_text("📤 *Usage:* `/send +91XXXXXXXXXX message`", parse_mode=ParseMode.MARKDOWN); return
    num = ctx.args[0]; msg = ' '.join(ctx.args[1:])
    tx(f'termux-sms-send -n "{num}" "{msg}"')
    update.message.reply_text(f"✅ *SMS sent!*\n📱 `{num}`\n💬 `{msg}`", parse_mode=ParseMode.MARKDOWN)

# ══════════════════════════════════════════
#  📞  CALL LOG
# ══════════════════════════════════════════
def build_calllog():
    calls = txj("termux-call-log -l 20")
    if not calls: return "📵 *No call log*"
    emap = {"INCOMING": "📲", "OUTGOING": "📱", "MISSED": "❌", "REJECTED": "🚫"}
    text = "📞 *CALL LOG*\n━━━━━━━━━━━━━━━━━\n\n"
    for c in calls:
        ct  = c.get('type', '?')
        num = c.get('number', '?')
        dur = c.get('duration', 0)
        dt  = c.get('date', '')[:16]
        text += f"{emap.get(ct,'📞')} `{num}` — `{dur//60}m{dur%60}s`\n   📅 `{dt}`\n\n"
    return text

def cmd_calllog(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    update.message.reply_text(build_calllog(), parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup(home_btn()))

# ══════════════════════════════════════════
#  👥  CONTACTS
# ══════════════════════════════════════════
def cmd_contacts(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    m = update.message.reply_text("👥 *Loading...*", parse_mode=ParseMode.MARKDOWN)
    contacts = txj("termux-contact-list")
    m.delete()
    if not contacts:
        update.message.reply_text("📭 *No contacts*", parse_mode=ParseMode.MARKDOWN); return
    text = f"👥 *CONTACTS ({len(contacts)})*\n━━━━━━━━━━━━━━━━━\n\n"
    for c in contacts[:30]:
        name = c.get('name', '?')
        num  = c.get('number', 'N/A')
        if isinstance(num, list): num = num[0] if num else 'N/A'
        text += f"👤 *{name}*  📞 `{num}`\n"
    if len(contacts) > 30:
        text += f"\n_...and {len(contacts)-30} more_"
    update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup(home_btn()))

# ══════════════════════════════════════════
#  🔔  NOTIFICATIONS
# ══════════════════════════════════════════
def get_notifications():
    notifs = txj("termux-notification-list")
    if notifs and isinstance(notifs, list):
        return [{'app': n.get('app', n.get('packageName', '?')),
                 'title': n.get('title', ''), 'content': n.get('content', n.get('text', ''))}
                for n in notifs[:15]], "termux-api"
    raw = tx("dumpsys notification --noredact 2>/dev/null | grep -E 'pkg=|title|text' | head -60")
    if raw and "pkg=" in raw:
        result, current = [], {}
        for line in raw.splitlines():
            line = line.strip()
            if 'pkg=' in line:
                if current.get('app'): result.append(current)
                current = {'app': line.split('pkg=')[1].split()[0], 'title': '', 'content': ''}
            elif 'title=' in line.lower(): current['title'] = line.split('=', 1)[1][:50] if '=' in line else ''
            elif 'text=' in line.lower():  current['content'] = line.split('=', 1)[1][:80] if '=' in line else ''
        if current.get('app'): result.append(current)
        if result: return result[:15], "dumpsys"
    return [], "none"

def cmd_notifs(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    m = update.message.reply_text("🔔 *Loading...*", parse_mode=ParseMode.MARKDOWN)
    notifs, src = get_notifications()
    m.delete()
    if not notifs:
        update.message.reply_text("🔕 *No notifications*", parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup(home_btn())); return
    text = f"🔔 *NOTIFICATIONS ({len(notifs)})* `[{src}]`\n━━━━━━━━━━━━━━━━━\n\n"
    for n in notifs:
        text += f"📦 `{n['app']}`\n📌 {n['title']}\n💬 {n['content']}\n\n"
    update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup(home_btn()))

# ══════════════════════════════════════════
#  💾  STORAGE
# ══════════════════════════════════════════
def cmd_storage(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    raw = tx("df -h 2>/dev/null | grep -E 'sdcard|data|storage' | head -5")
    if not raw: raw = tx("df -h /sdcard /data 2>/dev/null")
    update.message.reply_text(f"💾 *STORAGE*\n━━━━━━━━━━━━━━━━━\n```\n{raw}\n```",
        parse_mode=ParseMode.MARKDOWN, reply_markup=InlineKeyboardMarkup(home_btn()))

# ══════════════════════════════════════════
#  📋  CLIPBOARD
# ══════════════════════════════════════════
def cmd_clipboard(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    content = tx("termux-clipboard-get")
    if content and content not in clipboard_hist:
        clipboard_hist.insert(0, content)
        if len(clipboard_hist) > 10: clipboard_hist.pop()
    text = f"📋 *CLIPBOARD*\n━━━━━━━━━━━━━━━━━\n\n🔹 *Current:*\n`{content or '(empty)'}`"
    if len(clipboard_hist) > 1:
        text += "\n\n📜 *History:*\n"
        for i, c in enumerate(clipboard_hist[:10], 1):
            text += f"`{i}. {c[:55]}`\n"
    update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("✏️ Set Clip", callback_data="ask_clip"),
            InlineKeyboardButton("🏠 Menu",     callback_data="menu"),
        ]]))

def cmd_clip_set(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        text = ' '.join(ctx.args)
        tx(f'termux-clipboard-set "{text}"')
        clipboard_hist.insert(0, text)
        update.message.reply_text(f"✅ *Clipboard set:* `{text}`", parse_mode=ParseMode.MARKDOWN)
    else:
        pending[update.effective_user.id] = "clip_set"
        update.message.reply_text("📋 *Type text to set clipboard:*", parse_mode=ParseMode.MARKDOWN)

# ══════════════════════════════════════════
#  📡  SENSORS
# ══════════════════════════════════════════
def cmd_sensors(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    def do():
        m = update.message.reply_text("📡 *Reading sensors...*", parse_mode=ParseMode.MARKDOWN)
        data = txj("termux-sensor -a -n 1", timeout=15)
        m.delete()
        if not data:
            update.message.reply_text("❌ *Sensor data unavailable*", parse_mode=ParseMode.MARKDOWN); return
        text = "📡 *SENSORS*\n━━━━━━━━━━━━━━━━━\n\n"
        for sensor, vals in list(data.items())[:10]:
            text += f"🔹 `{sensor}`\n   `{vals}`\n\n"
        update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔄 Refresh", callback_data="sensors"),
                InlineKeyboardButton("🏠 Menu",    callback_data="menu"),
            ]]))
    threading.Thread(target=do, daemon=True).start()

# ══════════════════════════════════════════
#  📁  FILE MANAGER
# ══════════════════════════════════════════
def build_fm_kb(path, uid=None):
    try: items = sorted(os.listdir(path))
    except PermissionError:
        return InlineKeyboardMarkup([[InlineKeyboardButton("❌ Permission denied", callback_data="files_home"),
                                      InlineKeyboardButton("🏠 Menu", callback_data="menu")]])
    except:
        return InlineKeyboardMarkup([[InlineKeyboardButton("🏠 Menu", callback_data="menu")]])

    if uid: current_path[uid] = path
    kb = []
    if path != "/":
        parent = str(Path(path).parent)
        pk = fm_key(parent)
        kb.append([InlineKeyboardButton(f"⬆️ ..  ({Path(path).name}/ → up)", callback_data=f"fm_nav:{pk}")])

    all_items = [i for i in items]
    dirs  = [i for i in all_items if os.path.isdir(os.path.join(path, i))]
    files = [i for i in all_items if os.path.isfile(os.path.join(path, i))]

    for d in dirs[:12]:
        dk = fm_key(os.path.join(path, d))
        kb.append([InlineKeyboardButton(f"📁 {d}/", callback_data=f"fm_nav:{dk}")])

    for f in files[:15]:
        fp = os.path.join(path, f)
        try: sz = file_size_str(os.path.getsize(fp))
        except: sz = "?"
        fk = fm_key(fp)
        kb.append([InlineKeyboardButton(f"📄 {f[:26]} [{sz}]", callback_data=f"fm_file:{fk}")])

    path_k = fm_key(path)
    kb.append([InlineKeyboardButton("📤 Upload Here", callback_data=f"fm_upload:{path_k}"),
               InlineKeyboardButton("📦 Zip Folder",  callback_data=f"fm_zip:{path_k}")])
    kb.append([InlineKeyboardButton("🏠 Menu", callback_data="menu")])
    return InlineKeyboardMarkup(kb)

def build_file_actions_kb(path):
    fk     = fm_key(path)
    par_k  = fm_key(str(Path(path).parent))
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("⬇️ Download", callback_data=f"fm_dl:{fk}"),
         InlineKeyboardButton("🗑️ Delete",   callback_data=f"fm_del:{fk}")],
        [InlineKeyboardButton("✏️ Rename",   callback_data=f"fm_ren:{fk}"),
         InlineKeyboardButton("⬅️ Back",     callback_data=f"fm_nav:{par_k}")],
        [InlineKeyboardButton("🏠 Menu", callback_data="menu")],
    ])

def show_fm(chat_id, bot, path, uid=None):
    kb = build_fm_kb(path, uid)
    try:
        items  = os.listdir(path)
        dirs_c = sum(1 for i in items if os.path.isdir(os.path.join(path, i)))
        fils_c = sum(1 for i in items if os.path.isfile(os.path.join(path, i)))
        header = f"📁 *FILE MANAGER*\n━━━━━━━━━━━━━━━━━\n📂 `{path}`\n_📁 {dirs_c} dirs | 📄 {fils_c} files_"
    except:
        header = f"📁 *FILE MANAGER*\n📂 `{path}`"
    bot.send_message(chat_id, header, parse_mode=ParseMode.MARKDOWN, reply_markup=kb)

def cmd_files(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    path = current_path.get(update.effective_user.id, TMP)
    threading.Thread(target=show_fm, args=(update.effective_chat.id, ctx.bot, path, update.effective_user.id), daemon=True).start()

# ══════════════════════════════════════════
#  🔊  TTS + CONTROLS
# ══════════════════════════════════════════
def cmd_speak(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        tx(f'termux-tts-speak "{" ".join(ctx.args)}"')
        update.message.reply_text(f"🔊 *Speaking!*", parse_mode=ParseMode.MARKDOWN)
    else:
        pending[update.effective_user.id] = "tts"
        update.message.reply_text("🔊 *What to speak?*", parse_mode=ParseMode.MARKDOWN)

def cmd_toast(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        tx(f'termux-toast -g middle "{" ".join(ctx.args)}"')
        update.message.reply_text("✅ *Toast shown!*", parse_mode=ParseMode.MARKDOWN)
    else:
        pending[update.effective_user.id] = "toast"
        update.message.reply_text("🍞 *Toast text?*", parse_mode=ParseMode.MARKDOWN)

def cmd_vibrate(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    try: ms = int(ctx.args[0]) if ctx.args else 500
    except: ms = 500
    tx(f"termux-vibrate -d {ms} -f")
    update.message.reply_text(f"📳 *Vibrated {ms}ms*", parse_mode=ParseMode.MARKDOWN)

def cmd_brightness(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        try:
            lvl = max(0, min(255, int(ctx.args[0])))
            tx(f"termux-brightness {lvl}")
            update.message.reply_text(f"☀️ *Brightness: {lvl}/255*", parse_mode=ParseMode.MARKDOWN)
        except:
            update.message.reply_text("❌ *0-255 enter karo*", parse_mode=ParseMode.MARKDOWN)
    else:
        pending[update.effective_user.id] = "brightness"
        update.message.reply_text("☀️ *Brightness (0-255):*", parse_mode=ParseMode.MARKDOWN)

def cmd_volume(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    update.message.reply_text("🔊 *Volume Control:*", parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔉 Media -", callback_data="vol_media_down"),
             InlineKeyboardButton("🔊 Media +", callback_data="vol_media_up")],
            [InlineKeyboardButton("🔕 Mute",    callback_data="vol_mute"),
             InlineKeyboardButton("🔔 Unmute",  callback_data="vol_unmute")],
            [InlineKeyboardButton("🏠 Menu", callback_data="menu")],
        ]))

def cmd_openurl(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        tx(f'termux-open-url "{ctx.args[0]}"')
        update.message.reply_text(f"🌐 *Opened:* `{ctx.args[0]}`", parse_mode=ParseMode.MARKDOWN)
    else:
        pending[update.effective_user.id] = "openurl"
        update.message.reply_text("🌐 *Enter URL:*", parse_mode=ParseMode.MARKDOWN)

def cmd_openapp(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        launch_app(ctx.args[0])
        update.message.reply_text(f"📱 *Launching:* `{ctx.args[0]}`", parse_mode=ParseMode.MARKDOWN)
    else:
        pending[update.effective_user.id] = "openapp"
        update.message.reply_text("📱 *Package name?*\nExample: `com.whatsapp`", parse_mode=ParseMode.MARKDOWN)

def cmd_send_notif(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        text = ' '.join(ctx.args)
        t, b = text.split('|', 1) if '|' in text else ("Bot Notification", text)
        tx(f'termux-notification --title "{t.strip()}" --content "{b.strip()}" --priority high')
        update.message.reply_text("✅ *Notification sent!*", parse_mode=ParseMode.MARKDOWN)
    else:
        pending[update.effective_user.id] = "notif"
        update.message.reply_text("🔔 *Format:* `Title | Body`", parse_mode=ParseMode.MARKDOWN)

def cmd_alert_on(update: Update, ctx: CallbackContext):
    global alert_charger
    if not auth(update): return deny(update)
    alert_charger = True
    update.message.reply_text("🚨 *Charger alert ON!*", parse_mode=ParseMode.MARKDOWN)

def cmd_alert_off(update: Update, ctx: CallbackContext):
    global alert_charger
    if not auth(update): return deny(update)
    alert_charger = False
    update.message.reply_text("🔕 *Charger alert OFF*", parse_mode=ParseMode.MARKDOWN)

# ══════════════════════════════════════════
#  🖥️  TERMINAL (Real-time streaming)
# ══════════════════════════════════════════
def stream_command(chat_id, bot, cmd_raw, uid=None):
    cmd = cmd_raw.strip()
    if uid:
        if uid not in cmd_history: cmd_history[uid] = []
        cmd_history[uid].insert(0, cmd)
        cmd_history[uid] = cmd_history[uid][:50]
    # Resolve alias
    parts = cmd.split()
    if parts and parts[0] in aliases:
        cmd = aliases[parts[0]] + (' ' + ' '.join(parts[1:]) if len(parts) > 1 else '')
    # CWD
    cwd = current_path.get(uid, TMP) if uid else TMP
    # Root mode
    is_root   = uid in root_mode_users if uid else False
    exec_cmd  = f"su -c '{cmd}'" if is_root else cmd
    disp_cmd  = cmd
    try:
        proc = subprocess.Popen(
            exec_cmd, shell=True,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, cwd=cwd, bufsize=1
        )
        output    = ""
        msg       = bot.send_message(chat_id, f"```\n$ {disp_cmd}\n▌\n```", parse_mode=ParseMode.MARKDOWN)
        last_edit = time.time()
        for line in iter(proc.stdout.readline, ''):
            output += line
            if time.time() - last_edit >= 1.5:
                disp = output[-3000:] if len(output) > 3000 else output
                try:
                    msg.edit_text(f"```\n$ {disp_cmd}\n{disp}▌\n```", parse_mode=ParseMode.MARKDOWN)
                    last_edit = time.time()
                except: pass
        proc.wait(timeout=120)
        disp = (output[-3000:] if len(output) > 3000 else output) or "(no output)"
        rc   = proc.returncode
        kb   = InlineKeyboardMarkup([[
            InlineKeyboardButton("🖥️ Terminal", callback_data="terminal_start"),
            InlineKeyboardButton("📜 History",  callback_data="cmd_history"),
            InlineKeyboardButton("🏠 Menu",     callback_data="menu"),
        ]])
        try:
            msg.edit_text(f"```\n$ {disp_cmd}\n{disp}\n```\n{'✅' if rc == 0 else '❌'} Exit: `{rc}`",
                          parse_mode=ParseMode.MARKDOWN, reply_markup=kb)
        except:
            bot.send_message(chat_id, f"```\n{disp[-3000:]}\n```\n✅ Done",
                             parse_mode=ParseMode.MARKDOWN, reply_markup=kb)
    except subprocess.TimeoutExpired:
        try: proc.kill()
        except: pass
        bot.send_message(chat_id, "⏰ *Command timed out (120s)*", parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        bot.send_message(chat_id, f"❌ *Error:* `{e}`", parse_mode=ParseMode.MARKDOWN)

def cmd_run(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if not ctx.args:
        update.message.reply_text("🖥️ *Usage:* `/run <command>`\nExample: `/run ls -la`", parse_mode=ParseMode.MARKDOWN); return
    threading.Thread(target=stream_command,
        args=(update.effective_chat.id, ctx.bot, ' '.join(ctx.args), update.effective_user.id), daemon=True).start()

def cmd_terminal(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    uid = update.effective_user.id
    terminal_mode.add(uid)
    cwd = current_path.get(uid, TMP)
    update.message.reply_text(
        f"🖥️ *TERMINAL MODE ON*\n━━━━━━━━━━━━━━━━━\n"
        f"📂 CWD: `{cwd}`\n"
        f"🦾 Root: `{'ON 🔴' if uid in root_mode_users else 'OFF'}`\n\n"
        f"_Type any command — live output_\n_`/exit` to leave_",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("📜 History", callback_data="cmd_history"),
            InlineKeyboardButton("🔖 Aliases", callback_data="aliases_list"),
            InlineKeyboardButton("❌ Exit",    callback_data="terminal_exit"),
        ]]))

def cmd_exit(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    terminal_mode.discard(update.effective_user.id)
    update.message.reply_text("🖥️ *Terminal mode OFF*", parse_mode=ParseMode.MARKDOWN,
        reply_markup=build_menu_kb())

def cmd_history_cmd(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    hist = cmd_history.get(update.effective_user.id, [])
    if not hist:
        update.message.reply_text("📜 *No history yet*", parse_mode=ParseMode.MARKDOWN); return
    text = "📜 *COMMAND HISTORY*\n━━━━━━━━━━━━━━━━━\n\n"
    for i, c in enumerate(hist[:20], 1):
        text += f"`{i:02d}.` `{c}`\n"
    update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🗑️ Clear", callback_data="clear_history"),
            InlineKeyboardButton("🏠 Menu",  callback_data="menu"),
        ]]))

def cmd_alias(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if not ctx.args:
        update.message.reply_text("🔖 *Usage:* `/alias name=command`\nExample: `/alias ll=ls -la --color`", parse_mode=ParseMode.MARKDOWN); return
    arg = ' '.join(ctx.args)
    if '=' not in arg:
        update.message.reply_text("❌ *Format:* `/alias name=command`", parse_mode=ParseMode.MARKDOWN); return
    name, cmd = arg.split('=', 1)
    aliases[name.strip()] = cmd.strip()
    _save_json(ALIASES_FILE, aliases)
    update.message.reply_text(f"✅ *Alias saved!*\n`{name.strip()}` → `{cmd.strip()}`", parse_mode=ParseMode.MARKDOWN)

def cmd_aliases(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if not aliases:
        update.message.reply_text("📭 *No aliases saved*", parse_mode=ParseMode.MARKDOWN); return
    text = "🔖 *ALIASES*\n━━━━━━━━━━━━━━━━━\n\n"
    for k, v in aliases.items():
        text += f"• `{k}` → `{v}`\n"
    update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🗑️ Clear All", callback_data="clear_aliases"),
            InlineKeyboardButton("🏠 Menu",      callback_data="menu"),
        ]]))

def cmd_root(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    uid = update.effective_user.id
    if uid in root_mode_users:
        root_mode_users.discard(uid)
        update.message.reply_text("🦾 *Root mode OFF*", parse_mode=ParseMode.MARKDOWN)
    else:
        check = tx("su -c 'echo ok' 2>/dev/null", timeout=5)
        if 'ok' in check:
            root_mode_users.add(uid)
            update.message.reply_text("🦾 *Root mode ON* 🔴\n_Commands will run as root_", parse_mode=ParseMode.MARKDOWN)
        else:
            update.message.reply_text("❌ *Root not available on this device*", parse_mode=ParseMode.MARKDOWN)

# ══════════════════════════════════════════
#  🌐  NETWORK TOOLS
# ══════════════════════════════════════════
def build_nettools_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🏓 Ping",         callback_data="ask_ping"),
         InlineKeyboardButton("🗺️ Traceroute",   callback_data="ask_tracert")],
        [InlineKeyboardButton("🔍 Nmap Scan",    callback_data="ask_nmap"),
         InlineKeyboardButton("⚡ Speedtest",    callback_data="do_speedtest")],
        [InlineKeyboardButton("📡 LAN Devices",  callback_data="wifi_devices"),
         InlineKeyboardButton("🌐 Public IP",    callback_data="public_ip")],
        [InlineKeyboardButton("🔌 Port Check",   callback_data="ask_portcheck"),
         InlineKeyboardButton("📊 Net Stats",    callback_data="netstats")],
        [InlineKeyboardButton("🏠 Menu", callback_data="menu")],
    ])

def cmd_nettools(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    update.message.reply_text("🌐 *NETWORK TOOLS*", parse_mode=ParseMode.MARKDOWN,
        reply_markup=build_nettools_kb())

def do_speedtest(chat_id, bot):
    m = bot.send_message(chat_id, "⚡ *Running speedtest...*\n_~30s_", parse_mode=ParseMode.MARKDOWN)
    result = tx("speedtest-cli --simple 2>/dev/null", timeout=60)
    m.delete()
    if not result or "Error" in result:
        result = "speedtest-cli not found\nInstall: `pip install speedtest-cli`"
    bot.send_message(chat_id, f"⚡ *SPEEDTEST*\n━━━━━━━━━━━━━━━━━\n```\n{result}\n```",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔄 Again",     callback_data="do_speedtest"),
            InlineKeyboardButton("🌐 Net Tools", callback_data="nettools"),
        ]]))

def do_wifi_devices(chat_id, bot):
    m = bot.send_message(chat_id, "📡 *Scanning LAN...*", parse_mode=ParseMode.MARKDOWN)
    result = tx("arp -a 2>/dev/null | grep -v '?' | head -25")
    if not result:
        wifi = txj("termux-wifi-connectioninfo")
        ip   = wifi.get('ip', '')
        subnet = '.'.join(ip.split('.')[:3]) + '.0/24' if ip else '192.168.1.0/24'
        result = tx(f"nmap -sn {subnet} 2>/dev/null | grep -E 'report|MAC' | head -30", timeout=60)
    m.delete()
    bot.send_message(chat_id, f"📡 *LAN DEVICES*\n━━━━━━━━━━━━━━━━━\n```\n{result or 'No devices / install nmap'}\n```",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔄 Rescan",    callback_data="wifi_devices"),
            InlineKeyboardButton("🌐 Net Tools", callback_data="nettools"),
        ]]))

def do_public_ip(chat_id, bot):
    ip  = tx("curl -s ifconfig.me 2>/dev/null || curl -s api.ipify.org 2>/dev/null", timeout=15)
    geo = tx(f"curl -s ipinfo.io/{ip} 2>/dev/null", timeout=10) if ip else ""
    try:
        g = json.loads(geo)
        info = f"🌍 `{g.get('city','?')}`, `{g.get('region','?')}`, `{g.get('country','?')}`\n🏢 `{g.get('org','?')}`"
    except: info = ""
    bot.send_message(chat_id, f"🌐 *PUBLIC IP*\n━━━━━━━━━━━━━━━━━\n🔸 `{ip or 'Failed'}`\n{info}",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔄 Refresh",   callback_data="public_ip"),
            InlineKeyboardButton("🌐 Net Tools", callback_data="nettools"),
        ]]))

def do_netstats(chat_id, bot):
    stats = tx("cat /proc/net/dev 2>/dev/null | grep -E 'wlan|eth|rmnet' | awk '{print $1,$2,$10}'")
    bot.send_message(chat_id, f"📊 *NET STATS*\n━━━━━━━━━━━━━━━━━\n```\n{stats or 'N/A'}\n```",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔄 Refresh",   callback_data="netstats"),
            InlineKeyboardButton("🌐 Net Tools", callback_data="nettools"),
        ]]))

def cmd_ping(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        threading.Thread(target=stream_command, args=(update.effective_chat.id, ctx.bot, f"ping -c 8 {ctx.args[0]}"), daemon=True).start()
    else:
        pending[update.effective_user.id] = "ping"
        update.message.reply_text("🏓 *Host to ping?*\nExample: `google.com`", parse_mode=ParseMode.MARKDOWN)

def cmd_scan(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        threading.Thread(target=stream_command, args=(update.effective_chat.id, ctx.bot, f"nmap -sn --open {ctx.args[0]}"), daemon=True).start()
    else:
        pending[update.effective_user.id] = "nmap"
        update.message.reply_text("🔍 *Target IP/subnet?*\nExample: `192.168.1.0/24`", parse_mode=ParseMode.MARKDOWN)

# ══════════════════════════════════════════
#  📊  SYSTEM MONITOR
# ══════════════════════════════════════════
def build_sysmon():
    if HAS_PSUTIL:
        cpu     = psutil.cpu_percent(interval=1)
        freq    = psutil.cpu_freq()
        cores   = psutil.cpu_count()
        mem     = psutil.virtual_memory()
        swap    = psutil.swap_memory()
        disk    = psutil.disk_usage('/')
        net     = psutil.net_io_counters()
        uptime  = int(time.time() - psutil.boot_time())
        up_str  = f"{uptime//3600}h {(uptime%3600)//60}m"
        return (
            f"📊 *SYSTEM MONITOR*\n━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🕐 `{now_str()}`\n\n"
            f"💻 *CPU*\n"
            f"  ├ Usage : `{cpu}%`  Cores: `{cores}`\n"
            f"  └ Freq  : `{freq.current:.0f}MHz`\n\n"
            f"🧠 *RAM*\n"
            f"  ├ Used  : `{mem.used//1024//1024}MB / {mem.total//1024//1024}MB`\n"
            f"  └ Usage : `{mem.percent}%`\n\n"
            f"💾 *DISK (/)*\n"
            f"  └ `{disk.used//1024**3}GB / {disk.total//1024**3}GB` (`{disk.percent}%`)\n\n"
            f"📡 *NETWORK*\n"
            f"  ├ ↑ Sent : `{net.bytes_sent//1024//1024}MB`\n"
            f"  └ ↓ Recv : `{net.bytes_recv//1024//1024}MB`\n\n"
            f"⏱️ Uptime: `{up_str}`"
        )
    else:
        top  = tx("top -bn1 2>/dev/null | head -6")
        free = tx("free -h 2>/dev/null")
        df   = tx("df -h / 2>/dev/null | tail -1")
        return f"📊 *SYSTEM MONITOR*\n```\n{top}\n```\n🧠 RAM:\n```\n{free}\n```\n💾 Disk:\n```\n{df}\n```"

def build_top_processes():
    if HAS_PSUTIL:
        procs = []
        for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
            try: procs.append(p.info)
            except: pass
        procs.sort(key=lambda x: x.get('cpu_percent', 0), reverse=True)
        text = "🔄 *TOP PROCESSES*\n━━━━━━━━━━━━━━━━━\n\n"
        text += "`PID      CPU%     MEM%     NAME`\n`" + "─"*38 + "`\n"
        for p in procs[:15]:
            text += f"`{str(p['pid']):<9}{p.get('cpu_percent',0):<9.1f}{p.get('memory_percent',0):<9.1f}{p.get('name','?')[:16]}`\n"
        return text
    else:
        raw = tx("ps aux 2>/dev/null | sort -k3 -rn | head -15")
        return f"🔄 *TOP PROCESSES*\n```\n{raw}\n```"

def cmd_sysmon(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    def do():
        update.message.reply_text(build_sysmon(), parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔄 Refresh",   callback_data="sysmon"),
                 InlineKeyboardButton("📋 Processes", callback_data="top_procs")],
                [InlineKeyboardButton("💀 Kill PID",  callback_data="ask_kill"),
                 InlineKeyboardButton("🏠 Menu",      callback_data="menu")],
            ]))
    threading.Thread(target=do, daemon=True).start()

def cmd_kill(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        pid    = ctx.args[0]
        result = tx(f"kill {pid} 2>&1")
        update.message.reply_text(f"💀 *Kill {pid}:* `{result or 'Signal sent'}`", parse_mode=ParseMode.MARKDOWN)
    else:
        pending[update.effective_user.id] = "kill_pid"
        update.message.reply_text("💀 *Enter PID to kill:*", parse_mode=ParseMode.MARKDOWN)

# ══════════════════════════════════════════
#  ⚙️  DEVICE CONTROL
# ══════════════════════════════════════════
def build_devctrl_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🔦 Torch ON",      callback_data="torch_on"),
         InlineKeyboardButton("⚫ Torch OFF",     callback_data="torch_off")],
        [InlineKeyboardButton("⏮️ Prev",          callback_data="media_prev"),
         InlineKeyboardButton("⏯️ Play/Pause",    callback_data="media_play"),
         InlineKeyboardButton("⏭️ Next",          callback_data="media_next")],
        [InlineKeyboardButton("🔉 Vol Down",      callback_data="vol_media_down"),
         InlineKeyboardButton("🔊 Vol Up",        callback_data="vol_media_up")],
        [InlineKeyboardButton("🎬 Screen Record", callback_data="ask_screenrec"),
         InlineKeyboardButton("📱 Screen Info",   callback_data="screen_info")],
        [InlineKeyboardButton("🔇 DND ON",        callback_data="dnd_on"),
         InlineKeyboardButton("🔔 DND OFF",       callback_data="dnd_off")],
        [InlineKeyboardButton("🔒 Lock Screen",   callback_data="lock_screen"),
         InlineKeyboardButton("💡 Screen Wake",   callback_data="screen_on")],
        [InlineKeyboardButton("♻️ Reboot",        callback_data="ask_reboot"),
         InlineKeyboardButton("🏠 Menu",          callback_data="menu")],
    ])

def cmd_torch(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args and ctx.args[0].lower() in ['on', 'off']:
        s = ctx.args[0].lower()
        tx(f"termux-torch {s}")
        update.message.reply_text(f"🔦 *Torch: {s.upper()}*", parse_mode=ParseMode.MARKDOWN)
    else:
        update.message.reply_text("🔦 *Torch:*", parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔦 ON",  callback_data="torch_on"),
                InlineKeyboardButton("⚫ OFF", callback_data="torch_off"),
            ]]))

def cmd_media(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        a = ctx.args[0].lower()
        if a in ['play', 'pause']: tx("termux-media-player play")
        elif a == 'next':          tx("input keyevent 87")
        elif a == 'prev':          tx("input keyevent 88")
        elif a == 'stop':          tx("termux-media-player stop")
        update.message.reply_text(f"🎵 *Media: {a}*", parse_mode=ParseMode.MARKDOWN)
    else:
        update.message.reply_text("🎵 *Media Controls:*", parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("⏮️", callback_data="media_prev"),
                InlineKeyboardButton("⏯️", callback_data="media_play"),
                InlineKeyboardButton("⏭️", callback_data="media_next"),
                InlineKeyboardButton("⏹️", callback_data="media_stop"),
            ]]))

def do_screen_rec(chat_id, bot, seconds=30):
    path = f"{TMP}/rec_{int(time.time())}.mp4"
    m = bot.send_message(chat_id, f"🎬 *Recording {seconds}s...*", parse_mode=ParseMode.MARKDOWN)
    tx(f"termux-screen-record -f {path}", timeout=3)
    time.sleep(seconds)
    tx("termux-screen-record -q")
    time.sleep(2)
    m.delete()
    if os.path.exists(path) and os.path.getsize(path) > 0:
        sz = os.path.getsize(path)
        if sz < 50 * 1024 * 1024:
            with open(path, 'rb') as f:
                bot.send_video(chat_id, video=f, caption=f"🎬 *Screen Rec* `{seconds}s`",
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=InlineKeyboardMarkup([[
                        InlineKeyboardButton("🔄 Record Again", callback_data="ask_screenrec"),
                        InlineKeyboardButton("🏠 Menu",         callback_data="menu"),
                    ]]))
            os.remove(path)
        else:
            bot.send_message(chat_id, f"⚠️ *File too large ({sz//1024//1024}MB)*\nSaved: `{path}`", parse_mode=ParseMode.MARKDOWN)
    else:
        bot.send_message(chat_id, "❌ *Screen recording failed* — Grant RECORD_SCREEN permission", parse_mode=ParseMode.MARKDOWN)

# ══════════════════════════════════════════
#  🚨  SMART ALERTS
# ══════════════════════════════════════════
def build_alerts_menu_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"{'✅' if alert_charger  else '❌'} Charger Alert",  callback_data="toggle_alert_charger"),
         InlineKeyboardButton(f"{'✅' if alert_sms_fwd  else '❌'} SMS Forward",    callback_data="toggle_alert_sms")],
        [InlineKeyboardButton(f"{'✅' if alert_call_fwd else '❌'} Call Alert",     callback_data="toggle_alert_call"),
         InlineKeyboardButton(f"{'✅' if alert_battery  else '❌'} Battery Alert",  callback_data="toggle_alert_battery")],
        [InlineKeyboardButton("📍 Set Geofence",      callback_data="ask_geofence"),
         InlineKeyboardButton("💬 SMS Auto-Reply",    callback_data="ask_autoreply")],
        [InlineKeyboardButton("📋 View Auto-Replies", callback_data="view_autoreplies"),
         InlineKeyboardButton("🏠 Menu",              callback_data="menu")],
    ])

def alerts_bg_thread():
    global _bot_ref
    last_bat_alerted   = False
    last_charger_stat  = None
    last_sms_count     = 0
    last_call_count    = 0
    while True:
        try:
            if _bot_ref is None:
                time.sleep(5); continue
            if alert_battery or alert_charger:
                b       = txj("termux-battery-status")
                pct     = b.get('percentage', 100)
                plugged = b.get('plugged', 'UNPLUGGED')
                if alert_battery and pct <= alert_battery_lvl and not last_bat_alerted and plugged == 'UNPLUGGED':
                    _bot_ref.send_message(OWNER_ID, f"⚠️ *LOW BATTERY!*\n🔋 `{pct}%` — Charge now!",
                        parse_mode=ParseMode.MARKDOWN)
                    last_bat_alerted = True
                elif pct > alert_battery_lvl + 5:
                    last_bat_alerted = False
                if alert_charger and last_charger_stat is not None and plugged != last_charger_stat:
                    icon = "🔌" if plugged != 'UNPLUGGED' else "⚡"
                    _bot_ref.send_message(OWNER_ID,
                        f"{icon} *Charger {'CONNECTED' if plugged != 'UNPLUGGED' else 'DISCONNECTED'}!*\n🔋 `{pct}%`",
                        parse_mode=ParseMode.MARKDOWN)
                last_charger_stat = plugged
            if alert_sms_fwd:
                msgs = txj("termux-sms-list -l 1 -t inbox")
                if msgs and len(msgs) > last_sms_count:
                    last_sms_count = len(msgs)
                    m = msgs[0]
                    _bot_ref.send_message(OWNER_ID,
                        f"📩 *NEW SMS*\n📱 From: `{m.get('number','?')}`\n💬 `{m.get('body','')[:200]}`",
                        parse_mode=ParseMode.MARKDOWN)
                    num = m.get('number', '')
                    if num in sms_autoreplies:
                        tx(f'termux-sms-send -n "{num}" "{sms_autoreplies[num]}"')
                    elif '*' in sms_autoreplies:
                        tx(f'termux-sms-send -n "{num}" "{sms_autoreplies["*"]}"')
            if alert_call_fwd:
                calls = txj("termux-call-log -l 1")
                if calls and len(calls) > last_call_count:
                    last_call_count = len(calls)
                    c = calls[0]
                    if c.get('type') in ['INCOMING', 'MISSED']:
                        _bot_ref.send_message(OWNER_ID,
                            f"📞 *{c.get('type','?')} CALL*\n📱 `{c.get('number','?')}`",
                            parse_mode=ParseMode.MARKDOWN)
        except: pass
        time.sleep(30)

# ══════════════════════════════════════════
#  🤖  SCHEDULER
# ══════════════════════════════════════════
def build_scheduler_kb():
    kb = []
    for jid, j in scheduled_jobs.items():
        kb.append([InlineKeyboardButton(f"🗑️ {j['desc'][:35]}", callback_data=f"del_job:{jid}")])
    kb.append([InlineKeyboardButton("➕ Add Job", callback_data="ask_schedule"),
               InlineKeyboardButton("🏠 Menu",    callback_data="menu")])
    return InlineKeyboardMarkup(kb)

def cmd_schedule(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    text = f"🤖 *SCHEDULER*\n━━━━━━━━━━━━━━━━━\n_Active jobs: {len(scheduled_jobs)}_\n\n"
    for j in scheduled_jobs.values():
        text += f"⏰ `{j.get('cron','')}` — `{j['desc']}`\n"
    update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=build_scheduler_kb())

# ══════════════════════════════════════════
#  📝  NOTES
# ══════════════════════════════════════════
def build_notes_menu_kb():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📋 View Notes",  callback_data="notes_view"),
         InlineKeyboardButton("✏️ Add Note",    callback_data="ask_note")],
        [InlineKeyboardButton("🗑️ Clear Notes", callback_data="notes_clear"),
         InlineKeyboardButton("📤 Download",    callback_data="notes_download")],
        [InlineKeyboardButton("🏠 Menu", callback_data="menu")],
    ])

def cmd_note(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    if ctx.args:
        note = ' '.join(ctx.args)
        with open(NOTES_FILE, 'a') as f: f.write(f"[{now_str()}] {note}\n")
        update.message.reply_text(f"📝 *Note saved!*\n`{note}`", parse_mode=ParseMode.MARKDOWN)
    else:
        pending[update.effective_user.id] = "note"
        update.message.reply_text("📝 *Type your note:*", parse_mode=ParseMode.MARKDOWN)

def cmd_notes(update: Update, ctx: CallbackContext):
    if not auth(update): return deny(update)
    update.message.reply_text("📝 *NOTES*", parse_mode=ParseMode.MARKDOWN,
        reply_markup=build_notes_menu_kb())

# ══════════════════════════════════════════
#  📲  CALLBACK HANDLER
# ══════════════════════════════════════════
def cb_handler(update: Update, ctx: CallbackContext):
    global alert_charger, alert_sms_fwd, alert_call_fwd, alert_battery
    global alert_battery_lvl, geofence_active, geofence_data

    q   = update.callback_query
    if q.from_user.id != OWNER_ID:
        q.answer("Unauthorized", show_alert=True); return
    q.answer()

    d   = q.data
    cid = q.message.chat_id
    uid = q.from_user.id
    bot = ctx.bot

    # ── MENU ──
    if d == "menu":
        bot.send_message(cid,
            MENU_TEXT.format(device=DEVICE_NAME, time=now_str(),
                             root="ON 🔴" if uid in root_mode_users else "OFF ⚪"),
            parse_mode=ParseMode.MARKDOWN, reply_markup=build_menu_kb())

    # ── DASHBOARD ──
    elif d == "dashboard":
        threading.Thread(target=lambda: bot.send_message(cid, build_dashboard(),
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔄 Refresh", callback_data="dashboard"),
                InlineKeyboardButton("📊 SysMon",  callback_data="sysmon"),
                InlineKeyboardButton("🏠 Menu",    callback_data="menu"),
            ]])), daemon=True).start()

    elif d == "location":
        threading.Thread(target=get_location, args=(cid, bot), daemon=True).start()

    # ── BATTERY / WIFI ──
    elif d == "battery":
        bot.send_message(cid, build_battery(), parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔄 Refresh", callback_data="battery"),
                InlineKeyboardButton("🏠 Menu",    callback_data="menu"),
            ]]))
    elif d == "wifi":
        bot.send_message(cid, build_wifi(), parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("📡 Scan",    callback_data="wifi_scan"),
                InlineKeyboardButton("🔄 Refresh", callback_data="wifi"),
                InlineKeyboardButton("🏠 Menu",    callback_data="menu"),
            ]]))
    elif d == "wifi_scan":
        m = bot.send_message(cid, "📡 *Scanning...*", parse_mode=ParseMode.MARKDOWN)
        r = build_wifi_scan()
        m.delete()
        bot.send_message(cid, r, parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔄 Scan Again", callback_data="wifi_scan"),
                InlineKeyboardButton("🏠 Menu",       callback_data="menu"),
            ]]))

    # ── CAMERA ──
    elif d in ["photo", "photo_back"]:
        threading.Thread(target=send_photo, args=(cid, bot, 0), daemon=True).start()
    elif d == "photo_front":
        threading.Thread(target=send_photo, args=(cid, bot, 1), daemon=True).start()
    elif d == "screenshot":
        threading.Thread(target=send_screenshot, args=(cid, bot), daemon=True).start()

    # ── SMS / CALLS / CONTACTS ──
    elif d == "sms":
        bot.send_message(cid, build_sms('inbox'), parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("📤 Sent",  callback_data="sms_sent"),
                InlineKeyboardButton("✉️ Send",  callback_data="ask_sms"),
                InlineKeyboardButton("🏠 Menu",  callback_data="menu"),
            ]]))
    elif d == "sms_sent":
        bot.send_message(cid, build_sms('sent'), parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("📥 Inbox", callback_data="sms"),
                InlineKeyboardButton("🏠 Menu",  callback_data="menu"),
            ]]))
    elif d == "calllog":
        bot.send_message(cid, build_calllog(), parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup(home_btn()))
    elif d == "contacts":
        m = bot.send_message(cid, "👥 *Loading...*", parse_mode=ParseMode.MARKDOWN)
        contacts = txj("termux-contact-list")
        m.delete()
        if not contacts:
            bot.send_message(cid, "📭 *No contacts*", parse_mode=ParseMode.MARKDOWN); return
        text = f"👥 *CONTACTS ({len(contacts)})*\n━━━━━━━━━━━━━━━━━\n\n"
        for c in contacts[:30]:
            name = c.get('name', '?')
            num  = c.get('number', 'N/A')
            if isinstance(num, list): num = num[0] if num else 'N/A'
            text += f"👤 *{name}*  📞 `{num}`\n"
        bot.send_message(cid, text, parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup(home_btn()))

    # ── NOTIFS / STORAGE / CLIPBOARD ──
    elif d == "notifs":
        m = bot.send_message(cid, "🔔 *Loading...*", parse_mode=ParseMode.MARKDOWN)
        notifs, src = get_notifications()
        m.delete()
        if not notifs:
            bot.send_message(cid, "🔕 *No notifications*", parse_mode=ParseMode.MARKDOWN,
                reply_markup=InlineKeyboardMarkup(home_btn())); return
        text = f"🔔 *NOTIFICATIONS ({len(notifs)})*\n━━━━━━━━━━━━━━━━━\n\n"
        for n in notifs: text += f"📦 `{n['app']}`\n📌 {n['title']}\n💬 {n['content']}\n\n"
        bot.send_message(cid, text, parse_mode=ParseMode.MARKDOWN, reply_markup=InlineKeyboardMarkup(home_btn()))
    elif d == "storage":
        raw = tx("df -h 2>/dev/null | grep -E 'sdcard|data|storage' | head -5")
        bot.send_message(cid, f"💾 *STORAGE*\n```\n{raw}\n```", parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup(home_btn()))
    elif d == "clipboard":
        content = tx("termux-clipboard-get")
        if content and content not in clipboard_hist:
            clipboard_hist.insert(0, content)
            if len(clipboard_hist) > 10: clipboard_hist.pop()
        text = f"📋 *CLIPBOARD*\n\n`{content or '(empty)'}`"
        if len(clipboard_hist) > 1:
            text += "\n\n📜 *History:*\n" + "\n".join(f"`{i+1}. {c[:55]}`" for i,c in enumerate(clipboard_hist[:10]))
        bot.send_message(cid, text, parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("✏️ Set Clip", callback_data="ask_clip"),
                InlineKeyboardButton("🏠 Menu",     callback_data="menu"),
            ]]))

    # ── SENSORS ──
    elif d == "sensors":
        def do_sensors():
            m = bot.send_message(cid, "📡 *Reading...*", parse_mode=ParseMode.MARKDOWN)
            data = txj("termux-sensor -a -n 1", timeout=15)
            m.delete()
            if not data:
                bot.send_message(cid, "❌ *Sensors unavailable*", parse_mode=ParseMode.MARKDOWN); return
            text = "📡 *SENSORS*\n━━━━━━━━━━━━━━━━━\n\n"
            for s, v in list(data.items())[:10]: text += f"🔹 `{s}`\n   `{v}`\n\n"
            bot.send_message(cid, text, parse_mode=ParseMode.MARKDOWN,
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🔄 Refresh", callback_data="sensors"),
                    InlineKeyboardButton("🏠 Menu",    callback_data="menu"),
                ]]))
        threading.Thread(target=do_sensors, daemon=True).start()

    # ── FILE MANAGER ──
    elif d == "files_home":
        threading.Thread(target=show_fm, args=(cid, bot, TMP, uid), daemon=True).start()
    elif d.startswith("fm_nav:"):
        path = fm_path_cache.get(d[7:], TMP)
        threading.Thread(target=show_fm, args=(cid, bot, path, uid), daemon=True).start()
    elif d.startswith("fm_file:"):
        path = fm_path_cache.get(d[8:], '')
        if path and os.path.exists(path):
            sz = file_size_str(os.path.getsize(path))
            bot.send_message(cid, f"📄 *{Path(path).name}*\n💾 `{sz}`\n📂 `{path}`",
                parse_mode=ParseMode.MARKDOWN, reply_markup=build_file_actions_kb(path))
        else:
            bot.send_message(cid, "❌ *File not found*", parse_mode=ParseMode.MARKDOWN)
    elif d.startswith("fm_dl:"):
        path = fm_path_cache.get(d[6:], '')
        if path and os.path.exists(path):
            sz = os.path.getsize(path)
            if sz > 50 * 1024 * 1024:
                bot.send_message(cid, f"⚠️ *Too large ({sz//1024//1024}MB)* — Max 50MB", parse_mode=ParseMode.MARKDOWN); return
            def do_upload():
                m2 = bot.send_message(cid, "⬇️ *Uploading...*", parse_mode=ParseMode.MARKDOWN)
                try:
                    with open(path, 'rb') as f:
                        bot.send_document(cid, document=f, caption=f"📄 `{Path(path).name}`", parse_mode=ParseMode.MARKDOWN)
                    m2.delete()
                except Exception as e:
                    m2.delete(); bot.send_message(cid, f"❌ `{e}`", parse_mode=ParseMode.MARKDOWN)
            threading.Thread(target=do_upload, daemon=True).start()
        else:
            bot.send_message(cid, "❌ *File not found*", parse_mode=ParseMode.MARKDOWN)
    elif d.startswith("fm_del:"):
        path = fm_path_cache.get(d[7:], '')
        if path:
            pending[uid] = f"fm_confirm_del:{path}"
            bot.send_message(cid, f"⚠️ *Delete file?*\n`{Path(path).name}`\n\nType `YES` to confirm:", parse_mode=ParseMode.MARKDOWN)
    elif d.startswith("fm_ren:"):
        path = fm_path_cache.get(d[7:], '')
        if path:
            pending[uid] = f"fm_rename:{path}"
            bot.send_message(cid, f"✏️ *Rename:* `{Path(path).name}`\n\nEnter new name:", parse_mode=ParseMode.MARKDOWN)
    elif d.startswith("fm_upload:"):
        path = fm_path_cache.get(d[10:], TMP)
        pending[uid] = f"fm_upload_to:{path}"
        bot.send_message(cid, f"📤 *Send file to bot*\n📂 Saves to: `{path}`", parse_mode=ParseMode.MARKDOWN)
    elif d.startswith("fm_zip:"):
        path = fm_path_cache.get(d[7:], TMP)
        def do_zip():
            zip_path = f"{TMP}/vnm_zip_{int(time.time())}.zip"
            m2 = bot.send_message(cid, "📦 *Zipping...*", parse_mode=ParseMode.MARKDOWN)
            try:
                with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                    for root, dirs, files in os.walk(path):
                        for file in files:
                            fp = os.path.join(root, file)
                            zf.write(fp, os.path.relpath(fp, path))
                m2.delete()
                sz = os.path.getsize(zip_path)
                if sz < 50 * 1024 * 1024:
                    with open(zip_path, 'rb') as f:
                        bot.send_document(cid, document=f, caption=f"📦 `{Path(path).name}.zip` ({file_size_str(sz)})")
                    os.remove(zip_path)
                else:
                    bot.send_message(cid, f"⚠️ *Too large ({sz//1024//1024}MB)*\nSaved: `{zip_path}`", parse_mode=ParseMode.MARKDOWN)
            except Exception as e:
                m2.delete(); bot.send_message(cid, f"❌ *Zip failed:* `{e}`", parse_mode=ParseMode.MARKDOWN)
        threading.Thread(target=do_zip, daemon=True).start()

    # ── TERMINAL ──
    elif d == "terminal_start":
        terminal_mode.add(uid)
        cwd = current_path.get(uid, TMP)
        bot.send_message(cid,
            f"🖥️ *TERMINAL MODE ON*\n━━━━━━━━━━━━━━━━━\n"
            f"📂 CWD: `{cwd}`\n"
            f"🦾 Root: `{'ON 🔴' if uid in root_mode_users else 'OFF'}`\n\n"
            f"_Type any command → live output_\n_Send `/exit` to quit_",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("📜 History", callback_data="cmd_history"),
                InlineKeyboardButton("🔖 Aliases", callback_data="aliases_list"),
                InlineKeyboardButton("❌ Exit",    callback_data="terminal_exit"),
            ]]))
    elif d == "terminal_exit":
        terminal_mode.discard(uid)
        bot.send_message(cid, "🖥️ *Terminal mode OFF*", parse_mode=ParseMode.MARKDOWN,
            reply_markup=build_menu_kb())
    elif d == "cmd_history":
        hist = cmd_history.get(uid, [])
        if not hist:
            bot.send_message(cid, "📜 *No history*", parse_mode=ParseMode.MARKDOWN); return
        text = "📜 *HISTORY*\n━━━━━━━━━━━━━━━━━\n\n"
        for i, c in enumerate(hist[:20], 1): text += f"`{i:02d}.` `{c}`\n"
        bot.send_message(cid, text, parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🗑️ Clear", callback_data="clear_history"),
                InlineKeyboardButton("🏠 Menu",  callback_data="menu"),
            ]]))
    elif d == "clear_history":
        cmd_history[uid] = []
        bot.send_message(cid, "🗑️ *History cleared*", parse_mode=ParseMode.MARKDOWN)
    elif d == "aliases_list":
        if not aliases:
            bot.send_message(cid, "📭 *No aliases*", parse_mode=ParseMode.MARKDOWN); return
        text = "🔖 *ALIASES*\n━━━━━━━━━━━━━━━━━\n\n"
        for k, v in aliases.items(): text += f"• `{k}` → `{v}`\n"
        bot.send_message(cid, text, parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🗑️ Clear All", callback_data="clear_aliases"),
                InlineKeyboardButton("🏠 Menu",      callback_data="menu"),
            ]]))
    elif d == "clear_aliases":
        aliases.clear(); _save_json(ALIASES_FILE, aliases)
        bot.send_message(cid, "🗑️ *Aliases cleared*", parse_mode=ParseMode.MARKDOWN)

    # ── NETWORK TOOLS ──
    elif d == "nettools":
        bot.send_message(cid, "🌐 *NETWORK TOOLS*", parse_mode=ParseMode.MARKDOWN, reply_markup=build_nettools_kb())
    elif d == "ask_ping":
        pending[uid] = "ping"
        bot.send_message(cid, "🏓 *Host to ping?*\nExample: `google.com`", parse_mode=ParseMode.MARKDOWN)
    elif d == "ask_tracert":
        pending[uid] = "tracert"
        bot.send_message(cid, "🗺️ *Host for traceroute?*", parse_mode=ParseMode.MARKDOWN)
    elif d == "ask_nmap":
        pending[uid] = "nmap"
        bot.send_message(cid, "🔍 *Nmap target?*\nExample: `192.168.1.0/24`", parse_mode=ParseMode.MARKDOWN)
    elif d == "ask_portcheck":
        pending[uid] = "portcheck"
        bot.send_message(cid, "🔌 *Format:* `host:port`\nExample: `google.com:443`", parse_mode=ParseMode.MARKDOWN)
    elif d == "do_speedtest":
        threading.Thread(target=do_speedtest, args=(cid, bot), daemon=True).start()
    elif d == "wifi_devices":
        threading.Thread(target=do_wifi_devices, args=(cid, bot), daemon=True).start()
    elif d == "public_ip":
        threading.Thread(target=do_public_ip, args=(cid, bot), daemon=True).start()
    elif d == "netstats":
        threading.Thread(target=do_netstats, args=(cid, bot), daemon=True).start()

    # ── SYSMON ──
    elif d == "sysmon":
        threading.Thread(target=lambda: bot.send_message(cid, build_sysmon(),
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔄 Refresh",   callback_data="sysmon"),
                 InlineKeyboardButton("📋 Processes", callback_data="top_procs")],
                [InlineKeyboardButton("💀 Kill PID",  callback_data="ask_kill"),
                 InlineKeyboardButton("🏠 Menu",      callback_data="menu")],
            ])), daemon=True).start()
    elif d == "top_procs":
        threading.Thread(target=lambda: bot.send_message(cid, build_top_processes(),
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔄 Refresh",  callback_data="top_procs"),
                InlineKeyboardButton("💀 Kill PID", callback_data="ask_kill"),
                InlineKeyboardButton("🏠 Menu",     callback_data="menu"),
            ]])), daemon=True).start()
    elif d == "ask_kill":
        pending[uid] = "kill_pid"
        bot.send_message(cid, "💀 *Enter PID to kill:*", parse_mode=ParseMode.MARKDOWN)

    # ── DEVICE CONTROL ──
    elif d == "devctrl":
        bot.send_message(cid, "⚙️ *DEVICE CONTROL*", parse_mode=ParseMode.MARKDOWN,
            reply_markup=build_devctrl_kb())
    elif d == "torch_on":
        tx("termux-torch on")
        bot.send_message(cid, "🔦 *Torch ON*", parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("⚫ OFF",       callback_data="torch_off"),
                InlineKeyboardButton("⚙️ Control",  callback_data="devctrl"),
            ]]))
    elif d == "torch_off":
        tx("termux-torch off")
        bot.send_message(cid, "⚫ *Torch OFF*", parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔦 ON",        callback_data="torch_on"),
                InlineKeyboardButton("⚙️ Control",  callback_data="devctrl"),
            ]]))
    elif d == "media_play": tx("termux-media-player play");  bot.send_message(cid, "⏯️ *Play/Pause*", parse_mode=ParseMode.MARKDOWN)
    elif d == "media_next": tx("input keyevent 87");          bot.send_message(cid, "⏭️ *Next*",      parse_mode=ParseMode.MARKDOWN)
    elif d == "media_prev": tx("input keyevent 88");          bot.send_message(cid, "⏮️ *Prev*",      parse_mode=ParseMode.MARKDOWN)
    elif d == "media_stop": tx("termux-media-player stop");   bot.send_message(cid, "⏹️ *Stopped*",   parse_mode=ParseMode.MARKDOWN)
    elif d == "vol_media_up":   tx("input keyevent 24"); bot.send_message(cid, "🔊 *Volume Up*",   parse_mode=ParseMode.MARKDOWN)
    elif d == "vol_media_down": tx("input keyevent 25"); bot.send_message(cid, "🔉 *Volume Down*", parse_mode=ParseMode.MARKDOWN)
    elif d == "vol_mute":   tx("termux-volume music 0"); bot.send_message(cid, "🔇 *Muted*",    parse_mode=ParseMode.MARKDOWN)
    elif d == "vol_unmute": tx("termux-volume music 8"); bot.send_message(cid, "🔔 *Unmuted*",  parse_mode=ParseMode.MARKDOWN)
    elif d == "ask_screenrec":
        pending[uid] = "screenrec"
        bot.send_message(cid, "🎬 *Recording duration? (5-120s)*\nDefault: 30", parse_mode=ParseMode.MARKDOWN)
    elif d == "screen_info":
        info = tx("wm size 2>/dev/null; wm density 2>/dev/null")
        bot.send_message(cid, f"📱 *Screen Info*\n```\n{info}\n```", parse_mode=ParseMode.MARKDOWN)
    elif d == "lock_screen":
        tx("input keyevent 26")
        bot.send_message(cid, "🔒 *Screen locked*", parse_mode=ParseMode.MARKDOWN)
    elif d == "screen_on":
        tx("input keyevent 224")
        bot.send_message(cid, "💡 *Screen wake sent*", parse_mode=ParseMode.MARKDOWN)
    elif d == "dnd_on":
        tx("settings put global zen_mode 1 2>/dev/null")
        bot.send_message(cid, "🔇 *DND ON*", parse_mode=ParseMode.MARKDOWN)
    elif d == "dnd_off":
        tx("settings put global zen_mode 0 2>/dev/null")
        bot.send_message(cid, "🔔 *DND OFF*", parse_mode=ParseMode.MARKDOWN)
    elif d == "ask_reboot":
        pending[uid] = "reboot_confirm"
        bot.send_message(cid, "⚠️ *Reboot device?*\nType `REBOOT` to confirm:", parse_mode=ParseMode.MARKDOWN)

    # ── ALERTS ──
    elif d == "alerts_menu":
        bot.send_message(cid,
            f"🚨 *SMART ALERTS*\n━━━━━━━━━━━━━━━━━\n"
            f"Charger : `{'ON' if alert_charger  else 'OFF'}`\n"
            f"SMS Fwd : `{'ON' if alert_sms_fwd  else 'OFF'}`\n"
            f"Call    : `{'ON' if alert_call_fwd else 'OFF'}`\n"
            f"Battery : `{'ON ≤'+str(alert_battery_lvl)+'%' if alert_battery else 'OFF'}`",
            parse_mode=ParseMode.MARKDOWN, reply_markup=build_alerts_menu_kb())
    elif d == "toggle_alert_charger":
        alert_charger = not alert_charger
        bot.send_message(cid, f"⚡ Charger: `{'ON' if alert_charger else 'OFF'}`",
            parse_mode=ParseMode.MARKDOWN, reply_markup=build_alerts_menu_kb())
    elif d == "toggle_alert_sms":
        alert_sms_fwd = not alert_sms_fwd
        bot.send_message(cid, f"💬 SMS Fwd: `{'ON' if alert_sms_fwd else 'OFF'}`",
            parse_mode=ParseMode.MARKDOWN, reply_markup=build_alerts_menu_kb())
    elif d == "toggle_alert_call":
        alert_call_fwd = not alert_call_fwd
        bot.send_message(cid, f"📞 Call alert: `{'ON' if alert_call_fwd else 'OFF'}`",
            parse_mode=ParseMode.MARKDOWN, reply_markup=build_alerts_menu_kb())
    elif d == "toggle_alert_battery":
        alert_battery = not alert_battery
        bot.send_message(cid, f"🔋 Battery: `{'ON ≤'+str(alert_battery_lvl)+'%' if alert_battery else 'OFF'}`",
            parse_mode=ParseMode.MARKDOWN, reply_markup=build_alerts_menu_kb())
    elif d == "ask_geofence":
        pending[uid] = "geofence"
        bot.send_message(cid, "📍 *Geofence Setup*\nFormat: `lat,lon,radius_m`\nExample: `18.5204,73.8567,500`", parse_mode=ParseMode.MARKDOWN)
    elif d == "ask_autoreply":
        pending[uid] = "autoreply"
        bot.send_message(cid, "💬 *SMS Auto-Reply*\nFormat: `+91XXXXXXXXXX|reply`\nOr `*|message` for all numbers", parse_mode=ParseMode.MARKDOWN)
    elif d == "view_autoreplies":
        if not sms_autoreplies:
            bot.send_message(cid, "📭 *No auto-replies*", parse_mode=ParseMode.MARKDOWN); return
        text = "💬 *AUTO-REPLIES*\n━━━━━━━━━━━━━━━━━\n\n"
        for num, rep in sms_autoreplies.items(): text += f"📱 `{num}` → `{rep[:40]}`\n"
        bot.send_message(cid, text, parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🗑️ Clear All", callback_data="clear_autoreplies"),
                InlineKeyboardButton("🏠 Menu",      callback_data="menu"),
            ]]))
    elif d == "clear_autoreplies":
        sms_autoreplies.clear()
        bot.send_message(cid, "🗑️ *Auto-replies cleared*", parse_mode=ParseMode.MARKDOWN)
    elif d == "alert_on":
        alert_charger = True
        bot.send_message(cid, "🚨 *Charger alert ON!*", parse_mode=ParseMode.MARKDOWN)
    elif d == "alert_off":
        alert_charger = False
        bot.send_message(cid, "🔕 *Charger alert OFF*", parse_mode=ParseMode.MARKDOWN)

    # ── SCHEDULER ──
    elif d == "scheduler_menu":
        bot.send_message(cid, f"🤖 *SCHEDULER*\n_Jobs: {len(scheduled_jobs)}_",
            parse_mode=ParseMode.MARKDOWN, reply_markup=build_scheduler_kb())
    elif d == "ask_schedule":
        pending[uid] = "schedule"
        bot.send_message(cid, "🤖 *New Job*\nFormat: `HH:MM|command|description`\nExample: `02:30|termux-battery-status|Nightly check`", parse_mode=ParseMode.MARKDOWN)
    elif d.startswith("del_job:"):
        jid = d[8:]
        if jid in scheduled_jobs:
            try: scheduler.remove_job(jid)
            except: pass
            desc = scheduled_jobs.pop(jid, {}).get('desc', '?')
            bot.send_message(cid, f"🗑️ *Job removed:* `{desc}`",
                parse_mode=ParseMode.MARKDOWN, reply_markup=build_scheduler_kb())

    # ── NOTES ──
    elif d == "notes_menu":
        bot.send_message(cid, "📝 *NOTES*", parse_mode=ParseMode.MARKDOWN,
            reply_markup=build_notes_menu_kb())
    elif d == "notes_view":
        if not os.path.exists(NOTES_FILE):
            bot.send_message(cid, "📭 *No notes yet*\nUse `/note <text>`", parse_mode=ParseMode.MARKDOWN); return
        with open(NOTES_FILE) as f: content = f.read()
        if not content.strip():
            bot.send_message(cid, "📭 *Notes empty*", parse_mode=ParseMode.MARKDOWN); return
        lines = content.strip().split('\n')
        text  = f"📝 *NOTES ({len(lines)})*\n━━━━━━━━━━━━━━━━━\n\n"
        for ln in lines[-20:]: text += f"`{ln}`\n"
        bot.send_message(cid, text, parse_mode=ParseMode.MARKDOWN, reply_markup=build_notes_menu_kb())
    elif d == "ask_note":
        pending[uid] = "note"
        bot.send_message(cid, "📝 *Type your note:*", parse_mode=ParseMode.MARKDOWN)
    elif d == "notes_clear":
        pending[uid] = "notes_clear_confirm"
        bot.send_message(cid, "⚠️ *Delete ALL notes?*\nType `YES` to confirm:", parse_mode=ParseMode.MARKDOWN)
    elif d == "notes_download":
        if os.path.exists(NOTES_FILE):
            with open(NOTES_FILE, 'rb') as f:
                bot.send_document(cid, document=f, caption="📝 *Notes file*", parse_mode=ParseMode.MARKDOWN)
        else:
            bot.send_message(cid, "📭 *No notes file*", parse_mode=ParseMode.MARKDOWN)

    # ── TTS / TOAST / CLIP / ETC ──
    elif d == "ask_tts":
        pending[uid] = "tts"
        bot.send_message(cid, "🔊 *What to speak?*", parse_mode=ParseMode.MARKDOWN)
    elif d == "vibrate":
        tx("termux-vibrate -d 500 -f")
        bot.send_message(cid, "📳 *Vibrated!*", parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("📳 Again", callback_data="vibrate"),
                InlineKeyboardButton("🏠 Menu",  callback_data="menu"),
            ]]))
    elif d == "ask_clip":
        pending[uid] = "clip_set"
        bot.send_message(cid, "📋 *Text to set clipboard:*", parse_mode=ParseMode.MARKDOWN)
    elif d == "ask_toast":
        pending[uid] = "toast"
        bot.send_message(cid, "🍞 *Toast message:*", parse_mode=ParseMode.MARKDOWN)
    elif d == "ask_brightness":
        pending[uid] = "brightness"
        bot.send_message(cid, "☀️ *Brightness (0-255):*", parse_mode=ParseMode.MARKDOWN)
    elif d == "ask_sms":
        pending[uid] = "sms_send"
        bot.send_message(cid, "📤 *Format:* `+91XXXXXXXXXX message`", parse_mode=ParseMode.MARKDOWN)
    elif d == "ask_audio":
        pending[uid] = "audio"
        bot.send_message(cid, "🎙️ *Duration (1-60s)?*\nDefault: 10", parse_mode=ParseMode.MARKDOWN)
    elif d == "ask_openurl":
        pending[uid] = "openurl"
        bot.send_message(cid, "🌐 *Enter URL:*", parse_mode=ParseMode.MARKDOWN)

    # ── WEBSITES + APPS ──
    elif d == "websites":
        bot.send_message(cid, "🌐 *WEBSITES*", parse_mode=ParseMode.MARKDOWN,
            reply_markup=build_websites_kb())
    elif d.startswith("web_"):
        idx = d[4:]
        if idx in WEBSITES:
            name, url = WEBSITES[idx]
            tx(f'termux-open-url "{url}"')
            bot.send_message(cid, f"🌐 *Opened:* {name}",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🌐 More",  callback_data="websites"),
                    InlineKeyboardButton("🏠 Menu",  callback_data="menu"),
                ]]))
    elif d == "popapps":
        bot.send_message(cid, "📱 *POPULAR APPS*", parse_mode=ParseMode.MARKDOWN,
            reply_markup=build_popapps_kb())
    elif d.startswith("papp_"):
        idx = d[5:]
        if idx in POPULAR_APPS:
            name, pkg, act = POPULAR_APPS[idx]
            launch_app(pkg, act)
            bot.send_message(cid, f"📱 *Opening:* {name}", parse_mode=ParseMode.MARKDOWN,
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("📱 More Apps", callback_data="popapps"),
                    InlineKeyboardButton("🏠 Menu",      callback_data="menu"),
                ]]))
    elif d == "applist" or d.startswith("applist_pg_"):
        m = bot.send_message(cid, "📦 *Loading apps...*", parse_mode=ParseMode.MARKDOWN)
        pkgs = get_installed_apps()
        applist_cache.clear(); applist_cache.extend(pkgs)
        page = int(d.split("_pg_")[1]) if "_pg_" in d else 0
        m.delete()
        if not pkgs:
            bot.send_message(cid, "❌ *No apps found*", parse_mode=ParseMode.MARKDOWN); return
        bot.send_message(cid, f"📦 *ALL APPS ({len(pkgs)})* — Page {page+1}",
            parse_mode=ParseMode.MARKDOWN, reply_markup=build_applist_kb(pkgs, page))
    elif d.startswith("iapp_"):
        idx = int(d[5:])
        if 0 <= idx < len(applist_cache):
            pkg = applist_cache[idx]
            launch_app(pkg)
            bot.send_message(cid, f"📱 *Opening:* `{pkg}`", parse_mode=ParseMode.MARKDOWN,
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("📦 All Apps", callback_data="applist"),
                    InlineKeyboardButton("🏠 Menu",     callback_data="menu"),
                ]]))

# ══════════════════════════════════════════
#  📩  TEXT MESSAGE HANDLER
# ══════════════════════════════════════════
def msg_handler(update: Update, ctx: CallbackContext):
    global geofence_active, geofence_data, alert_battery_lvl
    if not auth(update): return
    uid  = update.effective_user.id
    text = update.message.text.strip()

    # Reply keyboard shortcuts
    rb_map = {
        "📊 Dashboard": cmd_dashboard,
        "📸 Camera":    cmd_photo,
        "📁 Files":     cmd_files,
        "🌐 Network":   cmd_nettools,
        "⚙️ Control":  lambda u, c: u.message.reply_text("⚙️", reply_markup=build_devctrl_kb()),
        "🚨 Alerts":    lambda u, c: u.message.reply_text("🚨", parse_mode=ParseMode.MARKDOWN, reply_markup=build_alerts_menu_kb()),
        "🤖 Schedule":  cmd_schedule,
        "📋 Menu":      lambda u, c: u.message.reply_text(
            MENU_TEXT.format(device=DEVICE_NAME, time=now_str(),
                             root="ON 🔴" if uid in root_mode_users else "OFF ⚪"),
            parse_mode=ParseMode.MARKDOWN, reply_markup=build_menu_kb()),
    }
    if text in rb_map:
        rb_map[text](update, ctx); return
    if text == "🖥️ Terminal":
        cmd_terminal(update, ctx); return

    # /exit in terminal mode
    if text.lower() in ['/exit', 'exit', 'quit']:
        if uid in terminal_mode:
            terminal_mode.discard(uid)
            update.message.reply_text("🖥️ *Terminal mode OFF*", parse_mode=ParseMode.MARKDOWN); return

    # ── TERMINAL MODE ──
    if uid in terminal_mode:
        if text.startswith('cd '):
            new_dir = text[3:].strip()
            if new_dir == '~': new_dir = TMP
            elif not new_dir.startswith('/'):
                new_dir = os.path.join(current_path.get(uid, TMP), new_dir)
            new_dir = os.path.normpath(new_dir)
            if os.path.isdir(new_dir):
                current_path[uid] = new_dir
                update.message.reply_text(f"📂 `{new_dir}`", parse_mode=ParseMode.MARKDOWN)
            else:
                update.message.reply_text(f"❌ *No such dir:* `{new_dir}`", parse_mode=ParseMode.MARKDOWN)
        else:
            threading.Thread(target=stream_command,
                args=(update.effective_chat.id, ctx.bot, text, uid), daemon=True).start()
        return

    # ── PENDING ACTIONS ──
    if uid not in pending: return
    action = pending.pop(uid)

    if action == "tts":
        tx(f'termux-tts-speak "{text}"')
        update.message.reply_text(f"🔊 *Speaking:* `{text}`", parse_mode=ParseMode.MARKDOWN)
    elif action == "clip_set":
        tx(f'termux-clipboard-set "{text}"')
        clipboard_hist.insert(0, text)
        if len(clipboard_hist) > 10: clipboard_hist.pop()
        update.message.reply_text(f"✅ *Clipboard set:* `{text}`", parse_mode=ParseMode.MARKDOWN)
    elif action == "sms_send":
        parts = text.split(' ', 1)
        if len(parts) == 2:
            tx(f'termux-sms-send -n "{parts[0]}" "{parts[1]}"')
            update.message.reply_text(f"✅ *SMS sent!*\n📱 `{parts[0]}`\n💬 `{parts[1]}`", parse_mode=ParseMode.MARKDOWN)
        else:
            update.message.reply_text("❌ *Format:* `+91XXXXXXXXXX message`", parse_mode=ParseMode.MARKDOWN)
    elif action == "toast":
        tx(f'termux-toast -g middle "{text}"')
        update.message.reply_text(f"✅ *Toast shown:* `{text}`", parse_mode=ParseMode.MARKDOWN)
    elif action == "notif":
        t, b = text.split('|', 1) if '|' in text else ("Bot", text)
        tx(f'termux-notification --title "{t.strip()}" --content "{b.strip()}" --priority high')
        update.message.reply_text("✅ *Notification sent!*", parse_mode=ParseMode.MARKDOWN)
    elif action == "brightness":
        try:
            lvl = max(0, min(255, int(text)))
            tx(f"termux-brightness {lvl}")
            update.message.reply_text(f"☀️ *Brightness: {lvl}/255*", parse_mode=ParseMode.MARKDOWN)
        except: update.message.reply_text("❌ *0-255 enter karo*", parse_mode=ParseMode.MARKDOWN)
    elif action == "openurl":
        tx(f'termux-open-url "{text}"')
        update.message.reply_text(f"🌐 *Opened:* `{text}`", parse_mode=ParseMode.MARKDOWN)
    elif action == "openapp":
        launch_app(text)
        update.message.reply_text(f"📱 *Launching:* `{text}`", parse_mode=ParseMode.MARKDOWN)
    elif action == "audio":
        try: secs = max(1, min(60, int(text)))
        except: secs = 10
        threading.Thread(target=record_audio, args=(update.effective_chat.id, ctx.bot, secs), daemon=True).start()
    elif action == "ping":
        threading.Thread(target=stream_command, args=(update.effective_chat.id, ctx.bot, f"ping -c 8 {text}"), daemon=True).start()
    elif action == "tracert":
        threading.Thread(target=stream_command, args=(update.effective_chat.id, ctx.bot, f"traceroute -m 15 {text}"), daemon=True).start()
    elif action == "nmap":
        threading.Thread(target=stream_command, args=(update.effective_chat.id, ctx.bot, f"nmap -sn --open {text}"), daemon=True).start()
    elif action == "portcheck":
        if ':' in text:
            host, port = text.rsplit(':', 1)
            result = tx(f"nc -zv {host} {port} 2>&1", timeout=10)
            status = "🟢 OPEN" if any(x in result.lower() for x in ['succeeded','open','connected']) else "🔴 CLOSED"
            update.message.reply_text(f"🔌 `{host}:{port}` → {status}\n```\n{result}\n```", parse_mode=ParseMode.MARKDOWN)
        else:
            update.message.reply_text("❌ *Format:* `host:port`", parse_mode=ParseMode.MARKDOWN)
    elif action == "kill_pid":
        result = tx(f"kill {text.strip()} 2>&1")
        update.message.reply_text(f"💀 *Kill {text.strip()}:* `{result or 'Signal sent'}`", parse_mode=ParseMode.MARKDOWN)
    elif action == "screenrec":
        try: secs = max(5, min(120, int(text)))
        except: secs = 30
        threading.Thread(target=do_screen_rec, args=(update.effective_chat.id, ctx.bot, secs), daemon=True).start()
    elif action == "note":
        with open(NOTES_FILE, 'a') as f: f.write(f"[{now_str()}] {text}\n")
        update.message.reply_text(f"📝 *Note saved!*\n`{text}`", parse_mode=ParseMode.MARKDOWN)
    elif action == "geofence":
        try:
            parts = text.split(',')
            lat, lon, radius = float(parts[0]), float(parts[1]), float(parts[2])
            geofence_data   = {"lat": lat, "lon": lon, "radius": radius, "chat_id": update.effective_chat.id}
            geofence_active = True
            update.message.reply_text(f"📍 *Geofence set!*\n`{lat}, {lon}` — `{radius}m`", parse_mode=ParseMode.MARKDOWN)
        except: update.message.reply_text("❌ *Format:* `lat,lon,radius`", parse_mode=ParseMode.MARKDOWN)
    elif action == "autoreply":
        if '|' in text:
            num, rep = text.split('|', 1)
            sms_autoreplies[num.strip()] = rep.strip()
            update.message.reply_text(f"✅ *Auto-reply set!*\n`{num.strip()}` → `{rep.strip()}`", parse_mode=ParseMode.MARKDOWN)
        else: update.message.reply_text("❌ *Format:* `number|reply`", parse_mode=ParseMode.MARKDOWN)
    elif action == "schedule":
        try:
            parts    = text.split('|')
            time_str = parts[0].strip()
            cmd_str  = parts[1].strip()
            desc     = parts[2].strip() if len(parts) > 2 else cmd_str[:30]
            h, m_val = map(int, time_str.split(':'))
            job_id   = f"job_{int(time.time())}"
            cid2     = update.effective_chat.id
            def make_job(jcmd, jcid):
                def run():
                    global _bot_ref
                    if _bot_ref:
                        threading.Thread(target=stream_command, args=(jcid, _bot_ref, jcmd), daemon=True).start()
                return run
            scheduler.add_job(make_job(cmd_str, cid2), 'cron', hour=h, minute=m_val, id=job_id)
            scheduled_jobs[job_id] = {'desc': desc, 'cmd': cmd_str, 'cron': f"{h:02d}:{m_val:02d}"}
            update.message.reply_text(f"✅ *Job scheduled!*\n⏰ `{time_str}` daily\n💻 `{cmd_str}`\n📝 `{desc}`",
                parse_mode=ParseMode.MARKDOWN, reply_markup=build_scheduler_kb())
        except Exception as e:
            update.message.reply_text(f"❌ *Format:* `HH:MM|cmd|desc`\nError: `{e}`", parse_mode=ParseMode.MARKDOWN)
    elif action.startswith("fm_confirm_del:"):
        path = action[15:]
        if text.strip().upper() == "YES":
            try:
                os.remove(path)
                update.message.reply_text(f"🗑️ *Deleted:* `{Path(path).name}`", parse_mode=ParseMode.MARKDOWN)
                threading.Thread(target=show_fm, args=(update.effective_chat.id, ctx.bot, str(Path(path).parent), uid), daemon=True).start()
            except Exception as e:
                update.message.reply_text(f"❌ *Delete failed:* `{e}`", parse_mode=ParseMode.MARKDOWN)
        else:
            update.message.reply_text("❌ *Cancelled*", parse_mode=ParseMode.MARKDOWN)
    elif action.startswith("fm_rename:"):
        old = action[10:]
        new_name = text.strip()
        if '/' in new_name:
            update.message.reply_text("❌ *No slashes in filename*", parse_mode=ParseMode.MARKDOWN); return
        new_path = os.path.join(str(Path(old).parent), new_name)
        try:
            os.rename(old, new_path)
            update.message.reply_text(f"✅ *Renamed!*\n`{Path(old).name}` → `{new_name}`", parse_mode=ParseMode.MARKDOWN)
        except Exception as e:
            update.message.reply_text(f"❌ *Rename failed:* `{e}`", parse_mode=ParseMode.MARKDOWN)
    elif action.startswith("fm_upload_to:"):
        update.message.reply_text("📤 *Send the FILE as a document attachment*", parse_mode=ParseMode.MARKDOWN)
        pending[uid] = action  # put back
    elif action == "notes_clear_confirm":
        if text.strip().upper() == "YES":
            if os.path.exists(NOTES_FILE): os.remove(NOTES_FILE)
            update.message.reply_text("🗑️ *All notes cleared*", parse_mode=ParseMode.MARKDOWN)
        else: update.message.reply_text("❌ *Cancelled*", parse_mode=ParseMode.MARKDOWN)
    elif action == "reboot_confirm":
        if text.strip().upper() == "REBOOT":
            update.message.reply_text("♻️ *Rebooting...*", parse_mode=ParseMode.MARKDOWN)
            time.sleep(1)
            tx("su -c 'reboot' 2>/dev/null || reboot 2>/dev/null")
        else: update.message.reply_text("❌ *Reboot cancelled*", parse_mode=ParseMode.MARKDOWN)

# ══════════════════════════════════════════
#  📎  FILE UPLOAD HANDLER
# ══════════════════════════════════════════
def file_handler(update: Update, ctx: CallbackContext):
    if not auth(update): return
    uid    = update.effective_user.id
    action = pending.get(uid, "")
    save_dir = action[13:] if action.startswith("fm_upload_to:") else TMP
    if action.startswith("fm_upload_to:"): pending.pop(uid, None)

    doc = update.message.document or (update.message.photo[-1] if update.message.photo else None)
    if not doc: return

    filename  = getattr(doc, 'file_name', None) or f"upload_{int(time.time())}"
    save_path = os.path.join(save_dir, filename)

    m = update.message.reply_text(f"⬇️ *Saving to device...*", parse_mode=ParseMode.MARKDOWN)
    try:
        ctx.bot.get_file(doc.file_id).download(save_path)
        sz = file_size_str(os.path.getsize(save_path))
        m.delete()
        update.message.reply_text(
            f"✅ *File saved!*\n📄 `{filename}`\n💾 `{sz}`\n📂 `{save_dir}`",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("📁 Open Folder", callback_data=f"fm_nav:{fm_key(save_dir)}"),
                InlineKeyboardButton("🏠 Menu",        callback_data="menu"),
            ]]))
    except Exception as e:
        m.delete()
        update.message.reply_text(f"❌ *Upload failed:* `{e}`", parse_mode=ParseMode.MARKDOWN)

# ══════════════════════════════════════════
#  🚀  MAIN
# ══════════════════════════════════════════
def main():
    global _bot_ref
    print("╔══════════════════════════════════════╗")
    print("║  VNM TERMUX ULTRA BOT v4.0  🔥       ║")
    print("╚══════════════════════════════════════╝")

    updater  = Updater(BOT_TOKEN, use_context=True)
    dp       = updater.dispatcher
    _bot_ref = updater.bot

    cmds = [
        ("start",      start),
        ("help",       cmd_help),
        ("dashboard",  cmd_dashboard),
        ("location",   cmd_location),
        ("battery",    cmd_battery),
        ("wifi",       cmd_wifi),
        ("photo",      cmd_photo),
        ("screenshot", cmd_screenshot),
        ("record",     cmd_record),
        ("sms",        cmd_sms),
        ("send",       cmd_send_sms),
        ("calllog",    cmd_calllog),
        ("contacts",   cmd_contacts),
        ("notifs",     cmd_notifs),
        ("notif",      cmd_send_notif),
        ("storage",    cmd_storage),
        ("sensors",    cmd_sensors),
        ("clipboard",  cmd_clipboard),
        ("clip",       cmd_clip_set),
        ("files",      cmd_files),
        ("speak",      cmd_speak),
        ("toast",      cmd_toast),
        ("vibrate",    cmd_vibrate),
        ("brightness", cmd_brightness),
        ("volume",     cmd_volume),
        ("openurl",    cmd_openurl),
        ("openapp",    cmd_openapp),
        ("alert_on",   cmd_alert_on),
        ("alert_off",  cmd_alert_off),
        ("run",        cmd_run),
        ("terminal",   cmd_terminal),
        ("exit",       cmd_exit),
        ("history",    cmd_history_cmd),
        ("alias",      cmd_alias),
        ("aliases",    cmd_aliases),
        ("root",       cmd_root),
        ("nettools",   cmd_nettools),
        ("ping",       cmd_ping),
        ("scan",       cmd_scan),
        ("sysmon",     cmd_sysmon),
        ("kill",       cmd_kill),
        ("torch",      cmd_torch),
        ("media",      cmd_media),
        ("note",       cmd_note),
        ("notes",      cmd_notes),
        ("schedule",   cmd_schedule),
    ]

    for name, fn in cmds:
        dp.add_handler(CommandHandler(name, fn))

    dp.add_handler(CallbackQueryHandler(cb_handler))
    dp.add_handler(MessageHandler(Filters.document | Filters.photo, file_handler))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, msg_handler))

    threading.Thread(target=alerts_bg_thread, daemon=True).start()

    print(f"✅ Bot ready!  Owner: {OWNER_ID}")
    print(f"📱 Device: {DEVICE_NAME}")
    print(f"🐍 psutil: {'✅' if HAS_PSUTIL else '❌  →  pip install psutil --break-system-packages'}")
    print("📡 Polling... (Ctrl+C to stop)\n")

    updater.start_polling(drop_pending_updates=True)
    updater.idle()

if __name__ == "__main__":
    main()
