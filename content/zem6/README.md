# Zeměpis 6 • Nečín

Codex, větev content/zem-v1 z eb5478f. [ŠVP školy](https://www.zsnecin.cz/zakladni-skola/svp/), Škola pro všechny od září 2020, tištěná strana 215 (PDF 216) a dodatky 1–3. Rozsah pro 6. ročník končí před tabulkou 7. ročníku. Vesmír, planety, Země, její pohyby, Měsíc a čas pokrývají Z-9-2-01 a 02. Síť, mapy a měřítko rozvíjejí kartografickou část Z-9-1, místní pozorování Z-9-7-01 až 03. Vstupy tvoří deset ID v ucivo/zem.json a 504 otázek. Plán ověření zahrnuje vazby, výpočty, původ médií a kontrolu čtečky. Kód aplikace se nemění.

## Vydání Zemepis-6-v1.zip

SHA-256 `6172a1725c046e14a6bb92f981e3a06ab2715b24d33d3136a721fd205e2860ab`. První vydání pro Ucivo-6-0890.zip, kde není starší kniha zeměpisu. Vlastní schémata z grafy.py jsou uvolněna pod CC0 1.0. U 14 převzatých snímků a map platí jednotlivé licence v zdroje.json a přímo v kapitolách.

## Oprava Zemepis-6-v2.zip

Codex, content/zem-v2 z b27cde1. Export v1 vyvozoval z absence záznamu v katalogu učiva, že jde o první vydání. Telefon už měl jinou v1. bookMerge správně odmítá rozdílný hash stejné verze. Výjimka pro přírodopis v ci/modular.py se na zeměpis nevztahuje.

Spuštění z kořene projektu vyžaduje Python 3 a Pillow.

    python3 -B content/zem6/sestav.py Ucivo-6-0890.zip Zemepis-6-v1.zip Zemepis-6-v2.zip

V2 doplňuje pokrytí sekce-01 až sekce-250. Neznámé číslované záložky vedou na úvod. Ostatní pole kromě verzí a aliasů i všech 22 WebP jsou shodné. SHA-256 vydání `661e6b83a35607f552426e1412682cb0e4cb396c8e5a86360391a9afd4c8d85c`. Pro další změny přepnout základ na toto vydání, aktualizovat otisk manifestu po ověření a zachovat beze změny kapitoly se shodným obsahem.

Ověřeno 10 kapitol, 22 unikátních WebP, licence, rozměry, kontrolní součty, čitelnost kapitol přes Java bookValidate s dekódováním médií v Pillow. Všech 504 otázek přiřazeno k oddílům. Rozsahy se počítají od nuly, překryvy a změna vstupu zastaví export. Kontrola přiřazení nenahrazuje věcné posouzení výkladu. Sedm rozsahů stran v TextbookPages odkazuje na existující kapitoly. Plány ani osobní data nejsou součástí knihy. Na zařízení zbývá vyzkoušet přechod z reálného plánu, zvětšení mapy, procvičení a návrat na záložku.
