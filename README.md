# JIJINBEIの記事

Astro で作った個人ブログ。

## 記事の書き方

`src/content/blog/<slug>.md` を追加する。URL は `/blog/<slug>/` になる。
記法は標準の Markdown (GFM) + 数式 (`$...$`, `$$...$$`)。Zenn 記法は使わない。

```md
---
title: "タイトル"
date: 2026-12-07
image: "/images/<slug>/cover.png"   # 一覧のサムネイル・SNSカード用（省略可）
tags: ["rust"]
draft: false   # true なら公開しない
---
```

- 画像: `public/images/<slug>/xxx.png` に置き、`![](/images/<slug>/xxx.png)`
- 脚注: `本文[^1]` と `[^1]: 注釈`
- 図: ` ```mermaid ` のコードブロックは [Mermaid](https://mermaid.js.org/) の図になる（ブラウザで描画。ライト/ダークに追従）
- リンクカード: URL だけの段落（前後に空行を入れた `<https://...>`）はカードになる。OGP はビルド時に取得して `src/link-card-cache.json` に保存する（取り直すときはその URL の項目を消す）。取得できない URL は普通のリンクのまま
- 注意書き: `<div class="msg">` / `<div class="msg alert">`（中身の前後に空行）

## コマンド

```sh
bun install
bun run dev      # http://localhost:4321
bun run build    # dist/ に出力
```

## 修正依頼

各記事の末尾に「GitHub で編集して PR を送る」「Issue で指摘する」リンクがある。
誤字・内容の修正は Pull Request で受け付ける。
