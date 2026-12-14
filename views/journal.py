"""Farm journal: stories the farm families share with everyone."""

import streamlit as st

from core import data, ui
from core.ui import L, tr

ui.top_bar(tr("Farm journal", "يوميات المزارع"), back_to="home")
ui.html(f'<div class="th-lead th-center" style="margin-top:-.4rem">'
        f'{tr("Stories the families share: what is new on the farm, what they discover, and the traditions behind your dates.", "قصص تشاركها العائلات: جديد المزرعة، وما تكتشفه، والتقاليد وراء رطبك.")}</div>')

ids = [None] + [f["id"] for f in data.farms()]
pick = st.pills("farm", ids, key="journal_farm", label_visibility="collapsed",
                format_func=lambda i: tr("All farms", "كل المزارع") if i is None else L(data.farm(i), "name"))
found = data.stories(pick)
if not found:
    ui.explain(tr("This farm hasn't shared a story yet.", "لم تشارك هذه المزرعة قصة بعد."))
for s in found:
    ui.story_card(s, "j", show_farm=pick is None)
