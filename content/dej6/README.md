## Oprava importu v2 • fix/dej6-versions

Codex z c4020f7. Původní porovnání v1 proti sobě a test s prázdným katalogem neodhalily jiné bajty v1 v lokálním katalogu. APK 0.8.9.4 obsahuje jen pri/mekkysi. Generátor nyní čte jako druhý argument vydaný Dejepis-6-v1.zip místo adresáře WebP. Kontroluje shodu obsahu mimo verzi. V2 má SHA-256 ac166a5d7b49c1cccd71fcf9e68236674b6c11c4cda176d40936f5e0294e6cde. Další vydání musí vycházet z v2. Prošel JVM import v1 → v2 a opakování i s modelovou jinak serializovanou v1, bez resetu. Skutečný katalog telefonu není dostupný.

# Dějepis 6 • dej • první obrazové vydání

Codex, větev content/dej6 z e8c5de5e7c3b3be25808ab7b414d8a769d173462. Pouze content/dej6. Zdrojové učivo má 22 kapitol včetně samostatného opakování obdobi. Historický pilot je kvíz. V dostupných zálohách, přibaleném obsahu a evidenci vydání není starší obrazový balík books/dej. Při další změně vyjít z vydané v1, použít next_chapter a porovnat s v1. Návrat přes vlastní úplnou zálohu před importem.

Rozsah podle [ŠVP školy](https://www.zsnecin.cz/zakladni-skola/svp/) 5.2.7 včetně kontroly dodatků 1 až 3. Místní podklady tvoří snímky Nečína a Kamýka v zdroje.json a [údaje o žule](https://cs.wikipedia.org/wiki/Nečín). Modelové situace nepředstavují nálezy z obce.

## Obnova podkladů

Použij uložené WebP z vydání. Při ztrátě náhledů stáhni download ze zdroje.json, zkontroluj SHA-256 vstupu, v Pillow použij ImageOps.exif_transpose, RGB, thumbnail((1200,1200)) a WebP quality=84 method=5. Názvem je klíč zdroje. Zachovej autorství a licenci u každého snímku. Mapy a časová osa jsou vlastní CC0. Pro mapy.py použij v pracovní složce soubor coast z https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson s SHA-256 e874b27a51d146452be360cafb3cc50c86001074a67d534113e6534682f9826b.

Spusť sestav.py s Ucivo-6-0890.zip, adresářem WebP a novou cestou ZIP. Při odlišných bajtech generátor nepřepíše vydání. Soukromé vstupy ani ZIP nepatří do Git.

## Ověření

Dejepis-6-v1.zip SHA-256 0251d8b44f222776f534346ea8205f84b19ff9fa5dfe1f9a661eb0b8d955cf87
Manifest SHA-256 b3374e80aa334e2f99aa771e4e4eb0558f399446c25bee41e5e5a30ede394f5a

Prošly audit, check_upgrade pro opakovaný import, dekódování 29 WebP, licence, unikátnost, 610 ID otázek a cílových bloků. U prvních 21 kapitol kontrola pojmů prvních 25 otázek a textu prvních 15 odpovědí. Vazby dalších otázek vycházejí ze souvisejících vysvětlení zdrojové lekce. Cílená adaptace ci/check_upgrades.py pro dej v JVM prošla pro čistý i opakovaný import, konflikt stejné verze, 107 aliasů a obecná pravidla migrace. Bez staršího obrazového vydání, bez testu Android UI a bez sestavení APK.
