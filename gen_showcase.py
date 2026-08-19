import json, os

BASE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE, 'data/manifest.json')) as f:
    manifest = json.load(f)

CAT_META = {
    "retro": {"label": "复古软件仿真"},
    "anime": {"label": "二次元 / 游戏角色"},
    "bundle": {"label": "dsh-web-ui 官方合集"},
}

items_sorted = sorted(manifest, key=lambda x: -x.get("stars", 0))

# Podium reflects TRUE star ranking, always — no pinning, no rotation. It's a leaderboard.
featured = items_sorted[:3]
rest = items_sorted[3:]

# The hero banner is a separate, decorative rotating carousel — decoupled from ranking.
# The whale-girl skin (dsh-deep-whale) is guaranteed to be in the pool (the user likes
# its art), padded out with a few other high-star items for variety. It auto-rotates
# client-side, so this is just the candidate pool, not a "top N" claim.
HERO_PIN_ID = "dsh-deep-whale"
hero_pinned = next((m for m in items_sorted if m["id"] == HERO_PIN_ID), None)
hero_others = [m for m in items_sorted if m["id"] != HERO_PIN_ID and m.get("images")][:4]
hero_pool = ([hero_pinned] if hero_pinned and hero_pinned.get("images") else []) + hero_others

cat_counts = {k: sum(1 for m in manifest if m["category"] == k) for k in CAT_META}

def fmt_stars(n):
    if n >= 1000:
        return f"{n/1000:.1f}k".replace(".0k", "k")
    return str(n)

STAR_SVG = '<svg viewBox="0 0 16 16" width="12" height="12" fill="currentColor"><path d="M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.75.75 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z"></path></svg>'

def thumb_path(path):
    """Small pre-generated -thumb.jpg for card grids / lightbox strip; falls back
    to the full image for GIFs and anything without a thumb (safe, never 404s)."""
    if not path.lower().endswith(('.jpg', '.jpeg')):
        return path
    base, ext = os.path.splitext(path)
    candidate = f"{base}-thumb{ext}"
    return candidate if os.path.exists(os.path.join(BASE, candidate)) else path

def card_html(item, idx):
    stars = fmt_stars(item.get("stars", 0))
    desc = item["description"]
    repo = item["repo"]
    imgs = item.get("images", [])
    cat = item["category"]
    accent = item.get("accent", "#8b8fa3")
    cat_label = CAT_META[cat]["label"]

    if imgs:
        media = f'<div class="card-media"><img src="{thumb_path(imgs[0])}" alt="{repo}" loading="lazy"></div>'
        count_badge = f'<span class="img-count">{len(imgs)} 图</span>' if len(imgs) > 1 else ''
    else:
        media = '<div class="card-media card-media-empty"><span>无图</span></div>'
        count_badge = ''

    return f'''<div class="card" data-idx="{idx}" data-cat="{cat}" tabindex="0" role="button" style="--accent:{accent}">
      {media}
      {count_badge}
      <div class="card-body">
        <span class="cat-tag">{cat_label}</span>
        <span class="repo">{repo}</span>
        <p class="desc">{desc}</p>
        <div class="card-bottom">
          <span class="stars">{STAR_SVG}{stars}</span>
        </div>
      </div>
    </div>'''

def podium_html(item, idx, rank):
    stars = fmt_stars(item.get("stars", 0))
    desc = item["description"]
    repo = item["repo"]
    imgs = item.get("images", [])
    cat = item["category"]
    accent = item.get("accent", "#8b8fa3")
    cat_label = CAT_META[cat]["label"]

    if imgs:
        # rank 1 renders biggest — the 440px thumb looks soft blown up that large, use the full image
        src = imgs[0] if rank == 1 else thumb_path(imgs[0])
        media = f'<div class="card-media"><img src="{src}" alt="{repo}" loading="lazy"></div>'
        count_badge = f'<span class="img-count">{len(imgs)} 图</span>' if len(imgs) > 1 else ''
    else:
        media = '<div class="card-media card-media-empty"><span>无图</span></div>'
        count_badge = ''

    return f'''<div class="card podium-item rank-{rank}" data-idx="{idx}" data-cat="{cat}" tabindex="0" role="button" style="--accent:{accent}">
      <span class="rank-badge">TOP {rank}</span>
      {media}
      {count_badge}
      <div class="card-body">
        <span class="cat-tag">{cat_label}</span>
        <span class="repo">{repo}</span>
        <p class="desc">{desc}</p>
        <div class="card-bottom">
          <span class="stars">{STAR_SVG}{stars}</span>
        </div>
      </div>
    </div>'''

# podium order in DOM: rank2 (left), rank1 (center), rank3 (right)
podium_order = [(featured[1], 1, 2), (featured[0], 0, 1), (featured[2], 2, 3)]
podium_html_str = "\n".join(podium_html(item, idx, rank) for item, idx, rank in podium_order)
rest_html = "\n".join(card_html(i, idx + 3) for idx, i in enumerate(rest))
data_js = json.dumps(featured + rest, ensure_ascii=False)

