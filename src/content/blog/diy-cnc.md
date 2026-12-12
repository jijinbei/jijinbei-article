---
title: "PCB切削用CNCを自作体験記"
date: 2026-12-12
image: "/images/diy-cnc/cover.png"
tags: ["cnc","電子工作","機械工作","claude"]
---
![完成したCNC](/images/diy-cnc/1487.jpg)

この記事は、[広島大学 HiCoder & ゲーム制作同好会GSD Advent Calendar 2026](https://adventar.org/calendars/13346) の12日目の記事です。

また、Kernel/VM@北陸 第9回で発表した「AIにCNCを設計してもらったら、人間は下請けになった」の記事版でもあります。
発表スライドはこちらです。

<https://speakerdeck.com/jijinbei/cnc-shitauke>

# はじめに

最近、CNCがアルミやステンレスを削るYouTube Shortsをずっと見ていました。
多軸の加工機がタービンやインペラを削り出す動画です。

<https://www.youtube.com/shorts/1OIA5mSl1o4>
<https://www.youtube.com/shorts/34XdUCKFA_8>

見ているうちにドーパミンが出まくって、家にもCNCが欲しくなりました。

とはいえ、いきなり金属を削る機械は難しいので、初心者向けに**PCB（プリント基板）切削専用**のCNCを目標に作ることとしました。

# つくったもの

| 項目 | 値 |
|---|---|
| 加工範囲 | X 200 × Y 150 × Z 50 mm（Yはテーブルが前後に動く） |
| 外形 | 約 521 × 448 × 457 mm（幅 × 奥行 × 高さ） |
| 主軸 | 300 W DCスピンドル（φ52、ER11、最高 12,000 rpm） |
| 送り | SFU1204ボールねじ（リード 4 mm）＋ NEMA17（48 mm）× 3 |
| 案内 | MGN12レール 6本・MGN12Hブロック 12個（1レールに2個） |
| 制御 | MKS DLC32（ESP32、TMC2209 × 3）、24 V 150 W電源（LRS-150-24） |
| 費用 | 総額 約15万円（ボール盤などの工具を含む） |

構成は、アルミフレームの門型にX軸とZ軸を載せ、テーブルが前後に動いてY軸になる形です。

<video src="/images/diy-cnc/1488.mp4" poster="/images/diy-cnc/1488-poster.jpg" controls muted playsinline preload="metadata"></video>

# 設計

CNCを設計した経験はないので、設計の下書きを Claude に頼みました。
3DCADは[SolidCraft](https://solidcraft.io)を使い、Claudeに3Dモデルを作ってもらっています。

<https://solidcraft.io>

頼んだのは次のものです。

- 全体の3Dモデル（フレーム、軸、主軸、3Dプリント部品）
- 部品表と見積もり
- 組立手順書・加工図・1:1の型紙

最終的に、組立手順書は88ページになりました。
手順書の中に、アルミ板とフレームの穴あけ・タップの加工図と、印刷して部材に貼る1:1の型紙も入っています。

<div class="photos">

![組立手順書の表紙。v0.4の全体図と仕様表](/images/diy-cnc/assembly-manual.png)
![組立手順書のXキャリッジのページ](/images/diy-cnc/manual-page.png)

</div>

組立手順書・加工図・穴あけのやり方・型紙を1冊にまとめた製作マニュアル（v0.4、2026年11月24日版）を置いておきます。

<object class="pdf" data="/images/diy-cnc/cnc-manual.pdf" type="application/pdf">
ブラウザでPDFを表示できない場合は、[PCB専用CNC v0 製作マニュアル（PDF、8.1 MB）](/images/diy-cnc/cnc-manual.pdf)を開いてください。
</object>

## 3Dモデル

Claudeが作ったSolidCraftの3Dモデルです。

<script>self.ModelViewerElement = { meshoptDecoderLocation: "/vendor/meshopt-ready.js" };</script>
<script type="module" src="/vendor/model-viewer.min.js"></script>
<model-viewer id="cnc-model" class="model" src="/images/diy-cnc/cnc-v0.4.glb" poster="/images/diy-cnc/model-poster.jpg" alt="PCB専用CNC v0.4 の3Dモデル" camera-controls touch-action="pan-y" auto-rotate auto-rotate-delay="0" rotation-per-second="15deg" camera-orbit="35deg 70deg auto" environment-image="neutral" exposure="0.7" shadow-intensity="1" interaction-prompt="none"></model-viewer>
<script>
  // OBJ から変換したので材質が全部つや消し (metallic 0, roughness 1)。少し金属っぽくして陰影を出す
  document.getElementById("cnc-model").addEventListener("load", (e) => {
    for (const m of e.target.model.materials) {
      m.pbrMetallicRoughness.setMetallicFactor(0.35);
      m.pbrMetallicRoughness.setRoughnessFactor(0.45);
    }
  });
</script>

元のデータは次からダウンロードできます。

- [SolidCraftのファイル（.sc、8.8 MB）](/images/diy-cnc/pcb-cnc-v0.4.sc)
- [STEP（7.1 MB）](/images/diy-cnc/pcb-cnc-v0.4.step)：ほかのCADでも開けます
- [glTF（.glb、2.1 MB）](/images/diy-cnc/cnc-v0.4.glb)：上の表示用。ポリゴンを減らしたもの

## 剛性解析

[FieldCraft](https://github.com/tangency-labs/fieldcraft)で剛性解析をしました。
FieldCraftは、構造・熱・流体を有限要素法などで解析できるオープンソースのソフトです。

<https://github.com/tangency-labs/fieldcraft>

条件は、フレームを含めたv0.4のモデルで、工具の先端に10 Nの力をかけています。

![PCB専用CNC v0.4 の剛性解析。Zに10 N、Yに10 N、1次の揺れの3つの結果](/images/diy-cnc/stiffness.jpg)

| 条件 | 結果 |
|---|---|
| Zに10 N（下から押す） | Z方向 0.77 µm/N（そのときYに 0.10） |
| Yに10 N | Y方向 0.35 µm/N |
| 固有振動 | 1次 61 Hz、2次 106 Hz |

たとえばZ方向では、工具の先端を10 Nで押すと約7.7 µm逃げる計算です。

# 部品の調達

部品表をもとに、Amazon、AliExpress、ミスミ、モノタロウで買いました。
総額は約15万円です。
工具のような再利用できるものを除くと、これくらいのクラスのCNCを一台7万円ぐらいで作れると思います。

<div class="photos">

![Amazonの注文履歴。ボール盤、NEMA17ステッピングモータ、MDF板、Y端子、エンドストップ](/images/diy-cnc/buy-amazon.png)
![AliExpressの注文履歴。ハトメ、Tナット、ER11コレット、FR4銅張り基板](/images/diy-cnc/buy-aliexpress.png)
![ミスミの注文履歴。アルミフレームとアルミ板の切り板](/images/diy-cnc/buy-misumi.png)

</div>

ミスミのアルミフレームとアルミ板は、長さや寸法を指定して切った状態で買っています。

アルミ板やフレームに穴をあけるために、ボール盤を購入しています。
CNCを作るために、まず別の工作機械を買うことになりました。
クソ邪魔です。

![買ったボール盤](/images/diy-cnc/1385.jpg)

# フレームを組む

アルミフレームを組み、リニアガイドとボールねじ、モーターを取り付けていきます。
モーター台などは3Dプリンタで印刷しました。
モーターはかなり熱くなるので、耐熱性のあるPETGフィラメントを用いています。

<div class="photos">

![ベースのフレーム](/images/diy-cnc/1376.jpg)
![フレームを立ち上げたところ](/images/diy-cnc/1378.jpg)
![3Dプリント部品](/images/diy-cnc/1381.jpg)
![Y軸のボールねじとリニアガイド](/images/diy-cnc/1386.jpg)

</div>

![Yテーブルを載せたところ](/images/diy-cnc/1391.jpg)

# アルミを削る

組立と並行して、ボール盤でアルミフレームとアルミ板を加工します。
加工図どおりに穴をあけ、型紙を貼ってホールソーで大きな穴をあけ、金ノコで切りました。

<div class="photos">

![ボール盤で穴あけ](/images/diy-cnc/1395.jpg)
![ボール盤とバイス](/images/diy-cnc/1407.jpg)

</div>

当然、床に切り粉が大量に落ちます。
私の部屋は1Kで普段ここでご飯を食べており、2週間もアルミを削り続けていたため、テンションだだ下がり食べていました。
もうやりたくないです。

![床の切り粉](/images/diy-cnc/1431.jpg)

# 干渉と加工ミス

手順書どおりに組んでいくと、部品が干渉して入らない箇所がありました。

![Claudeとのやりとり](/images/diy-cnc/ai-apology.png)

> いいえ、ホールソーのせいではありません。φ26の穴は合っていて、ナットの胴もちゃんと入っています。合わないのはフランジ用のM4の穴（F1〜F4）で、原因は私の設計ミスです。

φ26の穴は合っていて、間違っていたのはフランジ固定用のM4の穴の位置でした。

![金ノコで切断](/images/diy-cnc/1446.jpg)

なので、これのために金ノコで3時間ほど削る作業を追加でしないといけなくなりました。

一方で、自分も加工ミスをしています。
貫通穴を作る際に、ホルソーと干渉してしましました。

![型紙を貼ってホールソーで穴あけ](/images/diy-cnc/1441.jpg)

設計の間違いも加工の間違いも、実物を組んで初めてわかりました。

<div class="photos">

![アルミ板の取り付け](/images/diy-cnc/1437.jpg)
![アルミで作ったモーターブラケット](/images/diy-cnc/1450.jpg)

</div>

# Z軸と主軸

X軸のキャリッジにZ軸のプレートを付け、主軸（300 W DCスピンドル）を取り付けます。

<div class="photos">

![X軸を載せたところ](/images/diy-cnc/1455.jpg)
![Z軸を付けたところ](/images/diy-cnc/1460.jpg)
![Z軸プレート](/images/diy-cnc/1462.jpg)

</div>

# 配線

コントローラはMKS DLC32です。
ESP32とステッピングモータドライバ（TMC2209）3個が載っている基板です。
ケースは3Dプリントし、24 V電源とケーブルチェーンを付けて配線しました。

<div class="photos">

![MKS DLC32とケース](/images/diy-cnc/1464.jpg)
![電源](/images/diy-cnc/1466.jpg)
![配線したところ](/images/diy-cnc/1469.jpg)
![ケースに入れたDLC32](/images/diy-cnc/1475.jpg)

</div>

# トラブル：ドライバ基板の電源が死んでいた

配線が終わり、PCとUSBでつなぐと、DLC32と通信できませんでした。
Kernel/VMで発表する前日です。

調べると、24 Vは来ているのに、その先の5 Vと3.3 Vが0 Vでした。
基板上の24 V→5 Vの変換回路が初期不良で動いていませんでした。
USBシリアル変換もESP32も、この5 V系から電源をとっているので、PCから見えなかったわけです。
ソフトのドライバではなく、物理のドライバ（基板）の不良です。

```mermaid
flowchart LR
  PSU["外部電源 24V"] --> DC5["24V→5V 変換"]
  DC5 -. "5V（0Vになっていた）" .-> DC3["5V→3.3V 変換"]
  DC3 --> ESP["ESP32"]
  DC5 -. "5V（0Vになっていた）" .-> USB["USB<br>シリアル変換"]
  PC["PC"] -- "USB" --> USB
  USB --> ESP
  classDef broken stroke:#cf222e,stroke-width:3px
  class DC5 broken
```

<div class="msg alert">

ここからは真似しないでください。

</div>

仕方がないので、5 Vの系統に外から5 Vを直接入れました。
これで3.3 Vも立ち上がり、PCから接続できるようになりました。

<div class="photos">

![DLC32](/images/diy-cnc/1476.jpg)
![外から5Vを入れたところ](/images/diy-cnc/1477.jpg)

</div>

# 動いた

初めて軸を動かしたときの動画です。

<video src="/images/diy-cnc/1468.mp4" poster="/images/diy-cnc/1468-poster.jpg" controls muted playsinline preload="metadata"></video>

# 最初の基板を削る

最初に削ったのは、ADS-B（航空機が出す1090 MHzの信号）を受信するための基板です。
アンテナとバンドパスフィルタを、自作している電磁界シミュレータ（[EMCraft](https://github.com/jijinbei/emcraft)）で設計しました。

<https://github.com/jijinbei/emcraft>

設計データから作ったフィルタの3Dモデルです。

<model-viewer class="model model-small" src="/images/diy-cnc/filter.glb" alt="3段ヘアピン型バンドパスフィルタの3Dモデル" camera-controls touch-action="pan-y" camera-orbit="20deg 55deg auto" environment-image="neutral" exposure="0.9" shadow-intensity="1" interaction-prompt="none"></model-viewer>

| 項目 | 値 |
|---|---|
| 基板 | FR4 1.6 mm、66.0 × 53.6 mm。裏面は全面グランド |
| 共振器 | U・逆U・Uのヘアピン3個。線幅 2.0 mm、高さ 33.6 mm、腕の中心間隔 10 mm |
| 共振器間の隙間 | 1.0 mm |
| 入出力 | 50 Ω線路（幅 3.06 mm）を、端のヘアピンの外側の腕に、下端から 3.5 mm の高さでつなぐ |

FR4の銅張り基板を削って、パターン以外の銅を除去します。

<video src="/images/diy-cnc/1489.mp4" poster="/images/diy-cnc/1489-poster.jpg" controls muted playsinline preload="metadata"></video>

<div class="photos">

![削っているところ](/images/diy-cnc/1490.jpg)
![削っているところ（パターン）](/images/diy-cnc/1492.jpg)

</div>

削り終えた基板の両端にSMAコネクタをはんだ付けしました。
3段のヘアピン型バンドパスフィルタです。

<div class="photos">

![完成したフィルタ（表）](/images/diy-cnc/1495.jpg)
![完成したフィルタ（裏、全面グランド）](/images/diy-cnc/1493.jpg)

</div>

記念すべき第一段の基板は、エンドミルが細すぎるため削る際に曲がってしまい、ズレが発生していました。

# 今後やりたいこと

最初に掃除機を導入したいです。
切り粉が大量に出て肺に悪いし、掃除が面倒だからです。
他にも、キャリブレーション機構を作り平坦度を測定し、より高精度に基板を作る計画を立てています。
まだまだやることがいっぱいあります。

# 機械工作にClaudeを使ってみて

設計からの手順書・加工図・型紙までを一通り作ってくれたおかげで、CNCを設計したことがなくても、最後まで作りきれました。
一方で、穴位置の間違いや部品の干渉は、実物を組むまでわかりませんでした。

それでも、手を動かす部分はとても楽しかったです。
工作はまだAIの領域ではありません、ギュられない領域なので職に困っている方は機械工作をやろう。

# おわりに

完成したCNCを眺めているだけで、動画ではない方法でドーパミンが出るようになりました。
みなさんもCNCを自作してドーパミン出していこう。
