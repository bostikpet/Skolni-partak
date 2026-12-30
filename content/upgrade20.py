"""Build the offline content-only import from the original eight-subject export."""
import hashlib
import json
from pathlib import Path
import sys
import zipfile

from ces6.build import build, check

# chapter, difficulty, worked hint, task, correct option, two distractors, explanation
DATA = """pronouns-frequency|3|Po běžném slovese patří předmětné zájmeno. Příslovce četnosti dej před významové sloveso, ale za tvar slovesa be.|Mia and I train on Fridays. Our coach ___ after school.|usually meets us|meets usually we|usually meet our|Coach je jednotné číslo. Za meets použij předmětné us.
dates|3|V britské angličtině čteme datum 2 May jako the second of May. U složených číslovek změň na řadovou jen poslední část.|Jak přečteš britské datum 23 April?|the twenty-third of April|the twenty-three of April|the twentieth-three of April|Tři je three, třetí je third. Twenty se nemění.
present-continuous|3|Při otázce přesuň am, is nebo are před podmět. Ve slově run zdvoj n před koncovkou -ing. V make naopak vypusť koncové e.|Look at Ben and Jo! Why ___ towards the bus?|are they running|is they running|are they runing|Dvě osoby vyžadují are. Ve tvaru running zdvojíme n.
present-contrast|1|Rozlišuj zvyk a právě probíhající činnost. Every week obvykle ukazuje na opakování. Look! často uvádí děj, který pozorujeme právě teď.|Look! Tom ___ a picture right now.|is drawing|draw|are drawing|Právě probíhající děj vyjádříš pomocí is a drawing.
past-simple|3|V otázce a záporu s did se minulost vyjádří jen jednou. Did you go? má základní tvar go. V kladné odpovědi bez did použij went.|Did Lucy ___ the keys? Yes, she ___ them under the chair.|find / found|found / found|find / find|Po did následuje find. Samostatný minulý tvar je found.
can|3|Po can nepřidávej to ani koncovku -s. V otázce dej can před podmět. Krátká odpověď zopakuje can nebo cannot.|Leo umí plavat, ale neumí se potápět. Vyber větu.|Leo can swim but he cannot dive.|Leo cans swim but cannot dive.|Leo can to swim but cannot to dive.|Can má pro všechny osoby stejný tvar a následuje základní tvar slovesa.
adjectives|3|Při porovnávání dvou věcí použij druhý stupeň a than. Při výběru jedné z celé skupiny často použiješ the a třetí stupeň.|This path is ___ than ours, but the river path is ___ of all.|safer / the safest|safest / safer|more safer / the safest|Safe tvoří safer a safest. Nepřidávej současně more i -er.
vocabulary|3|Při čtení receptu podtrhni slovesa. Peel odstraní slupku, slice znamená krájet na plátky a stir znamená míchat. Uspořádej pokyny podle výsledku každého kroku.|Remove the skin, cut the banana into thin rounds, then mix it into the yoghurt. Vyber pořadí.|peel, slice, stir|boil, peel, serve|slice, serve, freeze|Nejprve odstraníš slupku, potom vytvoříš plátky a nakonec je vmícháš.
reading|1|Při čtení pozvánky si odděl čas, místo a potřebné vybavení. Význam nového slova zkus nejprve určit z ostatních údajů.|Meet me outside the library at four. Bring your bike. Kde se setkáte?|před knihovnou|v knihovně|před školou|Outside znamená venku před budovou.
desetinna|3|Při zaokrouhlování se podívej na první vynechanou číslici. Zaokrouhluj z původního čísla přímo na zadaný řád. Dvojí zaokrouhlení může změnit výsledek.|Zaokrouhli 3,449 přímo na desetiny.|3,4|3,5|3,45|Na místě setin je 4. Zaokrouhlení přes 3,45 by zde vedlo k chybě.
delitelnost|3|Při hledání chybějící číslice spoj pravidla. Pro dělitelnost šesti musí být číslo sudé a jeho ciferný součet dělitelný třemi.|Která číslice na místě hvězdičky dá největší číslo 42* dělitelné šesti?|6|8|9|Součet 4 + 2 + 6 je 12. Osmička dá 14 a devítka liché číslo.
nsn-nsd|1|Dělitel se do čísla vejde beze zbytku. Při hledání největšího společného dělitele porovnej seznamy dělitelů obou čísel a vyber největší shodu.|Rozděl 8 jablek a 12 hrušek do stejně velkých skupin bez zbytku. Druhy nemíchej. Kolik kusů může být nejvýše v jedné skupině?|4|8|12|Společnými děliteli jsou 1, 2 a 4. Největší je 4.
zem-sit|3|Zeměpisná šířka udává polohu vůči rovníku, délka vůči nultému poledníku. Při pohybu podél rovnoběžky se mění délka. Při překročení nultého poledníku přejdeš mezi západní a východní délkou.|Loď vypluje z 20° s. š. a 7° z. d. Pluje po rovnoběžce o 12° na východ. Kde skončí?|20° s. š. a 5° v. d.|20° s. š. a 19° z. d.|32° s. š. a 7° z. d.|Sedm stupňů ji dovede k nultému poledníku a zbývajících pět na východ. Šířka se nemění.
slovni|2|Než začneš počítat, zapiš jednotky a odhadni výsledek. Když metr látky stojí 80 Kč, dva a půl metru budou stát víc než 160 Kč a méně než 240 Kč. Po výpočtu rozhodni, jestli výsledek odpovídá odhadu i otázce.|Metr stuhy stojí 24 Kč. Kolik zaplatíš za 2,5 m bez slevy?|60 Kč|48 Kč|72 Kč|Za dva metry zaplatíš 48 Kč a za polovinu metru dalších 12 Kč.
zlomky|2|Než porovnáš části dvou různých celků, zjisti jejich velikost. Polovina malého celku může být menší než třetina velkého. Nejprve spočítej obě části ve stejných jednotkách.|Co je delší, polovina 18 cm nebo třetina 30 cm?|třetina 30 cm o 1 cm|polovina 18 cm o 1 cm|obojí je stejné|Polovina je 9 cm, třetina 10 cm. Rozdíl činí 1 cm.
logika|2|U pravidelné řady si pod čísla zapiš rozdíly sousedních členů. Pokud se střídají dva kroky, vyznač je dvěma barvami. Ověř pravidlo na všech zadaných přechodech. Samotných několik čísel může vyhovovat různým pravidlům, proto vždy zkontroluj také slovní podmínku zadání.|Střídej přičtení 4 a odečtení 1. Které dva členy následují po 2, 6, 5, 9, 8?|12 a 11|7 a 11|12 a 16|Poslední krok byl odečtení jedničky. Nyní přičti 4 a odečti 1."""


