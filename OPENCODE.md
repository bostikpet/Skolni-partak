# Školní parťák z Androidu

**[Zadat úkol](https://github.com/bostikpet/Skolni-partak/edit/setup/opencode-smoke/UKOL.txt)** · [Běhy](https://github.com/bostikpet/Skolni-partak/actions?query=branch%3Asetup%2Fopencode-smoke) · [Větve](https://github.com/bostikpet/Skolni-partak/branches/all) · [Předání](docs/HANDOVER.md)

Veřejná zkušební větev setup/opencode-smoke. Telefon potřebuje jen prohlížeč, internet a přihlášení vlastníka do GitHubu. Běh po odeslání pokračuje i se zavřenou stránkou. Na telefonu se neinstaluje OpenCode, model ani klíč. Vše včetně úkolů, výsledků a historie commitů je veřejné. Nepiš sem osobní údaje, fotografie, zálohy ani přístupové údaje.

## Zadání

1. V Android Chrome otevři odkaz **Zadat úkol**. Pokud se otevře aplikace GitHub bez editoru, otevři odkaz v nové kartě prohlížeče, případně v nabídce Chrome zapni web pro počítač. [Alternativně soubor a ikona tužky](https://github.com/bostikpet/Skolni-partak/blob/setup/opencode-smoke/UKOL.txt). Zkontroluj větev setup/opencode-smoke.
2. Vyměň celý obsah UKOL.txt. První řádek musí být přesně **ANALYZA** (výsledek pouze v souhrnu) nebo **DOKUMENT** (navíc samostatná větev s návrhem). Pod něj napiš úkol. Volitelné řádky SOUBOR doplní konkrétní zdroj. Skript načte celé AGENTS.md a všech osm dokumentů docs. Model dostane celé pokyny, z každého dokumentu nadpis a výňatek podle slov dotazu, SHA, seznam změněných cest proti main a vybrané přílohy. Zbytek repozitáře model samostatně neprochází.
3. Vyber **Commit changes** a potvrď přímo do **setup/opencode-smoke**. Nepoužívej main, novou větev ani PR pro samotné zadání. Změna musí mít jiný obsah. Pro opakování přidej třeba datum. Nepoužívej komentář /oc.
4. Klepni na **Běhy** a nejnovější **OpenCode mobil**. Otevři Summary → analyze. Výsledek návrhu je v souhrnu, ne v textu jednotlivých příkazů. U DOKUMENT se po úspěchu druhé úlohy objeví odkaz na nový reports/report-…md. Kontroluj obě úlohy. Šedý přeskočený document je u ANALYZA v pořádku. Červený analyze znamená, že výsledek není ověřený.
5. Dokud běží první úkol, nezadávej další. GitHub může nahradit čekající běh novějším. Zastavení přes nabídku běhu → Cancel workflow. Při zrušení v okamžiku zápisu zkontroluj seznam větví. Již vytvořený dokument se automaticky nevrací zpět.

### Příklad úkolu pro vývoj

```text
ANALYZA
SOUBOR weekly/links/Follow.inc
Jak se uloží návrat z kapitoly do PDF? Najdi riziko, uveď metodu a navrhni dva testy. Neměň aplikaci.
```

Pro trvalé předání použij místo ANALYZA první řádek DOKUMENT. Zadej třeba „Navrhni malou opravu a uveď soubor, předpoklady, konkrétní diff, rizika, testy a další krok. Nic nevydávej.“ Model je malý, může zaměnit názvy i verze. Neprovádí libovolné operace v repozitáři. Návrh kódu je text ke kontrole, nikoli nasazená úprava.

Vstup je omezen na 2400 bajtů UTF-8. Nejvýše 3 přílohy z navigation, student, reader, plans, weekly, media nebo ci s koncovkou inc, java, py, md nebo sh. Limit jednotlivého podkladu 24 000 bajtů a společný limit 15 500 po výběru výňatků. Při překročení úkol zúžit. Zdroj je HEAD zkušební větve v okamžiku commitu, nikoli automatická synchronizace s main. Při posunu main požádej správce nejdřív o revizi základu. Vždy porovnej SHA v běhu.

## Schválení, souběh a předání jinému agentovi

- Automat nepřijímá úkoly z Issues, komentářů, cizích PR, forků ani textů commitů. Automaticky nic neslučuje a nevydává APK. Samotné otevření nebo schválení výsledku nic v aplikaci nemění.
- Jeden úkol přiděl jednomu agentovi. Eviduj na GitHubu vlastníka, číslo běhu, základní SHA, rozsah cest a rezervovaná ID. Pro delší práci lze použít ručně vedený [Issue](https://github.com/bostikpet/Skolni-partak/issues), který tento automat nečte. Nezadávej stejný úkol současně oběma nástrojům.
- Při předání zapiš do Issue nebo popisu PR stav hotovo / rozpracováno / blokováno, odkazy na dokument i commity, rozhodnutí a důvod, provedené a chybějící testy, rizika a další krok. Neprohlašuj návrh za test. Zpracovatel ověří skutečný diff proti současnému main, přečte [AGENTS.md](AGENTS.md), docs a ověří údaje modelu.
- Uložení návrhu samo o sobě nepotřebuje sloučení. K revizi porovnej opencode/report-… se setup/opencode-smoke ve stejném výchozím stavu. **Nikdy neslučuj celou setup nebo report větev do main.** Pro schválenou úpravu založ čistou větev z aktuálního main. Přenes jen zkontrolované soubory. V [Pull requests](https://github.com/bostikpet/Skolni-partak/pulls) projdi Files changed, Commits, výsledky testů a vyžádej kontrolu další osobou. GitHub nedovoluje schválit vlastní PR jako nezávislý reviewer. O sloučení rozhoduje vlastník zvlášť. Stávající Android CI je vázané na main, přeskočená kontrola v PR nic nedokazuje. Viz [testy](docs/TESTING.md).
- Návrat ke Codexu nebo jinému nástroji vyžaduje jen přestat měnit UKOL.txt, případně zrušit běh a předat odkaz na návrh, SHA, [předání](docs/HANDOVER.md) a pracovní stav. Integraci odstraňuj jen po kontrole v této větvi. Nepotřebuješ měnit klíče, aplikaci ani konektory.

## Technika a náklady

- [OpenCode 2](https://opencode.ai/docs/) podporuje instalační skript v2, npm balíček @opencode/cli, Homebrew, další správce balíčků, binárky, desktop a Docker. [V1](https://opencode.ai/v1/docs/) používá např. opencode-ai. [Migrace](https://opencode.ai/docs/migrate-v1/) popisuje změny pluginů, serverového API, klientů a přechod nastavení terminálu na cli.json. Obě CLI používají stejné jméno. Nekombinovat dvě globální instalace. [Web a mobilní párování](https://opencode.ai/docs/cli/web/) vyžadují běžící službu. Zde se používá [neinteraktivní run --standalone](https://opencode.ai/docs/cli/commands/) na dočasném stroji.
- [Oficiální GitHub integrace V1](https://opencode.ai/v1/docs/github/) používá /oc či /opencode, obvykle GitHub App a výměnu OIDC, případně vlastní GitHub token. Podle [GitHub Events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows) potřebují issues, issue_comment i workflow_dispatch definici ve výchozí větvi. Proto používáme push upraveného souboru v izolované větvi. Instalace OpenCode Agent není pro tuto cestu potřeba. Přístup k aplikacím lze osobně zkontrolovat v [nastavení GitHub Apps](https://github.com/settings/installations).
- [Bezplatné modely Console](https://opencode.ai/docs/console/models/) jsou časově omezené a mohou mít různé podmínky zpracování dat. V testu vybraný DeepSeek V4.1 Flash Free vrátil HTTP 429. Pevnou garantovanou kvótu jsme neověřili. Nepřidávej placený účet, automatické dobíjení ani API klíč. Workflow tuto službu nepoužívá.
- Použit je OpenCode CLI 2.6.3, [llama.cpp b13435](https://github.com/ggml-org/llama.cpp/releases/tag/b13435) a [Qwen3-4B-Instruct-2507 Q4_K_M](https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/tree/a06e946bb6b655725eafa393f4a9745d460374c9) na CPU. Každý běh stahuje zhruba 2,5 GB vah na runner, mimo datové připojení telefonu. Verze, revize a kontrolní součty viz [.mobile/install.sh](.mobile/install.sh). Inference běží pouze přes localhost na stroji GitHubu. [Nastavení lokálního modelu](https://opencode.ai/docs/models/) a [oprávnění](https://opencode.ai/docs/permissions/). Není žádný přechod na hostovaný model.
- [Ceník GitHub Actions](https://docs.github.com/en/billing/concepts/product-billing/github-actions) uvádí standardní hostované běhy veřejného repozitáře zdarma. Očekávaný přírůstek za běh je 0 Kč za model i standardní runner. Žádné placené API, vlastní server, placený větší runner, účtovaný artefakt ani cache modelu. Skutečné vyúčtování účtu a případná data operátora nejsou součástí tohoto odhadu. Pro soukromý repozitář se analýza záměrně nespustí.

## Zabezpečení a limity pro správce

[Workflow](.github/workflows/opencode-mobile.yml) má jediný trigger push pro uvedenou větev a UKOL.txt. Podmínka před přidělením stroje ověřuje repozitář, veřejnost, větev, číselné ID vlastníka a jméno spouštějícího i opakujícího uživatele. Při převodu vlastnictví zastav a uprav ochrany až po kontrole. Samotný push jiného uživatele může vytvořit záznam s přeskočenou úlohou. Kdo může přepsat workflow, může změnit i ochrany. Omez správcovský zápis, neschvaluj cizí změny workflow, nástrojů a zadání bez čtení diffu. Izolace se týká této integrace, ne oprávnění všech nainstalovaných GitHub Apps. Osobně zkontroluj rozsah instalací a případně odeber nepoužívaná oprávnění.

- analyze má pouze contents: read, checkout neukládá přihlašovací údaje. Soubory se načítají ze stromu commitu přes git show. Model dostává text, nástroje jsou zakázané. Po stažení ověřených závislostí běží procesy v odděleném síťovém prostoru s loopbackem, vyčištěným prostředím a zákazem zvýšení oprávnění. Bez secrets, bez OIDC, bez podpisu a sestavení. Je to ochrana proti pokynům v textu, nikoli sandbox pro provádění libovolného cizího kódu. Model může navzdory instrukcím vygenerovat chybný nebo závadný návrh.
- document běží na jiném stroji pouze při režimu DOKUMENT. Nepouští checkout, OpenCode ani shell vytvořený modelem. Používá krátkodobý GITHUB_TOKEN s contents: write. GitHub neumí toto oprávnění omezit jen na jediný soubor. Pevný kód kontroluje aktuálnost větve a vytváří novou větev opencode/report-ID-POKUS a jediný textový dokument. Obsah přichází jako data v Base64 a je HTML escapovaný. Zápis do main, PR, tag, release ani volání sestavovacího workflow nejsou součástí tohoto postupu. Při chybě mezi založením větve a uložením může zůstat prázdná větev.
- Jedna analýza najednou, bez automatického rušení běžící úlohy. Zápisy používají různé větve. Rozpočet analyze 26 minut včetně 7 minut pro instalaci, document 3 minuty. Součet 29 minut výpočetního času podle timeoutů. GitHub neumožňuje garantovat konec do 30 minut včetně čekání ve frontě. Vnitřní limit CLI je přibližně 1120 s, s kontrolou po 40 s a dřívějším ukončením při nedostupném modelu. Po běhu se vypne místní server a uklidí dočasné soubory, hostovaný runner je jednorázový.
- Při selhání stažení nebo 429 vyčkej a odešli nový úkol se změnou textu. Při timeoutu zmenši dotaz či počet souborů. Při neplatném kontrolním součtu, chybě izolace nebo chybě oprávnění nic neobcházej. Ověř originální vydání, aktuální SHA a pravidla GitHubu. Pokud selže pouze zápis, přečti výstup analyze a použij příště ANALYZA. Nedoplňuj API klíč. Pokud selhává opakovaně, předej číslo běhu správci nebo Codexu.
- Pro kontrolu bez stahování modelu spusť z kořene s Pythonem 3 a PyYAML příkaz `python3 -B .mobile/check.py`. Je to statická kontrola a test vstupů. Živý test vyžaduje commit změny UKOL.txt vlastníkem. Přístup oprávněného účtu z telefonu lze ověřit krátkým dotazem ANALYZA. Hromadné automatické úkoly ani provoz stálého serveru zde nespouštěj.

## Záznam praktického předání • 18. 12. 2026

Výchozí stav ověřen přes GitHub. Veřejný bostikpet/Skolni-partak, main 6a483e2, předběžná verze 0.8.8.2, docs/handover-0882 a původní setup/opencode-smoke obě na 7a225b7. Definice OpenCode tehdy nebyla nalezena. API použitého konektoru ukázalo pouze jemu viditelnou instalaci. Nepodařilo se potvrdit skutečný tarif účtu, rozsah OpenCode Agent, fakturu ani všechna administrátorská pravidla. Informace o tarifu Free a přístupu aplikace k jedinému repozitáři vychází od vlastníka. V konfiguraci nejsou žádné odkazy na produkční secrets. Pro izolaci celého účtu je navíc nutné chránit správu workflow a produkční klíče mimo dosah nedůvěryhodných zapisovatelů. Integrace oprávnění jiných workflow ani aplikací neměnila.

| Zkouška | Výsledek |
|---|---|
| Místní běh CLI s lokálním Qwen | Odpověď „Zkouška funguje.“ a po ukončení uzavřený port 18282. |
| [První pokus](https://github.com/bostikpet/Skolni-partak/actions/runs/50281563713) | Všechny podklady v plném rozsahu. Vnitřní timeout po 1160 s. Úloha zápisu se nespustila. |
| [DOKUMENT](https://github.com/bostikpet/Skolni-partak/actions/runs/50284953684) | 5b04dfa, úspěch za 4 min 13 s s kratším kontextem. Log potvrzuje Contents read a Metadata read pro analýzu, Contents write a Metadata read pro druhou úlohu. [Commit výsledku](https://github.com/bostikpet/Skolni-partak/commit/730c9479491d7e5269cf9906866485e93c28261d) přidal vůči zkoumanému SHA právě jeden dokument. |
| [ANALYZA](https://github.com/bostikpet/Skolni-partak/actions/runs/50285741096) | bf0253c, změna pouze UKOL.txt. Úspěch 3 min 32 s. Souhrn zapsán, document přeskočen, žádná nová větev. Obsah tohoto souhrnu nebyl přes veřejný endpoint nezávisle přečten. |
| Kontrola vstupů a zápisu | Lokální kontrola YAML, zákaz cest mimo rozsah, omezení nástrojů a obou režimů. Se simulovaným GitHub API navíc odmítnut starý SHA, ověřen pevný cíl a neutralizace HTML. Skutečné zneužití z cizího účtu se nezkoušelo. |

### Revize odpovědi modelu

[První český návrh](https://github.com/bostikpet/Skolni-partak/blob/opencode/report-50284953684-1/reports/report-50284953684-1.md) správně uvádí 0.8.8.2 a osm dokumentů. Tvrzení o nezobrazení dlouhého textu není doložené. Dokončené krátké testy výsledky ukládají, zahození se týká předčasného ukončení. V [Follow.inc](weekly/links/Follow.inc) jsou metody followWeek a goFromWeek. Správný test jde z přiblíženého týdenního PDF přes zkratku do kapitoly a pomocí Zpět na stejnou stránku se stejnou polohou a přiblížením. Původní návrh zůstává pro audit. Nevycházej z něj jako ze specifikace.

Stav práce na aplikaci zůstává podle [předávací dokumentace](docs/DEVELOPMENT_STATUS.md). Zde se testovalo mobilní zadávání přes skutečný commit z autorizovaného rozhraní GitHubu, nikoli fyzické klepání na konkrétním telefonu. Nebyl spuštěn build Androidu. Další krok vlastníka je vyzkoušet ANALYZA v Chrome a ověřit čitelnost souhrnu. Automatický zápis aplikačního kódu ani slučování nebyly povoleny.
