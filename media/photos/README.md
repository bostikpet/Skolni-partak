# Přírodopis 6 • fotografie

Větev dev/pri-foto, základ 4ad5811, správce Codex. Každý snímek je samostatným dílem. Jména autorů, stránky originálů, rozsah úprav a odkazy na licence CC BY-SA 3.0 nebo 4.0 jsou v [credits.json](credits.json) pod názvem souboru bez přípony. WebP je šířeno pod stejnou licencí jako příslušný zdroj.

Měkkýši v4 a Kroužkovci v2 zachovávají bloky, identifikátory a otázky. Původní názvy process a v1 zůstávají kvůli kompatibilitě. Tři odborné obrázky anatomie se používají vedle fotografií. Snímek povrchu těla nedokládá vnitřní uspořádání orgánů.

Příkaz z kořene pro soukromý export 0890 s Měkkýši v3 a Kroužkovci v1

    python3 media/photos.py /cesta/Ucivo-6-0890.zip /cesta/Priroda-foto.zip

Výstup se importuje v Nastavení → Správa učebnic. Žádné soukromé soubory nepatří do Git. Pro nové sestavení použij tools/check-source.sh a ověř v APK shodu hashů, třídy odpovědí a změnu verze. Návrat zdrojů přes výchozí commit, sestup verze učebnice čtečka nepovoluje.

## Kontrola testovací sestavy 0.8.9.1

