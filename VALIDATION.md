# Static profile validation

The local review covered the generated README and its identical still edition. The live profile has a separate publication step.

- `node tools/verify_profile.mjs` checked the generated Markdown against the source, both WebP files, the five link targets, the archived capture hashes and the activity totals.
- `python -m unittest discover -s tests -v` passed all eight calendar tests.
- Headless Chromium displayed the local Markdown preview at 320, 390, 600, 601, 768 and 1440 CSS pixels in both light and dark themes. All 12 cases selected the expected banner without horizontal overflow. The introduction and five links remained available with the picture removed.
- The browser loads one banner per viewport. The desktop image is 121,222 bytes and the mobile image is 114,710 bytes. GitHub’s Markdown API retained the media query, WebP sources and alt text in a representative sample. The local preview approximates GitHub’s typography and spacing.
- The résumé, portfolio and Resonant loaded in a signed-out browser. LinkedIn showed a sign-in page, so the profile behind it remains unverified. The email target matched the existing contact address. No email was sent.

# Archived validation from 7 December 2026

## Automated checks

- `node tools/verify_profile.mjs`: 35 source passages, local links/assets, section navigation, still-edition parity and reproducible Markdown assembly.
- SHA-256 verification confirms both original hedron files are unchanged.
- `python tools/verify_motion.py`: fixed hero reading regions, twelve-second cycle, 50 ms sampling grid, seamless wrap and preserved original loop duration.
- `python -m unittest discover -s tests -v`: all eight existing calendar tests pass, including invalid data, stale calendars, deterministic rendering and failed-refresh preservation.
- `git diff --check`: no whitespace errors.

## Visual review

Reviewed the local Markdown preview in the in-app browser at 1440 × 1000 (dark) and 390 × 844 (light). All six visible images loaded at each width, with the correct desktop or mobile sources. The document had no horizontal overflow. Reviewed the full page, project details, section navigation and the no-motion link. The still edition had zero loaded GIFs and no broken images.

Also inspected the final desktop and mobile 3D contribution artwork after retaining its original dimensional form. The new masthead was reviewed at sample and final render resolution.

The browser preview approximates GitHub Markdown styling. The visual checks above were performed locally before publication; post-push rendering is a separate check.

## Data and performance

The validated public calendar covers 7 December 2025 through 7 December 2026, with 233 contributions across 48 active days, refreshed 7 December 2026 IST. These are public calendar counts, not achievement or quality measures.

The desktop profile loads approximately 12.22 MiB of artwork, dominated by the unchanged 6.72 MiB original hedron GIF. The new animated masthead is approximately 0.77 MiB. Mobile sources and the still edition avoid animated payloads. No physical-device or throttled-network testing was performed.

Original 4 October 2026 captures remain documented in `assets/project-captures.json`. The active project cards now use the 7 December 2026 walkthrough captures documented below.

## Requested additions: walkthroughs, current work, career links

- Three genuine application walkthroughs: Casting Assistant geometry/riser changes; CLV dashboard/segments/customer exploration; election map/table/search. All nine steps were captured through the applications' normal UI.
- Each animation has a twelve-second cycle, three held states, stationary reading regions and a smooth wrap. Payloads are approximately 1.63 MiB, 1.99 MiB and 1.01 MiB respectively, each under the enforced 3 MiB ceiling.
- Mobile sources are static. Both the desktop and mobile Resonant Engine status cards were visually inspected. Its 0.6.0 milestone was read from the owning source documentation; the user selected Resonant as the active project.
- Résumé and portfolio destinations returned HTTP 200. The public portfolio was also opened in the browser and its résumé destination matched the shortcut.
- Reviewed the updated profile at 1440 × 1000 in dark mode and 390 × 844 in light mode: all seven images loaded, correct sources selected and no horizontal overflow. The current-work navigation and selectable status details worked. The still edition loaded with zero GIFs and no broken images.
- Source JPEG hashes and action sequences are recorded in `assets/walkthroughs/manifest.json`. These are edited state walkthroughs rather than continuous recordings. Election candidate labels include placeholders, so the profile identifies the capture as an interface demonstration.
- The original hedron files remain unchanged. These checks record the implementation reviewed before the requested GitHub publication.
