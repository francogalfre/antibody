import type { ReactNode } from "react";

type EmptyProperties = {
  message: string;
  title?: string;
  icon?: ReactNode;
  tone?: "neutral" | "problem";
  children?: ReactNode;
};

export function Empty({ message, title, icon, tone = "neutral", children }: EmptyProperties) {
  const isProblem = tone === "problem";

  return (
    <div
      role={isProblem ? "alert" : "status"}
      className="flex flex-col items-center gap-3 rounded-panel border border-dashed border-line-strong px-6 py-12 text-center animate-rise"
    >
      {icon ? (
        <span aria-hidden="true" className={isProblem ? "text-infection-text" : "text-muted"}>
          {icon}
        </span>
      ) : null}
      {title ? (
        <h2 className="text-[16px] font-semibold tracking-tight text-bone-bright">{title}</h2>
      ) : null}
      <p className="max-w-md text-[14px] text-muted">{message}</p>
      {children ? <div className="mt-2 flex flex-wrap justify-center gap-3">{children}</div> : null}
    </div>
  );
}
