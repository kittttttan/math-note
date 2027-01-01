# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

高校数学から大学数学科の内容へ進む、日本語の独学用教材。ビルドのない静的 HTML で、https://math.kittttttan.info/ に公開している。全体の説明は [README.md](README.md) にある。

## コマンド

依存パッケージもテストフレームワークもない。Node.js と Python 3 だけで動く。章を書いたり直したりしたら、次の順に実行する。

```sh
python3 tools/tidy.py 04-analysis2/10-stokes.html     # 和文の体裁。引数のファイルを直接書き換える
node tools/check.js "$PWD/assets/katex/katex.min.js" 04-analysis2/10-stokes.html   # 1 章だけ検査
node tools/check.js "$PWD/assets/katex/katex.min.js" index.html about.html */*.html  # 全体を検査
python3 tools/site.py                                 # head、目次、フッター、sitemap.xml を生成（--check は調べるだけ）
```

- `check.js` は、問題を見つけても終了コード 0 で終わる。最後の行が `all checks passed` か `PROBLEMS: n` かを見る。
- `check.js` が調べるのは、KaTeX の構文と、`<table class="tt">` の真理値表の値だけ。数学の正しさ、リンク切れ、SVG と `<script>` の中身は調べない。
- `tools/deploy.sh` は表示だけ、`--go` で本番に転送する。`--go` はユーザーの指示があるときだけ実行する。転送後は `tools/check-live.sh` で確かめる。
- `sitemap.xml` の日付は、未コミットの変更があれば今日、なければ最後のコミットの日付になる。`site.py` を実行した日とコミットした日がずれると `site.py --check` が失敗し、`deploy.sh` も止まる。もう一度 `site.py` を実行すれば直る。

## 構造

- 1 章が 1 つの HTML ファイル（`NN-科目/NN-章.html`）で、本文、SVG の図、章に固有の `<style>` と `<script>` をすべて含む。テンプレートはないので、新しい章は同じ科目の直近の章を手本にする。
- `<!-- site:… -->` の区画は `tools/site.py` の生成物で、手で編集しない。文面を変えるときは `site.py` を直す。説明文と OGP は `<title>` と `<p class="lead">` から作られる。lead に新しい数式を入れて `site.py` が止まったら、`TEX` の表に足す。
- `assets/main.js` は、数式の描画、章内目次の現在地の表示、配色の切り替えを受け持つ。目次そのものは `site.py` が `main` の中の `id` つき h2 から HTML に書くので、見出しを変えたら `site.py` を実行する。数式の描画は読み込み時の 1 回だけで、SVG の中は対象外。図の中の文字は `<text>` で書き、スクリプトであとから入れる文字列に `$…$` を使わない（使うなら `mathNote.renderMath(要素)` を呼ぶ）。
- 操作できる図のスクリプトは、共通ファイルにせず各章の末尾に直接書く。「解析 II」の章にある `FX` などの補助関数も、章ごとに中身が違う。
- 色は `assets/style.css` の CSS 変数か、それを使うクラス（SVG では `c1` `c2` `f1` `f2` `line` `line-muted` `panel` など）で指定する。直接の色指定は、暗い配色で読めなくなる。暗い配色の値は、`prefers-color-scheme` と `[data-theme="dark"]` の 2 か所にあるので、両方を直す。
- `.htaccess` の CSP は、読み込み先を自サイトと Cloudflare Web Analytics に限っている。CDN などの外部リソースは本番で動かない。また、さくらのサーバでは `.htaccess` に `Options` を書くと 500 エラーになる。
- `deploy.sh` は、許可リストにあるファイルだけを送る。ルート直下に公開ファイルを足すときは、そこにも足す。`404.html` だけは絶対パスで参照する。

## 章の書き方

`00-logic/01-propositions.html` が、分量、語り口、証明、図、演習の量の基準。読者の前提は高校数学と、それまでの章だけとする。

- 構成: 問い → 歴史 → 具体例から定義へ → 定理と証明 → よくある誤解と反例 → 演習（確認、標準、発展。解答つき）→ まとめ → 出典。
- 定義、定理、例は、章ごとに 1 つの通し番号を共有する（定義 10.1、定理 10.2、例 10.3）。図は別の通し番号。ほかの章から「『解析 I』の定理 3.9」のように文字で参照されているので、番号を変えるときは全体を grep して直す。
- 囲みは `box def` `box thm` `box ex` `box hist` `box warn`、証明は `proof`、演習は `exercise` と `details.answer` を使う。
- 歴史の記述（人物、年、著作、経緯）は、必ず資料で確かめる。確かめた資料だけを `<ul class="refs">` に載せ、何を確かめたかを `supports` に書く。記憶だけで書誌を書かない。
- `about.html` は、確認の範囲と時期（歴史の照合は 2027 年 1 月など）を読者に約束している。作業の実態が変わったら、`about.html` と `README.md` も直す。

新しい章を足すときは、`index.html` の目次と、前の章の `nav.pager` も更新する。`README.md` の章数の表も直す。コミットは 1 章ごとで、件名は「解析 II 第10章「面積分とベクトル解析の定理」を追加」の形。
