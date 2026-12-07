---
title: "OfficeでTypstが使える拡張機能を作った話"
date: 2025-12-10
image: "/images/lizard-typst/screenshot1.png"
tags: ["typst","javascript","スライド作成"]
---
![アイコン](/images/lizard-typst/icon.png)

この記事は、[Typst Advent Calendar 2025](https://qiita.com/advent-calendar/2025/typst) の12月16日の記事です。

# はじめに

[Typst](https://typst.app/) は、ドキュメント作成のための新しいマークアップ言語であり、そのシンプルさコンパイル速度の速さから次世代の組版言語として注目されている。
この記事では、~~Microsoft Office~~ [OnlyOffice](https://www.onlyoffice.com/) と[Google Slides](https://workspace.google.com/products/slides/)で Typst を利用できる拡張機能 Lizard Typst を開発した経緯と、その特徴について紹介する。

# 背景

以前はスライドをすべて Typst で作っていた。
その理由は、Office の数式の機能がどれも微妙だったからである。

一方で、研究を進める中で画像編集やレイアウトを変更したい場面が多々あり、Office ならすぐに編集できるのに Typst だと一手間かかり、指導教官、共同研究者に迷惑をかけてしまうことがあった。

ただ、Typst, $\LaTeX$ で数式を書くことは譲れないため、Iguana $\LaTeX$ という選択肢になるが、Office で Typst が使えたら便利だと思い、拡張機能を作ることにした。

<https://www.jonathanleroux.org/software/iguanatex/>

# Lizard Typst の特徴

<https://github.com/ONLYOFFICE/onlyoffice.github.io/pull/457>

<https://github.com/jijinbei/Google-LizardTypst>

TypstはRustで書かれており、WebAssemblyにコンパイルにできるため、直接JavaScriptから呼び出して利用することができる。
[typst.ts](https://github.com/Myriad-Dreamin/typst.ts) は Typst を WebAssembly 経由で利用できるようにした TypeScript ライブラリで、Typst のコンパイル機能を簡単に扱えるようにしている。

Lizard Typst は typst.ts を利用して、Office 上で Typst のコードをコンパイルし、スライドに数式や図を挿入する拡張機能である。

Lizard Typst の主な特徴は以下の通りである。
- **リアルタイムプレビュー**:
    Typst コードを入力すると、即座にプレビューが表示されるため、編集内容をすぐに確認できる。
- **ローカルインストール不要**:
    WebAssembly を利用しているため、Iguana $\LaTeX$ と違ってTypst のコンパイラをローカルにインストールする必要がない。
- **履歴管理**:
    編集履歴を保存し、過去に書いた数式に簡単に戻ることができる。

![alt text](/images/lizard-typst/screenshot1.png)
![alt text](/images/lizard-typst/screenshot4.png)
![alt text](/images/lizard-typst/screenshot2.png)
![alt text](/images/lizard-typst/screenshot3.png)

# 今後の展望

Lizard Typst はまだ開発初期段階にあり、今後も機能追加や改善を続けていく予定です。
現在は Google Slides と ONLYOFFICE のみ対応していますが、将来的には Microsoft PowerPoint をはじめ、他のドキュメント作成ツールへの対応も検討しています。

また、各プラットフォームのマーケットプレイスに拡張機能として正式に公開できないか、現在連絡を取っている段階です。
正式に公開できれば、より多くのユーザーに Typst を手軽に使ってもらえるようになると考えています。

Lizard Typst を通じて、Typst の利便性がより多くの人に届くことを期待しています。