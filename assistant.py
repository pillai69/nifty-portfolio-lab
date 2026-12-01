import html

import streamlit as st

from analyst import ai_available, model_name, to_speech, MAX_AI_CALLS
from chatcore import init_chat, render, answer, history_for_ai, is_quick_chat
from style import masthead, footer
from voice import inject_voice

init_chat()
chat = st.session_state["chat"]

masthead("Assistant", "Ask about any Nifty 50 stock. It runs the analysis and explains what it finds.")

# The big Speak button is drawn here by the voice script
st.markdown('<div class="voice-hero' + (' compact' if chat else '') + '"></div>', unsafe_allow_html=True)

if ai_available():
    st.caption("Explanations are written by an AI model from numbers the dashboard calculates. "
               "Not investment advice.")
else:
    st.caption("The analysis is calculated live from daily price data. Not investment advice.")

# ---------- Conversation so far ----------
for m in chat:
    with st.chat_message(m["role"], avatar=":material/person:" if m["role"] == "user" else ":material/insights:"):
        render(m)

# ---------- Starter questions ----------
STARTERS = ["Analyse TCS and Infosys", "Compare HDFC Bank and ICICI Bank",
            "Which stocks have the best Sharpe ratio?"]
if not chat:
    cols = st.columns(len(STARTERS))
    for col, text in zip(cols, STARTERS):
        if col.button(text, width="stretch"):
            st.session_state["queued"] = text
            st.rerun()

prompt = st.chat_input("Ask about a stock, for example: analyse Reliance and ITC") or st.session_state.pop("queued", None)

# ---------- A new question ----------
if prompt:
    prompt = prompt.strip()[:400]
    history = history_for_ai()
    with st.chat_message("user", avatar=":material/person:"):
        st.markdown(prompt)
    with st.chat_message("assistant", avatar=":material/insights:"):
        if is_quick_chat(prompt, history):
            msg = answer(prompt, history)
        else:
            with st.status("Working on it", expanded=True) as status:
                msg = answer(prompt, history, step=st.write)
                status.update(label="Done", state="complete", expanded=False)
        render(msg)
    chat.append({"role": "user", "text": prompt})
    chat.append(msg)

if chat:
    if st.button("Clear conversation"):
        st.session_state["chat"] = []
        st.rerun()
    if ai_available():
        st.caption(f"AI explanations used this session: {st.session_state['ai_calls']} of {MAX_AI_CALLS}. "
                   f"Model: {model_name()}.")

# ---------- Voice: the latest reply is handed to the browser so it can be read aloud ----------
if chat and chat[-1]["role"] == "assistant":
    spoken = html.escape(chat[-1].get("spoken") or to_speech(chat[-1]["text"]))
    st.markdown(f'<div class="voice-reply" hidden>{len(chat)}::{spoken}</div>', unsafe_allow_html=True)
inject_voice()

footer()