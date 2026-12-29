# Models and libraries

No model is part of this repository. Each one is downloaded from its official source the first time it is needed.
This is an overview, not legal advice. Please read the original terms.

| Part | Used for | Licence | Commercial use |
|---|---|---|---|
| [LTX-Video 0.9.8](https://huggingface.co/Lightricks/LTX-Video) ([13B](https://huggingface.co/Lightricks/LTX-Video-0.9.8-13B-distilled), [GGUF](https://huggingface.co/QuantStack/LTXV-13B-0.9.8-distilled-GGUF)) | video | LTX-Video open weights licence | free below 10 million USD of yearly revenue; its use restrictions apply to you too |
| [T5 v1.1 XXL encoder](https://huggingface.co/city96/t5-v1_1-xxl-encoder-bf16) | understanding the description | Apache-2.0 (original model by Google; the page of this repackaged copy names no licence) | yes |
| [Opus-MT](https://huggingface.co/Helsinki-NLP) | translation to English | Apache-2.0 (please check the page of each language) | yes |
| [YOLOS small](https://huggingface.co/hustvl/yolos-small) | refusing pictures with people | Apache-2.0 | yes |
| [CLIPSeg](https://huggingface.co/CIDAS/clipseg-rd64-refined) | finding a place in the picture by a word. The small file `engine/zvuk/kontrola.safetensors` is what it learnt in OpenOars (its decoder and a part of its eyes) on Open Images and from the answers of Qwen3.5 2B | Apache-2.0 | yes |
| [Qwen3.5 2B](https://huggingface.co/Qwen/Qwen3.5-2B) | small AI: writes the scene and looks at the sketch when the check hesitates | Apache-2.0 | yes |
| [NSFW image detection](https://huggingface.co/Falconsai/nsfw_image_detection) | refusing nudity in pictures and videos | Apache-2.0 | yes |
| [Real-ESRGAN general x4v3](https://github.com/xinntao/Real-ESRGAN) | sharper Full HD and 4K | BSD-3-Clause, © 2021 Xintao Wang | yes |
| [YuNet](https://huggingface.co/opencv/face_detection_yunet) | finding small faces to refine | MIT, © 2020 Shiqi Yu | yes |
| [SFace](https://huggingface.co/opencv/face_recognition_sface) | does an invented person stay the same in the next shot (on trial) | Apache-2.0 | yes |
| [Piper](https://github.com/OHF-Voice/piper1-gpl) | speech | GPL-3.0-or-later | yes |
| [ACE-Step 1.5 XL turbo](https://huggingface.co/ACE-Step/acestep-v15-xl-turbo-diffusers) | music | MIT | yes |
| [MOSS-SoundEffect 2.0](https://huggingface.co/OpenMOSS-Team/MOSS-SoundEffect-v2.0) | sounds from the description | Apache-2.0 | yes |
| [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) ([small form](https://huggingface.co/unsloth/FLUX.2-klein-4B-GGUF)) and [Qwen3 4B](https://huggingface.co/Qwen/Qwen3-4B-GGUF) | pictures with constant characters (on trial) | Apache-2.0 | yes |
| [MOSS-TTS-Local-Transformer 1.5](https://huggingface.co/OpenMOSS-Team/MOSS-TTS-Local-Transformer-v1.5) and [MOSS-Audio-Tokenizer 2](https://huggingface.co/OpenMOSS-Team/MOSS-Audio-Tokenizer-v2) | natural speech (on trial) | Apache-2.0 | yes |
| [MMAudio](https://github.com/hkchengrex/MMAudio) | sounds from the picture (optional) | code MIT, weights **CC BY-NC 4.0** | **no** |
| [DFN5B-CLIP](https://huggingface.co/apple/DFN5B-CLIP-ViT-H-14-384) | part of MMAudio | Apple research licence | **no, research only** |
| [BigVGAN v2](https://huggingface.co/nvidia/bigvgan_v2_44khz_128band_512x) | part of MMAudio | MIT | yes |
| [Open Images](https://storage.googleapis.com/openimages/web/index.html) | photos the check was taught on (`vyvoj/uceni/kontrola.py`, about 100 000 of them); the photos are not part of the program, only what the check learnt from them | marks CC BY 4.0 (Google LLC), photos listed as CC BY 2.0 by their authors | yes, with credit |
| `engine/zvuk/knihovna.gz`, 54 000 things that can be seen, from [WordNet 3.0](https://wordnet.princeton.edu) (WordNet 3.0 Copyright 2006 by Princeton University, all rights reserved; its licence allows any use with this notice) and [Wikipedia](https://en.wikipedia.org), also the [simple one](https://simple.wikipedia.org) | what a thing is and where it belongs | WordNet licence; the file as a whole CC BY-SA 4.0 | only first sentences and sentences about look and place were taken, shortened; the article has the name of the thing |
| `engine/zvuk/slova/*.gz`, lists of the most used words from [wordfreq](https://github.com/rspeer/wordfreq) by Robyn Speer (data from Wikipedia, OpenSubtitles, SUBTLEX, [Google Books Ngrams](http://books.google.com/ngrams) and others) | autocorrection | CC BY-SA 4.0 | shortened and cleaned; the files stay under the same licence |
| `engine/zvuk/slovnik_wiki.txt`, texts from [Wikipedia](https://en.wikipedia.org) (English and Simple English) | dictionary of looks | CC BY-SA 4.0 | the file stays under the same licence; every line names its article |

### Rules of the video model

The LTX-Video licence applies to everyone who makes a video with OpenOars. Among other things it forbids imitating other people without their consent (deepfakes), harassment, and spreading generated content without saying clearly that a machine made it. So when you publish a video, write that it was made with AI.

## Voices ([rhasspy/piper-voices](https://huggingface.co/rhasspy/piper-voices))

| Voices | Licence |
|---|---|
| cs jirka, sk lili, de thorsten, de kerstin, pl darkman, pl gosia, es davefx, fr gilles, en joe | CC0 |
| en john, en kristin, en cori | public domain |
| cs kasandra (Ondřej Šimek) | CC BY 4.0, credit needed |
| fr siwis | CC BY 4.0, credit needed |
| es sharvard | CC BY 3.0, credit needed |

When a voice needs credit, OpenOars saves a text file with it next to the video.

## Code in this repository from other projects

- `engine/zvuk/mmaudio`: MMAudio, MIT, with parts of BigVGAN, Synchformer and Motionformer (licence files are next to the code)
- `crisp` in `engine/zvuk/zvetsi.py`: rewritten from RCAS of AMD FidelityFX Super Resolution 1.0, MIT, © 2021 Advanced Micro Devices, Inc.
- `engine/zvuk/mossfx`: OpenMOSS MOSS-TTS, Apache-2.0, shortened
- [OpenCV](https://github.com/opencv/opencv-python) is installed with the program (Apache-2.0)
- `engine/zvuk/einops`: einops, MIT
