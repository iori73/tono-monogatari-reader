# Podcast ビジュアル資産 デザインガイドライン(v2: Main Component方式)

「Bilingual Books バイリンガルで本を聴く」番組配下の全ての本(茶の本・代表的日本人・武士道・以降の
新刊)で使う、エピソードカバー画像 + Instagram名言カードの正の仕様。
**河野はFigmaを直接編集せず、Claudeがこのドキュメントに従って`use_figma`で自動生成する。**

> 2026-10-11、旧方式(`clone()`ベースの個別複製)から**Main Component + Instance方式**へ移行した。
> 旧方式の仕様はこのファイルの履歴(git log)に残っている。旧canonical master(`676:1554`、
> セクション「0930 2008」)は`_Legacy/`へ退避済みで、今後は使わない。

## 正のFigmaファイル

- File key: `t1TmZXTMJG8QpnIyEwnXBu` (Thumbnail-Icon-WIP)
- Page: `spotify podcast` (node `619:1467`)
- 新設 `_Components` セクション(node `954:175`)に以下の2つのMain Componentがある:
  - **Podcast Episode Cover**: node `954:176`
  - **Podcast Quote Card**: node `956:513`

## Variables(シリーズカラー)

Collection: **`Podcast Cover / Series Color`**(Mode 1つ、COLOR型、scope: `FRAME_FILL`/`SHAPE_FILL`)

| 変数名 | 値 (0-1 RGB) | 備考 |
|---|---|---|
| `book-of-tea` | `{r:0.455, g:0.498, b:0.294}` | 抹茶グリーン(既存踏襲) |
| `representative-men-of-japan` | `{r:0.5725, g:0.6315, b:0.7255}` | 紺の淡色版。旧方式は「紺を0.5opacityで白背景に重ねる」技法だったが、**実効色をそのまま不透明variableとして焼き込んだ**(背景depend無しで自己完結させるため) |
| `bushido` | `{r:0.53, g:0.28, b:0.23}` | 新規: 鈍い弁柄色(紅)。既存2色(緑・青灰)と被らない色相 |

新しい本を追加するときは、このcollectionに変数を1つ追加するだけでよい(被らない色相を選ぶこと)。

## Text Styles

| スタイル名 | フォント | サイズ | 用途 |
|---|---|---|---|
| `Podcast Cover/Display` | Work Sans Regular | 104 | 話番号・章タイトルJP/EN・書籍タイトルJP/EN |
| `Podcast Cover/Label` | Work Sans Regular | 80 | 著者名JP/EN |
| `Podcast Cover/Quote` | Work Sans Regular | 72 | 名言カードの引用文EN/JP |
| `Podcast Cover/Source` | Work Sans Regular | 44 | 名言カードの出典 |

## Main Component 1: Podcast Episode Cover (`954:176`)

1280×1280、`clipsContent: true`。ノード構造(すべて安定した技術名、instance化しても維持される):

```
COMPONENT "Podcast Episode Cover" (1280x1280, fills[0] = variable-bound series color)
├── FRAME "episode-row" (x=80,y=80, VERTICAL auto-layout, itemSpacing=40, 左寄せ, HUG)
│   ├── TEXT "episode-number"           例 "#1"            Display style
│   └── FRAME "chapter-title-block" (VERTICAL, itemSpacing=0, **w=1120 固定**, 左寄せ)
│       ├── TEXT "chapter-jp"                                Display style
│       └── TEXT "chapter-en"                                Display style
└── FRAME "credit" (x=80,y=609, **w=1120 固定**, VERTICAL, itemSpacing=24, 右寄せ)
    ├── FRAME "series-title-block" (FILL width, 右寄せ, itemSpacing=0)
    │   ├── TEXT "series-jp"   w=1120固定, textAlignHorizontal=RIGHT   Display style
    │   └── TEXT "series-en"   w=1120固定, textAlignHorizontal=RIGHT   Display style
    └── FRAME "author-block" (FILL width, 右寄せ, itemSpacing=0)
        ├── TEXT "author-jp"  w=1120固定, textAlignHorizontal=RIGHT   Label style
        └── TEXT "author-en"  w=1120固定, textAlignHorizontal=RIGHT   Label style
```

**重要: `chapter-title-block`とその子テキストは`w=1120`固定+`textAutoResize=HEIGHT`。**
章タイトルが長い場合(例: "Bushido as an Ethical System")は自動で2行に折り返される。
HUG幅のままだと1280pxのフレームからテキストがはみ出す(2026-10-11に実際に発生させて修正した
事故: 最初HUGのまま作ったら"Bushido as an Ethical System"がフレーム右端を突き抜けた)。

### 新しいエピソードカバーを作る手順

