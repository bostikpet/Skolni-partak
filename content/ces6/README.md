# Český jazyk 6, verze 3

Rozšíření pro konkrétní balíček ces v1 (schéma 2, 13 kapitol, 1 000 otázek).
Výběr témat vychází ze [ŠVP ZŠ Nečín](https://www.zsnecin.cz/zakladni-skola/svp/), s. 121–123, a devíti týdenních plánů. Strany v pages.txt vycházejí z obsahů SPN 80-7235-331-4 a Fraus 80-7238-248-9. Konce rozsahů jsou odvozené od následujících témat. Poslední oddíl SPN má jen ověřený začátek. Ukázky a diktáty jsou vlastní. Volné odpovědi, přednes a psaní do sešitu vyžadují vlastní kontrolu nebo zpětnou vazbu učitele.

## Sestavení

Z kořene projektu spusť s Pythonem 3 a vlastními cestami mimo repozitář

    python3 content/ces6/build.py /cesta/export.zip /cesta/Cestina-6-v3.json

Vstupem může být i samotný JSON češtiny v1. Cílový soubor musí být nový. Do aplikace importuj přímo výsledný JSON přes Nastavení. Soukromé vstupy ani výsledný balíček nevkládej do Gitu.

V lessons.txt začíná kapitola řádkem ## identifikátor|název|klíčová slova. Prázdné údaje ponechají původní hodnoty. Odstavce doplňují výklad. Otázka má tvar obtížnost|zadání|správná volba|chybná volba|chybná volba|zdůvodnění. Šablona @zadání s _|a|b|c platí pro následné příklady jako 2b|příklad|zdůvodnění. Změna zadání nových otázek změní jejich ID.

## Ověření

- 34 kapitol, 1 306 různých zadání, obtížnosti 380 / 755 / 171. Každá kapitola má všechny tři úrovně.
- Lokálně prošel tools/audit-content.py s validátorem aplikace. Lessons.sFingerprint souhlasí u všech 1 270 ID z v2. Quiz.dSelect vybral 8 i 10 různých otázek z každé kapitoly ve smíšeném režimu.
- Z 39 řádků plánů vedlo 20 na jedinou kapitolu, 12 mělo více shod, 3 zůstalo na předmětu a 4 byly neaktivní. Výsledek platí pro vývojovou větev. Na telefonu zbývá ověřit import a návaznost historie.

## Integrace

Základ a94933f, větev content/ces-6-v3, správce změny Codex. Generátor nad původní v1 vytváří celý balíček ces v3 včetně v2. Přibyly projev, media a citba. Import zobrazí odkazy ve výkladech. Automatické rozlišení učebnice a čítanky podle stránky potřebuje také změnu app/logic/TextbookPages.java. PageTest a ContentAudit ověřily odlišení knih a 368 kombinací knihy a strany ve 32 rozsazích. Při změnách udržuj tabulku v souladu s pages.txt. Návrat zdrojů je možný použitím větve content/ces-6-v2 bez změn soukromých dat.
