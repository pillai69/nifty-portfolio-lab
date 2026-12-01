import uuid

import streamlit as st
import plotly.express as px

import talk
from analyst import (resolve_universe, detect_start, compute_result, explain, detect_intent, price_answer,
                     to_speech, ai_available, asks_to_analyse, HELP, MAX_AI_CALLS)
from style import show, COLORS

FORMATS = {"Last close": "{:,.2f}", "Previous close": "{:,.2f}", "1-day": "{:+.1%}", "1-year": "{:+.1%}",
           "Return (CAGR)": "{:.1%}", "Volatility": "{:.1%}", "Sharpe": "{:.2f}", "Max Drawdown": "{:.1%}",
           "From 52-week high": "{:.1%}", "Beta vs Nifty": "{:.2f}"}

def init_chat():
    st.session_state.setdefault("chat", [])
    st.session_state.setdefault("ai_calls", 0)

def build_visuals(result, mode):
    # The analysis that was run: a table, plus a chart suited to the question
    table = result["table"].sort_values("Sharpe", ascending=False)
    if mode == "screen":
        top = table.head(12).iloc[::-1]
        fig = px.bar(x=top["Sharpe"], y=top.index, orientation="h", labels={"x": "Sharpe ratio", "y": ""})
        fig.update_traces(marker_color=COLORS["accent"])
        table = table.head(8)
    else:
        prices = result["prices"]
        fig = px.line(prices / prices.iloc[0] * 100,
                      labels={"value": "Value of ₹100", "index": "", "variable": ""})
        fig.update_yaxes(tickprefix="₹")
        fig.update_layout(hovermode="x unified" if prices.shape[1] <= 8 else "closest")
    return table, fig

def render(m, compact=False):
    # Every message gets its own id, so asking the same question twice never makes two identical elements clash
    uid = m.setdefault("uid", uuid.uuid4().hex)
    text = m["text"]
    if compact:
        # In the small window, keep it short: the first few paragraphs, with the rest on the full page
        parts = text.split("\n\n")
        if len(parts) > 3:
            text = "\n\n".join(parts[:3]) + "\n\nThe rest of the analysis is on the Assistant page."
    st.markdown(text)
    if m.get("note"):
        st.caption(m["note"])
    if m.get("table") is not None:
        st.dataframe(m["table"].style.format(FORMATS, na_rep="n/a"), width="stretch", key=f"table_{uid}_{int(compact)}")
    if m.get("fig") is not None and not compact:
        show(m["fig"], key=f"chart_{uid}")

def message(text, table=None, fig=None, note=""):
    return {"role": "assistant", "text": text, "note": note, "table": table, "fig": fig, "spoken": to_speech(text)}

def is_quick_chat(prompt, history=()):
    # True for hello, thanks, who are you and similar: no analysis is needed, so no progress display either
    names, mode, _ = resolve_universe(prompt)
    return mode == "none" and talk.smalltalk(prompt, list(history), ai_available()) is not None

def answer(prompt, history, step=lambda text: None):
    # Works out what was asked and returns the assistant's message: a chat reply, a price, or a full analysis
    names, mode, label = resolve_universe(prompt)
    ai_on = ai_available()
    advice = talk.wants_advice(prompt)
    n_turns = len(history) // 2

    if mode in ("none", "screen") and not advice:
        kind = talk.wants_index(prompt)
        if kind:
            step("Fetching the latest Nifty 50 level")
            try:
                text = talk.index_answer(kind)
            except Exception:
                text = None
            return message(text or "I could not fetch the index right now. Please try again in a moment.")

    if mode == "none":
        reply = talk.smalltalk(prompt, history, ai_on)
        if reply:
            return message(reply)
        if advice:
            return message(talk.ADVICE_ONLY)
        if asks_to_analyse(prompt):
            return message("Which stocks should I analyse? Tell me the names, for example \"TCS and Infosys\", "
                           "and I will run the analysis.")
        allow_ai = ai_on and st.session_state["ai_calls"] < MAX_AI_CALLS
        if not allow_ai:
            hits = talk.concept_hits(prompt)
            return message("\n\n".join(hits) if hits else talk.fallback(prompt, n_turns))
        step("Thinking")
        text, source, note = explain(prompt, None, mode, label, history, True)
        if source == "ai":
            st.session_state["ai_calls"] += 1
            return message(text)
        hits = talk.concept_hits(prompt)
        return message("\n\n".join(hits) if hits else talk.fallback(prompt, n_turns), note=note)

    result, table, fig, note = None, None, None, ""
    if names and mode == "named" and detect_intent(prompt) == "price" and not advice:
        # A quick price question: answered straight from the data, no AI involved
        step(f"Stocks found: {', '.join(names)}")
        step("Fetching the latest closing prices")
        try:
            text, table = price_answer(names)
        except Exception:
            text, table = None, None
        if text is None:
            text = "I could not fetch prices for that right now. Please try again in a moment."
    else:
        shown = ", ".join(names) if len(names) <= 8 else f"all {len(names)} stocks"
        step(f"Stocks found: {shown}")
        start = detect_start(prompt)
        step(f"Downloading prices from {start:%b %Y}")
        try:
            result = compute_result(names, start)
        except Exception:
            result = None
        if result is None:
            step("Could not get enough price data for that request.")
        else:
            step("Calculating return, risk, drawdown, beta and correlation")
            table, fig = build_visuals(result, mode)
        step("Writing the explanation")
        allow_ai = st.session_state["ai_calls"] < MAX_AI_CALLS
        text, source, note = explain(prompt, result, mode, label, history, allow_ai)
        if source == "ai":
            st.session_state["ai_calls"] += 1
        if result is None:
            text = ("I could not get enough price data for that. Try different stocks, "
                    "a longer period, or ask again in a moment.")
    if advice:
        text = talk.ADVICE_PREFACE + "\n\n" + text
    return message(text, table=table, fig=fig, note=note)

def history_for_ai():
    return [{"role": m["role"], "text": m["text"]} for m in st.session_state["chat"]]