EXTRA = """zem-teren|3|Na mapě 1 : 25 000 měří trasa 8 cm. První kilometr jdeme rychlostí 4 km za hodinu a druhý rychlostí 2 km za hodinu. Jak dlouho půjdeme bez zastávek?|45 minut|30 minut|60 minut|Osm centimetrů odpovídá dvěma kilometrům. První trvá 15 minut, druhý 30 minut.
present-simple|3|Neither of these sentences is a question. Vyber správnou dvojici pro „My sister ___ tennis, but her friends ___ it.“|plays / don't play|play / doesn't play|plays / doesn't plays|Sister je jednotné číslo. Friends vyžaduje don't a základní tvar play.
present-simple|3|Oprav otázku „Where does your cousins live?“ a zachovej množné číslo.|Where do your cousins live?|Where does your cousin live?|Where do your cousins lives?|Po do následuje množné číslo cousins a základní tvar live.
pronouns-frequency|3|Our neighbours help my brother and me every Saturday. Nahraď podmět i předmět zájmeny.|They help us every Saturday.|We help them every Saturday.|They help we every Saturday.|Sousedé jsou podmět they. Mně a bratrovi odpovídá předmětové us.
pronouns-frequency|3|Vyjádři „Ona téměř nikdy nechodí pozdě“ běžným slovosledem.|She is hardly ever late.|She hardly is never late.|She doesn't hardly ever late.|Hardly ever znamená téměř nikdy a stojí za is.
dates|3|Dnes je 30 April. Jak anglicky přečteš pozítří v britském pořadí?|the second of May|the first of May|the second of April|Duben končí třicátého. Zítra je prvního a pozítří druhého května.
dates|3|Jak přečteš datum o týden později než 24 July?|the thirty-first of July|the thirtieth of July|the first of August|Červenec má 31 dní. Součet 24 a 7 je 31, tedy thirty-first.
present-continuous|3|Doplň „I ___ a note while Ella ___ the table.“ Oba děje právě probíhají.|am writing / is setting|am writting / is seting|is writing / are setting|Write ztrácí e, set zdvojuje t. K I patří am a k Ella patří is.
present-continuous|3|Are the children lying on the grass? Vyber krátkou zápornou odpověď a opravu děje.|No, they aren't. They're sitting.|No, they don't. They sitting.|No, it isn't. It's sitting.|Children je množné číslo. Krátká odpověď použije are a sitting má dvě t.
present-contrast|1|Every Monday I ___ to school by bus. Jde o běžný zvyk.|go|goes|am go|S I v přítomném prostém čase použij go.
present-contrast|1|We are having lunch right now. Kdy obědváme?|právě teď|každý večer|včera|Right now označuje právě probíhající děj.
past-simple|3|I ___ my phone at home, so I ___ you yesterday.|left / didn't call|leaved / didn't called|leave / don't call|Leave má minulý tvar left. Po didn't stojí call.
past-simple|3|___ you at the cinema last night, or ___ you stay at home?|Were / did|Did / were|Was / did|U být tvoříme otázku záměnou were a you. U stay potřebujeme did.
can|3|I can read German, but I can't speak it. Který závěr věta podporuje?|The speaker can understand written German.|The speaker can speak German fluently.|The speaker cannot read German.|Read se týká psané řeči. Can't speak vylučuje plynulé mluvení.
can|3|Utvoř otázku na schopnost sestry řídit auto a krátkou kladnou odpověď.|Can your sister drive? Yes, she can.|Does your sister can drive? Yes, she does.|Can your sister drives? Yes, she cans.|Can přesuneme před podmět a neměníme tvar drive ani can.
adjectives|3|The red bag is ___ than mine, but the black one is ___ of all. Doplň tvary heavy.|heavier / the heaviest|more heavy / the heavier|heaviest / heavier|Koncové y po souhlásce se mění na i. Than signalizuje druhý stupeň.
adjectives|3|Nina scored 8, Tom 6 and Lea 10 out of 10. Doplň tvary well do „Nina did ___ than Tom. Lea did ___ of all.“|better / the best|best / the better|gooder / the goodest|Nepravidelné stupňování je good, better, best. U výkonu se obdobně stupňuje well.
vocabulary|3|The chemist's is between the bakery and the bank. The bank is on the right. Které je pořadí zleva?|bakery, chemist's, bank|bank, chemist's, bakery|chemist's, bakery, bank|Lékárna je uprostřed a banka vpravo, takže pekárna je vlevo.
vocabulary|3|My mother's brother has a daughter. Who are they to me?|my uncle and my cousin|my nephew and my aunt|my brother and my niece|Bratr matky je strýc a jeho dcera je sestřenice.
reading|1|The museum closes at six. When does it close?|at six|at five|at seven|Six znamená šest a closes znamená zavírá.
reading|1|Please bring a pencil. Co máš přinést?|tužku|pravítko|lepidlo|Pencil je tužka, ruler pravítko a glue lepidlo.
desetinna|3|Které nejmenší číslo se třemi desetinnými místy se na setiny zaokrouhlí na 4,20?|4,195|4,194|4,205|Od 4,195 se zaokrouhluje nahoru na 4,20. Číslo 4,194 ještě dává 4,19.
desetinna|3|Jaké číslo leží přesně uprostřed mezi 0,98 a 1,006?|0,993|0,998|1,013|Rozdíl je 0,026. Přičti k 0,980 polovinu rozdílu, tedy 0,013.
delitelnost|3|Které číslo 5*4 je současně dělitelné devíti a čtyřmi?|504|594|554|Součet číslic 504 je 9 a 04 je dělitelné čtyřmi. Číslo 94 dělitelné čtyřmi není.
delitelnost|3|Najdi nejmenší kladný násobek 15, který je současně sudý a větší než 70.|90|75|80|Sudé násobky 15 jsou násobky 30. Po 60 následuje 90.
nsn-nsd|1|Který je nejmenší kladný společný násobek čísel 3 a 4?|12|7|6|Násobky čtyř jsou 4, 8, 12. Teprve 12 je také násobek tří.
nsn-nsd|1|Která dvojice čísel má společného dělitele 5?|10 a 15|5 a 12|14 a 25|Obě čísla musejí končit nulou nebo pětkou.
jednotky-data|3|Z nádoby s 2,4 l vody odlijeme třikrát 350 ml. Kolik vody zbude v litrech?|1,35 l|1,05 l|2,05 l|Ze 2 400 ml odečti 1 050 ml. Zbývá 1 350 ml.
jednotky-data|3|Podlaha má 2 m². Kolik celých dlaždic 20 cm × 20 cm ji pokryje bez mezer a řezání, pokud rozměry pasují?|50|5|100|Dva metry čtvereční jsou 20 000 cm². Jedna dlaždice má 400 cm².
zem-sit|3|Z 12° jižní šířky a 35° východní délky jdeš 20° po poledníku na sever. Kde jsi?|8° s. š., 35° v. d.|32° j. š., 35° v. d.|8° j. š., 15° v. d.|Po 12° překročíš rovník. Zbývá 8° k severu a délka se nemění.
zem-sit|3|O kolik stupňů se nejkratší cestou po rovníku liší polohy 170° v. d. a 175° z. d.?|15°|345°|5°|Ke 180. poledníku zbývá z jedné strany 10° a z druhé 5°."""


