# -*- coding: utf-8 -*-
"""
Builder script to generate all missing weekly presentations (HTML + MD),
update project proposals across weeks, and bundle all NotebookLM assets.
"""

import os
import shutil
import zipfile

BASE_DIR = r"C:\Users\cagat\OneDrive\Desktop\230201072 - ÇAĞATAY ALTINTOPAÇ"

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} — Çağatay ALTINTOPAÇ</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-primary: #0f141c;
            --bg-secondary: #18202c;
            --bg-card: #1e293b;
            --bg-accent: #0284c7;
            --accent-glow: rgba(14, 165, 233, 0.25);
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --text-muted: #64748b;
            --border-color: #334155;
            --border-active: #38bdf8;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --code-bg: #0b0f17;
            --sidebar-w: 280px;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background-color: var(--bg-primary);
            color: var(--text-primary);
            line-height: 1.6;
            height: 100vh;
            overflow: hidden;
            display: flex;
        }}

        .sidebar {{
            width: var(--sidebar-w);
            background: var(--bg-secondary);
            border-right: 1px solid var(--border-color);
            display: flex;
            flex-direction: column;
            flex-shrink: 0;
            z-index: 20;
        }}

        .sidebar-header {{
            padding: 20px;
            border-bottom: 1px solid var(--border-color);
            background: rgba(15, 20, 28, 0.6);
        }}

        .badge-pill {{
            display: inline-block;
            background: rgba(14, 165, 233, 0.15);
            color: #38bdf8;
            border: 1px solid rgba(14, 165, 233, 0.4);
            padding: 3px 8px;
            border-radius: 999px;
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
        }}

        .sidebar-header h2 {{
            font-size: 15px;
            font-weight: 700;
            color: var(--text-primary);
            line-height: 1.3;
        }}

        .sidebar-header p {{
            font-size: 12px;
            color: var(--text-secondary);
            margin-top: 4px;
        }}

        .nav-list {{
            flex: 1;
            overflow-y: auto;
            padding: 12px 8px;
            list-style: none;
        }}

        .nav-item {{
            padding: 10px 12px;
            border-radius: 8px;
            font-size: 13px;
            color: var(--text-secondary);
            cursor: pointer;
            margin-bottom: 4px;
            display: flex;
            align-items: center;
            gap: 10px;
            transition: all 0.2s ease;
            user-select: none;
        }}

        .nav-item:hover {{
            background: rgba(255, 255, 255, 0.04);
            color: var(--text-primary);
        }}

        .nav-item.active {{
            background: rgba(14, 165, 233, 0.15);
            color: #38bdf8;
            font-weight: 600;
            border-left: 3px solid #38bdf8;
        }}

        .nav-num {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 11px;
            opacity: 0.7;
        }}

        .sidebar-footer {{
            padding: 14px;
            border-top: 1px solid var(--border-color);
            font-size: 11px;
            color: var(--text-muted);
            text-align: center;
            background: rgba(15, 20, 28, 0.4);
        }}

        .main-deck {{
            flex: 1;
            display: flex;
            flex-direction: column;
            height: 100vh;
            overflow: hidden;
            position: relative;
        }}

        .topbar {{
            height: 56px;
            border-bottom: 1px solid var(--border-color);
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 24px;
            background: var(--bg-secondary);
            flex-shrink: 0;
        }}

        .topbar-title {{
            font-size: 14px;
            font-weight: 600;
            color: var(--text-primary);
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .topbar-controls {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .btn {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            color: var(--text-primary);
            padding: 6px 14px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 500;
            cursor: pointer;
            transition: all 0.2s;
            display: inline-flex;
            align-items: center;
            gap: 6px;
        }}

        .btn:hover {{
            background: #334155;
            border-color: #475569;
        }}

        .btn-primary {{
            background: #0284c7;
            border-color: #0369a1;
            color: #fff;
        }}

        .btn-primary:hover {{
            background: #0369a1;
        }}

        .keyboard-hint {{
            font-size: 11px;
            color: var(--text-muted);
            display: flex;
            align-items: center;
            gap: 4px;
        }}

        kbd {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            padding: 2px 5px;
            border-radius: 4px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 10px;
        }}

        .slide-viewport {{
            flex: 1;
            overflow-y: auto;
            padding: 32px 48px;
            display: flex;
            justify-content: center;
            background: radial-gradient(circle at 50% 0%, rgba(14, 165, 233, 0.06), transparent 70%);
        }}

        .slide-card {{
            max-width: 1080px;
            width: 100%;
            display: none;
            animation: fadeIn 0.3s ease-in-out;
        }}

        .slide-card.active {{
            display: block;
        }}

        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(6px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        .slide-kicker {{
            font-size: 12px;
            text-transform: uppercase;
            font-weight: 700;
            color: #38bdf8;
            letter-spacing: 1px;
            margin-bottom: 6px;
        }}

        .slide-title {{
            font-size: 26px;
            font-weight: 800;
            color: #fff;
            margin-bottom: 16px;
            letter-spacing: -0.5px;
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 12px;
        }}

        .slide-lead {{
            font-size: 15px;
            color: var(--text-secondary);
            margin-bottom: 24px;
        }}

        .grid-2 {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 24px;
        }}

        .grid-3 {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 16px;
            margin-bottom: 24px;
        }}

        .grid-4 {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
            margin-bottom: 24px;
        }}

        .card {{
            background: var(--bg-card);
            border: 1px solid var(--border-color);
            border-radius: 12px;
            padding: 20px;
            position: relative;
            overflow: hidden;
        }}

        .card.accent {{
            border-color: rgba(14, 165, 233, 0.4);
            box-shadow: 0 4px 20px var(--accent-glow);
        }}

        .card.success {{
            border-color: rgba(16, 185, 129, 0.4);
        }}

        .card.warning {{
            border-color: rgba(245, 158, 11, 0.4);
        }}

        .card.danger {{
            border-color: rgba(239, 68, 68, 0.4);
        }}

        .card-header {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 12px;
        }}

        .card-title {{
            font-size: 14px;
            font-weight: 700;
            color: #f1f5f9;
        }}

        .stat-value {{
            font-family: 'JetBrains Mono', monospace;
            font-size: 30px;
            font-weight: 800;
            color: #38bdf8;
            line-height: 1.1;
            margin-bottom: 6px;
        }}

        .stat-desc {{
            font-size: 12px;
            color: var(--text-secondary);
        }}

        .badge {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 11px;
            font-weight: 600;
        }}

        .badge-cyan {{ background: rgba(14, 165, 233, 0.2); color: #38bdf8; }}
        .badge-green {{ background: rgba(16, 185, 129, 0.2); color: #10b981; }}
        .badge-amber {{ background: rgba(245, 158, 11, 0.2); color: #f59e0b; }}
        .badge-red {{ background: rgba(239, 68, 68, 0.2); color: #ef4444; }}

        ul.styled-list {{
            list-style: none;
            padding-left: 0;
        }}

        ul.styled-list li {{
            position: relative;
            padding-left: 20px;
            margin-bottom: 10px;
            font-size: 13.5px;
            color: var(--text-secondary);
        }}

        ul.styled-list li strong {{
            color: #f1f5f9;
        }}

        ul.styled-list li::before {{
            content: "•";
            position: absolute;
            left: 4px;
            color: #38bdf8;
            font-weight: bold;
            font-size: 16px;
            line-height: 1;
        }}

        .table-custom {{
            width: 100%;
            border-collapse: collapse;
            font-size: 13px;
            margin-top: 10px;
        }}

        .table-custom th, .table-custom td {{
            padding: 10px 12px;
            text-align: left;
            border-bottom: 1px solid var(--border-color);
        }}

        .table-custom th {{
            background: rgba(15, 20, 28, 0.7);
            color: #94a3b8;
            font-weight: 600;
            text-transform: uppercase;
            font-size: 11px;
            letter-spacing: 0.5px;
        }}

        .table-custom tr:hover td {{
            background: rgba(255, 255, 255, 0.02);
        }}

        .progress-bar-container {{
            position: absolute;
            bottom: 0;
            left: 0;
            width: 100%;
            height: 3px;
            background: var(--border-color);
        }}

        .progress-bar {{
            height: 100%;
            background: #38bdf8;
            width: 0%;
            transition: width 0.3s ease;
        }}

        pre {{
            background: var(--code-bg);
            border: 1px solid var(--border-color);
            border-radius: 8px;
            padding: 12px 16px;
            font-family: 'JetBrains Mono', monospace;
            font-size: 12px;
            color: #38bdf8;
            overflow-x: auto;
            margin-top: 10px;
        }}
    </style>
</head>
<body>
    <aside class="sidebar">
        <div class="sidebar-header">
            <span class="badge-pill">{week_tag}</span>
            <h2>{deck_title}</h2>
            <p>Çağatay ALTINTOPAÇ (230201072)</p>
        </div>
        <ul class="nav-list" id="navList">
            {nav_items}
        </ul>
        <div class="sidebar-footer">
            BLM403 Araştırma Problemleri • 2026-2027<br>
            Danışman: Doç. Dr. Alpaslan Burak İNNER
        </div>
    </aside>

    <main class="main-deck">
        <div class="topbar">
            <div class="topbar-title">
                <span id="currentSlideLabel">Slayt 1 / {total_slides}: {first_slide_title}</span>
            </div>
            <div class="topbar-controls">
                <div class="keyboard-hint">
                    Geçiş: <kbd>←</kbd> <kbd>→</kbd> veya <kbd>Boşluk</kbd>
                </div>
                <button class="btn" onclick="prevSlide()">Önceki</button>
                <button class="btn btn-primary" onclick="nextSlide()">Sonraki</button>
            </div>
        </div>

        <div class="slide-viewport" id="viewport">
            {slide_cards}
        </div>

        <div class="progress-bar-container">
            <div class="progress-bar" id="progressBar"></div>
        </div>
    </main>

    <script>
        let currentSlide = 0;
        const totalSlides = {total_slides};
        const navItems = document.querySelectorAll('.nav-item');
        const slides = document.querySelectorAll('.slide-card');
        const progressBar = document.getElementById('progressBar');
        const currentSlideLabel = document.getElementById('currentSlideLabel');
        const viewport = document.getElementById('viewport');
        const slideTitles = {slide_titles_json};

        function updateSlide() {{
            slides.forEach((s, idx) => {{
                s.classList.toggle('active', idx === currentSlide);
            }});
            navItems.forEach((item, idx) => {{
                item.classList.toggle('active', idx === currentSlide);
            }});
            const percent = ((currentSlide + 1) / totalSlides) * 100;
            progressBar.style.width = percent + '%';
            currentSlideLabel.textContent = `Slayt ${{currentSlide + 1}} / ${{totalSlides}}: ${{slideTitles[currentSlide]}}`;
            viewport.scrollTop = 0;
        }}

        function nextSlide() {{
            if (currentSlide < totalSlides - 1) {{
                currentSlide++;
                updateSlide();
            }}
        }}

        function prevSlide() {{
            if (currentSlide > 0) {{
                currentSlide--;
                updateSlide();
            }}
        }}

        function goToSlide(idx) {{
            currentSlide = idx;
            updateSlide();
        }}

        document.addEventListener('keydown', (e) => {{
            if (e.key === 'ArrowRight' || e.key === ' ') {{
                e.preventDefault();
                nextSlide();
            }} else if (e.key === 'ArrowLeft') {{
                e.preventDefault();
                prevSlide();
            }}
        }});

        updateSlide();
    </script>
</body>
</html>
"""

print("HTML Template ready.")
