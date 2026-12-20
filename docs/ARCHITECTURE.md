# Architektura 0.8.8.2

## Zdroj a sestavení

Toto není běžný projekt Android Studio s Gradlem. Řídicí zdroj je [skolni-parallel.yml](../.github/workflows/skolni-parallel.yml). Část zdrojů Java, manifest, shell a testy jsou vložené v historických YAML jako text. Nestačí stáhnout ZIP aktuální větve. Jsou potřeba i tři historické stromy. Úplný [soupis souborů](DEVELOPMENT_STATUS.md) je pro stav před předáním.

1. Pracovní kořen je 0.5.0 na `66726f62e954dd52079caf07b329b8fcd97eec8d`. Další checkouty jsou `.v081-source` na `fe89b1226ed57a0d7040df05cdbdb0410cf2336a`, `.v0861-source` na `24dd9be5cbe1cdf7b053665a9325ad3ea6dc7f08` a `.navigation-source` na zkoumaném github.sha.
2. [student/extract.py](../student/extract.py) ověřuje Git blob workflow 0.8.7.1 a extrahuje vybrané kroky do base.sh, old-download.sh, old-tests.sh. Pořadí kroků a odsazení jsou součástí tohoto mechanismu. Historické soubory včetně zdánlivých duplikátů nemaž ani nepřeformátovávej.
3. base.sh sestaví základ včetně navigace. Následují patch.py v pořadí student, reader, media, plans, weekly. Pro source=build pak ci/polish.py, pdf.py, legacy.py, links.py. Poslední soubor obsahuje i úpravy nastavení 0.8.8.1 a 0.8.8.2 a verze. Textové náhrady kontroluj v konečném výstupu, samotný úspěch Pythonu nestačí.
4. Výstup build-v086.sh vytváří AndroidManifest.xml a zdroje, kompiluje MainActivity.java, HistoryPilot.java, School.java, Weekly.java a WeekLinks.java. Číslo v názvu skriptu neudává aktuální verzi. Sestavení a kontrola jsou v [TESTING](TESTING.md).

## Mapa změn

| Místo | Odpovědnost |
|---|---|
| .github/workflows/skolni-v04… až v0863… | Vývoj od PDF a pilotu přes předměty, zálohy, obtížnost, SmartReview až po učebnice a obnovu. Přesné použití určuje řetězec generátorů. |
| navigation/ | Navigation.java.inc, patch.py, příprava a testy návratu, zásobníku obrazovek a poloh. |
| student/ | Vzhled, dlaždice, kapitoly, spodní navigace, nastavení, fotografie. Student.java.inc je vstup do generování. |
| reader/ | Sheet.inc a Quiz.inc pro panely čtečky a zpětnou vazbu. |
| media/ | Layout.inc, Media.inc, doplnění médií a testy. [Formát](../media/README.md) a [ID měkkýšů](../media/mekkysi.md). |
| plans/ | School.java rozpoznává školu, odkazy, data a písemky. Sync.inc zajišťuje síť, JobScheduler a upozornění. |
| weekly/ | Weekly.java ukládá a vybírá týden. Home.inc obnovuje kartu, Viewer.inc vykresluje PDF. check.sh a WeeklyTest.java ověřují chování na Androidu. |
| weekly/links/ | WeekLinks.java hledá řádky a kapitoly, Tap.inc rozpozná klepnutí, Follow.inc otevře cíl a nese stav návratu. |
| ci/ | Konečné úpravy, odpovídající generátory testů, split.py a izolovaná sonda pdf-probe. Sonda není součástí APK. |
| .github/workflows/ | Staré postupy 0871–0876, aktivní parallel, samostatný Content Builder, pdf-probe a jednorázová release-*. Staré vydávací kroky mají pevné cíle. |
| index.html, .github/ build.yml, build.ymlbuild-old.txt | Historická webová stránka k podpisu a staré soubory mimo standardní aktivní názvy workflow. Stránka není Android klient. |

## Běh a trvalý stav

Nativní Java Activity `cz.skolnipartak.prototyp.MainActivity` skládá pohledy programově. Trasy base/enter, trail a offsets vážou obrazovku a její posun. Při opravách kontroluj tlačítko, systémové Zpět, dialogy a návrat po změně orientace. Dočasný stav procesu není zárukou obnovy po jeho ukončení.

