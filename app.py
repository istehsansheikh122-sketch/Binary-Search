"""Binary Search Guide - Flask backend.

Frontend (character + animations) sirf *dikhata* hai.
Asal binary search ke steps yahan Python mein calculate hote hain
aur /api/solve JSON mein wapas jate hain.
"""
import time
from collections import defaultdict, deque

from flask import Flask, jsonify, render_template, request

import llm

llm.load_env_file()          # .env file ho to API keys wahan se parho
print(llm.describe())        # terminal mein dikhata hai ke key mili ya demo mode

app = Flask(__name__)

MIN_ITEMS = 2
MAX_ITEMS = 15          # screen par saaf dikhne ki limit
MAX_ABS_VALUE = 9999


def binary_search_steps(arr, target):
    """Sorted `arr` mein `target` dhoondo aur har step record karo."""
    low, high = 0, len(arr) - 1
    steps = []
    found_index = -1

    while low <= high:
        mid = (low + high) // 2
        value = arr[mid]

        if value == target:
            result = "found"
        elif value < target:
            result = "right"      # target bada hai -> right half mein dekho
        else:
            result = "left"       # target chhota hai -> left half mein dekho

        steps.append({
            "step": len(steps) + 1,
            "low": low,
            "high": high,
            "mid": mid,
            "value": value,
            "result": result,
        })

        if result == "found":
            found_index = mid
            break
        if result == "right":
            low = mid + 1
        else:
            high = mid - 1

    return steps, found_index



# Har character ka naam aur jins (f = larki / aurat, m = mard, b = ladka). Naam yahan badlein.
CHARACTER_NAMES = {
    "original": "Fairy Tale",
    "knight": "Bram",
    "arissa": "Nova",
    "boy": "Finn",
}
CHARACTER_GENDER = {"original": "f", "knight": "m", "arissa": "f", "boy": "b"}


@app.get("/")
def index():
    characters = []
    for character_id, name in CHARACTER_NAMES.items():
      gender = CHARACTER_GENDER.get(character_id, "f")
      characters.append((character_id, name, gender))
    return render_template("index.html", max_items=MAX_ITEMS, min_items=MIN_ITEMS, characters=characters)

# ---- chat (LLM agent) ----
RATE_LIMIT = 20           # ek IP se 1 minute mein itne messages
_hits = defaultdict(deque)


def _rate_limited(ip):
    now = time.time()
    q = _hits[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        return True
    q.append(now)
    return False

@app.post("/api/chat")
def chat():
    if _rate_limited(request.remote_addr or "?"):
        return jsonify(error="Bohat zyada messages. Thodi der baad try karein."), 429

    data = request.get_json(silent=True) or {}

    try:
        reply = llm.run_agent(
            message=data.get("message", ""),
            array=data.get("array", []),
            target=data.get("target"),
            lang=data.get("lang", "en"),
            name=CHARACTER_NAMES.get("Guide"),
        )
    except llm.LLMError as exc:
        return jsonify(error=str(exc)), 502

    return jsonify(reply=reply)

@app.post("/api/solve")
def solve():
    data = request.get_json(silent=True) or {}
    array = data.get("array")
    target = data.get("target")

    # input check
    if not isinstance(array, list) or len(array) == 0:
        return jsonify(error="Array bhejna zaroori hai."), 400
    if target is None or target == "":
        return jsonify(error="Target number bhi likhein."), 400

    # text ko integer mein badlo
    try:
        array = [int(x) for x in array]
        target = int(target)
    except (ValueError, TypeError):
        return jsonify(error="Sirf numbers likhein."), 400

    # binary search chalao
    sorted_arr = sorted(array)
    steps, index_found = binary_search_steps(sorted_arr, target)

    return jsonify(
        sorted=sorted_arr,
        target=target,
        steps=steps,
        found=index_found,
    )

if __name__ == "__main__":
    app.run(debug=True, port=5000)
