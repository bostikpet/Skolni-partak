# Obrázky v učebnicích od 0.8.7.4

V Nastavení otevři Správu učebnic a zvol **Importovat učebnicový balíček**. Před aktualizací doporučujeme kompletní zálohu. Fotografie lze doplnit později. Rezervace je skrytá do instalace souboru.

Jeden ZIP aktualizuje jednu vestavěnou nebo již importovanou strukturovanou učebnici. Základní textový výklad musí nejdřív dostat učebnici s ID bloků. Identitu určuje předmět, kapitola a ID média. Například v učebnici Měkkýši má schéma sépie ID `pri/mekkysi/anatomy_sepie` a fotografie `pri/mekkysi/photo_sepie`. Ostatní skutečná ID viz [přehled verze 3](mekkysi.md).

## Příklad rezervace pro vestavěnou verzi 3

Do kořene ZIP patří manifest.json v UTF-8. Verze odpovídá číslu v katalogu učebnic, které se zobrazuje ve správě. Ukázku nepoužívej na telefonu bez koordinace s vydáním další verze učebnice.

```json
{
  "format":"skolni-partak-book","schema":3,"grade":6,
  "minReaderVersion":"0.8.7.4","subject":"pri","chapterId":"mekkysi",
  "baseVersion":3,"contentVersion":4,
  "reserve":[{"id":"photo_extra","after":"uvod","blockId":"extra_block"}],
  "media":[],"entries":[]
}
```

- `after` je existující ID bloku. `blockId` je nové jedinečné ID pro budoucí blok. Rezervace se ukládají do `mediaSlots` v JSON kapitoly. Doplněné bloky se vkládají bezprostředně za kotvu. Při shodné kotvě je poslední vložený nejvýše.
- Další ZIP má baseVersion 4, contentVersion 5 a prázdné reserve. Do media vlož metadata se stejným ID jako rezervace. U již existujícího obrázku použij jeho ID a přidej replacesSha256 s původním SHA-256. Podklady čerpej z aktuální učebnice nebo exportu učiva, kde books/catalog.json odkazuje přes hash na books/objects/.
- Metadata vyžadují id, kind (photo nebo reference), path (books/media/ID.webp), sha256, width, height, alt, credit, license, licenseUrl, source a changes. Licence může být CC0, CC BY 4.0, CC BY-SA 3.0 nebo CC BY-SA 4.0. Zdroj i odkaz na licenci musí být platné webové adresy. Ověř práva a uveď změny. Volitelné coverMediaId v manifestu vybere fotografii použitou v kapitole.
- Do ZIP vlož pouze manifest a nové soubory WebP. Ke každému přidej do entries objekt s path, bytes (počet bajtů) a sha256 (malá hexadecimální písmena). Všechna ID používají malá písmena a čísla, po prvním znaku také podtržítko nebo pomlčku. Maximálně 100 znaků.
- Čísla verzí musí být rostoucí a koordinovaná s plnými balíčky. Nová plná učebnice musí vycházet z aktuálních dat včetně rezervací, náhledů a médií. Při obnově celé starší zálohy se obnoví také tehdejší obrázky.
