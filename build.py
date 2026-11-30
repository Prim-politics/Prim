#!/usr/bin/env python3
"""Build the Prim static site into _site/.

Content lives in content/posts/<slug>/ (meta.yml, vi.md, en.md, optional graphic files),
data/market/*.json (daily closing tables) and data/noteworthy.json.
A post is published only when publish_at <= now (UTC) and hold is false.
"""
import datetime as dt
import html
import json
import os
import shutil
import sys

import markdown
import yaml

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "_site")
SITE_URL = "https://prim-politics.github.io"
BASE = os.environ.get("PRIM_BASE", "/Prim")  # site lives at /Prim/ (repo name); "" for a root site
VN = dt.timezone(dt.timedelta(hours=7))
GOAT = "https://prim.goatcounter.com/count"

T = {
    "vi": {
        "tagline": "Thế giới, thị trường và công nghệ — gọn trong một buổi sáng",
        "home": "Trang chủ", "noteworthy": "Đáng chú ý", "market": "Thị trường", "analysis": "Phân tích",
        "latest": "Mới nhất", "updated": "Bản tin cập nhật lúc 13:00 (GMT+7)",
        "settings": "Cài đặt", "language": "Ngôn ngữ", "theme": "Giao diện",
        "light": "Sáng", "dark": "Tối", "auto": "Tự động", "subscribe": "Nhận tin",
        "sources": "Nguồn", "read_more": "Đọc tiếp →", "min_read": "phút đọc",
        "src_end": "Nguồn ở cuối bài", "more": "Kéo xuống để xem tiếp",
        "about": "Tóm tắt thời sự thế giới, thị trường và công nghệ mỗi ngày. Mọi bài viết đều ghi rõ nguồn ở cuối bài.",
        "sub_title": "Nhận bản tin và góp ý qua email",
        "sub_soon": "Tính năng đăng ký qua email sắp ra mắt.",
        "sub_dek": "Nhập email để nhận bản tin Prim. Email chỉ dùng để gửi bản tin, bạn có thể hủy bất cứ lúc nào.",
        "sub_btn": "Đăng ký", "email": "Email", "email_opt": "Email (không bắt buộc, nếu muốn Prim trả lời)",
        "fb_title": "Góp ý cho bài này", "fb_dek": "Bạn thấy bài viết thế nào? Có số liệu nào sai, hoặc muốn Prim phân tích thêm điều gì?",
        "fb_msg": "Góp ý của bạn", "fb_btn": "Gửi góp ý",
        "f_sending": "Đang gửi…", "f_ok_fb": "Cảm ơn bạn! Prim đã nhận được góp ý.", "f_ok_sub": "Cảm ơn bạn đã đăng ký nhận tin Prim.",
        "f_err": "Chưa gửi được. Bạn vui lòng thử lại sau.",
        "graphic": "Đồ họa", "photo": "Ảnh",
        "nw_title": "Đáng chú ý", "nw_dek": "Mỗi ngày thêm 2 bài được đọc nhiều nhất. Mỗi bài ở lại mục này 7 ngày.",
        "nw_empty": "Chưa có bài nào trong mục này.", "added": "Thêm ngày",
        "an_title": "Phân tích", "an_dek": "Các bài phân tích sâu: nguyên nhân, cơ chế và bối cảnh.",
        "mk_title": "Chứng khoán, hàng hóa và tỷ giá",
        "mk_dek": "Bảng giá bên dưới tự cập nhật từ TradingView. Chỉ số chứng khoán thường trễ khoảng 10–15 phút so với sàn; vàng, dầu và tỷ giá gần thời gian thực hơn.",
        "mk_close": "Chốt phiên ngày", "mk_daily": "Cập nhật mỗi ngày lúc 13:00 (GMT+7)",
        "tech_title": "Cổ phiếu công nghệ", "tech_dek": "Khoảng 20 công ty lớn của mỗi ngành, theo cách TradingView phân ngành. Bấm vào tên công ty để xem biểu đồ của công ty đó.",
        "tab_elec": "Công nghệ điện tử", "tab_svc": "Dịch vụ công nghệ",
        "hm_title": "Bản đồ nhiệt: % thay đổi trong ngày", "hm_note": "Hai ô lớn là hai công ty vốn hóa lớn nhất mỗi nhóm; các ô còn lại bằng nhau. Đang chạy thử với 5 công ty mỗi nhóm. Dữ liệu: Yahoo Finance/Stooq, tự cập nhật lúc 13:00 và mỗi giờ trong phiên Mỹ. Cập nhật lần cuối:", "hm_wait": "Đang chờ dữ liệu lần đầu.",
        "col_name": "Chỉ số", "col_val": "Mức", "col_chg": "% ngày", "col_note": "Ghi chú",
        "archive": "Lưu trữ", "ar_dek": "Tất cả bài đã đăng, mới nhất trước.",
        "estimate": "ƯỚC TÍNH", "brief": "Tin ngắn",
        "notfound": "Không tìm thấy trang", "back": "Về trang chủ",
        "rights": "Prim. Nội dung tóm tắt từ các nguồn được ghi ở cuối mỗi bài.",
        "days": ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"],
    },
    "en": {
        "tagline": "World affairs, markets and technology — one morning read",
        "home": "Home", "noteworthy": "Noteworthy", "market": "Markets", "analysis": "Analysis",
        "latest": "Latest", "updated": "Daily edition published at 13:00 (GMT+7)",
        "settings": "Settings", "language": "Language", "theme": "Theme",
        "light": "Light", "dark": "Dark", "auto": "Auto", "subscribe": "Subscribe",
        "sources": "Sources", "read_more": "Read more →", "min_read": "min read",
        "src_end": "Sources at the end", "more": "Scroll for more",
        "about": "A daily digest of world affairs, markets and technology. Every story lists its sources at the end.",
        "sub_title": "Newsletter and feedback by email",
        "sub_soon": "Email sign-up is coming soon.",
        "sub_dek": "Enter your email to get the Prim newsletter. We only use it to send the newsletter; you can unsubscribe at any time.",
        "sub_btn": "Subscribe", "email": "Email", "email_opt": "Email (optional, if you would like a reply)",
        "fb_title": "Feedback on this story", "fb_dek": "What did you think? Did we get a figure wrong, or is there something you would like us to analyse further?",
        "fb_msg": "Your feedback", "fb_btn": "Send feedback",
        "f_sending": "Sending…", "f_ok_fb": "Thank you! Prim has received your feedback.", "f_ok_sub": "Thank you for subscribing to Prim.",
        "f_err": "Something went wrong. Please try again later.",
        "graphic": "Graphic", "photo": "Photo",
        "nw_title": "Noteworthy", "nw_dek": "The two most-read stories are added each day. Each one stays here for 7 days.",
        "nw_empty": "Nothing here yet.", "added": "Added",
        "an_title": "Analysis", "an_dek": "In-depth pieces: causes, mechanisms and context.",
        "mk_title": "Stocks, commodities and currencies",
        "mk_dek": "The quotes below update live from TradingView. Stock indices are usually delayed by about 10–15 minutes; gold, oil and currencies are closer to real time.",
        "mk_close": "Closing levels for", "mk_daily": "Updated daily at 13:00 (GMT+7)",
        "tech_title": "Technology stocks", "tech_dek": "About 20 of the largest companies in each sector, using TradingView's sector classification. Click a company to see its chart.",
        "tab_elec": "Electronic Technology", "tab_svc": "Technology Services",
        "hm_title": "Heatmap: daily % change", "hm_note": "The two large tiles are the two largest companies by market value in each group; other tiles are equal in size. Trial with 5 companies per group. Data: Yahoo Finance/Stooq, refreshed at 13:00 (GMT+7) and hourly during the US session. Last update:", "hm_wait": "Waiting for the first data update.",
        "col_name": "Index", "col_val": "Level", "col_chg": "Day %", "col_note": "Note",
        "archive": "Archive", "ar_dek": "Every published story, newest first.",
        "estimate": "ESTIMATE", "brief": "Brief",
        "notfound": "Page not found", "back": "Back to the front page",
        "rights": "Prim. Stories summarise the sources listed at the end of each piece.",
        "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
    },
}
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August",
             "September", "October", "November", "December"]
