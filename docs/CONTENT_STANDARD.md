# Učivo a otázky

## Tři různé importy

| Vstup v Nastavení | Účel | Kontrolní místo v generovaném Java kódu |
|---|---|---|
| Importovat učivo ze souboru | JSON jednoho celého předmětu | uValidate, uWords, uId, uTextOnlyQuestion |
| Správa učebnic | ZIP skolni-partak-book pro strukturované výklady nebo změny médií | bookInstall, bookValidate, mediaUpdate |
| Zálohy a přenos učiva | ZIP skolni-partak-backup, export obsahu nebo obnova | bVerify, bManifest, bRollback |

### Textový předmět

UTF-8, limit 16 MiB. Minimální ilustrační vzorek pro izolovaný test, nepoužívat jako aktualizaci českého jazyka.

```json
{
  "schema": 2, "grade": 6, "version": 1, "subject": "ces",
  "title": "Český jazyk", "source": "Vlastní ukázka",
  "chapters": [{
    "id": "ukazka-predpony", "title": "Předpony s-, z-, vz-",
    "keywords": ["předpony", "psaní předpon"],
    "lesson": ["Pohyb z povrchu pryč často vyjadřuje předpona s-. Například setřít prach ze stolu."],
    "questions": [{
      "id": "ukazka-predpony-q001", "difficulty": 1,
      "question": "Jak napíšeš pokyn k odstranění prachu ze stolu?",
      "options": ["Setři prach.", "Zetři prach."], "correct": 0,
      "keywords": ["předpony"],
      "explanation": "Prach odstraňuješ z povrchu stolu. Píšeme setři."
    }]
  }]
}
```

- Předměty ces, mat, ang, dej, fyz, pri, zem, inf. grade 6 je pevný. version je kladné celé číslo. Název do 150 znaků, zdroj do 2000.
- 1–500 kapitol, každá má vlastní id, title do 150 znaků, lesson s 1–100 texty po nejvýše 12 000 znacích a alespoň jednu otázku. Nejvýše 6 000 otázek celkem na předmět.
- ID odpovídají `[a-z0-9][a-z0-9_-]{0,99}`. Unikátní ID kapitol a samostatně unikátní ID otázek napříč celým předmětem. Kapitola i otázka mají 1–100 keywords do 120 znaků a volitelně nejvýše 50 různých conceptIds.
- question do 1000 znaků, explanation do 3000, difficulty 1–3, options 2–5 různých textů do 600 znaků, correct je celočíselný index od nuly. Kontroluj i rozdíly jen ve velikosti písmen. questionType chybí nebo je text. Import nepřijme kořenové media, lessonMedia kapitoly ani promptMediaId či optionMediaIds otázky. Podpora v jiných částech čtečky není povolením je sem přidat.

### Učebnice a média

ZIP obsahuje manifest.json s format skolni-partak-book, grade 6, minReaderVersion, schema a polem entries s path, bytes, sha256. Schéma 1 popisuje jednu kapitolu, 2 pole chapters, 3 aktualizaci médií. Pro plnou kapitolu použij subject, chapterId, contentVersion a `books/<subject>/<chapterId>.json`. Vnitřní kapitola má vlastní schema 1. Musí odpovídat klíči předmětu a kapitoly. Cílem je výklad existující kapitoly. Otázky udržuj v předmětovém balíčku.

Každý z 1–250 bloků blocks má stabilní id a type. Textové typy heading, paragraph, definition, extra, summary mají text do 12 000 znaků. Volitelné emphasis nanejvýš 30 řetězců do 150 znaků. image odkazuje přes mediaId na media. Objekt má limit 2 MiB, samotný JSON kapitoly 1 MiB a pole media nejvýše 150 položek. Zkontroluj i další podmínky bookValidate. Pro vzor použij generované test-book.py a test-media.py. Zachovej původní bloky a rezervace. Nezaměňuj pořadí ID a pořadí zobrazení.

Obrázky mají identitu předmět/kapitola/id. [Obálka](../student/README.md) a [aktualizace médií](../media/README.md) popisují vazby mediaSlots, after, blockId, baseVersion, replacesSha256, WebP, rozměry, zdroj, změny a licence. Neměň význam existujícího ID. U fotografie ověř licenci i právo distribuce. Bez souboru ponech rezervaci skrytou. Nevkládej neověřenou ilustraci do testu.

### Export a obnova

Manifest formátu skolni-partak-backup má při exportu schema 2, app, appVersion, createdAt, mode a objekt entries podle cesty s bytes a sha256. Staré schema 1 nemá učebnice. Ověř kompatibilitu při obnově. Obsahuje ucivo/ID.json, books/catalog.json a books/objects/HASH. Režim content je pro učivo. content-plans přidá plany/ADRESÁŘ/plan.json a případné original.pdf. full přidá i nastaveni.json a nahrazuje stav. Souhlas se synchronizací a nepotvrzené návrhy jsou místní. Hranice B_TOTAL je 512 MiB, B_MAX_ENTRIES 6000 včetně manifestu, manifest do 1 MiB. Kontroluj velikost po rozbalení, duplicity, nepovolené cesty, integritu a vazby. SHA-256 není důkaz autorství.

