// One source of truth for the animated profile and its complete still edition.
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
process.chdir(root);
const c = JSON.parse(readFileSync('profile/content.json', 'utf8').replace(/^\uFEFF/, ''));
const escape = s => s.replaceAll('&', '&amp;').replaceAll('"', '&quot;').replaceAll('<', '&lt;');
const picture = (name, alt, animated = false) =>
  `<picture>\n  <source media="(max-width: 600px)" srcset="./assets/${name}-mobile.png" />\n  <img src="./assets/${name}.${animated ? 'gif' : 'png'}" alt="${escape(alt)}" width="100%" />\n</picture>`;
const details = (title, body) => `<details>\n<summary>${title}</summary>\n\n${body}\n\n</details>`;
const shortcuts = `**[View résumé ↗](${c.career.resume})** &nbsp; · &nbsp; **[Explore portfolio ↗](${c.career.portfolio})** &nbsp; · &nbsp; **[Contact](${c.email})**`;
const buildingCopy = `**${c.building.name}** — ${c.building.summary}\n\n| Project status | |\n| :--- | :--- |\n| **Status** | ${c.building.status} |\n| **Latest milestone** | ${c.building.milestone} |\n| **Next** | ${c.building.next} |\n| **Updated** | ${c.building.updated_on} |\n| **Built with** | ${c.building.stack} |`;
const sections = [
  picture('profile-hero', `${c.name} — ${c.headline.join(' ')} ${c.tagline} Original satin-metal continuity study.`, true),
  shortcuts,
  `<p align="center">\n  <a href="#selected-work">Selected work</a> &nbsp; · &nbsp; <a href="#currently-building">Currently building</a> &nbsp; · &nbsp; <a href="${c.linkedin}">LinkedIn</a> &nbsp; · &nbsp; <a href="./STILL.md">No-motion edition</a>\n</p>`,
  `## Engineering, made tangible.\n\n${c.intro}\n\n${c.approach}`,
  `## Currently building\n\n${picture('currently-building', `${c.building.name}. ${c.building.status}. Latest milestone and next direction; updated ${c.building.updated_on}.`)}\n\n${details('Read the project status', buildingCopy)}`,
  `## Selected work\n\nA few things I’ve built across engineering, analytics, and information design.`,
  ...c.projects.map(p =>
    `<a href="${p.url}">${picture('project-' + p.id, `${p.name} — ${p.category.toLowerCase()}. Genuine application walkthrough, captured 7 December 2026.`, true)}</a>\n\n### [${p.name} ↗](${p.url})\n\n${p.summary}\n\n${p.walkthrough}\n\n<sub>${p.stack}</sub>\n\n` +
    details('Inside the project', p.detail + `\n\n[Walkthrough steps & source](./assets/walkthroughs/manifest.json) · [Original full capture](./assets/${p.id}-interface.png) · [Original capture provenance](./assets/project-captures.json)`)),
  `[Explore all repositories ↗](${c.archive})`,
  `## In focus\n\n${c.focus}\n\n${c.interests}\n\n<picture>\n  <source media="(max-width: 600px)" srcset="./assets/hedron-study-still.png" />\n  <img src="./assets/hedron-study.gif" alt="Order from complexity. Original rotating 3D hedron and suspended blocks in a twelve-second loop; an artistic study, not a simulation result." width="100%" />\n</picture>`,
  `## How I work\n\n${c.method}\n\n${c.principles}\n\n| Practice | Working tools |\n| :--- | :--- |\n${c.tools.map(([label, tools]) => `| **${label}** | ${tools} |`).join('\n')}`,
  `## The work, over time\n\n${picture('activity-landscape', 'Public GitHub contribution calendar. Each 3D column is one day; height and colour represent GitHub activity intensity. Date range, totals and refresh date are printed in the image.')}\n\n[Readable summary](./assets/activity-summary.md) · [Calendar data](./assets/activity-data.json) · [Public source](https://github.com/users/suren1013/contributions)\n\n<sub>A dated snapshot of public activity, refreshed by the daily workflow when available.</sub>`,
  `## Let’s build something useful.\n\n${c.contact}\n\n${shortcuts}\n\n[Connect on LinkedIn](${c.linkedin})\n\n---\n\n<sub>Curiosity, made practical.</sub> &nbsp; · &nbsp; [No-motion edition](./STILL.md)`
];
const main = sections.join('\n\n') + '\n';
const still = main.replace(/\.\/assets\/([\w-]+)\.gif/g, (_, name) =>
  `./assets/${name === 'hedron-study' ? 'hedron-study-still' : name}.png`)
  .replaceAll('<a href="./STILL.md">No-motion edition</a>', '<a href="./README.md">Animated edition</a>')
  .replaceAll('[No-motion edition](./STILL.md)', '[Animated edition](./README.md)');
writeFileSync('README.md', main);
writeFileSync('STILL.md', still);
console.log('Assembled the editorial profile and synchronized its no-motion edition.');
