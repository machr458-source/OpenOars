<div align="center">

<img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="320">

# OpenOars – AI Video Creator

[![Verze](https://img.shields.io/badge/dynamic/regex?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmachr458-source%2FOpenOars%2Fstable%2Fengine%2Fvlastni.py&search=VERSION%20%3D%20%27%28%5B0-9.%5D%2B%29%27&replace=%241&label=verze&color=0aa5b5)](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)
[![Testy](https://img.shields.io/github/actions/workflow/status/machr458-source/OpenOars/windows.yml?branch=main&label=testy)](https://github.com/machr458-source/OpenOars/actions/workflows/windows.yml)
[![Licence GPL-3.0](https://img.shields.io/badge/licence-GPL--3.0-blue)](LICENSE)
[![Zdarma](https://img.shields.io/badge/cena-zdarma-brightgreen)](#co-umí)
[![Windows a Linux](https://img.shields.io/badge/syst%C3%A9m-Windows%20%7C%20Linux-0078D6)](#co-potřebuješ)
[![NVIDIA, AMD i bez karty](https://img.shields.io/badge/karta-NVIDIA%20%7C%20AMD%20%7C%20i%20bez%20karty-76B900)](#co-potřebuješ)
[![Běží u tebe v počítači](https://img.shields.io/badge/b%C4%9B%C5%BE%C3%AD-u%20tebe%20v%20po%C4%8D%C3%ADta%C4%8Di-8A2BE2)](#soukromí-a-licence)
[![Alfa verze](https://img.shields.io/badge/stav-alfa-orange)](https://github.com/machr458-source/OpenOars/issues)

**Napiš větu a dostaneš krátké video s řečí, hudbou a zvuky.**<br>
Všechno počítá tvůj vlastní počítač: zdarma, bez účtu, tvoje videa zůstávají u tebe.

### [⬇️ Stáhnout OpenOars](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)

[Spuštění](#spuštění) · [Co umí](#co-umí) · [Co potřebuješ](#co-potřebuješ) · [Návod](docs/cs/HOWTO.md) · [Nahlásit chybu](https://github.com/machr458-source/OpenOars/issues)

<sub>[English](README.md) · **Čeština** · [Deutsch](README.de.md) · [Español](README.es.md) · [Français](README.fr.md) · [Polski](README.pl.md)</sub>

</div>

![Otevírající se garážová vrata a roleta](docs/demo.jpg)
*„Garážová vrata se otevírají a uvnitř stojí červené auto.“ · „Bílé venkovní rolety pomalu vyjíždějí nahoru.“ Snímky ze dvou videí, která program vytvořil.*

| Napiš | Podívej se | Zeptej se |
|---|---|---|
| ![Napiš](docs/cs/simple.png) | ![Podívej se](docs/cs/done.png) | ![Zeptej se](docs/cs/help.png) |

> **Alfa verze.** Něco se ještě může pokazit. V programu pak klikni na **Nahlásit chybu**, nebo nám napiš do [Issues](https://github.com/machr458-source/OpenOars/issues).

## Spuštění

1. Stáhni ZIP a rozbal ho.
2. Na Windows otevři `START.bat`, na Linuxu `start.sh`.
3. Napiš, co se má stát, a dej **Vytvořit video**.

Poprvé se stáhne asi 5 GB programů, modely se stáhnou s prvním videem. Windows může varovat před neznámým vydavatelem, protože program nemá placený podpis: **Další informace** → **Přesto spustit**, jen když jsi ho stáhl z téhle stránky. Odinstaluješ ho smazáním složky.

## Co umí

- **Video z textu nebo z fotky**, až 3 minuty složené ze scén, až ve 4K.
- **Řeč** v 7 jazycích, **hudbu** a **zvuky**, všechno podle popisu.
- **Obrázky** z textu, i na počítači bez grafické karty.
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
| Paměť a disk | 16 GB RAM, asi 50 GB volného místa. Jen na obrázky stačí 8 GB RAM. |

Pět vteřin videa trvá na RTX 3060 12 GB velmi zhruba 5 až 10 minut, s jedním pokusem méně.

## Co program schválně nedělá

- Nerozhýbe fotku s lidmi, aby nikdo neanimoval skutečné lidi. Člověka popiš slovy a program si ho vymyslí.
- Nedělá nahotu a sexuální obsah.
- Každé video nese neviditelnou značku, že vzniklo pomocí AI. O tobě v ní nic není.

Když na projektu budeš stavět, nech to tam prosím. **Za to, co vytvoříš, odpovídáš ty**: respektuj práva ostatních a nevydávej videa za skutečné záběry.

## Soukromí a licence

Program se připojuje jen kvůli modelům, knihovnám, novým verzím a hlášení, které sám odešleš. [Soukromí](docs/cs/PRIVACY.md) · [Pravidla používání](docs/cs/ACCEPTABLE-USE.md) · [Upozornění](docs/cs/DISCLAIMER.md)

OpenOars je pod **GPL-3.0-or-later**, bez záruky. Modely mají vlastní licence, viz [LICENCES.md](LICENCES.md). Ve výchozím nastavení jdou výsledky použít i komerčně.

Pro vývojáře: testy jsou v `vyvoj/tests/test_all.py`, poznámky ve [vyvoj/NOTES.cs.md](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/NOTES.cs.md).
