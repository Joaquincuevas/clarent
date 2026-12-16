# Clarent demo video

Remotion source for the 48-second demo video (`out/clarent-demo.mp4`) and the README GIF (`out/promo.gif`).
It is separate from the Python package: its own `package.json`, nothing here is installed by `pip`.

```bash
cd demo-video
npm install
npm run studio                      # preview and edit in the browser
npm run render                      # out/clarent-demo.mp4 (1920x1080, 30 fps)
./make-gif.sh                       # out/promo.gif from the video (needs ffmpeg)
```

- **Text:** every string is in `src/data.ts`, with the repo file it comes from. Change the text there when the
  README, ROADMAP or a method's `method.toml` changes.
- **Components:** `Headline`, `Card`, `Terminal`, `Timeline`, `Logo`, `Scene` in `src/components.tsx`; scenes in
  `src/scenes.tsx`; scene lengths in `DURATIONS` (`src/data.ts`).
- **Music (optional):** put a file in `public/` and set `MUSIC_FILE` in `src/data.ts`.
- With no Chrome download allowed, pass a local browser: `npm run render -- --browser-executable=/usr/bin/google-chrome`.
