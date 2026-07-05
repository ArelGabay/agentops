import { useState } from "react";
import { Activity, Bot, CheckCircle2, Clock3, Users } from "lucide-react";

import { PageHeader } from "../components/layout/PageHeader";
import { MetricCard } from "../components/metrics/MetricCard";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { NoticeCard } from "../components/ui/NoticeCard";
import { RefreshButton } from "../components/ui/RefreshButton";
import { SearchInput } from "../components/ui/SearchInput";
import { StatusBadge } from "../components/ui/StatusBadge";
import { useAgentsSummary } from "../hooks";

// AgentsPage turns the backend summary response into a read-only operational
// directory of agents, metrics, and recent status information.

const metricCardTemplates = [
  {
    title: "Total Agents",
    trend: "up" as const,
    tone: "violet" as const,
    icon: <Users className="h-5 w-5" />,
    sparkline: [22, 24, 21, 25, 23, 24, 26, 25, 27, 28, 29, 30],
  },
  {
    title: "Active Agents",
    trend: "up" as const,
    tone: "emerald" as const,
    icon: <Activity className="h-5 w-5" />,
    sparkline: [16, 15, 18, 17, 16, 18, 19, 18, 20, 19, 21, 22],
  },
  {
    title: "Avg. Success Rate",
    trend: "up" as const,
    tone: "blue" as const,
    icon: <CheckCircle2 className="h-5 w-5" />,
    sparkline: [62, 64, 60, 66, 68, 67, 69, 71, 70, 74, 76, 78],
  },
  {
    title: "Avg. Latency",
    trend: "down" as const,
    tone: "amber" as const,
    icon: <Clock3 className="h-5 w-5" />,
    sparkline: [58, 55, 54, 50, 47, 44, 42, 41, 38, 36, 34, 32],
  },
  {
    title: "Total Traces",
    trend: "up" as const,
    tone: "violet" as const,
    icon: <Bot className="h-5 w-5" />,
    sparkline: [34, 37, 36, 39, 41, 42, 44, 46, 45, 49, 52, 55],
  },
];

const agentTableColumns =
  "minmax(200px,1.2fr) minmax(160px,1fr) 120px 110px 132px 126px 190px 116px";

function formatNumber(value: number) {
  return new Intl.NumberFormat("en-US").format(value);
}

function formatPercent(value: number) {
  return `${value.toFixed(1)}%`;
}

function formatLatency(milliseconds: number | null) {
  if (milliseconds === null) {
    return "N/A";
  }

  if (milliseconds >= 1000) {
    return `${(milliseconds / 1000).toFixed(2)}s`;
  }

  return `${Math.round(milliseconds)}ms`;
}

