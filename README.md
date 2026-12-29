<p align="center"><img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="480"></p>

# OpenOars – AI Video Creator

Turn a sentence (and a picture, if you like) into a short video with speech, music and sounds.
Everything is computed **on your own computer**. No account, no fees, nothing is uploaded. It only goes online to download models and to ask GitHub for a new version at start (can be switched off in Settings).

**English** | [Čeština](README.cs.md) | [Deutsch](README.de.md) | [Español](README.es.md) | [Français](README.fr.md) | [Polski](README.pl.md)

## [⬇️ Download OpenOars](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip)
Always the latest tested version, 20 MB ZIP for Windows and Linux. Unpack it and open `START.bat` or `start.sh`.

| Simple | Pro |
|---|---|
| ![Simple](docs/en/simple.png) | ![Pro](docs/en/detailed.png) |
| **Making** | **Done** |
| ![Making](docs/en/making.png) | ![Done](docs/en/done.png) |

> **Alpha version.** Things can still break and change. Please report problems in Issues.

## What it does

- **Video from text or from a picture**, up to 1344 × 768 (or Full HD and 4K, sharpened by a small AI model). Small faces of invented people are computed once more in detail. A built-in dictionary of about 1100 things tells the model how they really look (“a fox” → orange-red fur, black legs…). You can load add-ons (LoRA) and [teach your own](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/uceni/README.md).
- **Videos up to 3 minutes made of scenes.** Every scene (up to 20 seconds, the length can be left to the program) has its own text and, if you like, its own photo at the start and at the end. A scene without a photo either continues the previous one or starts with a cut.
- **Simple, Custom and Pro**: a text and one button; or format, quality up to 4K, speech, music and your own sounds; or everything by hand.
- **Clip from shots**: My videos → Join into a clip joins your shots with transitions and your own song.
- **Cinematic or realistic** look, smooth edges and light sharpening. The window always shows one thing: the assignment, the making, the finished video.
- **Hints while you write**: what tends to go wrong and buttons for camera, light, weather and style.
- **Report** a problem or an idea from the program; you see the text first and send it yourself on GitHub.
- **Speech** in English, Czech, Slovak, German, Polish, Spanish and French. The voice is picked from the context: a grandma sounds like a grandma, a giant like a giant.
- **Music**: just write "cheerful tavern music plays in the background".
- **Sounds** made from the description.
- **Just a picture**: one photo instead of a video, which you can animate afterwards with one button.
- **A small AI adds the scene** (place, light, movement) when your description is short. You see what it added and can change it, erase it or switch it off. It runs on your computer and downloads 4.5 GB the first time.
- **Learns from its own tries**: after the sketch the check says what is missing, another description is tried and the program remembers which one helped for which thing. Next time it begins with that one.
- **Edits of a finished video**: cut the ends, change the speech, voices, music, sounds and volumes without computing the picture again. The original stays.
- **Repair of one place**: mark it with the mouse and write what should be there. Only that part is computed again, larger and with more detail, and put back with soft edges. When the thing moves, the repair follows it. For videos made in OpenOars.
- **Learns from your edits**: when you make the same change twice, it asks whether to do it that way from now on. Everything learnt stays on your computer (`engine/pouceni.json`), can be forgotten in Settings, or the learning can be switched off.
- **Changes by a text**: open a finished video, press **Edit video** and write for example "cut to the first 5 seconds, speed up 2×, mute, add the title "Hello"". The original stays.
- **Progress you can follow**: steps, per cent, a countdown and a preview. While downloading it shows what is being downloaded, how much is done and how long it will take. After a restart it continues where it stopped.
- **Settings by your graphics card** and a window in English, Czech, German, Polish, Spanish and French.

## How to use the new features

