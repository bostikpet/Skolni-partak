# Předání Školního parťáka

## Rozpracovaná 0.9.3 • 30. 12. 2026

- Větev `integration-093`, základ `3a03d82b6c020bbcde4f8a82908047516e30e4d0` (0.9.2, [emulátor PASS](https://github.com/bostikpet/Skolni-partak/actions/runs/52815687761), soukromá instalační varianta na telefonu uživatele vypadá dobře). Registr [#11](https://github.com/bostikpet/Skolni-partak/issues/11). Ferda jediný zapisující pracovník.
- Schválený rozsah: metadata učiva v nastavení, dvě hlavní akce předmětu, barevné výsledky předmětů/kapitol a dostupné podrobnosti/historie. Zachovány algoritmus, učivo, všechna data, produkční podpis a FERS. Zadané učení odloženo, není součástí 0.9.3. Testy: kompilace, regresní a úplný emulátor s umělým učivem; po úspěchu soukromá varianta se stávajícím testovacím klíčem. Neslučovat ani veřejně nevydávat; ověřit na telefonu před zmrazením UI.

## Rozpracovaná 0.9.2 • 30. 12. 2026

- Ověřený základ `43e7292059b9a856028b7e21aa90f0d275bba167` (soukromý test 0.9.1 s učivem, uživatel potvrdil instalaci a načtení). Registr schválených připomínek: [#11](https://github.com/bostikpet/Skolni-partak/issues/11). Samostatná větev `integration-092`, zapisuje Ferda.
- První zdrojová kontrola 52814053061 zastavila očekávanou změnu kontrolního otisku souboru Weekly.java. Druhá etapa doplnila přehled písemek a navigaci ze školního plánu; odpovídající otisk úmyslně změněného souboru byl po kontrole aktualizován v regresním skriptu (nikoli pravidla FERS). Zdrojová kompilace a regrese prošly [52814649727](https://github.com/bostikpet/Skolni-partak/actions/runs/52814649727), commit `6eeb6349e662a091df67ca90a49eaa3f31005c30`. Následuje emulátor s umělým učivem a šifrované předání pouze úspěšně testovaných bajtů do soukromého prostředí. Skutečné učivo a stávající lokální testovací podpis 0.9.1 zůstávají mimo GitHub; 0.9.2 se podepíše stejným testovacím klíčem. Produkční podpis se neřeší v této etapě.
- Do sloučení nic neoznačovat za ověřené na telefonu. Beze změn FERS, podpisu, učiva a produkční distribuce. Verze APK na telefonu dosud 0.9.1, připravovaný zdroj 0.9.2.

## Aktuální stav pro pokračování

Dne 20. 12. 2026 byla z pracovní dokumentace na commitu `f7a254b0fc4b14c03dcae3a2a2b9efa5c91d323e` převzata dokumentace a schválená pravidla do main. Jde o sjednocení dokumentace a její ochrany, nikoli sloučení zdrojů aplikace nebo potvrzení všech historických výsledků. `main` má novou ochranu publikace ZIP z commitu `d528325`; nejnovější zdroj APK je zatím ve vývojových větvích. Před prací vždy ověř aktuální stav větví a vydání. Odkazy na zdroje, které v main nejsou, hledej ve zdrojovém commitu nebo příslušné vývojové větvi; nepoužívej staré workflow bez kontroly účelu.


- Aktuální [APK 0.8.9.4](https://github.com/bostikpet/Skolni-partak/releases/tag/test-v0894-50552300829) • Codex, dev/reset-0894 z 89f8a3a, sestavení f820bf5. SHA-256 vydaného i testovaného APK `7093927bfea456f1f7ac1c97ab38ca6d98005964c93d6b13f645e351868cd2cc`. Původní podpis. Žádné sloučení do main. Uživatel potvrdil import zeměpisu na fyzickém telefonu s 0.8.9.3.
- Nastavení → Správa učebnic → Resetovat předmět. Pouze 6. ročník. student/Reset.inc používá existující zámek, bezpečnostní kopii, obnovu po přerušení a kontrolu odkazů knihovny. Příznak reset.6.<id> brání návratu vestavěných ukázek. APK a dřívější samostatné zálohy jsou nedotčené. Čistý import začíná JSON učiva, potom ZIP učebnice.
- [Android 14](https://github.com/bostikpet/Skolni-partak/actions/runs/50552300829) • prošla migrace, opakovaný import, zrušení a potvrzení resetu přírodopisu, společné médium, zachování ostatních dat včetně testovacího klíče profilu a týdenního plánu, návrat z verze 10 na 9 čistým importem s 0/24. Místní test nad izolovaným úložištěm a kopiemi objektů v9/v10 a zeměpisu v2 ověřil odstranění nepoužívaných objektů a odmítnutí jiného ročníku. Fyzický telefon s 0.8.9.4 a výpadek napájení při resetu neověřeny.

- Aplikace — [0.8.9.3](https://github.com/bostikpet/Skolni-partak/releases/tag/test-v0893-50550335244), dev/book-0893 z 1cf0ec0, sestavení 05f7cea. Codex ověřil DEX stažených APK. Oprava 6341faf přešla v 80b2f5e do ci/modular.py. V 0.8.9.2 byla podmíněná kódem pri, v 0.8.9.3 je společná. Podepsaný kandidát a vydání mají shodný SHA-256 947e6f8aea29b1e3d3aef7905dcd3093200055d032a8447698378c830fa7cf27.
- [Povinná migrace před vydáním](https://github.com/bostikpet/Skolni-partak/actions/runs/50550335244) prošla na Androidu 14 s modelovými kapitolami obou předmětů bez původních uvod, cil, sekce-01 a historického aliasu. Návrat přes zachovaný alias, statistiky, zálohy i opakovaný import prošly. Pomůcky z kit-1 jsou v ci/android_picker.py. Místní Java test zahrnuje osm předmětů, odmítnutí nesouhlasící identity nebo prázdných bloků a obnovu na začátek. Před dalším vydáním použít stejný postup podle AGENTS.md. Do main nesloučeno.
- Plné místní ZIPy — `python3 ci/check_upgrades.py ADRESAR_BALICKU android-json.jar` ověřuje otisky vstupů a používá přísné kontroly Java včetně obnovy polohy s modelovou geometrií. Přírodopis v9 → v10 a zeměpis v1 → v2 prošly, 29 kapitol, 5 377 kotev a aliasů, 146 přesunů, opakovaný import, změna ID, odstranění a neznámá poloha. Plná vydání nebyla do veřejného CI nahrána. Přesná odlišná v1 z telefonu není k dispozici. Test nezahrnuje data konkrétního žáka.

- Zeměpis — [v2](../content/zem6/README.md), větev content/zem-v2. Java bookMerge ověřeno na v1, simulované starší variantě, čistém i opakovaném importu včetně odmítnutí konfliktu. Přesná data telefonu nejsou k dispozici. Ověřeno 10 kapitol, 504 vazeb, 22 WebP a 7 rozsahů stran. Zbývá provozní zkouška v telefonu.
- Obsah — větev `content/pri-v10`, základ 3d83dd2. [Výklad a kontroly](../content/pri6/README.md) pro `Prirodopis-6-v10.zip`. Rozšířeno 17 z 19 kapitol, zachováno 63 WebP a 600 vazeb na otázky. APK beze změny.
- Otevřeno — na fyzickém telefonu ověřit aktualizaci na 0.8.9.4 bez odinstalace, import v10, návrat na záložku a zachování pokroku. Při chybě zaznamenat přesné hlášení a ID kapitoly bez osobních údajů.
- Další práce — porovnej stav s GitHubem a vyber výchozí commit podle rozsahu úkolu. Tyto změny nejsou sloučené do main. Po každé etapě nahraď pouze dotčené body. Uveď větev a SHA, výsledek, zbývající riziko a nejbližší krok.

## Úsporný postup při běžné práci

1. Odděl kód aplikace od učebnic, otázek a médií. Projdi příslušné skripty v `tools/`, `ci/` a `media/`. Pro audit učiva využij `tools/audit-content.py`, pro úplné knihy z Commons `media/check_book_media.py`. Při změně obsahu ověř vazby na čtečku bez zbytečného sestavení APK.
2. U výsledku eviduj SHA-256 vstupu a výstupu, verzi obsahu, nástroje, pravidel a relevantních závislostí. Využij existující manifesty. Ověřený výsledek převezmi jen při shodě těchto údajů a dostupnosti výstupu. Změna popisku například vyžaduje kontrolu souladu s fotografií a nový otisk kapitoly, ale stejný WebP lze znovu použít. Při změně sdíleného média ověř všechny jeho odkazy.
3. Uchovávej původní zdroje, licenční údaje, fotografie, výsledky a užitečné mezivýsledky pod jejich otisky. Sdílej pouze povolené podklady. Soukromá data patří do chráněného úložiště. Do GitHubu zapisuj bezpečné souhrny a odkazy.
4. V jednom běhu sesbírej všechny nezávislé chyby. Závislou kontrolu bez platných vstupů označ jako přeskočenou a zablokuj vydání, pokud byla povinná. Pro nové kontroly používej stručný JSON, například `{"check":"media","status":"fail","errors":["pri/bunka:cover"]}`. Podrobné logy vyhodnocuj při selhání. Povinné [kontroly vydání](TESTING.md) zůstávají v platnosti.
5. Po etapě zhodnoť opakované kroky a příčiny chyb. Pokud úspora při dalších použitích pokryje tvorbu a údržbu, rozšiř existující skript nebo přidej cílený test. Jinak stačí stručný postup. Jednoduché úlohy svěř dostupnému úspornějšímu modelu, pokud zachová kvalitu. Pravidla zaváděj postupně podle [AGENTS.md](../AGENTS.md).

## Historický postup pro 0.8.8.2

Následující příkazy a odkazy patří k původnímu předání. Použij je pouze při práci s tímto snímkem.

### První otevření v OpenCode nebo jiném editoru

V novém adresáři s Gitem a případně GitHub CLI spusť

```bash
git clone https://github.com/bostikpet/Skolni-partak.git
cd Skolni-partak
git fetch origin --tags
git switch --detach origin/docs/handover-0882
git status --short --branch
git branch -avv
git worktree list
git stash list
git log -8 --oneline origin/main
git diff --stat origin/main...HEAD
git rev-parse 'test-v0882-50092165709-1^{commit}'
gh release list --limit 5
gh pr list --state open
```

Otevři tento adresář. Pokud už dokumentace byla začleněna, čti ji z aktuální hlavní větve. Bez gh lze veřejné údaje číst v záložkách Releases, Branches, Pull requests a Actions. V existující kopii před přepínáním prohlédni vlastní změny. Pro nový úkol po ověření základu použij například `git worktree add -b audit/content-06 ../partak-audit origin/main`. Ponech dokumentaci otevřenou v prvním adresáři. Nevnášej tím do vývoje automaticky větev dokumentace.

## Co přečíst a v jakém pořadí

- [Pravidla práce](../AGENTS.md) a [produkt](PROJECT.md) určují rozsah.
- [Stav a kompletní inventář](DEVELOPMENT_STATUS.md) rozlišují vydání, větve a soubory.
- [Architektura](ARCHITECTURE.md) vysvětluje, kde hledat zdroj, stav a navigaci.
- [Obsah](CONTENT_STANDARD.md) popisuje smlouvu mezi daty a aplikací.
- [Rozhodnutí](DECISIONS.md), [testování](TESTING.md) a [plán](ROADMAP.md) určují další kroky.

## Zadání pro první pracovní relaci

> Přečti AGENTS.md a docs. Porovnej HEAD s předáním. Proveď pouze audit fází 0–2 z ROADMAP. Ověř kompatibilitu současného exportu, vazby ID, skutečný rozsah kapitol a prioritní nedostatky. Není-li dostupný aktuální export, dokonči audit kódu a požádej o export pouze učiva. Neprováděj import na osobním telefonu, změny aplikace, vydání ani zakládání dalšího repozitáře. Vrať tabulku zjištění, důkazy, rizika, odhady a nejmenší další krok.

## Kontrola předání

Porovnej `git diff --name-status 6a483e2...origin/docs/handover-0882` a `git diff --check 6a483e2...origin/docs/handover-0882`. Očekávají se pouze markdownové dokumenty. Ověř tag a veřejný otisk z TESTING. Při předání další směně zaznamenej SHA práce, stav vzdálené větve, nevydané soubory, testované zařízení a přesné zbývající kroky. Nepotřebuješ původní chat ani přístup k osobnímu účtu vývojáře.

Podkladem byla dostupná vývojová konverzace se snímky telefonu a výsledky auditů, strom projektu, historie Git, GitHub Actions a Releases. Další soukromé chaty, neuložené editory mimo pracovní kopii, jiné počítače a aktuální obsah telefonu nebyly dostupné. Dokumentace nemá nahrazovat originální soukromá data. Soubory z minulých chatů se do nového prostředí nepřenášejí automaticky.

## Pilot FERS po opravě z PR #5

[FERS-PILOT](../fers/tasks/FERS-PILOT.json) vyžaduje nezávislý audit Ferdou a samostatný souhlas vlastníka. Po schváleném squash merge ověř shodu stromu a výsledek `fers-release`. Pilot nic nevydává.


## Sjednocený pracovní snímek 0.9.0 → 0.9.1 (30. 12. 2026)

Výchozí strom PR #8 `d56f05df40198d7761a575a29ba977c44b3223e3` (zahrnuje PR #7); aplikační soubory převzaty z přesného zdroje PR #9 `541c30d772d53cae0414797bf11852d7bae8a638`. Zachovány AGENTS.md, ROADMAP, manifest pravidel, registr APK a knih, distribuční ochrany a všechna historická workflow v archivu. Z PR #10 `3f71faf7a4927966f4c4dacc466d2b25bff8bfa0` převzat pouze neaktivní model do proposals/lite; shadow workflow ani jeho schvalovací úkol se nepřenášejí. Testovací workflow z PR 9 uložena do archivu, nikoli do aktivních cest. Verze zatím 0.9.0.

Původní běh 52769095998 ověřil APP-001 až APP-006 a shodu testovaných/předávaných bajtů s dočasným certifikátem. Tento nový kombinovaný strom nebyl kompilován ani testován a není schválenou náhradou FERS. Kontrolní soubory PR 8 nejsou na main schválené; žádné výjimky ani změny nastavení. Soukromý obsahový balíček pro 6. ročník je oddělený mimo Git, ověřený strukturálně; zbývá bezpečné přibalení, čistá instalace a aktualizace s původním podpisem. Obsahovou revizi odložit do dokončení technické etapy. Nevydávat, neslučovat ani nepovažovat za hotové. Zachovat původní PR #7–10 do ověření a samostatného rozhodnutí vlastníka.

## APP-007 – 1. 1. 2027

Pracovní větev `video-097` z `design-096` @ `bed1f50cccbfee16a600d70fa30aaf8565e75009`. Rozsah a akceptace v issue #22. Import, katalog, přehrávač a napojení úplné zálohy jsou kandidátní kód, čeká na skutečnou kompilaci a emulátor. Nezměněn podpis, main ani vydávací pravidla; žádné skutečné MP4 v Git. Stav testů evidovat v issue #22.

2. 1. 2027: Na žádost Petra jsou náhledy získány z lokálního MP4, dekódovány mimo UI, bez dalšího souboru v balíčku. Na začátku posuvné části učiva, jedno video přes šířku, více jako vodorovný pás, prázdný panel neexistuje. Klepnutí na kartu zahájí přehrávání. Beze změny formátu ZIP, úložiště, podpisu a redesignu. Emulátorový test rozšířen; výsledek ověřit na posledním commitu.