Zdroj 027c118, workflow ab6c927, [ověření verze a podpisu](https://github.com/bostikpet/Skolni-partak/actions/runs/50451066821). SHA-256 APK `bc119888c83d2b78b733c6a1dcb1bda2b876af59e6fe99e1e4b66761feb80629`. Prošel lokální check-source. Porovnání sestaveného APK s importem ověřilo shodu Měkkýšů v4 včetně všech 12 médií. Atlas používá 6 fotografií z této kapitoly. Porovnání obou kapitol s původním exportem ověřilo všech 104 bloků a vazby otázek. Ověřeno dekódování 16 obrázků WebP, rozměry, licence, kontrolní součty a 6 otázek atlasu včetně pořadí obrázků. Neproběhl test nové obrazovky na zařízení. Po importu zkontrolovat přiblížení snímků, výběr odpovědi a návrat na původní místo. Nejde o vydání na main.

## Zpětná kompatibilita přírodopisu

Codex, větev dev/pri-anchors ze 3c22d0d. Pro vstup s 12 kapitolami použij jednou nad původním ZIPem přírodopisu

    python3 media/pri_export.py vstup.zip Skolni-partak-ucebnice-mekkysi-v3.zip vystup.zip

Exportér zachová média, doplní chybějící uvod a přenese historické identifikátory testovacích prvoků ze vzoru měkkýšů v3. Pro záložku bez odpovídajícího obsahu je cílem úvod prvoků. Změněné kapitoly zvýší verzi o jedna. Lokálně prošel bookValidate a bookCheckAnchors z importéru na 12 kapitolách a kontrola 43 nezměněných WebP přes Pillow. Přesná data telefonu nebyla dostupná. Návrat zdrojů přes výchozí commit.

### Přírodopis v7

Codex, dev/pri-v7 z 62dd4aa. Za cestu výstupu lze přidat starší ZIPy knih. Exportér zachová bloky a aliasy po kapitolách, chybějící historická ID a cil odkáže na uvod. Verze všech kapitol odpovídá maximu vstupních verzí plus jedna.

    python3 media/pri_export.py Prirodopis-6-zalozky.zip Skolni-partak-ucebnice-mekkysi-v3.zip Prirodopis-6-v7.zip Prirodopis-6-final.zip Prirodopis-6-fotografie.zip Prirodopis-foto-6.zip

Lokálně prošly bookValidate a bookCheckAnchors pro všech 12 kapitol, kontrola 294 původních kotev, SHA-256 a shoda 43 WebP. Bez testu na telefonu. Návrat generátoru přes 62dd4aa, starší ZIPy ponechat. Importér nepovoluje snížení verze.

### Přírodopis v8

Codex, dev/pri-v8 z bc16c17. Stejný příkaz s v7 na vstupu a v8 na výstupu. Pro starou aplikaci export přidává sekce-01 až sekce-250 podle limitu bloků. Nové sestavení aplikace pro stejnou kapitolu pri dovolí i neznámou kotvu, kterou čtečka obnoví na začátku kapitoly. ZIP nemění kód instalované aplikace. Ověřeno na 12 kapitolách v obou kontrolách Java, včetně odmítnutí ztráty kotvy mimo pri v nové kontrole, a shoda 43 WebP. Bez testu zařízení. Návrat kódu přes bc16c17.

### Oprava importu v APK 0.8.9.2

Codex, dev/pri-0892 z 6341faf. ZIP v8 nemůže změnit kontrolu již instalované aplikace. Zahrnout opravu bookCheckAnchors do podepsaného APK, ověřit migraci pri včetně neznámých ID, zachování kontroly ostatních předmětů, verze a certifikátu. Bez změny datového formátu. Návrat zdrojů přes 6341faf.

Běh 50519348941 zastavila kontrola historického SHA před kompilací. Oprava se nyní aplikuje v ci/modular.py až po ověření původního zdroje a rozdělení modulů. Lokálně prošla kontrola shody metody a 36 scénářů bookMerge na 12 kapitolách (starší verze, konflikt stejné verze, novější verze s neznámou kotvou). Původní katalog zůstal nezměněný.

[Testovací vydání 0.8.9.2](https://github.com/bostikpet/Skolni-partak/releases/tag/test-v0892-50519496647-1) pochází ze zdroje 80b2f5e, workflow 9bc3ac9, běh 50519496647. Ověřen původní certifikát, versionCode 105002 a publikovaný SHA-256 bb92142f747c65a7cc482d9cc75a3e9ac8bea29d10e6aa261493749158ab4f36. Vydáno během 50519626155 bez další kompilace. Zbývá na telefonu aktualizovat bez odinstalace, zopakovat import v8, otevřít původní záložku a ověřit zachování pokroku. Při další chybě získat přesné hlášení a ID kapitoly. Main beze změny.

### Obrazový audit přírodopisu v9

Codex, content/pri-v9 ze vzdáleného e1015c9. Rozsah určuje seznam ID v ucivo/pri.json z Ucivo-6-0890.zip, nikoli neúplný seznam knih. U v8 chybí zivot, bunka, genetika, viry-bakterie, hlistice, rostliny a poznavani. Zkontrolováno 43 položek podle imageinfo na Commons a obrazového přehledu. Tři anatomická schémata mají přednost před další fotkou. Kontrolovat i soulad popisu s obrazem (klíště), zachování bloků, otázek a aliasů, platné titulní foto, unikátní objekty a import Java. Návrat zdrojů přes výchozí commit, ponechat v8.

Výsledek v9 pro čtečku 0.8.9.2. Všech 19 kapitol a vazby na 600 otázek, 58 fotografií a 5 ilustrací ve WebP. Původních 43 souborů zůstalo po bajtech stejných. Přibylo 18 fotografií a 2 ilustrace. U číslovaných historických sekcí nových kapitol se první sekce mapují na odstavce a ostatní na začátek. Původní bloky a záložky v8 zachovány. Dvě historické kapitoly mají původní sourcePackSHA256, aktuální ID otázek ověřena samostatně. Balíček nemění data kvízů.

Příčinou neúplnosti byla kontrola pouze uvnitř knihy. Platný manifest nezaručuje kompletní učivo. Pro další předměty s médii Commons spusť s Pillow v kořeni projektu

    python3 -B media/check_book_media.py pri Ucivo-6-0890.zip Prirodopis-6-v8.zip Prirodopis-6-v9.zip

Porovnej i viditelný znak v popisku se snímkem. Název souboru Ixodes.ricinus.searching.jpg neprokazuje čekání na vegetaci. Opraven popis klíštěte na kůži. Snímek směsi lišejníků nahrazen při výběru jednoznačným detailem dutohlávky, málo čitelný preparát kvasinek záběrem buněk s pupeny. Před exportem ověř přes Commons imageinfo autora, LicenseShortName, LicenseUrl a popis. Odkazy a autorství jsou v kapitolách. Kontrola souboru sama nepotvrzuje biologické určení ani aktuální stav zdrojové stránky.

Prošel audit ZIP, kontrola shody starých bloků a přísné Java bookValidate i bookCheckAnchors pro aktualizované kapitoly včetně historické varianty prvoků. Rozměry a dekódování ověřil Pillow. Na fyzickém telefonu netestováno. SHA-256 balíčku Prirodopis-6-v9.zip je 6edd471b123919cfbf9357ad7c638d5d22c22f50ea7eff3d9f66d5dd45d8bdc8. Další změny obsahu vydat s vyšší verzí.
