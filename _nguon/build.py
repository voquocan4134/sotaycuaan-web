#!/usr/bin/env python3
"""Dựng website sotaycuaan.com thành trang tĩnh.

Chạy: python3 build.py  ->  ghi ra thư mục dist/ (đưa nguyên thư mục này lên GitHub Pages (kho voquocan4134/sotaycuaan-web)).
- src/pages/*.html : nội dung từng trang, dòng đầu là chú thích JSON (title, desc, path, nav)
- src/assets/      : css, font tự host, ảnh
- ../qua-tang/web/ : trang quà do luồng quà tặng bàn giao, build tự gắn thanh quay về trang chủ
"""
import json, re, shutil, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC, DIST = ROOT / "src", ROOT / "dist"
QUA_SRC = ROOT.parent / "qua-tang" / "web"
DOMAIN = "https://sotaycuaan.com"
MSG = "https://m.me/sotaycuaan"
FB = "https://www.facebook.com/sotaycuaan"
TT = "https://www.tiktok.com/@sotaycuaan"
YT = "https://www.youtube.com/@sotaycuaan"
UPDATED = "08/12/2026"

# Kho quà. "file" = tên file luồng quà gửi sang; "slug" = đường dẫn trên web.
GIFTS = [
    dict(slug="nguon-tien", file="nguon-tien.html", nhom="Chuyện tiền", mau="t1",
         ten="Mất tiền lương, nhà bạn trụ được mấy tháng?", meta="4 nguồn thu · khoảng 3 phút",
         mo="Xem tiền vào nhà đến từ đâu và nếu mất lương thì còn trụ được bao lâu.",
         kw="NGUỒN TIỀN", the="Nếu mai mất lương, nhà bạn trụ được mấy tháng?", nut="Tính thử nhà bạn", loi=[
             "Số tháng nhà bạn còn trụ được nếu lương dừng lại",
             "Thấy mỗi nguồn thu đang chiếm bao nhiêu phần trăm",
             "Biết một việc nên làm trước"],
         icon="sources"),
    dict(slug="tiet-kiem-bac-thang", file="gui-luong-bac-thang.html", nhom="Chuyện tiền", mau="t1",
         ten="Lương về, gửi tiết kiệm sao cho tối ưu?", meta="Điền số · có ngay lịch gửi",
         mo="Điền tiền đang có, chi tiêu và tiền về mỗi tháng, An đề xuất chia sổ để tháng nào cũng có tiền về kèm lãi.",
         kw="TIẾT KIỆM BẬC THANG", the="Lương về, gửi tiết kiệm sao cho tối ưu?", nut="Xem cách gửi tối ưu", loi=['Khoản đang có nên chia sổ thế nào', 'Tiền về mỗi đợt thì mở sổ nào', 'Từ tháng nào bắt đầu có lãi'],
         icon="stairs"),
    dict(slug="gui-tiet-kiem", file="gui-tiet-kiem.html", nhom="Chuyện tiền", mau="t1",
         ten="Có sẵn một khoản, gửi tiết kiệm sao cho tối ưu?", meta="Chia sổ theo kỳ hạn",
         mo="Điền số tiền đang có, xem nên mở sổ kỳ hạn nào và rút gấp thì còn giữ được bao nhiêu lãi.",
         the="Có sẵn một khoản, gửi tiết kiệm sao cho tối ưu?", nut="Xem nên mở sổ nào", loi=[
             "Gợi ý kỳ hạn theo bảng lãi ngân hàng của bạn",
             "Lãi năm đầu khoảng bao nhiêu",
             "Lỡ rút gấp thì còn giữ được bao nhiêu lãi"],
         icon="terms"),
    dict(slug="dau-tu", file="dau-tu.html", nhom="Chuyện tiền", mau="t1",
         ten="Phân bổ cho việc đầu tư như thế nào để tối ưu?", meta="Điền số đang có · vài phút",
         mo="Chọn điều bạn coi trọng, nhập số đang có, xem khoản nào nên mua thêm, khoản nào nên bớt.",
         kw="TỐI ƯU", the="Phân bổ cho việc đầu tư như thế nào để tối ưu?", nut="Xem nên chia ra sao", loi=['Vì sao nên chia sẵn tỷ lệ', 'Mỗi khoản nên có bao nhiêu', 'Mỗi khoản nên mua thêm hay bán bớt bao nhiêu'],
         icon="balance"),
    dict(slug="tu-cham", file="tu-cham-suc-khoe-tai-chinh.html", nhom="Chuyện tiền", mau="t1",
         ten="Tự chấm sức khỏe tài chính", meta="12 câu · khoảng 3 phút",
         mo="Trả lời 12 câu, biết ngay điểm trên thang 100, chỗ nào đang hở và 3 việc nên làm trước.",
         kw="SỨC KHỎE TÀI CHÍNH", the="3 phút biết tài chính nhà bạn đang yếu chỗ nào", nut="Chấm điểm nhà bạn", loi=['Điểm sức khỏe tài chính của nhà bạn, thang 100', 'Biết nhóm nào đang yếu: dòng tiền, phòng thủ, tích lũy hay tương lai', '3 việc nên làm trước, viết sẵn cách làm', 'Không đăng nhập, không hỏi số điện thoại'],
         icon="gauge"),
    dict(slug="checklist", file="checklist-truoc-khi-coc.html", nhom="Chuyện đất", mau="t2",
         ten="8 việc nên làm trước khi xuống cọc", meta="8 bước · cổng công khai",
         mo="Lô đất có dính lộ giới, đất cây xanh hay hành lang điện cao thế không? Tự tra trên cổng công khai của TP.HCM trước khi đưa tiền.",
         kw="CHECKLIST", the="Đừng mất cọc vì lô đất dính quy hoạch", nut="Kiểm tra lô đất của bạn", loi=['Biết lô đất có dính lộ giới, đất cây xanh, hành lang điện cao thế không', 'Biết được xây mấy tầng trước khi đưa tiền', '5 câu hay nghe lúc đi xem đất mà bạn nên chậm lại', 'Có sẵn ô ghi chép, gửi An xem cùng trên bản đồ'],
         icon="check"),
    dict(slug="chia-tien", file="chia-tien-gia-dinh.html", nhom="Chuyện tiền", mau="t1",
         ten="Bảng chia tiền gia đình", meta="Nhập thu chi · tự chia",
         mo="Nhập thu chi, trang tự chia lương thành 6 hũ và cho biết quỹ dự phòng còn thiếu bao nhiêu, bao lâu nữa thì đủ.",
         kw="BẢNG CHIA TIỀN", the="Lương về là hết? Chia 6 hũ để cuối tháng vẫn còn tiền", nut="Chia lương nhà bạn", loi=['Biết mỗi tháng nhà bạn thật sự còn dư bao nhiêu', 'Lương chia sẵn vào 6 hũ, ra số tiền cụ thể từng hũ', 'Quỹ dự phòng còn thiếu bao nhiêu, mấy tháng nữa thì đủ'],
         icon="jars"),
]

