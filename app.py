import os
import re
import sys
import time
import socket
import logging
import threading
from datetime import datetime
from urllib.parse import quote

from flask import Flask, render_template, request, send_from_directory

# =====================================================
#  ✏️  सिर्फ़ यही हिस्सा बदलना है
# =====================================================
HER_NAME = "Priya"
YOUR_NAME = "Rahul"

LETTER = [
    "तुमसे मिलने के बाद मेरी ज़िंदगी में एक अलग ही रंग आ गया है।",
    "तुम्हारी हँसी मेरे पूरे दिन की थकान मिटा देती है।",
    "तुम्हारे साथ बिताया हर पल मेरे लिए सबसे खास है।",
    "और आज मैं अपने दिल की बात कहने की हिम्मत जुटा रहा हूँ...",
]

QUESTION = "क्या तुम मेरी Girlfriend बनोगी?"

YES_TITLE = "{her} ने हाँ कह दिया!"
YES_LINES = [
    "आज से मैं दुनिया का सबसे खुशनसीब इंसान हूँ।",
    "वादा है, हर कदम पर तुम्हारा साथ दूँगा। I love you! 💕",
]

PHOTO_CAPTIONS = {
    # "1.jpg": "हमारी पहली मुलाकात ☕",
}

PORT = 5050
# =====================================================


BASE = os.path.dirname(os.path.abspath(__file__))

# 🔥 बदलाव: अब photos सीधे project folder में (static के अंदर नहीं)
PHOTO_DIR = os.path.join(BASE, "photos")
MUSIC_FILE = os.path.join(BASE, "photos", "music.mp3")

LOG_FILE = os.path.join(BASE, "answers.log")
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".gif")

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
os.system("")

C = {
    "g": "\033[92m", "r": "\033[91m", "y": "\033[93m", "p": "\033[95m",
    "c": "\033[96m", "d": "\033[90m", "b": "\033[1m", "e": "\033[0m",
}

app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
logging.getLogger("werkzeug").setLevel(logging.ERROR)
try:
    import flask.cli
    flask.cli.show_server_banner = lambda *a, **k: None
except Exception:
    pass

state = {"start": None, "q_time": None}

chat_messages = []
chat_lock = threading.Lock()


def stamp():
    return datetime.now().strftime("%H:%M:%S")


def say(color, text):
    print(f"{C['d']}[{stamp()}]{C['e']} {C[color]}{text}{C['e']}", flush=True)


def natural_key(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def find_photos():
    if not os.path.isdir(PHOTO_DIR):
        return []
    names = sorted(
        (f for f in os.listdir(PHOTO_DIR) if f.lower().endswith(IMG_EXT)),
        key=natural_key,
    )
    return [
        # 🔥 बदलाव: अब /photos/... वाला URL
        {"src": "/photos/" + quote(n), "caption": PHOTO_CAPTIONS.get(n, "")}
        for n in names
    ]


def lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except Exception:
        return None
    finally:
        s.close()


def log_file(event, n):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}\t{event}\t{n}\n")
    except Exception:
        pass


@app.after_request
def no_cache(resp):
    if not request.path.startswith("/photos/"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


@app.route("/")
def index():
    state["start"] = time.time()
    state["q_time"] = None
    say("p", f"👀 {HER_NAME} ने वेबसाइट खोली")
    log_file("open", 0)
    cfg = {
        "her": HER_NAME,
        "you": YOUR_NAME,
        "letter": LETTER,
        "question": QUESTION,
        "yesTitle": YES_TITLE.replace("{her}", HER_NAME),
        "yesLines": YES_LINES,
        "photos": find_photos(),
        "music": os.path.exists(MUSIC_FILE),
    }
    return render_template("index.html", cfg=cfg)


@app.route("/favicon.ico")
def favicon():
    return ("", 204)


# 🔥 नया route: photos फ़ोल्डर से सीधे images serve करने के लिए
@app.route("/photos/<path:filename>")
def photos(filename):
    return send_from_directory(PHOTO_DIR, filename)


@app.route("/event")
def event():
    e = request.args.get("e", "")
    n = request.args.get("n", 0, type=int)
    t = request.args.get("t", 0, type=int)
    elapsed = int(time.time() - state["start"]) if state["start"] else 0

    if e == "envelope":
        say("p", f"💌 {HER_NAME} ने लिफ़ाफ़ा खोला")
    elif e == "line":
        say("d", f"📖 खत की लाइन {n}/{t} पढ़ी")
    elif e == "photos":
        say("p", "📸 हमारी यादें (फ़ोटो) देख रही है")
    elif e == "question":
        state["q_time"] = time.time()
        say("y", f"❓ सवाल सामने आ गया... अब जवाब का इंतज़ार है ({elapsed} सेकंड बाद)")
    elif e == "no":
        say("r", f"💔 NO की कोशिश #{n}   (बटन भाग गया 😄)")
    elif e == "yes":
        took = int(time.time() - state["q_time"]) if state["q_time"] else elapsed
        line = "=" * 60
        print(f"\n{C['g']}{C['b']}{line}")
        print(f"   💖💖   [{stamp()}]  {HER_NAME} ने YES बोल दिया!!!   🎉🎉")
        print(f"   'नहीं' पकड़ने की कोशिशें          : {n}")
        print(f"   सवाल देखने के बाद जवाब में लगा समय : {took} सेकंड")
        print(f"{line}{C['e']}\a\n", flush=True)

    log_file(e, n)
    return ("", 204)


@app.route("/chat/send", methods=["POST"])
def chat_send():
    data = request.get_json(silent=True) or {}
    sender = data.get("from", "").strip().lower()
    text = (data.get("text") or "").strip()
    if sender not in ("rahul", "priya") or not text:
        return {"ok": False}, 400
    if len(text) > 500:
        text = text[:500]
    with chat_lock:
        chat_messages.append({
            "from": sender,
            "text": text,
            "time": datetime.now().strftime("%H:%M"),
        })
        if len(chat_messages) > 200:
            del chat_messages[:-200]
    say("c", f"💬 {sender}: {text[:40]}")
    log_file(f"chat_{sender}", len(chat_messages))
    return {"ok": True}


@app.route("/chat/messages")
def chat_messages_api():
    since = request.args.get("since", 0, type=int)
    with chat_lock:
        msgs = chat_messages[since:]
        total = len(chat_messages)
    return {"messages": msgs, "total": total}


if __name__ == "__main__":
    ip = lan_ip()
    print(f"\n{C['y']}{C['b']}💌  प्रपोज़ल वेबसाइट चालू है!{C['e']}")
    print(f"{C['y']}    इस कंप्यूटर पर खोलें : http://127.0.0.1:{PORT}{C['e']}")
    if ip:
        print(f"{C['y']}    फ़ोन पर खोलें (वही Wi-Fi) : http://{ip}:{PORT}{C['e']}")
    print(f"{C['y']}    उसका हर जवाब नीचे इसी जगह दिखेगा... (बंद करने के लिए Ctrl+C){C['e']}\n", flush=True)
    app.run(host="0.0.0.0", port=PORT, debug=False, threaded=True)