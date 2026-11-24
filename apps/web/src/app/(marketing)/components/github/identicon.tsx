import { buildIdenticon, IDENTICON_GRID_SIZE } from "@/app/(marketing)/lib/identicon";

type IdenticonProperties = {
  seed: string;
  sizeInPixels: number;
};

const SATURATION_PERCENT = 55;
const LIGHTNESS_PERCENT = 55;
const BACKGROUND_COLOR = "#f0f0f0";
const PADDING_IN_CELLS = 0.5;

export function Identicon({ seed, sizeInPixels }: IdenticonProperties) {
  const { hue, cells } = buildIdenticon(seed);
  const viewBoxSize = IDENTICON_GRID_SIZE + PADDING_IN_CELLS * 2;

  return (
    <svg
      aria-hidden="true"
      width={sizeInPixels}
      height={sizeInPixels}
      viewBox={`0 0 ${viewBoxSize} ${viewBoxSize}`}
      className="shrink-0 rounded-full border border-gh-border"
    >
      <rect width={viewBoxSize} height={viewBoxSize} fill={BACKGROUND_COLOR} />
      {cells.map((cell) => (
        <rect
          key={cell.id}
          x={cell.column + PADDING_IN_CELLS}
          y={cell.row + PADDING_IN_CELLS}
          width={1}
          height={1}
          fill={`hsl(${hue} ${SATURATION_PERCENT}% ${LIGHTNESS_PERCENT}%)`}
        />
      ))}
    </svg>
  );
}
