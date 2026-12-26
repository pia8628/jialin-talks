# -*- coding: utf-8 -*-
"""把 template.html 的圖片佔位符換成 base64 data URI，產出自包含的 index.html。

用法：
  python build.py                  → 產出 artifact.html（HTML 片段，給 Claude Artifact 用）
  python build.py --site <輸出路徑> → 額外產出完整 HTML 文件（含 doctype/head/SEO meta），給自架網站用
  python build.py --vault <路徑>   → 指定 Obsidian vault 位置（圖片素材來源），預設 D:/JL_Obsidian_Vault

改內容時只改 template.html，改完重跑本檔。
圖片會先等比縮到 MAX_W 寬並轉成 JPEG，避免單檔過大。
"""
import base64
import io
import os
import sys

from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))

# 圖片素材仍放在 Obsidian vault，用 --vault 可覆寫
VAULT = os.environ.get("JL_VAULT", r"D:\JL_Obsidian_Vault")

MAX_W = 1500
QUALITY = 85
WEBP_QUALITY = 82

# --site 模式：圖片輸出成獨立檔，HTML 只留連結（Googlebot 只讀每檔前 2 MB，內嵌 base64 會撐爆）
FIG_SUBDIR = "assets/talks/obsidian-ai-2026/figs"
FIG_URL_BASE = "/" + FIG_SUBDIR

# --site 模式的網頁 meta（給搜尋引擎與社群分享卡片）
SITE_URL = "https://talks.iterlab.dev/obsidian-ai-2026/"
SITE_TITLE = "Obsidian 入門：讓 AI 讀懂你的筆記"
SITE_DESC = "筆記放在自己的資料夾，AI 才讀得懂你；但大腦不外包。"
SITE_AUTHOR = "佳臨"

ART = "Z. 結案資料/文章作品集/assets"
IPAS1 = ART + "/Obsidian知識庫 x AI 備考  iPAS AI 應用規劃師中級 通過！"
IPAS2 = ART + "/自動化 Skill 與 Obsidian 備戰 iPAS AI 中級 （附公開範本）"
NOTE = ART + "/《再讀《筆記的方法》換了工具，多了 AI，筆記這件事還是以我為主"
DIARY = ART + "/從「記錄」到「洞察」：用 AI 解鎖 Obsidian 日記的真正價值"
WOW = "D:/Projects/WOWStory/stories/插圖"  # 不在 vault，絕對路徑

IMAGES = {
    "IMG_FUTURE":   NOTE + "/file-20260603151342250.png",
    "IMG_TREE":     NOTE + "/file-20260603151342432.png",
    "IMG_EXPAND":   NOTE + "/file-20260603151342289.png",
    "IMG_IPAS_LOOP": IPAS1 + "/file-20261129213853344.jpg",
    "IMG_IPAS_DASH": IPAS2 + "/file-20261129235533927.png",
    "IMG_IPAS_NOTE": IPAS2 + "/file-20261129235533929.png",
    "IMG_IPAS_VAULT": IPAS1 + "/file-20261129213853358.png",
    "IMG_IPAS_SKILLS": IPAS2 + "/file-20261129235533990.png",
    "IMG_WOW":      WOW + "/01/01-莫高雷草原.jpg",
    "IMG_WOW10":    WOW + "/10/10-自己的火-v3.jpg",
    "IMG_REVIEW12": DIARY + "/file-20260403235431960.png",
    "IMG_P_DV": "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/12-dataview-official.png",
    "IMG_P_ET": "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/13-editing-toolbar-official.png",
    "IMG_P_CAL": "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/14-calendar-official.png",
    "IMG_RECALL": "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/06-recall.jpg",
    "IMG_WAYS": "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/07-three-ways.jpg",
    "IMG_LINES": "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/08-two-lines.jpg",
    "IMG_STORY": "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/09-story.jpg",
    "IMG_SYNC": "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/10-sync-backup.jpg",
    "IMG_GUARDS": "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/11-three-guards-notitle.jpg",
    "IMG_AGENT":    "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/04-agent-vs-llm.png",
    "IMG_EXCALIDRAW": "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/05-excalidraw-official.png",
    # hero（女生版深色圖是同資料夾的 03-hero-dark-woman.jpg，想換改檔名即可）：深色頁用夜景、淺色頁用暖米色
    "IMG_HERO_DARK":  "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/01-hero-dark.jpg",
    "IMG_HERO_LIGHT": "1. Project/Obsidian × AI Agent 課程/assets/obsidian-ai-2026/02-hero-warm.jpg",
}


