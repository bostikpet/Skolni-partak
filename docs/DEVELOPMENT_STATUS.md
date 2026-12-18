# Stav vývoje při předání 0.8.8.2

Referenční snímek po vydání ze 17. 12. 2026. Nejde o živý výpis. Při dalším předání obnov pomocí git ls-remote, git fetch, git log, gh pr list, gh release list a gh run view.

## Větve a původ

| Reference | Stav při kontrole |
|---|---|
| origin/main | 6a483e20869e2aac6523c7b0567242d7818303ca, jediná vzdálená větev před předáním. 67 commitů, 36 vzdálených tagů. Bez otevřených PR a issues. |
| test-v0882-50092165709-1 | 5d17d9d7c6df2543a06e59577f68479e8e588dff. Rozdíl k 6a483e2 je výhradně .github/workflows/release-0882.yml. |
| místní nav-0871 | 6a483e2, původní checkout sledoval origin/main. Název neznamená starou verzi. |
| místní main | bb71737f34aedf7120d5636729131e7179e2b1a3, o jeden commit napřed a 31 pozadu oproti origin/main. Nepoužívej jako výchozí. |
| místní archive/local-r4-bb71737 | Zajištění stejného místního commitu. Strom 85afb22bf1557050b6601ad40e7d5519691439b2 i rodič 21bab53 jsou identické s veřejným 3f611d622919f1daecf62f8014d2604607bf23d3. git cherry hlásí odpovídající změnu. Žádný unikátní zdroj nechybí. |
| docs/handover-0882 | Větev tohoto předání z 6a483e2. Pouze dokumenty, bez sloučení. Její přesný tip zjisti pomocí git rev-parse origin/docs/handover-0882. |

Na začátku jeden worktree, čistý index, žádné necommitované, nesledované ani ignorované soubory v tomto repozitáři, stash prázdný. Pouze bb71737 nebyl dosažitelný ze vzdálené větve. Přímý push místního archivního commitu neprošel autentizací. Zůstal ve dvou lokálních větvích a v ověřeném neveřejném přírůstkovém Git bundle s předpokladem 21bab53. Bundle je mimo repozitář a není potřeba pro sestavení. Veřejná kopie souborů je v 3f611d6. Znovu neaplikovat. Mimo repozitář zůstal též lokální návrh obsahu učebnic, pomocné generované soubory a podklady. Nejde o zdrojovou závislost. Dostupnost těchto souborů po ukončení pracovní relace nelze zaručit.

## Ověřené a rozpracované

- Funkční rozsah popisuje [produkt](PROJECT.md). Poslední běh obsahuje prepare, 16 úspěšných testovacích skupin, result a candidate. Zvlášť prošla publikace. Jsou to výsledky vydaného kódu, ne nové testy dokumentační větve.
- Není doložen další rozpracovaný kód aplikace v této kopii. Otevřený je návrh samostatné práce na učivu, revize tematického pokrytí a dlouhodobá zkouška v telefonu. Neexistuje ověřené dokončení 1.0.
- Dřívější analýza soukromého exportu z 15. 12. 2026 uvádí následující základní JSON. Počty nejsou zárukou obsahu čerstvé instalace. Nezahrnují rozšířené texty knih pri/mekkysi v3 a pri/krouzkovci v1. Export se nezveřejňuje.

| Předmět | Kapitoly | Slova lesson | Otázky |
|---|---:|---:|---:|
| ces | 13 | 1385 | 1000 |
| mat | 12 | 1364 | 1000 |
| ang | 10 | 1164 | 1000 |
| dej | 21 | 5097 | 600 |
| fyz | 8 | 2247 | 500 |
| pri | 19 | 3734 | 600 |
| zem | 10 | 1596 | 500 |
| inf | 10 | 1536 | 300 |
| Celkem | 103 | 18123 | 5500 |

## Známé problémy, rizika a hranice důkazů

