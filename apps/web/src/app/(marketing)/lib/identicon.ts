export type IdenticonCell = {
  id: string;
  column: number;
  row: number;
};

export type Identicon = {
  hue: number;
  cells: IdenticonCell[];
};

const GRID_SIZE = 5;
const MIRRORED_COLUMNS = 3;
const HASH_MULTIPLIER = 31;
const HASH_MODULUS = 2147483647;
const HUE_RANGE = 360;
const BITS_PER_CELL = 1;

function hashSeed(seed: string): number {
  let hash = 7;

  for (const character of seed) {
    hash = (hash * HASH_MULTIPLIER + character.charCodeAt(0)) % HASH_MODULUS;
  }

  return hash;
}

export function buildIdenticon(seed: string): Identicon {
  const hash = hashSeed(seed);
  const cells: IdenticonCell[] = [];

  for (let row = 0; row < GRID_SIZE; row += 1) {
    for (let column = 0; column < MIRRORED_COLUMNS; column += 1) {
      const bitIndex = row * MIRRORED_COLUMNS + column;
      const isFilled = Math.floor(hash / 2 ** (bitIndex * BITS_PER_CELL)) % 2 === 1;

      if (!isFilled) {
        continue;
      }

      cells.push({ id: `${row}-${column}`, column, row });

      if (column < MIRRORED_COLUMNS - 1) {
        const mirroredColumn = GRID_SIZE - 1 - column;
        cells.push({ id: `${row}-${mirroredColumn}`, column: mirroredColumn, row });
      }
    }
  }

  return { hue: hash % HUE_RANGE, cells };
}

export const IDENTICON_GRID_SIZE = GRID_SIZE;
