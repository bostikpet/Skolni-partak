# Školní parťák • závazná pravidla publikace učebnic

Pro všechny ročníky a předměty použij před prvním nahráním přesných bajtů ZIPu media/publication.py. Ověřuje manifest, verze a SHA-256 proti media/released.json a dostupným GitHub Releases. Při chybě nebo nedostupnosti historie zastav publikaci. Nikdy neobcházej kontrolu ručním uploadem, continue-on-error ani always() u distribuce. Staré větve před distribucí aktualizuj z main.

- Veřejné schválené ZIPy vydávej přes book-upgrades.yml z main s cestou v public-books/ a nezávisle ověřeným SHA-256. Do Git nepatří soukromé učebnice, zálohy ani přístupové údaje.
- Content Builder kontroluje ZIP už před artefaktem. Oba historické postupy 0.8.6.1 kontrolují přiloženou učebnici před vydáním. Každá nová cesta musí sdílet zámek textbook-publication a stejnou kontrolu.
- Při lokálním exportu nastav BOOK_RELEASES na adresář distribucí. Eviduj ověřené APK a ZIPy pomocí python3 media/release_guard.py CESTA a ulož změnu evidence do Git. Zachovej staré záznamy, ID a záložky. Po změně obsahu zvyš verzi kapitoly v JSON i manifestu. Bez ověřené historie nepoužívej verzi 1.
- Spouštěj python3 media/test_publication.py a nad soukromými vstupy python3 media/test_release_guard.py ADRESAR. Po změně publikace ověř v Actions guard a verify-block. Negativní test používá již vydaný starý ZIP, vyžaduje konkrétní konflikt verze a přeskočení publish-book. K testu nikdy nesestavuj APK ani nevydávej balíček.
