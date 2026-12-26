import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { buildVector, predictProba, expectedDays, fundingGap } from './predict.js';

const read = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url), 'utf8'));
const toy = read('./fixtures/toy-model.json');

// Synthetic listing, not dataset data.
const listing = (over = {}) => ({
  Type: 1, Age: 0, Breed1: 1, Breed2: 0, Gender: 1, Color1: 1, Color2: 0, Color3: 0,
  MaturitySize: 2, FurLength: 1, Vaccinated: 1, Dewormed: 1, Sterilized: 2, Health: 1,
  Quantity: 1, Fee: 0, State: 1, VideoAmt: 0, PhotoAmt: 0, Name: '', Description: '',
  ...over,
});
const only = (source) => ({ inputs: [{ kind: 'numeric', source, transform: 'identity', mean: 0, std: 1 }] });
const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-9, `${a} != ${b}`);

test('vector follows input order, standardizes log1p', () => {
  // Age 0 -> (0-1)/2; Type 1 -> [1,0]; no photo; no words
  assert.deepEqual(buildVector(toy, listing()), [-0.5, 1, 0, 0, 0]);
  const v = buildVector(toy, listing({ Age: 3, Type: 2, PhotoAmt: 2, Description: ' a  b\n c ' }));
  close(v[0], (Math.log(4) - 1) / 2);
  assert.deepEqual(v.slice(1, 4), [0, 1, 1]);
  close(v[4], Math.log(4));
});

test('unknown one-hot level gives zeros', () => {
  assert.deepEqual(buildVector(toy, listing({ Type: 9 })).slice(1, 3), [0, 0]);
});

test('derived sources', () => {
  const one = (source, over) => buildVector(only(source), listing(over))[0];
  assert.equal(one('DescriptionWords', { Description: '   ' }), 0);
  assert.equal(one('DescriptionWords', { Description: 'very good\tdog' }), 3);
  assert.equal(one('HasName', { Name: '  ' }), 0);
  assert.equal(one('HasName', { Name: ' Bo ' }), 1);
  assert.equal(one('PhotoAny', { PhotoAmt: 0 }), 0);
  assert.equal(one('PhotoAny', { PhotoAmt: 3 }), 1);
  assert.equal(one('IsFree', { Fee: 0 }), 1);
  assert.equal(one('IsFree', { Fee: 50 }), 0);
});

test('zero coefficients give uniform probabilities and 36.7 days', () => {
  const zero = { ...toy, coef: toy.coef.map((r) => r.map(() => 0)) };
  const p = predictProba(zero, listing());
  p.forEach((x) => close(x, 0.2));
  close(expectedDays(zero, p), 36.7); // (0+4+19+60.5+100)/5
});

test('intercept ln 4 on band 4 gives half the mass there', () => {
  const m = { ...toy, coef: toy.coef.map((r) => r.map(() => 0)), intercept: [0, 0, 0, 0, Math.log(4)] };
  const p = predictProba(m, listing());
  close(p[4], 0.5);
  close(p[0], 0.125);
  close(expectedDays(m, p), 60.4375); // 83.5/8 + 50
});

test('toy model logits by hand', () => {
  // vector [-0.5,1,0,0,0]: logits = [0.3, 0.15, 0, -0.1, -0.4]
  const e = [0.3, 0.15, 0, -0.1, -0.4].map(Math.exp);
  const sum = e.reduce((a, b) => a + b);
  predictProba(toy, listing()).forEach((x, i) => close(x, e[i] / sum));
});

test('large logits do not overflow', () => {
  const p = predictProba({ ...toy, intercept: [1000, 0, 0, 0, 0] }, listing());
  close(p[0], 1);
});

test('funding gap is days times daily cost', () => {
  close(fundingGap(36.7, 10), 367);
  assert.equal(fundingGap(36.7, 0), 0);
});

test('rejects unknown source', () => {
  for (const source of ['Nope', 'Name', 'toString']) {
    assert.throws(() => buildVector(only(source), listing()), /source/i);
  }
});

test('rejects missing or non-numeric field, even if unused by the model', () => {
  const missing = listing();
  delete missing.State;
  assert.throws(() => buildVector(toy, missing), /State/);
  assert.throws(() => predictProba(toy, listing({ Age: NaN })), /Age/);
  assert.throws(() => buildVector(toy, listing({ Fee: '0' })), /Fee/);
  assert.throws(() => buildVector(toy, listing({ Name: undefined })), /Name/);
});

test('rejects negative or non-numeric daily cost', () => {
  assert.throws(() => fundingGap(10, -1), /dailyCost/);
  assert.throws(() => fundingGap(10, NaN), /dailyCost/);
  assert.throws(() => fundingGap(10, undefined), /dailyCost/);
});

test('sample pets are complete listings', () => {
  for (const pet of read('./fixtures/sample-pets.json').pets) {
    close(predictProba(toy, pet.listing).reduce((a, b) => a + b), 1);
    assert.ok(pet.daily_cost_myr > 0);
  }
});

const has = (p) => existsSync(new URL(p, import.meta.url));
const parity = has('./fixtures/parity.json') && has('./model.json');
test('parity with Python', { skip: parity ? false : 'parity.json or model.json absent' }, () => {
  const model = read('./model.json');
  const { cases } = read('./fixtures/parity.json');
  assert.ok(cases.length > 0);
  for (const c of cases) {
    const p = predictProba(model, c.listing);
    assert.equal(p.length, c.probs.length);
    p.forEach((x, i) => close(x, c.probs[i]));
    close(expectedDays(model, p), c.expected_days);
  }
});
