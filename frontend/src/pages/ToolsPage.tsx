import { ArrowRight, Search, Wrench } from "lucide-react";

import { PageHeader } from "../components/layout/PageHeader";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";

// ToolsPage is intentionally honest: it explains the product direction for
// tool observability without pretending live tool browsing already exists.

export function ToolsPage() {
  return (
    <>
      <PageHeader
        title="Tools"
        description="Review the current scope of tool observability in AgentOps."
      />

      <div className="mt-4 grid gap-4 xl:grid-cols-3">
        <Card className="p-5">
          <div className="flex items-start gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-lg bg-violet-600/15 text-violet-300">
              <Wrench className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-white">
                Tool Observability
              </h2>
              <p className="mt-2 text-sm text-slate-400">
                AgentOps is designed to track tool activity as part of broader
                agent execution visibility.
              </p>
            </div>
          </div>
        </Card>

        <Card className="p-5">
          <div className="flex items-start gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-lg bg-blue-500/15 text-blue-300">
              <Search className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-white">
                Current Product State
              </h2>
              <p className="mt-2 text-sm text-slate-400">
                Tool-call browsing and aggregated tool activity are not exposed
                in the UI yet.
              </p>
            </div>
          </div>
        </Card>

        <Card className="p-5">
          <div className="flex items-start gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-lg bg-amber-500/15 text-amber-300">
              <ArrowRight className="h-5 w-5" />
            </div>
            <div>
              <h2 className="text-sm font-semibold text-white">
                What Exists Today
              </h2>
              <p className="mt-2 text-sm text-slate-400">
                The current product centers on traces, spans, evaluations,
                settings, integrations, and SDK ingestion workflows.
              </p>
            </div>
          </div>
        </Card>
      </div>

      <Card className="mt-4 p-6">
        <div className="mb-5">
          <h2 className="text-sm font-semibold text-white">Tool Directory</h2>
          <p className="mt-1 text-sm text-slate-400">
            This page is intentionally read-only until real tool activity
            browsing is added.
          </p>
        </div>

        <EmptyState
          title="Tool activity is not surfaced yet."
          description="AgentOps does not yet expose live tool lists, per-tool metrics, or execution history in the frontend."
          icon={<Wrench className="h-5 w-5" />}
        />

        <div className="mt-5 flex flex-wrap gap-3">
          <Button disabled variant="secondary">
            Read-only surface
          </Button>
          <Button disabled variant="secondary">
            Tool activity unavailable
          </Button>
        </div>
      </Card>
    </>
  );
}