- uPick → uValidate → uFile. Lokální AtomicFile `ucivo2-<id>.json`, mezipaměti uCache/uLoaded, pro chybějící přírodopis vestavěný U_PILOT. uChapter uloží poslední čtení, zkusí bookOpen, jinak zobrazí lesson. BookScreen pracuje s bloky a záložkou `book.anchor.<subject>.<chapter>`. Úložiště knih je books-v0862. V exportu katalog mapuje subject/chapter na version a hash objektu.
- Výsledky Activity v SharedPreferences zahrnují `u2.test.<id>`, `u2.practice.<id>` a `u3.stats.<id>` se schema 1, questions a history. Událost nese i chapterId a fingerprint. Starší skóre a dějepis mají vlastní klíče. Přenos dat řídí bPrefs, bVerify, bStartupRecovery, bRollback a bRefresh. Kontroluj také bezpečnostní kopii restore-last.zip a rozpracovanou restore-pending.zip. Při obnově neobcházej zámky ani nemaž soubory ručně.
- SmartReview.answer posouvá stupeň po správné odpovědi v termínu. Intervaly jsou 1, 3, 7, 14 a 30 dní. Chyba vrací stupeň na nulu a termín na další den. Oprava tentýž den, předčasná správná odpověď ani návrat hodin zpět neurychlí zvládnutí.
- [Škola](https://www.zsnecin.cz/rocnik-plany/6-rocnik/) → kontrola HTTPS a záhlaví → Weekly.store pod zámky → weeklyPlans → aktuální pondělí v Europe/Prague. WeeklyJob je volitelný plánovaný úkol. Karta reaguje na generaci dat, návrat do popředí a kontrolu změny týdne po 30 s. To není perioda síťové kontroly.
- PdfRenderer → hledání zkratek searchText a čtení buněk selectContent na API 35 → zvýraznění v náhledu → transformace dotyku do stránky → link.find nad uPack. Jedna shoda otevře výklad, více nabídne výběr, žádná otevře předmět s hláškou. Ne každý řádek je aktivní. Původní PDF zůstává stejné. WeekPosition drží adresář, stránku, faktor a souřadnice pro návrat přes weekpdf. PageIndex je připravené rozhraní, volání zatím předává null.

## Vývojová větev dev/modular-1-7

Výchozí commit c52a7eb. Codex oddělil následující části bez změn ID, datových schémat nebo verze. Popis vydané verze výše stále platí pro main.

1. app/logic/SmartReview.java obsahuje kalendář opakování a plánování.
2. app/logic/Quiz.java vybírá otázky podle kapitoly, obtížnosti a kvót.
3. app/data/Lessons.java a JsonValues.java ověřují formát, otisky, čtení a atomické uložení učiva.
4. app/data/Statistics.java ověřuje a slučuje statistiky. Kontrola úplnosti relace a zápis do předvoleb zůstávají v aktivitě.
5. app/data/PlanSource.java odděluje stahování a extrakci PDF. Aktivita stále koordinuje obnovu dat, zámky a plánování na pozadí. WeekPosition přenáší stav zobrazení.
6. app/ui/Widgets.java a BookEmphasis.java obsahují sdílené prvky obrazovek a zvýraznění. Navigace, čtečka, zálohy a stav obrazovek zůstávají v MainActivity.
7. ci/links.py nakonec spustí ci/modular.py. Ten ověří otisk historického vstupu, odstraní vyčleněné bloky a doplní seznam pro javac. Upravuj přímo soubory v app, všechny používají původní balíček Java. Při změně historických záplat nejprve porovnej hranice bloků, samotná výměna otisku nestačí. Přechodná závislost na starých workflow stále trvá. Ověření popisuje [TESTING](TESTING.md).

## Vývojová větev dev/content-8-13

Původní SHA-256 chrání historický zdroj. Generátor navíc odmítne překryv vyjímaných úseků, rozsah mimo soubor a nejednoznačné místo volání při propojení plánů. Pevná čísla řádků zůstávají technickým dluhem. Při další změně vstupu porovnej skutečný diff, samotná aktualizace otisku nestačí.

WeekLinks.Scan dál čte text a pozice v Android PDF. MainActivity předá odkaz i aktuální předmět do TextbookPages.resolve, který před použitím textového hledání kontroluje třídu, předmět a pravidla pro předpony. Ověřená vazba na stranu vychází z lokální tabulky knih. Výsledek se zobrazuje původní navigací. Beze změny zůstávají PDF, stav přiblížení, databáze i UI. [Rozsah a omezení](CONTENT_AUDIT.md).
