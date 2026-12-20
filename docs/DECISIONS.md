# Vývojová rozhodnutí

Historie shrnuje motivaci z dostupné konverzace a realizaci podle Git. Časové pořadí a úplné identifikátory jsou ve [stavu](DEVELOPMENT_STATUS.md).

| Rozhodnutí | Důvod a důsledek |
|---|---|
| Lokální učivo, importovatelné balíčky a samostatné zálohy | Výuka bez sítě, možnost doplnit obsah bez nového APK. Uchovat formáty i při změně rozhraní. |
| 0.8.7.1 b8227dd, stejné Zpět a pevná šipka | Dlouhý text nemá nutit ke skrolování. Uživatel preferuje systémová tlačítka. Krátký nedokončený test se neukládá. |
| 0.8.7.2–4 d047126, 96bde7b, bb9256a | Pro druhý stupeň jednoduché dlaždice, krémové pozadí, tmavě modrá a rezavá, omezení ovládání ve čtečce. Písmo do nastavení. Chybějící fotografie nevyžadují náhradní obrázek pro každou kapitolu. Stabilní ID umožňují pozdější doplnění. |
| 0.8.7.5–6 de310de, 8e71d86 | Volitelná kontrola webu. Ověřený školní plán se ukládá automaticky. Aktuálnost určuje rozsah výuky, protože později importovaný starý plán dříve vytlačoval správný týden. |
| 0914da0 a 0.8.7.7 | Dlouhá sestavení vedla k jedinému sestavení a paralelním ověřením stejného kandidáta. Ověření čtečky i na 320 dp. |
| 0.8.7.8–9 29bb7c6, c63cfa4 | Prostý extrahovaný text směšoval buňky i poznámky. Ponechat originální PDF, archiv v nastavení. Odebrat žákovi další vstup k pilotním kvízům. |
| 0.8.8.0 5d07d48, 4286467 | Klepnutí na zkratku místo odhadu každého slova. Omezení na daný předmět, bezpečný výběr a návrat do PDF. Bez OCR a samovolné tvorby kapitol. |
| 0.8.8.1 aaff7c6 | Duplicitní dějepis byl matoucí. Přesun přístupů pod zálohy zachoval historické výsledky. Bez nové učební sady se pilot nemá automaticky vydávat za nový dějepis. |
| 0.8.8.2 5d17d9d | Obsah plánu určuje škola. Ruční zakládání zatěžovalo rodiče. Zachovat PDF, archiv a dřívější záznamy. |
| Další rozvoj | Nezvětšovat aplikaci o nové funkce bez prokázané potřeby. Rozsah výkladu, rozložení otázek a vazby na učebnice řešit nejprve v obsahu. |
