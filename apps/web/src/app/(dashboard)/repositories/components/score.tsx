import { mergeClassNames } from "@antibody/ui/classnames";

const HEALTHY_SCORE = 70;

type ScoreBarProperties = {
  score: number | null;
};

export function ScoreBar({ score }: ScoreBarProperties) {
  if (score === null) {
    return <p className="text-[12px] text-muted">Not diagnosed yet</p>;
  }

  const isHealthy = score >= HEALTHY_SCORE;

  return (
    <div className="flex items-center gap-3">
      <div
        role="meter"
        aria-label="Harness score"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={score}
        className="h-1 flex-1 overflow-hidden rounded-full bg-line"
      >
        <div
          className={mergeClassNames(
            "h-full rounded-full transition-[width] duration-400 ease-signature",
            isHealthy ? "bg-immune" : "bg-infection",
          )}
          style={{ width: `${score}%` }}
        />
      </div>
      <p className="font-mono text-[12px] text-bone">
        {score}
        <span className="text-muted">/100</span>
      </p>
    </div>
  );
}
