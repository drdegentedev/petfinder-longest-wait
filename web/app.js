import { predictProba, expectedDays, fundingGap, TEXT_FIELDS } from './predict.js';
import { choicesFor, breedName } from './choices.js';

const $ = (id) => document.getElementById(id);

// All text goes through textContent: listing text is untrusted.
function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children);
  return node;
}

const BANDS = ['Same day', '1 to 7 days', '8 to 30 days', '31 to 90 days', 'Not adopted after 100 days'];
const YES_NO = { 1: 'Yes', 2: 'No', 3: 'Not sure' };
const TYPES = { 1: 'Dog', 2: 'Cat' };

// Fields whose choices come from labels.json.
const LABELLED = Symbol('labelled');
const BREEDS = ['Breed1', 'Breed2'];

// [source, label, options | hint, initial value, min]
const FIELDS = [
  ['Name', 'Name', 'Optional'],
  ['Type', 'Type', TYPES],
  ['Age', 'Age (months)', 'Whole months', '', 0],
  ['Gender', 'Gender', { 1: 'Male', 2: 'Female', 3: 'Mixed group' }],
  ['Breed1', 'Main breed', LABELLED],
  ['Breed2', 'Second breed', LABELLED],
  ['Color1', 'Main color', LABELLED],
  ['Color2', 'Second color', LABELLED],
  ['Color3', 'Third color', LABELLED],
  ['MaturitySize', 'Size at maturity', { 1: 'Small', 2: 'Medium', 3: 'Large', 4: 'Extra large' }],
  ['FurLength', 'Fur length', { 1: 'Short', 2: 'Medium', 3: 'Long' }],
  ['Vaccinated', 'Vaccinated', YES_NO],
  ['Dewormed', 'Dewormed', YES_NO],
  ['Sterilized', 'Sterilized', YES_NO],
  ['Health', 'Health', { 1: 'Healthy', 2: 'Minor injury', 3: 'Serious injury' }],
  ['Quantity', 'Pets in this listing', 'At least 1', 1, 1],
  ['Fee', 'Adoption fee (MYR)', '0 if free', 0, 0],
  ['State', 'State', LABELLED],
  ['VideoAmt', 'Videos', 'Number of videos', 0, 0],
  ['PhotoAmt', 'Photos', 'Number of photos', 0, 0],
  ['Description', 'Description', 'Optional'],
];

function control([source, label, extra, initial, min]) {
  const id = `f-${source}`;
  const isText = TEXT_FIELDS.includes(source);
  let input;
  let hint = typeof extra === 'string' ? extra : '';
  if (extra === LABELLED) {
    input = el('select', { required: true }); // filled once labels.json has loaded
  } else if (typeof extra === 'object') {
    input = el('select', {}, ...Object.entries(extra).map(([value, text]) => el('option', { value }, text)));
  } else if (source === 'Description') {
    input = el('textarea', { rows: 4 });
  } else if (isText) {
    input = el('input', { type: 'text' });
  } else {
    input = el('input', { type: 'number', min, step: source === 'Fee' ? 'any' : 1, value: initial, required: true });
  }
  Object.assign(input, { id, name: source });
  const box = el('div', { className: isText ? 'field wide' : 'field' }, el('label', { htmlFor: id }, label), input);
  if (hint) {
    box.append(el('small', { id: `${id}-hint` }, hint));
    input.setAttribute('aria-describedby', `${id}-hint`);
  }
  return box;
}

const costField = el('div', { className: 'field wide cost' },
  el('label', { htmlFor: 'f-cost' }, 'Daily upkeep cost (MYR)'),
  el('input', { id: 'f-cost', name: 'dailyCost', type: 'number', min: 0, step: 'any', required: true }),
  el('small', {}, 'What one day of care for this listing costs your shelter.'));
$('fields').append(...FIELDS.map(control), costField);

const money = (x) => `MYR ${x.toLocaleString('en-MY', { maximumFractionDigits: 0 })}`;
const percent = (p) => `${(p * 100).toFixed(1)}%`;

function estimate(model, listing, dailyCost) {
  const probs = predictProba(model, listing);
  const days = expectedDays(model, probs);
  return { probs, days, gap: fundingGap(days, dailyCost) };
}

function showResult({ probs, days, gap }) {
  $('days').textContent = `${days.toFixed(1)} days`;
  $('gap').textContent = money(gap);
  $('bar').replaceChildren(...probs.map((p, k) => {
    const part = el('span', { className: `band-${k}` });
    part.style.width = percent(p);
    return part;
  }));
  $('legend').replaceChildren(...probs.map((p, k) =>
    el('li', {}, el('i', { className: `band-${k}` }), el('span', {}, BANDS[k]), el('b', {}, percent(p)))));
  $('result').hidden = false;
}

