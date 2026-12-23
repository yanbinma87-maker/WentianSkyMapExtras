"""Builds the public web pages (privacy policy and support) from pages.json.

    python make_pages.py

Writes index.html, privacy.html, support.html (first language), privacy-<lang>.html / support-<lang>.html (the
others) and style.css. Then commit and push: GitHub Pages publishes within a minute or two.
"""

import html
import json
from pathlib import Path

HERE = Path(__file__).parent
IMG = '<img src="logo.png" alt="">'

STYLE = """
:root { --bg: #f3f6fb; --card: #ffffff; --text: #1b2433; --dim: #5d6a80; --accent: #2f6fde; --line: #dce3ef; }
@media (prefers-color-scheme: dark) {
  :root { --bg: #0f1726; --card: #172238; --text: #e6ecf7; --dim: #9aa8bf; --accent: #6fa3ff; --line: #2a3a58; }
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--bg); color: var(--text); font: 17px/1.6 -apple-system, "Segoe UI", sans-serif; }
main { max-width: 720px; margin: 0 auto; padding: 32px 16px 64px; }
header { display: flex; align-items: center; gap: 14px; margin-bottom: 8px; }
header img { width: 56px; height: 56px; border-radius: 12.5px; }
h1 { font: 800 28px/1.2 -apple-system, "Segoe UI", sans-serif; margin: 0; }
h2 { font-size: 19px; margin: 28px 0 6px; color: var(--accent); }
a { color: var(--accent); }
nav { display: flex; flex-wrap: wrap; gap: 6px 14px; margin: 14px 0 22px; font-size: 15px; }
nav a { text-decoration: none; }
nav a.on { color: var(--text); font-weight: 600; }
.dim { color: var(--dim); font-size: 14px; }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 14px; padding: 2px 18px 4px; margin: 14px 0; }
.card h2 { margin-top: 14px; }
"""


def file_name(kind, lang, first):
    return f"{kind}.html" if lang == first else f"{kind}-{lang}.html"


def shell(lang, title, body, icon):
    link = '<link rel="icon" href="logo.png">' if icon else ""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
{link}
<link rel="stylesheet" href="style.css">
</head>
<body>
<main>
{body}
</main>
</body>
</html>
"""


def page(cfg, kind, lang, icon):
    t = cfg["languages"][lang]
    langs = list(cfg["languages"])
    first = langs[0]
    title = t[f"{kind}_title"]
    other = "support" if kind == "privacy" else "privacy"
    head = f'<header>{IMG if icon else ""}<h1>{html.escape(cfg["site"])} · {title}</h1></header>'
    links = [f'<a href="{file_name(other, lang, first)}">{cfg["languages"][lang][f"{other}_title"]}</a>']
    if len(langs) > 1:
        links += [
            f'<a class="{"on" if x == lang else ""}" href="{file_name(kind, x, first)}">{cfg["languages"][x]["lang_name"]}</a>'
            for x in langs
        ]
    body = [head, "<nav>" + " · ".join(links) + "</nav>"]
    if kind == "privacy":
        body.append(f'<p class="dim">{t["updated_label"]}: {cfg["updated"]}</p>')
        for h, paras in t["privacy"]:
            body.append(f"<h2>{h}</h2>" + "".join(f"<p>{p}</p>" for p in paras))
    else:
        body.append(f"<p>{t['faq_intro']}</p>")
        for q, a in t["faq"]:
            body.append(f'<div class="card"><h2>{q}</h2><p>{a}</p></div>')
    mail = f'<a href="mailto:{cfg["contact"]}">{html.escape(cfg["contact"])}</a>'
    body.append(f"<h2>{t['contact_heading']}</h2><p>{t['contact_text'].format(email=mail)}</p>")
    return shell(lang, f"{cfg['site']} · {title}", "\n".join(body), icon)


def index(cfg, icon):
    first = list(cfg["languages"])[0]
    t = cfg["languages"][first]
    rows = "".join(
        f'<p><b>{v["lang_name"]}:</b> <a href="{file_name("privacy", k, first)}">{v["privacy_title"]}</a> · '
        f'<a href="{file_name("support", k, first)}">{v["support_title"]}</a></p>'
        for k, v in cfg["languages"].items()
    )
    head = f'<header>{IMG if icon else ""}<h1>{html.escape(cfg["site"])}</h1></header>'
    return shell(first, cfg["site"], f"{head}\n<p>{t['tagline']}</p>\n<div class=card>{rows}</div>", icon)


def main():
    cfg = json.loads((HERE / "pages.json").read_text(encoding="utf-8"))
    icon = (HERE / "logo.png").exists()
    (HERE / "style.css").write_text(STYLE.lstrip(), encoding="utf-8")
    (HERE / "index.html").write_text(index(cfg, icon), encoding="utf-8")
    first = list(cfg["languages"])[0]
    n = 1
    for lang in cfg["languages"]:
        for kind in ("privacy", "support"):
            (HERE / file_name(kind, lang, first)).write_text(page(cfg, kind, lang, icon), encoding="utf-8")
            n += 1
    print(f"{n} pages written")


if __name__ == "__main__":
    main()
