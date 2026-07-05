import { Navigate, createBrowserRouter } from "react-router-dom";

import { MainLayout } from "../layouts/MainLayout";
import { DashboardPage } from "../pages/DashboardPage";
import { AgentsPage } from "../pages/AgentsPage";
import { EvaluationsPage } from "../pages/EvaluationsPage";
import { ToolsPage } from "../pages/ToolsPage";
import { SettingsPage } from "../pages/SettingsPage";
import { IntegrationsPage } from "../pages/IntegrationsPage";
import { TraceDetailsPage } from "../pages/TraceDetailsPage";
import { TracesPage } from "../pages/TracesPage";

// Route registration lives here so page components stay focused on UI and
// data flow instead of owning browser navigation setup.

export const router = createBrowserRouter([
  {
    path: "/",
    element: <MainLayout />,
    children: [
      { index: true, element: <Navigate to="/dashboard" replace /> },
      { path: "dashboard", element: <DashboardPage /> },
      { path: "agents", element: <AgentsPage /> },
      { path: "tools", element: <ToolsPage /> },
      { path: "integrations", element: <IntegrationsPage /> },
      { path: "traces", element: <TracesPage /> },
      { path: "traces/:traceId", element: <TraceDetailsPage /> },
      { path: "evaluations", element: <EvaluationsPage /> },
      { path: "settings", element: <SettingsPage /> },
    ],
  },
]);
