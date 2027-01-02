# Další postup

Jde o návrh pořadí, nikoliv souhlas s nasazením. Odděl větev aplikace a práci na obsahu. Bez důvodu nezaváděj další služby ani nový repozitář.

## Evidence požadavků na aplikaci

Každému požadavku ponech stálé ID. U rozpracované položky uveď větev. Po ověření funkčnosti doplň verzi APK, výsledek a odkaz na test nebo záznam kontroly. Splněné položky ponech v evidenci.

### APP-001 • Jednotná správa obsahu

**Stav — plánováno.** Soustředit správu učiva, učebnic, otázek a aktualizací na jedno místo. Při importu automaticky rozpoznat formát souboru. Odstranit duplicitní vstupy do správy učebnic. Zachovat všechny dosavadní funkce, podporované formáty a ochranu uživatelských dat. Zálohování a obnovu ponechat samostatně.

**Ověření před uzavřením.** Projít všechny dosavadní funkce a vyzkoušet každý podporovaný formát včetně starších verzí. Ověřit, že neplatný nebo nerozpoznaný soubor nezmění data. Zkontrolovat zachování výsledků, záložek a nastavení i samostatnou dostupnost zálohy a obnovy.

### APP-002 • Poloha ve čtečce podle způsobu otevření

**Stav — plánováno.** Šipky na předchozí i další kapitolu mají otevřít cílovou kapitolu od začátku, i když už byla rozečtená. Při volbě pokračování ve čtení a při návratu z procvičování obnovit poslední pozici v příslušné kapitole.

**Ověření před uzavřením.** Rozečíst dvě sousední kapitoly na odlišných místech. Vyzkoušet obě šipky a zkontrolovat první nadpis. Z nové pozice uprostřed textu samostatně ověřit pokračování po zavření čtečky a návrat z procvičování na původní místo.

### APP-003 • Lokální profil žáka

**Stav — plánováno pro příští společnou úpravu APK.** Umožnit žákovi zadat a upravit jméno nebo přezdívku a zobrazit je na úvodní obrazovce. Profil ukládat pouze místně, bez registrace, přihlašování, serveru a dalších osobních údajů. Zahrnout ho do kompletní zálohy a obnovy. Do sdílených balíčků učiva profil ani jméno neexportovat. Zachovat stávající výsledky a nastavení.

**Ověření před uzavřením.** Po aktualizaci zadat a změnit přezdívku, zkontrolovat její zobrazení po restartu a obnovu z kompletní zálohy. Ověřit, že sdílený balíček neobsahuje údaje profilu ani v metadatech. Zkontrolovat zachování výsledků a nastavení při úpravě profilu i kompatibilitu se starší zálohou bez profilu.

### APP-004 • Více ročníků a předměty podle ŠVP z balíčků

**Stav — otevřeno pro nejbližší společnou úpravu APK.** Uživatel požaduje obnovit výběr ročníku; plnou datovou podporu dalších ročníků implementovat s ověřením migrace. Během tvorby učiva neměnit aplikaci. Po jednorázovém rozšíření jádra musí stačit k přidání ročníku i běžného předmětu se stávajícími typy úloh jeden import bez dalšího APK.

**Dnešní omezení.** Kapitoly, otázky, bloky knih a média už jsou datové. Generované kontroly učebnic ale ověřují šestý ročník a pevný seznam předmětů. Klíč knihy tvoří předmět a kapitola. Soubory `ucivo2-<id>.json` a klíče výsledků `u2.test.<id>`, `u2.practice.<id>`, `u3.stats.<id>` nerozlišují ročník. Import stejného předmětu by mohl přepsat obsah nebo smíchat pokrok. [TextbookPages](../app/logic/TextbookPages.java) omezuje mapování stran na šestou třídu a konkrétní vydání. [School](../plans/School.java) rozpoznává pevné zkratky rozvrhu.

**Pořadí práce**

1. Navrhnout verzovaný manifest kompletního balíčku s trvalým ID školního programu, ročníkem a katalogem předmětů podle ŠVP. Z něj a navázaných souborů načítat nabídky, kapitoly, učebnice, otázky, média, zkratky a vazby stran podle vydání. Oddělit verzi obsahu od identity. Neodvozovat ID z názvu ani pořadí.
2. Oddělit úložiště, mezipaměti, výsledky, historii, opakování, rozečtené pozice a záložky podle programu, ročníku a předmětu. Zachovat vnitřní ID kapitol, otázek a kotev. Stejná média sdílet podle SHA-256. Dosavadní data přiřadit k 6. ročníku ZŠ Nečín opakovatelně a bez mazání. Zachovat čtení starých balíčků i obnovu starých záloh.
3. V rámci APP-001 nejprve ověřit celý import včetně verzí, kolizí ID, odkazů, kotev, hashů a kompatibility čtečky. Teprve poté aktivovat celek s možností návratu. Aktualizovat jen cílový ročník. Osobní data ponechat výhradně v úplné záloze. Týdenní plány párovat v odpovídajícím ročníku a ŠVP, při nejasnosti neotevírat cizí kapitolu.

**Ověření před uzavřením.** Na jednom APK se stávajícím postupem šesté třídy importovat sedmou s odlišnou skladbou předmětů, novým předmětem a shodnými lokálními ID. Ověřit přepínání po restartu, odkazy z plánů, oddělené výsledky a záložky, aktualizaci jediného ročníku, opakovaný import, úplnou obnovu a odmítnutí poškozeného balíčku bez změny původních dat.

