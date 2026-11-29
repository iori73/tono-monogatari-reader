# tono-monogatari-reader — 「遠野物語」バイリンガル読書サイト

## 概要
- 柳田国男『遠野物語』(1910、PD)を、日本語原文＋新規の英訳で読むサイトと Podcast(Bilingual Books の新シーズン)
- 静的 HTML/CSS + 軽量 Node ビルド。S4 `~/dev/nature-of-japanese-reader/` と同じパイプライン
- 全体の運用: `~/dev/ai-ops/ops/bilingual-books-podcast-pipeline.md`

## 守ること
- 権利の根拠と出典(青空文庫 52504・底本・入力/校正者)は README。クレジットを削らない
- 原文を直さない・削らない(青空文庫の備考どおり)
- 既存の英訳(Morse 1975 ほか)を見ない・使わない。英訳の正本は `data/translations/`、用語は `GLOSSARY.md`
- 英訳・説明文に em dash(—)/en dash(–)を使わない
- Spotify は「スケジュール」だけ。「今すぐ公開」は選ばない。音声のアップロードは河野(ツールの制約)
- 鍵ファイル(`*.gcp-key.json`)はコミットしない(.gitignore 済み)