function formatDateTime(value: string | null) {
  if (value === null) {
    return "N/A";
  }

  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

type AgentRowStatus =
  | "success"
  | "error"
  | "timeout"
  | "in-progress"
  | "canceled";

type AgentRow = {
  id: string;
  name: string;
  environment: string;
  traceCount: string;
  successRate: string;
  averageLatency: string;
  lastActivity: string;
  lastStatus: AgentRowStatus | null;
};

export function AgentsPage() {
  const agentsQuery = useAgentsSummary();

  const agents = agentsQuery.data ?? [];
  const isLoading = agentsQuery.isLoading;
  const isError = agentsQuery.isError;
  const isFetching = agentsQuery.isFetching;

  const [searchQuery, setSearchQuery] = useState("");

  const totalAgents = agents.length;
  const activeAgents = agents.filter((agent) => agent.trace_count > 0).length;

  const agentsWithLatency = agents.filter(
    (agent) => agent.average_latency_ms !== null,
  );
  const averageSuccessRate =
    totalAgents > 0
      ? agents.reduce((sum, agent) => sum + agent.success_rate, 0) / totalAgents
      : 0;
  const averageLatency =
    agentsWithLatency.length > 0
      ? agentsWithLatency.reduce(
          (sum, agent) => sum + (agent.average_latency_ms ?? 0),
          0,
        ) / agentsWithLatency.length
      : null;
  const totalTraces = agents.reduce((sum, agent) => sum + agent.trace_count, 0);

  // These cards reuse one visual template but swap in live agent metrics from
  // the backend summary response.
  const agentMetricCards = metricCardTemplates.map((metric) => {
    if (metric.title === "Total Agents") {
      return {
        ...metric,
        value: isLoading ? "..." : formatNumber(totalAgents),
        trendLabel: "Tracked agents",
        trend: "neutral" as const,
      };
    }

    if (metric.title === "Active Agents") {
      return {
        ...metric,
        value: isLoading ? "..." : formatNumber(activeAgents),
        trendLabel: "Agents with traces",
        trend: "neutral" as const,
      };
    }

    if (metric.title === "Avg. Success Rate") {
      return {
        ...metric,
        value: isLoading ? "..." : formatPercent(averageSuccessRate),
        trendLabel: "Across all agents",
        trend: "neutral" as const,
      };
    }

    if (metric.title === "Avg. Latency") {
      return {
        ...metric,
        value: isLoading ? "..." : formatLatency(averageLatency),
        trendLabel: "Agents with latency data",
        trend: "neutral" as const,
      };
    }

    if (metric.title === "Total Traces") {
      return {
        ...metric,
        value: isLoading ? "..." : formatNumber(totalTraces),
        trendLabel: "Across all agents",
        trend: "neutral" as const,
      };
    }

    return {
      ...metric,
      value: isLoading ? "..." : "0",
      trendLabel: "No agent data available",
      trend: "neutral" as const,
    };
  });

  const agentRows: AgentRow[] = agents.map((agent) => {
    // Only statuses the badge component understands should reach the table UI.
    const lastStatus =
      agent.last_trace_status === "success" ||
      agent.last_trace_status === "error" ||
      agent.last_trace_status === "timeout" ||
      agent.last_trace_status === "in-progress" ||
      agent.last_trace_status === "canceled"
        ? agent.last_trace_status
        : null;

    return {
      id: agent.agent_id,
      name: agent.name,
      environment: agent.environment,
      traceCount: formatNumber(agent.trace_count),
      successRate: formatPercent(agent.success_rate),
      averageLatency: formatLatency(agent.average_latency_ms),
      lastActivity: formatDateTime(agent.last_trace_started_at),
      lastStatus,
    };
  });

  const normalizedSearchQuery = searchQuery.trim().toLowerCase();

  // Search is applied to the already-shaped table rows so the page filters the
  // exact values the user can see on screen.
  const filteredAgentRows = agentRows.filter((agent) => {
    if (normalizedSearchQuery.length === 0) {
      return true;
    }

    return [agent.id, agent.name, agent.environment]
      .join(" ")
      .toLowerCase()
      .includes(normalizedSearchQuery);
  });

  if (isLoading) {
    return <NoticeCard>Loading agents...</NoticeCard>;
  }

  if (isError) {
    return (
      <NoticeCard tone="error">
        Agents data is unavailable. Check that the backend is running.
      </NoticeCard>
    );
  }

  if (agents.length === 0) {
    return (
      <>
        <PageHeader
          title="Agents"
          description="Monitor the health and activity of your tracked agents."
        />

        <Card className="mt-4 p-6">
          <EmptyState
            title="No agents found yet."
            description="Seed demo data or ingest traces to populate this directory."
            icon={<Users className="h-5 w-5" />}
          />
        </Card>
      </>
    );
  }
  return (
    <>
      <div className="flex flex-col gap-4 sm:flex-row sm:items-start sm:justify-between">
        <PageHeader
          title="Agents"
          description="Monitor the health and activity of your tracked agents."
        />
        <RefreshButton
          isRefreshing={isFetching}
          onRefresh={() => {
            void agentsQuery.refetch();
          }}
        />
      </div>

      <div className="mt-4 grid gap-4 sm:grid-cols-2 xl:grid-cols-5">
        {agentMetricCards.map((metric) => (
          <MetricCard key={metric.title} {...metric} />
        ))}
      </div>

      <Card className="mt-4 p-5">
        <div className="mb-5 flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h2 className="text-sm font-semibold text-white">
              Agent Directory
            </h2>
            <p className="mt-1 text-sm text-slate-400">
              Read-only operational overview of tracked agents.
            </p>
          </div>

          <div className="w-full max-w-md">
            <SearchInput
              onChange={setSearchQuery}
              placeholder="Search by agent name, ID, or environment..."
              value={searchQuery}
            />
          </div>
        </div>

        <div
          className="overflow-x-auto rounded-lg border border-app-border"
          aria-label="Agents table"
          role="region"
        >
          <div className="min-w-[1120px]">
            <div
              className="grid items-center gap-4 bg-white/[0.03] px-4 py-3 text-xs font-medium uppercase text-slate-500"
              style={{ gridTemplateColumns: agentTableColumns }}
            >
              <span>Agent</span>
              <span>Agent ID</span>
              <span>Environment</span>
              <span>Traces</span>
              <span>Success Rate</span>
              <span>Avg. Latency</span>
              <span>Last Activity</span>
              <span>Last Status</span>
            </div>

            {filteredAgentRows.map((agent) => (
              <div
                className="grid items-center gap-4 border-t border-app-border px-4 py-3 text-sm"
                key={agent.id}
                style={{ gridTemplateColumns: agentTableColumns }}
              >
                <span className="truncate font-medium text-slate-100">
                  {agent.name}
                </span>
                <span className="truncate text-violet-300">{agent.id}</span>
                <span className="whitespace-nowrap text-slate-300">
                  {agent.environment}
                </span>
                <span className="whitespace-nowrap text-slate-300">
                  {agent.traceCount}
                </span>
                <span className="whitespace-nowrap text-slate-300">
                  {agent.successRate}
                </span>
                <span className="whitespace-nowrap text-slate-300">
                  {agent.averageLatency}
                </span>
                <span className="whitespace-nowrap text-slate-300">
                  {agent.lastActivity}
                </span>
                <span>
                  {agent.lastStatus ? (
                    <StatusBadge status={agent.lastStatus} />
                  ) : (
                    <span className="text-slate-500">N/A</span>
                  )}
                </span>
              </div>
            ))}

            {filteredAgentRows.length === 0 && (
              <div className="border-t border-app-border p-4">
                <EmptyState title="No agents match the current search." />
              </div>
            )}
          </div>
        </div>
      </Card>
    </>
  );
}