def kwline(g):
    return f'<span class="mute" style="font-size:14px;color:var(--mute)">Hoặc nhắn An chữ <span class="kw">{g["kw"]}</span>.</span>' if g.get("kw") else ""


# Quà RIÊNG (Anh 14/12): có link để Anh gửi tay, KHÔNG hiện ở Kho quà, menu, trang chủ, sitemap; noindex; không từ khóa bot.
PRIVATE_GIFTS = [
    dict(slug="bat-dau-tu-0", file="bat-dau-tu-0.html", nhom="Chuyện tiền", ten="Bắt đầu gửi tiết kiệm từ con số 0",
         mo="Lịch gửi tiết kiệm bậc thang cho người bắt đầu từ con số 0."),
    dict(slug="co-san-chia-so", file="co-san-chia-so.html", nhom="Chuyện tiền", ten="Có sẵn một khoản: chia sổ xoay vòng",
         mo="Chia khoản tiền có sẵn thành các sổ xoay vòng, so sánh tiền lãi."),
]

ICONS = {
 "terms": '<svg viewBox="0 0 300 120" aria-hidden="true">' + "".join(
     f'<rect x="{78+i*52}" y="{100-h}" width="42" height="{h}" rx="7" fill="{c}"/><rect x="{86+i*52}" y="{110-h}" width="26" height="5" rx="2" fill="#FAF4E6"/>' for i,(h,c) in enumerate([(48,"#8FA57A"),(66,"#D9A05B"),(86,"#2F4A32")])) + '</svg>',
 "balance": '<svg viewBox="0 0 300 120" aria-hidden="true"><path d="M150 22v78M112 102h76" stroke="#2F4A32" stroke-width="7" stroke-linecap="round"/><path d="M80 34h140" stroke="#2F4A32" stroke-width="6" stroke-linecap="round"/><path d="M52 66a28 22 0 0 0 56 0z" fill="#CE6C34"/><path d="M192 66a28 22 0 0 0 56 0z" fill="#8FA57A"/><path d="M80 34L54 66M80 34l26 32M220 34l-26 32M220 34l26 32" stroke="#2F4A32" stroke-width="2" fill="none"/></svg>',
 "sources": '<svg viewBox="0 0 300 120" aria-hidden="true">' + "".join(
     f'<rect x="{66+i*44}" y="{100-h}" width="34" height="{h}" rx="6" fill="{c}"/>' for i,(h,c) in enumerate([(84,"#2F4A32"),(46,"#8FA57A"),(28,"#D9A05B"),(16,"#CE6C34")])) + '</svg>',
 "stairs": '<svg viewBox="0 0 300 120" aria-hidden="true">' + "".join(
     f'<rect x="{42+i*18}" y="{100-i*7}" width="16" height="{12+i*7}" rx="2" fill="{"#CE6C34" if i==11 else ("#2F4A32" if i%2 else "#8FA57A")}"/>' for i in range(12)) + '</svg>',
 "gauge": '<svg viewBox="0 0 300 120" aria-hidden="true"><g transform="translate(150 108)"><path d="M-80 0A80 80 0 0 1-56.6-56.6" stroke="#CE6C34" stroke-width="16" fill="none"/><path d="M-53 -59.6A80 80 0 0 1 0-80" stroke="#D9A05B" stroke-width="16" fill="none"/><path d="M4-80A80 80 0 0 1 56.6-56.6" stroke="#8FA57A" stroke-width="16" fill="none"/><path d="M59.6-53A80 80 0 0 1 80 0" stroke="#2F4A32" stroke-width="16" fill="none"/><line x1="0" y1="0" x2="38" y2="-52" stroke="currentColor" stroke-width="5" stroke-linecap="round" style="color:var(--reu)"/><circle r="8" fill="var(--reu)"/></g></svg>',
 "check": '<svg viewBox="0 0 300 120" aria-hidden="true"><rect x="70" y="14" width="160" height="96" rx="8" fill="#FBF7EC" stroke="#CFC5A8"/>' + "".join(
     f'<rect x="84" y="{26+i*20}" width="12" height="12" rx="3" fill="{"#2F4A32" if i<3 else "none"}" stroke="#2F4A32" stroke-width="2"/><rect x="104" y="{29+i*20}" width="{100-i*12}" height="6" rx="3" fill="#CFC5A8"/>' for i in range(4)) + '<path d="M196 60l22 22M218 60l-22 22" stroke="#CE6C34" stroke-width="0"/><circle cx="212" cy="86" r="16" fill="#CE6C34"/><path d="M204 86l6 6 10-12" stroke="#fff" stroke-width="3.5" fill="none" stroke-linecap="round"/></svg>',
 "jars": '<svg viewBox="0 0 300 120" aria-hidden="true">' + "".join(
     f'<g transform="translate({38+i*40} 0)"><rect x="0" y="{104-h}" width="30" height="{h}" rx="6" fill="{c}"/><rect x="3" y="{96-h}" width="24" height="8" rx="3" fill="{c}" opacity=".6"/></g>'
     for i, (h, c) in enumerate([(70,"#2F4A32"),(34,"#6E8A55"),(46,"#8FA57A"),(28,"#B8954A"),(40,"#D9A05B"),(22,"#CE6C34")])) + '</svg>',
}

