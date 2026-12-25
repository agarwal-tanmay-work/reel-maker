# Reel maker (`/reel`)

Turns a raw clip of somebody talking into a designed Instagram Reel: giant words standing behind their head, real 3D objects, moving paper collages, a sound on every movement, and original music. Claude built it in December 2026. It runs on an ordinary Windows laptop and costs nothing to use.

## Is it a tool or a skill?

Both. It has two layers:

1. **A skill for Claude** (`SKILL.md` and `references/`). These are written instructions that Claude reads when you type `/reel`. They hold the way of working: find the story, find one visual idea, plan every second, build it, criticise it, fix it.
2. **A motion engine** (`motion/` and `scripts/`). About 4,100 lines of Python that do the actual work: cutting the person out, drawing every frame, making the sound, checking the result.

Claude is the director and designer. The engine is the studio. Neither makes a reel alone.

## What happens when you type `/reel`

1. **Clean copy.** Your clip is copied, turned upright and set to a steady 30 frames a second. The original is never touched.
2. **Listening.** Speech recognition on the laptop finds the exact time of every word. Your voice is not uploaded to a transcription service.
3. **The story.** Claude picks the strongest lines, cuts the pauses, and looks for one picture that can carry the whole message.
4. **The plan.** Every second or two gets a line: what is said, what we see, how it moves, how it sounds. [The plan for the real-estate reel](examples/triangle/beats.md) is a good one to read.
5. **Cutting the person out.** A free AI model separates the person from the room in every frame, hair included. That is what lets words stand behind their head.
6. **Props.** Newspapers, price tags, beams and houses are drawn by code or cut out of real public-domain photographs.
7. **Drawing.** Code describes where everything is at every moment. Each frame is drawn several times and averaged, the way a camera shutter works, so fast things blur like real film.
8. **Sound.** Every movement gets its own sound, and the music is composed by code to follow the story. The mixer keeps the voice clear and names any word that is hard to hear.
9. **Checking.** Size, loudness, lip sync and stray frames are measured. Claude also looks through sheets of frames and fixes what looks weak.

No image, video or voice generators are used. Claude does the directing and writes the code that draws the props; smaller AI models only listen to the speech, find the face and cut the person out.

## What is in each folder

| Folder | What it is |
| --- | --- |
| `SKILL.md` | The main instructions Claude follows |
| `references/` | Longer guides: the animation toolbox, and a quick plain edit |
| `motion/` | The engine: drawing, moves, sound, checks, and its fonts, paper textures and sound recordings |
| `scripts/` | Preparing clips, timing words, cutting, choosing covers |
| `assets/` | Colour tables for phone videos shot in HDR |
| `examples/` | The three reels as worked examples: plans, code, and sheets of their frames |
| `showcase/` | Small copies of the three finished reels and their covers |

## The three reels made with it

| Reel | Idea |
| --- | --- |
| [Space](showcase/1-space.mp4) (41 s) | A list of expectations gets crossed out when the real asteroid turns up |
| [Cookbook](showcase/2-cookbook.mp4) (17 s) | A cookie spins into the Earth: "original recipe: unknown" |
| [Real estate](showcase/3-real-estate.mp4) (50 s) | Great, cheap and quick are three beams that form an impossible triangle |

## Using it

In Claude Code, type `/reel` and give it your clip. You can say things like "make this a reel", or "change the word at 12 seconds" afterwards.

Filming tips: stand a step further back than feels natural, face a window, and leave empty space above your head. That is where the big words go.

## What it needs

It is already set up on the laptop it was built on. On another computer you would need:

- Windows, [ffmpeg](https://ffmpeg.org/) and Python 3.12, with the packages in `requirements.txt` installed in `~/.reel-tools/venv`
- this folder at `~/.claude/skills/reel`
- the free [video-editing-skill](https://github.com/social-media-skills/video-editing-skill), which does the transcribing and the first cut
- the paths in `SKILL.md` that start with `C:/Users/priya` changed to your own

Installing it from scratch on a second computer has not been tested.

## Limits

- Claude can look at frames and measure sound, but it cannot watch or listen the way a person does. Always watch the reel yourself, with sound.
- Hindi titles and captions display correctly. Understanding Hindi or Hinglish speech needs one more free download and has not been tested.
- Keep the laptop plugged in. On battery everything takes about three times as long.

## What is not in here

Raw footage and the working files of each reel, which run to gigabytes and stay on the laptop.

## Keep this private

The third reel shows a friend's face, and some of the sound files may be used in videos but not republished on their own. Read [THIRD-PARTY.md](THIRD-PARTY.md) before ever making this public.
