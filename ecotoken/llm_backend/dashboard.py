from flask import Flask, render_template, request
from app import compressor

app = Flask(__name__)
from flask_cors import CORS
CORS(app)

@app.route("/", methods=["GET", "POST"])
def home():
    compressed = None
    if request.method == "POST":
        prompt = request.form["prompt"]

        # Compress the prompt using LLMLingua-2
        compressed_data = compressor.compress_prompt(prompt)

        origin_tokens = compressed_data["origin_tokens"]
        compressed_tokens = compressed_data["compressed_tokens"]
        ratio = compressed_data["ratio"]

        # ✅ Eco-metrics (example approximations)
        electricity_per_token = 0.0005  # watt-hours per token
        water_per_token = 0.0008        # liters per token

        energy_before = origin_tokens * electricity_per_token
        energy_after = compressed_tokens * electricity_per_token
        water_before = origin_tokens * water_per_token
        water_after = compressed_tokens * water_per_token

        compressed = {
            "compressed_prompt": compressed_data["compressed_prompt"],
            "origin_tokens": origin_tokens,
            "compressed_tokens": compressed_tokens,
            "ratio": ratio,
            "energy_before": round(energy_before, 4),
            "energy_after": round(energy_after, 4),
            "water_before": round(water_before, 4),
            "water_after": round(water_after, 4),
            "energy_saved": round(energy_before - energy_after, 4),
            "water_saved": round(water_before - water_after, 4),
        }

    return render_template("index.html", compressed=compressed)
from flask import jsonify

@app.route("/compress", methods=["POST"])
def compress_prompt_api():
    data = request.get_json()
    prompt = data.get("prompt", "")
    if not prompt:
        return jsonify({"error": "Prompt missing"}), 400

    compressed_data = compressor.compress_prompt(prompt)
    return jsonify({
        "compressed_prompt": compressed_data["compressed_prompt"],
        "origin_tokens": compressed_data["origin_tokens"],
        "compressed_tokens": compressed_data["compressed_tokens"],
        "ratio": compressed_data["ratio"]
    })

if __name__ == "__main__":
    app.run(debug=True)
