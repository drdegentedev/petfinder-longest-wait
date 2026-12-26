import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { choicesFor, breedName } from './choices.js';

const read = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url), 'utf8'));
const labels = {
  breeds: [{ id: 1, type: 1, name: 'Beagle' }, { id: 2, type: 2, name: 'Siamese' }, { id: 3, type: 1, name: 'Akita' }],
  colors: [{ id: 1, name: 'Black' }],
  states: [{ id: 41336, name: 'Johor' }],
};

test('main breed offers only the breeds of the type, by name', () => {
  assert.deepEqual(choicesFor(labels, 'Breed1', 1), [[3, 'Akita'], [1, 'Beagle']]);
  assert.deepEqual(choicesFor(labels, 'Breed1', 2), [[2, 'Siamese']]);
});

test('optional choices start with None = 0', () => {
  assert.deepEqual(choicesFor(labels, 'Breed2', 2), [[0, 'None (single breed)'], [2, 'Siamese']]);
  for (const source of ['Color2', 'Color3']) {
    assert.deepEqual(choicesFor(labels, source), [[0, 'None'], [1, 'Black']]);
  }
});

test('main color and state have no None', () => {
  assert.deepEqual(choicesFor(labels, 'Color1'), [[1, 'Black']]);
  assert.deepEqual(choicesFor(labels, 'State'), [[41336, 'Johor']]);
});

test('other fields are not labelled choices', () => {
  assert.equal(choicesFor(labels, 'Age'), null);
});

test('breed name by id, never a numeric fallback', () => {
  assert.equal(breedName(labels, 3), 'Akita');
  assert.throws(() => breedName(labels, 99), /99/);
});

test('every sample pet has a breed of its own type', () => {
  const real = read('./labels.json');
  for (const { listing } of read('./fixtures/sample-pets.json').pets) {
    assert.ok(choicesFor(real, 'Breed1', listing.Type).some(([id]) => id === listing.Breed1), listing.Name);
  }
});
