import { beforeEach, describe, expect, it, vi } from "vitest";
import { fireEvent, screen } from "@testing-library/react";

import { AgentsPage } from "./AgentsPage";
import { renderWithProviders } from "../tests/render";

// These tests protect the main Agents page data states: loading, error,
// empty, search filtering, and successful rendering.

const mockUseAgentsSummary = vi.fn();

vi.mock("../hooks", () => ({
  useAgentsSummary: () => mockUseAgentsSummary(),
}));

describe("AgentsPage", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("shows a loading state while agents are loading", () => {
    mockUseAgentsSummary.mockReturnValue({
      data: undefined,
      isLoading: true,
      isError: false,
    });

    renderWithProviders(<AgentsPage />);

    expect(screen.getByText("Loading agents...")).toBeInTheDocument();
  });

  it("shows an error state when agents fail to load", () => {
    mockUseAgentsSummary.mockReturnValue({
      data: undefined,
      isLoading: false,
      isError: true,
    });

    renderWithProviders(<AgentsPage />);

    expect(
      screen.getByText(
        "Agents data is unavailable. Check that the backend is running.",
      ),
    ).toBeInTheDocument();
  });

  it("shows an empty state when no agents exist", () => {
    mockUseAgentsSummary.mockReturnValue({
      data: [],
      isLoading: false,
      isError: false,
    });

    renderWithProviders(<AgentsPage />);

    expect(screen.getByText("No agents found yet.")).toBeInTheDocument();
    expect(
      screen.getByText(
        "Seed demo data or ingest traces to populate this directory.",
      ),
    ).toBeInTheDocument();
  });

  it("renders agent metrics and rows when data exists", () => {
    mockUseAgentsSummary.mockReturnValue({
      data: [
        {
          agent_id: "agent-support",
          name: "Customer Support Agent",
          environment: "production",
          trace_count: 12,
          success_rate: 91.7,
          average_latency_ms: 1250,
          last_trace_started_at: "2026-07-02T10:00:00Z",
          last_trace_status: "success",
          total_tokens: 4820,
          total_cost: "0.14",
        },
        {
          agent_id: "agent-research",
          name: "Research Assistant",
          environment: "staging",
          trace_count: 0,
          success_rate: 0,
          average_latency_ms: null,
          last_trace_started_at: null,
          last_trace_status: null,
          total_tokens: 0,
          total_cost: "0.00",
        },
      ],
      isLoading: false,
      isError: false,
    });

    renderWithProviders(<AgentsPage />);

    expect(screen.getByText("Tracked agents")).toBeInTheDocument();
    expect(screen.getByText("Customer Support Agent")).toBeInTheDocument();
    expect(screen.getByText("agent-support")).toBeInTheDocument();
    expect(screen.getByText("Research Assistant")).toBeInTheDocument();
    expect(screen.getAllByText("production")).not.toHaveLength(0);
    expect(screen.getByText("91.7%")).toBeInTheDocument();
    expect(screen.getAllByText("N/A")).not.toHaveLength(0);
  });

  it("filters agents by search query", () => {
    mockUseAgentsSummary.mockReturnValue({
      data: [
        {
          agent_id: "agent-support",
          name: "Customer Support Agent",
          environment: "production",
          trace_count: 12,
          success_rate: 91.7,
          average_latency_ms: 1250,
          last_trace_started_at: "2026-07-02T10:00:00Z",
          last_trace_status: "success",
          total_tokens: 4820,
          total_cost: "0.14",
        },
        {
          agent_id: "agent-research",
          name: "Research Assistant",
          environment: "staging",
          trace_count: 3,
          success_rate: 66.7,
          average_latency_ms: 2140,
          last_trace_started_at: "2026-07-01T15:00:00Z",
          last_trace_status: "error",
          total_tokens: 3120,
          total_cost: "0.09",
        },
      ],
      isLoading: false,
      isError: false,
    });

    renderWithProviders(<AgentsPage />);

    fireEvent.change(
      screen.getByPlaceholderText(
        "Search by agent name, ID, or environment...",
      ),
      {
        target: { value: "research" },
      },
    );

    expect(screen.getByText("Research Assistant")).toBeInTheDocument();
    expect(
      screen.queryByText("Customer Support Agent"),
    ).not.toBeInTheDocument();
  });
});