MSG_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2C6.4 2 2 6.1 2 11.4c0 2.9 1.4 5.5 3.7 7.2V22l3.4-1.9c.9.3 1.9.4 2.9.4 5.6 0 10-4.1 10-9.4S17.6 2 12 2zm1 12.6-2.5-2.7-5 2.7 5.5-5.8 2.6 2.7 4.9-2.7-5.5 5.8z"/></svg>'
LOGO = '<svg viewBox="0 0 30 34" aria-hidden="true"><rect x="3" y="1" width="26" height="32" rx="4" fill="#2F4A32"/><rect x="24" y="5" width="5" height="8" rx="1" fill="#CE6C34"/><rect x="24" y="14" width="5" height="7" rx="1" fill="#6E8A55"/><rect x="24" y="22" width="5" height="7" rx="1" fill="#B8954A"/><g fill="#FAF4E6"><circle cx="3" cy="8" r="2"/><circle cx="3" cy="17" r="2"/><circle cx="3" cy="26" r="2"/></g><path d="M9 11h10M9 16h10M9 21h7" stroke="#FAF4E6" stroke-width="2" stroke-linecap="round"/></svg>'

NAV = [("index", "Trang chủ", "index.html"), ("qua-tang", "Kho quà", "qua-tang.html"),
       ("gioi-thieu", "Giới thiệu", "gioi-thieu.html"), ("lien-he", "Liên hệ", "lien-he.html")]

