# Fyzika • 6. ročník • ZŠ Nečín

Codex, větev content/fyz6, pravidla a ochrany origin/main 84655ac8b0bef115409fb568188456a29d86e45b, kontrola 20. 12. 2026. Rozsah content/fyz6, otisk v media/released.json a předání. Bez změny APK, otázek a jiných předmětů.

[Fyzika v ŠVP Škola pro všechny](https://www.zsnecin.cz/zakladni-skola/svp/) 5.2.9, strany 191–192 a zveřejněné dodatky 1–3. Ověřeno proti [RVP ZV](https://www.edu.cz/wp-content/uploads/2023/07/RVP_ZV_2023_cista_verze.pdf), Látky a tělesa, podle výstupů používaných školou. Tabulka udává směrování v TextbookPages pro Fyziku 1, SPN 2015, ISBN 9788072355563. Týdenní plán konkrétní třídy nebyl dodán. Rozsahy převzaty ze směrování aplikace, fyzické vydání nepřezkoumáno.

|ID|Strany včetně mezí|Výstup|Ověřovaná dovednost|Vazby|
|---|---|---|---|---|
|latky|7–10|F-9-1-02|Tělesa, materiály, model částic, atom, molekula, difuze a přeměny|60/60|
|delka|12–20|F-9-1-01|Volba měřidla, odečet, převody, opakování|60/60|
|obsah|21–24|F-9-1-01|Jednotkový čtverec, obsahy, rozklad a převody|65/65|
|objem|25–31|F-9-1-01|Kapaliny, vytlačení vody, výpočet a převody|65/65|
|hmotnost|32–37|F-9-1-01|Rozsah vah, vážení náplně a pevných látek|65/65|
|hustota|38–44|F-9-1-04|Tabulky, měření, výpočty všech tří veličin|70/70|
|teplota|45–54|F-9-1-01, F-9-1-03|Odečet, graf, průměr, předpověď roztažnosti|60/60|
|cas|55–61|F-9-1-01|Interval, časomíra, šedesátková a desetinná soustava|55/55|

Všechny uvedené cíle jsou pokryty. Žák může provést pokusy i bez sítě. Součástí jsou místní pozorování a jasně oddělené modelové hodnoty. Fotografie a licence viz zdroje.json. Most je znovu použit beze změny z dějepisu v2. Schémata CC0, diagramy.py, Pillow a DejaVu Sans. Otisky u fotografií se vztahují k původním náhledům. WebP má vlastní SHA-256 v manifestu.

## Kontroly a návaznost

První dohledané úplné obrazové vydání fyziky. V historii distribuovaných APK, ZIPů a u vstupního katalogu chybí předchozí obrazová fyzika. Pro možný lokální obsah v1 je vyhrazena verze 2 se zachováním všech textových pozic a staršího číslování sekcí. Příští aktualizace musí vycházet z tohoto ZIPu a next_chapter.

- Zdroj Ucivo-6-0890.zip SHA-256 223a4fb37836dee4cf4d6aeba059c3621b04c74fc904a893d50fee6d8055eeac. Otisk fyz.json ff0b99ea24d23e867967d63308e658307586171c4812bd5bebcabbc08237072e.
- Fyzika-6-v2.zip, 1 684 494 B, minReaderVersion 0.8.8.2, SHA-256 7851a56e8ccb1ba0ce724098134d0889c58f5381f933678153034a49b7528e61. Manifest 0f285dc034ed764125c66610035929b8122d5f623107097a73af11ed7aec3dc3.
- Prošel audit-content nad fyz.json, 54 stran, 500 otázek bez shodných zadání. Zastoupení obtížností 122/293/85. Číselné šablony se opakují, nezapočítány jako nová témata. Přepočet 290 početních úloh souhlasil s klíčem. Nové otevřené úlohy jsou součástí výkladu a nemění statistiky.
- Prošly audit a check_upgrade ze zdrojového snímku f7a254b ve spojení s kontrolami main. Prošlo ověření WebP, SHA-256, vazeb na sekce, test_publication, test_release_guard, publication.py proti Releases a kontrola CRC. Cílená adaptace ci/check_upgrades.py v JVM ověřila čistý a opakovaný import, modelovou v1, kolizi a záložky. Není to test telefonu, skutečných lokálních dat ani Android UI. Bez samostatné oponentury učitelem.
- Spuštění sestav.py vyžaduje cestu ke zdrojovému snímku f7a254b, vstupní ZIP, pracovní složku WebP a novou výstupní cestu. Používej uložené WebP podle pořadí klíčů v kniha.txt. Před importem uchovej vlastní úplnou zálohu, návrat jejím obnovením. Bez resetu. ZIP není v Git.
