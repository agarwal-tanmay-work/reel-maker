# The quick, plain edit

Only when the user asks for something simple or fast ("just add captions", "just cut the pauses"). For anything called a reel, a proper edit, or motion, use the designed way in SKILL.md: a plain edit is what they rejected before.

Do steps 1 and 2 of SKILL.md (with `"punch_in": 1.12` in `edit.json`, so cuts look meant), then:

## Captions

```
PY R captions FOLDER [--font "Franklin Gothic Demi Cond"] [--size 88] [--case as-is] [--accent F2C14E] [--skip 15.0-16.9]
```

Look at the sheet. Words sit under the chin, clear of Instagram's buttons. To move a line break, put `"break": true` on the word before it in `words.json`; `"accent": true` colours a word, one every ten seconds or so. `--skip` where other words are on screen. Hindi script: Nirmala UI with `--bold`.

## Build once

```
PY R build FOLDER FOLDER/final.mp4 --zoom 0-3.7:1.15 --zoom 26-30:1.1:slow --put "their photo.jpg@22.4-24.6" --sound click-soft@15:-22
```

Everything goes in together, so the picture is compressed only once more. `--zoom` tightens around the face and lands on the nearest cut or phrase; `:slow` eases in. If it prints a NOTE that the framing changes mid-phrase, use a time it suggests. `--put` shows a photo or clip while the voice runs on.

`PY R piece FOLDER 15.0 16.9 name` cuts out a bit with its word times, for one of the installed single effects (`imagepop`, `slideup`, `titlestack`, `printcutaway`, `photobehind`, `clipsonwhite`, `gridmat`, `textbehind`). Always give those `--font` with a full path, look at a still first, and put `PYTHONPATH="C:/Users/priya/.claude/skills/reel/scripts/cutout"` in front of the ones that cut the person out. For a chart or map made with HyperFrames read `graphics.md`.

## Check and hand over

`PY R qa FOLDER/final.mp4 --expect SECONDS`, then look at both sheets. Cover: `PY R cover FOLDER 12.9 "MY DREAM JOB / IN DEEP SPACE"`.

Changes: an effect, zoom or sound means `build` again; caption words or look means `captions` then `build`; something cut or brought back means `edit.json` and everything after it (`words` writes a fresh `words.json`; earlier fixes are in `words.before.json`).