chips = " ".join(
    '<button class="chip" data-cat="{}">{} <em>{}</em></button>'.format(k, v['label'], cat_counts[k])
    for k, v in CAT_META.items()
)

total_count = len(manifest)
hero_pool_urls = [m["images"][0] for m in hero_pool if m.get("images")]
hero_slides = "".join(
    f'<img src="{url}" alt="" class="{"active" if i == 0 else ""}">'
    for i, url in enumerate(hero_pool_urls)
)
hero_bleed_html = f'<div class="hero-bleed" id="heroBleed">{hero_slides}</div>' if hero_pool_urls else ''
hero_pool_js = json.dumps(hero_pool_urls, ensure_ascii=False)

html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>求索衣橱 · DSH 皮肤策展</title>
<style>
  :root {{
    --bg: #08090a;
    --panel: #131413;
    --border: rgba(255,255,255,.09);
    --text: #f2f4f0;
    --text-dim: #8d928d;
    --neon: #4dff6a;
    --neon-dim: #2c8f3d;
    --gold: #f0b429;
    --live: #4a4d5e;
  }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  ::selection {{ background: var(--neon); color: #08090a; }}
  body {{
    margin: 0;
    font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
    position: relative;
  }}

  /* living background — subtle, restrained, not a hero-page shader */
  .bg-living {{ position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; }}
  .bg-vignette {{ position: absolute; inset: -10%; background: radial-gradient(ellipse at 20% 100%, rgba(77,255,106,.07), transparent 55%); animation: breathe 14s ease-in-out infinite; }}
  @keyframes breathe {{ 0%,100% {{ opacity: .85; }} 50% {{ opacity: 1; }} }}
  .bg-grain {{ position: absolute; inset: 0; opacity: .05; background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E"); }}

  .hero {{
    position: relative; z-index: 2; overflow: hidden;
    background: #000;
    border-bottom: 1px solid var(--border);
  }}
  .hero-halftone {{
    position: absolute; inset: 0;
    background-image: radial-gradient(circle, rgba(77,255,106,.55) 1.4px, transparent 1.6px);
    background-size: 13px 13px;
    -webkit-mask-image: linear-gradient(100deg, rgba(0,0,0,.9) 0%, rgba(0,0,0,.25) 55%, transparent 78%);
            mask-image: linear-gradient(100deg, rgba(0,0,0,.9) 0%, rgba(0,0,0,.25) 55%, transparent 78%);
    opacity: .55;
  }}
  .hero-bleed {{
    position: absolute; top: 0; right: 0; bottom: 0; width: 46%;
    overflow: hidden;
    -webkit-mask-image: linear-gradient(90deg, transparent, #000 34%);
            mask-image: linear-gradient(90deg, transparent, #000 34%);
  }}
  .hero-bleed img {{
    position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: center 20%;
    filter: grayscale(.15) contrast(1.08); opacity: 0; z-index: 0;
    transform: translateX(14%) scale(1.05);
    transition: transform .9s cubic-bezier(.65,0,.35,1), opacity .5s ease;
  }}
  .hero-bleed img.active {{ opacity: .92; transform: translateX(0) scale(1); z-index: 2; }}
  .hero-bleed img.leaving-l {{ opacity: .92; transform: translateX(-14%) scale(1.05); z-index: 1; }}
  .hero-bleed img.leaving-r {{ opacity: .92; transform: translateX(14%) scale(1.05); z-index: 1; }}
  .hero-bleed img.wait-l {{ transform: translateX(-14%) scale(1.05); }}
  .hero-bleed::after {{ content: ''; position: absolute; inset: 0; background: linear-gradient(180deg, transparent 50%, rgba(0,0,0,.85) 100%); z-index: 1; }}
  .hero-inner {{ position: relative; z-index: 2; max-width: 1220px; margin: 0 auto; padding: 60px 32px 26px; }}
  .kicker-row {{ display: flex; align-items: center; flex-wrap: wrap; gap: 18px; margin-bottom: 14px; }}
  .kicker {{ font-size: 11px; letter-spacing: .22em; color: var(--neon); text-transform: uppercase; font-weight: 800; margin: 0; }}
  .quick-links {{ display: flex; gap: 14px; }}
  .quick-links a {{
    display: inline-flex; align-items: center; gap: 5px;
    color: var(--text-dim); text-decoration: none; font-size: 12px; font-weight: 600;
    transition: color .15s;
  }}
  .quick-links a:hover {{ color: var(--neon); }}
  .hero-inner h1 {{
    margin: 0 0 16px; font-size: clamp(46px, 8vw, 88px); font-weight: 900; letter-spacing: -.03em; line-height: .96;
    color: var(--text); text-transform: uppercase;
  }}
  .hero-inner h1 .hl {{
    display: inline-block; color: #08090a; background: var(--neon);
    padding: 0 10px; box-shadow: 6px 6px 0 rgba(77,255,106,.25);
  }}
  .disclaimer {{ margin: 0 0 26px; color: var(--text-dim); font-size: 14px; max-width: 560px; line-height: 1.6; }}

  .filter-bar {{ display: flex; gap: 8px; flex-wrap: wrap; max-width: 1220px; margin: 0 auto; padding: 22px 32px 0; }}
  .chip {{ background: var(--panel); border: 1.5px solid var(--border); color: var(--text-dim); padding: 9px 18px; border-radius: 999px; font-size: 14px; font-weight: 700; cursor: pointer; transition: all .15s; }}
  .chip em {{ font-style: normal; opacity: .7; margin-left: 4px; }}
  .chip.active {{ color: #08090a; border-color: var(--neon); background: var(--neon); }}
  .chip:hover {{ border-color: var(--neon); }}

  main {{ position: relative; z-index: 2; max-width: 1220px; margin: 0 auto; padding: 26px 32px 140px; }}

  .podium {{ display: grid; grid-template-columns: 1fr 1.28fr 1fr; align-items: end; gap: 18px; margin-bottom: 40px; }}
  .podium-item.rank-1 {{ transform: translateY(-14px); }}
  .podium-item.rank-1 .card-media {{ aspect-ratio: 16/11; }}
  .podium-item.rank-1 .desc {{ font-size: 16.5px; }}
  .podium-item.rank-1 .stars {{ font-size: 17px; }}
  .rank-badge {{ position: absolute; top: 10px; left: 10px; z-index: 2; font-size: 11px; font-weight: 800; color: #08090d; background: var(--gold); padding: 4px 11px; border-radius: 999px; }}

  .card-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 16px; }}
  .card {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 16px; overflow: hidden; cursor: pointer; position: relative;
    transition: transform .18s cubic-bezier(.2,.8,.2,1), box-shadow .18s, border-color .18s;
    opacity: 0; transform: translateY(14px);
    animation: cardIn .5s cubic-bezier(.2,.7,.2,1) forwards;
  }}
  @keyframes cardIn {{ to {{ opacity: 1; transform: translateY(0); }} }}
  .card.hidden {{ display: none; }}
  .card:hover, .card:focus {{ transform: translateY(-5px); box-shadow: 0 18px 36px -14px color-mix(in srgb, var(--accent) 60%, transparent); border-color: var(--accent); outline: none; }}
  .card-media {{ aspect-ratio: 16/10; background: #08080c; overflow: hidden; position: relative; }}
  .card-media img {{ width: 100%; height: 100%; object-fit: cover; display: block; transition: transform .4s; }}
  .card:hover .card-media img {{ transform: scale(1.06); }}
  .card-media-empty {{ display: flex; align-items: center; justify-content: center; color: var(--text-dim); font-size: 13px; background: repeating-linear-gradient(45deg, #0e0e14, #0e0e14 10px, #131319 10px, #131319 20px); }}
  .img-count {{ position: absolute; top: 10px; right: 10px; z-index: 2; background: rgba(0,0,0,.6); color: #fff; font-size: 11px; font-weight: 700; padding: 3px 9px; border-radius: 999px; }}
  .card-body {{ padding: 15px 16px 16px; }}
  .cat-tag {{ display: inline-block; font-size: 11px; font-weight: 800; color: var(--accent); background: color-mix(in srgb, var(--accent) 18%, var(--panel)); padding: 3px 10px; border-radius: 999px; margin-bottom: 9px; }}
  .repo {{ display: block; font-size: 12px; color: var(--text-dim); font-family: ui-monospace, monospace; margin-bottom: 6px; }}
  .desc {{ margin: 0 0 13px; font-size: 15px; line-height: 1.55; color: var(--text); min-height: 47px; }}
  .card-bottom {{ display: flex; justify-content: flex-end; }}
  .stars {{ display: inline-flex; align-items: center; gap: 4px; font-size: 13px; font-weight: 800; color: var(--gold); }}

  footer {{ position: relative; z-index: 2; max-width: 1220px; margin: 0 auto; padding: 20px 32px 40px; color: var(--text-dim); font-size: 12px; border-top: 1px solid var(--border); }}
  footer a {{ color: var(--neon); }}

  .fitting-room {{ position: fixed; bottom: 22px; right: 22px; z-index: 50; width: 220px; transform: translateY(140px) rotate(3deg); opacity: 0; animation: fitIn .7s .5s cubic-bezier(.34,1.56,.64,1) forwards; }}
  @keyframes fitIn {{ to {{ transform: translateY(0) rotate(0); opacity: 1; }} }}
  .fr-card {{ border-radius: 16px; overflow: hidden; box-shadow: 0 16px 40px -10px rgba(0,0,0,.5), 0 2px 8px rgba(0,0,0,.3); border: 2px solid var(--live); background: var(--panel); transition: border-color .28s, transform .18s; }}
  .fr-card.pop {{ transform: scale(1.04); }}
  .fr-titlebar {{ display: flex; align-items: center; gap: 7px; padding: 9px 11px; background: var(--live); transition: background .28s ease; }}
  .fr-dot {{ width: 7px; height: 7px; border-radius: 50%; background: rgba(255,255,255,.6); }}
  .fr-label {{ margin-left: auto; font-size: 10.5px; color: #fff; font-weight: 800; opacity: .95; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 140px; }}
  .fr-body {{ padding: 11px; display: flex; flex-direction: column; gap: 6px; background: #101018; }}
  .fr-bubble {{ font-size: 11px; padding: 6px 9px; border-radius: 10px; max-width: 80%; line-height: 1.4; }}
  .fr-bubble.them {{ background: #1c1c26; color: #9c9caa; align-self: flex-start; border-bottom-left-radius: 3px; }}
  .fr-bubble.me {{ background: var(--live); color: #fff; align-self: flex-end; border-bottom-right-radius: 3px; transition: background .28s ease; font-weight: 600; }}
  .fr-input {{ margin-top: 2px; height: 20px; border-radius: 999px; background: #1c1c26; border: 1px solid var(--border); }}
  .fr-tag {{ text-align: center; font-size: 10px; color: #fff; background: var(--live); padding: 5px 0; letter-spacing: .02em; font-weight: 700; transition: background .28s ease; }}

  .dock {{
    position: fixed; bottom: 22px; left: 22px; z-index: 50;
    display: flex; gap: 8px;
    animation: fitIn .7s .7s cubic-bezier(.34,1.56,.64,1) both;
  }}
  .dock-btn {{
    display: inline-flex; align-items: center; gap: 7px;
    background: var(--panel); border: 1px solid var(--border); color: var(--text);
    padding: 11px 16px; border-radius: 999px; font-size: 13px; font-weight: 700;
    cursor: pointer; text-decoration: none;
    box-shadow: 0 10px 26px -10px rgba(0,0,0,.5);
    transition: border-color .15s, transform .15s, background .15s;
  }}
  .dock-btn:hover {{ border-color: var(--neon); transform: translateY(-2px); background: color-mix(in srgb, var(--neon) 14%, var(--panel)); }}
  #shareBtn.copied {{ border-color: var(--neon); color: var(--neon); }}
  @media (max-width: 640px) {{ .dock {{ display: none; }} }}

  .lightbox-overlay {{ display: none; position: fixed; inset: 0; background: rgba(0,0,0,.7); backdrop-filter: blur(3px); z-index: 100; align-items: center; justify-content: center; padding: 24px; }}
  .lightbox-overlay.open {{ display: flex; }}
  .lightbox {{ background: var(--panel); border: 1px solid var(--border); border-radius: 20px; max-width: 940px; width: 100%; max-height: 90vh; overflow-y: auto; position: relative; box-shadow: 0 30px 80px -20px rgba(0,0,0,.6); }}
  .lightbox-close {{ position: absolute; top: 14px; right: 14px; background: rgba(0,0,0,.5); color: #fff; border: none; width: 32px; height: 32px; border-radius: 50%; font-size: 18px; cursor: pointer; z-index: 3; }}
  .lightbox-media {{ width: 100%; max-height: 56vh; background: #000; display: flex; align-items: center; justify-content: center; overflow: hidden; position: relative; }}
  .lightbox-media img {{ width: 100%; max-height: 56vh; object-fit: contain; display: block; }}
  .lightbox-media-empty {{ width: 100%; aspect-ratio: 16/9; display: flex; align-items: center; justify-content: center; color: var(--text-dim); font-size: 14px; }}
  .lightbox-nav {{ position: absolute; top: 50%; transform: translateY(-50%); background: rgba(0,0,0,.5); color: #fff; border: none; width: 40px; height: 40px; border-radius: 50%; font-size: 20px; cursor: pointer; z-index: 2; }}
  .lightbox-nav.prev {{ left: 12px; }}
  .lightbox-nav.next {{ right: 12px; }}
  .lightbox-thumbs {{ display: flex; gap: 8px; padding: 12px 26px 0; overflow-x: auto; }}
  .lightbox-thumbs img {{ width: 62px; height: 40px; object-fit: cover; border-radius: 6px; cursor: pointer; border: 2px solid transparent; opacity: .55; flex-shrink: 0; }}
  .lightbox-thumbs img.active {{ border-color: var(--neon); opacity: 1; }}
  .lightbox-body {{ padding: 20px 26px 26px; }}
  .lightbox-title-row {{ display: flex; align-items: baseline; gap: 12px; margin-bottom: 6px; }}
  .lightbox-title-row h3 {{ margin: 0; font-size: 21px; font-weight: 800; }}
  .lightbox-link {{ color: var(--neon); font-weight: 700; text-decoration: none; font-size: 13px; white-space: nowrap; }}
  .lightbox-link:hover {{ text-decoration: underline; }}
  .lightbox-repo {{ font-family: ui-monospace, monospace; color: var(--text-dim); font-size: 13px; margin-bottom: 14px; }}
  .lightbox-meta {{ display: flex; gap: 10px; align-items: center; margin-bottom: 16px; }}
  .lightbox-stars {{ display: inline-flex; align-items: center; gap: 5px; font-weight: 800; color: var(--gold); font-size: 15px; }}
  .lightbox-desc {{ font-size: 15px; line-height: 1.7; color: var(--text); }}
  .lightbox-item-nav {{
    position: fixed; top: 50%; transform: translateY(-50%);
    background: rgba(255,255,255,.06); color: #fff; border: 1px solid var(--border);
    width: 52px; height: 52px; border-radius: 50%; font-size: 26px; cursor: pointer; z-index: 101;
    transition: background .15s, border-color .15s;
  }}
  .lightbox-item-nav:hover {{ background: var(--neon); color: #08090a; border-color: var(--neon); }}
  .lightbox-item-nav.prev {{ left: 4vw; }}
  .lightbox-item-nav.next {{ right: 4vw; }}
  @media (max-width: 900px) {{ .lightbox-item-nav {{ display: none; }} }}

  @media (prefers-reduced-motion: reduce) {{
    .card, .fitting-room {{ animation: none !important; opacity: 1; transform: none; }}
    .bg-vignette {{ animation: none !important; }}
    .card, .card-media img, .fr-titlebar, .fr-bubble.me, .fr-tag, .fr-card {{ transition: none !important; }}
  }}
  @media (max-width: 720px) {{
    .fitting-room {{ display: none; }}
    .podium {{ grid-template-columns: 1fr; }}
    .podium-item.rank-1 {{ transform: none; order: -1; }}
  }}
</style>
</head>
<body>

<div class="bg-living"><div class="bg-vignette"></div><div class="bg-grain"></div></div>

<div class="hero">
  <div class="hero-halftone"></div>
  {hero_bleed_html}
  <div class="hero-inner">
    <div class="kicker-row">
      <div class="kicker">Unofficial curated directory</div>
      <div class="quick-links">
        <a href="https://github.com/Tully-L/Personal-portfolio/tree/main/public/dsh-skin-showcase" target="_blank" rel="noopener" title="源仓库">
          <svg viewBox="0 0 16 16" width="13" height="13" fill="currentColor"><path d="M8 0c4.42 0 8 3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-1.32-.27-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2-.82-2.2-.82-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A7.995 7.995 0 0 1 0 8c0-4.42 3.58-8 8-8Z"></path></svg>
          仓库
        </a>
        <a href="https://github.com/Tully-L" target="_blank" rel="noopener" title="GitHub 主页">
          <svg viewBox="0 0 16 16" width="13" height="13" fill="currentColor"><path d="M8 0c4.42 0 8 3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-1.32-.27-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2-.82-2.2-.82-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A7.995 7.995 0 0 1 0 8c0-4.42 3.58-8 8-8Z"></path></svg>
          GitHub
        </a>
        <a href="https://tully.top" target="_blank" rel="noopener" title="个人网站">
          <svg viewBox="0 0 16 16" width="13" height="13" fill="currentColor"><path d="M8 0a8 8 0 1 0 0 16A8 8 0 0 0 8 0ZM1.5 8a6.48 6.48 0 0 1 .34-2.08c.52.16 1.13.3 1.8.4A14.7 14.7 0 0 0 3.5 8c0 .58.06 1.15.14 1.68-.67.1-1.28.24-1.8.4A6.48 6.48 0 0 1 1.5 8Zm1.1 3.16c.4-.12.85-.22 1.35-.3.2.72.47 1.37.8 1.92a6.53 6.53 0 0 1-2.15-1.62Zm.9-7.94c.5-.08.95-.18 1.35-.3-.33.55-.6 1.2-.8 1.92-.5-.08-.95-.18-1.35-.3.22-.48.49-.92.8-1.32ZM8 14.5c-.53 0-1.28-.94-1.75-2.6.55-.06 1.14-.1 1.75-.1s1.2.04 1.75.1C9.28 13.56 8.53 14.5 8 14.5Zm2.1-3.94c-.65-.08-1.36-.13-2.1-.13s-1.45.05-2.1.13C5.7 9.9 5.5 8.98 5.5 8s.2-1.9.4-2.56c.65.08 1.36.13 2.1.13s1.45-.05 2.1-.13c.2.66.4 1.58.4 2.56s-.2 1.9-.4 2.56ZM8 1.5c.53 0 1.28.94 1.75 2.6-.55.06-1.14.1-1.75.1s-1.2-.04-1.75-.1C6.72 2.44 7.47 1.5 8 1.5Zm2.85 2.42c.4-.1.85-.22 1.35-.3.31.4.58.84.8 1.32-.4.12-.85.22-1.35.3-.2-.72-.47-1.37-.8-1.92Zm.3 6.44c.31.55.58 1.2.8 1.92-.5.08-.95.18-1.35.3-.2-.72-.47-1.37-.8-1.92.5-.08.95-.18 1.35-.3Zm3.35-2.36a6.48 6.48 0 0 1-.34 2.08c-.52-.16-1.13-.3-1.8-.4.08-.53.14-1.1.14-1.68s-.06-1.15-.14-1.68c.67-.1 1.28-.24 1.8-.4a6.48 6.48 0 0 1 .34 2.08Z"></path></svg>
          tully.top
        </a>
      </div>
    </div>
    <h1>求索<span class="hl">衣橱</span></h1>
    <p class="disclaimer">非官方个人策展，图片版权归各仓库作者所有，仅作非商业展示；如原作者要求下架请通过仓库 issue 联系。★ 为 GitHub Star 数。</p>
  </div>
</div>
<div class="filter-bar">
  <button class="chip active" data-cat="all">全部 <em>{total_count}</em></button>
  {chips}
</div>

<main>
  <div class="podium" id="podiumRow">
    {podium_html_str}
  </div>
  <div class="card-grid" id="cardGrid">
    {rest_html}
  </div>
</main>

<footer>
  <p>数据抓取于 2026-08-19，star 数与许可证以各仓库当前状态为准，不定期人工刷新。</p>
</footer>

<div class="fitting-room" id="fittingRoom" aria-hidden="true">
  <div class="fr-card" id="frCard">
    <div class="fr-titlebar"><span class="fr-dot"></span><span class="fr-dot"></span><span class="fr-dot"></span><span class="fr-label" id="frLabel">试衣间空着</span></div>
    <div class="fr-body">
      <div class="fr-bubble them">今天穿哪件？</div>
      <div class="fr-bubble me" id="frBubbleMe">划过卡片试试看～</div>
      <div class="fr-input"></div>
    </div>
    <div class="fr-tag" id="frTag">把鼠标放上面任意一张卡片</div>
  </div>
</div>

<div class="dock" id="dock">
  <button class="dock-btn" id="shareBtn" title="复制链接分享">
    <svg viewBox="0 0 16 16" width="15" height="15" fill="currentColor"><path d="M13.5 8.75a1.75 1.75 0 1 0-1.53-2.6l-4.44 2.32a1.75 1.75 0 0 0 0 1.06l4.44 2.32a1.75 1.75 0 1 0 .53-.9l-4.19-2.19a1.75 1.75 0 0 0 0-.72l4.19-2.19c.28.46.75.79 1.3.9-.1.03-.2.05-.3.1Z"></path><path d="M4 9.75a1.75 1.75 0 1 1 0-3.5 1.75 1.75 0 0 1 0 3.5Zm8 4.5a1.75 1.75 0 1 1 0-3.5 1.75 1.75 0 0 1 0 3.5ZM12 5.25a1.75 1.75 0 1 1 0-3.5 1.75 1.75 0 0 1 0 3.5Z"></path></svg>
    <span id="shareBtnText">分享</span>
  </button>
  <a class="dock-btn" href="https://github.com/Tully-L/Personal-portfolio/tree/main/public/dsh-skin-showcase" target="_blank" rel="noopener" title="查看源码">
    <svg viewBox="0 0 16 16" width="15" height="15" fill="currentColor"><path d="M8 0c4.42 0 8 3.58 8 8a8.013 8.013 0 0 1-5.45 7.59c-.4.08-.55-.17-.55-.38 0-.27.01-1.13.01-2.2 0-.75-.25-1.23-.54-1.48 1.78-.2 3.65-.88 3.65-3.95 0-.88-.31-1.59-.82-2.15.08-.2.36-1.02-.08-2.12 0 0-.67-.22-2.2.82-.64-.18-1.32-.27-2-.27-.68 0-1.36.09-2 .27-1.53-1.03-2.2-.82-2.2-.82-.44 1.1-.16 1.92-.08 2.12-.51.56-.82 1.28-.82 2.15 0 3.06 1.86 3.75 3.64 3.95-.23.2-.44.55-.51 1.07-.46.21-1.61.55-2.33-.66-.15-.24-.6-.83-1.23-.82-.67.01-.27.38.01.53.34.19.73.9.82 1.13.16.45.68 1.31 2.69.94 0 .67.01 1.3.01 1.49 0 .21-.15.45-.55.38A7.995 7.995 0 0 1 0 8c0-4.42 3.58-8 8-8Z"></path></svg>
    源码
  </a>
</div>

<div class="lightbox-overlay" id="lightboxOverlay">
  <button class="lightbox-item-nav prev" id="lbPrev" title="上一个皮肤" aria-label="上一个皮肤">‹</button>
  <div class="lightbox" id="lightboxBox">
    <button class="lightbox-close" onclick="closeLightbox()">✕</button>
    <div id="lightboxMediaWrap"></div>
    <div class="lightbox-thumbs" id="lightboxThumbs"></div>
    <div class="lightbox-body">
      <div class="lightbox-title-row">
        <h3 id="lbName"></h3>
        <a class="lightbox-link" id="lbLink" href="#" target="_blank" rel="noopener">查看源码 ↗</a>
      </div>
      <div class="lightbox-repo" id="lbRepo"></div>
      <div class="lightbox-meta"><span class="lightbox-stars" id="lbStars"></span></div>
      <p class="lightbox-desc" id="lbDesc"></p>
    </div>
  </div>
  <button class="lightbox-item-nav next" id="lbNext" title="下一个皮肤" aria-label="下一个皮肤">›</button>
</div>

<script>
const DATA = {data_js};
let curItem = null;
let curImgIdx = 0;
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

// hero banner carousel — decorative rotation, not tied to ranking. Slides left/right,
// alternating direction each swap so it doesn't feel like a flat PPT crossfade.
const HERO_POOL = {hero_pool_js};
if (!reduceMotion && HERO_POOL.length > 1) {{
  let heroIdx = 0;
  let fromRight = true;
  setInterval(() => {{
    const els = document.querySelectorAll('#heroBleed img');
    if (!els.length) return;
    const cur = els[heroIdx];
    const nextIdx = (heroIdx + 1) % els.length;
    const next = els[nextIdx];

    // stage the incoming slide on the side it should enter from, instantly (no transition)
    next.style.transition = 'none';
    next.classList.remove('leaving-l', 'leaving-r', 'active', 'wait-l');
    if (fromRight) next.classList.remove('wait-l'); else next.classList.add('wait-l');
    void next.offsetWidth;
    next.style.transition = '';

    cur.classList.remove('active');
    cur.classList.add(fromRight ? 'leaving-l' : 'leaving-r');
    next.classList.add('active');

    setTimeout(() => {{
      cur.style.transition = 'none';
      cur.classList.remove('leaving-l', 'leaving-r');
      void cur.offsetWidth;
      cur.style.transition = '';
    }}, 950);

    heroIdx = nextIdx;
    fromRight = !fromRight;
  }}, 3000);
}}

function fmtStars(n) {{ if (n >= 1000) return (n/1000).toFixed(1).replace(/\\.0$/, '') + 'k'; return String(n); }}
function thumbPath(u) {{ return /\\.jpe?g$/i.test(u) ? u.replace(/(\\.jpe?g)$/i, '-thumb$1') : u; }}

document.querySelectorAll('.card-grid .card').forEach((c, i) => {{ c.style.animationDelay = (Math.min(i, 24) * 0.03) + 's'; }});

function countUp(el, target, dur) {{
  const start = performance.now();
  function tick(now) {{
    const p = Math.min(1, (now - start) / dur);
    el.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
    if (p < 1) requestAnimationFrame(tick);
  }}
  requestAnimationFrame(tick);
}}
countUp(document.getElementById('countSkins'), {total_count}, 800);

// share button — copy current URL, brief confirmation
const shareBtn = document.getElementById('shareBtn');
const shareBtnText = document.getElementById('shareBtnText');
shareBtn.addEventListener('click', async () => {{
  try {{
    await navigator.clipboard.writeText(location.href);
  }} catch (e) {{
    const ta = document.createElement('textarea');
    ta.value = location.href;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand('copy');
    document.body.removeChild(ta);
  }}
  shareBtn.classList.add('copied');
  shareBtnText.textContent = '已复制链接';
  setTimeout(() => {{
    shareBtn.classList.remove('copied');
    shareBtnText.textContent = '分享';
  }}, 1800);
}});

// idle-time prefetch of full-res images, so opening a detail view feels instant
(function prefetchFullImages() {{
  const urls = new Set();
  DATA.forEach(item => (item.images || []).forEach(u => urls.add(u)));
  const list = Array.from(urls);
  let i = 0;
  function loadNext(deadline) {{
    while (i < list.length && (!deadline || deadline.timeRemaining() > 0)) {{
      const img = new Image();
      img.src = list[i];
      i++;
    }}
    if (i < list.length) schedule();
  }}
  function schedule() {{
    if ('requestIdleCallback' in window) requestIdleCallback(loadNext, {{ timeout: 2000 }});
    else setTimeout(() => loadNext(null), 300);
  }}
  window.addEventListener('load', () => setTimeout(schedule, 1200));
}})();

const root = document.documentElement;
const frCard = document.getElementById('frCard');
const frLabel = document.getElementById('frLabel');
const frTag = document.getElementById('frTag');
const frBubbleMe = document.getElementById('frBubbleMe');
const TRY_LINES = ['真适合我', '就是这个感觉', '换这个了', '这颜色不错', '有内味了'];

function tryOn(item) {{
  root.style.setProperty('--live', item.accent);
  frLabel.textContent = item.id;
  frTag.textContent = item.repo;
  frBubbleMe.textContent = TRY_LINES[Math.floor(Math.random() * TRY_LINES.length)];
  if (!reduceMotion) {{
    frCard.classList.remove('pop'); void frCard.offsetWidth; frCard.classList.add('pop');
    setTimeout(() => frCard.classList.remove('pop'), 180);
  }}
}}
function resetRoom() {{
  root.style.setProperty('--live', '#4a4d5e');
  frLabel.textContent = '试衣间空着';
  frTag.textContent = '把鼠标放上面任意一张卡片';
  frBubbleMe.textContent = '划过卡片试试看～';
}}
document.querySelectorAll('.card').forEach(card => {{
  const idx = Number(card.dataset.idx);
  const item = DATA[idx];
  card.addEventListener('mouseenter', () => tryOn(item));
  card.addEventListener('focus', () => tryOn(item));
}});
document.getElementById('cardGrid').addEventListener('mouseleave', resetRoom);
document.getElementById('podiumRow').addEventListener('mouseleave', resetRoom);

const STAR_SVG_JS = '{STAR_SVG}';
let curIdx = 0;

function renderMedia() {{
  const imgs = curItem.images || [];
  const mediaWrap = document.getElementById('lightboxMediaWrap');
  if (imgs.length === 0) {{
    mediaWrap.innerHTML = `<div class="lightbox-media-empty">该仓库没有任何图片资源</div>`;
  }} else {{
    const nav = imgs.length > 1 ? `<button class="lightbox-nav prev" onclick="event.stopPropagation();stepImage(-1)">‹</button><button class="lightbox-nav next" onclick="event.stopPropagation();stepImage(1)">›</button>` : '';
    mediaWrap.innerHTML = `<div class="lightbox-media" style="cursor:pointer" title="点击图片跳转到仓库" onclick="window.open(curItem.url,'_blank')">${{nav}}<img src="${{imgs[curImgIdx]}}" alt=""></div>`;
  }}
  const thumbsEl = document.getElementById('lightboxThumbs');
  thumbsEl.innerHTML = imgs.length > 1 ? imgs.map((u, i) => `<img src="${{thumbPath(u)}}" class="${{i===curImgIdx?'active':''}}" onclick="curImgIdx=${{i}};renderMedia()">`).join('') : '';
}}
function stepImage(delta) {{
  const imgs = curItem.images || [];
  curImgIdx = (curImgIdx + delta + imgs.length) % imgs.length;
  renderMedia();
}}
function openLightbox(idx) {{
  curIdx = idx; curItem = DATA[idx]; curImgIdx = 0; renderMedia();
  document.getElementById('lbName').textContent = curItem.id;
  document.getElementById('lbRepo').textContent = curItem.repo;
  document.getElementById('lbStars').innerHTML = STAR_SVG_JS + fmtStars(curItem.stars || 0);
  document.getElementById('lbDesc').textContent = curItem.description;
  document.getElementById('lbLink').href = curItem.url;
  document.getElementById('lightboxOverlay').classList.add('open');
}}
function switchItem(delta) {{
  openLightbox((curIdx + delta + DATA.length) % DATA.length);
}}
function closeLightbox() {{ document.getElementById('lightboxOverlay').classList.remove('open'); }}
document.querySelectorAll('.card').forEach(card => {{
  card.addEventListener('click', () => openLightbox(Number(card.dataset.idx)));
  card.addEventListener('keydown', (e) => {{ if (e.key === 'Enter' || e.key === ' ') openLightbox(Number(card.dataset.idx)); }});
}});
document.getElementById('lbPrev').addEventListener('click', () => switchItem(-1));
document.getElementById('lbNext').addEventListener('click', () => switchItem(1));
document.getElementById('lightboxOverlay').addEventListener('click', (e) => {{ if (e.target.id === 'lightboxOverlay') closeLightbox(); }});
document.addEventListener('keydown', (e) => {{
  if (!document.getElementById('lightboxOverlay').classList.contains('open')) return;
  if (e.key === 'Escape') closeLightbox();
  if (e.key === 'ArrowLeft') switchItem(-1);
  if (e.key === 'ArrowRight') switchItem(1);
}});

const chipEls = Array.from(document.querySelectorAll('.chip'));
const cards = Array.from(document.querySelectorAll('.card'));
function applyFilter() {{
  const active = chipEls.filter(c => c.classList.contains('active')).map(c => c.dataset.cat);
  const showAll = active.includes('all') || active.length === 0;
  cards.forEach(card => card.classList.toggle('hidden', !showAll && !active.includes(card.dataset.cat)));
}}
chipEls.forEach(chip => {{
  chip.addEventListener('click', () => {{
    if (chip.dataset.cat === 'all') {{
      chipEls.forEach(c => c.classList.toggle('active', c.dataset.cat === 'all'));
    }} else {{
      chip.classList.toggle('active');
      const allChip = chipEls.find(c => c.dataset.cat === 'all');
      const anyOtherActive = chipEls.some(c => c.dataset.cat !== 'all' && c.classList.contains('active'));
      allChip.classList.toggle('active', !anyOtherActive);
    }}
    applyFilter();
  }});
}});
</script>

</body>
</html>
'''

with open(os.path.join(BASE, 'index.html'), 'w') as f:
    f.write(html)

print("written", len(html), "bytes")
