# OpenOars – AI Video Creator

Turn a sentence (and a picture, if you like) into a short video with speech, music and sounds.
Everything is computed **on your own computer**. No account, no fees, nothing is uploaded. It only goes online to download models and to ask GitHub for a new version at start (can be switched off in Settings).

[Česky](README.cs.md)

![OpenOars window](docs/window.png)

> **Early version.** Please report problems in Issues.

## What it does

- **Video from text or from a picture**, up to 1344 × 768 (upscaled Full HD is optional).
- **Long videos up to 3 minutes.** They are computed in parts of about 5 seconds and joined; every part continues the motion of the previous one. An empty line in the description makes a cut.
- **Speech** in English, Czech, Slovak, German, Polish, Spanish and French. The voice is picked from the context: a grandma sounds like a grandma, a giant like a giant.
- **Music**: just write "cheerful tavern music plays in the background".
- **Sounds** made from the description.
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
