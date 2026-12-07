// Check the published profile contract: source copy, usable links, still parity, original art.
import { readFileSync, existsSync, statSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

process.chdir(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'));
const read = file => readFileSync(file, 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n');
const current = read('README.md');
const still = read('STILL.md');
const c = JSON.parse(read('profile/content.json'));
const copy = [c.intro, c.approach, c.focus, c.interests, c.method, c.principles, c.contact,
  ...Object.values(c.building), ...c.tools.flat(), ...c.projects.flatMap(p => [p.name, p.summary, p.stack, p.detail, p.walkthrough])];
for (const text of copy) {
  assert.ok(current.includes(text), `Missing selectable source copy: ${text}`);
  assert.ok(still.includes(text), `Still edition missing copy: ${text}`);
}
for (const [name, document] of [['README.md', current], ['STILL.md', still]]) {
  for (const [, src] of document.matchAll(/(?:src|srcset)="([^"]+)"/g)) {
    assert.ok(src.startsWith('./assets/'), `${name}: external image dependency`);
    assert.ok(existsSync(src), `${name}: missing image ${src}`);
  }
  for (const [, target] of document.matchAll(/(?:\]\(|href=")(\.\/[^)"#]+)(?:#[^)" ]*)?/g)) {
    assert.ok(existsSync(target), `${name}: broken local link ${target}`);
  }
  for (const target of [...c.projects.map(p => p.url), c.linkedin, c.email, c.archive, c.career.resume, c.career.portfolio]) {
    assert.ok(document.includes(target), `${name}: missing destination ${target}`);
  }
  const headings = [...document.matchAll(/^## (.+)$/gm)].map(([, h]) => h.toLowerCase().replace(/[^\w -]/g, '').replaceAll(' ', '-'));
  for (const [, anchor] of document.matchAll(/href="#([^"]+)"/g)) {
    assert.ok(headings.includes(anchor), `${name}: missing section #${anchor}`);
  }
  assert.ok(!/<script\b|<style\b|<iframe\b|\.svg\b/i.test(document), 'Unsupported or retired presentation markup');
}
assert.ok(!still.includes('.gif'), 'No-motion edition must contain zero animated GIFs');
const expected = current.replace(/\.\/assets\/([\w-]+)\.gif/g, (_, name) =>
  `./assets/${name === 'hedron-study' ? 'hedron-study-still' : name}.png`)
  .replaceAll('<a href="./STILL.md">No-motion edition</a>', '<a href="./README.md">Animated edition</a>')
  .replaceAll('[No-motion edition](./STILL.md)', '[Animated edition](./README.md)');
assert.equal(still, expected, 'Still edition is out of sync');

for (const [file, hash] of [
  ['hedron-study.gif', '4c767681ad96f8c77de1b279f6777e2571aa574a0929e60f35756ab017031f1c'],
  ['hedron-study-still.png', '9acaf2c8c3a01a3e55b81eeab36fc34b41107c193178ad95b6d8f41c5fe2ea65']
]) {
  assert.equal(createHash('sha256').update(readFileSync('assets/' + file)).digest('hex'), hash, 'Original 3D art changed');
}
const walkthroughs = JSON.parse(read('assets/walkthroughs/manifest.json'));
assert.equal(walkthroughs.projects.length, c.projects.length);
for (const project of walkthroughs.projects) {
  assert.equal(project.steps.length, 3, 'Expected three observed UI steps');
  for (const step of project.steps) {
    const source = 'assets/walkthroughs/' + step.image;
    assert.ok(existsSync(source), 'Missing source capture');
    assert.equal(createHash('sha256').update(readFileSync(source)).digest('hex'), step.sha256, 'Walkthrough source differs from provenance');
  }
  assert.ok(current.includes('./assets/project-' + project.id + '.gif'), 'Missing animated walkthrough');
  assert.ok(still.includes('./assets/project-' + project.id + '.png'), 'Missing still walkthrough');
}
assert.ok(/^\d{4}-\d{2}-\d{2}$/.test(c.building.updated_on), 'Current work needs a visible update date');
const activity = JSON.parse(read('assets/activity-data.json'));
assert.equal(activity.total, activity.days.reduce((sum, day) => sum + day.count, 0));
assert.equal(activity.active_days, activity.days.filter(day => day.count > 0).length);
assert.ok(read('assets/activity-summary.md').includes(activity.refreshed_on), 'Activity date mismatch');
execFileSync(process.execPath, ['tools/assemble_profile.mjs']);
assert.equal(read('README.md'), current, 'README must be regenerated from source');
assert.equal(read('STILL.md'), still, 'Still edition must be regenerated from source');
const images = new Set([...current.matchAll(/src="([^"]+)"/g)].map(([, src]) => src));
const bytes = [...images].reduce((total, src) => total + statSync(src).size, 0);
console.log(`Verified ${copy.length} source passages, local links, navigation, still parity, original 3D checksums and fresh assembly.`);
console.log(`Desktop image payload: ${(bytes / 1024 / 1024).toFixed(2)} MiB across ${images.size} images.`);
