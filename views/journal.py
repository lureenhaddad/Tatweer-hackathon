"""Farm journal: stories the farm families share with everyone."""

import streamlit as st

from core import data, ui

back = st.session_state.get("journal_back", "home")
user = ui.user()
if not user.get("read_journal"):
    st.session_state.user = data.set_user_flag(user["contact"], "read_journal", True)
ui.top_bar("Farm journal", back=back)
ui.html('<div class="th-lead th-center" style="margin-top:-.4rem">Stories the families share: what\'s new on the '
        'farm, what they discover, and the traditions behind your dates.</div>')

names = {f["name"]: f["id"] for f in data.farms()}
st.session_state.setdefault("journal_farm", "All farms")
pick = st.pills("Farm", ["All farms"] + list(names), key="journal_farm", label_visibility="collapsed") or "All farms"

found = data.stories(None if pick == "All farms" else names[pick])
if not found:
    ui.explain("This farm hasn't shared a story yet.")
for s in found:
    ui.story_card(s, "j", show_farm=pick == "All farms")
