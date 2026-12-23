<p align="center"><img src="docs/logo.png" alt="OpenOars – AI Video Creation" width="480"></p>

# OpenOars – AI Video Creator

Turn a sentence (and a picture, if you like) into a short video with speech, music and sounds.
Everything is computed **on your own computer**. No account, no fees, nothing is uploaded. It only goes online to download models and to ask GitHub for a new version at start (can be switched off in Settings).

[Česky](README.cs.md)

![OpenOars, Simple](docs/window.png)
![OpenOars, Detailed](docs/window2.png)

> **Early version.** Please report problems in Issues.

## What it does

- **Video from text or from a picture**, up to 1344 × 768 (upscaled Full HD is optional).
- **Videos up to 3 minutes made of scenes.** Every scene (up to 20 seconds, the length can be left to the program) has its own text and, if you like, its own photo at the start and at the end. A scene without a photo either continues the previous one or starts with a cut.
- **Simple and Detailed**: a text and one button, or scenes, sound and picture sorted into three parts. The window always shows one thing: the assignment, the making, the finished video.
- **Hints while you write**: what tends to go wrong and buttons for camera, light, weather and style.
- **Report** a problem or an idea from the program; you see the text first and send it yourself on GitHub.
- **Speech** in English, Czech, Slovak, German, Polish, Spanish and French. The voice is picked from the context: a grandma sounds like a grandma, a giant like a giant.
- **Music**: just write "cheerful tavern music plays in the background".
- **Sounds** made from the description.
- **Edits of a finished video**: cut the ends, change the speech, voices, music, sounds and volumes without computing the picture again. The original stays.
- **Repair of one place**: mark it with the mouse and write what should be there. Only that part is computed again, larger and with more detail, and put back with soft edges. For videos made in OpenOars.
- **Learns from your edits**: when you make the same change twice, it asks whether to do it that way from now on. Everything learnt stays on your computer (`engine/pouceni.json`), can be forgotten in Settings, or the learning can be switched off.
- **Progress, preview and time left** while it works, and it continues after a restart.
- **Settings by your graphics card** and a window in English, Czech, German, Polish, Spanish and French.

## What you need

| | |
|---|---|
| System | Windows 10 or 11; Linux x86-64 (experimental) |
| Graphics card | NVIDIA, 6 GB or more; **12 GB recommended** |
| Disk | about 50 GB free |

On an RTX 3060 12 GB, five seconds in the best quality take about 2.5 minutes.

## Start

1. Download the ZIP (green **Code** button → **Download ZIP**) and unpack it.
2. Windows: run `START.bat`. Linux: run `bash start.sh` in a terminal. The first start downloads about 5 GB of programs, the models follow with the first video.
3. Write what should happen and press **Create video**.

Uninstall: delete the folder.

## Limits on purpose

- Pictures with people are refused, so nobody can animate a photo of a real person.
- Nudity and sexual content are refused.

Please keep both when you build on this project.

## Licence

OpenOars itself is under the **GPL-3.0-or-later**. The models have their own licences, see [LICENCES.md](LICENCES.md). With the default settings the results can also be used commercially; the only exception is the option "Sounds: from the picture".

A new language needs only a new block in `engine/jazyky.json`.
