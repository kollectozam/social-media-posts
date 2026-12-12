# KZVLT talking mascot (Remotion)

Kollectozam mascot lip-syncing a voiceover about KZVLT Drop 01. 1080x1920, 30fps, ~27.5s.

- `npm run dev` – open Remotion Studio
- `npx remotion render KzvltMascotTalk out/kzvlt-mascot-talk.mp4` – render

## Assets pipeline (scripts/)
1. `prep_mascot.py <mascot.png> public` – erases the painted smile and splits the body from the kollectozam wordmark.
2. `voiceover.py` – edge-tts voiceover (`public/voiceover.mp3`) + word timings (`src/words.json`). Edit `TEXT` to change the script.
3. `mouth_levels.py public/voiceover.mp3 src/mouth.json` – per-frame loudness that drives the mouth.

If you change the script, re-run 2 and 3 and adjust scene start frames in `src/Composition.tsx`.