## Pravidla zachování historie

1. Vycházej z posledního úplného ověřeného exportu, zaznamenej verze a hash. Před změnou soukromě vytvoř a ověř plnou zálohu. Import JSON nahrazuje předmět. Vždy zahrň i nezměněné kapitoly. U přenosového ZIP bez full starší obsah přeskoč, stejná verze s odlišným obsahem je konflikt. Pro změnu zvyš správnou verzi.
2. Zachovej ID a význam. sFingerprint počítá SHA-256 ze serializovaného pole zadání, uspořádaných možností a správného indexu, u médií také typu a relevantních ID. **I oprava textu nebo změna pořadí odpovědí se stejným ID může zneplatnit návaznost statistiky.** Při rozdílu se starý záznam nemusí započítat a při novém výsledku se mohou založit nové čítače. Vysvětlení a obtížnost v textovém otisku nejsou. Před přesunem porovnej chapterId, historii a záložky.
3. Pro jiný význam založ nové ID. Při dělení kapitoly vytvoř mapu staré → nové, seznam vyřazených položek a plán migrace. Automatická migrace není zaručena. Testuj na kopii, při ztrátě vazeb zastav vydání. Pro návrat použij ověřenou zálohu na kompatibilní verzi, předem chraň i novější výsledky.

## Redakční postup pro další obsah

Ověř platný RVP, konkrétní ŠVP, vydání učebnice a skutečný plán školy. Eviduj zdroj, datum, stav ověření, alternativní názvy a vazbu na očekávaný výstup v pracovních datech. Čísla stran jen s identifikací vydání. Nepodporovaná metadata nech mimo ZIP. Bez podkladů označ návrh. Piš vlastní srozumitelný výklad pro věk žáka, vysvětli pojmy, uveď řešený příklad, výjimky, běžné chyby a shrnutí. Odděl rozšíření. Používej krátké odstavce.

Ke každé otázce dohledatelný výklad, právě jedna správná možnost, věrohodné omyly a konkrétní vysvětlení. Přepočítej příklady, ověř možné jazykové varianty, faktickou správnost, významové duplicity, opakované šablony a nápovědy délkou odpovědi. Náhodné přípony „x“ vyřaď po revizi dopadu na historii. Automatická kontrola formátu nenahrazuje pedagogickou revizi. Před distribucí sepiš rozdíly, minimální verzi, velikost, otisk, výsledky testů a postup návratu.

## Pravidla po auditu pro šestou třídu

Výchozí větev pro tyto změny je dev/content-8-13. [Výsledky, edice a testy](CONTENT_AUDIT.md) popisují použitý vzorek. Aplikace dál čte stávající schémata. Následující pravidla jsou redakční kontrola.

1. Pro nové téma nejprve ověř ročník, předmět, očekávaný výstup a zdroj. Obsah knihy určuje pořadí a stránky. Pokrytí platného ŠVP a RVP se posuzuje zvlášť. Žádné automatické doplňování neověřených faktů.
2. Klíčem textové kapitoly je předmět a její trvalé ID. Otázka má vlastní ID jedinečné napříč předmětem. Významově jiná otázka dostane nové ID. Při opravách porovnej původní otisky otázky, uspořádaných odpovědí a klíče. Změna otisku ovlivní použití starších statistik. Nepřesouvej potichu otázky mezi kapitolami.
3. Doplň vlastní vysvětlení, vyřešený příklad, častou chybu a kontrolní otázku. Odděl rozdílné cíle, např. předpony a pravopis i/y. Výklad musí stačit k vyřešení všech otázek. Krátký text pod 100 slov je podnět k revizi. U kapitoly se strukturovanou učebnicí prověř i její bloky.
4. Obtížnost 1 ověřuje porozumění základnímu pojmu, 2 jeho použití, 3 samostatný přenos nebo zdůvodnění. U každé položky má být jediná obhajitelná správná volba a vysvětlení postupu. Ověř distraktory, jazyk a zdroje. Číselné obměny stejného příkladu nerozšiřují pokrytí učiva. Počet otázek sám o sobě nestačí.
5. U mapování zaznamenej ISBN, předmět, interval včetně krajních stran, existující ID a kontrolní slovo z názvu. Při nové edici nejprve porovnej stránkování. Změna tabulky TextbookPages zatím vyžaduje sestavení aplikace. Text a otázky ve stávajícím formátu lze dál aktualizovat samostatným importem.
6. Před importem spusť audit a ověř změny proti předchozí verzi. Samostatný JSON musí obsahovat celý předmět včetně zachovávaných kapitol. U aktualizací proveď test importu, čtení, kvízu, statistik a obnovy. U nových vazeb testuj i chybné ročníky, nejednoznačné stránky, vrácení do PDF a chybějící kapitoly. Nezveřejňuj soukromé zdroje ani přepisy poznámek z fotografií.
