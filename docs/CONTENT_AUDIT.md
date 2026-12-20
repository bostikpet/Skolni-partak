# Kontrola učiva a týdenních plánů • fáze 8–13

Codex pracoval z `83a33ac` ve větvi `dev/content-8-13`. Kód aplikace `10f0fcf`. Bez změny uživatelských dat, identifikátorů, verzí a importních schémat. Žádná soukromá záloha, jména, fotografie ani PDF nejsou součástí tohoto auditu v Gitu.

## Vzorek a priority

Export učiva z 15. 12. 2026. Slova se počítají rozdělením textových polí lesson na mezerách včetně nadpisů. Delší výklady z knih se navíc nezapočítávají. Poslední dva sloupce počítají kapitoly.

| Předmět | Kapitoly | Otázky | Slova | Obtížnosti 1 / 2 / 3 | Pod 100 slov | Chybí úroveň |
|---|---:|---:|---:|---|---:|---:|
| Čeština |13|1000|1385|300 / 642 / 58|6|12|
| Matematika |12|1000|1364|327 / 470 / 203|5|3|
| Angličtina |10|1000|1164|345 / 610 / 45|3|9|
| Dějepis |21|600|5097|315 / 242 / 43|0|0|
| Fyzika |8|500|2247|122 / 293 / 85|0|0|
| Přírodopis |19|600|3734|238 / 238 / 124|0|0|
| Zeměpis |10|500|1596|111 / 307 / 82|0|1|
| Informatika |10|300|1536|48 / 157 / 95|0|0|
| **Součet** |103|5500|18123| |14|25|

- V jednotlivých předmětech nebyla nalezena stejná zadání po sjednocení velikosti písmen a mezer. Po nahrazení číslic zástupným znakem se nejčastější vzor v matematice objevil 70krát, v angličtině 31krát. Jde o podnět k revizi. Významová duplicita a věcná správnost všech otázek nebyly ověřeny.
- Obě strukturované knihy a 16 médií prošly kontrolou vazeb. Učivo měkkýšů a kroužkovců má 31 a 29 odpovídajících ID otázek. Otisky zdrojového JSON souhlasí po obnovení dvoumezerového odsazení a koncového nového řádku. Kontrolní součty v manifestu se vždy ověřují nad původními bajty.
- První priorita pro fázi 14 je čeština. Zvlášť pokrýt předpony s-/se-, z-/ze-, vz-/vze-, odlišit předložky a doplnit zdvojené souhlásky a příbuzná slova. Nejkratší text je u příslovcí (52 slov). V angličtině prověřit vazby na témata zálib, města a want to. V matematice prověřit přirozená čísla, střed úsečky a obsah obdélníku. O existenci samostatné kapitoly rozhodne kontrola výkladu.

## Edice a rozsah propojení

| Kniha | ISBN | Rozsah použití |
|---|---|---|
| Fyzika 1, SPN 2015 |9788072355563|látky a měření veličin|
| Přírodopis 6, SPN 2016 |9788072355761|život, organismy, zoologie a botanika|
| Dějepis 6, SPN 2012 |8072353373|pravěk a starověk|
| Zeměpis 6, Nová škola 2019 |9788076000285|pouze první díl|
| Project Explore 1, Oxford 2019 |9780194255745|vybraná gramatika|
| Matematika 6, Prometheus 1997 |8071960667|pouze první díl učebnice|
| Sbírka úloh 6, Prometheus 1998 |8071961124|části 6/1 až 6/3|

[Tabulka a pravidla](../app/logic/TextbookPages.java) obsahují 85 disjunktních intervalů v rámci jednotlivých knih. Automatická kontrola 442 stran ověřila dosažitelnost cílových ID v exportu. Vychází z obsahu a začátků oddílů, přesná náplň každé strany nebyla posouzena. Číslo ISBN identifikuje použitý zdroj, z PDF se automaticky nezjišťuje. U jiné edice hrozí posun. Čeština a informatika nemají nafocenou předlohu a používají text.

Bez rozlišení učebnice a sbírky se matematika neřídí stranou. Strana 31 v první učebnici vede na desetinná čísla, ve sbírce na zlomky. Při konfliktu rozpoznané strany a jednoznačného tématu se zobrazí předmět. V předponách se vyžaduje konkrétní kapitola s odpovídajícím názvem. V aktuálním exportu chybí, proto se otevře čeština. Nejednoznačné výsledky lze nadále vybírat. Čistě textové odkazy se řídí existujícími klíčovými slovy.

Devět různých plánů (týdny 7–10 a 12–16) poskytlo přes pdftotext 161 jednořádkových záznamů s rozpoznaným předmětem a neprázdným textem. 83 mělo jednoho kandidáta, 9 více kandidátů, 51 otevře předmět a 18 vyřadil filtr aktivit. Tyto počty neměří přesnost. Vynechány jsou prázdné řádky, pokračování textu a předměty mimo osm podporovaných. Android zjišťuje text podle souřadnic v PDF, proto se výsledky mohou lišit.
