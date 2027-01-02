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
for (const passage of [profile.intro, profile.interests, profile.project]) {
  assert.ok(current.includes(passage), 'Missing text: ' + passage);
}
assert.deepEqual(current.match(/^## .+$/gm), ['## Current project']);
assert.doesNotMatch(current, /<script|<style|<iframe|<details|\.gif\b/i);
assert.match(current, /<source media="\(max-width: 600px\)" srcset="\.\/assets\/cubesat-mobile.webp"/);
assert.match(current, /<img src="\.\/assets\/cubesat.webp" alt="[^"]+" width="100%"/);
const sources = [...current.matchAll(/(?:src|srcset)="([^"]+\.webp)"/g)];
assert.equal(sources.length, 2);
for (const [, src] of sources) {
  assert.ok(src.startsWith('./assets/'));
  const bytes = readFileSync(src);
  assert.equal(bytes.toString('ascii', 0, 4), 'RIFF');
  assert.equal(bytes.toString('ascii', 8, 12), 'WEBP');
  assert.equal(bytes.readUInt32LE(4) + 8, bytes.length);
  console.log(`${src}: ${Math.round(bytes.length / 1024)} KiB`);
}

// Each row centers independently, including after wrapping on a narrow screen.
const rows = [...current.matchAll(/<p align="center">([\s\S]*?)<\/p>/g)];
assert.equal(rows.length, 2);
const sizes = new Set();
for (const [index, [, row]] of rows.entries()) {
  const badges = [...row.matchAll(/<img src="(\.\/assets\/badges\/[\w-]+\.svg)" alt="([^"]+)">/g)];
  assert.deepEqual(badges.map(([, , label]) => label), index ? Object.keys(profile.links) : profile.tools);
  for (const [, file, label] of badges) {
    const svg = read(file);
    assert.ok(svg.includes('aria-label="' + label + '"'), 'Incorrect badge: ' + file);
    assert.ok(svg.includes('>' + label + '</text>'), 'Missing badge text: ' + file);
    assert.doesNotMatch(svg, /<script|<foreignObject|href=|url\(/i);
    if (index === 1) sizes.add(svg.match(/width="\d+" height="\d+"/)[0]);
  }
}
assert.equal(sizes.size, 1, 'Contact buttons must have equal dimensions');
assert.ok(current.includes('[Resonant](https://github.com/suren1013/Resonant)'));
const links = [...rows[1][1].matchAll(/<a href="([^"]+)"><img [^>]*alt="([^"]+)"><\/a>/g)]
  .map(([, url, label]) => [label, url]);
assert.deepEqual(links, Object.entries(profile.links));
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
console.log('Verified profile text, responsive images, badges, destinations, both Markdown files and archived assets.');
