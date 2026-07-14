import { useState } from "react";
import { useParams } from "react-router-dom";
import { ChevronRight, Sparkles, X } from "lucide-react";

import { Card } from "../components/ui/Card";
import { IconButton } from "../components/ui/IconButton";
import { KeyValueList } from "../components/ui/KeyValueList";
import { StatusBadge } from "../components/ui/StatusBadge";
import { Tabs } from "../components/ui/Tabs";
import { TimelinePreview } from "../components/ui/TimelinePreview";
import { EmptyState } from "../components/ui/EmptyState";
import { NoticeCard } from "../components/ui/NoticeCard";
import { useTraceDetail } from "../hooks";
import { ApiError } from "../services/apiClient";

// TraceDetailsPage is the main debugging workspace. It organizes one trace,
// its spans, and its evaluations into tabs plus a selected-span side panel.

type TraceDetailsTab =
  | "Timeline"
  | "Spans"
  | "Input"
  | "Output"
  | "Evaluations"
  | "Attributes";

type SpanDetailsTab = "Overview" | "Input" | "Output" | "Attributes";

const spanDetailsTabs: { label: SpanDetailsTab }[] = [
  { label: "Overview" },
  { label: "Input" },
  { label: "Output" },
  { label: "Attributes" },
];

const traceDetailsTabs: { label: TraceDetailsTab }[] = [
  { label: "Timeline" },
  { label: "Spans" },
  { label: "Input" },
  { label: "Output" },
  { label: "Evaluations" },
  { label: "Attributes" },
];

const spanTableColumns =
  "56px minmax(260px,1.5fr) 88px 116px 180px 104px 96px 96px";

function formatDateTime(value: string | null) {
  if (value === null) {
    return "N/A";
  }

  return new Intl.DateTimeFormat("en-US", {
    dateStyle: "medium",
    timeStyle: "medium",
  }).format(new Date(value));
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

function formatNumber(value: number | null) {
  if (value === null) {
    return "N/A";
  }

  return new Intl.NumberFormat("en-US").format(value);
}

function formatCurrency(value: string | null) {
  if (value === null) {
    return "N/A";
  }

  return `$${Number(value).toFixed(2)}`;
}

function getSpanDisplayName(name: string) {
  return name;
}

function TextBlock({
  title,
  value,
  emptyTitle,
}: {
  title: string;
  value: string | null;
  emptyTitle: string;
}) {
  return (
    <div>
      <h3 className="mb-3 text-sm font-semibold text-white">{title}</h3>
      {value ? (
        <pre className="max-h-72 overflow-auto whitespace-pre-wrap rounded-lg border border-app-border bg-white/[0.03] p-4 text-sm text-slate-300">
          {value}
        </pre>
      ) : (
        <EmptyState title={emptyTitle} />
      )}
    </div>
  );
}

function AttributeList({
  items,
}: {
  items: Array<{ label: string; value: string }>;
}) {
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {items.map((item) => (
        <div
          className="rounded-lg border border-app-border bg-white/[0.03] p-4"
          key={item.label}
        >
          <p className="text-xs uppercase tracking-wide text-slate-500">
            {item.label}
          </p>
          <p className="mt-2 break-words text-sm text-slate-100">
            {item.value}
          </p>
        </div>
      ))}
    </div>
  );
}

