#!/usr/bin/env python3
"""
מסנכרן את "הזרים הנבחרים של אורלי" מהגיליון אל קטלוג הזרים (bouquet-types/index.html).

שימוש (בקופסה):
  1. להוריד את גיליון הטפסים כ-xlsx (למשל עם DownloadFile, מזהה 1l_JPnqbnNw5dmrVyC6e7q0_EUOnVGSuPij3Ub1Qnoes)
     אל /workspace/havatzelet-orly-sync/forms-sheet.xlsx
  2. python3 tools/sync-orly.py [--xlsx PATH]
  3. git add bouquet-types && git commit && git push

מה הסקריפט עושה:
  - קורא את הלשונית "דיווחים" ולוקח רק שורות שבהן "מי מילא" = "זרים נבחרים"
    (הטופס selected-bouquets.html שולח אליה, כי הפריסה החיה של Apps Script היא עדיין v1).
  - מפרק את עמודת ההערות (שם, גודל, מחיר, מי, הערות, הרכב).
  - מוריד את הצילום מהקישור הציבורי בדרייב, ומסנן כפילויות לפי SHA-256 ולפי dHash
    (מרחק המינג קטן או שווה ל-DHASH_MAX). כשיש כפילות, נשמרת ההגשה האחרונה.
  - שומר bouquet-types/orly/full/*.jpg ו-thumbs/*.jpg, ו-orly/bouquets.json.
  - בונה מחדש את הקטע שבין <!-- ORLY:START --> ל-<!-- ORLY:END --> ואת השורה בתוכן העניינים.
  - שורה שהשם שלה מכיל "למחיקה" לא נכנסת לקטלוג.
"""
import argparse, hashlib, html, io, json, os, re, sys, urllib.request
from datetime import datetime
from PIL import Image, ImageOps
import openpyxl

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(ROOT, "bouquet-types")
OUT = os.path.join(CAT, "orly")
MARKER = "זרים נבחרים"
DHASH_MAX = 6
FORM_URL = "../selected-bouquets.html"


def dhash(img, size=8):
    g = img.convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(g.get_flattened_data()) if hasattr(g, "get_flattened_data") else list(g.getdata())
    bits = 0
    for r in range(size):
        for c in range(size):
            bits = (bits << 1) | (px[r * (size + 1) + c] > px[r * (size + 1) + c + 1])
    return bits


def parse_notes(text):
    out = {"name": "", "size": "", "price": "", "who": "", "notes": "", "comp": ""}
    if not text or not str(text).startswith("[זר נבחר]"):
        return None
    lines = str(text).split("\n")
    keys = {"שם": "name", "גודל": "size", "מחיר": "price", "מי": "who", "הערות": "notes"}
    for i, ln in enumerate(lines[1:], start=1):
        if ln.strip() == "הרכב:":
            out["comp"] = "\n".join(lines[i + 1:]).strip()
            break
        k, _, v = ln.partition(":")
        if k.strip() in keys:
            out[keys[k.strip()]] = v.strip()
    return out


def drive_id(url):
    m = re.search(r"/d/([A-Za-z0-9_-]{10,})", str(url or "")) or re.search(r"[?&]id=([A-Za-z0-9_-]{10,})", str(url or ""))
    return m.group(1) if m else None


def fetch_image(fid):
    u = "https://drive.google.com/uc?export=download&id=" + fid
    with urllib.request.urlopen(u, timeout=60) as r:
        data = r.read()
    img = Image.open(io.BytesIO(data))
    img = ImageOps.exif_transpose(img).convert("RGB")
    return data, img


def read_rows(xlsx):
    wb = openpyxl.load_workbook(xlsx, data_only=True)
    ws = wb["דיווחים"]
    rows = list(ws.iter_rows(values_only=True))
    head = [str(h or "").strip() for h in rows[0]]
    idx = {h: i for i, h in enumerate(head)}
    out = []
    for r in rows[1:]:
        r = list(r) + [None] * (len(head) + 2 - len(r))
        if str(r[idx.get("מי מילא", 2)] or "").strip() != MARKER:
            continue
        d = parse_notes(r[idx.get("הערות", 10)])
        if not d:
            continue
        photo = r[11] if len(r) > 11 else None  # עמודה L: קישור הצילום בפריסה v1
        ts = r[0]
        d["ts"] = ts.isoformat() if isinstance(ts, datetime) else str(ts or "")
        d["date"] = str(r[1] or "")
        d["photo_url"] = str(photo or "")
        if not d["price"]:
            fp = r[9]
            d["price"] = str(int(fp)) if isinstance(fp, (int, float)) and fp else ""
        out.append(d)
    return out


def esc(s):
    return html.escape(str(s or ""), quote=True)