### APP-005 • Týdenní plán na úvodní obrazovce

**Stav — otevřeno.** Nový plán byl na telefonu importován, ale úvodní obrazovka zůstala na starých údajích. Prověř výběr aktivního plánu podle časové platnosti a obnovení UI ihned po importu. Zachovej historii, vazby na učivo, písemky, úkoly a termíny.

**Ověření.** Import nového aktuálního plánu, aktualizace téhož týdne, import budoucího týdne, přechod týdne a restart bez ztráty dat.

### APP-006 • Přehledné zálohování a obnova

**Stav — otevřeno pro nejbližší společnou úpravu APK.** Společně s APP-001 ověř a zjednoduš UX nahrávání, zálohování a obnovy. Zachovej oddělené režimy přenosu učiva bez osobních výsledků a kompletní zálohy; před upřesněním dalších požadavků neodstraňuj funkce. Profil a ročník zahrň do úplné zálohy, ne do sdíleného učiva. Reset jednotlivého předmětu je podle uživatele již dostupný, neimplementuj znovu.

**Ověření.** Stará i nová záloha, neplatný soubor, zrušení obnovy a zachování ostatních dat.

### APP-007 • Import a offline přehrávání výukových videí

**Stav 2. 1. 2027 — implementační kandidát, čeká na ověření emulátorem.** [Úkol #22](https://github.com/bostikpet/Skolni-partak/issues/22), pracovní větev `video-097` z ověřovaného redesignu 0.9.6. Jednotná Správa obsahu, samostatný ZIP `skolni-partak-video` mimo APK, nativní přehrání po klepnutí na náhled z MP4 na začátku posuvného učiva (více videí vodorovně, bez videa nic), scope ročníku/předmětu/kapitoly, kontrola otisků a verzí, plná záloha s videi (sdílené učivo bez videí). Standard výroby #21. Větev bez vydání a bez osobních dat.

**Ověření.** Zdrojový test, validní a chybné importy, opakování, izolace ročníků a zachování dat, staré a nové zálohy, emulátorové přehrávání v obou čtečkách, návrat, pozadí a otočení; interní podepsaný kandidát až po migraci a ověření verze. Pilotní soubor soukromě po kontrole skutečné kapitoly a komentáře.

## Stabilizace před 1.0

1. Na zařízení se soukromou ověřenou zálohou zkontrolovat denní synchronizaci v reálném školním týdnu a návraty z PDF. Zaznamenat verzi Androidu, orientaci, přiblížení, očekávání a skutečnost bez osobních údajů.
2. Vyhodnotit známé chyby z DEVELOPMENT_STATUS, zejména neplatnou radu na API pod 35. Před dalším školním rokem rozhodnout o profilu školy. Každou opravu pokrýt regresním testem. Bez souhlasu neměnit podporované ročníky ani formát.
3. Po úplné kontrole aktualizace, obnovení zálohy, výkonu a testů na zařízení předložit rozhodnutí o 1.0. Zachovat poslední ověřenou verzi i zdroje. Stabilní vydání zatím není potvrzené.

## Samostatná obsahová práce

| Fáze | Doložit před pokračováním |
|---|---|
| 0 | Stav repozitáře, verze, otisky, soukromá záloha a možnost návratu. |
| 1 | Audit čtečky, limitů, dat, importů, historie a exportu. Oddělit změny vyžadující APK. |
| 2 | Z čerstvého exportu bez osobních výsledků počty a obsahové mezery všech osmi předmětů. Oddělit texty od rozšířených knih, zkontrolovat opakované šablony. Fáze 0–2 jsou pouze analýza. |
| 3 | Porovnat skutečně platný RVP, ŠVP školy, dostupná vydání učebnic a týdny. Každé téma označit vyhovuje, doplnit, přepracovat, chybí nebo ověřit. |
| 4 | Předložit registr ID, mapu starých témat, zdrojový formát a převod do existujícího formátu. Soukromé podklady oddělit od distribuce. |
| 5 | Schválit ukázku předpon s-/se-, z-/ze-, vz-/vze-, včetně rozdílu proti předložkám, příkladů a vysvětlení. Cíl 40–60 různých otázek podle přínosu. |
| 6 | Ověřit kompletní český balíček na emulátoru včetně historie, offline výuky, chybného importu, původních témat, PDF a obnovy. |
| 7–8 | Po přijetí pilotu rozšířit češtinu po celcích, poté matematiku, angličtinu, dějepis, přírodopis, fyziku, zeměpis a informatiku podle priorit školy. |
| 9 | Porovnat čas spuštění, načtení, generování testu, paměť a velikost záloh pro 10/15/20 tisíc otázek souhrnně napříč předměty. Zahrnout nedostatek místa. |
| 10 | Verzované balíčky, licence, otisky, protokoly, omezení, popis instalace a bezpečný návrat. |

Orientační výhled 300–400 témat, 150–250 tisíc slov a 12–16 tisíc otázek napříč šestou třídou není kvóta. Přednost má správnost a skutečná potřeba školy. Fotografie obsahů učebnic, ověřené vazby na stránky, automatické OCR v telefonu a více ročníků jsou různé budoucí možnosti. Implementace OCR ani rozšíření na 7.–9. třídu nebyly zadány.
