#!/usr/bin/env bash
# さくらのレンタルサーバへ rsync で転送する。公開するファイルだけを送る(.git や tools は送らない)。
#
#   tools/deploy.sh         何が送られ、何が消えるかを表示するだけ
#   tools/deploy.sh --go    実際に転送する
#
# 転送先は、環境変数 DEPLOY_DEST か、リポジトリ直下の .deploy.env に書く。
#   DEPLOY_DEST=アカウント名@アカウント名.sakura.ne.jp:www/math-note/
# 末尾の / を忘れない。転送先には、コントロールパネルでドメインに割り当てたフォルダを指定する。
set -euo pipefail
cd "$(dirname "$0")/.."

if [ -z "${DEPLOY_DEST:-}" ] && [ -f .deploy.env ]; then
  # shellcheck disable=SC1091
  . ./.deploy.env
fi
if [ -z "${DEPLOY_DEST:-}" ]; then
  echo "DEPLOY_DEST がない。このファイルの先頭の説明を読む" >&2
  exit 1
fi
case "$DEPLOY_DEST" in
  */) ;;
  *) echo "DEPLOY_DEST の末尾に / が要る: $DEPLOY_DEST" >&2; exit 1 ;;
esac

mode=(--dry-run)
if [ "${1:-}" = "--go" ]; then
  mode=()
fi

# 説明文やフッターが古いままなら止める
python3 tools/site.py --check

# 転送先にだけあるファイルは消す(--delete)。ただし消すのは、下の一覧に当てはまるものに限られる
rsync -rlptz --delete --itemize-changes --chmod=D755,F644 "${mode[@]}" \
  --include='/.htaccess' \
  --include='/index.html' \
  --include='/about.html' \
  --include='/404.html' \
  --include='/robots.txt' \
  --include='/sitemap.xml' \
  --include='/favicon.svg' \
  --include='/favicon.ico' \
  --include='/apple-touch-icon.png' \
  --include='/og.png' \
  --include='/assets/***' \
  --include='/[0-9][0-9]-*/' \
  --include='/[0-9][0-9]-*/*.html' \
  --exclude='*' \
  ./ "$DEPLOY_DEST"

if [ ${#mode[@]} -gt 0 ]; then
  echo
  echo "表示しただけで、転送していない。よければ tools/deploy.sh --go"
else
  echo
  echo "転送した。tools/check-live.sh で応答を確かめる"
fi
