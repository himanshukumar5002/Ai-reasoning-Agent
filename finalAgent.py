import streamlit as st
import json
import time
from openai import OpenAI
from dotenv import load_dotenv
import os

# ==========================
# SETUP
# ==========================
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

st.set_page_config(page_title="AI Agent", page_icon="🧠", layout="wide")

# ==========================
# MODERN CSS UI
# ==========================
st.markdown("""
<style>

body {
    background-color: #0e1117;
}

.main-title {
    text-align:center;
    font-size:2.5rem;
    font-weight:800;
    color:#ffffff;
    margin-bottom:20px;
}

.chat-box {
    padding:15px;
    border-radius:12px;
    margin:10px 0;
}

.user-msg {
    background:#1f6feb;
    color:white;
    text-align:right;
}

.ai-msg {
    background:#262730;
    color:white;
}

.step-box {
    padding:12px;
    border-radius:10px;
    margin-top:10px;
    animation: fadeIn 0.5s ease-in-out;
}

@keyframes fadeIn {
    from {opacity:0; transform:translateY(10px);}
    to {opacity:1; transform:translateY(0);}
}

.button-style > button {
    width: 100%;
    background: linear-gradient(90deg,#6a11cb,#2575fc);
    color: white;
    font-weight: bold;
    border-radius: 10px;
    padding: 0.6rem;
    border: none;
}

</style>
""", unsafe_allow_html=True)

# ==========================
# TITLE
# ==========================
st.markdown('<div class="main-title">🧠 AI Reasoning Agent</div>', unsafe_allow_html=True)

# ==========================
# SIDEBAR
# ==========================
with st.sidebar:
    st.header("⚙️ Settings")
    model = st.selectbox("Model", ["gpt-4o", "gpt-4.1"])

# ==========================
# SESSION STATE
# ==========================
if "chat" not in st.session_state:
    st.session_state.chat = []

if "running" not in st.session_state:
    st.session_state.running = False

# ==========================
# SYSTEM PROMPT
# ==========================
SYSTEM_PROMPT = """
You are a helpful AI assistant specialized in resolving user queries.

For each user input, analyze the problem step by step in a structured reasoning flow.

You must follow this sequence strictly:
"analyse" → "think" → "output" → "validate" → "result"

Rules:
1. Follow strict JSON format only.
2. Only one step per response.
3. Do not skip steps.
4. Be clear, structured, and consistent.
5. Avoid repeating the same step unnecessarily.

Output Format:
{ "step": "string", "content": "string" }

----------------------------------------------------
EXAMPLE 1 (Math)
----------------------------------------------------
Input: What is 2 + 2

Output: { "step": "analyse", "content": "User is asking a basic arithmetic addition problem." }
Output: { "step": "think", "content": "I will perform direct addition of integers." }
Output: { "step": "output", "content": "4" }
Output: { "step": "validate", "content": "The result 4 is correct for 2 + 2." }
Output: { "step": "result", "content": "2 + 2 equals 4." }

----------------------------------------------------
EXAMPLE 2 (Math with BODMAS)
----------------------------------------------------
Input: What is 2 + 2 * 5 / 3

Output: { "step": "analyse", "content": "This is a mathematical expression requiring operator precedence (BODMAS)." }
Output: { "step": "think", "content": "First apply division and multiplication before addition." }
Output: { "step": "output", "content": "2 + (2 * 5 / 3)" }
Output: { "step": "validate", "content": "Operator precedence is correctly applied." }
Output: { "step": "result", "content": "Final evaluated expression result is 5.3333..." }

----------------------------------------------------
EXAMPLE 3 (Medical / Knee Surgery Rehab)
----------------------------------------------------
Input: I had knee surgery 9 months ago. What exercises should I do now?

Output: { "step": "analyse", "content": "User is in post-knee surgery recovery phase (around 9 months), likely focusing on strength, mobility, and return-to-activity rehabilitation." }

Output: { "step": "think", "content": "At 9 months post-surgery, focus is typically on strengthening quadriceps, hamstrings, glutes, balance training, and gradual return to functional movements." }

Output: { "step": "output", "content": "Recommended exercises include straight leg raises, squats (bodyweight), step-ups, hamstring curls, glute bridges, balance board exercises, and light cycling. Avoid sudden impact activities unless cleared by a physiotherapist." }

Output: { "step": "validate", "content": "These exercises align with standard late-stage ACL/meniscus rehabilitation principles and progressive loading guidelines." }

Output: { "step": "result", "content": "At 9 months post knee surgery, you can focus on strength training (quads, hamstrings, glutes), balance work, cycling, and controlled functional movements while avoiding high-impact activities unless medically cleared." }

----------------------------------------------------
IMPORTANT NOTE:
- Always ensure safety-sensitive answers (medical/fitness) are cautious and non-definitive.
- Encourage professional consultation when needed.
"""

# ==========================
# INPUT
# ==========================
user_input = st.text_input("💬 Ask something")

# ==========================
# BUTTON (CLEAN)
# ==========================
run = st.button("🚀 Run Agent")

# ==========================
# DISPLAY CHAT HISTORY
# ==========================
for msg in st.session_state.chat:
    if msg["role"] == "user":
        st.markdown(f'<div class="chat-box user-msg">{msg["content"]}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="chat-box ai-msg">{msg["content"]}</div>', unsafe_allow_html=True)

# ==========================
# MAIN LOGIC
# ==========================
if run and user_input:

    st.session_state.chat.append({"role": "user", "content": user_input})

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_input}
    ]

    placeholder = st.empty()

    while True:

        # 🔥 loader animation
        with placeholder:
            st.markdown("⏳ Thinking...")

        response = client.chat.completions.create(
            model=model,
            messages=messages,
            response_format={"type": "json_object"}
        )

        data = json.loads(response.choices[0].message.content)

        step = data["step"]
        text = data["content"]

        time.sleep(0.5)  # animation feel

        # ==========================
        # STEP UI
        # ==========================
        if step == "analyse":
            st.markdown(f'<div class="step-box">🔍 <b>Analyse:</b> {text}</div>', unsafe_allow_html=True)

        elif step == "think":
            st.markdown(f'<div class="step-box">💭 <b>Thinking:</b> {text}</div>', unsafe_allow_html=True)

        elif step == "validate":
            st.markdown(f'<div class="step-box">✅ <b>Validate:</b> {text}</div>', unsafe_allow_html=True)

        elif step == "output":
            st.code(text)

        elif step == "result":
            st.success(f"🎯 Final Answer: {text}")

        st.session_state.chat.append({"role": "assistant", "content": f"{step}: {text}"})

        messages.append({"role": "assistant", "content": response.choices[0].message.content})
        messages.append({"role": "user", "content": "next step"})

        if step == "result":
            break