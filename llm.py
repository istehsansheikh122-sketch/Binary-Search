import os
import re
import json
from dotenv import load_dotenv
from app import binary_search_steps
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()   # .env file se OPENROUTER_API_KEY parh leta hai

HISTORY = []   # saari baat-cheet yahan jama hoti hai


def add_to_history(role, text):
    HISTORY.append({"role": role, "text": text})

def get_state(array, target):
    """Binary search ki poori halat ek dictionary mein banao."""
    arr = sorted(array)
    steps, found_index = binary_search_steps(arr, target)

    return {
        "sorted": arr,
        "target": target,
        "steps": steps,
        "found": found_index,
    }


def run_agent(message, array, target, lang, name="Guide"):
    """Return: reply_text"""

    # ---------- step 1: key aur model ----------
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        print ("OPENROUTER_API_KEY nahi mili. .env file mein likho.")

    model = ChatOpenAI(
        model=os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-120b:free"),
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        temperature=0.5,
        max_tokens=400,
        top_p=0.9,
    )

    # ---------- step 2: state aur prompt ----------
    state = get_state(array, target)

    language = "Roman Urdu (Urdu angrezi huroof mein)" if lang == "ur" else "simple, friendly English"

    system_text = f"""You are {name}, the friendly on-screen guide of a Binary Search teaching demo.
A student is watching you find a number in a sorted array using binary search.
Now the student asks you questions.

LANGUAGE: reply only in {language}.
STYLE: your reply is spoken aloud, so keep it SHORT (1-3 sentences, under 45 words).
No markdown, no bullet points, no emojis. Use concrete numbers from the state below.
If the question is unrelated to binary search, politely steer back in one sentence.

CURRENT STATE (JSON):
- sorted: the sorted array
- target: the number being searched
- steps: ALL binary search steps (low, high, mid, value, result)
- done: how many steps are completed so far
- found: whether the target was found

{json.dumps(state, indent=2)}"""

    # purani baat-cheet (sirf aakhri 10 messages)
    chat_history = []
    for h in HISTORY[-10:]:
        if h.get("role") == "assistant":
            chat_history.append(AIMessage(h["text"]))
        else:
            chat_history.append(HumanMessage(h["text"]))

    prompt = ChatPromptTemplate.from_messages([
        ("system", "{system}"),               # variable isliye taake JSON ke { } na toote
        MessagesPlaceholder("history"),
        ("user", "{message}"),
    ])

    # ---------- step 3: chain chalao ----------
    chain = prompt | model

    try:
        response = chain.invoke({
            "system": system_text,
            "history": chat_history,
            "message": message,
        })
    except Exception as e:
        print (f"OpenRouter error: {str(e)[:300]}")

    reply = re.sub(r"[*_`#]+", "", response.content).strip()   # markdown hata do
    if not reply:
        print ("Model ne khali jawab diya. Dobara try karo.")

    add_to_history("user", message)       
    add_to_history("assistant", reply)

    return reply