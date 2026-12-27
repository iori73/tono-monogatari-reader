# tono-monogatari-reader

柳田国男『遠野物語』(1910)を、日本語原文→英語(新訳)の対訳チャンクで読み・聴けるバイリンガル読書サイト。
Bilingual Books Podcast の新シーズン(2026-11-29 着手)。仕組みは S4 `nature-of-japanese-reader` を流用。

## 状態(2026-12-27 更新)

- [x] 原文の取得と確認(下記「権利の根拠」)
- [x] 構造化: 献辞・序文・巻頭歌と全119話。ルビ・柳田の注(○)・第119話の歌を保持(`scripts/parse_aozora.py`)
- [x] チャンク分割: 全11回・1,239チャンク(`scripts/split_chunks.py`)
- [x] 英訳(日本語原文から新規。6並行で訳し、用語の揺れを統一済み)
- [x] サイトのビルドと表示確認(SP 390px: ルビ・注・話番号、横はみ出しなし)
- [x] Figma カバー 11枚(3000×3000、不透明 PNG、`artwork/`)
- [x] Spotify 用タイトル・説明文(HTML)・公開日時(`spotify-episode-metadata.md`、`shownotes/`)
- [x] 音声合成(2026-12-04。全11回 12〜27分・計約4.3時間、`audio_podcast/` は gitignore。鍵は `~/dev/tono-monogatari-reader/.gcp-key.json`、プロジェクト dynamic-point-509814-s5)
- [x] アップロード用に 48kbps モノラルへ再エンコード(全11本 4.5〜9.6MB、`~/dev/ai-ops/output/instagram/bilingual-books-podcast/assets/tono-audio/`)
- [x] GitHub Pages 公開 https://iori73.github.io/tono-monogatari-reader/ (branch `tono-s5` の /docs)
- [ ] Spotify へのアップロードとスケジュール。**次の一手**:
  1. ~~開始日を決める~~ → **2027-02-06(土) 開始、毎週土曜 08:00、全11回(最終回 2027-04-17)**。2026-12-27 に決定(河野さんが Claude に一任)。S4 の最終回 1/30 の翌週で、曜日と時刻も S4 と同じ。日程は `make_spotify_metadata.py --start 2027-02-06` で反映済み
     - 予約の前に確認: 今の音声は 日本語→英語・Neural2 で、2026-12-25 の「全シーズン 英語→日本語」と S4 の声(Chirp 3 HD Aoede)より前のもの。作り直しは約16万字。1月の無料枠は S1〜S3(約73万字)が使うので、2/1 以降に作ると安全
     - 説明文に読書サイトのリンクが入ったまま。S4 では 2026-12-25 に外した
  2. 河野が Chrome で Spotify for Creators にログイン(2026-12-04 はログイン画面で止まった)
  3. claude-in-chrome の file_upload で上の 48kbps 版を1本ずつ上げてみる(10MB 未満なので可能なはず。未検証。だめなら河野がドラッグ)
  4. 各回 タイトル・説明(HTML トグル)・カバー `artwork/tono-cover-NN.png`・日付を `spotify-episode-metadata.md` どおりに入れて「スケジュール」。「今すぐ公開」は押さない

## 権利の根拠(2026-11-29 に図書カードを開いて確認)

- 著者: 柳田国男。青空文庫の作家データで生年 1875-07-31・没年 1962-08-08。日本の保護期間(当時は死後50年)は
  2012-12-31 に満了。2018年の70年への延長は、すでに切れた作品には及ばない。パブリックドメイン。
- 作品: 『遠野物語』初出 1910(明治43)年6月14日。米国でも 1929 年以前の刊行でパブリックドメイン。
- 本文の出典: 青空文庫 作品ID 52504(新字新仮名) https://www.aozora.gr.jp/cards/001566/card52504.html
  (XHTML `files/52504_49667.html` を 2026-11-29 に取得)
  - 底本: 『遠野物語・山の人生』岩波文庫、岩波書店(1976年4月16日第1刷、入力は2010年3月5日第50刷)
  - 入力: Nana ohbe / 校正: 阿部哲也
  - 備考: 青空文庫は「不適切と受け取られる可能性のある表現」があるとして、そのままの形で公開している。本サイトも原文のまま
- 英訳: Ronald A. Morse 訳(1975)やネット上の訳は使っていない。訳者には参照を禁じ、日本語原文だけから訳した。
  英語の書名も Morse 訳の "The Legends of Tono" を避けて "Tales of Tono" にした。
- 載せていないもの: 題目(話の索引)と図版4点(家の間取り図・略図。図版は 1935年の増補版から採られたもの)。

## データの場所

| ファイル | 内容 |
|---|---|
| `data/raw/aozora-52504.xhtml` | 取得した原本(Shift_JIS)。`.utf8.html` は UTF-8 に変換したもの |
| `data/raw/tono-structure.json` | 献辞・序文・巻頭歌・全119話の構造。ルビは `｜本字《よみ》`。外字は JIS X 0213 の面区点から変換(覔・挊・雞・厲・〻) |
| `data/chunks/NN_slug.chunks.json` | `{jp, en, para_break, kind, jp_ruby?, tts_jp?, tts_en?}`。kind = title / story_no / body / note / subhead / song / dedication / epigraph |
| `data/translations/NN_slug.en.json` | 英訳の正本(チャンクと同じ順の配列)。`GLOSSARY.md` が用語集 |
| `data/episode-titles.json` | 各回の題(日英) |
| `artwork/tono-cover-NN.png` | Spotify カバー。Figma `t1TmZXTMJG8QpnIyEwnXBu`「05 Podcast」の Section `Tono Monogatari — Episode Covers`(1488:665)、色は変数 `tono-monogatari` |

## 作り方

```
python3 scripts/parse_aozora.py            # XHTML → tono-structure.json
python3 scripts/split_chunks.py            # → data/chunks(英語があるファイルは上書きしない)
python3 scripts/merge_translations.py      # data/translations の英訳を取り込む(件数ずれ・空欄で止まる)
python3 scripts/make_manifest.py           # chapters.json
npm run build                              # dist/(公開用は npm run build:pages → docs/)
python3 scripts/make_spotify_metadata.py   # spotify-episode-metadata.md と shownotes/
python3 -m venv .venv && .venv/bin/pip install -r scripts/requirements.txt
.venv/bin/python scripts/tts_google.py --dry-run --chapter 02_tales_001_011   # 送る SSML を確認
.venv/bin/python scripts/tts_google.py --all --creds <鍵のパス>               # audio_podcast/*.mp3
```

## 読み上げ(TTS)の工夫

- ルビの読みを SSML `<sub alias="よみ">本字</sub>` で渡す(例: 附馬牛＝つくもうし)。ルビは初出にしか付かないので、
  2字以上で読みが1つに定まる語は、2回目以降にも同じ読みを当てる(572語)。
- 話番号は「その一 / Tale 1.」、各回の題は「題。第N話から第M話。」と読む。注の ○ と歌の「一　」は読まない。

## 要確認(河野さん判断)

1. ~~公開日~~: 2027-02-06(土)から毎週土曜 08:00 に決定(2026-12-27)。S4『日本人の自然観』の後に続く。
2. 訳者が「自信がない」と挙げた箇所(第119話の歌の古い方言の語、`Yoshiko the Fool`=芳公 の表記 など)。
   歌で柳田自身が「不明」とした語は、意味を作らずローマ字のまま残した。
3. 山の名などの英語表記(Mount Shiromi 等)は、ルビに従ったヘボン式・長音記号なし。
