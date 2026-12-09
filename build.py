"""Build a small Markdown blog. Python >= 3.12; no browser dependencies."""
from __future__ import annotations

import html
import json
import os
from pathlib import Path
import re
import shutil
import tomllib
from datetime import date
from urllib.parse import urlparse
import xml.etree.ElementTree as ET

import markdown
from markdown.extensions.toc import slugify_unicode

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"


def esc(value):
    return html.escape(str(value), quote=True)


def render(text):
    md = markdown.Markdown(
        extensions=["extra", "toc", "sane_lists"],
        extension_configs={"toc": {"slugify": slugify_unicode, "toc_depth": "2-3"}},
        output_format="html",
    )
    return md.convert(text), md.toc if md.toc_tokens else ""


def read_post(path):
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A\+\+\+\r?\n(.*?)\r?\n\+\+\+(?:\r?\n|\Z)", text, re.S)
    if not match:
        raise ValueError(f"{path.name}: +++ で囲んだ記事設定が必要です")
    data = tomllib.loads(match[1])
    if not isinstance(data.get("draft", False), bool):
        raise ValueError(f"{path.name}: draft は true / false で指定してください")
    if data.get("draft", False):
        return None
    for key in ["title", "date", "description", "category"]:
        if not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"{path.name}: {key} を文字列で指定してください")
    date.fromisoformat(data["date"])
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", path.stem):
        raise ValueError(f"{path.name}: ファイル名には半角英小文字・数字・ハイフンを使ってください")
    data["path"] = f"posts/{path.stem}.html"
    data["body"], data["toc"] = render(text[match.end():])
    return data


def main():
    config = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
    for key in ("title", "description"):
        if not isinstance(config.get(key), str) or (key == "title" and not config[key].strip()):
            raise ValueError(f"site.json: {key} が必要です")
    site_url = (os.environ.get("SITE_URL") or config.get("url", "")).rstrip("/")
    if site_url and (urlparse(site_url).scheme not in ("https", "http") or not urlparse(site_url).netloc):
        raise ValueError("公開URLには https:// から始まるURLを指定してください")
    title_markup = "　<wbr>".join(f'<span class="title-part">{esc(part)}</span>' for part in config["title"].split("　"))
    intro_markup = f'<p>{esc(config["description"])}</p>' if config["description"].strip() else ""
    posts = [p for f in sorted((ROOT / "posts").glob("*.md")) if (p := read_post(f))]
    posts.sort(key=lambda p: (p["date"], p["path"]), reverse=True)

    # All input validation happens before replacing the generated output directory.
    about, _ = render((ROOT / "about.md").read_text(encoding="utf-8"))
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "posts").mkdir(parents=True)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / ".nojekyll").touch()

    def page(title, content, *, path="index.html", description=None, section="posts", root="./"):
        description = description or config["description"]
        canonical = f'{site_url}/{path}' if site_url else ""
        seo = (f'<link rel="canonical" href="{esc(canonical)}">'
               f'<meta property="og:url" content="{esc(canonical)}">') if canonical else ""
        feed = f'<link rel="alternate" type="application/atom+xml" title="{esc(config["title"])}" href="{root}feed.xml">' if site_url else ""
        current_posts = ' aria-current="page"' if section == "posts" else ""
        current_about = ' aria-current="page"' if section == "about" else ""
        full_title = config["title"] if path == "index.html" else f'{title} | {config["title"]}'
        output = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title><meta name="description" content="{esc(description)}">
