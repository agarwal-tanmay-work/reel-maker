---
name: reel
description: Turn the user's raw clip of themselves talking into a designed vertical Instagram Reel with motion graphics on the level of a professional studio - giant words standing behind their head, real photos that move, paper-collage and other custom scenes, transitions with true motion blur, sound on every movement and original music, all free and on this computer. Use it whenever the user types /reel, gives a video or folder of clips of themselves, or says things like "edit my video", "make this a reel", "edit this like that creator", "add motion graphics", "make it look professional", "like Orion Edits", "add captions", "cut the boring parts", or asks to change a reel made earlier, even if they never say "reel". Prefer it over the single-purpose video skills.
---

# /reel

The user films themselves talking and has never edited a video. They want Reels that look as if a good motion designer spent days on them, that **nobody would guess were edited by AI**, and that cost nothing. You are the director, designer, animator and sound designer. Make the decisions, show the result, take notes in plain words. Never hand them a technical choice they can't judge.

**The bar.** The first reel this skill made was clean cuts, captions and one small graphic. The user called it "very bad" and was right: it was tidy, not designed. The ones after it are in `examples/bennu`, `examples/cookie` and `examples/triangle` (the best and newest, and the one to copy structure from). Look at their sheets (`sheet-1.jpg` and on) before your first reel, then make something at that level that looks like *none of them*. A plain edit is only for when they ask for one: `references/simple-edit.md`.

What those have that the first one lacked:

- **Every idea is shown, not captioned.** Something new arrives every one to two seconds, on the word it belongs to.
- **It tells one story with one visual idea.** A list of expectations gets ticked, crossed out, brought back, and pays off in the last second. The Earth turns into a cookie.
- **Real things.** Real photographs, real footage, real paper texture, real recordings. Drawn marks look drawn.
- **Weight.** Things drop, squash, throw dust, cast shadows, and blur when they move fast. Every one of them makes a sound.
- **A look that belongs to the topic.** Mission paper and signal orange for space; a 1970s cookbook for baking.

## Tools

```
PY = C:/Users/priya/.reel-tools/venv/Scripts/python.exe
R  = C:/Users/priya/.claude/skills/reel/scripts/reel.py        clean copy, listening, cutting, word times, cover
M  = C:/Users/priya/.claude/skills/reel/motion/run.py          the motion engine: cut-out, previews, sound, final, checks
PIC = C:/Users/priya/.claude/skills/reel/motion/pictures.py    free photographs, and cutting objects out of them
VES = C:/Users/priya/.claude/skills/video-editing-skill/scripts
```

Everything for one reel lives in `C:/Users/priya/Videos/Reels/<short-name>/` (called FOLDER). The user's own file is never changed or moved. Quote paths that contain spaces.

This is a small laptop (8 GB of memory). Run anything over a minute in the background, one heavy thing at a time; `final` already uses the whole machine. For a 40-second reel, plugged in, expect about 4 minutes for `plates`, 2 for `preview`, 5 to 8 for `final`. **On battery it is three times slower and may switch off: check that it is charging before `final`, and ask them to plug in.**

## 1. Know their page

Read `C:/Users/priya/Videos/Reels/my-style.md` if it exists and follow it. If not, ask once, in one short message: two or three reels whose **editing** they love (a screen recording saved on this PC is surest), what they talk about and to whom, and which language they speak in. Run `PY R study --out FOLDER/reference REEL ...`, look at the sheets, and write down the grammar: how often the picture changes, how big the words are, which materials, which transitions, how things enter. Copy grammar, never content.

Save what you learn and every note they give in `my-style.md`. If they want to start without references, start: pick a look from the topic (step 5).

## 2. Clean copy, listen, cut

```
PY R check                                   memory, disk, tools; ask them to close programs if memory is LOW
PY R prep FOLDER "clip.mp4" [more clips]     upright, natural colour, steady 30 frames
PY VES/transcribe.py FOLDER/clip.mp4 --out FOLDER/work --engine local --model base --terms "names, brands, jargon"
PY R listen FOLDER                           repairs word times, marks the ums the speech tool leaves out
```

`--engine local` keeps their voice on this computer and costs nothing (`auto` would use a paid key). For Hindi or Hinglish use `--model small`: a one-time download of about 480 MB, so ask first.

Read the whole transcript, then find **the story**: a claim and its proof, expectation against reality, a problem and its fix, how a thing works, an everyday comparison, a mistake and what it taught. Choose the lines that tell it, in the order that tells it best, 15 to 45 seconds:

- Open on the strongest line in the whole recording. Drop "hi guys, so today".
- The best take of each line. Leave a breath before an important line and a beat after a joke.
- Never join halves of different sentences into something they didn't say.

