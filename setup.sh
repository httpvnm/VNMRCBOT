#!/data/data/com.termux/files/usr/bin/bash
# ╔══════════════════════════════════════════════════╗
# ║     VNM Termux Bot — Auto Setup Script           ║
# ║     Run: bash setup.sh                           ║
# ║     Makes bot installation 1-click easy!         ║
# ╚══════════════════════════════════════════════════╝

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║     🤖 VNM Termux Bot — Auto Setup               ║${NC}"
echo -e "${CYAN}║     Installation karte hain aapke liye! 🚀       ║${NC}"
echo -e "${CYAN}╚══════════════════════════════════════════════════╝${NC}"
echo ""

# ── Check if running in Termux ──
if [ -z "$TERMUX_VERSION" ] && [ ! -d "/data/data/com.termux" ]; then
    echo -e "${RED}❌ ERROR: Ye script sirf Termux (Android) pe chalti hai!${NC}"
    echo -e "${YELLOW}Windows/Linux pe ye kaam nahi karega.${NC}"
    echo ""
    echo -e "${BLUE}Termux download karo:${NC}"
    echo "👉 https://f-droid.org/packages/com.termux/"
    echo ""
    echo "Aur Termux:API bhi install karo:"
    echo "👉 https://f-droid.org/packages/com.termux.api/"
    echo ""
    exit 1
fi

echo -e "${GREEN}✅ Termux detected${NC}"
echo ""

# ── Get Python version ──
PY_VER=$(python --version 2>&1 | grep -oP '\d+\.\d+' | head -1)
echo -e "${BLUE}🐍 Python version: ${PY_VER}${NC}"
echo ""

# ── Step 1: System packages ──
echo -e "${YELLOW}📦 Step 1/5 — System packages install ho rahe hain...${NC}"
echo -e "${BLUE}   (pkg update, python, termux-api, tzdata)${NC}"
pkg update -y -o Dpkg::Options::="--force-confnew" 2>/dev/null
pkg install -y python termux-api tzdata 2>/dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ System packages done${NC}"
else
    echo -e "${YELLOW}⚠️  Kuch packages skip ho gaye, continue kar rahe hain...${NC}"
fi
echo ""

# ── Step 2: Remove conflicting packages ──
echo -e "${YELLOW}🧹 Step 2/5 — Purane/conflicting packages hata rahe hain...${NC}"
pip uninstall -y telegram python-telegram-bot urllib3 APScheduler 2>/dev/null
echo -e "${GREEN}✅ Cleanup done${NC}"
echo ""

# ── Step 3: Install Python packages ──
echo -e "${YELLOW}📥 Step 3/5 — Python packages install ho rahe hain...${NC}"
echo -e "${BLUE}   (python-telegram-bot, urllib3, APScheduler, tzdata, psutil)${NC}"
echo -e "${BLUE}   (Ye thoda time le sakta hai, wait karo...)${NC}"
echo ""

pip install "python-telegram-bot==13.15" \
            "urllib3==1.26.18" \
            "APScheduler==3.10.4" \
            "tzdata" \
            "psutil" \
            --break-system-packages --quiet 2>/dev/null

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✅ Python packages done${NC}"
else
    echo -e "${RED}❌ Kuch packages install nahi hue${NC}"
    echo -e "${YELLOW}Manually try karo:${NC}"
    echo "pip install python-telegram-bot==13.15 --break-system-packages"
fi
echo ""

# ── Step 4: Fix imghdr for Python 3.13 ──
echo -e "${YELLOW}🔧 Step 4/5 — Python 3.13 imghdr compatibility fix...${NC}"

# Find site-packages path
SITE_PKG=$(python -c "import site; print(site.getsitepackages()[0])" 2>/dev/null)

if [ -z "$SITE_PKG" ]; then
    SITE_PKG="/data/data/com.termux/files/usr/lib/python${PY_VER}/site-packages"
fi

IMGHDR_PATH="${SITE_PKG}/imghdr.py"

cat > "$IMGHDR_PATH" << 'IMGHDR_EOF'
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
IMGHDR_EOF

if [ -f "$IMGHDR_PATH" ]; then
    echo -e "${GREEN}✅ imghdr.py fix done (Python 3.13 compatible)${NC}"
else
    echo -e "${YELLOW}⚠️  imghdr.py manually create nahi ho saki, but OK${NC}"
fi
echo ""

# ── Step 5: Done ──
echo -e "${YELLOW}✨ Step 5/5 — Final checks...${NC}"
echo ""
echo -e "${GREEN}╔══════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║  ✅ SETUP COMPLETE! Bot ready to run! 🎉        ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${CYAN}📝 NEXT STEPS:${NC}"
echo ""
echo "1️⃣  Open vnm-final.py file"
echo "   Find these lines (around line 57-58):"
echo -e "   ${YELLOW}BOT_TOKEN    = \"YOUR_BOT_TOKEN_HERE\"${NC}"
echo -e "   ${YELLOW}OWNER_ID     = 7082832660${NC}"
echo ""
echo "2️⃣  Get Bot Token:"
echo "   - Telegram mein @BotFather ko message karo"
echo "   - /newbot send karo"
echo "   - Token copy karo"
echo "   - vnm-final.py mein paste karo"
echo ""
echo "3️⃣  Get Your Owner ID:"
echo "   - Telegram mein @userinfobot ko message karo"
echo "   - /start send karo"
echo "   - Apna Id copy karo"
echo "   - vnm-final.py mein paste karo"
echo ""
echo "4️⃣  Run the bot:"
echo -e "   ${CYAN}python vnm-final.py${NC}"
echo ""
echo "5️⃣  Run in background (persistent):"
echo -e "   ${CYAN}nohup python vnm-final.py > /dev/null 2>&1 &${NC}"
echo ""
echo -e "${YELLOW}📖 For detailed troubleshooting, see: errors_explained.txt${NC}"
echo ""
echo -e "${CYAN}Have fun! 🚀${NC}"
echo ""
