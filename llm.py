import os
# os module environment variables aur operating system ke functions
# use karne ke liye hota hai.

import re
# re module Regular Expressions ke liye use hota hai.
# Is code mein AI ke jawab se Markdown symbols remove karta hai.

import json
# json module data ko JSON format mein convert karne ke liye use hota hai.
# Yahan binary search ki state ko JSON format mein convert karenge.

from dotenv import load_dotenv
# dotenv se load_dotenv function import kiya.
# Ye .env file se API key aur doosri settings read karta hai.

from app import binary_search_steps
# app.py file se binary_search_steps function import kiya.
# Ye function binary search ke tamam steps calculate karta hai.

from langchain_openai import ChatOpenAI
# ChatOpenAI LangChain ka model interface hai.
# Iske through hum AI model ko call karte hain.

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
# ChatPromptTemplate AI ke liye prompt banata hai.
# MessagesPlaceholder purani conversation ko prompt mein add karta hai.

from langchain_core.messages import HumanMessage, AIMessage
# HumanMessage user ke messages represent karta hai.
# AIMessage AI ke previous replies represent karta hai.


load_dotenv()
# .env file se OPENROUTER_API_KEY aur model settings load karta hai.


HISTORY = []
# Ek empty list banayi hai.
# Ismein user aur AI ki poori conversation save hoti rahegi.


def add_to_history(role, text):
    # Ye function conversation ka message history mein add karta hai.

    HISTORY.append({"role": role, "text": text})
    # append() list ke end mein naya message add karta hai.
    # role batata hai message user ka hai ya assistant ka.
    # text mein actual message save hota hai.


def get_state(array, target):
    """Binary search ki poori halat ek dictionary mein banao."""
    # Ye function binary search ki current information collect karta hai.

    arr = sorted(array)
    # sorted() array ko ascending order mein arrange karta hai.
    # Binary search ke liye array ka sorted hona zaroori hai.

    steps, found_index = binary_search_steps(arr, target)
    # Binary search function call hota hai.
    # steps mein search ke tamam steps milte hain.
    # found_index mein target ki position milti hai.
    # Agar target nahi mila to index -1 ho sakta hai.

    return {
        "sorted": arr,
        # Sorted array return karta hai.

        "target": target,
        # Wo number return karta hai jise search karna hai.

        "steps": steps,
        # Binary search ke tamam steps return karta hai.

        "found": found_index,
        # Target mila ya nahi aur kis index par mila,
        # uski information return karta hai.
    }


def run_agent(message, array, target, lang, name="Guide"):
    """Return: reply_text"""
    # Ye main function hai jo AI agent ko run karta hai.
    # message = user ka sawal.
    # array = numbers ki list.
    # target = search hone wala number.
    # lang = jawab ki language.
    # name = AI guide ka naam, default Guide hai.

    # ---------- STEP 1: KEY AUR MODEL ----------

    api_key = os.getenv("OPENROUTER_API_KEY")
    # .env file se OpenRouter ki API key read karta hai.
    # getenv() environment variable ki value hasil karta hai.

    if not api_key:
        # Check karta hai ke API key available hai ya nahi.

        print("OPENROUTER_API_KEY nahi mili. .env file mein likho.")
        # Agar API key nahi mili to error message show karta hai.

    model = ChatOpenAI(
        # ChatOpenAI ke through AI model configure kar rahe hain.

        model=os.getenv("OPENROUTER_MODEL", "openai/gpt-oss-120b:free"),
        # .env file se model ka naam leta hai.
        # Agar model ka naam nahi mila to default model use hoga.

        api_key=api_key,
        # OpenRouter ki API key model ko provide karta hai.

        base_url="https://openrouter.ai/api/v1",
        # OpenRouter API ka address provide karta hai.

        temperature=0.6,
        # AI ke jawab mein creativity control karta hai.
        # 0.6 ka matlab more creative   response.

        max_tokens=400,
        # AI maximum 400 tokens tak jawab generate karega.

        top_p=0.9,
        # AI ke possible next words ko probability ke basis par select karta hai.
    )

    # ---------- STEP 2: STATE AUR PROMPT ----------

    state = get_state(array, target)
    # get_state() function call karke binary search ki information leta hai.

    language = "Roman Urdu (Urdu angrezi huroof mein)" if lang == "ur" else "simple, friendly English"
    # Agar lang ki value ur hai to Roman Urdu select hogi.
    # Warna simple English select hogi.

    system_text = f"""You are  {name}, the friendly on-screen guide of a Binary Search teaching demo.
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
    # Ye AI ka system prompt hai.
    # Ismein AI ko bataya jata hai ke uska role kya hai.
    # Language aur jawab ki length bhi define ki gayi hai.
    # Binary search ki current information bhi AI ko di jati hai.
    # json.dumps() dictionary ko JSON string mein convert karta hai.
    # indent=2 JSON ko readable format mein arrange karta hai.

    # ---------- PURANI CONVERSATION ----------

    chat_history = []
    # Purani conversation store karne ke liye empty list banayi.

    for h in HISTORY[-10:]:
        # HISTORY[-10:] ka matlab sirf aakhri 10 messages lena.
        # Isse AI ko recent conversation ka context milta hai.

        if h.get("role") == "assistant":
            # Check karta hai ke message AI ka hai ya nahi.

            chat_history.append(AIMessage(h["text"]))
            # Agar AI ka message hai to AIMessage ke format mein add karta hai.

        else:
            # Agar assistant nahi hai to user ka message samjha jayega.

            chat_history.append(HumanMessage(h["text"]))
            # User ka message HumanMessage ke format mein add karta hai.

    prompt = ChatPromptTemplate.from_messages([
        # AI ke liye complete prompt structure create karta hai.

        ("system", "{system}"),
        # System message mein AI ki instructions jayengi.
        # {system} ek variable hai jisme system_text ki value aayegi.

        MessagesPlaceholder("history"),
        # Yahan previous conversation add hogi.

        ("user", "{message}"),
        # Yahan user ka current question add hoga.
    ])

    # ---------- STEP 3: CHAIN CHALAO ----------

    chain = prompt | model
    # Prompt aur AI model ko connect karta hai.
    # | ko pipe operator kehte hain.
    # Pehle prompt prepare hota hai phir model ko send hota hai.

    try:
        # try block mein wo code hota hai jahan error aa sakta hai.

        response = chain.invoke({
            # invoke() AI model ko request send karta hai.

            "system": system_text,
            # AI ki instructions send karta hai.

            "history": chat_history,
            # Previous conversation send karta hai.

            "message": message,
            # User ka current question send karta hai.
        })

    except Exception as e:
        # Agar API ya model mein error aaye to except execute hota hai.

        print(f"OpenRouter error: {str(e)[:300]}")
        # Error ka message print karta hai.
        # [:300] ka matlab sirf pehle 300 characters show karna.

    reply = re.sub(r"[*_`#]+", "", response.content).strip()
    # response.content mein AI ka actual jawab hota hai.
    # re.sub() unwanted Markdown symbols remove karta hai.
    # strip() jawab ke start aur end ki extra spaces remove karta hai.

    if not reply:
        # Check karta hai ke AI ka jawab empty to nahi hai.

        print("Model ne khali jawab diya. Dobara try karo.")
        # Agar jawab empty hai to warning show karta hai.

    add_to_history("user", message)
    # User ka current question HISTORY mein save karta hai.

    add_to_history("assistant", reply)
    # AI ka jawab HISTORY mein save karta hai.

    return reply
    # Final AI response wapas return karta hai.