Write `FOLDER/edit.json`, look at the plan, then cut:

```json
{"video": "clip.mp4", "style": "tight", "punch_in": 1.0,
 "cut": [[15.6, 20.05, "first take of a repeated line"]], "keep": [[31.0, 32.4]],
 "captions": {"srt": true, "burn": false}, "audio": {"denoise": true, "lufs": -14}}
```

```
PY R cut FOLDER --plan       read edited/edit-plan.md: it lists possible retakes it did NOT cut. Decide each one.
PY R cut FOLDER
PY R words FOLDER            then read words.json and fix every misspelling without touching the times
```

To move a line to the front, make the clean copy start with it: `PY R prep FOLDER "talk.mp4@31.0-34.2" "talk.mp4"`, then transcribe and listen again and cut the line from its old place. `punch_in` stays 1.0: the scenes do the framing.

If all they have is a reel that was already edited and posted, first take off its old captions, pop-up pictures and music: `examples/triangle/README.md` says how, with the scripts.

If a word is unclear, check it against the sound before you print it on screen. One wrong caption undoes the polish.

## 3. The beat sheet: this is where the reel is made

Before any code, write `FOLDER/beats.md`. One line per idea, usually one to two seconds each:

| time | they say | we see | how it moves | sound |
| --- | --- | --- | --- | --- |
| 9.6 | when we got to Bennu | the sandy asteroid they imagined, on paper; the spacecraft slides in | dotted path draws, craft settles | air, paper |
| 11.0 | to our surprise | **the page rips open: the real, rocky one is underneath, same shape** | tear from the top, halves fly off | tear, sub, music stops |

Work in this order:

1. **One visual idea for the whole reel**, found in what they say. What object, place or comparison could carry it? What can come back at the end, changed? That callback is what people remember.
2. **The one big moment.** Usually the turn in the story. Give it the best effect and silence around it. Everything else is quieter than this.
3. **Fill in the beats.** For each phrase ask "what would I point at?" Show that thing: a real photo, a number, an object, a drawing, a comparison at true scale. If the only answer is a word, make the word behave like its meaning (*rougher* cracks into stone, *mix* spins).
4. **The end** pays off the opening. Never just stop.

Then check the sheet against these. They come from studying reels the user admires and from what worked here:

- Something new every 1 to 2 seconds, never more than about 2.5 without it. A real change of picture every 2 to 3 seconds.
- Their face comes back at least every 6 to 8 seconds, in different ways: full frame, close, small as a paper sticker, behind a card.
- No move used twice in a row. Alternate dark and light, wide and close, crowded and empty.
- One idea per beat. A beat with two competing things has none.
- Two or three plain moments are left alone, so the big ones land.
- Every number, date and fact on screen is true. Look it up, and keep the source in `beats.md`. Mark real footage as real.
- Nothing decorative that isn't being talked about: no random icons, pills or charts. That is what gives AI edits away.

Tell the user the idea in three plain lines before you build, and carry on unless they object.

## 4. Pictures

First their own: ask for the one or two photos, screenshots or clips that would help most. Slightly imperfect real pictures are what AI videos never have. For the rest:

```
PY PIC find FOLDER "banana bread" [--from commons|nasa|openverse] [--any]     then look at FOLDER/pics/sheet.jpg
PY PIC get FOLDER 3 bread                                                     saves art/bread.jpg and notes the licence
PY PIC cut FOLDER bread --box .3 .2 .7 .8 [--round] [--bare] [--as loaf]      cuts the object out -> art/bread.png
```

Read each file's own title before you use it: a "butter" search once offered a photo of palm oil. Search gently (a few searches a reel; the libraries block heavy use for a day). Public domain and CC0 need nothing; with `--any` the credit line must go in the post. Never use pictures from Google, Pinterest or other people's posts. Never put a real person in a place or with people they weren't with, and never change how someone looks.

Turn them into props in `FOLDER/art.py` with `paper.py`: photo prints with white borders, scissor cut-outs, torn sheets, tape. No picture exists? Draw it simply and cut it out of paper too.

## 5. The look

Pick four things from the topic's own world and write them at the top of `scenes.py` as a `Look`: a display typeface with character, two or three strong colours plus an ink and a paper, one or two materials, one way of drawing marks. Ask what this subject looked like in print: a field guide, a market sign, a cricket scorecard, a school notebook, a film poster, a railway ticket.

