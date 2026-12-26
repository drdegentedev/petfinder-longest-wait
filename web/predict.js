// Prediction as specified in docs/model-json.md. Pure functions, no DOM.

export const NUMERIC_FIELDS = [
  'Type', 'Age', 'Breed1', 'Breed2', 'Gender', 'Color1', 'Color2', 'Color3', 'MaturitySize',
  'FurLength', 'Vaccinated', 'Dewormed', 'Sterilized', 'Health', 'Quantity', 'Fee', 'State',
  'VideoAmt', 'PhotoAmt',
];
export const TEXT_FIELDS = ['Name', 'Description'];

const DERIVED = new Map([
  ['DescriptionWords', (l) => {
    const s = l.Description.trim();
    return s ? s.split(/\s+/).length : 0;
  }],
  ['HasName', (l) => (l.Name.trim() ? 1 : 0)],
  ['PhotoAny', (l) => (l.PhotoAmt > 0 ? 1 : 0)],
  ['IsFree', (l) => (l.Fee === 0 ? 1 : 0)],
]);

const TRANSFORMS = new Map([
  ['identity', (x) => x],
  ['log1p', Math.log1p],
]);

function checkListing(listing) {
  for (const f of NUMERIC_FIELDS) {
    if (!Number.isFinite(listing[f])) throw new Error(`Missing or non-numeric field: ${f}`);
  }
  for (const f of TEXT_FIELDS) {
    if (typeof listing[f] !== 'string') throw new Error(`Missing or non-text field: ${f}`);
  }
}

function valueOf(source, listing) {
  if (DERIVED.has(source)) return DERIVED.get(source)(listing);
  if (NUMERIC_FIELDS.includes(source)) return listing[source];
  throw new Error(`Unknown source: ${source}`);
}

export function buildVector(model, listing) {
  checkListing(listing);
  return model.inputs.flatMap((input) => {
    const x = valueOf(input.source, listing);
    if (input.kind === 'onehot') return input.levels.map((level) => (x === level ? 1 : 0));
    if (input.kind !== 'numeric') throw new Error(`Unknown input kind: ${input.kind}`);
    const t = TRANSFORMS.get(input.transform);
    if (!t) throw new Error(`Unknown transform: ${input.transform}`);
    return [(t(x) - input.mean) / input.std];
  });
}

export function predictProba(model, listing) {
  const vector = buildVector(model, listing);
  const logits = model.coef.map((row, k) => {
    if (row.length !== vector.length) throw new Error('Model coef does not match its inputs');
    return row.reduce((sum, c, i) => sum + c * vector[i], model.intercept[k]);
  });
  const max = Math.max(...logits);
  const exp = logits.map((z) => Math.exp(z - max));
  const total = exp.reduce((a, b) => a + b, 0);
  return exp.map((e) => e / total);
}

export function expectedDays(model, probs) {
  return probs.reduce((sum, p, k) => sum + p * model.speed_days[k], 0);
}

export function fundingGap(days, dailyCost) {
  if (!Number.isFinite(dailyCost) || dailyCost < 0) {
    throw new Error('dailyCost must be a number of 0 or more');
  }
  return days * dailyCost;
}
