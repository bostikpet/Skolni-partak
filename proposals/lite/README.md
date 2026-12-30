# FERS 1.2 LITE • jeden návrh pro Ferdu

Základ main 27dc17a. Návrh vlastníka bostikpet se týká jen proposals/lite. Nemění obsah, aplikaci, historii APP, aktivní pravidla ani oprávnění. Není určen k přímému sloučení jako náhrada kontrol. Dokud Ferda nezávisle neověří náhradu a vlastník nepotvrdí přechod, rozhodují původní ochrany včetně povinných stavů. Náhled nikdy nedává oprávnění k distribuci.

## Jedno rozhodnutí z úplného rozdílu

| Rozsah | Co musí projít | Kdo zasahuje |
|---|---|---|
| Běžný vývoj v existujících modulech, poznámky, doplnění HANDOVER, změna stavu ROADMAP, oprava výkladu v existující kapitole | Ochrana pravidel, regrese a vybrané sady podle cest | Automaticky bez souhlasu vlastníka a bez formuláře úkolu |
| Pravidla, nástroje, testy, úložiště, migrace, neznámé soubory, významná etapa | Sjednocení všech dotčených sad a kontrola rozsahu | Ferda a vlastník jednou nad výsledným stromem |
| Vydání včetně soukromého APK | Výše uvedené, identita, emulátor, všech šest APP a finální otisk | Samostatné povolení k podpisu a kontrola předání |

Přejmenování je odstranění a přidání. Nepoužívat štítek PR, seznam dodaný autorem ani omezený výpis API. Plán počítá důvěryhodný základ nad oběma SHA. Při změně základu, zdrojů či testů se starý důkaz nepřebírá. Citlivost nelze snížit přidáním poznámky. Významný milník se vždy posoudí i jako celek před vydáním. Změnu režimu či práv nelze schválit změnou tohoto souboru.

## Co má převzít stávající CI po schválení

- Zachovat project-rules-guard, fers-gate, striktní hlavní větev, historii ROADMAP a ochranu změn samotných kontrol. Z PR 7 (9f47a884) použít kontrolu základu, stromu po squash, regresí a číselných verzí včetně 1.0. Evidenci omezit na SHA základu a stromu, odkaz na konkrétní pokus Actions a u citlivých změn jeden audit a souhlas. Žádné duplikování výsledků do HANDOVER. Dřívější souhlasy neplatí pro nový strom.
- Z PR 8 (d56f05df) využít archivaci starých workflow mimo aktivní adresář a přehled oprávněných distribučních cest. Zachovat potřebné kontroly učebnic i PDF. Inventář kontrolovat proti důvěryhodné verzi. Běžné skripty nefixovat otiskem při každé změně. Povolit zápis a tajemství pouze konkrétním schváleným vydávacím úlohám. Kontrolovat i volané workflow, ruční spuštění, větve a staré tagy. Neaktivovat podpis, dokud je dostupný starým cestám.
- Z Klábosníku převzít princip poslední kontroly přesných bajtů před předáním. Žádný nový registr ani další schvalovací účet. Ferda kontroluje nezávisle. Vlastník může jeho původní výsledek přenést z telefonu. Souhlas vlastníka musí být oddělený od auditu.
- policy.py je testovatelný model. Při napojení převezme existující důvěryhodná brána identitu workflow, PR, základ, HEAD, strom, run_id a attempt přímo z GitHubu. Zkontroluje všechny stránky kroků a mapuje povinné kroky na logické testy verify/<název> bez dalšího běhu. Žádný JSON z PR, komentář autora, pouhý zelený souhrn či volitelný krok s continue-on-error nesmí sloužit jako důkaz. Hodnoty owner_tree a audit_tree v modelu zastupují již ověřené výsledky, samy nikoho neautentizují. Testy kandidáta izolovat bez klíčů, zápisu a přetrvávajících přihlašovacích údajů. Neprovádět kód kandidáta v privilegovaném kontextu.
- Kontroly dat používat nad syntetickými příklady. Ověřit odmítnutí poškozených PDF, limitů velikosti a počtu stran, ZIP s průchodem cest, duplicitami a nadměrnou expanzí, vadných JSON a cizích verzí. Selhání importu musí ponechat stav beze změny. Profil, výsledky a privátní PDF nepatří do sdíleného obsahu ani logů. Pro učebnice zůstává release_guard, publication, book-upgrades, ochrana kotev, verzí a otisků, ŠVP ZŠ Nečín, odborná kontrola, licence a místní kontext.

