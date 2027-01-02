// Check the generated profile without rewriting either document.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';

process.chdir(fileURLToPath(new URL('../', import.meta.url)));
const read = file => readFileSync(file, 'utf8').replaceAll('\r\n', '\n');
execFileSync(process.execPath, ['tools/assemble_profile.mjs', '--check']);
const current = read('README.md');
assert.equal(current, read('STILL.md'));
const profile = JSON.parse(read('profile/current.json'));
for (const passage of [profile.intro, profile.interests, profile.project, ...profile.tools]) {
  assert.ok(current.includes(passage), 'Missing text: ' + passage);
}
assert.deepEqual(current.match(/^## .+$/gm), ['## Current project']);
assert.doesNotMatch(current, /<script|<style|<iframe|<details|\.gif\b/i);
assert.match(current, /<source media="\(max-width: 600px\)" srcset="\.\/assets\/cubesat-mobile.webp"/);
assert.match(current, /<img src="\.\/assets\/cubesat.webp" alt="[^"]+" width="100%"/);
const sources = [...current.matchAll(/(?:src|srcset)="([^"]+)"/g)];
assert.equal(sources.length, 2);
for (const [, src] of sources) {
  assert.ok(src.startsWith('./assets/'));
  const bytes = readFileSync(src);
  assert.equal(bytes.toString('ascii', 0, 4), 'RIFF');
  assert.equal(bytes.toString('ascii', 8, 12), 'WEBP');
  assert.equal(bytes.readUInt32LE(4) + 8, bytes.length);
  console.log(`${src}: ${Math.round(bytes.length / 1024)} KiB`);
}

const links = [...current.matchAll(/\[([^\]]+)\]\(([^)]+)\)/g)].map(([, text, url]) => [text, url]);
assert.deepEqual(links.map(([label]) => label), ['Resonant', 'Résumé', 'Portfolio', 'LinkedIn', 'Email']);
assert.equal(links[0][1], 'https://github.com/suren1013/Resonant');
assert.deepEqual(links.slice(1), Object.entries(profile.links));
for (const [label, url] of links) {
  assert.equal(new URL(url).protocol, label === 'Email' ? 'mailto:' : 'https:');
}

// Keep checking the archived artwork and captures independently of the current layout.
for (const [file, hash] of [
  ['hedron-study.gif', '4c767681ad96f8c77de1b279f6777e2571aa574a0929e60f35756ab017031f1c'],
  ['hedron-study-still.png', '9acaf2c8c3a01a3e55b81eeab36fc34b41107c193178ad95b6d8f41c5fe2ea65']
]) {
  assert.equal(createHash('sha256').update(readFileSync('assets/' + file)).digest('hex'), hash, 'Original 3D art changed');
}
const walkthroughs = JSON.parse(read('assets/walkthroughs/manifest.json'));
assert.equal(walkthroughs.projects.length, 3);
for (const project of walkthroughs.projects) {
  assert.equal(project.steps.length, 3, 'Expected three observed UI steps');
  for (const step of project.steps) {
    const source = 'assets/walkthroughs/' + step.image;
    assert.equal(createHash('sha256').update(readFileSync(source)).digest('hex'), step.sha256, 'Walkthrough source differs from provenance');
  }
}
const activity = JSON.parse(read('assets/activity-data.json'));
assert.equal(activity.total, activity.days.reduce((sum, day) => sum + day.count, 0));
assert.equal(activity.active_days, activity.days.filter(day => day.count > 0).length);
assert.ok(read('assets/activity-summary.md').includes(activity.refreshed_on), 'Activity date mismatch');
console.log('Verified profile text, responsive images, destinations, both Markdown files and archived assets.');
