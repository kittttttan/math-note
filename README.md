# 数学ノート

高校数学から出発して、大学の数学科で学ぶ内容を順にたどる独学用の教材。定義と定理を並べるだけでなく、その概念がなぜ必要になったのか、誰がどんな問題のなかで考えたのかを、具体例と図をまじえて説明する。各章の終わりに、解答つきの演習がある。

公開先: https://math.kittttttan.info/

## 内容

| フォルダ | 科目 | 章 |
|---|---|---|
| `00-logic/` | 論理と証明 | 4 |
| `01-sets/` | 集合と写像 | 5 |
| `02-analysis1/` | 解析 I | 9 |
| `03-linear/` | 線形代数 | 10 |
| `04-analysis2/` | 解析 II | 10 |
| `05-topology/` | 位相空間 | 9 |
| `06-algebra/` | 群・環・体 | 13 |
| `07-complex/` | 複素解析 | 12（全 14 章の予定） |

測度とルベーグ積分、多様体は準備中。科目どうしの依存関係は、トップページの「全体の地図」にある。

## 生成 AI を使っている

本文、図、演習とその解答は、生成 AI（Anthropic の Claude）が書いた。対象とする読者、扱う分野と順序、章の構成は作者が決めた。専門家による査読は受けていない。

内容をどこまで確かめてあるかは、[この教材について](https://math.kittttttan.info/about.html)（`about.html`）に書いた。要点は次のとおり。

- 数式の記法は、プログラムで検査している。
- 歴史の記述は、2027 年 1 月に資料と照合した。照合した資料は、各章の終わりの「出典」にある。
- 定義、定理、証明、演習の解答には、誤りが残っているかもしれない。

## 誤りを見つけたら

[Issues](https://github.com/kittttttan/math-note/issues) で知らせてほしい。章の名前と、節の番号か定理の番号があると、場所がすぐに分かる。

## 手もとで読む

ビルドは要らない。このリポジトリを取得して、`index.html` をブラウザで開けば読める。数式の表示に使う KaTeX も同梱してあるので、ネットワークにつながっていなくてもよい。

`404.html` だけは、サーバーの上で表示することを前提に、絶対パスで書いてある。

## 構成

```
index.html            トップページ（全体の地図と目次）
about.html            この教材について
404.html              ページが見つからないときの表示
NN-科目/NN-章.html    各章。1 章が 1 ファイルで、章に固有の図とスクリプトも中に書く
assets/style.css      共通のスタイル。配色は CSS 変数で管理する
assets/main.js        数式の描画、章内目次の現在地の表示、配色の切り替え
assets/katex/         KaTeX（同梱）
tools/                検査、整形、公開のためのスクリプト
```

章はどれも、問い → 歴史 → 具体例から定義へ → 定理と証明 → よくある誤解と反例 → 演習 → まとめ → 出典、の順に書く。

## 章を足す、直す

章を書いたり直したりしたあとは、次の順に実行する。Node.js と Python 3 が要る。

```sh
# 1. 和文の体裁を整える（段落内の改行、丸かっこの全角化）
python3 tools/tidy.py 04-analysis2/10-stokes.html

# 2. 数式がすべて描画できるかを検査する
node tools/check.js "$PWD/assets/katex/katex.min.js" index.html about.html */*.html

# 3. 説明文、OGP、フッター、sitemap.xml をそろえる
python3 tools/site.py
```

- `<!-- site:… -->` で囲まれた区画は `tools/site.py` が生成する。手で編集しない。
- ページの説明文は、各ページの `<p class="lead">` から作られる。lead に新しい数式を入れると `tools/site.py` が止まるので、スクリプトの中の `TEX` の表に、その数式の文字での書き方を足す。
- 新しい章は、`index.html` の目次と、前後の章の「前の章」「次の章」にも足す。
- 歴史の記述（人物、年、著作、経緯）は資料で確かめ、確かめた資料だけを章末の「出典」に載せる。

アイコン（`favicon.svg` など）の図柄を変えるときは、`tools/icons.py` を直して実行する。

## 公開する

さくらのレンタルサーバに、rsync で転送する。送るのは公開に必要なファイルだけで、`README.md`、`LICENSE*`、`tools/`、`.git/` は送らない。

転送先は、リポジトリ直下の `.deploy.env`（git の管理外）に書く。

```sh
DEPLOY_DEST=アカウント名@アカウント名.sakura.ne.jp:www/math-note/
```

```sh
tools/deploy.sh          # 何が送られ、何が消えるかを表示するだけ
tools/deploy.sh --go     # 実際に転送する
tools/check-live.sh      # 公開したサイトの応答を確かめる
```

サーバーの設定は `.htaccess` にある。サーバーの手前には Cloudflare のプロキシがいて、HTTP から HTTPS への転送は、`.htaccess` ではなく、Cloudflare の Always Use HTTPS で行っている。`.htaccess` の `Cache-Control` がそのままブラウザに届くように、Cloudflare の Browser Cache TTL は「Respect Existing Headers」にしてある。

## ライセンス

- 本文と図（文章、SVG の図、演習とその解答、アイコン）: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja)。出所を示せば、営利かどうかを問わず、転載、配布、翻訳、改変ができる。
- プログラム（`tools/`、`assets/main.js`、`assets/style.css`、各ページの `<script>` と `<style>` の中身、`.htaccess`）: MIT ライセンス。
- `assets/katex/` の KaTeX は他者のソフトウェアで、MIT ライセンス（`assets/katex/LICENSE`）。

出所の示し方と、AI で作成した部分の扱いは、[LICENSE.md](LICENSE.md) に書いた。
