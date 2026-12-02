# -*- coding: utf-8 -*-
"""
build_all.py
Generates:
1. Missing Weekly Presentations (HTML & Markdown) for Weeks 1 to 9.
2. Updated Project Proposals (Guncel Proje Onerisi) reflecting Weeks 6-9 evolution.
3. NotebookLM curated master folder & ZIP bundle.
"""

import os
import json
import shutil
import zipfile

BASE_DIR = r"C:\Users\cagat\OneDrive\Desktop\230201072 - ÇAĞATAY ALTINTOPAÇ"

def make_html(deck_info):
    week_tag = deck_info["week_tag"]
    deck_title = deck_info["deck_title"]
    slides = deck_info["slides"]
    total_slides = len(slides)
    first_slide_title = slides[0]["title"]
    slide_titles = [s["title"] for s in slides]
    slide_titles_json = json.dumps(slide_titles, ensure_ascii=False)

    nav_items = []
    for i, s in enumerate(slides):
        active_cls = " active" if i == 0 else ""
        nav_items.append(
            f'<li class="nav-item{active_cls}" onclick="goToSlide({i})">'
            f'<span class="nav-num">{i+1:02d}</span> {s["title"]}'
            f'</li>'
        )
    nav_html = "\n".join(nav_items)

    slide_cards = []
    for i, s in enumerate(slides):
        active_cls = " active" if i == 0 else ""
        card_html = f'''
        <div class="slide-card{active_cls}" id="slide-{i}">
            <div class="slide-kicker">{s.get("kicker", week_tag)}</div>
            <h1 class="slide-title">{s["title"]}</h1>
            <p class="slide-lead">{s.get("lead", "")}</p>
            {s["content"]}
        </div>
        '''
        slide_cards.append(card_html)
    slide_cards_html = "\n".join(slide_cards)

    from generate_deck_builder import HTML_TEMPLATE
    return HTML_TEMPLATE.format(
        title=f"BLM403 {week_tag} Sunumu — {deck_title}",
        week_tag=week_tag,
        deck_title=deck_title,
        nav_items=nav_html,
        total_slides=total_slides,
        first_slide_title=first_slide_title,
        slide_cards=slide_cards_html,
        slide_titles_json=slide_titles_json
    )

def make_md(deck_info):
    lines = [
        f"# {deck_info['deck_title']} — {deck_info['week_tag']}",
        f"**Öğrenci:** Çağatay ALTINTOPAÇ (230201072)  ",
        f"**Danışman:** Doç. Dr. Alpaslan Burak İNNER  ",
        f"**Dönem:** 2026–2027 Güz Yarıyılı  ",
        f"**Ders:** BLM403 Araştırma Problemleri  ",
        "",
        "---",
        ""
    ]
    for i, s in enumerate(deck_info["slides"]):
        lines.append(f"## Slayt {i+1}: {s['title']}")
        if "kicker" in s:
            lines.append(f"> **Alt Başlık / Kicker:** {s['kicker']}")
        if "lead" in s:
            lines.append(f"*{s['lead']}*\n")
        lines.append(s.get("md_notes", "Sunum içeriği için HTML sürümüne başvurunuz."))
        lines.append("\n---\n")
    return "\n".join(lines)

print("Builder helper functions loaded.")