export function TraceDetailsPage() {
  const { traceId = "" } = useParams();
  const traceQuery = useTraceDetail(traceId);
  const [selectedSpanId, setSelectedSpanId] = useState<
    string | null | undefined
  >(undefined);
  const [activeTab, setActiveTab] = useState<TraceDetailsTab>("Timeline");
  const [activeSpanTab, setActiveSpanTab] =
    useState<SpanDetailsTab>("Overview");
  const trace = traceQuery.data;
  const isLoading = traceQuery.isLoading;
  const error = traceQuery.error;
  const isNotFound = error instanceof ApiError && error.status === 404;
  const isError = traceQuery.isError;

  if (isLoading) {
    return <NoticeCard>Loading trace details...</NoticeCard>;
  }

  if (isError || !trace) {
    return (
      <NoticeCard tone="error">
        {isNotFound ? "Trace not found." : "Trace details unavailable."}
      </NoticeCard>
    );
  }

  // The timeline preview is derived from spans so the page can keep the raw
  // API response separate from the smaller visual shape the component needs.
  const timelineItems = trace.spans.map((span, index) => ({
    label: span.name,
    sublabel: span.span_type,
    duration: formatLatency(span.latency_ms),
    left: Math.min(index * 12, 88),
    width: 10,
    tone: "blue" as const,
    icon: <Sparkles className="h-4 w-4" />,
  }));
  const toolCalls = trace.tool_calls ?? [];
  const observedToolCalls = toolCalls.filter(
    (toolCall) => toolCall.tool_call_source === "observed",
  );
  const providerDeclaredToolCalls = toolCalls.filter(
    (toolCall) => toolCall.tool_call_source === "provider_declared",
  );

  const toolCallsBySpanId = new Map<string, typeof providerDeclaredToolCalls>();

  for (const toolCall of providerDeclaredToolCalls) {
    if (!toolCall.span_id) {
      continue;
    }

    const spanToolCalls = toolCallsBySpanId.get(toolCall.span_id) ?? [];
    spanToolCalls.push(toolCall);
    toolCallsBySpanId.set(toolCall.span_id, spanToolCalls);
  }

  const selectedSpan =
    selectedSpanId === null
      ? null
      : (trace.spans.find((span) => span.id === selectedSpanId) ??
        trace.spans[0] ??
        null);

  // When no explicit span is selected yet, the page defaults to the first span
  // so the sidebar can still show useful detail immediately.
  const summaryItems = selectedSpan
    ? [
        { label: "Span ID", value: selectedSpan.id },
        { label: "Trace ID", value: selectedSpan.trace_id },
        { label: "Name", value: selectedSpan.name },
        { label: "Type", value: selectedSpan.span_type },
        {
          label: "Status",
          value: (
            <StatusBadge
              status={
                selectedSpan.status as
                  | "success"
                  | "error"
                  | "timeout"
                  | "in-progress"
                  | "canceled"
              }
            />
          ),
        },
        { label: "Started", value: formatDateTime(selectedSpan.started_at) },
        { label: "Ended", value: formatDateTime(selectedSpan.ended_at) },
        { label: "Created", value: formatDateTime(selectedSpan.created_at) },
        { label: "Duration", value: formatLatency(selectedSpan.latency_ms) },
        {
          label: "Total Tokens",
          value: formatNumber(selectedSpan.total_tokens),
        },
        { label: "Total Cost", value: formatCurrency(selectedSpan.total_cost) },
      ]
    : [];

  const traceAttributeItems = [
    { label: "Trace ID", value: trace.id },
    { label: "Agent ID", value: trace.agent_id },
    ...(trace.provider ? [{ label: "Provider", value: trace.provider }] : []),
    { label: "Status", value: trace.status },
    ...(trace.raw_status
      ? [{ label: "Raw Status", value: trace.raw_status }]
      : []),
    { label: "Started", value: formatDateTime(trace.started_at) },
    { label: "Ended", value: formatDateTime(trace.ended_at) },
    { label: "Created", value: formatDateTime(trace.created_at) },
    { label: "Duration", value: formatLatency(trace.latency_ms) },
    { label: "Total Tokens", value: formatNumber(trace.total_tokens) },
    { label: "Total Cost", value: formatCurrency(trace.total_cost) },
  ];

  // Raw provider status is shown only in attributes so badges and table views
  // stay normalized while the deeper debugging data remains available here.
  const selectedSpanAttributeItems = selectedSpan
    ? [
        { label: "Span ID", value: selectedSpan.id },
        { label: "Trace ID", value: selectedSpan.trace_id },
        { label: "Name", value: selectedSpan.name },
        { label: "Type", value: selectedSpan.span_type },
        ...(selectedSpan.provider
          ? [{ label: "Provider", value: selectedSpan.provider }]
          : []),
        { label: "Status", value: selectedSpan.status },
        ...(selectedSpan.raw_status
          ? [{ label: "Raw Status", value: selectedSpan.raw_status }]
          : []),
        {
          label: "Started",
          value: formatDateTime(selectedSpan.started_at),
        },
        { label: "Ended", value: formatDateTime(selectedSpan.ended_at) },
        {
          label: "Created",
          value: formatDateTime(selectedSpan.created_at),
        },
        {
          label: "Duration",
          value: formatLatency(selectedSpan.latency_ms),
        },
        {
          label: "Total Tokens",
          value: formatNumber(selectedSpan.total_tokens),
        },
        {
          label: "Total Cost",
          value: formatCurrency(selectedSpan.total_cost),
        },
      ]
    : [];
  const selectedSpanToolCalls = selectedSpan
    ? (toolCallsBySpanId.get(selectedSpan.id) ?? [])
    : [];
  const selectedObservedToolCalls = selectedSpan
    ? observedToolCalls.filter(
        (toolCall) => toolCall.span_id === selectedSpan.id,
      )
    : [];
  const showSelectedSpanToolCalls =
    selectedSpanToolCalls.length > 0 || selectedObservedToolCalls.length > 0;
  return (
    <>
      <div className="flex flex-col gap-4 xl:flex-row xl:items-start xl:justify-between">
        <div>
          <div className="mb-5 flex items-center gap-2 text-sm text-slate-400">
            <span>Traces</span>
            <ChevronRight className="h-4 w-4" />
            <span className="text-slate-200">Trace Details</span>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <h1 className="text-2xl font-semibold tracking-tight text-white">
              {trace.id}
            </h1>
            <StatusBadge
              status={
                trace.status as
                  | "success"
                  | "error"
                  | "timeout"
                  | "in-progress"
                  | "canceled"
              }
            />
          </div>

          <div className="mt-5 flex flex-wrap gap-x-8 gap-y-3 text-sm">
            <span className="text-slate-400">
              Agent{" "}
              <span className="ml-2 text-slate-100">{trace.agent_id}</span>
            </span>
            <span className="text-slate-400">
              Start Time{" "}
              <span className="ml-2 text-slate-100">
                {formatDateTime(trace.started_at)}
              </span>
            </span>
            <span className="text-slate-400">
              Duration{" "}
              <span className="ml-2 text-slate-100">
                {formatLatency(trace.latency_ms)}
              </span>
            </span>
            <span className="text-slate-400">
              Total Tokens{" "}
              <span className="ml-2 text-slate-100">
                {formatNumber(trace.total_tokens)}
              </span>
            </span>
            <span className="text-slate-400">
              Total Cost{" "}
              <span className="ml-2 text-slate-100">
                {formatCurrency(trace.total_cost)}
              </span>
            </span>
          </div>
        </div>
      </div>

      <div className="mt-4 grid gap-4 xl:grid-cols-[minmax(0,1fr)_360px]">
        <div className="min-w-0 space-y-4">
          <Card className="overflow-hidden">
            <Tabs
              activeLabel={activeTab}
              items={traceDetailsTabs}
              onChange={(label) => {
                setActiveTab(label as TraceDetailsTab);
              }}
            />

            <div className="p-5">
              {activeTab === "Timeline" && (
                <div>
                  <h2 className="mb-5 text-sm font-semibold text-white">
                    Execution Timeline
                  </h2>

                  {timelineItems.length > 0 ? (
                    <TimelinePreview items={timelineItems} />
                  ) : (
                    <EmptyState title="No spans found for this trace." />
                  )}
                </div>
              )}

              {activeTab === "Spans" && (
                <div>
                  <h2 className="mb-5 text-sm font-semibold text-white">
                    Spans ({trace.spans.length})
                  </h2>

                  <div className="overflow-x-auto rounded-lg border border-app-border">
                    <div className="min-w-[1120px]">
                      <div
                        className="grid items-center gap-4 bg-white/[0.03] px-4 py-3 text-xs font-medium uppercase text-slate-500"
                        style={{ gridTemplateColumns: spanTableColumns }}
                      >
                        <span>#</span>
                        <span>Name</span>
                        <span>Type</span>
                        <span>Status</span>
                        <span>Start Time</span>
                        <span>Duration</span>
                        <span>Tokens</span>
                        <span>Cost</span>
                      </div>

                      {trace.spans.map((span, index) => {
                        const isSelected = selectedSpan?.id === span.id;
                        const spanToolCalls =
                          toolCallsBySpanId.get(span.id) ?? [];

                        return (
                          <button
                            className={[
                              "grid w-full items-center gap-4 border-t border-app-border px-4 py-3 text-left text-sm transition",
                              isSelected
                                ? "bg-violet-500/10"
                                : "hover:bg-white/[0.03]",
                            ].join(" ")}
                            key={span.id}
                            onClick={() => setSelectedSpanId(span.id)}
                            style={{ gridTemplateColumns: spanTableColumns }}
                            type="button"
                          >
                            <span className="text-slate-500">{index + 1}</span>
                            <div className="min-w-0">
                              <span className="block truncate font-medium text-slate-100">
                                {getSpanDisplayName(span.name)}
                              </span>
                              {spanToolCalls.length > 0 && (
                                <span className="mt-1 block text-xs text-slate-500">
                                  {spanToolCalls.length} tool
                                  {spanToolCalls.length > 1 ? "s" : ""}
                                </span>
                              )}
                            </div>
                            <span className="whitespace-nowrap text-slate-300">
                              {span.span_type}
                            </span>
                            <span>
                              <StatusBadge
                                status={
                                  span.status as
                                    | "success"
                                    | "error"
                                    | "timeout"
                                    | "in-progress"
                                    | "canceled"
                                }
                              />
                            </span>
                            <span className="whitespace-nowrap text-slate-300">
                              {formatDateTime(span.started_at)}
                            </span>
                            <span className="whitespace-nowrap text-slate-300">
                              {formatLatency(span.latency_ms)}
                            </span>
                            <span className="whitespace-nowrap text-slate-300">
                              {formatNumber(span.total_tokens)}
                            </span>
                            <span className="whitespace-nowrap text-slate-300">
                              {formatCurrency(span.total_cost)}
                            </span>
                          </button>
                        );
                      })}

                      {trace.spans.length === 0 && (
                        <div className="border-t border-app-border p-4">
                          <EmptyState title="No spans found for this trace." />
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              )}

              {activeTab === "Input" && (
                <div className="space-y-5">
                  <TextBlock
                    emptyTitle="No trace input available."
                    title="Trace Input"
                    value={trace.input_text}
                  />
                  <TextBlock
                    emptyTitle="No selected span input available."
                    title="Selected Span Input"
                    value={selectedSpan?.input_text ?? null}
                  />
                </div>
              )}

              {activeTab === "Output" && (
                <div className="space-y-5">
                  <TextBlock
                    emptyTitle="No trace output available."
                    title="Trace Output"
                    value={trace.output_text}
                  />
                  <TextBlock
                    emptyTitle="No selected span output available."
                    title="Selected Span Output"
                    value={selectedSpan?.output_text ?? null}
                  />
                </div>
              )}

              {activeTab === "Evaluations" && (
                <div>
                  <h2 className="mb-5 text-sm font-semibold text-white">
                    Evaluations ({trace.evaluations.length})
                  </h2>

                  {trace.evaluations.length > 0 ? (
                    <div className="space-y-3">
                      {trace.evaluations.map((evaluation) => (
                        <div
                          className="rounded-lg border border-app-border bg-white/[0.03] p-4"
                          key={evaluation.id}
                        >
                          <div className="flex flex-wrap items-center justify-between gap-3">
                            <div>
                              <p className="text-sm font-medium text-slate-100">
                                {evaluation.evaluator_name}
                              </p>
                              <p className="mt-1 text-xs text-slate-500">
                                {formatDateTime(evaluation.created_at)}
                              </p>
                            </div>
                            <StatusBadge
                              label={evaluation.result}
                              status={
                                evaluation.result === "pass"
                                  ? "success"
                                  : "error"
                              }
                            />
                          </div>

                          <div className="mt-4 grid gap-3 text-sm sm:grid-cols-3">
                            <span className="text-slate-400">
                              Score{" "}
                              <span className="ml-2 text-slate-100">
                                {evaluation.score}/100
                              </span>
                            </span>
                            <span className="text-slate-400">
                              Hallucination{" "}
                              <span className="ml-2 text-slate-100">
                                {evaluation.hallucination_score ?? "N/A"}
                              </span>
                            </span>
                            <span className="text-slate-400">
                              Result{" "}
                              <span className="ml-2 text-slate-100">
                                {evaluation.result}
                              </span>
                            </span>
                          </div>

                          {evaluation.feedback && (
                            <p className="mt-3 text-sm text-slate-300">
                              {evaluation.feedback}
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  ) : (
                    <EmptyState title="No evaluations found for this trace." />
                  )}
                </div>
              )}

              {activeTab === "Attributes" && (
                <div className="space-y-6">
                  <div>
                    <h2 className="mb-4 text-sm font-semibold text-white">
                      Trace Attributes
                    </h2>
                    <AttributeList items={traceAttributeItems} />
                  </div>

                  <div>
                    <h2 className="mb-4 text-sm font-semibold text-white">
                      Selected Span Attributes
                    </h2>
                    {selectedSpanAttributeItems.length > 0 ? (
                      <AttributeList items={selectedSpanAttributeItems} />
                    ) : (
                      <EmptyState title="No span selected." />
                    )}
                  </div>
                </div>
              )}
            </div>
          </Card>

          {selectedSpan && showSelectedSpanToolCalls && (
            <Card>
              <div className="p-5">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h2 className="text-sm font-semibold text-white">
                      Tool Activity for {getSpanDisplayName(selectedSpan.name)}
                    </h2>
                    <p className="mt-1 text-sm text-slate-400">
                      Separate what the model asked for from what the app
                      actually ran.
                    </p>
                  </div>
                </div>

                <div className="mt-5 space-y-5">
                  {selectedSpanToolCalls.length > 0 && (
                    <div>
                      <h3 className="mb-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                        Provider Tool Usage
                      </h3>

                      <div className="space-y-3">
                        {selectedSpanToolCalls.map((toolCall) => (
                          <div
                            className="rounded-lg border border-app-border bg-white/[0.03] p-4"
                            key={toolCall.id}
                          >
                            <div className="flex flex-wrap items-center justify-between gap-3">
                              <div>
                                <p className="text-sm font-medium text-slate-100">
                                  {toolCall.tool_name}
                                </p>
                                <p className="mt-1 text-xs text-slate-500">
                                  The model requested this tool in the selected
                                  span.
                                </p>
                              </div>

                              <StatusBadge
                                status={
                                  toolCall.status as
                                    | "success"
                                    | "error"
                                    | "timeout"
                                    | "in-progress"
                                    | "canceled"
                                }
                              />
                            </div>

                            <div className="mt-4 grid gap-3 sm:grid-cols-2">
                              <div className="rounded-lg border border-app-border bg-app-bg p-3">
                                <p className="text-xs uppercase tracking-wide text-slate-500">
                                  Source
                                </p>
                                <p className="mt-2 text-sm text-slate-100">
                                  {toolCall.tool_call_source}
                                </p>
                              </div>

                              <div className="rounded-lg border border-app-border bg-app-bg p-3">
                                <p className="text-xs uppercase tracking-wide text-slate-500">
                                  Duration
                                </p>
                                <p className="mt-2 text-sm text-slate-100">
                                  {formatLatency(toolCall.latency_ms)}
                                </p>
                              </div>
                            </div>

                            {toolCall.input_payload && (
                              <div className="mt-4">
                                <p className="mb-2 text-xs uppercase tracking-wide text-slate-500">
                                  Arguments
                                </p>
                                <pre className="max-h-56 overflow-auto whitespace-pre-wrap rounded-lg border border-app-border bg-app-bg p-3 text-sm text-slate-300">
                                  {toolCall.input_payload}
                                </pre>
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {selectedObservedToolCalls.length > 0 && (
                    <div>
                      <h3 className="mb-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
                        Observed Tool Execution
                      </h3>

                      <div className="space-y-3">
                        {selectedObservedToolCalls.map((toolCall) => (
                          <div
                            className="rounded-lg border border-app-border bg-white/[0.03] p-4"
                            key={toolCall.id}
                          >
                            <div className="flex flex-wrap items-center justify-between gap-3">
                              <div>
                                <p className="text-sm font-medium text-slate-100">
                                  {toolCall.tool_name}
                                </p>
                                <p className="mt-1 text-xs text-slate-500">
                                  Your app actually executed this tool.
                                </p>
                              </div>

                              <StatusBadge
                                status={
                                  toolCall.status as
                                    | "success"
                                    | "error"
                                    | "timeout"
                                    | "in-progress"
                                    | "canceled"
                                }
                              />
                            </div>

                            <div className="mt-4 grid gap-3 sm:grid-cols-2">
                              <div className="rounded-lg border border-app-border bg-app-bg p-3">
                                <p className="text-xs uppercase tracking-wide text-slate-500">
                                  Source
                                </p>
                                <p className="mt-2 text-sm text-slate-100">
                                  {toolCall.tool_call_source}
                                </p>
                              </div>

                              <div className="rounded-lg border border-app-border bg-app-bg p-3">
                                <p className="text-xs uppercase tracking-wide text-slate-500">
                                  Duration
                                </p>
                                <p className="mt-2 text-sm text-slate-100">
                                  {formatLatency(toolCall.latency_ms)}
                                </p>
                              </div>
                            </div>

                            {toolCall.input_payload && (
                              <div className="mt-4">
                                <p className="mb-2 text-xs uppercase tracking-wide text-slate-500">
                                  Input
                                </p>
                                <pre className="max-h-56 overflow-auto whitespace-pre-wrap rounded-lg border border-app-border bg-app-bg p-3 text-sm text-slate-300">
                                  {toolCall.input_payload}
                                </pre>
                              </div>
                            )}

                            {toolCall.output_payload && (
                              <div className="mt-4">
                                <p className="mb-2 text-xs uppercase tracking-wide text-slate-500">
                                  Output
                                </p>
                                <pre className="max-h-56 overflow-auto whitespace-pre-wrap rounded-lg border border-app-border bg-app-bg p-3 text-sm text-slate-300">
                                  {toolCall.output_payload}
                                </pre>
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </Card>
          )}
        </div>

        <aside className="space-y-4">
          <Card aria-label="Selected span details" className="overflow-hidden">
            <div className="p-5">
              <div className="flex items-start justify-between gap-4">
                <div className="flex items-center gap-3">
                  <Sparkles className="h-5 w-5 shrink-0 text-slate-300" />
                  <h2 className="truncate text-sm font-semibold text-white">
                    {selectedSpan
                      ? getSpanDisplayName(selectedSpan.name)
                      : "No span selected"}
                  </h2>
                </div>

                <div className="flex shrink-0 items-center gap-2">
                  {selectedSpan && (
                    <StatusBadge
                      status={
                        selectedSpan.status as
                          | "success"
                          | "error"
                          | "timeout"
                          | "in-progress"
                          | "canceled"
                      }
                    />
                  )}
                  {selectedSpan && (
                    <IconButton
                      label="Close span details"
                      onClick={() => setSelectedSpanId(null)}
                    >
                      <X className="h-4 w-4" />
                    </IconButton>
                  )}
                </div>
              </div>
            </div>

            <Tabs
              activeLabel={activeSpanTab}
              items={spanDetailsTabs}
              onChange={(label) => {
                setActiveSpanTab(label as SpanDetailsTab);
              }}
            />

            <div className="p-5">
              {activeSpanTab === "Overview" && (
                <div>
                  <h2 className="mb-4 text-sm font-semibold text-white">
                    Summary
                  </h2>
                  {summaryItems.length > 0 ? (
                    <KeyValueList items={summaryItems} />
                  ) : (
                    <EmptyState title="No span summary available." />
                  )}
                </div>
              )}

              {activeSpanTab === "Input" && (
                <TextBlock
                  emptyTitle="No span input available."
                  title="Input"
                  value={selectedSpan?.input_text ?? null}
                />
              )}

              {activeSpanTab === "Output" && (
                <TextBlock
                  emptyTitle="No span output available."
                  title="Output"
                  value={selectedSpan?.output_text ?? null}
                />
              )}

              {activeSpanTab === "Attributes" &&
                (selectedSpanAttributeItems.length > 0 ? (
                  <AttributeList items={selectedSpanAttributeItems} />
                ) : (
                  <EmptyState title="No span selected." />
                ))}
            </div>
          </Card>
        </aside>
      </div>
    </>
  );
}
