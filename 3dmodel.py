import json
import os
import struct

from flask import Blueprint, jsonify, abort

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(BASE_DIR, "static", "models")

# Har character: (naam, gender, model file)
CHARACTERS = {
    "original": ("Fairy Tale", "f", "character.glb"),
    "knight": ("Bram", "m", "knight.fbx"),
    "arissa": ("Nova", "f", "arissa.fbx"),
    "boy": ("Finn", "b", "boy.fbx"),
}

# Animations is file ke andar hain
ANIMATION_FILE = "character.glb"


# ---------- 1. GLB file padhna ----------
def read_glb(path):
    """GLB file ke andar ka JSON hissa padhta hai (jisme animations ke naam hote hain).

    GLB ki banawat: 12 byte header, phir pehla chunk JSON hota hai.
    """
    with open(path, "rb") as f:
        magic = struct.unpack("<4sII", f.read(12))
        if magic != b"glTF":
            raise ValueError("Yeh GLB file nahi hai")

        chunk_length = struct.unpack("<II", f.read(8))
        return json.loads(f.read(chunk_length))


def animation_names():
    """character.glb ke andar ki saari animations ke naam."""
    path = os.path.join(MODELS_DIR, ANIMATION_FILE)
    if not os.path.isfile(path):
        return []

    data = read_glb(path)
    return [a.get("name", f"animation_{i}") for i, a in enumerate(data.get("animations", []))]


# ---------- 2. Model load ----------
def load_model(key):
    """Character ka model load karta hai aur uski info deta hai.
    Character ya file na mile to None."""
    if key not in CHARACTERS:
        return None

    name, gender, filename = CHARACTERS[key]
    path = os.path.join(MODELS_DIR, filename)

    if not os.path.isfile(path):
        return None

    return {
        "key": key,
        "name": name,
        "gender": gender,
        "model_url": f"/model-file/{filename}",
        "animation_url": f"/model-file/{ANIMATION_FILE}",
        "size_kb": round(os.path.getsize(path) / 1024),
    }


def list_characters():
    """Saare characters ki list (frontend ke selector ke liye)."""
    return [load_model(key) for key in CHARACTERS if load_model(key)]


# ---------- 3. Har animation ka apna function ----------
def find_animation(keyword):
    """Animations mein se woh dhoondta hai jiske naam mein keyword ho.
    Jaise 'walk' dhoondne par 'Walking' ya 'mixamo.com_walk' mil jayegi."""
    for name in animation_names():
        if keyword.lower() in name.lower():
            return {"name": keyword, "clip": name}
    return None


def walk():
    return find_animation("walk")


def wave():
    return find_animation("wav")


def dance():
    return find_animation("danc")


def pick():
    return find_animation("pick")


# Naam se function dhoondne ke liye
ANIMATIONS = {
    "walk": walk,
    "wave": wave,
    "dance": dance,
    "pick": pick,
}


# ---------- 4. Flask routes ----------
model_bp = Blueprint("model_3d", __name__)



@model_bp.get("/api/model/<key>")
def model_api(key):
    """Ek character load karke uski info JSON mein."""
    model = load_model(key)
    if model is None:
        abort(404)
    return jsonify(model)


@model_bp.get("/api/animation/<name>")
def animation_api(name):
    """Naam ke hisaab se wala animation function chalata hai    ."""
    func = ANIMATIONS.get(name)
    if func is None:
        abort(404)

    result = func()
    if result is None:
        abort(404)
    return jsonify(result)
