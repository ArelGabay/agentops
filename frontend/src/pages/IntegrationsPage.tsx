import {
  ChevronRight,
  KeyRound,
  Link2,
  PlugZap,
  ShieldAlert,
} from "lucide-react";

import { PageHeader } from "../components/layout/PageHeader";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { NoticeCard } from "../components/ui/NoticeCard";
import { StatusBadge } from "../components/ui/StatusBadge";
import { useSettingsSummary } from "../hooks";

// IntegrationsPage is a read-only product surface built from the settings
// summary endpoint rather than a separate integrations backend.

function capabilityStatusToBadgeStatus(
  status: "available" | "unavailable" | "optional",
) {
  if (status === "available") {
    return "success" as const;
  }

  if (status === "optional") {
    return "in-progress" as const;
  }

  return "canceled" as const;
}

function formatCapabilityStatus(
  status: "available" | "unavailable" | "optional",
) {
  if (status === "available") {
    return "Available";
  }

  if (status === "optional") {
    return "Optional";
  }

  return "Unavailable";
}

function formatCapabilityDescription(name: string, fallback: string) {
  // Some backend capability descriptions are API-focused, so the page rewrites
  // them into more product-facing language for the UI.
  const descriptions: Record<string, string> = {
    "Trace ingestion": "Capture and store trace activity from agent runs.",
    "Span ingestion": "Track step-by-step execution inside each trace.",
    Evaluations: "Store and review quality evaluations for agent outputs.",
    "Dashboard summary": "Aggregate system metrics for operational monitoring.",
    "Python SDK": "Send telemetry from Python agents into AgentOps.",
    "LangChain callback":
      "Optional LangChain integration for automatic trace reporting.",
  };

  return descriptions[name] ?? fallback;
}

function IntegrationRow({
  name,
  status,
  description,
}: {
  name: string;
  status: "available" | "unavailable" | "optional";
  description: string;
}) {
  return (
    <div className="flex items-center justify-between gap-4 border-b border-app-border py-3 last:border-0">
      <div className="flex min-w-0 items-center gap-3">
        <span className="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-white/[0.06] text-xs font-semibold text-slate-200">
          {name.slice(0, 2)}
        </span>
        <div className="min-w-0">
          <p className="truncate text-sm font-medium text-slate-100">{name}</p>
          <p className="mt-0.5 text-xs text-slate-500">{description}</p>
        </div>
      </div>

      <StatusBadge
        status={capabilityStatusToBadgeStatus(status)}
        label={formatCapabilityStatus(status)}
      />
    </div>
  );
}

