import streamlit as st
import streamlit.components.v1 as components

# Runs in the visitor's browser. Uses the browser's own free speech features, so there is no key and no cost:
# the microphone button turns speech into text and sends it to the chat box, and replies are read aloud.
VOICE_JS = r"""
(function () {
  const W = window.parent;
  const D = W.document;
  if (W.__nplVoice) { return; }
  const S = { speak: false, listening: false, last: null };
  W.__nplVoice = S;

  const SR = W.SpeechRecognition || W.webkitSpeechRecognition;
  const synth = W.speechSynthesis;
  const MIC_D = "M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3zm5.3-3c0 3-2.54 5.1-5.3 5.1S6.7 14 6.7 11H5c0 3.41 2.72 6.23 6 6.72V21h2v-3.28c3.28-.48 6-3.3 6-6.72h-1.7z";
  const VOL_D = "M3 9v6h4l5 5V4L7 9H3zm13.5 3c0-1.77-1.02-3.29-2.5-4.03v8.05c1.48-.73 2.5-2.25 2.5-4.02z";

  // The page strips any script that contains literal HTML tags in text, so everything is built with DOM calls.
  function make(tag, cls, text) {
    const e = D.createElement(tag);
    if (cls) { e.className = cls; }
    if (text) { e.textContent = text; }
    return e;
  }
  function icon(pathData, size) {
    const NS = "http://www.w3.org/2000/svg";
    const svg = D.createElementNS(NS, "svg");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("width", String(size));
    svg.setAttribute("height", String(size));
    svg.setAttribute("fill", "currentColor");
    const path = D.createElementNS(NS, "path");
    path.setAttribute("d", pathData);
    svg.appendChild(path);
    return svg;
  }
  function button(cls, label, pathData, text) {
    const b = make("button", "voice-btn " + cls);
    b.type = "button";
    b.setAttribute("aria-label", label);
    b.appendChild(icon(pathData, 20));
    b.appendChild(make("span", "", text));
    return b;
  }

  // ----- The small bar at the bottom right (Speak and Voice replies) -----
  const dock = make("div", "voice-dock");
  dock.style.display = "none";
  const hint = make("span", "voice-hint");
  const vol = button("voice-vol", "Read replies aloud", VOL_D, "Voice replies off");
  const mic = button("voice-mic", "Ask by voice", MIC_D, "Speak");
  dock.appendChild(hint);
  dock.appendChild(vol);
  dock.appendChild(mic);
  D.body.appendChild(dock);

  let mics = [mic];
  function setHint(t) { hint.textContent = t || ""; hint.style.display = t ? "block" : "none"; }
  function paintVol() {
    vol.classList.toggle("on", S.speak);
    vol.querySelector("span").textContent = S.speak ? "Voice replies on" : "Voice replies off";
  }
  function paintMic() {
    mics = mics.filter(function (m) { return D.body.contains(m); });
    mics.forEach(function (m) {
      m.classList.toggle("listening", S.listening);
      const label = m.querySelector(".voice-hero-label") || m.querySelector("span");
      if (label) {
        label.textContent = S.listening ? "Listening" : (m.classList.contains("voice-hero-btn") ? "Tap to speak" : "Speak");
      }
    });
  }
  paintVol(); setHint("");

  // ----- Speaking the replies -----
  function pickVoice() {
    const v = synth ? synth.getVoices() : [];
    return v.find(x => x.lang === "en-IN") || v.find(x => x.lang && x.lang.indexOf("en") === 0) || null;
  }
  function say(text) {
    if (!synth || !text) { return; }
    synth.cancel();
    // Split into sentences without breaking decimals such as 102.60
    const parts = text.replace(/([.!?])\s+/g, "$1\u0001").split("\u0001").filter(Boolean);
    parts.forEach(p => {
      const u = new W.SpeechSynthesisUtterance(p.trim());
      const v = pickVoice();
      if (v) { u.voice = v; }
      u.lang = (v && v.lang) || "en-IN";
      u.rate = 1.02;
      synth.speak(u);
    });
  }
  vol.addEventListener("click", function () {
    S.speak = !S.speak;
    if (!S.speak && synth) { synth.cancel(); }
    paintVol();
  });

  // ----- Listening -----
  let rec = null;
  function pageChatBox() {
    const boxes = D.querySelectorAll('[data-testid="stChatInputTextArea"]');
    for (let i = 0; i < boxes.length; i++) {
      if (!boxes[i].closest('[data-testid="stPopoverBody"]')) { return boxes[i]; }
    }
    return null;
  }
  function send(text) {
    const ta = pageChatBox();
    if (!ta) { setHint("Could not find the chat box."); return; }
    const setter = Object.getOwnPropertyDescriptor(W.HTMLTextAreaElement.prototype, "value").set;
    setter.call(ta, text);
    ta.dispatchEvent(new W.Event("input", { bubbles: true }));
    setTimeout(function () {
      const root = ta.closest('[data-testid="stChatInput"]') || D;
      const btn = root.querySelector('[data-testid="stChatInputSubmitButton"]');
      if (btn) { btn.click(); }
      else { ta.dispatchEvent(new W.KeyboardEvent("keydown", { key: "Enter", code: "Enter", keyCode: 13, bubbles: true })); }
    }, 150);
  }
  function toggleMic() {
    if (S.listening) { rec.stop(); return; }
    if (synth) { synth.cancel(); }
    S.speak = true; paintVol();
    mic.classList.remove("nudge");
    rec = new SR();
    rec.lang = "en-IN";
    rec.interimResults = true;
    rec.continuous = false;
    let sent = false;
    rec.onstart = function () { S.listening = true; paintMic(); setHint("Listening. Ask your question."); };
    rec.onresult = function (e) {
      let text = "", final = false;
      for (let i = e.resultIndex; i < e.results.length; i++) {
        text += e.results[i][0].transcript;
        if (e.results[i].isFinal) { final = true; }
      }
      setHint(text);
      if (final && !sent && text.trim()) { sent = true; send(text.trim()); }
    };
    rec.onerror = function (e) {
      const msg = e.error === "not-allowed" || e.error === "service-not-allowed"
        ? "Microphone access is blocked. Allow it in the browser address bar and try again."
        : e.error === "no-speech" ? "I did not hear anything. Try again." : "Voice input stopped (" + e.error + ").";
      setHint(msg);
    };
    rec.onend = function () { S.listening = false; paintMic(); if (sent) { setTimeout(function () { setHint(""); }, 2500); } };
    try { rec.start(); } catch (err) { setHint("Could not start the microphone."); }
  }
  if (!SR) {
    mic.disabled = true;
    setHint("Voice input needs Chrome, Edge or Safari. You can still type.");
  } else {
    mic.addEventListener("click", toggleMic);
    mic.classList.add("nudge");
  }

  // ----- The large Speak button at the top of the assistant page -----
  function buildHero() {
    const slot = D.querySelector(".voice-hero:not([data-ready])");
    if (!slot) { return; }
    slot.setAttribute("data-ready", "1");
    const b = make("button", "voice-hero-btn");
    b.type = "button";
    b.setAttribute("aria-label", "Tap to speak");
    b.appendChild(icon(MIC_D, 28));
    const words = make("span", "voice-hero-words");
    words.appendChild(make("span", "voice-hero-label", "Tap to speak"));
    words.appendChild(make("span", "voice-hero-sub", "Try: analyse TCS and Infosys, or closing price of HDFC today"));
    b.appendChild(words);
    if (!SR) { b.disabled = true; } else { b.addEventListener("click", toggleMic); }
    slot.appendChild(b);
    mics.push(b);
    paintMic();
  }

  // ----- Watching for new replies, and showing things only on the assistant page -----
  function latest() {
    const els = D.querySelectorAll(".voice-reply");
    if (!els.length) { return null; }
    const raw = els[els.length - 1].textContent || "";
    const i = raw.indexOf("::");
    return i < 0 ? null : { id: raw.slice(0, i), text: raw.slice(i + 2) };
  }
  const first = latest();
  S.last = first ? first.id : null;
  setInterval(function () {
    dock.style.display = pageChatBox() ? "flex" : "none";
    buildHero();
    const r = latest();
    if (r && r.id !== S.last) {
      S.last = r.id;
      if (S.speak) { say(r.text); }
    }
  }, 600);
})();
"""

def inject_voice():
    try:
        st.html("<script>" + VOICE_JS + "</script>", unsafe_allow_javascript=True)
    except TypeError:
        # Older Streamlit: run the same code from a hidden frame instead
        components.html("<script>" + VOICE_JS + "</script>", height=0)