- **Potvrzená stará rada.** V sestaveném zdroji pickPlan na API pod 35 stále doporučuje odstraněné ruční zadání. V nastavení již není. Opravit text odděleně a ověřit na API 34. Tato dokumentace funkcionalitu nemění.
- **Přesnost odkazů.** Dřívější měření na devíti plánech a konkrétním exportu dalo ze 143 řádků 88 přímých shod, 9 výběrů a 46 přechodů jen na předmět. Není to metrika věcné správnosti. Čes – předpony otevírá širokou kapitolu Pravopis začínající i/y. 118 slov a 95 otázek v této kapitole nezaručuje rovnoměrné pokrytí. U 27 otázek napříč češtinou se vyskytla varianta jiné odpovědi s přidaným x. Ověřit před opravami otisků.
- **Plány.** School.range vyžaduje pondělí–pátek, začátek v intervalu 1. 9. 2026 až 30. 6. 2027. Změna webu, zkrácený týden, sken nebo posunuté sloupce mohou rozpoznání znemožnit. Denní kontrola není garantovaný čas. Před další třídou ověřit všechny pevné hodnoty grade, URL i dat. Pozice posunutého PDF byla testována na šířku, skutečné gesto dvěma prsty a více dnů synchronizace na uživatelově zařízení nejsou potvrzeny.
- **Starý dějepis.** Běžné přístupy byly přesunuty, ve zdroji showPlan zůstává podmíněná zkratka k pilotnímu procvičení při společném výskytu dějepisu, bronzu a železa. Prověřit rozhodnutí o jejím zachování. Neodstraňovat naslepo.
- **Technický dluh.** Monolitická Activity, řetězené textové záplaty, závislost na starých workflow, zveřejněných APK a historických checkout SHA. Změna formátu může nepozorovaně minout náhradu. Před refaktorem porovnat vygenerovaný zdroj, testy a podpis. Oddělit rizika neúplných záloh a odkazu na ID se změněným významem. Měřítko budoucí databáze nebylo zatěžově ověřeno.
- Dostupnost správce podpisu, jeho soukromých záloh, aktuální ŠVP a obsah telefonu nejsou ověřené. Nejsou zjištěny jiné vývojové konverzace než poskytnutý kontext. Při předání byla lokálně ověřena extrakce a syntaxe shellu, lokální javac nebyl na PATH. APK se znovu nesestavovalo.

## Inventář před změnami dokumentace

Historie od nejnovějšího commitu. Pro generické uploady urči cestu přes git show --stat SHA. Úplná data jsou dostupná z origin/main pomocí git log --name-status 6a483e2.

### Kompletní historie main

```text
6a483e2 Zveřejnit ověřené APK 0.8.8.2 bez nového sestavení
5d17d9d Odstranit ruční zadávání týdenních plánů a ověřit zachování archivu
6cdb6bd Zveřejnit ověřené APK 0.8.8.1 bez nového sestavení
aaff7c6 Přesunout pilotní dějepis a staré kvízy k zálohám, zachovat výsledky
24d18bc Zveřejnit ověřené APK 0.8.8.0 bez nového sestavení
4286467 Ověřit polohu PDF po návratu a odlišit anglickou vazbu can’t stand
5d07d48 0.8.8.0 – přechod z předmětu v PDF na učivo s návratem na stejné místo
1464d97 Ověření řádků a předmětů pro odkazy v plánu
a344b3c Izolované měření PDF na Androidu 15 bez změn aplikace
2af614d Izolované měření PDF na Androidu 15 bez změn aplikace
b485de1 Zveřejnit ověřené APK 0.8.7.9 bez nového sestavení
c63cfa4 0.8.7.9 – původní kvízy pouze v nastavení
dce026b Zveřejnit ověřené APK 0.8.7.8 bez nového sestavení
783aca5 Ověřit návrat z PDF přes popis šipky a zachování polohy
29bb7c6 0.8.7.8 – původní PDF z úvodu a archiv jen v nastavení
9ad2aad Zveřejnit ověřené APK 0.8.7.7 bez nového sestavení
29ba70a Přizpůsobit lištu čtečky i během změny šířky
d264cff 0.8.7.7 – zjednodušení obrazovek a ověření čtečky na 320 dp
0914da0 Sestavit APK jednou a předat je paralelním kontrolám
8fa8bf3 Paralelní kontrola vydaného APK 0.8.7.6
8e71d86 0.8.7.6: automatické uložení plánů a aktuální týden podle data výuky
de310de 0.8.7.5: týdenní plány ZŠ Nečín, volitelná kontrola a testy PDF
774085a 0.8.7.4: ověřit návrat na rozbalenou kapitolu i nadpis seznamu
bb9256a 0.8.7.4: obrázky podle ID, nastavení čtečky a testy aktualizací
96bde7b 0.8.7.3: čtečka, zpětná vazba a čtyři aktualizační testy
e718826 Keep the reading shortcut above long chapter lists, align navigation labels and verify symbol fallback
d047126 0.8.7.2: introduce student dashboard, subject grid, chapter choices and offline covers by media ID
90b2422 Use verified DocumentsUI picker for JSON fixtures and show subject summary after replacing content
e18a342 Test native Android confirmation actions without scrolling outside dialog; cover completed quiz and both image exits
b8227dd 0.8.7.1: unify Android Back, restore scroll and discard incomplete quizzes; test both upgrade paths
3f611d6 R4: select exact ZIP title and verify return to app
21bab53 Add files via upload
23eba4f Add files via upload
aa758c8 Add files via upload
b4d933b Add files via upload
a065ec4 Add files via upload
eed0bcc Add files via upload
24dd9be Add files via upload
edd0529 Add files via upload
1f671d8 Add files via upload
5ce85ac Add files via upload
2a1da11 Add files via upload
04c6d9a Add files via upload
10847e3 Add files via upload
6d6f0b3 Add files via upload
088ada0 Rename skolni-v0831-automaticke-testy.yml (1) to skolni-v0831-automaticke-testy-r2.yml
b1d2d5d Add files via upload
5ab331d Add files via upload
fe89b12 Add files via upload
173ad6d Add files via upload
5faf10b Add files via upload
2b3d8ba Add files via upload
e7174dd Add files via upload
1a01efc Rename skolni-v06-8-predmetu.yml (1) to skolni-v06-8-predmetu.yml
3282855 Add files via upload
66726f6 Add files via upload
241b6d1 Add files via upload
7e4cd3a Add files via upload
9f34024 Rename .github/workflows/build.yml (1) to .github/ build.yml
35a965b Rename build.yml to build.ymlbuild-old.txt
2af82a9 Add files via upload
aca8bca Update build.yml
09a0c02 Update build.yml
5ae0c7e Add files via upload
40bf478 Update build.yml
a554c2a Create build.yml
2b03c08 Initial commit
```