import datetime
TODAY = datetime.date.today().isoformat()
PERSON = {"@type": "Person", "@id": DOMAIN + "/#an", "name": "Võ Quốc An", "alternateName": "An",
          "description": "Làm quy hoạch đô thị, viết về chuyện tiền, chuyện đất, chuyện sống tuổi 40.",
          "url": DOMAIN + "/gioi-thieu", "image": DOMAIN + "/assets/an.jpg",
          "knowsAbout": ["Quy hoạch đô thị", "Quản lý tài chính gia đình", "Đầu tư dài hạn"],
          "address": {"@type": "PostalAddress", "addressLocality": "TP. Hồ Chí Minh", "addressCountry": "VN"},
          "sameAs": [FB, TT, YT]}
SITE = {"@type": "WebSite", "@id": DOMAIN + "/#site", "url": DOMAIN + "/", "name": "Sổ Tay Của An",
        "alternateName": "sotaycuaan", "inLanguage": "vi-VN", "publisher": {"@id": DOMAIN + "/#an"}}
LINKS = ["qua-tang", "gioi-thieu", "lien-he", "chinh-sach"] + [g["slug"] for g in GIFTS]


def jsonld(*items):
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": list(items)}, ensure_ascii=False) + "</script>"


def crumbs(name, slug):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Trang chủ", "item": DOMAIN + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": f"{DOMAIN}/{slug}"}]}


def tidy(h):
    """Đường dẫn gọn (không .html) và tuyệt đối, để trang 404 ở đường dẫn sâu vẫn đủ ảnh, css."""
    h = h.replace('href="index.html"', 'href="/"')
    for k in LINKS:
        h = h.replace(f'href="{k}.html"', f'href="/{k}"')
    h = re.sub(r'(href|src)="(assets/|favicon\.svg)', r'\1="/\2', h)
    h = h.replace("url(assets/", "url(/assets/")
    return h


