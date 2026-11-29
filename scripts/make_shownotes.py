#!/usr/bin/env python3
"""Build per-episode show notes markdown from chapters.json, for Season 3
("Bushido: The Soul of Japan") of the Spotify show
"Bilingual Books バイリンガルで本を聴く". Structure copied from
~/Documents/representative-men-of-japan-reader/scripts/make_shownotes.py.

Descriptions below are original summaries written for this podcast, not
presented as Nitobe's own words.
"""
import json
import os

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAPTERS = json.load(open(os.path.join(REPO, "data", "chunks", "chapters.json"), encoding="utf-8"))
OUT_DIR = os.path.join(REPO, "shownotes")
os.makedirs(OUT_DIR, exist_ok=True)

DESCRIPTIONS = {
    "01_ethical_system": {
        "jp": "新渡戸稲造が「武士道とは何か」を定義する序論。封建制の子でありながら今も道徳の道を照らす騎士道の光、という本書全体のテーマを提示する。",
        "en": "Nitobe's opening definition of Bushido — chivalry as a flower indigenous to Japan, born of feudalism yet still illuminating the moral path today.",
    },
    "02_sources_of_bushido": {
        "jp": "武士道を形づくった三つの源泉――仏教・神道・儒教(孔子と孟子)――、そして陽明学との出会いを解説する章。",
        "en": "The three wellsprings of Bushido — Buddhism, Shintoism, and Confucianism — and Nitobe's digression on Wang Yang-ming's philosophy of conscience.",
    },
    "03_rectitude": {
        "jp": "武士道の第一の徳「義」を論じる。義から派生した「義理」が、いかに本来の意味から離れて堕落しうるかという鋭い指摘も含む。",
        "en": "Rectitude, the first and most cogent precept of the samurai code — and Nitobe's sharp critique of how Giri can degenerate into mere fear of censure.",
    },
    "04_courage": {
        "jp": "「勇」とは向こう見ずな蛮勇ではなく、正義のための行いであるという武士道の勇気観。幼少期の厳しい訓練や、敵への敬意を示す逸話も語られる。",
        "en": "True Valor as doing what is right, not reckless daring — with vivid anecdotes of samurai childhood training and chivalrous respect for worthy enemies.",
    },
    "05_benevolence": {
        "jp": "仁――武士道における慈悲の美徳。熊谷次郎直実の悲話を中心に、武士の荒々しさと優しさが同居する姿を描く。",
        "en": "Benevolence, the tender virtue of the samurai — centered on the famous, sorrowful story of the warrior Kumagaye and the young enemy he could not bring himself to kill.",
    },
    "06_politeness": {
        "jp": "礼儀作法の精神的な意義を論じる。茶の湯を「魂の鍛錬」として読み解き、贈り物の作法に見る日米の発想の違いにも触れる。",
        "en": "Politeness as spiritual discipline, with the tea ceremony read as a form of soul-training, and a classic East-West contrast in gift-giving etiquette.",
    },
    "07_veracity": {
        "jp": "「誠」を論じる章。武士の一言は証文より重く、礼儀のために真実を曲げることは決して正当化されなかったという、武士道における嘘と誠実さの位置づけ。",
        "en": "Veracity — why a samurai's single word carried more weight than a written bond, and why politeness was never accepted as an excuse to bend the truth.",
    },
    "08_honor": {
        "jp": "「名誉」の章。名誉は境遇や他人の評価からではなく、各人が自らの役割を果たすところに宿るという孟子由来の考え方と、恥の感覚が武士をどう律したかを描く。",
        "en": "Honor, drawn from Mencius's idea that true honor lies within oneself — and how a vivid sense of shame disciplined the samurai from childhood.",
    },
    "09_duty_of_loyalty": {
        "jp": "「忠義」の章。主君への献身を、西洋的な個人の良心や契約の論理と対比させながら論じ、ソクラテスの最期を引いて忠義と良心の関係を考察する。",
        "en": "The Duty of Loyalty — devotion to one's lord examined against Western ideas of individual conscience, with Socrates's death cited as a parallel to loyal conviction.",
    },
    "10_education_and_training": {
        "jp": "武士の教育と鍛錬を扱う章。知識そのものよりも人格の陶冶を重んじた武士の教育観、そして「学びて思わざれば則ち罔し」という孔子の言葉に重ねて論じる。",
        "en": "Education and Training of a Samurai — character over mere knowledge, echoing Confucius's warning that learning without thought is labor lost.",
    },
    "11_self_control": {
        "jp": "「克己」の章。喜びや怒りを表に出さない武士の自制心と、それが時に誤解を招く無表情さとして西洋人の目にどう映ったかを論じる。",
        "en": "Self-Control — the samurai discipline of showing no sign of joy or anger, and how this stoicism was sometimes misread by Western observers as coldness.",
    },
    "12_suicide_and_redress": {
        "jp": "切腹と敵討の制度を扱う、本書で最も重い章の一つ。死を軽んじることではなく、生がより困難なときにあえて生き抜くことこそ真の勇気だという逆説を論じる。",
        "en": "The Institutions of Suicide and Redress — one of the book's heaviest chapters, built around the paradox that true valor sometimes means daring to live, not to die.",
    },
    "13_the_sword": {
        "jp": "「刀」の章。刀は武士の忠義と名誉の象徴であったという位置づけと、「打たれることは勝つことなり」という逆説的な武士道の美学を描く。",
        "en": "The Sword, the Soul of the Samurai — the blade as a symbol of loyalty and honor, and the paradoxical aesthetic that to be beaten can itself be a kind of conquest.",
    },
    "14_training_and_position_of_woman": {
        "jp": "女性の教育と地位を扱う章。娘として・妻として・母として自らを犠牲にすることが美徳とされた価値観を、新渡戸自身の視点から描く(現代の視点からは批判的に読める記述も含む)。",
        "en": "The Training and Position of Woman — Nitobe's account of self-sacrifice as a feminine virtue, a chapter best read with a critical, contemporary eye.",
    },
    "15_the_influence_of_bushido": {
        "jp": "武士道が日本の国民性にどう浸透したかを論じる章。「花の中では桜、人の中では武士」という本居宣長の歌を引き、武士道精神の広がりを描く。",
        "en": "The Influence of Bushido — how the samurai code seeped into the wider culture, built around Motoori Norinaga's famous verse on the cherry blossom and the Yamato spirit.",
    },
    "16_is_bushido_still_alive": {
        "jp": "「武士道はなお生きているか」。制度としての武士道は失われても、その精神はなお日本人の中に息づいているという新渡戸の見立てを、吉田松陰の歌とともに描く。",
        "en": "Is Bushido Still Alive? — Nitobe's claim that even as the institution faded, its spirit still lived on beneath the surface, illustrated with Yoshida Shōin's verse.",
    },
    "17_the_future_of_bushido": {
        "jp": "最終章「武士道の未来」。武士道は桜の花のように、形としては潔く散りゆくとしても、その光と栄光は長く生き続けるだろうという、本書を締めくくる展望。",
        "en": "The Future of Bushido — the book's closing argument that, like the cherry blossom, the form may fall away while its light and glory long survive.",
    },
}


def main():
    for c in CHAPTERS:
        slug = c["slug"]
        if slug not in DESCRIPTIONS:
            continue
        desc = DESCRIPTIONS[slug]
        body = f"""# 第{c['num']}回　{c['jp_title']} / {c['en_title']}

**{c['jp_title']} / {c['en_title']}** (Bushido: The Soul of Japan, 新渡戸稲造 / Inazo Nitobe)

Bilingual Books バイリンガルで本を聴く — Season 3「武士道」

{desc['en']}

## この回について

{desc['jp']}

## 出典・ライセンス

英語原文: Inazo Nitobe, *Bushido: The Soul of Japan* (13th edition, 1908, public domain,
Project Gutenberg #12096)。
日本語訳: 既存の邦訳は使用せず、英語原文からiori/Claudeが新規に翻訳。
音声: Google Cloud Text-to-Speech(公開・再配布が利用規約で許可されたサービス)。制作: iori。

読書サイト(対訳・読み上げ付き): https://iori73.github.io/bushido-reader/chapters/{slug}.html
"""
        out_path = os.path.join(OUT_DIR, f"{slug}.md")
        open(out_path, "w", encoding="utf-8").write(body)
        print("wrote", out_path)


if __name__ == "__main__":
    main()
