# Testovací 0.8.9.0

Codex, větev dev/candidate-14-20, základ 4db37cb. Beze změny ID aplikace, úložiště a klíčů. Návrat zdrojů přes výchozí commit. Neodinstalovávat aplikaci kvůli návratu ke starší verzi.

Po výběru chytré sady řadí Quiz dřívější chyby dopředu. Výběr, intervaly a kvóty se nemění. Upraven popis v nabídce obtížnosti přes ci/modular.py. ModulesTest kontroluje pořadí i zachování obsahu sady. Prošel tools/check-source.sh včetně 72 501 kombinací kvót, porovnání statistik, školního parseru a stran.

Plán ověření zahrnuje certifikát proti 0.8.8.2, migraci, týdenní plán a oddělený audit osmi předmětů. Soukromé učivo není součástí APK. Před vydáním vyžaduje kontrolu na telefonu a schválení vlastníka.

## Audit obsahu a sestavení importu

Z kořene použij Python 3 a soukromé cesty mimo Git. Vstupem je původní export pouze učiva s osmi předměty (ČJ, AJ, M, D, Z, Inf v1, Fy v3 a Př v4). Skript není slučovač libovolných exportů. Nezapisuje do vstupu. České rozšíření zahrnuje verze 2 a 3 i novou vazbu na četbu.

    python3 -B content/upgrade20.py /cesta/puvodni.zip /cesta/ucivo.zip
    python3 tools/audit-content.py /cesta/ucivo.zip /cesta/android.jar /cesta/json.jar --details --plans /cesta/plany

Generátor doplňuje do matematiky rovinnou geometrii, do angličtiny město, do dějepisu pravěk a písmo, do informatiky zdroje. Fyzika a přírodopis prošly kontrolou beze změny. Výsledek má 128 kapitol a 5 893 otázek. Oproti sadě s ČJ v3 přibylo 87 otázek. Kontrola všech 5 806 původních položek zachycuje shodu ID, kapitoly, zadání, možností, správného indexu i úrovně. Každá kapitola obsahuje všechny tři úrovně, některé samostatné úrovně mají méně než osm příkladů. Nejde o odbornou revizi každého zadání.

Na devíti unikátních PDF vyšlo ze 161 položek 110 přímých shod, 19 výběrů, 14 odkazů na předmět a 18 neaktivních. Původní export měl 83 přímých shod. Kontrola pokryla 117 rozsahů a 810 stran. Rezervy zůstávají u poslechu, rozporů strany s tématem a starších ochran před záměnou geometrie. U těchto úloh lze kapitolu zvolit ručně. Dvě knihy a 16 médií prošly beze změny. Všechny výsledky jsou lokální, soukromý ZIP se do CI nenahrává.

## Testovací APK

Zdroj 43030ab, workflow 81e1325, [běh 50446548681](https://github.com/bostikpet/Skolni-partak/actions/runs/50446548681). Kontrola balíčku, verze a otisku podpisu prošla. SHA-256 APK je `3cfb3d3f275047f8246411a0739cbd713c64d7781a5fcf513d1eab6ad96f3272`. Při předání použij Nastavení → Zálohy a přenos učiva → Obnovit zálohu / importovat učivo, režim pouze učivo. Nepoužívej úplnou obnovu. Novější data předmětů mají přednost.

## Výsledek cílených testů

- Sestavení 103001. V původním běhu prošel Android 15 (školní plán, archiv, odkazy, návrat do PDF, otočení a offline režim). Celý běh skončil chybou testovací pomůcky na staré verzi 0.8.8.2, kterou při přepisu čísla verze vyřadila ze seznamu moderních obrazovek.
- [Opravený běh Android 14](https://github.com/bostikpet/Skolni-partak/actions/runs/50447529674) na e23e2f5 použil totožné APK se stejným SHA-256. Prošly přechody 0.8.8.1 → 0.8.8.2 → 0.8.9.0, kontrola výsledků, textů, médií, učebnic, nastavení i archivních plánů. Kód pomůcek test-ui.py a test-import.py musí při budoucí přípravě zachovat obě čísla verzí ve výčtech. Jednorázový workflow pro opakování závisí na dočasném testovacím artefaktu. Zdroje učiva jsou v 0b933c5.
- Neproběhla plná matice vydání ani instalace soukromého balíčku na fyzickém zařízení. Na telefonu ověřit aktualizaci bez odinstalace, kontrolu počtu předmětů před importem, historii po importu, přechod z místního PDF a návrat, chytré procvičení po chybě a spuštění bez sítě. Verze 1.0 nebyla vydána.
