import telebot, json, os, threading, time, requests, logging
from flask import Flask, request, jsonify, send_from_directory

# --- Config ---
BOT_TOKEN = os.environ.get("BOT_TOKEN")
ADMIN_ID = 6673230697 # သင်၏ Telegram ID
bot = telebot.TeleBot(BOT_TOKEN)
app = Flask(__name__, static_folder='.')
DB_FILE = "user_database.json"

def load_db():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f: return json.load(f)
    return {}

def save_db(data):
    with open(DB_FILE, "w", encoding="utf-8") as f: json.dump(data, f, indent=4)

# --- Web Routes ---
@app.route('/')
def index(): return send_from_directory('.', 'index.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    db = load_db()
    for uid, u in db.items():
        if u.get('email') == data['email'] and u.get('password') == data['password']:
            return jsonify({"status": "success", "user": u})
    return jsonify({"status": "fail"})

@app.route('/api/add-coin', methods=['POST'])
def add_coin():
    data = request.json
    db = load_db()
    for uid, u in db.items():
        if u.get('email') == data['email']:
            u['coin'] = u.get('coin', 0) + 30
            save_db(db)
            return jsonify({"status": "success", "new_coin": u['coin']})
    return jsonify({"status": "fail"})

# --- Keep-Alive / Flask Run ---
def run_flask():
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))

def ping_self():
    url = os.environ.get("RENDER_EXTERNAL_URL")
    while True:
        try:
            if url: requests.get(f"{url}/")
        except: pass
        time.sleep(300)

# --- Bot Commands ---
@bot.message_handler(commands=['users'])
def list_users(message):
    if message.from_user.id != ADMIN_ID: return
    db = load_db()
    bot.reply_to(message, f"👥 စုစုပေါင်း User: {len(db)}")

if __name__ == "__main__":
    # Flask server ကို background thread မှာ run[span_2](start_span)[span_2](end_span)
    flask_thread = threading.Thread(target=run_flask)
    flask_thread.daemon = True
    flask_thread.start()
    print("✅ Flask server started")

    # Self-ping ကို background thread မှာ run[span_3](start_span)[span_3](end_span)
    ping_thread = threading.Thread(target=ping_self)
    ping_thread.daemon = True
    ping_thread.start()
    print("✅ Self-ping system started")

    print("🤖 Bot is now running...")

    while True:
        try:
            bot.remove_webhook()
            bot.infinity_polling(timeout=60, long_polling_timeout=30)
        except Exception as e:
            time.sleep(5)
           
