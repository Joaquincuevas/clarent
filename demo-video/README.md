# Clarent demo video

Remotion source for the 48-second demo video (`docs/assets/clarent-demo.mp4`) and the README GIF (`docs/assets/promo.gif`).
Both live in `docs/assets/` so the docs site serves the video and the README can link to a page that plays it.
It is separate from the Python package: its own `package.json`, nothing here is installed by `pip`.

```bash
cd demo-video
npm install
npm run studio                      # preview and edit in the browser
npm run render                      # ../docs/assets/clarent-demo.mp4 (1920x1080, 30 fps)
./make-gif.sh                       # ../docs/assets/promo.gif from the video (needs ffmpeg)
```

- **Text:** every string is in `src/data.ts`, with the repo file it comes from. Change the text there when the
  README, ROADMAP or a method's `method.toml` changes.
- **Components:** `Headline`, `Card`, `Terminal`, `Timeline`, `Logo`, `Scene` in `src/components.tsx`; scenes in
  `src/scenes.tsx`; scene lengths in `DURATIONS` (`src/data.ts`).
- **Music (optional):** put a file in `public/` and set `MUSIC_FILE` in `src/data.ts`.
- With no Chrome download allowed, pass a local browser: `npm run render -- --browser-executable=/usr/bin/google-chrome`.
- **Social preview:** `docs/assets/social-preview.png` (1280x640) is the frame at 8.5 s, for the repo's Settings → Social preview:
  `ffmpeg -ss 8.5 -i ../docs/assets/clarent-demo.mp4 -frames:v 1 -vf "scale=1280:720,crop=1280:640:0:40" ../docs/assets/social-preview.png`