def render(items):
    n = len(items)
    toc = '      <li><a href="#orly">הזרים של אורלי · המשתלה</a><span class="n">%s</span></li>\n' % (str(n) if n else "בקרוב")
    head = '''<section class="type-page orly" id="orly">
  <header class="type-head">
    <div class="brandline">
      <img class="logo-s" src="assets/havatzelet-logo.svg" alt="">
      <h2>הזרים של אורלי</h2>
      <span class="own-tag">של המשתלה</span>
    </div>
    <p class="define">הזרים שאורלי מכינה במשתלת חבצלת ושבחרנו לקטלוג, עם ההרכב של כל זר. זה לא חלק מהשוואת המתחרים שבהמשך.</p>
    <div class="meta-row">
      <p class="prange">%s</p>
      <a class="orly-add" href="%s">+ הוספת זר נבחר</a>
    </div>
  </header>
''' % (("<span class=\"count\">%d זרים</span>" % n) if n else "<span class=\"count\">עדיין אין זרים</span>", FORM_URL)
    if not n:
        body = '''  <div class="orly-empty">
    <p class="big">עדיין לא נוספו זרים נבחרים.</p>
    <p>מצלמים כל זר שבחרנו, כותבים שם והרכב, והוא יופיע כאן.</p>
    <a class="orly-btn" href="%s">להוספת הזרים הנבחרים</a>
  </div>
''' % FORM_URL
    else:
        cards = []
        for it in items:
            price = ('<p class="price"><span class="num" dir="ltr">%s ₪</span></p>' % esc(it["price"])) if it["price"] else ""
            size = ('<span class="osize">%s</span>' % esc(it["size"])) if it["size"] else ""
            notes = ('<p class="onotes">%s</p>' % esc(it["notes"])) if it["notes"] else ""
            cards.append('''    <article class="card ocard">
      <a class="thumb-link" href="orly/full/%(f)s" target="_blank" rel="noopener"><div class="photo"><img src="orly/thumbs/%(f)s" alt="%(alt)s" loading="lazy"></div></a>
      <div class="meta">
        <p class="oname">%(name)s %(size)s</p>
        %(price)s
        <p class="olabel">הרכב</p>
        <p class="ocomp">%(comp)s</p>
        %(notes)s
      </div>
    </article>''' % {"f": it["file"], "alt": esc(it["name"]), "name": esc(it["name"]), "size": size,
                     "price": price, "comp": esc(it["comp"]), "notes": notes})
        body = '  <div class="grid c4 ogrid">\n' + "\n".join(cards) + "\n  </div>\n"
    return toc, head + body + "</section>\n"


def apply(toc, section):
    p = os.path.join(CAT, "index.html")
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"<!-- ORLY:START -->.*?<!-- ORLY:END -->\n", lambda m: "<!-- ORLY:START -->\n" + section + "<!-- ORLY:END -->\n", s, flags=re.S)
    s = re.sub(r"<!-- ORLY:TOC -->.*?<!-- /ORLY:TOC -->", lambda m: "<!-- ORLY:TOC -->\n" + toc + "      <!-- /ORLY:TOC -->", s, flags=re.S)
    open(p, "w", encoding="utf-8").write(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", default="/workspace/havatzelet-orly-sync/forms-sheet.xlsx")
    ap.add_argument("--empty", action="store_true", help="לבנות רק את מצב הריק, בלי לקרוא את הגיליון")
    a = ap.parse_args()
    items = []
    skipped = []
    if not a.empty:
        rows = read_rows(a.xlsx)
        os.makedirs(os.path.join(OUT, "full"), exist_ok=True)
        os.makedirs(os.path.join(OUT, "thumbs"), exist_ok=True)
        kept = []  # (sha, dhash, item)
        for d in rows:  # בסדר כרונולוגי; כפילות מאוחרת מחליפה את הקודמת
            if not d["name"]:
                skipped.append(("(בלי שם)", "שורה בלי שם זר"))
                continue
            if "למחיקה" in d["name"]:
                skipped.append((d["name"], "שורת בדיקה"))
                continue
            fid = drive_id(d["photo_url"])
            if not fid:
                skipped.append((d["name"], "אין קישור לצילום"))
                continue
            try:
                data, img = fetch_image(fid)
            except Exception as e:
                skipped.append((d["name"], "הורדת הצילום נכשלה: %s" % e))
                continue
            sha = hashlib.sha256(data).hexdigest()
            dh = dhash(img)
            dup = None
            for i, (s2, h2, it2) in enumerate(kept):
                if s2 == sha or bin(dh ^ h2).count("1") <= DHASH_MAX:
                    dup = i
                    break
            fname = sha[:12] + ".jpg"
            full = img.copy(); full.thumbnail((1400, 1400)); full.save(os.path.join(OUT, "full", fname), "JPEG", quality=85)
            th = img.copy(); th.thumbnail((600, 600)); th.save(os.path.join(OUT, "thumbs", fname), "JPEG", quality=82)
            d["file"] = fname; d["sha256"] = sha; d["dhash"] = "%016x" % dh
            if dup is not None:
                skipped.append((kept[dup][2]["name"], "כפילות של «%s», נשמרה ההגשה האחרונה" % d["name"]))
                kept[dup] = (sha, dh, d)
            else:
                kept.append((sha, dh, d))
        items = [k[2] for k in kept]
        used = {it["file"] for it in items}
        for sub in ("full", "thumbs"):
            for f in os.listdir(os.path.join(OUT, sub)):
                if f not in used:
                    os.remove(os.path.join(OUT, sub, f))
        json.dump({"updated": datetime.now().isoformat(timespec="seconds"), "items": items, "skipped": skipped},
                  open(os.path.join(OUT, "bouquets.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    toc, section = render(items)
    apply(toc, section)
    print("זרים בקטלוג: %d" % len(items))
    for name, why in skipped:
        print("דולג: %s — %s" % (name, why))


if __name__ == "__main__":
    main()
