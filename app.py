"""Flask backend: frontend display karta hai, search yahan hoti hai."""

from flask import Flask, jsonify, render_template, request  # Flask aur JSON tools
import llm  # AI agent ka module
from llm import binary_search_steps  # Binary search function

llm.load_env_file()  # .env se API key load karta hai

app = Flask(__name__)  # Flask app banata hai

MIN_ITEMS = 2  # Minimum array size
MAX_ITEMS = 15  # Maximum array size





def binary_search_steps(arr, target):  # Binary search ke steps nikalta hai
    """Binary search ke tamam steps record karta hai."""  # Function ka introduction

    low, high = 0, len(arr) - 1  # Search ki starting aur ending index set karta hai
    steps = []  # Search ke steps save karne ke liye empty list banata hai
    found_index = -1  # Target na milne ki default value rakhta hai

    while low <= high:  # Jab tak search range baqi hai loop chalata hai
        mid = (low + high) // 2  # Middle index nikalta hai
        value = arr[mid]  # Middle index ki value leta hai

        if value == target:  # Check karta hai target mil gaya hai
            result = "found"  # Target milne ka result set karta hai
        elif value < target:  # Check karta hai target middle value se bara hai
            result = "right"  # Right half mein search karne ka result set karta hai
        else:  # Agar target middle value se chhota hai
            result = "left"  # Left half mein search karne ka result set karta hai

        steps.append({  # Current search step dictionary mein save karta hai
            "step": len(steps) + 1,  # Step number set karta hai
            "low": low,  # Starting index save karta hai
            "high": high,  # Ending index save karta hai
            "mid": mid,  # Middle index save karta hai
            "value": value,  # Middle element ki value save karta hai
            "result": result,  # Search ka result save karta hai
        })  # Current step save karne ka kaam khatam

        if result == "found":  # Check karta hai target mil gaya hai
            found_index = mid  # Target ka index save karta hai
            break  # Search loop ko khatam karta hai

        if result == "right":  # Check karta hai right side mein jana hai
            low = mid + 1  # Search ko middle ke right se start karta hai
        else:  # Agar left side mein jana hai
            high = mid - 1  # Search ko middle ke left tak limit karta hai

    return steps, found_index  # Search ke steps aur target ka index return karta hai










CHARACTERS = {  # Characters ke naam aur gender
    "original": ("Fairy Tale", "f"),  # Original character
    "knight": ("Bram", "m"),  # Knight character
    "arissa": ("Nova", "f"),  # Arissa character
    "boy": ("Finn", "b"),  # Boy character
}  # Character list khatam


@app.get("/")  # Main page ka route
def index():  # Main page ka function
    characters = [(key, *value) for key, value in CHARACTERS.items()]  # Character list banata hai

    return render_template(  # HTML page display karta hai
        "index.html",  # HTML file ka naam
        max_items=MAX_ITEMS,  # Maximum array size bhejta hai
        min_items=MIN_ITEMS,  # Minimum array size bhejta hai
        characters=characters,  # Characters ki list bhejta hai
    )  # Page display karne ka kaam khatam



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






@app.post("/api/solve")  # Binary search API ka route
def solve():  # Search ka function
    data = request.get_json(silent=True) or {}  # Frontend se JSON data leta hai
    array, target = data.get("array"), data.get("target")  # Array aur target leta hai

    if not isinstance(array, list) or not array:  # Check karta hai array list hai
        return jsonify(error="Array bhejna zaroori hai."), 400  # Array ka error bhejta hai

    if target is None or target == "":  # Check karta hai target diya gaya hai
        return jsonify(error="Target number bhi likhein."), 400  # Target ka error bhejta hai

    try:  # Number conversion mein error check karta hai
        array = [int(x) for x in array]  # Array values ko integers banata hai
        target = int(target)  # Target ko integer banata hai
    except (ValueError, TypeError):  # Ghalat number input pakarta hai
        return jsonify(error="Sirf numbers likhein."), 400  # Number error bhejta hai

    sorted_arr = sorted(array)  # Array ko sort karta hai
    steps, found = binary_search_steps(sorted_arr, target)  # Binary search chalata hai

    return jsonify(  # Search ka result JSON mein bhejta hai
        sorted=sorted_arr,  # Sorted array bhejta hai
        target=target,  # Target bhejta hai
        steps=steps,  # Search ke steps bhejta hai
        found=found,  # Batata hai target mila ya nahi
    )  # Result bhejne ka kaam khatam

if __name__ == "__main__":  # Check karta hai file direct run hui
    app.run(debug=True, port=5000)  # Server port 5000 par chalata hai