New in 0.5: three modes, a small local AI that writes the scene and repairs what is missing, clips with transitions and a song, smoother edges. [Testers wanted](https://github.com/machr458-source/OpenOars/issues/2)!

New in 0.4.8: moving blinds, shutters and garage doors, a check taught on 100 000 photos, and a change that fails no longer replaces your video. Items marked 🧪 are experimental, so reports are welcome. Changing the sky or the ground works best; adding a thing often fails and then takes about 10 minutes.

| I want to… | Do this |
|---|---|
| **show a blind, a shutter or a garage door moving** | Just write it: "a white house, the screen blind slowly comes down", "the garage door opens". Works down and up. Awnings and slatted blinds do not move reliably yet. |
| **add, change or remove something in a finished video** 🧪 | **Edit video** → pick the video → write "add clouds to the sky", "change the lawn to snow", "remove the table". The program finds the place by itself and leaves the rest alone. For videos made in OpenOars, up to 20 s. |
| **choose the place myself** 🧪 | **Edit video** → **Speech, music, sounds, repair a spot** → **Repair a place** → draw a rectangle → **Add or change what I describe** |
| **have the video checked against my text** 🧪 | It is on by itself. When something is missing in the rough picture, the program tries another one, and tells you on the finished page what it still did not find. Off: **Pro** → **Watch the description** |
| **get a sharper, calmer picture** | **Pro** → **Frame rate** → **24 frames per second** (takes longer) |
| **use an add-on (LoRA)** | **Settings** → **Add-ons (LoRA)** → **Add an add-on**. Only for LTX-Video 0.9.x, `.safetensors`. |
| **teach my own add-on** 🧪 | your own videos without people, see [vyvoj/uceni/README.md](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/uceni/README.md) |
| **use the big model with 8–10 GB** 🧪 | **Settings** → **Use the big model** (needs 16 GB of RAM, several times slower) |
| **let it learn overnight** 🧪 | **Settings** → **Night learning** → **Learn when the card is free**, and leave the window open. A change is used only after it passes two exams. |
| **make a video on a weak computer** | Nothing to set. Without a card, or with less than 6 GB, the program picks the **Saving** quality by itself. |
| **help with tuning** | **Settings** → **Help with development**, then make two attempts and pick the better one. Nothing is sent until you send it yourself. |
| **control the window by keyboard** | Tab moves, Enter or Space presses, Esc closes. |

## What you need

| | |
|---|---|
| System | Windows 10 or 11; Linux x86-64 (experimental) |
| Graphics card | NVIDIA, or AMD on Linux (ROCm, not tested yet), 6 GB or more; **12 GB recommended**. Without a card the video runs on the processor, which is very slow. With 8 to 10 GB you can switch on the big model in Settings (better picture, slower; needs 16 GB of RAM) |
| Disk | about 50 GB free |

On an RTX 3060 12 GB, five seconds in the best quality take about 2.5 to 4 minutes.

## Start

1. [Download the ZIP](https://github.com/machr458-source/OpenOars/archive/refs/heads/stable.zip) and unpack it.
2. Windows: run `START.bat`. Linux: double-click `start.sh` and choose **Execute**, or run `bash start.sh` in a terminal (SteamOS: desktop mode only); later just click `OpenOars.desktop`. The first start downloads about 5 GB of programs, the models follow with the first video.
3. Write what should happen and press **Create video**.

Windows may warn that the program is from an unknown publisher, because it has no paid signature. Click **More info** → **Run anyway** only if you downloaded it from this page.

Uninstall: delete the folder.

## Limits on purpose

- Pictures with people are refused, so nobody can animate a photo of a real person.
- Nudity and sexual content are refused: in the text, in the photos and in the finished video before it is saved.
- At the first start the program shows short rules and asks you to confirm them.

Please keep both when you build on this project.

Every new video carries two marks that it was made with AI: a machine-readable note in the file (XMP, IPTC digital source type) and an invisible mark in the picture and in the sound, which usually survives a smaller copy or another compression. The marks contain nothing about you or your computer. **Settings → AI mark** finds them in any video. Please do not remove them.

> ⚠️ **You are responsible for what you make.** Respect other people's rights, privacy and the law, and do not present generated videos as real footage. The program comes without any warranty (see the licence).

## Privacy and rules

Nothing you make is sent to the authors. The program goes online only for models, libraries and new versions.

[Privacy](PRIVACY.md) · [Acceptable use](ACCEPTABLE-USE.md) · [Disclaimer](DISCLAIMER.md)

## Licence

OpenOars itself is under the **GPL-3.0-or-later**. The models have their own licences, see [LICENCES.md](LICENCES.md). With the default settings the results can also be used commercially; the only exception is the option "Sounds: from the picture".

## For developers

`python vyvoj/tests/test_all.py` runs the quick tests without the big models. GitHub runs them on a clean Windows and Linux after every change. Working notes are in [vyvoj/NOTES.cs.md](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/NOTES.cs.md) (in Czech).

A new language needs only a new block in `engine/jazyky.json`.
