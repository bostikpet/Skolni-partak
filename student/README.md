# Náhledy kapitol od verze 0.8.7.2

Obrázek má povinné pole `id` v seznamu `media` uvnitř souboru kapitoly, např. `books/pri/mekkysi.json`. Každé ID musí být v kapitole jedinečné, má 1 až 100 znaků, začíná malým písmenem anglické abecedy nebo číslicí a může obsahovat i podtržítko nebo spojovník. Doporučený tvar pro nové fotografie je `pri_6_mekkysi_foto_001`. Při práci napříč kapitolami používáme předmět, ID kapitoly a ID obrázku společně. Starší ID neměňte. Jinému výukovému objektu přidělte nové ID.

- Blok výkladu s `type` nastaveným na `image` odkazuje na obrázek přes `mediaId`.
- Cesta v ZIPu je `books/media/<id>.webp`. Zachovejte rozměry, popis, zdroj, autora a licenci podle formátu balíčku. Při výměně souboru aktualizujte jeho SHA-256 a příslušné položky manifestu.
- Pro náhled použijte na úrovni kapitoly volitelný údaj `"coverMediaId": "photo_slimak"`. Musí odkazovat na fotografii s `kind` nastaveným na `photo`, kterou některý blok této kapitoly skutečně používá. Neplatný explicitní výběr se při importu ZIP odmítne.
- Bez tohoto pole se použije první fotografie v pořadí výkladu. Pokud není dostupná, zůstane znak předmětu. Schémata a ilustrace zůstávají uvnitř učiva.
- Při doplnění náhledu zvyšte `contentVersion` v manifestu a přepočítejte velikost a kontrolní součet souboru kapitoly. Zachovejte ID bloků kvůli záložkám a ID otázek kvůli statistice. Pro samotné doplnění fotografie není nutné vydávat nové APK.
