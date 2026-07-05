import {
  AgentSummary,
  DashboardSummary,
  EvaluationRead,
  SettingsSummary,
  TraceDetail,
  TraceListItem,
  SettingsPreferences,
  SettingsPreferencesUpdate,
} from "../types";

import { apiGet, apiPut } from "./apiClient";

// These functions map product concepts like traces and settings to concrete
// backend endpoints used by hooks and pages.

export function getTraces(limit = 25) {
  return apiGet<TraceListItem[]>(`/traces?limit=${limit}`);
}

export function getTraceDetail(traceId: string) {
  return apiGet<TraceDetail>(`/traces/${traceId}`);
}

export function getEvaluations(limit = 25) {
  return apiGet<EvaluationRead[]>(`/evaluations?limit=${limit}`);
}

export function getDashboardSummary(range: "7d" | "30d" | "90d" = "7d") {
  return apiGet<DashboardSummary>(`/dashboard/summary?range=${range}`);
}

export function getAgentsSummary() {
  return apiGet<AgentSummary[]>("/agents/summary");
}

export function getSettingsSummary() {
  return apiGet<SettingsSummary>("/settings/summary");
}

export function updateSettingsPreferences(
  preferences: SettingsPreferencesUpdate,
) {
  return apiPut<SettingsPreferences>("/settings/preferences", preferences);
}
