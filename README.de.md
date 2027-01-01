<div align="center">

<img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="320">

# OpenOars – AI Video Creator

[![Version](https://img.shields.io/badge/dynamic/regex?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmachr458-source%2FOpenOars%2Fstable%2Fengine%2Fvlastni.py&search=VERSION%20%3D%20%27%28%5B0-9.%5D%2B%29%27&replace=%241&label=Version&color=0aa5b5)](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)
[![Tests](https://img.shields.io/github/actions/workflow/status/machr458-source/OpenOars/windows.yml?branch=main&label=Tests)](https://github.com/machr458-source/OpenOars/actions/workflows/windows.yml)
[![License GPL-3.0](https://img.shields.io/badge/Lizenz-GPL--3.0-blue)](LICENSE)
[![Free](https://img.shields.io/badge/Preis-kostenlos-brightgreen)](#was-es-kann)
[![Windows and Linux](https://img.shields.io/badge/System-Windows%20%7C%20Linux-0078D6)](#was-du-brauchst)
[![NVIDIA, AMD or no card](https://img.shields.io/badge/GPU-NVIDIA%20%7C%20AMD%20%7C%20ohne-76B900)](#was-du-brauchst)
[![Runs on your computer](https://img.shields.io/badge/l%C3%A4uft-lokal-8A2BE2)](#datenschutz-und-lizenz)
[![Alpha version](https://img.shields.io/badge/Status-Alpha-orange)](https://github.com/machr458-source/OpenOars/issues)

**Schreibe einen Satz und du bekommst ein kurzes Video mit Sprache, Musik und Geräuschen.**<br>
Alles rechnet dein eigener Computer: kostenlos, ohne Konto, deine Videos bleiben bei dir.

### [⬇️ OpenOars herunterladen](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)

[Start](#start) · [Was es kann](#was-es-kann) · [Was du brauchst](#was-du-brauchst) · [Anleitung (Englisch)](docs/HOWTO.md) · [Fehler melden](https://github.com/machr458-source/OpenOars/issues)

<sub>[English](README.md) · [Čeština](README.cs.md) · **Deutsch** · [Español](README.es.md) · [Français](README.fr.md) · [Polski](README.pl.md)</sub>

</div>

![Ein Garagentor und ein Rollladen öffnen sich](docs/demo.jpg)
*„Ein Garagentor öffnet sich, drinnen steht ein rotes Auto.“ · „Weiße Außenrollläden fahren langsam hoch.“ Bilder aus zwei Videos, die das Programm erstellt hat.*

| Schreiben | Ansehen | Fragen |
|---|---|---|
| ![Schreiben](docs/en/simple.png) | ![Ansehen](docs/en/done.png) | ![Fragen](docs/en/help.png) |

> **Alpha-Version.** Manches kann noch schiefgehen. Klicke im Programm auf **Fehler melden** oder schreibe uns in den [Issues](https://github.com/machr458-source/OpenOars/issues).

## Start

1. Lade die ZIP-Datei herunter und entpacke sie.
2. Windows: `START.bat` öffnen. Linux: `start.sh` öffnen.
3. Schreibe, was passieren soll, und klicke auf **Video erstellen**.

Beim ersten Start werden etwa 5 GB Programme geladen, die Modelle folgen mit dem ersten Video. Windows warnt vielleicht vor einem unbekannten Herausgeber, weil das Programm keine bezahlte Signatur hat: **Weitere Informationen** → **Trotzdem ausführen**, aber nur, wenn du es von dieser Seite geladen hast. Zum Deinstallieren löschst du den Ordner.

## Was es kann

- **Video aus Text oder aus einem Foto**, bis zu 3 Minuten aus mehreren Szenen, bis 4K.
- **Sprache** in 7 Sprachen, **Musik** und **Geräusche**, alles nach Beschreibung.
- **Bilder** aus Text, auch auf einem Computer ohne Grafikkarte.
- **Änderungen** am fertigen Video in einfachen Worten: „kürze auf 5 Sekunden“, „füge Wolken am Himmel hinzu“.
- **Hilfe**, die sagt, was schiefgegangen ist, und das Video neu macht.
- **Einfach, Eigene und Profi**: ein Knopf oder alles von Hand.

[Alles, was es kann, und wie es geht (Englisch)](docs/HOWTO.md)

**Neu in 0.6:** ein scharfes erstes Bild von FLUX für jede Szene, von Anfang an zwei Versuche, die Hilfe, dieselbe Figur in mehreren Szenen, bessere Musik und Geräusche und etwa 470 weitere Dinge, deren Aussehen das Programm kennt.

## Was du brauchst

| | |
|---|---|
| System | Windows 10 oder 11 oder Linux x86-64 (experimentell) |
| Grafikkarte | NVIDIA mit mindestens 6 GB, **empfohlen 12 GB**. AMD ist neu und experimentell: Radeon RX 7000 und RX 9000 unter Windows 11 mit dem neuesten Treiber oder eine Radeon unter Linux. Ohne Karte dauert ein Bild einige Minuten, Videos sind sehr langsam. |
| Speicher und Platte | 16 GB RAM, etwa 50 GB freier Platz. Nur für Bilder reichen 8 GB RAM. |

Fünf Sekunden Video dauern auf einer RTX 3060 12 GB sehr grob 5 bis 10 Minuten, mit einem Versuch weniger.

## Grenzen mit Absicht

- Fotos mit Menschen werden abgelehnt, damit niemand echte Personen animiert. Beschreibe einen Menschen mit Worten und das Programm erfindet einen.
- Nacktheit und sexuelle Inhalte werden abgelehnt.
- Jedes Video trägt eine unsichtbare Markierung, dass es mit KI entstanden ist. Über dich steht darin nichts.

Bitte lass das so, wenn du auf dem Projekt aufbaust. **Für das, was du erstellst, bist du verantwortlich**: Achte die Rechte anderer und gib die Videos nicht als echte Aufnahmen aus.

## Datenschutz und Lizenz

Das Programm geht nur für Modelle, Bibliotheken, neue Versionen und eine Meldung, die du selbst abschickst, ins Internet. Auf Englisch: [Datenschutz](PRIVACY.md) · [Nutzungsregeln](ACCEPTABLE-USE.md) · [Haftungsausschluss](DISCLAIMER.md)

OpenOars steht unter der **GPL-3.0-or-later**, ohne jede Gewährleistung. Die Modelle haben eigene Lizenzen, siehe [LICENCES.md](LICENCES.md). Mit den Standardeinstellungen darfst du die Ergebnisse auch kommerziell nutzen.

Für Entwickler: Die Tests sind in `vyvoj/tests/test_all.py`, Notizen in [vyvoj/NOTES.cs.md](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/NOTES.cs.md) (auf Tschechisch).
