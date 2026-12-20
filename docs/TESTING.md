# Sestavení, testy a vydání

## Důkazy a reprodukce

[Úspěšný full/build #12](https://github.com/bostikpet/Skolni-partak/actions/runs/50092165709) trval 22 min 58 s. [Publikace](https://github.com/bostikpet/Skolni-partak/actions/runs/50101977053) proběhla odděleně. Testované SHA a tag viz [stav](DEVELOPMENT_STATUS.md). Předběžná verze 0.8.8.2, versionCode vychází jako 102012 z 102000 + GITHUB_RUN_NUMBER. Při novém vydání ověř číslo i v manifestu APK. minSdk 23, targetSdk 34, kompilace API 35. Minimum APK není zárukou dostupnosti všech funkcí.

Z kořene ověřené kopie s Pythonem 3, Bash, Gitem a JDK lze bez klíčů zkontrolovat extrakci a školní parser. Pracuj v dočasné složce.

```bash
set -eu
root=$(git rev-parse --show-toplevel)
d=$(mktemp -d)
cd "$d"
python3 "$root/student/extract.py"
bash -n base.sh
javac -encoding UTF-8 -d "$d" "$root/plans/School.java" "$root/plans/SchoolTest.java"
java -cp "$d" cz.skolnipartak.prototyp.SchoolTest
cd "$root"
```

Toto není kompletní sestavení. Pro lokální rekonstrukci v novém izolovaném adresáři vytvoř čtyři checkouty podle [architektury](ARCHITECTURE.md), zachovej skryté názvy a spusť přesné příkazy z prepare v [aktivním workflow](../.github/workflows/skolni-parallel.yml). Zkontroluj také síťové zdroje, staré releasy, Git blob kontroly a dostupnost SDK. Nikdy nespouštěj extrahovaný shell z nedůvěryhodné větve s produkčními tajemstvími. Vygenerované soubory necommituj.

## CI

GitHub Actions workflow_dispatch, Ubuntu 24.04. prepare je omezen na veřejný bostikpet/Skolni-partak a refs/heads/main. **Zakázku na vývojové větvi neověří spuštění proti main.** Přeskočená úloha není úspěšný test. Před sloučením ověř změny na izolované kopii a testovacím emulátoru s testovacím podpisem nebo domluv s vlastníkem samostatné bezpečné testovací prostředí. Pokud nutný test nelze provést, nech práci ve větvi a popiš blokaci. Nepřenášej ostrý podpis do forku. Následující příkazy jsou až pro oprávněného správce a schválenou verzi v main.

```bash
gh workflow run skolni-parallel.yml --ref main -f source=build -f mode=full
gh run list -w skolni-parallel.yml -L 5
# Dosaď ID podle události, času a přesného SHA
gh run view "$RUN_ID" --json headSha,status,conclusion,jobs
gh run watch "$RUN_ID" --exit-status
```

- source=baseline používá původní 0.8.7.6. source=build skládá aktuální zdroj. mode=quick spouští school a smoke. Pouze build + full může vytvořit vydatelný candidate.
- prepare sestaví jen jednou. Android SDK Build Tools 35.0.0, aapt2, javac se source/target 8, d8, zipalign, apksigner. Podpis čerpá z chráněných nastavení Actions. Nevypisuj je, negeneruj náhradní klíč. Shoda certifikátu, applicationId a vhodný versionCode jsou zásadní pro aktualizace.
- Staré APK se kontrolují přes SHA-256. old-tests.sh a následné generátory student, reader, media, plans, weekly a ci/*_tests.py připraví run-tests.sh. [split.py](../ci/split.py) kontroluje očekávaný seznam verzí, rozdělí práci do shards. kit.tar a výstupy testů mají nastavené uchování 3 dny. Kontroluj digest sady i APK.
- Čisté emulátory x86_64 google_apis s KVM. API 35 pro school, 34 pro ostatní. Navigation zahrnuje test-ui a návraty. Books znovu založí výsledky přes UI, ověří knihy, import, student a média. Třináct migračních skupin vychází z 0.8.6.2, 0.8.6.3, 0.8.7.1–9, 0.8.8.0–1. Kontrolují výchozí data, instalaci nové verze a stav po aktualizaci. **Skripty odinstalovávají a mažou data. Pouze jednorázový emulátor.**
- result vyhodnotí běh, candidate vydá tested-apk-ČÍSLO_POKUSU na 7 dní. Při selhání projdi konkrétní log a artefakty, odliš síť od chyby testu. Při změně kódu použij nový běh a SHA. Nevynechávej povinné kontroly.

## Podle druhu změny

| Rozsah | Co musí být doloženo |
|---|---|
| Dokumentace | Diff pouze očekávaných cest, odkazy, ukázky, porovnání tvrzení se zdroji, žádné citlivé údaje. APK znovu nesestavuj. |
| Obsah | JSON a manifest, ID, otisky, otázky, věcná revize, licence, testovací import přes starší obsah i čistě, přístup offline, návrat, chybný ZIP, opakovaný import, export a obnova. Použij stejné ověřené APK, pokud se nezměnil kód. |
| Kód a schéma | Příslušné dílčí testy, plná regrese, zachování historie, SmartReview, knih, médií, kotev, původních textových plánů a PDF, restart a přerušená obnova. Srovnej data před a po. |
| Telefon | Obě Zpět, zrušení bez uložení, dokončený test, otočení, dlouhý výklad, malé zobrazení, přiblížené PDF a stejná poloha po návratu, skutečná kontrola týdne včetně víkendu a režimu offline. |

## Publikace bez dalšího sestavení

[release-0882.yml](../.github/workflows/release-0882.yml) platí výhradně pro konkrétní historický běh. Další vydání vyžaduje samostatně schválenou přípravu. Zkontroluj stav success a přesnou shodu head_sha, ID a digest ZIP artefaktu, uvnitř ověř SHA APK, podpis a certifikát. Vytvoř předběžné vydání mířící na testované SHA, přilož stejné APK a .sha256, nepřepisuj existující tag. Po expiraci artefaktu nevydávej jiný build pod stejnou identitou. Při selhání zveřejnění nejprve ověř, zda tag či release už nevznikly.

Ověření vydané 0.8.8.2 v prázdné složce s SDK a gh

```bash
set -eu
cd "$(mktemp -d)"
gh release download test-v0882-50092165709-1 -R bostikpet/Skolni-partak -p 'Skolni-partak.apk*'
sha256sum -c Skolni-partak.apk.sha256
echo '2f3857dd7b3d3e739c69bf84d66ca572bcf9080c05a1ed0b118396b394337a93  Skolni-partak.apk' | sha256sum -c -
"$ANDROID_HOME/build-tools/35.0.0/apksigner" verify --verbose --print-certs Skolni-partak.apk
```

Veřejný otisk SHA-256 podpisového certifikátu podle kontroly vydání je `50698721fa7eebaa599eef87c8f2c44714047d435b333292d3e2a9eb53c80038`. Při neshodě zastav distribuci. Při regresi zachovej starý release, zálohuj aktuální stav, připrav opravnou verzi s vyšším kódem a stejným podpisem. Nevynucuj downgrade nebo odinstalaci.

## Fáze 0 • kontrola zdrojů před rozdělením aplikace

Codex, větev `dev/source-check`, základ dokumentace `97ee607`, referenční aplikace `6a483e2`. Změny pouze v tomto dokumentu a `tools/check-source.sh`. Žádná změna ID. Použij důvěryhodný úplný klon s historií, Linux, Bash, Git, Python 3, JDK 21 a GNU nástroje. Bez podpisových a přístupových údajů. [Referenční ZIP](https://github.com/bostikpet/Skolni-partak/releases/download/stable-v0861-49641881162-1/Skolni-partak-ucebnice-mekkysi-v3.zip) stačí získat jednou.

```bash
bash tools/check-source.sh /cesta/Skolni-partak-ucebnice-mekkysi-v3.zip "$ANDROID_HOME/platforms/android-35/android.jar" /cesta/android-json.jar
```

Skript použije tři historické stromy Git a aktuální pracovní soubory včetně lokálních úprav. V dočasném adresáři nahradí stažení lokální kopií, ponechá ověření ZIP a sestaví podklady podle pořadí záplat v prepare/build. Při změně workflow ověř také pořadí ve skriptu. Dočasný adresář po běhu odstraní.

Ověřeno proti čistému main. Všechny čtyři SHA-256 souhlasily, prošly kontroly opakování, médií, učebnice a SchoolTest. Prázdný vstup selhal na kontrole archivu podle očekávání. Při neshodě prověř rozdíly před změnou kontrolních součtů. Další krok je oddělit SmartReview a porovnat chování před a po změně. Kontrola nepokrývá sestavení APK, podpis ani běh na Androidu.

## Modulární větev od fáze 1

Třetí argument je [Android JSON pro JVM](https://repo.maven.apache.org/maven2/com/vaadin/external/google/android-json/0.0.20131108.vaadin1/android-json-0.0.20131108.vaadin1.jar). Skript ověří jeho SHA-256. Do APK se nepřidává. První kontrolní součet patří nyní souboru baseline-0882.sh před rozdělením. Potom skript kompiluje nový seznam zdrojů proti Android API 35 a spouští původní testy nad samostatnými třídami a ModulesTest. Jde o testy JVM, Android UI a správu souborů musí ověřit emulátor.

### Výsledky fází 1–7

- Aplikační commit `b806549` ověřil [běh 50358601948](https://github.com/bostikpet/Skolni-partak/actions/runs/50358601948) na samostatné větvi `test/modular-1-7` v commitu `53e0d6a`. Liší se pouze přidaným testovacím workflow. Větev s workflow neslučovat.
- Prošlo 16 skupin. Android API 35 ověřilo školní plány. API 34 ověřilo navigaci, učebnice včetně importu a médií a 13 aktualizací z verzí 0.8.6.2–3, 0.8.7.1–9 a 0.8.8.0–1. Příprava a souhrn také uspěly.
- Pro emulátory dostaly kopie předchozích APK a kandidát jediný dočasný testovací certifikát. Tento běh nedokládá kontinuitu vydávacího podpisu ani aktualizaci telefonu z vydané 0.8.8.2. Testovací APK neinstalovat přes uživatelskou verzi. Vydání neproběhlo.
- Místní kontrola navíc spouští BaselineTest proti metodám ze zmrazeného zdroje 0.8.8.2. Prošlo porovnání 600 otisků otázek, 1 515 kvót a tří stavů statistik včetně návratu hodin. Změny po běhu Androidu se týkají jen tohoto testu, místního skriptu a dokumentace.
- Další krok před integrací je kontrola změn vlastníkem nebo druhým vývojářem. Před vydáním ověřit aktualizaci ze skutečné 0.8.8.2 s odpovídajícím podpisem a vyšším versionCode na testovacím zařízení. Při návratu k původním zdrojům stačí použít základ c52a7eb v samostatném worktree.

## Kontrola obsahu a verze 0.8.8.2 ve fázích 8–13

Z kořene ověřené větve použij JDK 21, Linux, Python 3, Android SDK 35 a výše uvedený Android JSON pro JVM. Pracuj lokálně bez přístupových údajů. Volitelné PDF vyžadují pdftotext z Poppleru.

```bash
python3 tools/test_content_audit.py
python3 tools/audit-content.py "$EXPORT" "$ANDROID_HOME/platforms/android-35/android.jar" "$JSON_JAR" --details --plans "$SLOZKA_PDF"
```

EXPORT je cesta k místnímu exportu ZIP nebo k jednomu kompletnímu JSON předmětu. JSON_JAR je cesta k ověřované knihovně. Bez plánů vynech přepínač `--plans` i cestu ke složce. Vynecháním --details získáš souhrn bez ID kapitol. Kontrola nemění zdrojové soubory a neodesílá data. Ověřené JSON zpracuje v soukromé dočasné složce. Syntetické testy pokrývají změněná data, cestu mimo archiv, duplicitní klíč JSON, chybějící médium i platný vzorek.

Návratový kód 0 znamená úspěch technických kontrol nad zadaným rozsahem. Audit volá skutečný validátor Lessons a směrování TextbookPages. Samostatný předmět musí zachovat i kapitoly, na které směřují mapované stránky. Chybějící mapovaná kapitola může projít importem v aplikaci, ale zastaví tento přísnější audit. U knih se ověřují vybrané vazby, nikoli všechny podmínky importu. Varování o délce, obtížnosti, šablonách a původu zdroje vyžadují posouzení. Výsledky viz [audit učiva](CONTENT_AUDIT.md).

[Izolovaný běh 50375318127](https://github.com/bostikpet/Skolni-partak/actions/runs/50375318127) na `11b5cf3` prošel. Oproti kódu `10f0fcf` přidává pouze samostatné workflow na větvi test/content-8-13. Tuto testovací větev neslučovat. Běžely dvě cílené skupiny, nikoli všech 16 z předchozí fáze.

- API 34 vytvořilo syntetická data na 0.8.8.1 včetně staršího ručního plánu. Následovaly dvě instalace s ponecháním dat, nejprve vydaný balíček 0.8.8.2 a pak upravené sestavení s testovacím versionCode 102013. Název skupiny i opakovaná hláška starého skriptu uvádějí původní 0.8.8.1. Po obou krocích proběhl export a kontrola statistik, učebnic, médií, učiva, plánů a předvoleb. Před druhým porovnáním sloužil jako základ export z 0.8.8.2.
- U stažené 0.8.8.2 se ověřil SHA-256 a otisk vydávacího certifikátu. Pro instalaci na emulátor byly kopie podepsány společným jednorázovým certifikátem. Aktualizaci na fyzickém telefonu s vydávacím podpisem tento pokus neověřuje.
- API 35 ověřilo automatický archiv, duplicity, přechod týdne, nabídku kapitol, návrat do PDF a náhradní otevření předmětu. Edice a předpony ověřily samostatné testy JVM. Proběhlo i porovnání s původní logikou z fází 1–7 a odmítnutí chybného indexu odpovědi. GitHub upozornil na starší verze akcí pro Node 20 spouštěné na Node 24. Stávající workflow zůstávají beze změny.