### Vzdálené tagy a objekty

```text
b4d933babf content-builder-v1-49662167835-1
5ae0c7e25d stable-test-48409700169-1
5ae0c7e25d stable-test-48409901788-1
5ae0c7e25d stable-test-48411336896-1
09a0c02e68 stable-test-48412854380-1
7e4cd3ac19 stable-test-48423870272-1
7e4cd3ac19 stable-test-48423981460-1
241b6d1134 stable-test-48424851129-1
241b6d1134 stable-test-48424868293-1
66726f62e9 stable-test-48428290754-1
1a01efcef4 stable-v06-48507094794-1
e7174dd5b5 stable-v07-48517610419-1
2b3d8bacf7 stable-v08-49494671486-1
5faf10b2f7 stable-v081-49496306373-1
173ad6d0a7 stable-v082-49528497759-1
fe89b1226e stable-v083-49533912725-1
6d6f0b385c stable-v084-49550408823-1
10847e374e stable-v085-49557856683-1
2a1da1117e stable-v086-49582317696-1
24dd9be5cb stable-v0861-49641881162-1
a554c2a8e3 test-48397004477-1
eed0bccd29 test-v0862-r1-49653397806
3f611d6229 test-v0863-r4-49782599551-1
90b24224b6 test-v0871-49798851764-1
e718826fb1 test-v0872-49817642750-1
96bde7b14c test-v0873-49863187005-1
774085a294 test-v0874-49883725117-1
de310dee53 test-v0875-49899945152-1
8e71d86a3f test-v0876-49917358348-1
29ba70afee test-v0877-50008441667-2
783aca5337 test-v0878-50026478400-1
c63cfa4b42 test-v0879-50033419775-1
4286467e3d test-v0880-50049371957-1
aaff7c61dc test-v0881-50056660945-1
5d17d9d7c6 test-v0882-50092165709-1
09a0c02e68 ucivo-6
```

### Soubory zdrojového stromu