def gift_cards(limit=None):
    out = []
    for g in GIFTS[:limit]:
        out.append(f'''<article class="qua">{ICONS[g["icon"]]}
<h3>{g.get("the", g["ten"])}</h3>
<p class="meta">{g["nhom"]} · {g["meta"]}</p>
{("<ul class=\"loi\">" + "".join(f"<li>{x}</li>" for x in g["loi"]) + "</ul><p>" + kwline(g) + "</p>") if g.get("loi") else f"<p>{g['mo']} {kwline(g)}</p>"}
<a class="btn sm line" href="{g["slug"]}.html">{g.get("nut", "Mở công cụ")} ›</a></article>''')
    return "\n".join(out)


def page(meta, body):
    path = meta["path"]
    url = DOMAIN + ("/" if path == "index" else f"/{path}")
    nav = "".join(f'<a href="{h}"{" aria-current=page" if k == meta.get("nav") else ""}>{t}</a>' for k, t, h in NAV)
    title = meta["title"] if path == "index" else f'{meta["title"]} · Sổ Tay Của An'
    robots = "noindex,nofollow" if meta.get("noindex") else "noindex" if path == "404" else "index,follow,max-image-preview:large"
    if path == "index":
        ld = jsonld(SITE, PERSON, {"@type": "WebPage", "@id": url, "url": url, "name": title, "isPartOf": {"@id": DOMAIN + "/#site"}, "about": {"@id": DOMAIN + "/#an"}, "inLanguage": "vi-VN"})
    elif path == "gioi-thieu":
        ld = jsonld(PERSON, {"@type": "ProfilePage", "url": url, "name": title, "mainEntity": {"@id": DOMAIN + "/#an"}, "isPartOf": {"@id": DOMAIN + "/#site"}}, crumbs(meta["title"], path))
    elif path == "qua-tang":
        ld = jsonld({"@type": "CollectionPage", "url": url, "name": title, "isPartOf": {"@id": DOMAIN + "/#site"}, "hasPart": [{"@type": "WebApplication", "name": g["ten"], "url": f"{DOMAIN}/{g['slug']}"} for g in GIFTS]}, crumbs(meta["title"], path))
    elif path == "404" or meta.get("noindex"):
        ld = ""
    else:
        ld = jsonld({"@type": "WebPage", "url": url, "name": title, "isPartOf": {"@id": DOMAIN + "/#site"}}, crumbs(meta["title"], path))
    desc = html.escape(meta["desc"], quote=True)
    return f'''<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="{robots}">
<meta name="author" content="Võ Quốc An">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="vi_VN">
<meta property="og:site_name" content="Sổ Tay Của An">
<meta property="og:title" content="{html.escape(meta.get("og", title), quote=True)}"><meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}/assets/og.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Sổ Tay Của An: chuyện tiền, chuyện đất, chuyện sống tuổi 40">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#2F4A32">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/icon-192.png" sizes="192x192" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="sitemap" type="application/xml" href="/sitemap.xml">
{ld}
<link rel="preload" href="assets/fonts/bvp-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
</head><body>
<a class="skip" href="#noi-dung">Bỏ qua thanh điều hướng</a>
<header class="top"><div class="wrap">
<a class="logo" href="index.html">{LOGO}<span>Sổ Tay Của An</span></a>
<nav class="nav" aria-label="Điều hướng chính">{nav}</nav>
<a class="btn sm" href="{MSG}" target="_blank" rel="noopener">{MSG_ICON}Nhắn An</a>
</div></header>
<main id="noi-dung">
{body}
</main>
<footer class="foot band"><div class="wrap">
<div><a class="logo" href="index.html" style="margin-bottom:10px">{LOGO}<span>Sổ Tay Của An</span></a>
<p class="mute">Chuyện tiền, chuyện đất, chuyện sống tuổi 40. Đôi điều chia sẻ từ cá nhân của mình, không phải khuyến nghị đầu tư hay tư vấn pháp lý.</p>
<p class="mute">© 2027 Võ Quốc An · <a href="chinh-sach.html" style="padding:0;text-decoration:underline">Quyền riêng tư và miễn trừ</a></p></div>
<div><h4>Trong sổ</h4><ul><li><a href="qua-tang.html">Kho quà</a></li><li><a href="gioi-thieu.html">Giới thiệu</a></li><li><a href="lien-he.html">Liên hệ</a></li><li><a href="chinh-sach.html">Chính sách</a></li></ul></div>
<div><h4>Gặp An ở</h4><ul><li><a href="{MSG}" target="_blank" rel="noopener">Messenger</a></li><li><a href="{FB}" target="_blank" rel="noopener">Fanpage</a></li><li><a href="{TT}" target="_blank" rel="noopener">TikTok</a></li><li><a href="{YT}" target="_blank" rel="noopener">YouTube</a></li></ul></div>
</div></footer>
{COUNTER}
</body></html>
'''

