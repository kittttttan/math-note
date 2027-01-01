#!/usr/bin/env python3
"""公開用の共通部分をそろえる。

  - 各ページの head: 説明文、canonical、OGP、アイコン
  - JavaScript が無効なときの案内
  - ページ内の目次(id のある h2 から作る)
  - フッター(著者、誤りの報告先)
  - sitemap.xml

説明文は、各ページの <p class="lead"> から作る。何度実行しても同じ結果になる。
章を足したり直したりしたら実行する。

  python3 tools/site.py           書き換える
  python3 tools/site.py --check   書き換えずに調べる。古いページがあれば終了コード 1
"""
import datetime
import glob
import html
import os
import re
import subprocess
import sys

SITE_URL = "https://math.kittttttan.info/"
SITE_NAME = "数学ノート"
COPYRIGHT = "© 2027 kittttttan"      # 公開した年
REPO = "https://github.com/kittttttan/math-note"
LICENSE_HTML = ('本文と図は <a rel="license" href="https://creativecommons.org/licenses/by/4.0/deed.ja">CC BY 4.0</a>、'
                'プログラムは <a href="%s/blob/main/LICENSE-MIT.txt">MIT ライセンス</a>で公開している。')
DESC_MAX = 120               # 説明文の長さの目安(文の切れ目で切る)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENERATED = "tools/site.py が生成。手で編集しない"

# 説明文には数式を描画できないので、lead に出てくる数式を文字に直す。
TEX = {
    r"\sqrt{2}": "√2",
    r"\varepsilon": "ε",
    r"\delta": "δ",
    r"f'' = -f": "f″ = −f",
    r"\mathbb{R}^n": "ℝⁿ",
    r"\mathbb{R}^m": "ℝᵐ",
    r"P^{-1}AP": "P⁻¹AP",
    r"e^{-x^2}": "e^(−x²)",
    r"4\pi r^2": "4πr²",
}


def plain(tex, path):
    out = TEX.get(tex, tex)
    if re.search(r"[\\^_{}]", out):
        sys.exit("%s: 説明文の数式 $%s$ を文字に直せない。tools/site.py の TEX に足す" % (path, tex))
    return out


def description(src, path):
    m = re.search(r'<p class="lead">([\s\S]*?)</p>', src)
    if not m:
        sys.exit('%s: <p class="lead"> がない' % path)
    text = html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))
    text = re.sub(r"\s*\n\s*", "", text).strip()
    out = ""
    for sentence in re.findall(r"[^。]+。?", text):
        if out and len(out) + len(sentence) > DESC_MAX:
            break
        out += sentence
    return re.sub(r"\$([^$]+)\$", lambda m: plain(m.group(1), path), out)


def put(src, name, body, anchor, before, path):
    """<!-- site:name --> の区画を body に置き換える。まだなければ anchor の前か後に入れる。"""
    block = "<!-- site:%s (%s) -->\n%s\n<!-- /site:%s -->\n" % (name, GENERATED, body, name)
    old = re.compile(r"<!-- site:%s [\s\S]*?<!-- /site:%s -->\n" % (name, name))
    if old.search(src):
        return old.sub(lambda m: block, src, count=1)
    m = re.search(anchor, src)
    if not m:
        sys.exit("%s: site:%s を入れる場所が見つからない" % (path, name))
    at = m.start() if before else m.end()
    return src[:at] + block + src[at:]


def head(src, path, url, prefix, index):
    lines = []
    if url:
        title = html.unescape(re.search(r"<title>(.*?)</title>", src).group(1))
        desc = description(src, path)
        e = lambda s: html.escape(s, quote=True)
        lines += [
            '<meta name="description" content="%s">' % e(desc),
            '<link rel="canonical" href="%s">' % url,
            '<meta property="og:type" content="%s">' % ("website" if index else "article"),
            '<meta property="og:site_name" content="%s">' % e(SITE_NAME),
            '<meta property="og:title" content="%s">' % e(title),
            '<meta property="og:description" content="%s">' % e(desc),
            '<meta property="og:url" content="%s">' % url,
            '<meta property="og:image" content="%sog.png">' % SITE_URL,
            '<meta property="og:locale" content="ja_JP">',
            '<meta name="twitter:card" content="summary">',
        ]
    else:
        lines.append('<meta name="robots" content="noindex">')
    lines += [
        '<link rel="icon" href="%sfavicon.ico" sizes="48x48">' % prefix,
        '<link rel="icon" href="%sfavicon.svg" type="image/svg+xml">' % prefix,
        '<link rel="apple-touch-icon" href="%sapple-touch-icon.png">' % prefix,
    ]
    return "\n".join(lines)


