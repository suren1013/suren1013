// The static README and the existing STILL.md permalink share one source.
import { readFileSync, writeFileSync } from 'node:fs';
import { strictEqual } from 'node:assert';

const root = new URL('../', import.meta.url);
const profile = JSON.parse(readFileSync(new URL('profile/current.json', root), 'utf8'));
const alt = profile.bannerAlt.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;');
const links = Object.entries(profile.links).map(([text, url]) => `[${text}](${url})`);

const markdown = `<picture>
  <source media="(max-width: 600px)" srcset="./assets/cubesat-mobile.webp" />
  <img src="./assets/cubesat.webp" alt="${alt}" width="100%" />
</picture>

${profile.intro}

${profile.interests}

**Tools** &nbsp; ${profile.tools.join(' · ')}

## Current project

${profile.project}

${links.join(' · ')}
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
