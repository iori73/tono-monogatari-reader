#!/usr/bin/env python3
"""Write spotify-episode-metadata.md (titles, HTML descriptions, schedule) and shownotes/*.md
for the 遠野物語 season of "Bilingual Books バイリンガルで本を聴く".

Summaries are original to this podcast (not Yanagita's words). No em/en dashes anywhere
(Spotify descriptions follow the same rule as the other seasons).
"""
import argparse, datetime, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHAPTERS = json.loads((ROOT / "data" / "chunks" / "chapters.json").read_text(encoding="utf-8"))
SITE = "https://iori73.github.io/tono-monogatari-reader"

# Mon/Wed/Fri 07:00 JST, 11 episodes from --start (default: first Mon/Wed/Fri after today)
WEEKDAYS = {0: "Mon", 2: "Wed", 4: "Fri"}


def schedule(start):
    d, out = start, []
    while len(out) < 11:
        if d.weekday() in WEEKDAYS:
            out.append(f"{d.isoformat()} ({WEEKDAYS[d.weekday()]})")
        d += datetime.timedelta(days=1)
    return out


RANGES = {1: "献辞・序文", 2: "第1話〜第11話", 3: "第12話〜第23話", 4: "第24話〜第39話", 5: "第40話〜第55話",
          6: "第56話〜第68話", 7: "第69話〜第80話", 8: "第81話〜第92話", 9: "第93話〜第101話",
          10: "第102話〜第114話", 11: "第115話〜第119話"}
RANGES_EN = {1: "Dedication and preface", 2: "Tales 1 to 11", 3: "Tales 12 to 23", 4: "Tales 24 to 39",
             5: "Tales 40 to 55", 6: "Tales 56 to 68", 7: "Tales 69 to 80", 8: "Tales 81 to 92",
             9: "Tales 93 to 101", 10: "Tales 102 to 114", 11: "Tales 115 to 119"}

DESCRIPTIONS = {
    1: ("柳田国男が、遠野の人・佐々木鏡石から聞いた話を「一字一句をも加減せず」書き留めた経緯を語る序文。遠野への旅の情景と、「願わくはこれを語りて平地人を戦慄せしめよ」という一文で知られる。",
        "Yanagita's preface: how he wrote down, word for word, the stories told to him by Kyoseki Sasaki of Tono, his own journey through the valley, and his famous wish that these tales might make the people of the plains tremble."),
    2: ("遠野郷の地勢から始まり、山の奥に住む山人、山男と山女、神隠しにあった娘、そして風の騒がしい日に帰ってくる「寒戸の婆」の話まで。",
        "The lay of the Tono region, the mountain folk who live deep in the hills, mountain men and mountain women, girls spirited away, and the Old Woman of Samuto who comes home on windy days."),
    3: ("旧家にまつられるオクナイサマ、オシラサマ、ザシキワラシ。ザシキワラシが去った家に起きた出来事と、亡くなった曾祖母が戻ってくる話。",
        "The gods kept in old houses: Okunai-sama, Oshira-sama, and the Zashiki-warashi, what befell a house the Zashiki-warashi left, and a great-grandmother who came back after her death."),
    4: ("村の旧家「大同」の由来、早池峯と白望の山にまつわる不思議、人にさらわれる子どもたち、そして猿と狼の経立の恐ろしさ。",
        "Where the old Daido houses came from, strange things on Mount Hayachine and Mount Shiromi, children carried off by strangers, and the fearsome futtachi of monkeys and wolves."),
    5: ("狼と人との出会い、熊と組み合った男、女をさらう猿の経立、仙人峠の猿。オット鳥、馬追鳥、郭公と時鳥の悲しい由来、そして川に住む河童。",
        "Wolves and the people who met them, a man who wrestled a bear, monkey futtachi that steal women, the sad origins of the otto bird, the horse-driving bird, the cuckoo and the hototogisu, and the kappa in the rivers."),
    6: ("河童の子が生まれた家、狐や白鹿に化かされる猟師。山の中で出会う無人の豪奢な家「マヨイガ」と、安倍貞任にまつわる伝説。",
        "A house where a kappa child was born, a hunter tricked by a fox and a white deer, the Mayoiga, a grand empty house found in the mountains, and the legends of Sadato Abe."),
    7: ("馬と娘の悲恋から生まれたオシラサマの由来、カクラサマの木像、長者屋敷の跡、旧家の間取りと、そこに現れたもの。",
        "How Oshira-sama came from a girl who loved a horse, the wooden figures of Kakura-sama, the site of the rich man's estate, and the plan of an old house and what appeared in it."),
    8: ("死の前後に現れるまぼろし、知らせとして訪れる魂、天狗森の大男、山に明るい男が見たもの。",
        "Apparitions seen near the hour of death, souls that come as a sign, the huge man of Tengumori, and what a man who knew the mountains saw there."),
    9: ("死にかけた人が見た、あの世への道。明治の大津波で妻を亡くした男が、渚で妻の霊に出会う話（第99話）など、魂の行方をめぐる話。",
        "Tales of where the souls go: the road a dying man walked toward the other world, and a man who lost his wife in the great tsunami of Meiji and met her spirit on the shore (Tale 99)."),
    10: ("小正月の夜の行事と占い、雪女、雨風祭。罪人を斬った所と伝えられるダンノハナ、六十を越えた老人を追いやったという蓮台野、館の跡。",
         "Little New Year's night and its rites and divinations, the snow woman, the Rain and Wind Festival, Dannohana, said to be where prisoners were beheaded, Rendaino, where the old who passed sixty were sent away, and the ruins of old forts."),
    11: ("遠野に伝わる昔話（山姥、紅皿欠皿）と、獅子踊に古くから用いられてきた歌の詞。柳田自身が「不明」とした語は、無理に意味を作らず原語のまま残している。",
         "Old folktales of Tono (the mountain hag, Benizara and Kakezara) and the words of the songs long sung for the shishi-odori deer dance. Words that Yanagita himself marked as unclear are left as they are, not given an invented meaning."),
}

