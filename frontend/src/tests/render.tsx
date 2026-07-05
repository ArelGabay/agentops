/* eslint-disable react-refresh/only-export-components */
import type { ReactElement, ReactNode } from "react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";

// Test rendering helpers recreate the router and React Query environment
// that normal pages expect at runtime.

function createTestQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
      mutations: {
        retry: false,
      },
    },
  });
}

function TestProviders({ children }: { children: ReactNode }) {
  // Each test gets its own QueryClient so cache state does not leak between
  // test cases.
  const queryClient = createTestQueryClient();

  return (
    <MemoryRouter>
      <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
    </MemoryRouter>
  );
}

export function renderWithProviders(ui: ReactElement) {
  return render(ui, {
    wrapper: TestProviders,
  });
}

type RouteRenderOptions = {
  path: string;
  route: string;
};

export function renderWithRoute(
  ui: ReactElement,
  { path, route }: RouteRenderOptions,
) {
  // Route-aware rendering is useful for pages that read URL params like
  // trace ids from React Router.
  const queryClient = createTestQueryClient();

  return render(
    <MemoryRouter initialEntries={[route]}>
      <QueryClientProvider client={queryClient}>
        <Routes>
          <Route element={ui} path={path} />
        </Routes>
      </QueryClientProvider>
    </MemoryRouter>,
  );
}
