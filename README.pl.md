<div align="center">

<img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="320">

# OpenOars – AI Video Creator

[![Version](https://img.shields.io/badge/dynamic/regex?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmachr458-source%2FOpenOars%2Fstable%2Fengine%2Fvlastni.py&search=VERSION%20%3D%20%27%28%5B0-9.%5D%2B%29%27&replace=%241&label=wersja&color=0aa5b5)](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)
[![Tests](https://img.shields.io/github/actions/workflow/status/machr458-source/OpenOars/windows.yml?branch=main&label=testy)](https://github.com/machr458-source/OpenOars/actions/workflows/windows.yml)
[![License GPL-3.0](https://img.shields.io/badge/licencja-GPL--3.0-blue)](LICENSE)
[![Free](https://img.shields.io/badge/cena-za%20darmo-brightgreen)](#co-potrafi)
[![Windows and Linux](https://img.shields.io/badge/system-Windows%20%7C%20Linux-0078D6)](#czego-potrzebujesz)
[![NVIDIA, AMD or no card](https://img.shields.io/badge/GPU-NVIDIA%20%7C%20AMD%20%7C%20bez%20karty-76B900)](#czego-potrzebujesz)
[![Runs on your computer](https://img.shields.io/badge/dzia%C5%82a-lokalnie-8A2BE2)](#prywatność-i-licencja)
[![Alpha version](https://img.shields.io/badge/stan-alfa-orange)](https://github.com/machr458-source/OpenOars/issues)

**Napisz zdanie, a dostaniesz krótkie wideo z mową, muzyką i dźwiękami.**<br>
Wszystko liczy twój własny komputer: za darmo, bez konta, twoje filmy zostają u ciebie.

### [⬇️ Pobierz OpenOars](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)

[Uruchomienie](#uruchomienie) · [Co potrafi](#co-potrafi) · [Czego potrzebujesz](#czego-potrzebujesz) · [Instrukcja (po angielsku)](docs/HOWTO.md) · [Zgłoś błąd](https://github.com/machr458-source/OpenOars/issues)

<sub>[English](README.md) · [Čeština](README.cs.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Français](README.fr.md) · **Polski**</sub>

</div>

![Otwierająca się brama garażowa i roleta](docs/demo.jpg)
*„Brama garażowa się otwiera, a w środku stoi czerwony samochód.” · „Białe rolety zewnętrzne powoli jadą w górę.” Klatki z dwóch filmów utworzonych przez program.*

| Napisz | Obejrzyj | Zapytaj |
|---|---|---|
| ![Napisz](docs/en/simple.png) | ![Obejrzyj](docs/en/done.png) | ![Zapytaj](docs/en/help.png) |

> **Wersja alfa.** Coś może się jeszcze zepsuć. W programie kliknij **Zgłoś błąd** albo napisz do nas w [Issues](https://github.com/machr458-source/OpenOars/issues).

## Uruchomienie

1. Pobierz plik ZIP i rozpakuj go.
2. Windows: otwórz `START.bat`. Linux: otwórz `start.sh`.
3. Napisz, co ma się wydarzyć, i kliknij **Utwórz wideo**.

Pierwsze uruchomienie pobiera około 5 GB programów, modele pobiorą się z pierwszym filmem. Windows może ostrzec przed nieznanym wydawcą, bo program nie ma płatnego podpisu: **Więcej informacji** → **Uruchom mimo to**, tylko jeśli pobrałeś go z tej strony. Aby odinstalować, usuń folder.

## Co potrafi

- **Wideo z tekstu albo ze zdjęcia**, do 3 minut z kilku scen, nawet w 4K.
- **Mowa** w 7 językach, **muzyka** i **dźwięki**, wszystko według opisu.
- **Obrazki** z tekstu, także na komputerze bez karty graficznej.
- **Zmiany** w gotowym filmie zwykłymi słowami: „przytnij do 5 sekund”, „dodaj chmury na niebie”.
- **Pomoc**, która powie, co się nie udało, i zrobi film od nowa.
- **Prosty, Własny i Pro**: jeden przycisk albo wszystko ręcznie.

[Wszystko, co potrafi, i jak to zrobić (po angielsku)](docs/HOWTO.md)

**Nowości w 0.6:** ostry pierwszy obraz od FLUX dla każdej sceny, od razu dwie próby, pomoc, ta sama postać w kilku scenach, lepsza muzyka i dźwięki oraz około 470 kolejnych rzeczy, których wygląd program zna.

## Czego potrzebujesz

| | |
|---|---|
| System | Windows 10 lub 11 albo Linux x86-64 (eksperymentalnie) |
| Karta graficzna | NVIDIA z co najmniej 6 GB, **zalecane 12 GB**. AMD jest nowe i eksperymentalne: Radeon RX 7000 i RX 9000 w Windows 11 z najnowszym sterownikiem albo Radeon w Linuksie. Bez karty obrazek trwa kilka minut, a wideo jest bardzo wolne. |
| Pamięć i dysk | 16 GB RAM, około 50 GB wolnego miejsca. Do samych obrazków wystarczy 8 GB RAM. |

Pięć sekund wideo trwa na RTX 3060 12 GB bardzo orientacyjnie od 5 do 10 minut, z jedną próbą krócej.

## Celowe ograniczenia

- Zdjęcia z ludźmi są odrzucane, żeby nikt nie animował prawdziwych osób. Opisz człowieka słowami, a program go wymyśli.
- Nagość i treści seksualne są odrzucane.
- Każdy film ma niewidoczny znak, że powstał przy użyciu AI. O tobie nic w nim nie ma.

Proszę, zachowaj to, jeśli budujesz na tym projekcie. **Za to, co tworzysz, odpowiadasz ty**: szanuj prawa innych i nie przedstawiaj filmów jako prawdziwych nagrań.

## Prywatność i licencja

Program łączy się z internetem tylko po modele, biblioteki, nowe wersje i ze zgłoszeniem, które sam wyślesz. Po angielsku: [Prywatność](PRIVACY.md) · [Zasady użytkowania](ACCEPTABLE-USE.md) · [Zastrzeżenia](DISCLAIMER.md)

OpenOars jest na licencji **GPL-3.0-or-later**, bez żadnej gwarancji. Modele mają własne licencje, zobacz [LICENCES.md](LICENCES.md). Przy ustawieniach domyślnych wyników można używać także komercyjnie.

Dla programistów: testy są w `vyvoj/tests/test_all.py`, notatki w [vyvoj/NOTES.cs.md](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/NOTES.cs.md) (po czesku).