def encode(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2).encode()


def upgrade(source, output):
    with zipfile.ZipFile(source) as z:
        manifest = json.loads(z.read("manifest.json"))
        entries = manifest["entries"]
        check(manifest["mode"] == "content" and manifest["schema"] == 2, "content only")
        check(len(z.namelist()) == len(entries) + 1 and len(entries) < 1000, "archive")
        check(sum(f.file_size for f in z.infolist()) < 128 << 20, "size")
        files = {}
        for key, info in entries.items():
            check(key.startswith(("books/", "ucivo/")) and ".." not in key, "entry")
            raw = z.read(key)
            check(len(raw) == info["bytes"] and hashlib.sha256(raw).hexdigest() == info["sha256"], key)
            files[key] = raw
    check({key for key in files if key.startswith("ucivo/")} ==
          {f"ucivo/{s}.json" for s in "ces mat ang dej fyz pri zem inf".split()}, "subjects")
    ces = "ucivo/ces.json"
    czech = build(json.loads(files[ces]))
    reader = next(c for c in czech["chapters"] if c["id"] == "citba")
    reader["keywords"].append("Dukáty ve vejcích")
    reader["lesson"].append("Jaromír Jech, Dukáty ve vejcích (Čítanka Fraus, začátek na s. 13). Před četbou odhadni podle názvu, co se stane. Po přečtení seřaď tři události a u každé uveď, kdo ji způsobil. Najdi slovo, kterému jsi nerozuměl, zkus význam odhadnout z věty a ověř jej ve slovníku. Nakonec porovnej odhad děje s textem.")
    czech["version"] = 4
    files[ces] = encode(czech)
    additions = {r.split("|")[0]: r.split("|")[1:] for r in DATA.splitlines()}
    topics = {}
    for block in Path(__file__).with_name("topics20.txt").read_text(encoding="utf-8").split("## ")[1:]:
        head, *rows = block.strip().splitlines()
        subject, cid, title, words = head.split("|")
        check(subject not in topics, subject)
        topics[subject] = dict(id=cid, title=title, keywords=words.split(","),
                               lesson=rows[:2], questions=[])
        check(len(rows[2:]) == 10, cid)
        topics[subject]["tasks"] = [r.split("|") for r in rows[2:]]
    for subject in ("mat", "ang", "zem", "inf", "dej"):
        key = f"ucivo/{subject}.json"
        p = json.loads(files[key])
        check((p["grade"], p["subject"], p["version"]) == (6, subject, 1), key)
        if subject in topics:
            p["chapters"].append(topics.pop(subject))
        for c in p["chapters"]:
            cid = c["id"]
            if cid == "adjectives":
                c["keywords"].extend(["wild animals", "what look like"])
                c["lesson"].append("Project Explore 1, s. 14–15 a 36–39. What does it look like? se ptá na vzhled. What is it like? míří na vlastnosti. Popiš dvě zvířata a porovnej je. A fox has a long tail. A wolf is bigger than a fox. U big zdvoj poslední souhlásku před -er.")
            if cid == "zem-planety":
                c["keywords"].append("Slunce")
                c["lesson"].append("Zeměpis 6, 1. díl, s. 11–16. Slunce je hvězda a zdroj světla pro planety. Na náčrtu vyznač Slunce, Zemi a Měsíc. Šipkami odliš oběh Země kolem Slunce od oběhu Měsíce kolem Země. Která tělesa vidíme díky odraženému slunečnímu světlu? Zemi i Měsíc.")
            if cid == "vocabulary":
                c["keywords"].extend(["vocabulary chapter 1", "revision of unit 1",
                                      "revision of chapter 1", "revision of unit 2"])
                c["lesson"].append("Project Explore 1, opakování na s. 18 a 30. Nejprve řekni, co umí člen rodiny a co rád dělá. My brother can skate. He likes playing tennis. Potom popiš dvě místa. There is a park near my home. There are two shops opposite the park. Při kontrole si všimni, že there is uvádí jednu věc, there are více věcí.")
            rows = c.pop("tasks", [])
            if cid in additions:
                level, lesson, *task = additions.pop(cid)
                c["lesson"].append(lesson)
                rows.append([level, *task])
            rows.extend(r.split("|")[1:] for r in EXTRA.splitlines() if r.startswith(cid + "|"))
            for index, row in enumerate(rows):
                level, prompt, answer, b, d, why = row
                options = [answer, b, d]
                ix = sum(prompt.encode()) % 3
                options[0], options[ix] = options[ix], options[0]
                c["questions"].append(dict(id=f"p20-{cid}-{index}", question=prompt, options=options,
                    correct=ix, difficulty=int(level), explanation=why, keywords=c["keywords"][:3]))
            for level in (1, 2, 3):
                check(sum(q["difficulty"] == level for q in c["questions"]) >= (3 if subject in ("mat", "ang", "zem") else 1), cid)
        p["version"] = 2
        files[key] = encode(p)
    check(not topics and not additions, "unknown chapter")
    for key, raw in files.items():
        entries[key] = dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as out:
        for key, raw in files.items():
            out.writestr(key, raw)
        out.writestr("manifest.json", encode(manifest))


if __name__ == "__main__":
    upgrade(Path(sys.argv[1]), Path(sys.argv[2]))
