"""The first thing people see: the intro film over the whole screen, with music,
a Skip button and a sound button (no pause or seek). Then they choose their language."""

import base64
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

from core import ui

ss = st.session_state
step = ss.setdefault("intro_step", "video")


@st.cache_data
def film_page():
    video = Path(__file__).resolve().parents[1] / "static" / "intro.mp4"
    return FILM.replace("__VIDEO__", base64.b64encode(video.read_bytes()).decode())


def finish(code):
    ui.set_lang(code)
    ss.seen_intro = True
    ss.pop("intro_step", None)
    ui.go("gift" if ss.get("gift_code") else "login", push=False)


FILM = """
<!DOCTYPE html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  html, body { margin: 0; height: 100%; background: #F3D9A8; overflow: hidden; font-family: -apple-system, "Segoe UI", sans-serif; }
  video { position: fixed; inset: 0; width: 100%; height: 100%; object-fit: contain; pointer-events: none; }
  #bg { object-fit: cover; filter: blur(28px) saturate(1.1); transform: scale(1.15); opacity: .9; }
  .btn { position: fixed; z-index: 5; border: none; border-radius: 999px; background: rgba(0,0,0,.38); color: #fff;
         font-size: 15px; font-weight: 600; padding: 10px 18px; backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
         cursor: pointer; }
  #skip { top: max(16px, env(safe-area-inset-top)); right: 16px; }
  #sound { top: max(16px, env(safe-area-inset-top)); left: 16px; padding: 10px 14px; }
  #sound.pulse { animation: pulse 1.6s ease-in-out infinite; }
  @keyframes pulse { 0%,100% { box-shadow: 0 0 0 0 rgba(255,255,255,.55);} 50% { box-shadow: 0 0 0 10px rgba(255,255,255,0);} }
  #bar { position: fixed; left: 0; bottom: 0; height: 4px; background: #E3B44C; width: 0; z-index: 5; }
</style></head><body>
<video id="bg" playsinline webkit-playsinline muted preload="auto"></video>
<video id="v" playsinline webkit-playsinline preload="auto"></video>
<button class="btn" id="sound">🔇</button>
<button class="btn" id="skip">Skip · تخطَّ</button>
<div id="bar"></div>
<script>
  const v = document.getElementById("v"), bg = document.getElementById("bg"), snd = document.getElementById("sound");
  v.addEventListener("playing", () => { bg.currentTime = v.currentTime; bg.play().catch(() => {}); });
  setInterval(() => { if (Math.abs(bg.currentTime - v.currentTime) > 0.3) bg.currentTime = v.currentTime; }, 2000);
  let done = false;
  function finish() {
    if (done) return; done = true;
    try { v.pause(); } catch (e) {}
    const b = window.parent.document.querySelector(".st-key-intro_done button");
    if (b) b.click();
  }
  function showSound() { snd.textContent = v.muted ? "🔇" : "🔊"; snd.classList.toggle("pulse", v.muted); }
  // The film is packed into the page, so it doesn't depend on the web address the app is served from.
  const raw = atob("__VIDEO__");
  const bytes = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
  v.src = bg.src = URL.createObjectURL(new Blob([bytes], { type: "video/mp4" }));
  // Try with music first. Phones block sound until the person taps, so then play muted and offer the sound button.
  v.muted = false;
  v.play().then(showSound).catch(() => { v.muted = true; v.play().catch(() => {}); showSound(); });
  snd.onclick = () => { v.muted = !v.muted; if (v.paused) v.play(); showSound(); };
  document.getElementById("skip").onclick = finish;
  v.addEventListener("ended", finish);
  v.addEventListener("timeupdate", () => {
    document.getElementById("bar").style.width = (100 * v.currentTime / (v.duration || 21)) + "%";
  });
  setTimeout(finish, 26000);   // safety net if the film can't load
</script></body></html>
"""

if step == "video":
    # the film's frame covers the whole screen, above everything else
    st.markdown("""<style>
      [data-testid="stIFrame"], iframe[title="st.iframe"], .stIFrame {
        position: fixed !important; inset: 0 !important; width: 100vw !important; height: 100vh !important;
        height: 100dvh !important; z-index: 5000; border: 0; }
      .st-key-intro_done { position: fixed; left: -9999px; }
    </style>""", unsafe_allow_html=True)
    components.html(film_page(), height=600)
    if st.button("next", key="intro_done"):
        ss.intro_step = "lang"
        st.rerun()

else:
    ui.html("""
    <div class="th-lang">
      <div class="word">Thamra</div><div class="ar">ثمرة</div>
      <p class="th-muted" style="margin:1.6rem 0 .3rem">Choose your language · اختر لغتك</p>
    </div>""")
    if ui.button("العربية", key="ar", primary=True):
        finish("ar")
    if ui.button("English", key="en"):
        finish("en")
    ui.html('<div class="th-muted th-center">You can change this later in Profile · يمكنك تغييرها لاحقًا من حسابي</div>')
