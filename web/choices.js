// Labelled choices for the coded fields, from labels.json. Pure functions, no DOM.

const byName = (a, b) => a.name.localeCompare(b.name, 'en');
const pair = (item) => [item.id, item.name];

// [id, name] pairs for a field, or null when the field has no labels.
export function choicesFor(labels, source, type) {
  const breeds = () => labels.breeds.filter((b) => b.type === type).sort(byName).map(pair);
  switch (source) {
    case 'Breed1': return breeds();
    case 'Breed2': return [[0, 'None (single breed)'], ...breeds()];
    case 'Color1': return labels.colors.map(pair);
    case 'Color2':
    case 'Color3': return [[0, 'None'], ...labels.colors.map(pair)];
    case 'State': return labels.states.map(pair);
    default: return null;
  }
}

export function breedName(labels, id) {
  const breed = labels.breeds.find((b) => b.id === id);
  if (!breed) throw new Error(`No label for breed ${id}`);
  return breed.name;
}
