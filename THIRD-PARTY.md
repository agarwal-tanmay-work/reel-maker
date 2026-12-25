# Parts made by other people

The instructions, the engine and the scenes were written for this project. These free parts come from others.

| Part | Where | Made by | Licence |
| --- | --- | --- | --- |
| Model that cuts people out | `motion/models/rvm_mobilenetv3_fp32.onnx` | [RobustVideoMatting](https://github.com/PeterL1n/RobustVideoMatting) | GPL-3.0 |
| Face finder | `motion/models/yunet.onnx` | YuNet, from [OpenCV Zoo](https://github.com/opencv/opencv_zoo) | MIT |
| Typefaces | `motion/fonts/` | Their designers, through [Google Fonts](https://github.com/google/fonts) | SIL Open Font License 1.1 (`motion/fonts/OFL.txt`) |
| Paper textures | `motion/tex/` | [ambientCG](https://ambientcg.com/) | CC0 |
| Sound recordings | `motion/sfx/`, all except `hf_*` | Freesound contributors | CC0 |
| Sound effects | `motion/sfx/hf_*.wav` | The set that comes with HyperFrames, from Pixabay | Pixabay Content License |
| 1921 catalogue houses | `examples/triangle/art/` | Sears, Roebuck and Co., through Wikimedia Commons | No known restrictions, see `examples/triangle/credits.txt` |
| Footage in the space and cookbook reels | `showcase/`, `examples/` | NASA | Public domain. NASA does not endorse this project |
| Footage in the real-estate reel | `showcase/`, `examples/triangle/` | A friend, @RealtywithSaksham | Theirs. Rebuilt here as a private test |

Used, but not included here: ffmpeg, Skia, faster-whisper, OpenCV, ONNX Runtime and the MIT-licensed [video-editing-skill](https://github.com/social-media-skills/video-editing-skill). The quick plain edit can also use recipes from Naomi's Editing Cookbook, which may not be passed on, so they are only mentioned.

## Before making this repository public

1. Ask the friend, or remove `showcase/3-real-estate.*` and `examples/triangle/`.
2. Remove `motion/sfx/hf_*.wav`: the Pixabay licence allows them inside videos, not as files to download.
3. Check what GPL-3.0 asks of you for the cut-out model, or have people download it from its own page.
