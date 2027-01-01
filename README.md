<div align="center">

<img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="320">

# OpenOars – AI Video Creator

[![Version](https://img.shields.io/badge/dynamic/regex?url=https%3A%2F%2Fraw.githubusercontent.com%2Fmachr458-source%2FOpenOars%2Fstable%2Fengine%2Fvlastni.py&search=VERSION%20%3D%20%27%28%5B0-9.%5D%2B%29%27&replace=%241&label=version&color=0aa5b5)](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)
[![Tests](https://img.shields.io/github/actions/workflow/status/machr458-source/OpenOars/windows.yml?branch=main&label=tests)](https://github.com/machr458-source/OpenOars/actions/workflows/windows.yml)
[![License GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)
[![Free](https://img.shields.io/badge/price-free-brightgreen)](#what-it-can-do)
[![Windows and Linux](https://img.shields.io/badge/system-Windows%20%7C%20Linux-0078D6)](#what-you-need)
[![NVIDIA, AMD or no card](https://img.shields.io/badge/GPU-NVIDIA%20%7C%20AMD%20%7C%20none-76B900)](#what-you-need)
[![Runs on your computer](https://img.shields.io/badge/runs-locally-8A2BE2)](#privacy-and-licence)
[![Alpha version](https://img.shields.io/badge/status-alpha-orange)](https://github.com/machr458-source/OpenOars/issues)

**Write a sentence, get a short video with speech, music and sounds.**<br>
Everything is computed on your own computer: free, no account, your videos stay with you.

### [⬇️ Download OpenOars](https://github.com/machr458-source/OpenOars/releases/latest/download/OpenOars.zip)

[Start](#start) · [What it can do](#what-it-can-do) · [What you need](#what-you-need) · [Guide](docs/HOWTO.md) · [Report a bug](https://github.com/machr458-source/OpenOars/issues)

<sub>**English** · [Čeština](README.cs.md) · [Deutsch](README.de.md) · [Español](README.es.md) · [Français](README.fr.md) · [Polski](README.pl.md)</sub>

</div>

![A garage door and a roller shutter opening](docs/demo.jpg)
*"A garage door opens and a red car stands inside." · "White outdoor roller shutters slowly go up." Frames of two videos made by the program.*

| Write | Watch | Ask |
|---|---|---|
| ![Write](docs/en/simple.png) | ![Watch](docs/en/done.png) | ![Ask](docs/en/help.png) |

> **Alpha version.** Things can still break. In the program press **Report the error**, or tell us in [Issues](https://github.com/machr458-source/OpenOars/issues).

## Start

1. Download the ZIP and unpack it.
2. Windows: open `START.bat`. Linux: open `start.sh`.
3. Write what should happen and press **Create video**.

The first start downloads about 5 GB of programs, the models follow with the first video. Windows may warn about an unknown publisher, because the program has no paid signature: **More info** → **Run anyway**, only if you downloaded it from this page. To uninstall, delete the folder.

## What it can do

- **Video from text or from a photo**, up to 3 minutes made of scenes, up to 4K.
- **Speech** in 7 languages, **music** and **sounds**, all from a description.
- **Pictures** from text, even on a computer without a graphics card.
- **Changes** of a finished video in plain words: "cut to 5 seconds", "add clouds to the sky".
- **Help** that says what went wrong and makes the video again.
- **Simple, Custom and Pro**: one button, or everything by hand.

[Everything it can do, and how](docs/HOWTO.md)

**New in 0.6:** a sharp first picture by FLUX for every scene, two attempts by default, the help page, the same character in more scenes, better music and sounds, and about 470 more things the program knows by their look.

## What you need

| | |
|---|---|
| System | Windows 10 or 11, or Linux x86-64 (experimental) |
| Graphics card | NVIDIA with 6 GB or more, **12 GB recommended**. AMD is new and experimental: Radeon RX 7000 and RX 9000 on Windows 11 with the newest driver, or a Radeon on Linux. Without a card, pictures take a few minutes each and videos are very slow. |
| Memory and disk | 16 GB of RAM, about 50 GB of free space. For pictures only, 8 GB of RAM is enough. |

Five seconds of video take very roughly 5 to 10 minutes on an RTX 3060 12 GB, less with one attempt.

## Limits on purpose

- Photos with people are refused, so nobody can animate a real person. Describe a person in words and the program invents one.
- Nudity and sexual content are refused.
- Every video carries an invisible mark that it was made with AI. It says nothing about you.

Please keep these when you build on the project. **You are responsible for what you make**: respect other people's rights and do not present the videos as real footage.

## Privacy and licence

The program goes online only for models, libraries, new versions and a report you send yourself. [Privacy](PRIVACY.md) · [Acceptable use](ACCEPTABLE-USE.md) · [Disclaimer](DISCLAIMER.md)

OpenOars is under the **GPL-3.0-or-later**, without any warranty. The models have their own licences, see [LICENCES.md](LICENCES.md). With the default settings the results can also be used commercially.

Developers: tests are in `vyvoj/tests/test_all.py`, notes in [vyvoj/NOTES.cs.md](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/NOTES.cs.md) (in Czech).
