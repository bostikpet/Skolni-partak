# Předání Školního parťáka

## 0.9.0 • PR #9 • příprava bez vydání

Základ e9aa6c8fc1d0b8494dbca3f3d1793c58554e0cb0. Název verze 0.9.0, kód 108000 + číslo běhu. Týdenní plán má viditelný stav podle pražského pondělí. Začátek školního roku se počítá od září, původní klíče ročníku 2026/27 zůstávají platné. Dřívější informace o jediném školním roce níže popisuje stav před touto změnou.

- Prošel tools/check-source.sh včetně zmrazeného základu, kompilace, testů plánů, obsahu, statistik, stránek a syntetické zálohy. YAML, Bash a Python zkontrolovány staticky. Kontrola certifikátu a verze vyzkoušena na náhradách aapt a apksigner. Není to doklad podpisu APK.
- Ruční návrh .github/workflows/internal-090.yml volá stávající fers-release z main. Má pouze čtení, žádné nahrávání artefaktu ani vydání. Kandidát zůstane pouze v dočasném runneru. Ověřit čistou instalaci, aktualizaci přes 0.8.9.4 a APP-001 až APP-006 má ci/book_upgrade.py na prázdném emulátoru Android 14. Tato část dosud neproběhla.
- Bez samostatného rozhodnutí vlastníka neaktivovat. workflow_dispatch vyžaduje soubor ve výchozí větvi. Dnešní FERS vyžaduje schválenou sloučenou změnu na podporované větvi s odpovídajícím stromem. Otevřený PR #9 a jeho větev app-10-integration nesplňují tuto podmínku. Nevynechávat kontrolu. Verze FERS z PR #7 a #8 nejsou nasazeny.
- Ke schválení po auditu je chráněné prostředí apk-internal pouze pro dev/reset-0894, s ručním potvrzením vlastníka, INTERNAL_APK_SHA přesného schváleného commitu a původním klíčem ANDROID_SIGNING dostupným pouze v chráněném kroku. Ověřit oprávnění starých workflow před změnou dostupnosti klíče. Klíč nepřenášet v chatu. Zvlášť rozhodnout o soukromém předání na telefon, například do privátního repozitáře vlastníka s omezeným přístupem. Veřejné Actions artefakty nejsou soukromé. Žádné takové předání, ochrany ani nastavení nebyly aktivovány.

## Rozpracováno pro 1.0 • app-10-integration

Základ větve dev/reset-0894 je 22b96cff. Od zdrojů vydaného APK f820bf5d se liší pouze předáním. Výchozí SHA-256 APK 0.8.9.4 podle GitHubu je 7093927bfea456f1f7ac1c97ab38ca6d98005964c93d6b13f645e351868cd2cc. Požadavky APP-001 až APP-006 podle main 27dc17aa zůstávají otevřené. Změny jsou v generátoru ci/modular.py a ci/school.py, app, plans a weekly. Žádná změna obsahu ani podepisování.

- APP-005 vybírá nejnovější opravu aktivního týdne nebo nejbližší budoucí plán. Odlišné revize zůstanou v archivu. Automatický webový zdroj platí pro nečínskou šestou třídu 2026/27. U jiných ročníků je dostupný import PDF. Nepoužívat cizí rozvrh.
- APP-004 staré soubory a předvolby patří beze změny do necin.6. Další programy a ročníky mají samostatné soubory a statistiky. V úplném importu učiva se použije stávající ZIP skolni-partak-backup, schema 2, mode content nebo content-plans. Manifest navíc obsahuje catalog se schema 1, program, grade, version a subjects. Předmět obsahuje id, title, hours a volitelné aliases. Po jednom ucivo/<id>.json pro každý předmět, katalog knih a objekty podle stávajícího formátu. Volitelné edition a pages v učivu určují jednu edici a seřazené nepřekrývající se úseky start, end, chapter. Příklad sestavuje ci/book_upgrade.py na izolovaném emulátoru.
- APP-001 a APP-006 jsou oddělené v Nastavení. Ve Správě obsahu se rozpozná JSON, ZIP učebnice či přenos učiva. Soukromá záloha více ročníků používá obálku schema 3 s otisky jednotlivých ZIP. Před obnovou se kontrolují všechny části. Původní bezpečnostní kopie a návrat při selhání zůstávají. Starší APK obálku 3 nečte.
- APP-003 jméno je volitelné a lokální, v soukromé záloze je součástí nastavení necin.6. APP-002 pouze při navigaci šipkou ignoruje uloženou polohu.
- Lokálně prošel tools/check-source.sh s referenčním ZIP, SDK 35 a android-json. Po zpřísnění kontroly úplnosti znovu prošla kompilace generované aktivity a SchoolTestData. Ověřeno na JVM, včetně negativních případů poškození a izolace umělých dat. Neprokazuje zápis na zařízení. Ferda má zkontrolovat zejména obnovení při přerušení zápisu, rozdělení ročníků, změnu profilu, obě šipky a návrat z procvičování.
- Nespouštět book-upgrades.yml této větve pro interní test. Obsahuje přímo navázané vydání. Chybí schválené interní sestavení bez vydání a test s podepsaným kandidátem na čistém emulátoru. Při něm použít ci/book_upgrade.py a testovací data, ne produkční zálohu. PR #7 a #8 zůstávají oddělené. Ochrana distribuce je podmínka finálního vydání. Návrat před integrací znamená zůstat na původní větvi a APK 0.8.9.4.

