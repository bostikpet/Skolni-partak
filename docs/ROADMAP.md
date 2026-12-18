# Další postup

Jde o návrh pořadí, nikoliv souhlas s nasazením. Odděl větev aplikace a práci na obsahu. Bez důvodu nezaváděj další služby ani nový repozitář.

## Stabilizace před 1.0

1. Na zařízení se soukromou ověřenou zálohou zkontrolovat denní synchronizaci v reálném školním týdnu a návraty z PDF. Zaznamenat verzi Androidu, orientaci, přiblížení, očekávání a skutečnost bez osobních údajů.
2. Vyhodnotit známé chyby z DEVELOPMENT_STATUS, zejména neplatnou radu na API pod 35. Před dalším školním rokem rozhodnout o profilu školy. Každou opravu pokrýt regresním testem. Bez souhlasu neměnit podporované ročníky ani formát.
3. Po úplné kontrole aktualizace, obnovení zálohy, výkonu a testů na zařízení předložit rozhodnutí o 1.0. Zachovat poslední ověřenou verzi i zdroje. Stabilní vydání zatím není potvrzené.

## Samostatná obsahová práce

| Fáze | Doložit před pokračováním |
|---|---|
| 0 | Stav repozitáře, verze, otisky, soukromá záloha a možnost návratu. |
| 1 | Audit čtečky, limitů, dat, importů, historie a exportu. Oddělit změny vyžadující APK. |
| 2 | Z čerstvého exportu bez osobních výsledků počty a obsahové mezery všech osmi předmětů. Oddělit texty od rozšířených knih, zkontrolovat opakované šablony. Fáze 0–2 jsou pouze analýza. |
| 3 | Porovnat skutečně platný RVP, ŠVP školy, dostupná vydání učebnic a týdny. Každé téma označit vyhovuje, doplnit, přepracovat, chybí nebo ověřit. |
| 4 | Předložit registr ID, mapu starých témat, zdrojový formát a převod do existujícího formátu. Soukromé podklady oddělit od distribuce. |
| 5 | Schválit ukázku předpon s-/se-, z-/ze-, vz-/vze-, včetně rozdílu proti předložkám, příkladů a vysvětlení. Cíl 40–60 různých otázek podle přínosu. |
| 6 | Ověřit kompletní český balíček na emulátoru včetně historie, offline výuky, chybného importu, původních témat, PDF a obnovy. |
| 7–8 | Po přijetí pilotu rozšířit češtinu po celcích, poté matematiku, angličtinu, dějepis, přírodopis, fyziku, zeměpis a informatiku podle priorit školy. |
| 9 | Porovnat čas spuštění, načtení, generování testu, paměť a velikost záloh pro 10/15/20 tisíc otázek souhrnně napříč předměty. Zahrnout nedostatek místa. |
| 10 | Verzované balíčky, licence, otisky, protokoly, omezení, popis instalace a bezpečný návrat. |

Orientační výhled 300–400 témat, 150–250 tisíc slov a 12–16 tisíc otázek napříč šestou třídou není kvóta. Přednost má správnost a skutečná potřeba školy. Fotografie obsahů učebnic, ověřené vazby na stránky, automatické OCR v telefonu a více ročníků jsou různé budoucí možnosti. Implementace OCR ani rozšíření na 7.–9. třídu nebyly zadány.