```js
const mc = await figma.getNodeByIdAsync('954:176');
const inst = mc.createInstance();
section.appendChild(inst); // 既存のSectionか新規Sectionに配置、pitch=1320px厳守
inst.x = x; inst.y = 80;

function setText(instance, name, chars) {
  const t = instance.findOne(n => n.name === name && n.type === 'TEXT');
  t.characters = chars; // フォントは事前に loadFontAsync 済みであること
}
setText(inst, 'episode-number', '#1');
setText(inst, 'chapter-jp', '...');
setText(inst, 'chapter-en', '...');
setText(inst, 'series-jp', '...');   // 書籍シリーズ共通、通常は省略可(masterの値のまま)
setText(inst, 'series-en', '...');
setText(inst, 'author-jp', '...');
setText(inst, 'author-en', '...');

// シリーズカラーを変える場合(master=代表的日本人の色がデフォルト)
const seriesVar = /* Podcast Cover / Series Color の該当変数 */;
inst.fills = [figma.variables.setBoundVariableForPaint({ ...inst.fills[0] }, 'color', seriesVar)];
```

## Main Component 2: Podcast Quote Card (`956:513`)

エピソードカバーと**同じ背景色システム・同じWork Sans書体**を使う、Instagram投稿用の名言カード。

```
COMPONENT "Podcast Quote Card" (1280x1280, fills[0] = variable-bound series color, clipsContent)
├── FRAME "quote-stack" (x=80,y=300, VERTICAL auto-layout, itemSpacing=48, w=1120固定, 左寄せ)
│   ├── TEXT "quote-en"   w=1120固定, textAutoResize=HEIGHT   Quote style   ← 英語を先に(IG例外ルール)
│   └── TEXT "quote-jp"   w=1120固定, textAutoResize=HEIGHT   Quote style
└── TEXT "source"  (x=80, 下端から80px, w=1120固定, 右寄せ, opacity=0.8)   Source style
    例: "武士道 第1章「武士道という倫理体系」\nBushido, Chapter 1 — Bushido as an Ethical System"
```

サンプル(武士道 第1章、`quote-candidates.md`より)を master自体に実データとして入れてある
(マスターをそのまま1枚目のカードとして使える)。新しいカードを作るときは `createInstance()` →
`quote-en`/`quote-jp`/`source`を書き換え → 必要ならシリーズ色を変える、という同じ手順。

## 書き出し手順(v2: 複製不要、直接スケール書き出しでOK)

**旧方式の「一時複製→拡大→書き出し→削除」は、このMain Component方式ではもう不要。**
旧方式は埋め込みラスター画像をリスケールすると画質が壊れる問題への対策だったが、
新しいコンポーネントは画像を含まない純粋なベクター+テキストなので、`exportAsync`の
`constraint`で直接スケール指定できる(マスター自体は1280×1280のまま変更されない):

```js
const node = await figma.getNodeByIdAsync(instanceOrComponentId);
const bytes = await node.exportAsync({ format: 'PNG', constraint: { type: 'SCALE', value: 3000 / 1280 } });
```

2026-10-11にQuote Cardで実際にテスト済み(3000×3000、268KB、問題なし)。

## 既存の確定済みアセット(このv2移行では変更していない)

- 茶の本: `book-of-tea-reader/artwork/episode-cover-01.png` 〜 `07.png`(旧方式で既に書き出し済み、再書き出し不要)
- 代表的日本人: `representative-men-of-japan-reader/artwork/episode-cover-01.png` 〜 `06.png`(同上)
- 武士道: 未書き出し。Main Component方式で15話ぶんのInstanceをFigma上に作成済み
  (セクション「Bushido — Episode Covers」)。`artwork/`への書き出しは河野の希望があり次第実施する

## Figma上のセクション構成(2026-10-11時点)

| セクション | node ID | 内容 |
|---|---|---|
| `_Components` | `954:175` | Main Component 2点(Episode Cover・Quote Card) |
| `Representative Men of Japan — Episode Covers v3` | `954:189` | 新方式、全6話のInstance |
| `The Book of Tea — Episode Covers v3` | `954:18070` | 新方式、全7話のInstance |
| `Bushido — Episode Covers` | `954:18162` | 新方式、全15話のInstance(第16・17章は翻訳完了後に追加) |
| `_Legacy/...` (複数) | `672:195`, `679:195`, `948:4690`, `676:1571` | 旧方式・重複・用途不明の試作。削除はしていない(河野判断) |

### 河野への申し送り

- 代表的日本人の**旧v2セクションの第1話フレームを、Main Component作成作業中に誤って削除してしまった**
  (`figma.createComponentFromNode`を親フレームごと`remove()`した事故)。実害は無い
  — 同内容を正しくMain Componentとして再構築し、v3セクションに第1話Instanceとして存在する。
  旧v2セクションは残り5話のみ(リネームして`_Legacy/`に退避済み)。元の6話が必要な場合はv3の
  Instanceを参照すればよい
- `_Legacy/Frame 39`・`_Legacy/0930 2008`は用途が特定できなかったため、リネームのみで中身は未確認。
  必要なければ河野の判断で削除してよい
- `linkedin post`セクション(`788:3278`)はPodcastと無関係の内容のため、今回は一切触っていない
