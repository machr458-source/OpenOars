<p align="center"><img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="480"></p>

# OpenOars – AI Video Creator

**Napiš větu a dostaneš krátké video s řečí, hudbou a zvuky.** Všechno počítá tvůj vlastní počítač: zdarma, bez účtu, nic se nikam neposílá.

[English](README.md) | **Čeština** | [Deutsch](README.de.md) | [Español](README.es.md) | [Français](README.fr.md) | [Polski](README.pl.md)

## [⬇️ Stáhnout OpenOars](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip)
Pro Windows a Linux, vždy nejnovější otestovaná verze.

![Otevírající se garážová vrata a roleta](docs/demo.jpg)
*„Garážová vrata se otevírají a uvnitř stojí červené auto.“ · „Bílé venkovní rolety pomalu vyjíždějí nahoru.“ Snímky ze dvou videí, která program vytvořil.*

| Napiš | Podívej se | Zeptej se |
|---|---|---|
| ![Napiš](docs/cs/simple.png) | ![Podívej se](docs/cs/done.png) | ![Zeptej se](docs/cs/help.png) |

> **Alfa verze.** Něco se ještě může pokazit. Napiš nám to prosím do [Issues](https://github.com/machr458-source/OpenOars/issues).

## Spuštění

1. Stáhni ZIP a rozbal ho.
2. Na Windows otevři `START.bat`, na Linuxu `start.sh`.
3. Napiš, co se má stát, a dej **Vytvořit video**.

Poprvé se stáhne asi 5 GB programů, modely se stáhnou s prvním videem. Windows může varovat před neznámým vydavatelem, protože program nemá placený podpis: **Další informace** → **Přesto spustit**, jen když jsi ho stáhl z téhle stránky. Odinstaluješ ho smazáním složky.

## Co umí

- **Video z textu nebo z fotky**, až 3 minuty složené ze scén, až ve 4K.
- **Řeč** v 7 jazycích, **hudbu** a **zvuky**, všechno podle popisu.
- **Úpravy** hotového videa obyčejnými slovy: „ořízni na 5 sekund“, „přidej mraky na oblohu“.
- **Poradnu**, která řekne, co se nepovedlo, a udělá video znovu.
- **Jednoduchý, Vlastní a Profi**: jedno tlačítko, nebo všechno ručně.

[Všechno, co umí, a jak na to](docs/cs/HOWTO.md)

**Nové ve verzi 0.6:** ostrý první obrázek od FLUXu pro každou scénu, dva pokusy rovnou, poradna, stejná postava ve více scénách, lepší hudba a zvuky a asi 470 dalších věcí, u kterých program ví, jak vypadají.

## Co potřebuješ

| | |
|---|---|
| Systém | Windows 10 nebo 11, případně Linux x86-64 (na zkoušku) |
| Grafická karta | NVIDIA s aspoň 6 GB, **doporučeno 12 GB**. AMD je nové a na zkoušku: Radeon RX 7000 a RX 9000 na Windows 11 s nejnovějším ovladačem, nebo Radeon na Linuxu. Bez karty trvá obrázek několik minut, video je velmi pomalé. |
| Paměť a disk | 16 GB RAM, asi 50 GB volného místa |

Pět vteřin videa trvá na RTX 3060 12 GB velmi zhruba 5 až 10 minut, s jedním pokusem méně.

## Co program schválně nedělá

- Nerozhýbe fotku s lidmi, aby nikdo neanimoval skutečné lidi. Člověka popiš slovy a program si ho vymyslí.
- Nedělá nahotu a sexuální obsah.
- Každé video nese neviditelnou značku, že vzniklo pomocí AI. O tobě v ní nic není.

Když na projektu budeš stavět, nech to tam prosím. **Za to, co vytvoříš, odpovídáš ty**: respektuj práva ostatních a nevydávej videa za skutečné záběry.

## Soukromí a licence

Program se připojuje jen kvůli modelům, knihovnám a novým verzím. [Soukromí](docs/cs/PRIVACY.md) · [Pravidla používání](docs/cs/ACCEPTABLE-USE.md) · [Upozornění](docs/cs/DISCLAIMER.md)

OpenOars je pod **GPL-3.0-or-later**, bez záruky. Modely mají vlastní licence, viz [LICENCES.md](LICENCES.md). Ve výchozím nastavení jdou výsledky použít i komerčně.

Pro vývojáře: testy jsou v `vyvoj/tests/test_all.py`, poznámky ve [vyvoj/NOTES.cs.md](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/NOTES.cs.md).
