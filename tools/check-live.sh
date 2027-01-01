#!/usr/bin/env bash
# 公開したサイトの応答を確かめる。.htaccess を変えたあとや、最初の転送のあとに実行する。
#
#   tools/check-live.sh [URL]     URL を省くと https://math.kittttttan.info
set -uo pipefail
base="${1:-https://math.kittttttan.info}"
base="${base%/}"
bad=0

# expect 説明 期待する文字列 実際の値
expect() {
  if printf '%s' "$3" | grep -qi -- "$2"; then
    echo "  ok  $1"
  else
    echo "  NG  $1 (期待: $2 / 実際: ${3:-なし})"
    bad=$((bad + 1))
  fi
}
status() { curl -s -o /dev/null -w '%{http_code}' "$@"; }
header() { curl -s -o /dev/null -D - "${@:2}" | tr -d '\r' | grep -i "^$1:" | head -1; }

echo "$base"
expect "トップページが表示される" 200 "$(status "$base/")"
expect "章が表示される" 200 "$(status "$base/00-logic/01-propositions.html")"
expect "ないページは 404" 404 "$(status "$base/no-such-page.html")"
expect "404 のページが独自のものになっている" "ページが見つからない" "$(curl -s "$base/no-such-page.html")"
expect ".git は見えない" 404 "$(status "$base/.git/HEAD")"
expect "tools は置かれていない" 404 "$(status "$base/tools/site.py")"
expect "README は置かれていない" 404 "$(status "$base/README.md")"
expect "HTTP は HTTPS へ転送される" "location: https://" "$(header location "http://${base#*://}/")"
expect "HSTS が送られる" "max-age=31536000" "$(header strict-transport-security "$base/")"
expect "CSP が送られる" "default-src 'self'" "$(header content-security-policy "$base/")"
expect "CSP が Web Analytics を許可している" "static.cloudflareinsights.com" "$(header content-security-policy "$base/")"
expect "404 の応答にも CSP が付く" "frame-ancestors 'none'" "$(header content-security-policy "$base/no-such-page.html")"
expect "HTML は UTF-8" "utf-8" "$(header content-type "$base/")"
expect "HTML は圧縮される" gzip "$(header content-encoding -H 'Accept-Encoding: gzip' "$base/02-analysis1/06-derivative.html")"
expect "JS は圧縮される" gzip "$(header content-encoding -H 'Accept-Encoding: gzip' "$base/assets/katex/katex.min.js")"
expect "フォントの種類が正しい" "font/woff2" "$(header content-type "$base/assets/katex/fonts/KaTeX_Main-Regular.woff2")"
expect "フォントは長くキャッシュされる" "max-age=31536000" "$(header cache-control "$base/assets/katex/fonts/KaTeX_Main-Regular.woff2")"
expect "HTML は毎回確かめられる" "no-cache" "$(header cache-control "$base/")"
expect "sitemap.xml がある" 200 "$(status "$base/sitemap.xml")"
expect "robots.txt がある" 200 "$(status "$base/robots.txt")"
expect "favicon.ico がある" 200 "$(status "$base/favicon.ico")"

echo
if [ "$bad" -eq 0 ]; then
  echo "すべて ok"
else
  echo "NG が $bad 件"
  exit 1
fi
