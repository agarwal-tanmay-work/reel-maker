# You can't have all three (50 s)

A friend's posted real-estate reel, taken apart and rebuilt. The largest use of the kit so far, so copy structure from here: `base.py` (look, ground, beams, captions), `s_a` to `s_d` (four files of scenes, each scene one function), `scenes.py` (a list of cut times), `tri.py` (real 3D beams), `press.py` and `art1` to `art6` (props), `sound.py`. `beats.md` is the plan it was built from.

**One visual idea:** great, cheap and quick are three beams; any two make a roof, all three make the impossible triangle.
**The big moment:** 45.1, the camera walks round the finished triangle and it falls open.
**Look:** Sunday property page: newsprint, 1921 catalogue houses, blue, red and mustard ink, Archivo Black at its narrowest and widest, DM Serif italic, red ballpoint. Room shots are black and white so only he and the beams have colour.

What made it work:
- The comparison came from the words themselves ("you can't have all three" is an impossible object). Look for the picture hiding in the sentence.
- Jokes a person would make: the record "Greatest Delays", the bill that won't stop, "last LAST price?", small print worth pausing for. Local details beat generic ones.
- Things come back: the triangle five times, the ruin twice with a different price tag, the property page as first and last frame, so it loops.
- Big hits land just before or after a word, never on it. The mixer names the words that are buried.
- One key and one beat for all the music: start every section on `B(t)`, the nearest beat.

## When the footage is already edited (`clean/`)

People often only have the posted version. Ask for the raw clip; if there is none:
- **Burnt-in captions:** find the text by colour inside a small box, grow the mask, `cv2.inpaint`. Over skin or a collar, borrow the real pixels from a frame without text and follow the movement of something fixed to the clothes (`clean.py`). Python should touch only the small box and leave the rest to ffmpeg (`clean2.py`), or it takes ten times as long.
- **Pictures popped up over the wall:** if the camera doesn't move, take the median of moments without them and lay it back over the wall.
- **Music under the voice:** the voice sits in the middle, the music is wider. `unmusic.py` uses the side signal and the level between words to take about 17 dB off it. Then transcribe the result to prove no word was hurt.
