# Přírodopis 6 • kniha v10

Codex, větev content/pri-v10 z 3d83dd2. Verze 9 pokrývala všechny kapitoly, ale samotné počty médií a otázek neodhalily heslovitý výklad. Při kontrole proto sleduj návaznost úvodní otázky, příkladu, obrázku, vysvětlení příčiny a samostatného závěru. Počet slov není cíl.

Základ tvoří ověřený ZIP v9. V souborech zaklady, zivocichove a priroda značí @ kapitolu, # čísla původních textových bloků pod nadpisem, = pojem, + rozšíření a ! shrnutí. Úpravy stávajících odstavců jsou v upravy.txt. Soubor uvahy.txt váže vlastní vysvětlení na skutečná ID otázek. Popisky rámečků vykresluje čtečka. Rozložení obrázků určuje PLACEMENT. Změny již vydané knihy vyžadují vyšší verzi.

    python3 -B content/pri6/sestav.py Prirodopis-6-v9.zip Ucivo-6-0890.zip Prirodopis-6-v10.zip
    python3 -B media/check_book_media.py pri Ucivo-6-0890.zip Prirodopis-6-v9.zip Prirodopis-6-v10.zip

Prošlo 19 kapitol včetně přísné kontroly Java bookCheckAnchors proti v9 a bookValidate s lokální kontrolou objektů. WebP ověřil Pillow. Shodné obrázky, ID otázek, mapování záložek a zachovaná ID bloků. Výklad měkkýšů a kroužkovců zůstal shodný. SHA-256 v10 je c6fbd22184399521f39465be13260418a5184206737aed0ca19e91d82579b4a0. Zdroj v9 zachovat, aplikace starší verzi přes novější neimportuje.