# Đếm lượt xem không cookie (GoatCounter, Anh đồng ý 09/12). Đếm thêm lượt bấm link Messenger thành sự kiện "nhan-an-<trang>".
COUNTER = ('<script data-goatcounter="https://sotaycuaan.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>'
           '<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest(\'a[href*="m.me/sotaycuaan"]\');'
           'if(!a||!window.goatcounter||!goatcounter.count)return;var p=location.pathname.replace(/\\.html$/,"").replace(/^\\/+|\\/+$/g,"")||"trang-chu";'
           'goatcounter.count({path:"nhan-an-"+p,title:"Bấm nhắn An: "+(a.textContent||"").trim().slice(0,40),event:true})})</script>')


GIFT_BAR = ('<div style="background:#2F4A32;padding:8px 16px;font:600 15px/1.4 \'Be Vietnam Pro\',system-ui,sans-serif;display:flex;gap:12px;justify-content:space-between;flex-wrap:wrap">'
            '<a href="index.html" style="color:#FAF4E6;text-decoration:none;padding:6px 0">‹ Sổ Tay Của An</a>'
            '<a href="qua-tang.html" style="color:#E8B48F;text-decoration:none;padding:6px 0">Xem các quà khác</a></div>')
FONT_FACE = ('<style>@font-face{font-family:"Be Vietnam Pro";src:url(assets/fonts/bvp-400.woff2) format("woff2");font-weight:400 500;font-display:swap}'
             '@font-face{font-family:"Be Vietnam Pro";src:url(assets/fonts/bvp-600.woff2) format("woff2");font-weight:600;font-display:swap}'
             '@font-face{font-family:"Be Vietnam Pro";src:url(assets/fonts/bvp-700.woff2) format("woff2");font-weight:700 900;font-display:swap}</style>')


# Ô tiền (inputmode="numeric") tự chèn dấu chấm hàng nghìn ngay khi gõ. Chạy ở pha capture để trang đọc số đã chấm.
MONEY_DOTS = r"""<style>input[inputmode="numeric"]::placeholder{font-size:11.5px}</style><script>document.addEventListener("input",function(e){var el=e.target;if(!el.matches||!el.matches('input[inputmode="numeric"]'))return;var v=el.value,c=el.selectionStart,n=v.slice(0,c).replace(/\D/g,"").length,d=v.replace(/\D/g,"").replace(/^0+(?=\d)/,""),f=d.replace(/\B(?=(\d{3})+(?!\d))/g,".");if(f===v)return;el.value=f;if(document.activeElement===el){var i=0,k=0;while(i<f.length&&k<n){if(f[i]!==".")k++;i++}el.setSelectionRange(i,i)}},true);document.addEventListener("click",function(e){var el=e.target;if(el.matches&&el.matches('input[inputmode="numeric"]')&&el.value==="0")el.select()})</script>"""


