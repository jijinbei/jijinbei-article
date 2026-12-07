# jijinbei-article

Astro で作った個人ブログ。

## 記事の書き方

`src/content/blog/<slug>.md` を追加する。URL は `/blog/<slug>/` になる。
記法は標準の Markdown (GFM) + 数式 (`$...$`, `$$...$$`)。Zenn 記法は使わない。

```md
---
title: "タイトル"
date: 2026-12-07
emoji: "🦈"
tags: ["rust"]
draft: false   # true なら公開しない
---
```

- 画像: `public/images/<slug>/xxx.png` に置き、`![](/images/<slug>/xxx.png)`
- 脚注: `本文[^1]` と `[^1]: 注釈`
- 注意書き: `<div class="msg">` / `<div class="msg alert">`（中身の前後に空行）

## コマンド

```sh
bun install
bun run dev      # http://localhost:4321
bun run build    # dist/ に出力
```
