"use client";

import { useState } from "react";

import { Clock01Icon } from "hugeicons-react";

import { Badge } from "@antibody/ui/badge";
import { Empty } from "@antibody/ui/empty";
import { Table } from "@antibody/ui/table/root";
import { TableBody } from "@antibody/ui/table/body";
import { TableCell } from "@antibody/ui/table/cell";
import { TableHead } from "@antibody/ui/table/head";
import { TableHeader } from "@antibody/ui/table/header";
import { TableRow } from "@antibody/ui/table/row";

import { RunDialog } from "@/app/(dashboard)/repositories/[owner]/[name]/components/rundialog";
import { formatIsoDate, humanizeIdentifier } from "@/utils/format";

import type { RunDetail } from "@/lib/runs/schema";

type RunsProperties = {
  runs: RunDetail[];
  repositoryUrl: string;
};

const COST_DIGITS = 4;

function pickStatusTone(status: string) {
  if (status === "failed") {
    return "infection";
  }

  return status === "succeeded" ? "immune" : "neutral";
}

export function Runs({ runs, repositoryUrl }: RunsProperties) {
  const [selected, setSelected] = useState<RunDetail | null>(null);

  if (runs.length === 0) {
    return (
      <Empty
        icon={<Clock01Icon className="size-6" />}
        title="No runs yet"
        message="The first run starts after the setup pull request is merged. Each run that opens a pull request appears here with its cost and evidence."
      />
    );
  }

  return (
    <>
      <div className="overflow-x-auto">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead scope="col">Date</TableHead>
              <TableHead scope="col">Pull request</TableHead>
              <TableHead scope="col">Status</TableHead>
              <TableHead scope="col" className="text-right">
                Cost, USD
              </TableHead>
              <TableHead scope="col">
                <span className="sr-only">Details</span>
              </TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {runs.map((run) => (
              <TableRow
                key={run.id}
                className="cursor-pointer hover:bg-surface"
                onClick={() => setSelected(run)}
              >
                <TableCell className="font-mono text-[13px]">
                  {formatIsoDate(run.startedAt)}
                </TableCell>
                <TableCell className="font-mono text-[13px]">
                  {run.pullRequestUrl ? (
                    <a
                      href={run.pullRequestUrl}
                      onClick={(event) => event.stopPropagation()}
                      className="text-bone-bright"
                    >
                      #{run.pullRequestNumber}
                    </a>
                  ) : (
                    <span className="text-muted">None</span>
                  )}
                </TableCell>
                <TableCell>
                  <Badge tone={pickStatusTone(run.status)}>{humanizeIdentifier(run.status)}</Badge>
                </TableCell>
                <TableCell className="text-right font-mono text-[13px]">
                  {run.costInDollars.toFixed(COST_DIGITS)}
                </TableCell>
                <TableCell className="text-right">
                  <button
                    type="button"
                    onClick={(event) => {
                      event.stopPropagation();
                      setSelected(run);
                    }}
                    className="cursor-pointer text-[13px] text-muted hover:text-bone-bright"
                    aria-label={`Open run of ${formatIsoDate(run.startedAt)}`}
                  >
                    Open
                  </button>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </div>
      <RunDialog run={selected} repositoryUrl={repositoryUrl} onClose={() => setSelected(null)} />
    </>
  );
}
