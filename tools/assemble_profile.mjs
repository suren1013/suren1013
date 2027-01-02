// The static README and the existing STILL.md permalink share one source.
import { readFileSync, writeFileSync } from 'node:fs';
import { strictEqual } from 'node:assert';

const root = new URL('../', import.meta.url);
const profile = JSON.parse(readFileSync(new URL('profile/current.json', root), 'utf8'));
const escapeAttr = text => text.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;');
const badge = label => {
  const slug = label.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase()
    .replaceAll('+', 'p').replaceAll(' ', '-');
  return `<img src="./assets/badges/${slug}.svg" alt="${escapeAttr(label)}">`;
};
const links = Object.entries(profile.links).map(([label, url]) =>
  `<a href="${escapeAttr(url)}">${badge(label)}</a>`);

const markdown = `<picture>
  <source media="(max-width: 600px)" srcset="./assets/cubesat-mobile.webp" />
  <img src="./assets/cubesat.webp" alt="${escapeAttr(profile.bannerAlt)}" width="100%" />
</picture>

${profile.intro}

${profile.interests}

<p align="center">
  <strong>Tools</strong><br>
  ${profile.tools.map(badge).join('\n  ')}
</p>

## Current project

${profile.project}

<p align="center">
  ${links.join('\n  ')}
</p>
`;

for (const name of ['README.md', 'STILL.md']) {
  const file = new URL(name, root);
  if (process.argv.includes('--check')) {
    strictEqual(readFileSync(file, 'utf8').replaceAll('\r\n', '\n'), markdown,
      `${name} is stale. Run node tools/assemble_profile.mjs`);
  } else {
    writeFileSync(file, markdown);
  }
}
