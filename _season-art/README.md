# Holidays: how they are made

On a holiday the homepage changes its whole look by itself (colours, materials, scenes) and keeps its layout.
`index.html` picks the day in the head and links two files before the first paint: `assets/css/seasons.css` (shared) and
`assets/css/seasons/<name>.css` (that day). `main.js` then loads `assets/js/seasons.js` (the kit) and
`assets/js/seasons/<name>.js` (the scenes). Pictures are in `assets/seasons/<name>/`. To see one: `?season=<name>&theme=light|dark`.
Names: `christmas newyear lunar enkutatash halloween blackfriday`. Christmas is the model to follow.

## The art (Blender, no downloads)
Everything is modelled in code and rendered as soft, toy-like 3D with real light, on a see-through background.
1. Write `_season-art/<name>.py`: start with the same lines as `christmas.py`, build things with the helpers in `lib.py`
   (`ball tube lathe slab box text blend rough_up pine ground mat snowy ...`), one `if wanted('thing'):` block per picture.
   Coordinates: x right, y away from the camera, z up. Things face right. A character is a loop of 8 to 16 frames.
2. `sh _season-art/r.sh <name> "thing other" [columns] [width]` renders and makes `$SEASON_OUT/look-<name>.png` with the
   frames on light and on dark. Look at it. `Q=1` in front is a fast rough look, `K=1` shows every frame.
3. `_season-art/<name>.json` sets each picture's size on the site (`w` in pixels, about 2x how big it is shown; `q` quality).
4. `python _season-art/pack.py <name> [things]` writes the `.webp` files and `art.json`. Aim: 1.5 MB per holiday that one
   visitor loads, 2.5 MB at most. Wide land that differs in light and dark comes as `x-day` and `x-night` (one visitor loads one).

## The scenes (`assets/js/seasons/<name>.js`)
`export default function <name>(k) { ... }`. The kit `k` (read `assets/js/seasons.js`, it is short):
- `pic(parent, id, {w, fps, cls, css, phase})` a picture `w` units wide (1 unit = 1 px, .6 px on a phone); a sheet plays by itself.
- `duo(parent, 'x', {...})` places `x-day` and `x-night`.
- `scene('#section', (s) => { build; return async () => { the story }; })` fills the room above that section. In the CSS give the
  room: `#section { --room: 330px; --gap: 56px; border-top: 0 }` (less on a phone). `s.run(el, keyframes, {ms, ease, delay, loop})`
  returns a promise; `s.go` returns the animation; `s.wait(ms)`; `s.pic`, `s.duo`, `s.add(cls, css)`; `s.w s.h s.u s.phone s.still`.
  Scenes start when scrolled to, stop off screen, and loop with rests. With less motion (`s.still`) build the finished picture
  and return null.
- `rope({...})` the thing hanging under the top bar: a rope with physics (`strip` a picture that repeats along it, or `cord`;
  `hang` a list of `{id, w, drop}`; `glow` colours for lights).
- `air({count, make, move, draw})` things drifting behind the words. `wear(id, small, big)` puts something on the photos.
- `air({..., aside: true})` keeps them to the two sides of the page: use it for anything that is not faint (confetti, petals, leaves).
- `glint(el, id)` a light that travels along a repeating picture strip; `rest(el, ...)` takes decorations away while off screen.
- `follow(els)` gives `--x --y` of the pointer to CSS; `seen(els)` adds `.sn-seen`; `each(el, fn)` a loop for a canvas.

## What the owner asked for (do not break these)
- The whole theme changes: background, panels, lines, accent, film strip, buttons, hover, hero backdrop (never the plain dotted
  grid). Same layout. Every holiday has its own colours, and works in light and in dark.
- Beautiful, 3D, detailed, creative and a little funny. Nothing flat, cheap or clip-art.
- In between, and smooth. The first version (speed 1) was much too slow for the owner, five times that much too fast; they picked 2 by eye. The speed is one
  number, `--tempo` at the top of `assets/css/seasons.css`; the blood of Halloween has its own, `--blood` in `seasons/halloween.css`,
  on the same scale. Change a number there and everything follows.
- All times in the files are written for speed 1. In the styles: `calc(1.2s / var(--tempo))`. In the scripts `TEMPO` does it for `s.run`,
  `s.go`, `s.wait`, `s.each`, `pic` strips and `air`; anything with its own clock (`each`, `el.animate`, `setTimeout`) must use `TEMPO`
  itself. What was quick to begin with follows only half of the way (`EASY`, the root of `TEMPO`): fire, fireworks (no more than three
  flashes a second) and the swinging rope. A character's loop never takes less than .4 s (`least`), and words that move stay up for about 3 s.
- Blood (Halloween) moves by rules, not along drawn paths: `slide` in `halloween.js`. A bead hangs until it is heavy enough, falls
  straight, loses blood to the film behind it, slows and stops by itself; the film drains into it; a later drop runs quicker in the wet
  track and pushes it on; it dries where it is. Crooked lines, thin threads and wide flat pools all looked wrong to the owner. It runs
  over the ad rows, words and bars, never over a figure or a play button.
- Halloween opens in dark unless the visitor has chosen a theme; the other holidays open in light.
- Nothing ever covers or crosses words, numbers, faces, videos or form fields. Scenes stay in their room. Text keeps contrast
  of at least 4.5 to 1 (large text 3 to 1). Hover backgrounds stay see-through.
- Buttons get their own material for the day and stay readable, with a small surprise on hover.
- Special letters, words and numbers must be true. No invented facts, no em dashes, no names of people or clients.
- It runs by itself every year: never write a year by hand, work it out from the date.
- Christmas stays up from 22 to 31 December and New Year takes over on 1 January, up to the 3rd. The dates are the list in the
  head of `index.html`. The countdown in the New Year scene therefore only shows with `?season=newyear` before midnight.
- The page says "The red tip of each bar is the test": keep that tip red in every theme (`.rk-bar i`).
- Nothing may run for ever where nobody sees it: loops belong in a scene, or under `rest()`, or only on hover. Few moving layers:
  fade five sheets of tiles, not seventy tiles.
- Light on the page: animate only `transform` and `opacity` (or a small canvas), pictures load when near, everything pauses off
  screen, and there is a still version for `prefers-reduced-motion`.

## Learned while building all six

- The rope keeps its hangers off the reel and the status line by itself, at any width; it measures the hero, never the box that slides in.
- A rope must not stretch: the solver holds each point to its distance from the nails, so it hangs the same at 30 and 165 frames a second.
- `main.css` already uses short class names such as `.top`; prefix yours with the holiday.
- A lazy picture without a height never loads: give the box an `aspect-ratio`.
- A scene is cut at its top edge, so a glow needs headroom.
- Characters read as worried when the inner brows go up. Look at every face at 700 px before rendering a sheet.
