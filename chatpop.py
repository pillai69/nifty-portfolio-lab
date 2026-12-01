import streamlit as st

from chatcore import init_chat, render, answer, history_for_ai, is_quick_chat

STARTERS = ["Analyse TCS and Infosys", "Closing price of HDFC today"]

@st.fragment
def chat_popover(full_page):
    # A small chat window that opens from the floating button, on any page
    init_chat()
    with st.container(key="fab"):
        with st.popover("Ask AI", icon=":material/mic:"):
            chat = st.session_state["chat"]
            st.markdown('<div class="pop-title">Ask about any Nifty 50 stock</div>', unsafe_allow_html=True)
            st.caption("Not investment advice.")
            if not chat:
                for text in STARTERS:
                    if st.button(text, key=f"pop_{text}", width="stretch"):
                        st.session_state["pop_queued"] = text
                        st.rerun(scope="fragment")
            with st.container(key="pop_messages"):
                for m in chat[-2:]:   # just the latest exchange; the full history is on the assistant page
                    with st.chat_message(m["role"], avatar=":material/person:" if m["role"] == "user" else ":material/insights:"):
                        render(m, compact=True)
            prompt = st.chat_input("Ask about a stock", key="pop_input") or st.session_state.pop("pop_queued", None)
            if prompt:
                prompt = prompt.strip()[:400]
                history = history_for_ai()
                chat.append({"role": "user", "text": prompt})
                if is_quick_chat(prompt, history):
                    msg = answer(prompt, history)
                else:
                    with st.spinner("Working on it"):
                        msg = answer(prompt, history)
                chat.append(msg)
                st.rerun(scope="fragment")
            st.page_link(full_page, label="Open the full assistant, with voice", icon=":material/open_in_new:")