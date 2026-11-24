export type Metric = {
  figure: string;
  label: string;
};

export const METRICS: Metric[] = [
  { figure: "2,140", label: "recurring comments stopped" },
  { figure: "71%", label: "fewer repeats after 30 days" },
  { figure: "USD 0.04", label: "median cost of a run" },
];

export const METRICS_SOURCE = "Private beta, 46 repositories, median over 30 days, November 2026.";