// Required fields start on an empty "Choose" entry; optional ones start on None (0).
function fill(labels, source) {
  const choices = choicesFor(labels, source, Number($('f-Type').value));
  const placeholder = choices[0][0] === 0 ? [] : [el('option', { value: '' }, 'Choose…')];
  $(`f-${source}`).replaceChildren(...placeholder,
    ...choices.map(([value, text]) => el('option', { value }, text)));
}

function setupForm(model, labels) {
  const form = $('listing-form');
  for (const [source, , extra] of FIELDS) if (extra === LABELLED) fill(labels, source);
  $('f-Type').addEventListener('change', () => BREEDS.forEach((source) => fill(labels, source)));
  form.querySelector('button').disabled = false;
  // A shown estimate must never belong to older inputs.
  form.addEventListener('input', () => { $('result').hidden = true; $('form-error').textContent = ''; });
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const data = new FormData(form);
    const number = (key) => (data.get(key) === '' ? NaN : Number(data.get(key)));
    const listing = Object.fromEntries(FIELDS.map(([source]) =>
      [source, TEXT_FIELDS.includes(source) ? data.get(source) : number(source)]));
    try {
      showResult(estimate(model, listing, number('dailyCost')));
      $('result').scrollIntoView({ block: 'nearest' });
    } catch (error) {
      $('result').hidden = true;
      $('form-error').textContent = error.message;
    }
  });
}

function sponsor(pet, button) {
  const dialog = $('sponsor-dialog');
  const { Name: name } = pet.listing;
  $('dialog-title').textContent = `Sponsor ${name}`;
  $('dialog-text').textContent =
    `Estimated cost gap: ${money(pet.gap)} (${pet.days.toFixed(0)} days at MYR ${pet.daily_cost_myr} per day, simulated cost).`;
  dialog.returnValue = '';
  dialog.onclose = () => {
    if (dialog.returnValue !== 'confirm') return;
    button.textContent = 'Sponsored (simulated)';
    button.disabled = true;
    $('announce').textContent = `Simulated sponsorship of ${name} recorded. No money moved.`;
  };
  dialog.showModal();
}

function petCard(pet, labels) {
  const { listing } = pet;
  const button = el('button', { type: 'button' }, 'Sponsor');
  button.setAttribute('aria-label', `Sponsor ${listing.Name} (simulated)`);
  button.addEventListener('click', () => sponsor(pet, button));
  return el('li', { className: 'tag' },
    el('p', { className: 'stamp' }, 'Simulated pet'),
    el('h3', {}, listing.Name),
    el('p', { className: 'meta' }, `${TYPES[listing.Type]} · ${breedName(labels, listing.Breed1)} · ${listing.Age} ${listing.Age === 1 ? 'month' : 'months'}${listing.Quantity > 1 ? ` · group of ${listing.Quantity}` : ''}`),
    el('p', {}, listing.Description || 'No description.'),
    el('p', { className: 'gap' }, el('b', {}, money(pet.gap)), ' cost gap'),
    el('p', { className: 'meta' }, `${pet.days.toFixed(0)} expected days × MYR ${pet.daily_cost_myr}/day (simulated)`),
    button);
}

async function getJson(url) {
  const response = await fetch(url);
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`${url}: HTTP ${response.status}`);
  return response.json();
}

function banner(text) {
  $('banner').textContent = text;
  $('banner').hidden = false;
}

async function main() {
  const labels = await getJson('labels.json');
  if (!labels) throw new Error('labels.json is missing');
  let model = await getJson('model.json');
  if (!model) {
    model = await getJson('fixtures/toy-model.json');
    if (!model) throw new Error('No model file found');
    banner('This is a demo model, not trained: the numbers below are illustrative only.');
  }
  setupForm(model, labels);

  const { pets } = await getJson('fixtures/sample-pets.json');
  const ranked = pets
    .map((pet) => ({ ...pet, ...estimate(model, pet.listing, pet.daily_cost_myr) }))
    .sort((a, b) => b.gap - a.gap);
  $('pets').replaceChildren(...ranked.map((pet) => petCard(pet, labels)));
}

function showView() {
  const view = location.hash === '#rescuer' ? 'rescuer' : 'donor';
  for (const id of ['donor', 'rescuer']) $(id).hidden = id !== view;
  for (const link of document.querySelectorAll('nav a')) {
    if (link.hash === `#${view}`) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  }
}

addEventListener('hashchange', showView);
showView();
main().catch((error) => banner(`The demo could not load: ${error.message}`));