```text
.github/ build.yml
.github/workflows/build.ymlbuild-old.txt
.github/workflows/pdf-probe.yml
.github/workflows/release-0877.yml
.github/workflows/release-0878.yml
.github/workflows/release-0879.yml
.github/workflows/release-0880.yml
.github/workflows/release-0881.yml
.github/workflows/release-0882.yml
.github/workflows/skolni-content-builder-v1.yml
.github/workflows/skolni-parallel.yml
.github/workflows/skolni-v04-pdf-r2(1).yml
.github/workflows/skolni-v04-pdf.yml
.github/workflows/skolni-v05-dejepis-pilot(1).yml
.github/workflows/skolni-v06-8-predmetu.yml
.github/workflows/skolni-v07-univerzalni-ucivo.yml
.github/workflows/skolni-v08-zalohy.yml
.github/workflows/skolni-v081-obnova.yml
.github/workflows/skolni-v082-statistiky.yml
.github/workflows/skolni-v083-obtiznost.yml
.github/workflows/skolni-v0831-automaticke-testy-r2.yml
.github/workflows/skolni-v0831-automaticke-testy.yml
.github/workflows/skolni-v084-inteligentni-procvicovani.yml
.github/workflows/skolni-v085-obrazkovy-atlas.yml
.github/workflows/skolni-v086-interaktivni-ucebnice-r2.yml
.github/workflows/skolni-v086-interaktivni-ucebnice.yml
.github/workflows/skolni-v0861-kontrola-obrazku-r2.yml
.github/workflows/skolni-v0861-kontrola-obrazku.yml
.github/workflows/skolni-v0861-ucebnice-mekkysi-r2.yml
.github/workflows/skolni-v0861-ucebnice-mekkysi.yml
.github/workflows/skolni-v0862-univerzalni-import-r1.yml
.github/workflows/skolni-v0862-zverejneni-apk.yml
.github/workflows/skolni-v0863-stabilizace-r1.yml
.github/workflows/skolni-v0863-stabilizace-r2.yml
.github/workflows/skolni-v0863-stabilizace-r3.yml
.github/workflows/skolni-v0863-stabilizace-r4.yml
.github/workflows/skolni-v0871-navigace.yml
.github/workflows/skolni-v0872-student.yml
.github/workflows/skolni-v0873-ctecka.yml
.github/workflows/skolni-v0874-media.yml
.github/workflows/skolni-v0875-plany.yml
.github/workflows/skolni-v0876-tyden.yml
README.md
ci/legacy.py
ci/legacy_tests.py
ci/links.py
ci/links_tests.py
ci/pdf-probe/Probe.java
ci/pdf-probe/plans.tsv
ci/pdf-probe/points.py
ci/pdf-probe/run.sh
ci/pdf.py
ci/pdf_tests.py
ci/polish.py
ci/polish_tests.py
ci/split.py
index.html
media/Layout.inc
media/Media.inc
media/README.md
media/mekkysi.md
media/patch.py
media/test_media.py
media/tests.py
navigation/Navigation.java.inc
navigation/patch.py
navigation/prepare_tests.py
navigation/test_navigation.py
plans/README.md
plans/School.java
plans/SchoolTest.java
plans/Sync.inc
plans/patch.py
plans/test_school.py
plans/tests.py
reader/Quiz.inc
reader/Sheet.inc
reader/patch.py
reader/tests.py
student/README.md
student/Student.java.inc
student/extract.py
student/patch.py
student/test_student.py
student/tests.py
weekly/Home.inc
weekly/Viewer.inc
weekly/Weekly.java
weekly/WeeklyTest.java
weekly/check.sh
weekly/links/Follow.inc
weekly/links/Tap.inc
weekly/links/WeekLinks.java
weekly/patch.py
weekly/tests.py
```

### Úlohy Actions 50092165709

```text
prepare	success
tests (from-0.8.7.7, 34)	success
tests (from-0.8.7.2, 34)	success
tests (navigation, 34)	success
tests (from-0.8.8.0, 34)	success
tests (school, 35)	success
tests (from-0.8.7.4, 34)	success
tests (from-0.8.7.5, 34)	success
tests (from-0.8.7.1, 34)	success
tests (from-0.8.7.9, 34)	success
tests (from-0.8.7.3, 34)	success
tests (from-0.8.7.6, 34)	success
tests (from-0.8.7.8, 34)	success
tests (from-0.8.6.2, 34)	success
tests (from-0.8.6.3, 34)	success
tests (from-0.8.8.1, 34)	success
tests (books, 34)	success
result	success
candidate	success
```