NOSCRIPT = ('<noscript><p class="noscript">'
            "このページは、数式の表示に JavaScript を使う。"
            "無効になっていると、数式は TeX の記法のまま表示される。"
            "</p></noscript>")


def toc(src, path):
    """ページ内の目次。スクリプトで後から入れると本文が押し下げられるので、HTML に書いておく。

    見出しの文字は data-toc があればそれを、なければ h2 の中身を使う。数式は $…$ のまま残し、
    本文と一緒に main.js が描画する。
    """
    main = re.search(r"<main>[\s\S]*</main>", src)
    items = []
    for attrs, inner in re.findall(r"<h2\b([^>]*)>([\s\S]*?)</h2>", main.group(0) if main else ""):
        anchor = re.search(r'\bid="([^"]+)"', attrs)
        if not anchor:
            continue
        label = re.search(r'\bdata-toc="([^"]+)"', attrs)
        if label:
            text = label.group(1)
        else:
            text = re.sub(r'<span class="sec-no">(.*?)</span>', "\\1\u2002", inner)
            text = re.sub(r"<[^>]+>", "", text).strip()
        items.append('  <li><a href="#%s">%s</a></li>' % (anchor.group(1), text))
    if not items:
        sys.exit("%s: 目次に載せる h2(id つき)がない" % path)
    title = "この章の内容" if "/" in path else "このページの内容"
    return "\n".join(['<nav class="toc" id="toc" aria-label="%s">' % title,
                      '<p class="toc-title">%s</p>' % title, "<ol>"] + items + ["</ol>", "</nav>"])


def footer(prefix):
    lines = [
        '<footer class="site-footer">',
        '  <p>%s ・ <a href="%sabout.html">この教材について</a></p>' % (COPYRIGHT, prefix),
    ]
    if LICENSE_HTML:
        lines.append("  <p>%s</p>" % (LICENSE_HTML % REPO))
    lines += [
        '  <p>本文は生成 AI を使って作成した。誤りや分かりにくい箇所に気づいたら、'
        '<a href="%s/issues">GitHub の Issues</a> で知らせてほしい。</p>' % REPO,
        "</footer>",
    ]
    return "\n".join(lines)


def lastmod(rel):
    """最後のコミットの日付。未コミットの変更があれば今日。"""
    def git(*args):
        return subprocess.run(("git",) + args, cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if git("status", "--porcelain", "--", rel):
        return datetime.date.today().isoformat()
    return git("log", "-1", "--format=%cs", "--", rel) or datetime.date.today().isoformat()


def main():
    check = "--check" in sys.argv[1:]
    chapters = sorted(glob.glob(os.path.join(ROOT, "[0-9][0-9]-*", "*.html")))
    pages = ([os.path.join(ROOT, "index.html"), os.path.join(ROOT, "about.html")]
             + chapters + [os.path.join(ROOT, "404.html")])
    stale = []
    urls = []

    def save(path, new):
        rel = os.path.relpath(path, ROOT)
        old = open(path, encoding="utf-8").read() if os.path.exists(path) else None
        if new == old:
            return
        stale.append(rel)
        if not check:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new)

    for path in pages:
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        src = open(path, encoding="utf-8").read()
        index = rel == "index.html"
        missing = rel == "404.html"      # どの階層の URL でも表示されるので、絶対パスで参照する
        url = None if missing else SITE_URL + ("" if index else rel)
        prefix = "/" if missing else ("" if "/" not in rel else "../")

        new = put(src, "head", head(src, rel, url, prefix, index), r"<title>.*?</title>\n", False, rel)
        if not missing:
            new = put(new, "noscript", NOSCRIPT, r'<header class="site-header">[\s\S]*?</header>\n', False, rel)
            new = re.sub(r'<nav class="toc"[^>]*></nav>\n', "", new)   # 手本から写した空の目次
            new = put(new, "toc", toc(new, rel), r'<div class="layout">\n', False, rel)
        new = put(new, "footer", footer(prefix), r"\n</main>", True, rel)
        save(path, new)
        if url:
            urls.append((url, rel))

    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, rel in urls:
        date = lastmod(rel) if not check or rel not in stale else datetime.date.today().isoformat()
        sitemap.append("  <url><loc>%s</loc><lastmod>%s</lastmod></url>" % (url, date))
    sitemap.append("</urlset>")
    save(os.path.join(ROOT, "sitemap.xml"), "\n".join(sitemap) + "\n")

    if check and stale:
        print("古い: " + ", ".join(stale))
        print("python3 tools/site.py を実行する")
        sys.exit(1)
    print("%d ページ。%s" % (len(pages), ("更新: " + ", ".join(stale)) if stale else "変更なし"))


if __name__ == "__main__":
    main()
