# Schránka pro společný test

Program do ní posílá jen čísla z nočního testu, a jen když to uživatel zapne. Schránka zkontroluje tvar a uloží je do repozitáře na GitHubu. Klíč zná jen ona, v programu není.

1. **GitHub:** založ veřejný repozitář `OpenOars-data` (zaškrtni „Add a README file“).
2. **GitHub → Settings → Developer settings → Fine-grained tokens:** nový klíč jen pro `OpenOars-data`, oprávnění **Contents: Read and write**. Nikam ho neposílej.
3. **Cloudflare** (účet zdarma): Workers → nový Worker, jméno `openoars`, vlož obsah `worker.js` a dej Deploy.
4. Ve Workeru **Settings → Variables and Secrets:** `REPO` = `machr458-source/OpenOars-data` (text), `GITHUB_KLIC` = klíč z kroku 2 (**Secret**).
5. Adresu Workeru (`https://openoars.….workers.dev`) zapiš do `SCHRANKA` v `engine/zvuk/poznatky.py`. Dokud je prázdná, program nic neposílá a volbu neukazuje.

Vyhodnocení: `git clone` repozitáře s daty a `python vyvoj/uceni/secti.py poslane.json OpenOars-data/testy`.