## Návaznost 0.9.0

PR 9 dad75399 proti 22b96cff má 20 cest. Model vybral citlivou změnu a deset kontrol. Zachovat aplikační změny i archivní vstupy. Nepřebírat starší pravidla větve dev/reset-0894. Volání internal-090 bez purpose a digest nelze připojit k vydávací bráně PR 8. Před sestavením ověřit schválené zdroje, po něm předat skutečný digest do finální kontroly. Nevymýšlet otisk před sestavením.

1. Zdrojové regrese a běžný emulátor s dočasným testovacím klíčem. Nikdy jím nedokládat aktualizaci originální aplikace.
2. Po samostatném schválení vlastníka ruční apk-internal pouze pro chráněnou větev a přesný commit. Podepisovat izolovaně původním klíčem bez spuštění skriptů kandidáta v úloze s klíčem. Porovnat poslední APK z GitHub Releases včetně předběžných verzí s posledním záznamem fers/apk.json, ověřit jeho bajty a oba certifikáty, applicationId, vyšší versionCode a versionName. SHA-256 uložit před první instalací.
3. Na čistém emulátoru a po aktualizaci z posledního vydaného APK ověřit APP-001 import, APP-002 kapitoly a návrat, APP-003 lokální profil, APP-004 izolaci ročníků, APP-005 aktuální a příští plán včetně archivu, APP-006 úplnou obnovu a odmítnutí poškozené zálohy. Bez opětovného sestavení ověřit stejný soubor po testech a po soukromém přenosu. Veřejný artefakt ani veřejné vydání nepoužít.
4. Před přepnutím předvést souběžné vyhodnocení na důvěryhodném CI včetně negativních běhů. Vlastník na telefonu přezkoumá jeden diff a výsledky. Bez ověření, soukromého cíle a souhlasu se nic nepřepíná.

## Reprodukce auditu

Z kořene spusť python3 -B proposals/lite/test_policy.py -v a python3 -I fers/test.py. Pro skutečný rozsah PR 9 použij python3 proposals/lite/policy.py 22b96cff98c444153366afb6a2c5b6eb7fa8ba78 dad753999f75e6b34e70a0a166606edc04cab238 po načtení obou commitů. Testy používají simulované odpovědi a bajty. Nejde o důkaz nasazení, skutečného podpisu ani průchodu emulátoru.

## Výsledky skutečných běhů

Workflow fers-lite.yml čte předpoklady původní brány z Actions API. Ověřuje repozitář, PR, základ, HEAD, cestu nezměněného workflow, poslední odpovídající běh, číslo pokusu, jednoznačnou úlohu a dokončení jejích kroků. Výsledek checks a kontroly pravidel využívá přímo. Nečeká na souhlas vlastníka, který zůstává samostatnou podmínkou původního fers-gate. U PR 10 ověřuje také samostatný výsledek PR 9, aniž by ho vydával za test jiného commitu.

Pouze pro zavedení v PR 10 na ověřeném základu se čtou dva soubory z kandidáta podle otisků ve workflow. Ty nejsou samostatnou hranicí důvěry. Po zavedení se načítá kód ze základu. Pokud se změní vykonávané testy nebo chybí povinný výsledek, automatické přijetí se zastaví. Kompilace, týdenní plán, migrace a obnova používají společný krok tools/check-source.sh. Testy soukromí, škodlivých importů a UI nelze nahradit pouhou kompilací. Nepřipojené kontroly blokují přijetí.

Vlastník schvaluje přesný strom po nezávislém auditu. Původní povinné kontroly zůstávají aktivní. PR 9 má odlišný základ. Přenos aplikačních změn na chráněný základ vyžaduje kontrolu výsledného stromu. Sestavení se spouští pouze ručně po schválení chráněného prostředí. Žádné automatické vydání.
