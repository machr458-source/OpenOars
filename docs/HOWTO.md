# How to use OpenOars

**English** | [Čeština](cs/HOWTO.md) · [Back to the main page](../README.en.md)

🧪 = experimental, reports are welcome.

| I want to… | Do this |
|---|---|
| **ask why the video turned out as it did** | **Help**: "Why is there no sound?", "Why is it blurred?" The answer comes from the notes about your video. |
| **have the video corrected** 🧪 | **Help** → write what is wrong in your own words, for example "the ship is too small" → **Fix it and make it again** |
| **keep the same character in every scene** 🧪 | **+ Characters** → describe one, pick a picture, then use the name in the scenes |
| **make it faster** | **Pro** → **Picture**: one attempt instead of two, and no first picture by FLUX |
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

## Everything it can do

- **Video from text or from a picture**, up to 1344 × 768 (or Full HD and 4K, sharpened by a small AI model). Small faces of invented people are computed once more in detail. A built-in dictionary of about 1100 things tells the model how they really look (“a fox” → orange-red fur, black legs…). You can load add-ons (LoRA) and [teach your own](https://github.com/machr458-source/OpenOars/blob/main/vyvoj/uceni/README.md).
- **Videos up to 3 minutes made of scenes.** Every scene (up to 20 seconds, the length can be left to the program) has its own text and, if you like, its own photo at the start and at the end. A scene without a photo either continues the previous one or starts with a cut.
- **Simple, Custom and Pro**: a text and one button; or format, quality up to 4K, speech, music and your own sounds; or everything by hand.
- **Clip from shots**: My videos → Join into a clip joins your shots with transitions and your own song.
- **Cinematic or realistic** look, smooth edges and light sharpening. The window always shows one thing: the assignment, the making, the finished video.
- **Hints while you write**: what tends to go wrong and buttons for camera, light, weather and style.
- **Report** an error or an idea with one click, no account needed. Only the text you see beforehand is sent and only the author of the program will see it. A report never leaves by itself.
- **Speech** in English, Czech, Slovak, German, Polish, Spanish and French. The voice is picked from the context: a grandma sounds like a grandma, a giant like a giant.
- **Music**: just write "cheerful tavern music plays in the background".
- **Sounds** made from the description.
- **Just a picture**: one photo instead of a video, which you can animate afterwards with one button. FLUX draws it and only about 5 GB is downloaded the first time. It works without a graphics card too, with 8 GB of RAM; one picture then takes about 3 to 10 minutes, on a weak dual-core laptop over 20 minutes, and is smaller (896 × 512, or 640 × 384 with 8 GB of RAM).
- **A small AI adds the scene** (place, light, movement) when your description is short. You see what it added and can change it, erase it or switch it off. It runs on your computer and downloads 4.5 GB the first time.
- **Learns from its own tries**: after the sketch the check says what is missing, another description is tried and the program remembers which one helped for which thing. Next time it begins with that one.
- **Edits of a finished video**: cut the ends, change the speech, voices, music, sounds and volumes without computing the picture again. The original stays.
- **Repair of one place**: mark it with the mouse and write what should be there. Only that part is computed again, larger and with more detail, and put back with soft edges. When the thing moves, the repair follows it. For videos made in OpenOars.
- **Learns from your edits**: when you make the same change twice, it asks whether to do it that way from now on. Everything learnt stays on your computer (`engine/pouceni.json`), can be forgotten in Settings, or the learning can be switched off.
- **Changes by a text**: open a finished video, press **Edit video** and write for example "cut to the first 5 seconds, speed up 2×, mute, add the title "Hello"". The original stays.
- **Progress you can follow**: steps, per cent, a countdown and a preview. While downloading it shows what is being downloaded, how much is done and how long it will take. After a restart it continues where it stopped.
- **Settings by your graphics card** and a window in English, Czech, German, Polish, Spanish and French.