## Předchozí stav 0.8.9.4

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

## Integrace 0.9.0 • čeká na vlastníka a audit

PR 9 nad dev/reset-0894, lokální zkouška s archivem PR 8 (d56f05d). Prošlo všech sedm sad check-source.sh včetně oddělení ročníků, obnovy snímku a týdenního plánu. Oba zdrojové stromy poskytly identickou čtečku pro check_upgrades.py. Test načtení zdrojů nedokládá instalaci, migraci APK ani podpis.

### PR 7 • pouze vlastník mimo relaci agenta

1. Na Androidu v Chromu použij zobrazení pro počítač. Ověř [výstup preflight](https://github.com/bostikpet/Skolni-partak/actions/runs/52596507362/job/162751133647) a původ auditu Ferdy pro přesný strom e98cd371275e0af118272e631612970d2f01e0a8. Do [PR 7](https://github.com/bostikpet/Skolni-partak/pull/7) vlož nezměněný JSON auditu včetně maintenance jako samostatný komentář bez Markdownu. Z odkazu na komentář zkopíruj číslo za issuecomment-.
2. V [Codespaces](https://github.com/codespaces/new/bostikpet/Skolni-partak) na main otevři terminál. Po kontrole příkazů vlož celý blok a na výzvu zadej číslo komentáře. Použij přístup pouze pro čtení. Při chybě zastav. Spouští se jen kontrola z ověřeného základu.

```bash
(
set -eu
base=27dc17aa9f7103463bd35ec67c7f83794b751ed0
head=9f47a884d9ca361c1db222c8f6779c19b288b505
read -rp 'Číslo komentáře Ferdy? ' id
[[ "$id" =~ ^[0-9]+$ ]]
d=$(mktemp -d)
git -C "$d" init -q
cd "$d"
git fetch -q https://github.com/bostikpet/Skolni-partak.git refs/heads/main:refs/heads/base refs/pull/7/head:refs/heads/candidate
test "$(git rev-parse base)" = "$base"
test "$(git rev-parse candidate)" = "$head"
git checkout -q --detach "$head"
git show "$base:fers/check.py" > "$d/owner-check.py"
GH_TOKEN="$(gh auth token)" python3 -I "$d/owner-check.py" proposal "$base" 7 "$id"
)
```

3. Pouze při vlastním souhlasu ulož poslední řádek do [FERS_APPROVAL](https://github.com/bostikpet/Skolni-partak/settings/variables/actions) a [zopakuj kontrolu](https://github.com/bostikpet/Skolni-partak/actions/runs/52596507362). Sloučení vyžaduje zvláštní souhlas.

### Pořadí dalších kroků • žádná změna ochrany dosud nepovolena

- Po úspěchu PR 7 a ověření po squash aktualizovat základ PR 8. Oddělit údržbu jádra od změn distribučních souborů. Stávající rozsah maintenance nepokrývá obě části současně. Předložit zvlášť změny chráněných pravidel a otisků. Pokud je základ zakazuje, zastavit bez vypnutí kontrol.
- Na chráněný základ přenést pouze změny APP z PR 9. Nevracet historické workflow. Interní workflow není na seznamu PR 8 a volání neobsahuje purpose a digest. Před předáním ověřit skutečný otisk hotového souboru schválenou vydávací kontrolou. Nepoužívat zástupný otisk.
- Návrh pro vlastníka po vyřešení návaznosti workflow. Prostředí apk-internal pouze pro chráněnou dev/reset-0894, povinný schvalovatel bostikpet, schválení vlastního ručního spuštění povoleno, bez administrátorského obcházení. INTERNAL_APK_SHA musí odpovídat schválenému commitu. Původní ANDROID_SIGNING zpřístupnit jen schválené úloze. Ověřit certifikát a identitu před instalací.
- Ověřit APP-001 až APP-006 na emulátoru čistě i po aktualizaci 0.8.9.4. Jen po schválení předání uložit stejné bajty do samostatného soukromého repozitáře vlastníka s omezeným přístupem. Před zápisem ověřit soukromí cíle a po stažení porovnat SHA-256 s testovaným APK. Žádné artefakty ve veřejném projektu.
