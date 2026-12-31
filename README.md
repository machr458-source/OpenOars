<p align="center"><img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="480"></p>

# OpenOars – AI Video Creator

**Write a sentence, get a short video with speech, music and sounds.** Everything is computed on your own computer: free, no account, nothing is uploaded.

**English** | [Čeština](README.cs.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Français](README.fr.md) | [Polski](README.pl.md)

## [⬇️ Download OpenOars](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip)
For Windows and Linux, always the latest tested version.

![A garage door and a roller shutter opening](docs/demo.jpg)
*"A garage door opens and a red car stands inside." · "White outdoor roller shutters slowly go up." Frames of two videos made by the program.*

| Write | Watch | Ask |
|---|---|---|
| ![Write](docs/en/simple.png) | ![Watch](docs/en/done.png) | ![Ask](docs/en/help.png) |

> **Alpha version.** Things can still break. Please tell us in [Issues](https://github.com/machr458-source/OpenOars/issues).

## Start

1. Download the ZIP and unpack it.
2. Windows: open `START.bat`. Linux: open `start.sh`.
3. Write what should happen and press **Create video**.

The first start downloads about 5 GB of programs, the models follow with the first video. Windows may warn about an unknown publisher, because the program has no paid signature: **More info** → **Run anyway**, only if you downloaded it from this page. To uninstall, delete the folder.

## What it can do

- **Video from text or from a photo**, up to 3 minutes made of scenes, up to 4K.
- **Speech** in 7 languages, **music** and **sounds**, all from a description.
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
| Memory and disk | 16 GB of RAM, about 50 GB of free space |

Five seconds of video take very roughly 5 to 10 minutes on an RTX 3060 12 GB, less with one attempt.

## Limits on purpose

- Photos with people are refused, so nobody can animate a real person. Describe a person in words and the program invents one.
- Nudity and sexual content are refused.
- Every video carries an invisible mark that it was made with AI. It says nothing about you.

Please keep these when you build on the project. **You are responsible for what you make**: respect other people's rights and do not present the videos as real footage.

## Privacy and licence

The program goes online only for models, libraries and new versions. [Privacy](PRIVACY.md) · [Acceptable use](ACCEPTABLE-USE.md) · [Disclaimer](DISCLAIMER.md)

OpenOars is under the **GPL-3.0-or-later**, without any warranty. The models have their own licences, see [LICENCES.md](LICENCES.md). With the default settings the results can also be used commercially.

Developers: tests are in `vyvoj/tests/test_all.py`, notes in [vyvoj/NOTES.cs.md](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/NOTES.cs.md) (in Czech).
