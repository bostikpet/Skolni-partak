# Český jazyk 6, verze 2

Rozšíření pro konkrétní balíček ces v1 (schéma 2, 13 kapitol, 1 000 otázek).
Výběr témat vychází ze [ŠVP ZŠ Nečín](https://www.zsnecin.cz/zakladni-skola/svp/), s. 121–123, a devíti týdenních plánů. Bez ověřeného vydání učebnice nejsou přiřazena čísla stran. Ukázky a diktáty jsou vlastní. Volné odpovědi, přednes a psaní do sešitu vyžadují vlastní kontrolu nebo zpětnou vazbu učitele.

## Sestavení

Z kořene projektu spusť s Pythonem 3 a vlastními cestami mimo repozitář

    python3 content/ces6/build.py /cesta/export.zip /cesta/Cestina-6-v2.json

Vstupem může být i samotný JSON češtiny v1. Cílový soubor musí být nový. Do aplikace importuj přímo výsledný JSON přes Nastavení. Soukromé vstupy ani výsledný balíček nevkládej do Gitu.

V lessons.txt začíná kapitola řádkem ## identifikátor|název|klíčová slova. Prázdné údaje ponechají původní hodnoty. Odstavce doplňují výklad. Otázka má tvar obtížnost|zadání|správná volba|chybná volba|chybná volba|zdůvodnění. Šablona @zadání s _|a|b|c platí pro následné příklady jako 2b|příklad|zdůvodnění. Změna zadání nových otázek změní jejich ID.

## Ověření

- 31 kapitol, 1 270 různých zadání, obtížnosti 371 / 740 / 159. Každá kapitola má všechny tři úrovně.
- Lokálně prošel tools/audit-content.py s validátorem aplikace. Lessons.sFingerprint souhlasí u všech 1 000 původních ID. Quiz.dSelect vybral 8 i 10 různých otázek z každé kapitoly ve smíšeném režimu.
- Z 39 řádků plánů vedlo 18 na jedinou kapitolu, 10 mělo více shod, 7 zůstalo na předmětu a 4 byly neaktivní. Výsledek platí pro vývojovou větev. Na telefonu zbývá ověřit import a návaznost historie.
