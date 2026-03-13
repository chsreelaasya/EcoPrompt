from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_bcrypt import Bcrypt
from flask_cors import CORS
import sqlite3, os, json, urllib.request, urllib.error, re
from datetime import datetime
from llmlingua import PromptCompressor
from carbon import calculate_carbon

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = "super_secret_key"
bcrypt = Bcrypt(app)
CORS(app)

PROMPTS_FILE = "prompts.json"


# ================= Database =================
def init_db():
    os.makedirs("instance", exist_ok=True)
    with sqlite3.connect("instance/users.db") as conn:
        conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
        ''')

init_db()


# ================= LLMLingua =================
compressor = PromptCompressor(
    model_name="microsoft/llmlingua-2-bert-base-multilingual-cased-meetingbank",
    device_map="cpu",
    use_llmlingua2=True,
    model_config={"trust_remote_code": True, "dtype": "float32"}
)


# ================= Utility =================
def load_prompts(user_email):

    if not os.path.exists(PROMPTS_FILE):
        return []

    with open(PROMPTS_FILE, "r") as f:
        all_data = json.load(f)

    if isinstance(all_data, list):
        all_data = {user_email: all_data}

    if not isinstance(all_data, dict):
        all_data = {}

    return all_data.get(user_email, [])


def save_prompt(user_email, original, compressed, tokens, energy, water):

    if not os.path.exists(PROMPTS_FILE):
        all_data = {}
    else:
        with open(PROMPTS_FILE, "r") as f:
            all_data = json.load(f)

    if isinstance(all_data, list):
        all_data = {user_email: all_data}

    if not isinstance(all_data, dict):
        all_data = {}

    if user_email not in all_data:
        all_data[user_email] = []

    # newest prompt first
    all_data[user_email].insert(0, {
        "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
        "original": original,
        "compressed": compressed,
        "origin_tokens": tokens["origin"],
        "compressed_tokens": tokens["compressed"],
        "energy": energy,
        "water": water,
        "timestamp": datetime.now().isoformat()
    })

    # keep only last 20 prompts
    all_data[user_email] = all_data[user_email][:20]

    with open(PROMPTS_FILE, "w") as f:
        json.dump(all_data, f, indent=2)


# ================= Routes =================

@app.route('/')
def home():
    if "user" in session:
        return redirect(url_for('dashboard'))
    return render_template('login.html')


@app.route('/signup', methods=['POST'])
def signup():

    email = request.form['email']
    password = bcrypt.generate_password_hash(request.form['password']).decode('utf-8')

    try:
        with sqlite3.connect("instance/users.db") as conn:
            conn.execute("INSERT INTO users (email,password) VALUES (?,?)",(email,password))
            conn.commit()

        session['user'] = email
        return redirect(url_for('dashboard'))

    except:
        return "⚠️ Email already exists."


@app.route('/login', methods=['POST'])
def login():

    email = request.form['email']
    password = request.form['password']

    with sqlite3.connect("instance/users.db") as conn:
        cur = conn.cursor()
        cur.execute("SELECT password FROM users WHERE email=?", (email,))
        row = cur.fetchone()

    if row and bcrypt.check_password_hash(row[0], password):
        session['user'] = email
        return redirect(url_for('dashboard'))

    return "❌ Invalid credentials."


@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('home'))


# ================= Dashboard =================
@app.route('/dashboard', methods=['GET','POST'])
def dashboard():

    if "user" not in session:
        return redirect(url_for('home'))

    compressed = None

    if request.method == "POST":

        prompt = request.form["prompt"]

        result = compressor.compress_prompt(prompt, rate=0.5)
        compressed_prompt = result["compressed_prompt"]

        origin_tokens = len(prompt.split())
        compressed_tokens = len(compressed_prompt.split())

        energy_before = round(origin_tokens * 0.002,3)
        energy_after = round(compressed_tokens * 0.002,3)
        energy_saved = round(energy_before - energy_after,3)

        water_before = round(origin_tokens * 0.001,3)
        water_after = round(compressed_tokens * 0.001,3)
        water_saved = round(water_before - water_after,3)

        compressed = {
            "original": prompt,
            "compressed_prompt": compressed_prompt,
            "origin_tokens": origin_tokens,
            "compressed_tokens": compressed_tokens,
            "energy_before": energy_before,
            "energy_after": energy_after,
            "energy_saved": energy_saved,
            "water_before": water_before,
            "water_after": water_after,
            "water_saved": water_saved
        }

        save_prompt(
            session["user"],
            prompt,
            compressed_prompt,
            {"origin": origin_tokens, "compressed": compressed_tokens},
            {"before": energy_before, "after": energy_after, "saved": energy_saved},
            {"before": water_before, "after": water_after, "saved": water_saved}
        )

    saved_prompts = load_prompts(session["user"])

    return render_template(
        'index.html',
        user=session["user"],
        compressed=compressed,
        saved_prompts=saved_prompts
    )


# ================= API HISTORY =================
@app.route('/api/history', methods=['GET'])
def get_history():

    if "user" not in session:
        return jsonify([]), 401

    try:
        saved_prompts = load_prompts(session["user"])
        return jsonify(saved_prompts)
    except Exception as e:
        print("History error:",e)
        return jsonify([])


@app.route('/api/history/delete', methods=['POST'])
def delete_history():
    if "user" not in session:
        return jsonify({"error": "Unauthorized"}), 401

    try:
        data = request.get_json(force=True)
        item_id = data.get('id')

        if not item_id:
            return jsonify({"error": "No ID provided"}), 400

        user_email = session["user"]
        
        if not os.path.exists(PROMPTS_FILE):
            return jsonify({"success": True})

        with open(PROMPTS_FILE, "r") as f:
            all_data = json.load(f)

        if user_email in all_data:
            # Filter out the item with matching ID or timestamp (fallback)
            all_data[user_email] = [
                item for item in all_data[user_email] 
                if str(item.get('id')) != str(item_id) and str(item.get('timestamp')) != str(item_id)
            ]
            
            with open(PROMPTS_FILE, "w") as f:
                json.dump(all_data, f, indent=2)

        return jsonify({"success": True})

    except Exception as e:
        print("Delete history error:", e)
        return jsonify({"error": str(e)}), 500


@app.route('/api/theme', methods=['GET', 'POST'])
def handle_theme():
    if "user" not in session:
        return jsonify({"theme": "light"}), 200

    user_email = session["user"]
    settings_file = "user_settings.json"

    if request.method == 'POST':
        try:
            data = request.get_json(force=True)
            theme = data.get('theme', 'light')
            
            all_settings = {}
            if os.path.exists(settings_file):
                with open(settings_file, "r") as f:
                    all_settings = json.load(f)
            
            all_settings[user_email] = {"theme": theme}
            
            with open(settings_file, "w") as f:
                json.dump(all_settings, f, indent=2)
            
            return jsonify({"success": True})
        except Exception as e:
            print("Theme save error:", e)
            return jsonify({"error": str(e)}), 500
    else:
        # GET
        try:
            if os.path.exists(settings_file):
                with open(settings_file, "r") as f:
                    all_settings = json.load(f)
                return jsonify(all_settings.get(user_email, {"theme": "light"}))
        except Exception as e:
            print("Theme load error:", e)
        
        return jsonify({"theme": "light"})


# ================= PROMPT OPTIMIZER API =================
@app.route('/optimize', methods=['POST'])
def optimize():

    try:

        data = request.get_json(force=True)
        text = data.get('text','').strip()

        if not text:
            return jsonify({"error":"Empty input"}),400

        result = compressor.compress_prompt(text, rate=0.5)
        optimized = result.get('compressed_prompt','')

        original_tokens = len(text.split())
        compressed_tokens = len(optimized.split())

        energy_saved = round((original_tokens-compressed_tokens)*0.0002,4)
        water_saved = round((original_tokens-compressed_tokens)*0.0001,4)

        return jsonify({
            "compressed_prompt": optimized,
            "origin_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "energy_saved": energy_saved,
            "water_saved": water_saved
        })

    except Exception as e:
        print("Error in /optimize:",e)
        return jsonify({"error":"Server error"}),500


# ================= WEBSITE SUSTAINABILITY CHECK =================
@app.route('/api/sustainability', methods=['POST'])
def calculate_sustainability():

    try:

        data = request.get_json(force=True)
        url = data.get('url','').strip()

        if not url:
            return jsonify({"error":"Empty URL"}),400

        if not url.startswith('http'):
            url = 'https://' + url

        req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})

        with urllib.request.urlopen(req,timeout=10) as response:
            html = response.read().decode('utf-8',errors='ignore')

        html_size_kb = len(html)/1024

        img_count = len(re.findall(r'<img\s+[^>]*src=', html, re.IGNORECASE))
        script_count = len(re.findall(r'<script\s+[^>]*src=', html, re.IGNORECASE))
        css_count = len(re.findall(r'<link\s+[^>]*rel=["\']stylesheet["\']', html, re.IGNORECASE))

        estimated_total_kb = html_size_kb + (img_count*800) + (script_count*50) + (css_count*30)

        estimated_bytes = estimated_total_kb * 1024

        score = max(0,min(100,int(100 - (estimated_total_kb/(4000/100)))))

        return jsonify({
            "score":score,
            "estimated_bytes":estimated_bytes,
            "html_size_kb":round(html_size_kb,1),
            "img_count":img_count,
            "script_count":script_count
        })

    except Exception as e:
        print("Sustainability error:",e)
        return jsonify({"error":"Server error"}),500


# ================= CARBON API =================
@app.route("/carbon", methods=["POST"])
def carbon():

    try:

        data = request.get_json(force=True)

        if not data:
            return jsonify({"error":"No data received"}),400

        result = calculate_carbon(data)

        return jsonify(result)

    except Exception as e:
        print("Carbon error:",e)
        return jsonify({"error":"Carbon calculation failed"}),500


# ================= Run App =================
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)