CATS = {
    "geo": {"vi": "Địa chính trị & xung đột", "en": "Geopolitics & conflict"},
    "market": {"vi": "Kinh tế – Tài chính – Thị trường", "en": "Economy, finance & markets"},
    "tech": {"vi": "Công nghệ & AI", "en": "Technology & AI"},
}


EDITION = {}


def site_config():
    """data/site.json holds public settings, e.g. {"formspree": "<form id>"}. PRIM_FORMSPREE overrides for previews."""
    cfg = {}
    p = os.path.join(ROOT, "data", "site.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            cfg = json.load(f)
    if os.environ.get("PRIM_FORMSPREE"):
        cfg["formspree"] = os.environ["PRIM_FORMSPREE"]
    return cfg


FORMSPREE = (site_config().get("formspree") or "").strip()


def form_attrs(lang, ok_key):
    t = T[lang]
    return (f'action="https://formspree.io/f/{esc(FORMSPREE)}" method="POST" data-ok="{esc(t[ok_key])}" '
            f'data-err="{esc(t["f_err"])}" data-sending="{esc(t["f_sending"])}"')


def subscribe_form(lang):
    t = T[lang]
    if not FORMSPREE:
        return f"<p>{t['sub_soon']}</p>"
    return f"""<p>{t['sub_dek']}</p>
<form class="js-form sub-form" {form_attrs(lang, 'f_ok_sub')}>
<input type="hidden" name="loai" value="dang-ky"><input type="hidden" name="ngon_ngu" value="{lang}">
<input type="hidden" name="_subject" value="Prim: đăng ký nhận tin">
<input type="text" name="_gotcha" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<div class="sub-row"><label class="sr" for="sub-email-{lang}">{t['email']}</label><input id="sub-email-{lang}" type="email" name="email" required placeholder="{t['email']}" autocomplete="email">
<button class="btn-solid" type="submit">{t['sub_btn']}</button></div>
<p class="form-status" role="status" aria-live="polite"></p>
</form>"""


def feedback_form(p, lang):
    if not FORMSPREE:
        return ""
    t = T[lang]
    title = p["lang"][lang]["title"]
    return f"""<section class="feedback"><h2 class="section-label">{t['fb_title']}</h2>
<p class="note">{t['fb_dek']}</p>
<form class="js-form fb-form" {form_attrs(lang, 'f_ok_fb')}>
<input type="hidden" name="loai" value="gop-y"><input type="hidden" name="bai" value="{esc(p['slug'])}"><input type="hidden" name="ngon_ngu" value="{lang}">
<input type="hidden" name="_subject" value="Prim: góp ý bài {esc(title)}">
<input type="text" name="_gotcha" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
<label for="fb-msg">{t['fb_msg']}</label><textarea id="fb-msg" name="gop_y" rows="4" required maxlength="3000"></textarea>
<label for="fb-email">{t['email_opt']}</label><input id="fb-email" type="email" name="email" autocomplete="email">
<div><button class="btn-solid" type="submit">{t['fb_btn']}</button></div>
<p class="form-status" role="status" aria-live="polite"></p>
</form></section>"""


def esc(s):
    return html.escape(str(s), quote=True)


def fmt_date(d, lang, weekday=True):
    if lang == "vi":
        s = f"{d.day:02d}/{d.month:02d}/{d.year}"
        return f"{T['vi']['days'][d.weekday()]}, {s}" if weekday else s
    s = f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}"
    return f"{T['en']['days'][d.weekday()]}, {s}" if weekday else s


