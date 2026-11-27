# あめが　ふりつづいている — GitHub Pages ブログ

白地・一段組みの、日本語の文章を読むためのブログです。記事はMarkdownで保存し、GitHub ActionsでHTMLに変換してGitHub Pagesへ公開します。

ブログ名は「あめが　ふりつづいている」です。紹介文・自己紹介・2本の記事は仮のものです。記事は画面上に「サンプル」と表示されます。個人の過去の会話や非公開資料は含めていません。

## 入っているもの

- 日付順の記事一覧、記事ページ、自己紹介ページ
- スマホ用レイアウト、記事の折りたたみ目次
- 見出し・画像・引用・表・コード・脚注
- HTMLへの下書き出力の除外
- 公開URLを設定したときのAtomフィード・サイトマップ・OGメタ情報
- `main`更新時のGitHub Pages自動公開設定
- `dist/`に生成済みのHTML（ZIP版のみ同梱）

## 公開方法

1. 自分のGitHubアカウントに、新しいリポジトリを作成します。自分のトップページにする場合は、名前を `自分のユーザー名.github.io` にします。無料プランで公開する場合は **Public** を選びます。
2. このフォルダの中身を、リポジトリの `main` ブランチに配置します。`build.py`・`site.json`・`.github/`などがリポジトリの直下になるようにします。ZIPファイルをそのまま置いても動きません。
3. リポジトリの **Settings → Pages → Build and deployment → Source** で **GitHub Actions** を選びます。
4. **Actions → Publish blog → Run workflow** を実行します。以後は `main` の更新で自動公開します。
5. ワークフローの完了後、**Settings → Pages → Visit site** で公開ページを確認します。

`blog` などの通常のリポジトリ名でも使えます。その場合のURLは `https://ユーザー名.github.io/blog/` のようになります。記事とCSSは相対リンクなので、どちらにも対応します。

公開先URLはGitHub Actionsが取得します。独自ドメインを使う場合は、GitHub Pages側で別途ドメイン設定を行ってください。

### Macから最初のファイルを送る場合

新しい空のリポジトリを作成してから、このフォルダで実行します。`YOUR_NAME`は自分のGitHubユーザー名に置き換えてください。

```bash
git init -b main
git add .
git commit -m "Create Markdown blog"
git remote add origin https://github.com/YOUR_NAME/YOUR_NAME.github.io.git
git push -u origin main
```

GitHubのログイン認証が別途必要です。`.github/workflows/pages.yml`は隠しフォルダの中にあるため、ブラウザのファイルアップロードを使う場合は取りこぼさないようにしてください。

## ブログ名を変える

`site.json`の `title` と `description` を書き換えます。`url`は通常空のままで構いません。自己紹介は `about.md` に書きます。

```json
{
  "title": "好きなブログ名",
  "description": "ブログの短い紹介文。",
  "url": ""
}
```

## 記事を追加する

`drafts/article-template.md`をコピーし、例えば `posts/2026-11-28-my-note.md` として保存します。ファイル名は半角英小文字・数字・ハイフンを使います。日付順に表示され、同日の記事はファイル名の降順になります。

```markdown
+++
title = "記事のタイトル"
date = "2026-11-28"
category = "ノート"
description = "一覧に表示する短い紹介文。"
draft = false
sample = false
+++

ここに本文を書きます。

## 見出し

段落の間は一行空けます。

![画像の説明](../assets/photo.jpg)

> 引用文

出典：著者『書名』、ページ、URLなど。
```

`+++`で囲まれた部分はTOML形式です。引用符を含む値は、例えば `title = '「引用」のあるタイトル'` のように単一引用符を使うと書きやすくなります。本文には見出し2（`##`）から使用します。タイトルは設定から自動で表示します。

画像は `assets/` に置き、記事から `../assets/ファイル名` として参照します。ほかの記事にリンクするときは、同じ `posts` フォルダ内の出力先名、例えば `[別の記事](2026-11-27-first-note.html)` を使います。

GitHubのWeb画面から記事を編集して **Commit changes** すれば更新できます。スマホでも編集可能です。HTMLを直接編集する必要はありません。

### 下書き

`drafts/`内のファイルはビルド対象外です。`posts/`内でも `draft = true` にすると、記事HTML・一覧・フィード・サイトマップには出力しません。ただし、Publicリポジトリに置いたMarkdownファイル自体は閲覧できます。非公開にしたい文章は、公開リポジトリに入れないでください。

記事の日付は並び順の指定です。未来の日付でも `draft = false` なら出力されます。予約投稿機能はありません。

## Macで表示を確認する

Python 3.12以降を使用します。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build.py
python -m http.server 8000 --directory dist
```

ブラウザで `http://localhost:8000` を開きます。原稿を変更したら再度 `python build.py` を実行し、ブラウザを更新します。ZIP内の生成済み `dist/index.html` を直接開いても本文を確認できます。

サイトの訪問者にはPythonやJavaScriptのインストールは不要です。記事は通常のHTMLなのでJavaScriptを無効にしていても読めます。

## 参考にしたもの

- [参考ページ：Yurii「ブレストという思想」](https://yurii7812.github.io/homepage/#/ja/brainstorm-philosophy/guide.md) — 白地、本文中心の一段組み、見出し・図・引用の配置を参考にしました。元の記事本文とプログラムは転載していません。
- [GitHub Pagesとは](https://docs.github.com/ja/pages/getting-started-with-github-pages/what-is-github-pages)
- [GitHub Pagesのカスタムワークフロー](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
- [Python-Markdown](https://python-markdown.github.io/)

## 補足

コメント欄、ログイン、記事編集画面、アクセス解析は含めていません。公開HTMLに外部CDNやアクセス解析への自動接続はありません。記事に外部画像や埋め込みを追加すると、その追加先への通信が発生します。

## タイトルの書体

タイトルは、ゲーム内メッセージを思わせる日本語ドット書体「DotGothic16」で表示します。ポケモンの公式フォントではありません。本文は通常の読みやすい書体です。フォント本体を同梱しているので、閲覧時にGoogle Fontsへの通信は不要です。

- 配布元：[Fontworks DotGothic16](https://github.com/fontworks-fonts/DotGothic16)
- 取得元：[Google Fonts収録ファイル](https://github.com/google/fonts/tree/main/ofl/dotgothic16)
- 同梱ライセンス：`assets/fonts/OFL.txt`（SIL Open Font License 1.1）
