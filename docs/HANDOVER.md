# Předání Školního parťáka

Repozitář [bostikpet/Skolni-partak](https://github.com/bostikpet/Skolni-partak). Snímek veřejné verze 0.8.8.2. Dokumenty jsou na větvi `docs/handover-0882`. Při předání nejsou součástí main. Při novějším vydání nejprve aktualizuj stav podle GitHubu.

## První otevření v OpenCode nebo jiném editoru

V novém adresáři s Gitem a případně GitHub CLI spusť

```bash
git clone https://github.com/bostikpet/Skolni-partak.git
cd Skolni-partak
git fetch origin --tags
git switch --detach origin/docs/handover-0882
git status --short --branch
git branch -avv
git worktree list
git stash list
git log -8 --oneline origin/main
git diff --stat origin/main...HEAD
git rev-parse 'test-v0882-50092165709-1^{commit}'
gh release list --limit 5
gh pr list --state open
```

Otevři tento adresář. Pokud už dokumentace byla začleněna, čti ji z aktuální hlavní větve. Bez gh lze veřejné údaje číst v záložkách Releases, Branches, Pull requests a Actions. V existující kopii před přepínáním prohlédni vlastní změny. Pro nový úkol po ověření základu použij například `git worktree add -b audit/content-06 ../partak-audit origin/main`. Ponech dokumentaci otevřenou v prvním adresáři. Nevnášej tím do vývoje automaticky větev dokumentace.

## Co přečíst a v jakém pořadí

- [Pravidla práce](../AGENTS.md) a [produkt](PROJECT.md) určují rozsah.
- [Stav a kompletní inventář](DEVELOPMENT_STATUS.md) rozlišují vydání, větve a soubory.
- [Architektura](ARCHITECTURE.md) vysvětluje, kde hledat zdroj, stav a navigaci.
- [Obsah](CONTENT_STANDARD.md) popisuje smlouvu mezi daty a aplikací.
- [Rozhodnutí](DECISIONS.md), [testování](TESTING.md) a [plán](ROADMAP.md) určují další kroky.

## Zadání pro první pracovní relaci

> Přečti AGENTS.md a docs. Porovnej HEAD s předáním. Proveď pouze audit fází 0–2 z ROADMAP. Ověř kompatibilitu současného exportu, vazby ID, skutečný rozsah kapitol a prioritní nedostatky. Není-li dostupný aktuální export, dokonči audit kódu a požádej o export pouze učiva. Neprováděj import na osobním telefonu, změny aplikace, vydání ani zakládání dalšího repozitáře. Vrať tabulku zjištění, důkazy, rizika, odhady a nejmenší další krok.

## Kontrola předání

Porovnej `git diff --name-status 6a483e2...origin/docs/handover-0882` a `git diff --check 6a483e2...origin/docs/handover-0882`. Očekávají se pouze markdownové dokumenty. Ověř tag a veřejný otisk z TESTING. Při předání další směně zaznamenej SHA práce, stav vzdálené větve, nevydané soubory, testované zařízení a přesné zbývající kroky. Nepotřebuješ původní chat ani přístup k osobnímu účtu vývojáře.

Podkladem byla dostupná vývojová konverzace se snímky telefonu a výsledky auditů, strom projektu, historie Git, GitHub Actions a Releases. Další soukromé chaty, neuložené editory mimo pracovní kopii, jiné počítače a aktuální obsah telefonu nebyly dostupné. Dokumentace nemá nahrazovat originální soukromá data. Soubory z minulých chatů se do nového prostředí nepřenášejí automaticky.