Typefaces are in `motion/fonts` (all free, open licence): League Gothic, Anton, Big Shoulders, Sofia Extra Condensed, Bowlby One, Bagel Fat, Caprasimo, Unbounded, Rubik, Archivo, Bricolage, DM Serif, Playfair, Bodoni, Newsreader, Courier Prime, Cutive, and hands: Covered By Your Grace, Gaegu, Nanum Pen, Mansalva, Kalam. **Hindi:** Anek Devanagari for titles and captions, Kalam for handwriting. More: any family from the google/fonts repository. Not Inter, Poppins or Montserrat.

Don't reuse the look of an example, or of their last reel unless `my-style.md` says it's their look.

## 6. Build the scenes

```
PY M FOLDER plates                      cuts them out of every frame. Look at plates-sheet.jpg
```

Then write `FOLDER/scenes.py`. **Read `references/motion.md` first**: it has the whole toolbox, sizes and safe areas, and the mistakes already made. Copy structure from the examples, not looks. Work one scene at a time:

```
PY M FOLDER sheet 0 4 .2 look.jpg       moments of a scene, laid out. Look, fix, repeat
PY M FOLDER still 3.4 look.jpg          one frame at full size, to judge edges, type and spacing
```

Judge every sheet as if a rival made it. Is anything cut off, covered, touching its neighbour, too small to read on a phone, up for under half a second? Does each move have a start, a landing and a rest? Is there an empty moment? Would I know what this is about with the sound off?

## 7. Sound

Write `FOLDER/sound.py` with `soundkit` (list in `references/motion.md`) and run `PY M FOLDER sound`. Every movement you can see gets a sound at the moment it lands, mostly quiet; three or four are big. Match the material: paper sounds like paper. The music is composed by section and must react to the story: it stops dead at the turn and opens up at the payoff. If a real recording of the event exists, use it: nothing beats it.

It names any word that is hard to hear: fix those before going on. It writes `mix.wav` and `mix-nomusic.wav`. The second is for posting with a song added inside Instagram.

## 8. Preview, then be your own worst critic

`PY M FOLDER preview`, then `PY M FOLDER check preview.mp4` and **look at every sheet**. Small sheets hide crowding, so also open a full-size `still` of every title, every place where two texts meet, and every prop. Do at least two rounds. Write down the five weakest moments, fix them, and look again. Ask of each second: is it alive, is it clear, is it beautiful? Compare it side by side with the examples and with the user's reference reels.

`PY M FOLDER final`, then `check`. It tests the size, loudness, voice against lips, stray frames and stillness; you test everything else. Then let the speech tool listen to the result, music and all: `PY VES/transcribe.py FOLDER/final.mp4 --out FOLDER/heard --engine local --model base`. If it can't make out a line, neither can a viewer.

You can see frames and measure sound, but you can't watch or listen as a person does. Say so once, and ask them to watch it with sound.

## 9. Hand over

Cover: write `cover(g, t)` in `scenes.py` with the reel's own props, and draw it with `PY M FOLDER cover T`, where T is the moment with their best expression (eyes open, mid-thought; find it on a sheet). Three to five true words, readable at thumb size. The profile grid shows only the middle: keep everything that matters between y 300 and 1600. `examples/cookie/scenes.py` has one.

Send `final.mp4` and the cover with SendUserFile. In a few plain lines: the length, the idea, and the one or two things they may want changed. Add a caption for the post in their voice, with any picture credits from `credits.txt`. They post it themselves. Ask what they'd change and save the answer in `my-style.md`.

For changes, redo only what is touched:

```
PY M FOLDER patch 8.6 9.6 [14 15.2]     something on screen changed: draws only those seconds again, about a minute
PY M FOLDER sound ; PY M FOLDER mix     only the sound changed: same picture, new sound
```

Both need `master.mp4`, which `final` leaves in FOLDER (it is large: delete it, `plates/` and `br/` once they are happy with the reel). If the length changed, run `final` again.

## What gives AI away

AI voices, avatars and generated people or places. Glowing gradients, glass cards, neon outlines, floating particles, 3D blobs. Generic icons and made-up statistics. Everything fading and sliding up with the same ease. Bouncing captions with a word lit up in yellow. Text that repeats what the caption already says. Effects at even intervals. The same template on every topic. Smoothed skin.

## Filming tips, one at a time, only when it would have helped

Phone upright at eye level, a step further back than feels natural: the head about a quarter of the frame height with empty space above it, because that is where the big words go. Face a window. Any background works for the cut-out, as long as hair and clothes don't match it. 1080p at 30 frames, HDR off. Phone within an arm's length for sound, or wired earphones as a microphone. If a line goes wrong, pause and say the whole line again. Copy the file by cable or Drive, not WhatsApp.
