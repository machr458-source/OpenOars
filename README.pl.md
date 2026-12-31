<p align="center"><img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="480"></p>

# OpenOars – AI Video Creator

**Filmy AI z jednego zdania.** Z jednego zdania (i, jeśli chcesz, obrazka) powstaje krótki film z mową, muzyką i dźwiękami. Wszystko liczy **twój własny komputer**: bez konta, bez opłat, nic nie jest wysyłane. Program łączy się z internetem tylko po modele i żeby zapytać o nową wersję (można wyłączyć).

[English](README.en.md) | [Čeština](README.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Français](README.fr.md) | **Polski**

## [⬇️ Pobierz OpenOars](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip)
Zawsze najnowsza sprawdzona wersja, ZIP 20 MB dla Windows i Linux. Rozpakuj i otwórz `START.bat` albo `start.sh`.

Okno jest po polsku. Pełna instrukcja jest po [angielsku](README.en.md).

> **Wersja alfa.** Coś może jeszcze nie działać.

| | |
|---|---|
| ![](docs/en/simple.png) | ![](docs/en/done.png) |

## Czego potrzebujesz

- Windows 10 lub 11, Linux x86-64 (eksperymentalnie)
- NVIDIA lub AMD (ROCm) od 6 GB, **zalecane 12 GB**. Bez karty liczy procesor, bardzo powoli.
- około 50 GB wolnego miejsca na dysku

## Start

1. [Pobierz ZIP](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip) i rozpakuj.
2. Windows: uruchom `START.bat`. Linux: `bash start.sh`. Pierwszy start pobiera około 5 GB, modele przyjdą z pierwszym filmem.
3. Napisz, co ma się dziać, i kliknij **Utwórz wideo**.

## Jak używać nowych funkcji

🧪 = eksperymentalne

| | |
|---|---|
| **Roleta lub brama garażowa w ruchu** | po prostu napisz: „biały dom, roleta screenowa powoli zjeżdża w dół”, „brama garażowa się otwiera” |
| **Zmienić coś w gotowym filmie 🧪** | **Edycja wideo** → wybierz film → „dodaj chmury na niebo”, „usuń stół”. Tylko filmy z OpenOars, do 20 s. |
| **Wybrać miejsce ręcznie 🧪** | **Edycja wideo** → **Mowa, muzyka, dźwięki, naprawa miejsca** → **Napraw miejsce** |
| **Porównać film z opisem 🧪** | działa samo; wyłączenie: **Szczegółowo** → **Pilnuj opisu** |
| **Ostrzejszy i spokojniejszy obraz** | **Szczegółowo** → **Płynność** → **24 klatki na sekundę** |
| **Użyć dodatku (LoRA)** | **Ustawienia** → **Dodatki (LoRA)** → **Dodaj dodatek** |
| **Duży model z 8–10 GB 🧪** | **Ustawienia** → **Używaj dużego modelu** (16 GB RAM) |
| **Nauka w nocy 🧪** | **Ustawienia** → **Nauka nocna** |

## Celowe ograniczenia

Program odrzuca zdjęcia z ludźmi i nagość. Każdy film ma niewidoczny znacznik AI. Za to, co tworzysz, odpowiadasz ty. [Privacy](PRIVACY.md) · [Acceptable use](ACCEPTABLE-USE.md)

## Licencja

OpenOars: **GPL-3.0-or-later**. Modele mają własne licencje, zobacz [LICENCES.md](LICENCES.md).