export function IntegrationsPage() {
  const settingsQuery = useSettingsSummary();

  const settings = settingsQuery.data;
  const isLoading = settingsQuery.isLoading;
  const isError = settingsQuery.isError;

  const capabilities = settings?.capabilities ?? [];
  const unavailableFeatures = settings?.unavailable_features ?? [];

  const availableCount = capabilities.filter(
    (capability) => capability.status === "available",
  ).length;

  const optionalCount = capabilities.filter(
    (capability) => capability.status === "optional",
  ).length;

  const unavailableCount = unavailableFeatures.length;

  const apiKeyFeature = unavailableFeatures.find(
    (feature) => feature.name === "API key management",
  );

  const notificationFeature = unavailableFeatures.find(
    (feature) => feature.name === "Notification delivery",
  );

  return (
    <>
      <PageHeader
        title="Integrations"
        description="Review platform integrations, SDK support, and current connection capabilities."
      />

      {isLoading && (
        <NoticeCard className="mt-4">Loading integrations...</NoticeCard>
      )}

      {isError && (
        <NoticeCard className="mt-4" tone="error">
          Integrations data is unavailable. Check that the backend is running.
        </NoticeCard>
      )}

      {!isLoading && !isError && (
        <>
          <div className="mt-4 grid gap-4 xl:grid-cols-3">
            <Card className="p-5">
              <div className="flex items-start gap-3">
                <div className="grid h-10 w-10 place-items-center rounded-lg bg-violet-600/15 text-violet-300">
                  <PlugZap className="h-5 w-5" />
                </div>
                <div>
                  <h2 className="text-sm font-semibold text-white">
                    Active Capabilities
                  </h2>
                  <p className="mt-1 text-2xl font-semibold text-slate-100">
                    {availableCount}
                  </p>
                  <p className="mt-1 text-sm text-slate-400">
                    Backend-backed integrations currently available.
                  </p>
                </div>
              </div>
            </Card>

            <Card className="p-5">
              <div className="flex items-start gap-3">
                <div className="grid h-10 w-10 place-items-center rounded-lg bg-amber-500/15 text-amber-300">
                  <Link2 className="h-5 w-5" />
                </div>
                <div>
                  <h2 className="text-sm font-semibold text-white">
                    Optional Support
                  </h2>
                  <p className="mt-1 text-2xl font-semibold text-slate-100">
                    {optionalCount}
                  </p>
                  <p className="mt-1 text-sm text-slate-400">
                    Available when optional local dependencies are installed.
                  </p>
                </div>
              </div>
            </Card>

            <Card className="p-5">
              <div className="flex items-start gap-3">
                <div className="grid h-10 w-10 place-items-center rounded-lg bg-rose-500/15 text-rose-300">
                  <ShieldAlert className="h-5 w-5" />
                </div>
                <div>
                  <h2 className="text-sm font-semibold text-white">
                    Not Yet Implemented
                  </h2>
                  <p className="mt-1 text-2xl font-semibold text-slate-100">
                    {unavailableCount}
                  </p>
                  <p className="mt-1 text-sm text-slate-400">
                    Honest gaps that are still outside the current product
                    scope.
                  </p>
                </div>
              </div>
            </Card>
          </div>

          <div className="mt-4 grid gap-4 xl:grid-cols-[1.3fr_0.85fr]">
            <Card className="p-5">
              <div className="mb-5 flex items-center justify-between">
                <div>
                  <h2 className="text-sm font-semibold text-white">
                    Integration Directory
                  </h2>
                  <p className="mt-1 text-sm text-slate-400">
                    Real capabilities exposed by the current backend and SDK.
                  </p>
                </div>
                <Button disabled variant="secondary">
                  Read-only
                </Button>
              </div>

              {capabilities.length > 0 ? (
                <div>
                  {capabilities.map((capability) => (
                    <IntegrationRow
                      key={capability.name}
                      name={capability.name}
                      status={capability.status}
                      description={formatCapabilityDescription(
                        capability.name,
                        capability.description,
                      )}
                    />
                  ))}
                </div>
              ) : (
                <EmptyState
                  title="No integration capability data available."
                  description="The backend did not return any integration summary data."
                  icon={<PlugZap className="h-5 w-5" />}
                />
              )}
            </Card>

            <div className="space-y-4">
              <Card className="p-5">
                <h2 className="text-sm font-semibold text-white">
                  API Key Management
                </h2>
                <p className="mt-1 text-sm text-slate-400">
                  AgentOps does not expose real API key management yet.
                </p>

                <EmptyState
                  className="mt-5"
                  title="API key workflows unavailable"
                  description={
                    apiKeyFeature?.reason ??
                    "Authentication and API key storage are not implemented yet."
                  }
                  icon={<KeyRound className="h-5 w-5" />}
                />
              </Card>

              <Card className="p-5">
                <h2 className="text-sm font-semibold text-white">
                  Delivery Channels
                </h2>
                <p className="mt-1 text-sm text-slate-400">
                  Notification and outbound provider connections are not
                  configured yet.
                </p>

                <EmptyState
                  className="mt-5"
                  title="Notification delivery unavailable"
                  description={
                    notificationFeature?.reason ??
                    "Alert delivery channels are not implemented yet."
                  }
                  icon={<ShieldAlert className="h-5 w-5" />}
                />
              </Card>

              <Card className="p-5">
                <h2 className="text-sm font-semibold text-white">
                  Connection Model
                </h2>
                <p className="mt-1 text-sm text-slate-400">
                  Current integrations are surfaced through backend capability
                  states and local SDK support.
                </p>

                <Button className="mt-4 w-full" disabled variant="secondary">
                  Connection management unavailable
                  <ChevronRight className="h-4 w-4" />
                </Button>
              </Card>
            </div>
          </div>
        </>
      )}
    </>
  );
}