# Khối "Gửi cho bạn bè" sau khối mời nhắn, chỉ trên quà công khai (Anh 01/01/2027: khách tự nhân bản).
# Link chỉ có ?ref=banbe, không mang số khách đã nhập; chữ gửi đi không dùng tiêu đề trang vì có từ khóa bot.
SHARE = r"""<script>(function(){var c=document.querySelector(".card.cta");if(!c)return;while(c.parentElement&&c.parentElement!==document.body&&!c.parentElement.classList.contains("wrap"))c=c.parentElement;
var slug="__SLUG__",url="__URL__?ref=banbe",text="Mình vừa làm thử cái này, thấy hay, bạn làm thử xem:";
var d=document.createElement("div");d.className="share";d.style.cssText="margin:14px 0;text-align:center";
d.innerHTML='<button type="button" style="background:none;border:0;padding:10px 8px;min-height:44px;font:inherit;font-size:14px;color:var(--mute);text-decoration:underline;cursor:pointer">Gửi cho bạn bè làm thử</button><p class="mute" aria-live="polite" style="margin:0;font-size:14px;overflow-wrap:anywhere"></p>';
c.after(d);var b=d.querySelector("button"),m=d.querySelector(".mute");
function copy(){var hand=function(){m.textContent="Bạn chép link này gửi bạn bè: "+url};try{navigator.clipboard.writeText(text+" "+url).then(function(){m.textContent="Đã chép link. Bạn dán vào tin nhắn gửi bạn bè."},hand)}catch(e){hand()}}
b.addEventListener("click",function(){if(window.goatcounter&&goatcounter.count)goatcounter.count({path:"gui-ban-"+slug,title:"Bấm gửi bạn bè",event:true});
if(navigator.share){navigator.share({text:text,url:url}).catch(function(e){if(!e||e.name!=="AbortError")copy()})}else copy()})})()</script>"""


def build_gift(g, private=False):
    src = QUA_SRC / g["file"]
    if not src.exists():
        print("  thiếu quà:", src)
        return False
    h = src.read_text(encoding="utf-8")
    h = re.sub(r'<link rel="preconnect"[^>]*>', "", h)
    h = re.sub(r'<meta name="claude:search"[^>]*>\s*', "", h)
    h = re.sub(r'<link href="https://fonts\.googleapis\.com[^>]*>', FONT_FACE, h)
    url = f"{DOMAIN}/{g['slug']}"
    extra = (f'<meta name="description" content="{html.escape(g["mo"], quote=True)}"><link rel="canonical" href="{url}">'
             f'<meta property="og:type" content="website"><meta property="og:site_name" content="Sổ Tay Của An">'
             f'<meta property="og:title" content="{html.escape(g["ten"], quote=True)}"><meta property="og:description" content="{html.escape(g["mo"], quote=True)}">'
             f'<meta property="og:url" content="{url}"><meta property="og:image" content="{DOMAIN}/assets/og.jpg"><meta name="twitter:card" content="summary_large_image">'
             '<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="/assets/apple-touch-icon.png"><meta name="theme-color" content="#2F4A32"><meta name="robots" content="' + ("noindex,nofollow" if private else "index,follow,max-image-preview:large") + '"><meta name="author" content="Võ Quốc An">'
             + ("" if private else jsonld({"@type": "WebApplication", "name": g["ten"], "url": url, "description": g["mo"], "applicationCategory": "FinanceApplication" if g["nhom"] == "Chuyện tiền" else "ReferenceApplication", "operatingSystem": "Mọi trình duyệt", "inLanguage": "vi-VN", "isAccessibleForFree": True, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "VND"}, "author": {"@id": DOMAIN + "/#an"}, "isPartOf": {"@id": DOMAIN + "/#site"}}, crumbs(g["ten"], g["slug"]))))
    h = h.replace("</title>", "</title>" + extra, 1) if 'rel="canonical"' not in h else h
    h = re.sub(r"(<body[^>]*>)", r"\1" + GIFT_BAR, h, count=1)
    assert "m.me/sotaycuaan" in h, "Quà thiếu nút Messenger: " + g["file"]
    # Anh chốt 08/12: quà chỉ còn dạng làm online, không kèm file tải (Excel, PDF).
    h2 = re.sub(r'<p[^>]*>(?:(?!</p>).)*(?:\.xlsx|\.pdf|dropbox\.com)(?:(?!</p>).)*</p>', "", h, flags=re.S | re.I)
    if h2 != h:
        print("  đã gỡ đoạn có link tải file trong", g["file"])
        h = h2
    assert not re.search(r"\.xlsx|\.pdf|dropbox\.com|\bExcel\b", h, re.I), "Quà còn nhắc file tải: " + g["file"]
    h = re.sub(r"<title>([^<]*)</title>", lambda m: f"<title>{m.group(1)} · Sổ Tay Của An</title>" if "Sổ Tay" not in m.group(1) else m.group(0), h, count=1)
    share = "" if private else SHARE.replace("__SLUG__", g["slug"]).replace("__URL__", url)
    assert private or "card cta" in h, "Quà thiếu khối mời để chèn nút gửi bạn bè: " + g["file"]
    h = h.replace("</body>", share + MONEY_DOTS + COUNTER + "</body>", 1)
    (DIST / f"{g['slug']}.html").write_text(tidy(h), encoding="utf-8")
    return True