def now_utc():
    override = os.environ.get("PRIM_NOW")  # for previews: PRIM_NOW=2026-11-27T06:00:00Z
    if override:
        return dt.datetime.fromisoformat(override.replace("Z", "+00:00"))
    return dt.datetime.now(dt.timezone.utc)


def parse_md(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    meta = {}
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        meta = yaml.safe_load(fm) or {}
    else:
        body = text
    meta["html"] = markdown.markdown(body.strip(), extensions=["tables", "sane_lists"])
    return meta


def load_posts():
    base = os.path.join(ROOT, "content", "posts")
    posts = []
    for slug in sorted(os.listdir(base)):
        d = os.path.join(base, slug)
        if not os.path.isdir(d):
            continue
        with open(os.path.join(d, "meta.yml"), encoding="utf-8") as f:
            meta = yaml.safe_load(f)
        meta["slug"] = slug
        meta["dir"] = d
        pa = meta["publish_at"]
        if isinstance(pa, str):
            pa = dt.datetime.fromisoformat(pa.replace("Z", "+00:00"))
        if pa.tzinfo is None:
            pa = pa.replace(tzinfo=dt.timezone.utc)
        meta["publish_at"] = pa
        meta["local"] = pa.astimezone(VN)
        meta["lang"] = {}
        for lang in ("vi", "en"):
            p = os.path.join(d, f"{lang}.md")
            if os.path.exists(p):
                meta["lang"][lang] = parse_md(p)
        posts.append(meta)
    return posts


def is_live(p, now):
    return (not p.get("hold")) and p["publish_at"] <= now and "vi" in p["lang"] and "en" in p["lang"]


def L(lang, path):
    """Site path for a language. path like '/market/'."""
    return BASE + (path if lang == "vi" else "/en" + path)


def tr(v, lang):
    if isinstance(v, dict):
        return v.get(lang) or v.get("vi") or ""
    return v if v is not None else ""


ICON_GEAR = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M2 12h3M19 12h3M4.9 19.1 7 17M17 7l2.1-2.1"/></svg>'
ICON_USER = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5"/></svg>'


def page(lang, path, title, description, body, active="", extra_head="", redirect_script=False, og_image=None):
    t = T[lang]
    other = "en" if lang == "vi" else "vi"
    other_path = L(other, path)
    full_title = f"{title} · Prim" if title != "Prim" else "Prim"
    nav = []
    for key, p in (("home", "/"), ("noteworthy", "/noteworthy/"), ("market", "/market/"), ("analysis", "/analysis/")):
        cur = ' aria-current="page"' if key == active else ""
        nav.append(f'<a href="{L(lang, p)}"{cur}>{t[key]}</a>')
    today = EDITION.get("date") or dt.datetime.now(VN).date()
    redirect = ""
    if redirect_script:
        redirect = """<script>(function(){try{var s=localStorage.getItem('prim-lang');var n=(navigator.language||'').toLowerCase();if(s==='en'||(!s&&n.indexOf('vi')!==0)){location.replace('""" + BASE + """/en/');}}catch(e){}})();</script>"""
    og = f'<meta property="og:image" content="{SITE_URL}{BASE}{og_image}">' if og_image else ""
    return f"""<!doctype html>
<html lang="{lang}" data-theme="auto">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{SITE_URL}{L(lang, path)}">
<link rel="alternate" hreflang="vi" href="{SITE_URL}{L('vi', path)}">
<link rel="alternate" hreflang="en" href="{SITE_URL}{L('en', path)}">
<link rel="alternate" hreflang="x-default" href="{SITE_URL}{L('en', path)}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE_URL}{L(lang, path)}">
{og}
<link rel="icon" href="{BASE}/assets/favicon.svg" type="image/svg+xml">
<script>(function(){{try{{var m=localStorage.getItem('prim-theme')||'auto';document.documentElement.setAttribute('data-theme',m);}}catch(e){{}}}})();</script>
{redirect}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{BASE}/assets/style.css">
{extra_head}
</head>
<body>
<a class="skip" href="#main">{'Bỏ qua menu' if lang == 'vi' else 'Skip to content'}</a>
<header class="site-header wrap">
  <div class="topbar">
    <span>{esc(fmt_date(today, lang))} · {t['updated']}</span>
    <div class="tools">
      <div class="settings">
        <button type="button" class="btn-outline" id="settings-btn" aria-expanded="false" aria-controls="settings-panel">{ICON_GEAR}<span>{'VI' if lang == 'vi' else 'EN'} · {t['settings']}</span></button>
        <div class="settings-panel" id="settings-panel" hidden>
          <p class="sp-label">{t['language']}</p>
          <div class="seg">
            <a href="{L('vi', path)}" data-lang="vi"{' aria-current="true"' if lang == 'vi' else ''}>Tiếng Việt</a>
            <a href="{L('en', path)}" data-lang="en"{' aria-current="true"' if lang == 'en' else ''}>English</a>
          </div>
          <p class="sp-label">{t['theme']}</p>
          <div class="seg" role="group" aria-label="{t['theme']}">
            <button type="button" data-theme-set="light">{t['light']}</button>
            <button type="button" data-theme-set="dark">{t['dark']}</button>
            <button type="button" data-theme-set="auto">{t['auto']}</button>
          </div>
        </div>
      </div>
      <a class="btn-solid" href="#subscribe">{ICON_USER}<span>{t['subscribe']}</span></a>
    </div>
  </div>
  <div class="masthead">
    <a class="logo" href="{L(lang, '/')}">Prim</a>
    <span class="tagline">{t['tagline']}</span>
  </div>
  <nav class="mainnav" aria-label="{'Menu chính' if lang == 'vi' else 'Main menu'}">{''.join(nav)}</nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer" id="subscribe">
  <div class="wrap footer-inner">
    <div class="footer-about">
      <span class="logo-small">Prim</span>
      <p>{t['about']}</p>
      <p class="footer-links"><a href="{L(lang, '/archive/')}">{t['archive']}</a> · <a href="{other_path}" data-lang="{other}">{'English' if lang == 'vi' else 'Tiếng Việt'}</a></p>
    </div>
    <div class="footer-sub">
      <p class="sp-label">{t['sub_title']}</p>
      {subscribe_form(lang)}
    </div>
  </div>
  <div class="wrap footer-legal">© {dt.datetime.now(VN).year} {t['rights']}</div>
</footer>
<script src="{BASE}/assets/site.js" defer></script>
<script data-goatcounter="{GOAT}" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
"""


def figure(p, lang, cls="media"):
    img = p.get("image")
    if not img:
        return f'<div class="{cls} media-empty" aria-hidden="true"></div>'
    img = img.replace("{lang}", lang)
    src = img if img.startswith("http") else f"{BASE}/posts/{p['slug']}/{img}"
    alt = esc(tr(p.get("image_alt", ""), lang))
    return f'<img class="{cls}" src="{src}" alt="{alt}" loading="lazy">'


def kicker(p, lang, extra=""):
    k = CATS[p["category"]][lang]
    return f'<span class="kicker">{esc(k)}{esc(extra)}</span>'


def post_url(p, lang):
    return L(lang, f"/posts/{p['slug']}/")


def story_card(p, lang, big=False):
    d = p["lang"][lang]
    t = T[lang]
    if big:
        return f"""<article class="hero">
  <div class="hero-text">
    {kicker(p, lang)}
    <h1><a href="{post_url(p, lang)}">{esc(d['title'])}</a></h1>
    <p class="dek">{esc(d.get('dek', ''))}</p>
    <span class="meta">{t['src_end']} · {p.get('read_minutes', 3)} {t['min_read']}</span>
  </div>
  <a class="hero-media" href="{post_url(p, lang)}" tabindex="-1">{figure(p, lang)}</a>
</article>"""
    media = f'<a class="row-media" href="{post_url(p, lang)}" tabindex="-1">{figure(p, lang)}</a>' if p.get("image") else ""
    return f"""<article class="row-story">
  {media}
  <div class="row-text">
    {kicker(p, lang)}
    <h2><a href="{post_url(p, lang)}">{esc(d['title'])}</a></h2>
    <p>{esc(d.get('dek', ''))}</p>
    <span class="meta">{t['src_end']} · <a href="{post_url(p, lang)}">{t['read_more']}</a></span>
  </div>
</article>"""


def latest_list(posts, lang, n=8):
    t = T[lang]
    items = []
    for p in posts[:n]:
        d = p["lang"][lang]
        items.append(f"""<li><a href="{post_url(p, lang)}"><span class="time">{p['local']:%H:%M}</span><span class="lt"><span class="lt-title">{esc(d['title'])}</span><span class="lt-tag">{esc(CATS[p['category']][lang])}</span></span></a></li>""")
    return f"""<aside class="latest" aria-label="{t['latest']}"><h2 class="section-label">{t['latest']}</h2><ul>{''.join(items)}</ul></aside>"""


def sort_key(p):
    return (-p["publish_at"].timestamp(), p.get("rank", 99))


def build_home(live, lang):
    t = T[lang]
    live_sorted = sorted(live, key=sort_key)
    if not live:
        body = f'<div class="wrap"><p>{t["nw_empty"]}</p></div>'
        return page(lang, "/", "Prim", t["about"], body, active="home", redirect_script=(lang == "vi"))
    edition = max(p["edition"] for p in live)
    arts = sorted([p for p in live if p["edition"] == edition and p["type"] == "article"], key=lambda p: p.get("rank", 99))
    hero, rest = (arts[0], arts[1:]) if arts else (None, [])
    main = []
    if hero:
        main.append(story_card(hero, lang, big=True))
    main.extend(story_card(p, lang) for p in rest)
    if rest:
        main.append(f'<p class="more-hint">{t["more"]}</p>')
    body = f"""<div class="wrap layout">
{latest_list(live_sorted, lang)}
<div class="main-col">{''.join(main)}</div>
</div>"""
    og = f"/posts/{hero['slug']}/{hero['image']}".replace("{lang}", lang) if hero and hero.get("image") and not hero["image"].startswith("http") else None
    return page(lang, "/", "Prim", t["about"], body, active="home", redirect_script=(lang == "vi"), og_image=og)


def list_page(lang, path, title, dek, posts, active, extra_by_slug=None):
    t = T[lang]
    cards = []
    for p in posts:
        extra = ""
        if extra_by_slug and p["slug"] in extra_by_slug:
            extra = extra_by_slug[p["slug"]]
        d = p["lang"][lang]
        media = f'<a class="row-media" href="{post_url(p, lang)}" tabindex="-1">{figure(p, lang)}</a>' if p.get("image") else ""
        cards.append(f"""<article class="row-story">
  {media}
  <div class="row-text">
    {kicker(p, lang)}
    <h2><a href="{post_url(p, lang)}">{esc(d['title'])}</a></h2>
    <p>{esc(d.get('dek', ''))}</p>
    <span class="meta">{esc(fmt_date(p['local'].date(), lang, weekday=False))}{extra}</span>
  </div>
</article>""")
    if not cards:
        cards.append(f'<p class="empty">{t["nw_empty"]}</p>')
    body = f"""<div class="wrap narrow-head"><span class="kicker">{esc(title)}</span><h1 class="page-title">{esc(title)}</h1><p class="page-dek">{esc(dek)}</p></div>
<div class="wrap list">{''.join(cards)}</div>"""
    return page(lang, path, title, dek, body, active=active)


def build_noteworthy(live, lang, today):
    t = T[lang]
    path = os.path.join(ROOT, "data", "noteworthy.json")
    entries = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            entries = json.load(f)
    by_slug = {p["slug"]: p for p in live}
    show, extra = [], {}
    for e in sorted(entries, key=lambda e: e["added"], reverse=True):
        added = dt.date.fromisoformat(e["added"])
        if (today - added).days < 7 and e["slug"] in by_slug and e["slug"] not in extra:
            show.append(by_slug[e["slug"]])
            extra[e["slug"]] = f" · {t['added']} {fmt_date(added, lang, weekday=False)}"
    return list_page(lang, "/noteworthy/", t["nw_title"], t["nw_dek"], show, "noteworthy", extra)


def build_analysis(live, lang):
    t = T[lang]
    posts = sorted([p for p in live if p.get("analysis")], key=sort_key)
    return list_page(lang, "/analysis/", t["an_title"], t["an_dek"], posts, "analysis")


def build_archive(live, lang):
    t = T[lang]
    return list_page(lang, "/archive/", t["archive"], t["ar_dek"], sorted(live, key=sort_key), "")


TV_SYMBOLS = [
    ("FOREXCOM:SPXUSD", "S&P 500"), ("FOREXCOM:DJI", "Dow Jones"), ("FOREXCOM:NSXUSD", "Nasdaq 100"),
    ("OANDA:JP225USD", "Nikkei 225"), ("OANDA:HK33HKD", "Hang Seng"), ("OANDA:XAUUSD", "Gold"),
    ("TVC:UKOIL", "Brent"), ("TVC:USOIL", "WTI"), ("FX_IDC:USDVND", "USD/VND"),
]


TECH_ELEC = [
    ("NASDAQ:NVDA", "Nvidia"), ("NASDAQ:AAPL", "Apple"), ("NASDAQ:AVGO", "Broadcom"), ("NYSE:TSM", "TSMC (ADR)"),
    ("NASDAQ:AMD", "AMD"), ("NASDAQ:MU", "Micron"), ("NASDAQ:ASML", "ASML"), ("NASDAQ:QCOM", "Qualcomm"),
    ("NASDAQ:CSCO", "Cisco"), ("NYSE:ANET", "Arista Networks"), ("NASDAQ:TXN", "Texas Instruments"),
    ("NASDAQ:AMAT", "Applied Materials"), ("NASDAQ:LRCX", "Lam Research"), ("NASDAQ:KLAC", "KLA"),
    ("NASDAQ:ADI", "Analog Devices"), ("NASDAQ:INTC", "Intel"), ("NASDAQ:MRVL", "Marvell"),
    ("NYSE:DELL", "Dell"), ("NASDAQ:SMCI", "Super Micro"), ("NASDAQ:WDC", "Western Digital"),
    ("NASDAQ:STX", "Seagate"), ("NASDAQ:SNDK", "SanDisk"),
]
TECH_SVC = [
    ("NASDAQ:MSFT", "Microsoft"), ("NASDAQ:GOOGL", "Alphabet"), ("NASDAQ:META", "Meta"), ("NYSE:ORCL", "Oracle"),
    ("NASDAQ:NFLX", "Netflix"), ("NASDAQ:PLTR", "Palantir"), ("NYSE:CRM", "Salesforce"), ("NYSE:IBM", "IBM"),
    ("NYSE:NOW", "ServiceNow"), ("NASDAQ:ADBE", "Adobe"), ("NYSE:ACN", "Accenture"), ("NASDAQ:INTU", "Intuit"),
    ("NASDAQ:APP", "AppLovin"), ("NASDAQ:PANW", "Palo Alto Networks"), ("NASDAQ:CRWD", "CrowdStrike"),
    ("NASDAQ:FTNT", "Fortinet"), ("NYSE:SNOW", "Snowflake"), ("NASDAQ:DDOG", "Datadog"),
    ("NASDAQ:CRWV", "CoreWeave"), ("NASDAQ:ADP", "ADP"),
]


HM_COUNT = 5  # companies per group shown in the heatmap (test phase; raise to show more)


def hm_symbols():
    return TECH_ELEC[:HM_COUNT] + TECH_SVC[:HM_COUNT]


def hm_color(c):
    for lim, col in ((3, "#056656"), (2, "#089981"), (1, "#42bd7f"), (0.05, "#7fcfa5")):
        if c >= lim:
            return col
    for lim, col in ((-3, "#991f29"), (-2, "#f23645"), (-1, "#f77c80"), (-0.05, "#f5a3a6")):
        if c <= lim:
            return col
    return "#c1c4cd"


def tech_heatmap(lang):
    t = T[lang]
    path = os.path.join(ROOT, "data", "tech_heatmap.json")
    data = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    items = data.get("items", {})
    if not items:
        return f'<p class="note">{t["hm_wait"]}</p>'
    groups = []
    for key, lst in (("tab_elec", TECH_ELEC), ("tab_svc", TECH_SVC)):
        tiles = []
        for i, (sym, name) in enumerate(lst[:HM_COUNT]):
            it = items.get(sym)
            tk = sym.split(":")[1]
            url = "https://www.tradingview.com/symbols/" + sym.replace(":", "-") + "/"
            big = " big" if i < 2 else ""
            if not it:
                tiles.append(f'<a class="hm-tile{big}" style="background:#c1c4cd" href="{url}" target="_blank" rel="noopener" title="{esc(name)}"><b>{tk}</b><span>—</span></a>')
                continue
            c = it["chg"]
            pct = f"{c:+.2f}%"
            price = f"{it['price']:,.2f}"
            if lang == "vi":
                pct = pct.replace(".", ",").replace("-", "−")
                price = price.replace(",", "X").replace(".", ",").replace("X", ".")
            else:
                pct = pct.replace("-", "−")
            tiles.append(f'<a class="hm-tile{big}" style="background:{hm_color(c)}" href="{url}" target="_blank" rel="noopener" title="{esc(name)} · {price} USD · {pct}"><b>{tk}</b><span>{pct}</span></a>')
        groups.append(f'<section class="hm-group"><h3 class="section-label">{t[key]}</h3><div class="hm-grid">{"".join(tiles)}</div></section>')
    upd = data.get("updated", "")
    if upd:
        u = dt.datetime.fromisoformat(upd).astimezone(VN)
        upd = f"{u:%H:%M} {fmt_date(u.date(), lang, weekday=False)} (GMT+7)"
    css = """<style>.hm-group{margin:18px 0}.hm-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));grid-auto-rows:72px;grid-auto-flow:dense;gap:3px;margin-top:8px}
.hm-tile{display:flex;flex-direction:column;justify-content:center;align-items:center;color:#fff;font-family:Arial,sans-serif;text-decoration:none;border-radius:2px}
.hm-tile b{font-size:15px}.hm-tile span{font-size:13px}.hm-tile.big{grid-column:span 2;grid-row:span 2}.hm-tile.big b{font-size:24px}.hm-tile.big span{font-size:18px}
.hm-tile:hover{outline:2px solid var(--fg)}</style>"""
    return css + f'<h3 class="h3 hm-title">{t["hm_title"]}</h3>' + "".join(groups) + f'<p class="note">{t["hm_note"]} {upd}</p>'


def tv_widget(name, cfg, height):
    return f"""<div class="tv-box" style="height:{height}px"><div class="tradingview-widget-container" style="height:100%;width:100%"><div class="tradingview-widget-container__widget" style="height:100%;width:100%"></div>
<script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-{name}.js" async>
{json.dumps(cfg, ensure_ascii=False)}
</script></div></div>"""


def build_market(lang):
    t = T[lang]
    loc = "vi_VN" if lang == "vi" else "en"
    gold = "Vàng" if lang == "vi" else "Gold"
    syms = [{"proName": s, "title": (gold if n == "Gold" else n)} for s, n in TV_SYMBOLS]
    tape = tv_widget("ticker-tape", {"symbols": syms, "showSymbolLogo": False, "isTransparent": True, "displayMode": "adaptive", "colorTheme": "light", "locale": loc}, 78)
    chart = tv_widget("advanced-chart", {"autosize": True, "symbol": "FOREXCOM:SPXUSD", "interval": "D", "timezone": "Asia/Ho_Chi_Minh", "theme": "light", "style": "1", "locale": loc, "allow_symbol_change": True, "hide_side_toolbar": True, "support_host": "https://www.tradingview.com"}, 460)
    heat = tv_widget("stock-heatmap", {"dataSource": "SPX500", "grouping": "sector", "blockSize": "market_cap_basic", "blockColor": "change", "locale": loc, "colorTheme": "light", "hasTopBar": False, "isDataSetEnabled": False, "isZoomEnabled": True, "hasSymbolTooltip": True, "isMonoSize": False, "width": "100%", "height": "100%"}, 460)
    tabs = [{"title": t[k], "originalTitle": t[k], "symbols": [{"s": s_, "d": d_} for s_, d_ in lst]}
            for k, lst in (("tab_elec", TECH_ELEC), ("tab_svc", TECH_SVC))]
    tech = tv_widget("market-overview", {"colorTheme": "light", "dateRange": "12M", "showChart": True, "locale": loc, "width": "100%", "height": "100%", "largeChartUrl": "", "isTransparent": False, "showSymbolLogo": True, "showFloatingTooltip": True, "tabs": tabs}, 1100)
    tech_sec = f"""<div class="rule"></div>
<div class="mk-head"><h2 class="h2">{t['tech_title']}</h2></div>
<p class="note">{t['tech_dek']}</p>
{tech_heatmap(lang)}
{tech}"""
    mdir = os.path.join(ROOT, "data", "market")
    files = sorted(f for f in os.listdir(mdir) if f.endswith(".json")) if os.path.isdir(mdir) else []
    tables = ""
    if files:
        with open(os.path.join(mdir, files[-1]), encoding="utf-8") as f:
            m = json.load(f)
        d = dt.date.fromisoformat(m["date"])
        blocks = []
        for tb in m["tables"]:
            rows = []
            for r in tb["rows"]:
                chg = tr(r.get("change", "—"), lang)
                cls = "up" if chg.startswith("+") else "down" if chg.startswith(("−", "-")) else ""
                rows.append(f'<tr><td class="nm">{esc(tr(r["name"], lang))}</td><td class="n">{esc(tr(r["value"], lang))}</td><td class="n {cls}">{esc(chg)}</td><td class="nt">{esc(tr(r.get("note", ""), lang))}</td></tr>')
            blocks.append(f"""<section class="mk-table"><h3 class="section-label">{esc(tr(tb['title'], lang))}</h3><div class="tablewrap"><table>
<thead><tr><th>{t['col_name']}</th><th>{t['col_val']}</th><th>{t['col_chg']}</th><th>{t['col_note']}</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div></section>""")
        tables = f"""<div class="rule"></div>
<div class="mk-head"><h2 class="h2">{t['mk_close']} {esc(fmt_date(d, lang, weekday=False))}</h2><span class="meta">{t['mk_daily']}</span></div>
<div class="mk-tables">{''.join(blocks)}</div>
<p class="note">{esc(tr(m.get('note', ''), lang))}</p>"""
    body = f"""<div class="wrap market">
<div class="narrow-head flush"><span class="kicker">{t['market']}</span><h1 class="page-title">{t['mk_title']}</h1><p class="page-dek">{t['mk_dek']}</p></div>
{tape}
<div class="mk-grid">{chart}{heat}</div>
{tech_sec}
{tables}
</div>"""
    return page(lang, "/market/", t["market"], t["mk_dek"], body, active="market")


def build_post(p, lang):
    t = T[lang]
    d = p["lang"][lang]
    srcs = "".join(f'<li><a href="{esc(s["url"])}" rel="noopener" target="_blank">{esc(tr(s["title"], lang))}</a></li>' for s in p.get("sources", []))
    fig = ""
    if p.get("image"):
        credit = tr(p.get("image_credit", ""), lang)
        fig = f'<figure class="post-figure">{figure(p, lang, cls="post-img")}<figcaption>{esc(credit)}</figcaption></figure>'
    low = tr(p.get("low_reliability", ""), lang)
    low_html = f'<p class="low-rel">* {esc(low)}</p>' if low else ""
    kind = f" · {t['brief']}" if p["type"] == "brief" else ""
    other = "en" if lang == "vi" else "vi"
    body = f"""<article class="post">
<div class="post-top">{kicker(p, lang, kind)}<span class="langswitch"><a href="{post_url(p, 'vi')}" data-lang="vi"{' aria-current="true"' if lang == 'vi' else ''}>VI</a><a href="{post_url(p, 'en')}" data-lang="en"{' aria-current="true"' if lang == 'en' else ''}>EN</a></span></div>
<h1 class="post-title">{esc(d['title'])}</h1>
{f'<p class="post-dek">{esc(d["dek"])}</p>' if d.get('dek') else ''}
<p class="post-meta">Prim · {esc(fmt_date(p['local'].date(), lang))}, {p['local']:%H:%M} (GMT+7) · {p.get('read_minutes', 3)} {t['min_read']}</p>
{fig}
<div class="prose">{d['html']}</div>
<section class="post-sources"><h2 class="section-label">{t['sources']}</h2><ol>{srcs}</ol></section>
{low_html}
{feedback_form(p, lang)}
</article>"""
    og = f"/posts/{p['slug']}/{p['image']}".replace("{lang}", lang) if p.get("image") and not p["image"].startswith("http") else None
    return page(lang, f"/posts/{p['slug']}/", d["title"], d.get("dek", d["title"]), body, og_image=og)


def write(rel, content):
    if BASE and rel.startswith(BASE + "/"):
        rel = rel[len(BASE):]
    path = os.path.join(OUT, rel.lstrip("/"))
    if path.endswith("/"):
        path = os.path.join(path, "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def main():
    now = now_utc()
    today = now.astimezone(VN).date()
    posts = load_posts()
    live = [p for p in posts if is_live(p, now)]
    if live:
        EDITION["date"] = dt.date.fromisoformat(str(max(p["edition"] for p in live)))
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    urls = []
    for lang in ("vi", "en"):
        write(L(lang, "/"), build_home(live, lang))
        write(L(lang, "/noteworthy/"), build_noteworthy(live, lang, today))
        write(L(lang, "/analysis/"), build_analysis(live, lang))
        write(L(lang, "/archive/"), build_archive(live, lang))
        write(L(lang, "/market/"), build_market(lang))
        urls += [L(lang, x) for x in ("/", "/noteworthy/", "/analysis/", "/archive/", "/market/")]
        for p in live:
            write(post_url(p, lang), build_post(p, lang))
            urls.append(post_url(p, lang))
    for p in live:  # copy graphics once, shared by both languages
        for fn in os.listdir(p["dir"]):
            if fn.split(".")[-1].lower() in ("svg", "png", "jpg", "jpeg", "webp"):
                dst = os.path.join(OUT, "posts", p["slug"], fn)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy(os.path.join(p["dir"], fn), dst)
    nf = f"""<div class="wrap narrow-head"><h1 class="page-title">404 · {T['vi']['notfound']} / {T['en']['notfound']}</h1><p class="page-dek"><a href="{BASE}/">{T['vi']['back']}</a> · <a href="{BASE}/en/">{T['en']['back']}</a></p></div>"""
    write("/404.html", page("vi", "/", "404", T["vi"]["notfound"], nf))
    sm = "".join(f"<url><loc>{SITE_URL}{u}</loc></url>" for u in urls)
    write("/sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    write("/robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}{BASE}/sitemap.xml\n")
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    held = [p["slug"] for p in posts if p.get("hold")]
    pending = [p["slug"] for p in posts if not p.get("hold") and p["publish_at"] > now]
    print(f"now={now.isoformat()} live={len(live)} pending={len(pending)} held={len(held)}")
    if pending:
        print("pending:", ", ".join(pending))
    if held:
        print("held:", ", ".join(held))


if __name__ == "__main__":
    sys.exit(main())
