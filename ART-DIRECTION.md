# Profile art direction

## Current profile

The banner pairs a CubeSat drawing with black lettering, warm dotted paper and an orange accent. The generated illustration represents an interest in spacecraft dynamics. It does not depict a measured result or a specific hardware design. The introduction and Resonant description remain selectable text in GitHub’s native theme.

The six tools and four contact links use individual SVG badges in `assets/badges/`. Each label also appears as alternative text. The badges wrap independently on small screens. The four links keep their destinations in `profile/current.json`.

The browser selects `assets/cubesat-mobile.webp` through 600 CSS pixels and `assets/cubesat.webp` at wider sizes. Both banners are static. Keep the name and discipline in the text and alternative description so the profile also works without images.

Edit `profile/current.json`, then run the following from the repository root with Node.js.

```sh
node tools/assemble_profile.mjs
node tools/verify_profile.mjs
```

The assembler keeps the existing `STILL.md` link working by writing the same profile to both files. Verification checks for drift without modifying them. The old activity workflow is available for manual runs only.

---

# Archived design from December 2026

The notes below document the earlier animated profile. Its renderers still use `profile/content.json`. The old assembly instructions describe the historical version and do not apply to the current profile.

The profile uses an editorial visual system: charcoal (`#111416`), warm ivory (`#f0ece3`), muted champagne (`#c4ad83`), serif display typography and restrained sans-serif labels. The main layout uses original raster artwork and genuine project captures, with selectable Markdown for all meaningful descriptions and links.

## Preserved 3D elements

- `assets/hedron-study.gif` and `assets/hedron-study-still.png` are byte-for-byte unchanged. The original twelve-second animation contains a rotating hedron and suspended blocks.
- The contribution calendar remains a 3D column landscape. It has the new palette and fresh validated data; height and colour encode GitHub's intensity levels.
- Existing SVGs and previous Control-inspired assets remain in the repository. They are not dependencies of the new layout. The retained hedron is the intentional visual connection to the earlier profile.

## New artwork and motion

`tools/render_masthead_3d.py` creates an original continuous, full-twist satin-metal band in Blender. It uses studio lighting, Cycles, AgX and denoising. `assets/continuity-study.png` is the transparent source render; it is an artistic study, not an engineering result.

`tools/render_premium.py` composes the masthead and three project cards. Segoe UI and Georgia are used on Windows; DejaVu Sans/Serif are fallback fonts on Linux. Different fonts can produce slightly different layouts.

The masthead has a twelve-second decorative float, sampled on a 50 ms grid. Text does not move. GIF encoding merges identical positions during slow motion; the encoded frame count is consequently smaller than the 240 sampled frames. All frames share one palette to prevent typography shimmer.

Below 600 CSS pixels, the profile selects dedicated static artwork with larger text. The original hedron also becomes still on narrow screens. `STILL.md` contains the complete profile with no animated assets at any width. GitHub supplies the surrounding layout; the profile does not depend on JavaScript, custom CSS or remote badge/image services.

## Content and evidence

`profile/content.json` owns the profile copy and project metadata. `tools/assemble_profile.mjs` produces both Markdown editions from it. Edit source copy first, then rebuild the images when their text changes, and assemble both editions.

The project cards now use genuine walkthrough states captured on 7 December 2026. The original authentic screenshots captured on 4 October 2026 remain available. `assets/project-captures.json` records their source revisions and demo inputs. The captures are historical examples, not current results or portfolio achievement metrics. The CLV description identifies its formula-based calculation. The casting tool's design flags are not presented as independently validated manufacturing outcomes. The election description does not claim the old deployment is currently available.

## Rebuild

From the repository root, with Node.js, Python 3.11+ and Pillow installed:

```powershell
python -m pip install -r tools/requirements.txt
python tools/render_premium.py
python tools/render_walkthroughs.py
node tools/assemble_profile.mjs
```

The committed source sculpture makes Blender optional for rebuilding the layout. To rerender it with Blender 5.x (validated with 5.3):

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --background --python tools/render_masthead_3d.py -- --preview
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --background --python tools/render_masthead_3d.py
python tools/render_premium.py
python tools/render_walkthroughs.py
node tools/assemble_profile.mjs
```

The first command makes a small sample in ignored `build/`; inspect it before producing the full render. `--still-only` on the premium renderer is useful for iterating on stationary panels, but a complete rebuild must omit it to synchronize the animated masthead.

Legacy renderers remain available for the earlier assets; they are not part of the new build.

## Contribution refresh

`python tools/activity.py --username suren1013 --output-dir assets` fetches, validates and renders the public calendar. The existing workflow schedules this at 02:00 UTC / 07:30 IST and permits manual dispatch. GitHub may delay scheduled runs.

Fetch, parse and render failures occur before output replacement, preserving the last successful snapshot. The actual refresh date stays visible in both artwork and the readable summary. Calendar intensity does not measure engineering quality.

## Verification

```powershell
node tools/verify_profile.mjs
python tools/verify_motion.py
python -m unittest discover -s tests -v
```

The checks cover source-copy inclusion, local assets and links, navigation targets, still-edition parity, original 3D checksums, generated-file freshness, animation timing, stationary typography and calendar validation. See `VALIDATION.md` for the reviewed viewports and remaining limits.

## Walkthroughs, current work and career shortcuts

The three project cards cycle through three observed application states over twelve seconds. Each state is held for 3.4 seconds, followed by a 0.6-second dissolve inside the screenshot region. These are edited screenshot walkthroughs, not continuous screen recordings. The titles, frames and captions stay stationary. Mobile sources and the no-motion edition use the first state.

The nine original JPEG captures, action sequence, application revisions where known, capture date and source hashes live in `assets/walkthroughs/manifest.json`. Casting shows geometry editing and the built-in riser reduction, retaining the resulting borderline flag. CLV uses the bundled public Online Retail CSV, analyzed with native controls, then visits Dashboard, RFM Segmentation and customer 14646. Election shows the deployed application's map, table and Coimbatore search; placeholder candidate/constituency data is identified in the profile description and manifest.

Run `python tools/render_walkthroughs.py` after the premium renderer to regenerate the three animations, their still/mobile alternatives and the current-work card. It fails if source captures are missing. New screenshots must be captured from the real app and their actions/provenance updated before rendering.

The `building` object in `profile/content.json` owns the Resonant Engine card: name, summary, status, latest milestone, next direction, update date and stack. The latest milestone is sourced from Resonant's 0.6.0 documentation; post-0.6 directions are explicitly open. Update the date when reviewing the status, rather than automatically advancing it during builds. The same information is selectable in the expandable project-status table.

The `career` object owns the résumé and portfolio destinations and their verification date. Both public URLs returned HTTP 200 on 7 December 2026. The résumé is the existing printable HTML engineering profile, with its own Print / Save as PDF control. The public portfolio is its existing deployed version; this task does not publish the separate local portfolio revision.
