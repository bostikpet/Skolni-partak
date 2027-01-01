# Atlasový redesign – 0.9.6 (1. 1. 2027)

Vlastník schválil pouze grafický redesign; základ je ověřený 0.9.5 zdroj
8c6706352af00d42ad63182f47946e92c031e18d (0.9.5-R1 má stejný programový kód,
opravené soukromé učivo mimo Git). Větev design-096. Neřešit další chyby a
neslučovat do main. Neměnit ID, data, podpis, import, navigační logiku,
algoritmy, počty otázek ani skutečné učivo. Žádné zveřejnění APK.

- Autorské ilustrace vytvořené v konverzaci: Nečínská škola (atlasový styl),
  devět motivů, výřez školy pro spouštěcí ikonu. Offline aktiva bez textů,
  školních dokumentů či osobních údajů; WebP. Motivy jsou dekorativní,
  nikoli výuková média. Škola vychází z dodaného pohledu na budovu,
  nikoli z vložené fotografie. Nové předměty použijí existující symbol.
- Krémová / lesní zelená, čistá typografie, jedna hlavní hlavička, jemné karty.
  Domů: obrázek školy jen pro Nečín, jméno z profilu a ročník na jedné řádce.
  Výběr předmětů podle skutečného katalogu, adaptivní 1–3 sloupce.
  Základní akce předmětu viditelné nahoře; všechny stávající cesty zachovány.
  Čtečka, testy a výsledky používají společné prvky; stavové barvy zachovány.
- ci/design.py aplikuje prezentaci až po původní 0.9.5 logice a kontroluje
  přesné kotvy. app/ui/Widgets.java sdílí paletu a kresby; app/design/.
  Vlastní nepublikační CI pro tuto větev kopíruje stávající zdrojovou regresi
  a emulátorový scénář z 0.9.5 beze změny původních ochranných postupů.
- Lokálně ověřen přesný otisk baseline-0882.sh a průchod generátoru Activity;
  porovnání metod navigace, hodnocení, výběru otázek, importu a seeding PASS.
  Pro 0.9.6 přizpůsobena očekávaná verze a text ročníku v regresích.
- Zbývá kompilace, Android 14 s umělými daty, vizuální kontrola,
  soukromé zabalení totožného opraveného učiva R1 a podpis stejným interním
  certifikátem. Bez úspěšného ověření nenabízet instalační APK.

- První zdrojová regrese PASS (53061252873); emulátor 53061252857
  prošel importem, migrací, statistikami, zálohou a resetem, ale neprošel
  zobrazením dvou předmětů testovacího 7. ročníku. Opraveno měření řádku
  karet: počet sloupců omezen počtem předmětů, výška podle obsahu,
  neutrální výplň neúplného řádku a vypnuté zarovnávání účaří.
  Ověření opravy čeká na opakovanou regresi.
