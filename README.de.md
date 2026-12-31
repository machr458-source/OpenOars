<p align="center"><img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="480"></p>

# OpenOars – AI Video Creator

**KI-Videos aus einem Satz.** Aus einem Satz (und auf Wunsch einem Bild) wird ein kurzes Video mit Sprache, Musik und Geräuschen. Alles rechnet **dein eigener Computer**: kein Konto, keine Gebühren, nichts wird hochgeladen. Ins Internet geht das Programm nur für Modelle und um nach einer neuen Version zu fragen (abschaltbar).

[English](README.en.md) | [Čeština](README.md) | **Deutsch** | [Español](README.es.md) | [Français](README.fr.md) | [Polski](README.pl.md)

## [⬇️ OpenOars herunterladen](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip)
Immer die neueste getestete Version, ZIP mit 20 MB für Windows und Linux. Entpacken und `START.bat` oder `start.sh` öffnen.

Das Fenster gibt es auf Deutsch. Die ausführliche Anleitung ist auf [Englisch](README.en.md).

> **Alpha-Version.** Manches kann noch nicht funktionieren.

| | |
|---|---|
| ![](docs/en/simple.png) | ![](docs/en/done.png) |

## Was du brauchst

- Windows 10 oder 11, Linux x86-64 (experimentell)
- NVIDIA oder AMD (ROCm) ab 6 GB, **empfohlen 12 GB**. Ohne Karte rechnet der Prozessor, das ist sehr langsam.
- etwa 50 GB freier Speicherplatz

## Start

1. [ZIP herunterladen](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip) und entpacken.
2. Windows: `START.bat` starten. Linux: `bash start.sh`. Beim ersten Start werden etwa 5 GB geladen, die Modelle folgen mit dem ersten Video.
3. Schreibe, was passieren soll, und klicke auf **Video erstellen**.

## So benutzt du die neuen Funktionen

🧪 = experimentell

| | |
|---|---|
| **Rollladen oder Garagentor in Bewegung** | einfach schreiben: „weißes Haus, das Screen-Rollo fährt langsam herunter“, „das Garagentor öffnet sich“ |
| **Etwas im fertigen Video ändern 🧪** | **Video bearbeiten** → Video wählen → „füge Wolken am Himmel hinzu“, „entferne den Tisch“. Nur Videos aus OpenOars, bis 20 s. |
| **Die Stelle selbst wählen 🧪** | **Video bearbeiten** → **Sprache, Musik, Geräusche, Stelle reparieren** → **Stelle reparieren** |
| **Video mit dem Text abgleichen 🧪** | läuft von selbst; abschalten: **Ausführlich** → **Beschreibung prüfen** |
| **Schärferes, ruhigeres Bild** | **Ausführlich** → **Bildrate** → **24 Bilder pro Sekunde** |
| **Erweiterung (LoRA) nutzen** | **Einstellungen** → **Erweiterungen (LoRA)** → **Erweiterung hinzufügen** |
| **Großes Modell mit 8–10 GB 🧪** | **Einstellungen** → **Großes Modell verwenden** (16 GB RAM) |
| **Über Nacht lernen lassen 🧪** | **Einstellungen** → **Nachtlernen** |

## Grenzen mit Absicht

Bilder mit Menschen und Nacktheit lehnt das Programm ab. Jedes Video trägt eine unsichtbare KI-Markierung. Für das, was du erstellst, bist du verantwortlich. [Privacy](PRIVACY.md) · [Acceptable use](ACCEPTABLE-USE.md)

## Lizenz

OpenOars: **GPL-3.0-or-later**. Die Modelle haben eigene Lizenzen, siehe [LICENCES.md](LICENCES.md).