def encode(path):
    """縮圖 → JPEG → data URI"""
    img = Image.open(path)
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    if img.width > MAX_W:
        h = int(img.height * MAX_W / float(img.width))
        img = img.resize((MAX_W, h), Image.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    data = buf.getvalue()
    return "data:image/jpeg;base64,%s" % base64.b64encode(data).decode("ascii"), len(data)


def save_webp(path, out_path):
    """縮圖 → WebP 檔，回傳 (寬, 高, 檔案大小)"""
    img = Image.open(path)
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")
    if img.width > MAX_W:
        h = int(img.height * MAX_W / float(img.width))
        img = img.resize((MAX_W, h), Image.LANCZOS)
    img.save(out_path, "WEBP", quality=WEBP_QUALITY, method=6)
    return img.width, img.height, os.path.getsize(out_path)


HEAD_TMPL = u"""<!doctype html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="%(desc)s">
<meta name="author" content="%(author)s">
<link rel="canonical" href="%(url)s">
<meta property="og:type" content="article">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(url)s">
<meta property="og:locale" content="zh_TW">
<meta name="twitter:card" content="summary">
</head>
<body>
"""


def wrap_standalone(html):
    """把片段包成完整 HTML 文件（自架網站用）"""
    head = HEAD_TMPL % {"title": SITE_TITLE, "desc": SITE_DESC,
                        "url": SITE_URL, "author": SITE_AUTHOR}
    return head + html + u"\n</body>\n</html>\n"


def main():
    global VAULT
    if "--vault" in sys.argv:
        VAULT = sys.argv[sys.argv.index("--vault") + 1]
    if not os.path.isdir(VAULT):
        sys.stderr.write("找不到 vault：%s（用 --vault <路徑> 指定）\n" % VAULT)
        return 1

    with io.open(os.path.join(BASE, "template.html"), encoding="utf-8") as f:
        html = f.read()

    # --site 模式要先決定圖片輸出目錄（網站根目錄 = 輸出檔的上一層）
    site_out = None
    fig_dir = None
    if "--site" in sys.argv:
        i = sys.argv.index("--site")
        if i + 1 >= len(sys.argv):
            sys.stderr.write("--site 後面要接輸出路徑\n")
            return 1
        site_out = sys.argv[i + 1]
        site_root = os.path.dirname(os.path.dirname(os.path.abspath(site_out)))
        fig_dir = os.path.join(site_root, FIG_SUBDIR.replace("/", os.sep))
        if not os.path.isdir(fig_dir):
            os.makedirs(fig_dir)

    site_html = html
    total = 0
    web_total = 0
    fallback_dir = os.path.join(BASE, "fallback-images")
    for key, rel in IMAGES.items():
        path = os.path.join(VAULT, rel.replace("/", os.sep))
        if not os.path.exists(path):
            # vault 裡找不到時，改用 repo 內保存的備份（從已公開頁面取出的圖）
            fb = os.path.join(fallback_dir, key.lower().replace("img_", "") + ".jpg")
            if os.path.exists(fb):
                sys.stderr.write("vault 找不到 %s，改用備份 %s\n" % (rel, fb))
                path = fb
            else:
                sys.stderr.write("找不到圖片：%s\n" % path)
                return 1
        token = "{{%s}}" % key
        if token not in html:
            sys.stderr.write("template 裡沒有佔位符：%s\n" % token)
            return 1
        uri, size = encode(path)
        total += size
        html = html.replace(token, uri)  # artifact 版：維持內嵌 base64

        if fig_dir:
            name = key.lower().replace("img_", "").replace("_", "-") + ".webp"
            w, h, wsize = save_webp(path, os.path.join(fig_dir, name))
            web_total += wsize
            url = "%s/%s" % (FIG_URL_BASE, name)
            tag_old = u'<img src="%s"' % token
            tag_new = u'<img src="%s" width="%d" height="%d" loading="lazy" decoding="async"' % (url, w, h)
            if tag_old in site_html:
                site_html = site_html.replace(tag_old, tag_new)
            else:
                site_html = site_html.replace(token, url)

    out = os.path.join(BASE, "artifact.html")
    with io.open(out, "w", encoding="utf-8") as f:
        f.write(html)

    print("已產出 %s" % out)
    print("%d 張圖，壓縮後共 %.1f KB；輸出檔 %.1f KB"
          % (len(IMAGES), total / 1024.0, os.path.getsize(out) / 1024.0))

    # --site <路徑>：額外輸出完整 HTML 文件（圖片外移成 webp 檔）
    if site_out:
        d = os.path.dirname(os.path.abspath(site_out))
        if d and not os.path.isdir(d):
            os.makedirs(d)
        with io.open(site_out, "w", encoding="utf-8") as f:
            f.write(wrap_standalone(site_html))
        print("已產出網站版 %s（%.1f KB）；圖片外移 %d 檔，共 %.1f KB 放在 %s"
              % (site_out, os.path.getsize(site_out) / 1024.0,
                 len(IMAGES), web_total / 1024.0, fig_dir))

    return 0


if __name__ == "__main__":
    sys.exit(main())
