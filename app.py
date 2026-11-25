"""Binary Search Guide - Flask backend.
Frontend sirf display karta hai, asal binary search yahan hoti hai.
"""

from flask import Flask, jsonify, render_template, request
import llm

llm.load_env_file()  # .env file se API key load karta hai

app = Flask(__name__)  # Flask application banata hai

MIN_ITEMS = 2  # Minimum array size
MAX_ITEMS = 15  # Maximum array size


# Characters ke naam aur gender
CHARACTERS = {
    "original": ("Fairy Tale", "f"),
    "knight": ("Bram", "m"),
    "arissa": ("Nova", "f"),
    "boy": ("Finn", "b"),
}


@app.get("/")
def index():
    # Website ka main page open karta hai
    characters = [(key, *value) for key, value in CHARACTERS.items()]
    return render_template(
        "index.html",
        max_items=MAX_ITEMS,
        min_items=MIN_ITEMS,
        characters=characters,
    )



@app.post("/api/chat")
def chat():
    # AI chatbot ka endpoint
    data = request.get_json(silent=True) or {}  # User ka JSON data leta hai

    try:
        reply = llm.run_agent(
            message=data.get("message", ""),
            array=data.get("array", []),
            target=data.get("target"),
            lang=data.get("lang", "en"),
            name="Guide",
        )  # AI agent se jawab leta hai

    except llm.LLMError as exc:
        return jsonify(error=str(exc)), 502  # AI error return karta hai

    return jsonify(reply=reply)  # AI ka jawab JSON mein bhejta hai


@app.post("/api/solve")
def solve():
    # Binary search ka endpoint
    data = request.get_json(silent=True) or {}
    array, target = data.get("array"), data.get("target")

    if not isinstance(array, list) or not array:
        return jsonify(error="Array bhejna zaroori hai."), 400

    if target is None or target == "":
        return jsonify(error="Target number bhi likhein."), 400

    try:
        array = [int(x) for x in array]  # Array ko integers mein convert karta hai
        target = int(target)  # Target ko integer banata hai
    except (ValueError, TypeError):
        return jsonify(error="Sirf numbers likhein."), 400

    sorted_arr = sorted(array)  # Array ko sort karta hai
    steps, found = binary_search_steps(sorted_arr, target)  # Search chalata hai

    return jsonify(
        sorted=sorted_arr,
        target=target,
        steps=steps,
        found=found,
    )  # Search ka result JSON mein return karta hai


if __name__ == "__main__":
    app.run(debug=True, port=5000)  # Flask server port 5000 par chalao