SOURCE = ("日本語原文: 柳田国男『遠野物語』(1910年刊、著者は1962年没でパブリックドメイン)。"
          "青空文庫(作品ID 52504、底本: 岩波文庫『遠野物語・山の人生』、入力: Nana ohbe、校正: 阿部哲也)の新字新仮名の本文。<br>"
          "英語訳: 既存の英訳は使用せず、日本語原文からiori/Claudeが新規に翻訳。<br>"
          "音声: Google Cloud Text-to-Speech(公開・再配布が利用規約で許可されたサービス)。制作: iori。")


def html_desc(c):
    n = c["num"]
    jp, en = DESCRIPTIONS[n]
    url = f"{SITE}/chapters/{c['slug']}.html"
    return (f"<p><strong>{c['jp_title']} / {c['en_title']}</strong> (遠野物語 / Tales of Tono, 柳田国男 / Kunio Yanagita)</p>"
            f"<p>Bilingual Books バイリンガルで本を聴く｜「遠野物語」第{n}回（{RANGES[n]} / {RANGES_EN[n]}）</p>"
            f"<p>{en}</p>"
            f"<h3>この回について</h3><p>{jp}</p>"
            f"<h3>出典・ライセンス</h3><p>{SOURCE}</p>"
            f"<p>読書サイト(対訳・読み上げ付き): <a href=\"{url}\">{url}</a></p>")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", help="YYYY-MM-DD (first episode on or after this Mon/Wed/Fri)")
    a = ap.parse_args()
    start = (datetime.date.fromisoformat(a.start) if a.start
             else datetime.date.today() + datetime.timedelta(days=1))
    SCHEDULE = schedule(start)
    assert len(CHAPTERS) == 11
    md = ["# 遠野物語 Spotifyエピソード メタデータ一覧", "",
          "> 2026-11-29 作成。音声のアップロードは河野が Spotify for Creators にドラッグ&ドロップ、",
          "> タイトル・説明(HTML トグルをオンにして貼る)・カバー・公開日時を Claude が入力してスケジュールする。",
          f"> 公開日時: 月・水・金 07:00 JST({SCHEDULE[0]} から)。「今すぐ公開」は選ばない。", ""]
    out = ROOT / "shownotes"; out.mkdir(exist_ok=True)
    for c, when in zip(CHAPTERS, SCHEDULE):
        n = c["num"]
        title = f"第{n}回　{c['jp_title']} / {c['en_title']}"
        desc = html_desc(c)
        for s in (title, desc):
            assert "—" not in s and "–" not in s, s
        md += [f"## #{n:02d} {when} 07:00 JST", "",
               f"- 音声: `audio_podcast/{c['slug']}.mp3`",
               f"- カバー: `artwork/tono-cover-{n:02d}.png`", "",
               f"**タイトル**: {title}", "", "**説明文(HTML)**:", "```html", desc, "```", ""]
        (out / f"{c['slug']}.md").write_text(f"# {title}\n\n{desc}\n", encoding="utf-8")
    (ROOT / "spotify-episode-metadata.md").write_text("\n".join(md), encoding="utf-8")
    print("wrote spotify-episode-metadata.md and", len(CHAPTERS), "shownotes")


if __name__ == "__main__":
    main()
