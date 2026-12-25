# A custom graphic with HyperFrames

For a short map, chart, counter or screen zoom that no recipe covers. A real photo, screenshot or clip from the user beats a drawing, so check for one first.

HyperFrames turns a web page into video. Measured on this laptop: about 25 seconds for three stills, about a minute to render 2.6 seconds. Keep graphics to 2-4 seconds.

## Two house rules for this PC

- Use the installed `hyperframes` command directly. Its own skill says to start everything through `npx` or `plugin-cli.mjs`, but that fetches whatever version is newest each time: slower, and not the version that was checked here.
- The user values privacy and wants everything free. Usage reporting is off: skip its usage notes, `events` and `feedback` commands, sign-ins and desktop-app offers. Never use its HeyGen, avatar, voice or image-generating features: they cost money or look AI-made.

## Steps

```bash
export HYPERFRAMES_NO_TELEMETRY=1 DO_NOT_TRACK=1
mkdir -p FOLDER/graphics && cd FOLDER/graphics
hyperframes init NAME --example blank --resolution portrait --skip-skills --non-interactive
mkdir -p NAME/assets/fonts                       # copy the reel's caption font in here
# write NAME/index.html
cd NAME && hyperframes lint                      # 0 errors; "needs_subcomposition" is fine for one short scene
hyperframes snapshot --at 0.05,0.8,2.4           # look at contact-sheet.jpg in the folder it prints
hyperframes render --workers 1 --quality looks -o ../NAME.mp4      # in the background
```

For something see-through on top of the video, leave the page background transparent and render with `--format webm`. `build --put` keeps it see-through.

Then `PY R build ... --put graphics/NAME.mp4@8.7`, and pass `--skip 8.7-11.3` to `captions` so the reel's own captions stay out of the way.

## The page

Read the "Contract" list in `hyperframes/SKILL.md` once. The parts that matter for one short scene:

```html
<style>
  @font-face { font-family: "Reel"; src: url("assets/fonts/the-font.ttf"); }
  html, body { width: 1080px; height: 1920px; overflow: hidden; background: #14191f; }
</style>
<div id="root" data-composition-id="main" data-start="0" data-duration="2.6" data-width="1080" data-height="1920">
  <div id="scene" class="clip" data-start="0" data-duration="2.6" data-track-index="0"> ... </div>
</div>
<script>
  const tl = gsap.timeline({ paused: true });
  tl.fromTo(route, { strokeDashoffset: length }, { strokeDashoffset: 0, duration: 1.25, ease: "power2.inOut" }, 0.1);
  window.__timelines["main"] = tl;
</script>
```

## Making it look like an editor made it

- One idea, readable in a second on a phone: main words 130 px or more, small words 70 px or more. Let a big shape run off the edge of the screen. Small things floating in the middle look like a slide.
- Keep everything between 270 and 1250 px down. Instagram's own buttons and text cover the rest.
- Start with something already on screen, because the hard cut is the entrance. Then one thing moves, one or two words land, and it all holds still for at least 0.7 seconds.
- Vary how things arrive: a line draws, a name snaps into focus in 0.13 s, a number just appears. If everything fades and slides up, it looks generated.
- Flat colours taken from the footage, plus the reel's one accent colour. No glow, gradients, glass, particles or grid backgrounds.
- Time it to the words: arrive on the word it explains, and return to the face at the start of the next sentence.
- Only real facts, dates and numbers. If the user didn't say it, look it up or leave it out.