# Đường dẫn cũ → mới (giữ link đã gửi đi không bị gãy)
REDIRECTS = {"bac-thang": "tiet-kiem-bac-thang", "tai-can-bang": "dau-tu", "sinh-them": "dau-tu"}


def write_redirects():
    for old, new in REDIRECTS.items():
        url = f"{DOMAIN}/{new}"
        (DIST / f"{old}.html").write_text(
            f'<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><title>Sổ Tay Của An</title>'
            f'<meta name="robots" content="noindex"><link rel="canonical" href="{url}">'
            f'<meta http-equiv="refresh" content="0; url=/{new}">'
            f'<script>location.replace("/{new}"+location.search+location.hash)</script></head>'
            f'<body><p><a href="/{new}">Mở trang mới</a></p></body></html>', encoding="utf-8")


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SRC / "assets", DIST / "assets")
    shutil.copy(SRC / "favicon.svg", DIST / "favicon.svg")
    for f in ("robots.txt", "_headers"):
        shutil.copy(SRC / f, DIST / f)
    (DIST / "CNAME").write_text("sotaycuaan.com\n", encoding="utf-8")  # GitHub Pages
    (DIST / ".nojekyll").write_text("", encoding="utf-8")
    urls = []
    for p in sorted((SRC / "pages").glob("*.html")):
        raw = p.read_text(encoding="utf-8")
        m = re.match(r"<!--(.*?)-->\s*", raw, re.S)
        meta = json.loads(m.group(1))
        body = raw[m.end():].replace("{{GIFTS}}", gift_cards()).replace("{{MSG}}", MSG).replace("{{FB}}", FB).replace("{{TT}}", TT).replace("{{MSG_ICON}}", MSG_ICON).replace("{{UPDATED}}", UPDATED)
        (DIST / f'{meta["path"]}.html').write_text(tidy(page(meta, body)), encoding="utf-8")
        if meta["path"] != "404" and not meta.get("noindex"):
            urls.append("/" if meta["path"] == "index" else "/" + meta["path"])
    for g in PRIVATE_GIFTS:
        build_gift(g, private=True)
    for g in GIFTS:
        if build_gift(g):
            urls.append("/" + g["slug"])
    sm = "".join(f"<url><loc>{DOMAIN}{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls)
    (DIST / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n', encoding="utf-8")
    write_redirects()
    print("Xong:", len(list(DIST.rglob("*"))), "file trong", DIST)


if __name__ == "__main__":
    main()