<meta property="og:title" content="{esc(full_title)}"><meta property="og:description" content="{esc(description)}"><meta property="og:type" content="{"article" if path.startswith("posts/") else "website"}"><meta property="og:locale" content="ja_JP">
{seo}{feed}<link rel="stylesheet" href="{root}assets/style.css"></head>
<body><a class="skip" href="#main">本文へ移動</a><div class="wrap">
<header class="site-header"><a class="brand" href="{root}index.html">{esc(config["title"])}</a><nav class="nav" aria-label="メインナビゲーション"><a href="{root}index.html"{current_posts}>記事</a><a href="{root}about.html"{current_about}>このブログについて</a></nav></header>
<main id="main">{content}</main><footer class="site-footer"><span>{esc(config["title"])}</span><span>文章と記録{f' · <a href="{root}feed.xml">購読</a>' if site_url else ''}</span></footer>
</div></body></html>'''
        (OUT / path).write_text(output, encoding="utf-8")

    def metadata(post):
        sample = '<span class="sample-tag">サンプル</span>' if post.get("sample") else ""
        return f'<div class="meta"><time datetime="{post["date"]}">{post["date"].replace("-", ".")}</time><span class="category">{esc(post["category"])}</span>{sample}</div>'

    listing = "".join(f'<li>{metadata(p)}<h2><a href="./{p["path"]}">{esc(p["title"])}</a></h2><p>{esc(p["description"])}</p></li>' for p in posts)
    if not posts:
        listing = '<li><p>記事は準備中です。</p></li>'
    page(config["title"], f'<section class="hero"><p class="eyebrow">NOTES &amp; JOURNAL</p><h1>{title_markup}</h1>{intro_markup}</section><section aria-labelledby="recent"><div class="section-label"><h2 id="recent">記事一覧</h2><span>{len(posts)} 篇</span></div><ul class="post-list">{listing}</ul></section>')
    for p in posts:
        toc = f'<details class="contents"><summary>この記事の目次</summary>{p["toc"]}</details>' if p["toc"] else ""
        page(p["title"], f'<article><header class="article-header"><a class="back" href="../index.html">記事一覧</a><h1>{esc(p["title"])}</h1>{metadata(p)}<p class="lede">{esc(p["description"])}</p></header>{toc}<div class="prose">{p["body"]}</div><div class="article-bottom"><a href="../index.html">記事一覧に戻る</a></div></article>', path=p["path"], description=p["description"], root="../", section="")
    page("このブログについて", f'<article class="prose">{about}</article>', path="about.html", section="about")
    # The error page has no relative navigation: it also works for missing nested URLs.
    home = esc(site_url + "/index.html") if site_url else ""
    error_css = esc(f"{site_url}/assets/style.css" if site_url else "./assets/style.css")
    (OUT / "404.html").write_text(f'<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ページが見つかりません</title><link rel="stylesheet" href="{error_css}"><body style="font:18px/1.8 sans-serif;max-width:40em;margin:10vh auto;padding:24px"><h1>ページが見つかりません</h1><p>URLを確認するか、前のページへ戻ってください。</p>{f"<a href=\"{home}\">記事一覧を開く</a>" if home else ""}</body></html>', encoding="utf-8")

    if site_url:
        ns = "http://www.w3.org/2005/Atom"
        ET.register_namespace("", ns)
        def tag(parent, name, text=None, **attrs):
            elem = ET.SubElement(parent, f"{{{ns}}}{name}", attrs)
            elem.text = text
            return elem
        feed = ET.Element(f"{{{ns}}}feed")
        tag(feed, "title", config["title"])
        tag(feed, "id", site_url + "/")
        tag(feed, "link", href=site_url + "/")
        tag(feed, "link", href=site_url + "/feed.xml", rel="self")
        tag(feed, "updated", (posts[0]["date"] if posts else date.today().isoformat()) + "T00:00:00+09:00")
        tag(tag(feed, "author"), "name", config["title"])
        for p in posts:
            entry = tag(feed, "entry")
            tag(entry, "title", p["title"])
            tag(entry, "id", site_url + "/" + p["path"])
            tag(entry, "link", href=site_url + "/" + p["path"])
            tag(entry, "updated", p["date"] + "T00:00:00+09:00")
            tag(entry, "summary", p["description"])
        ET.ElementTree(feed).write(OUT / "feed.xml", encoding="utf-8", xml_declaration=True)
        urls = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
        for path in ["index.html", "about.html", *[p["path"] for p in posts]]:
            ET.SubElement(ET.SubElement(urls, "url"), "loc").text = site_url + "/" + path
        ET.ElementTree(urls).write(OUT / "sitemap.xml", encoding="utf-8", xml_declaration=True)
    print(f"Built {len(posts)} posts into {OUT}")


if __name__ == "__main__":
    main()
