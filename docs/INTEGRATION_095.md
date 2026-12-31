# 0.9.5 – AJ slovíčka, příbuzenské vztahy a odkazy z plánu

Základ: ověřený `integration-094`, `ea83ceb01fe4316ddaa9227696a4f415ff8a0b05`. Zdrojový a emulátorový test 52949803656 / 52949803652 uspěly. AGENTS.md shodný s main. Vlastník je schválil jako navazující rozsah #16 a #17. Pracuje pouze jeden zapisující pracovník na integration-095. Neměnit FERS, podpis, identifikátory, main, distribuci ani ostatní učivo.

## Dokončená první etapa (31. 12. 2026)
- Soukromý katalog AJ (mimo Git a veřejný runner): 1 151 zdrojových záznamů, 885 různých anglických výrazů, 891 oddělených kandidátních významů, 28 skupin. Základní slovní zásoba oddělena od doplňků, gramatiky, nejistých obrázků a opakování. Překlady a kontexty ještě podléhají jazykové revizi; nejisté seznamy/strany nesmí být vydávány za přesné. Soubor Skolni-partak-AJ-slovicka-6-kandidat.json SHA-256 db988995086a7fef61bd47b747eeaf5fac4d6ca1029330caa9a4f79a20736ed4.
- VO: soukromý obsahový kandidát ze skutečně dodaného 0.9.4. Rodinný život rozšířen o rodokmen, příbuzenské vztahy a 26 otázek (63 celkem), původních 37 otázek a bloky beze změny. Verze předmětu a dotčené knihy 3. Ostatní položky beze změny, ZIP a manifest přezkoušeny existujícím ci/bundled_curriculum.py. Soubor Skolni-partak-6-VO-pribuzenske-vztahy-kandidat.zip SHA-256 358584ff2de52102b1976a2bbf5c04d35eba307d9097258b93444e6b18771aed. Oba kandidáti uloženy soukromě; zatím neimportovány na emulátoru.
- `app/logic/VocabularyScope.java` a `app/tests/VocabularyScopeTest.java`: samostatný resolver explicitních skupin, stran a více skupin, s odmítnutím nejasné nebo chybějící shody. 20 JVM testů PASS (Java 8 target). Zatím není ve výrobním sestavení ani navázán na UI.

## Pokračování
1. Odborná kontrola všech kandidátních významů a validace stabilních ID. Zvolit datové rozšíření kompatibilní se stávajícím formátem a importem, neukládat soukromý obsah do Git. Pro nové otázky použít jasné významy a věrohodné distraktory; nehodnotit nevinné varianty překladu jako chybu.
2. Integrovat jeden společný výběr slovíček do AJ (samostatná obrazovka, vazby na existující kapitoly, týdny/písemky). Všechny cesty musí používat stejnou sadu ID a adaptivní historii; nesmí vznikat kopie. Ruční psaní angličtiny zachovat jako adaptivní typ úlohy, bez hlasu a bez dalšího OCR. Pro nejasnou shodu nabídnout výběr, chybějící seznam nesmí být prezentován jako přesný. Pro skutečný řádek s více tématy zachovat ostatní cíle učiva.
3. Připojit resolver do skutečného generátoru Android zdroje a testů, rozšířit jen nezbytně stávající testovací workflow pro novou větev. Nezměnit chráněné workflow/pravidla. Bez neveřejného obsahu na veřejném runneru.
4. Sestavit jediný syntetický kandidát, ověřit emulátor (čistý start, aktualizace s historií, import/obnova, návrat z PDF, chytré procvičování ve všech třech cestách, příbuzenské vztahy, nejednoznačné odkazy, stejné ID).
5. Soukromé zabalení, zachování stejného podpisu a vyšší versionCode; ověřit totožnosti a aktualizační kompatibilitu. Žádné veřejné vydání a žádné sloučení bez souhlasu.

Stav: připravená data a samostatná logika, nikoli hotová aplikace. Větev je draft, #16 a #17 zůstávají otevřené.

## Etapa 2 – více témat v plánu (31. 12. 2026)
- PDF zachovává původní řádek a oddělovače vedle normalizovaného textu. Samostatné části oddělené středníkem/řádkem se řeší odděleně, cíle jsou deduplikovány. Jeden cíl přímo, více přes volbu; neznámé části zobrazí upozornění a neblokují známou kapitolu. U nejasných více kandidátů nabídka namísto tichého přesměrování. Diktáty zachovány jako zvláštní cíl. Zatím není připojen soukromý katalog AJ, takže explicitní chybějící seznam nesmí být zaměněn za obecnou kapitolu. Při ztrátě oddělovače PDF se zachovává nalezená gramatika, přesnost samotné extrakce znaků čeká na emulátor.
- VocabularyScope + PlanTopics zařazeny do výrobního kompilátoru a zdrojové CI. Lokálně 20 + 9 samostatných JVM případů PASS; doplněny syntetické regresní testy s reálným TextbookPages, čekají na CI. Kontrolní hash WeekLinks změněn pouze za tento známý diff; původní generátor, FERS, podpis, soukromá data a verze APK beze změny.
- Zbývá: skutečný výběr skupin AJ a filtr otázek/psaní, vazby na učivo a úvodní písemky, ověření soukromého balíku, emulátor, jediné testovací APK. Neoznačovat za hotovo.
