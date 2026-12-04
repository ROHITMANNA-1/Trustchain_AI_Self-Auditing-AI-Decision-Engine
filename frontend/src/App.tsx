import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthProvider, useAuth } from "./hooks/useAuth";
import { AppLayout } from "./layouts/AppLayout";
import { LandingPage } from "./pages/LandingPage";
import { AuthPage } from "./pages/AuthPage";
import { DashboardPage } from "./pages/DashboardPage";
import { NewDecisionPage } from "./pages/NewDecisionPage";
import { DecisionDetailPage } from "./pages/DecisionDetailPage";
import { AuditExplorerPage } from "./pages/AuditExplorerPage";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { DatasetsPage } from "./pages/DatasetsPage";

const queryClient = new QueryClient();

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) return <div className="p-8 text-sm text-slate-400">Loading session...</div>;
  if (!user) return <Navigate to="/auth" replace />;
  return <>{children}</>;
}

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/auth" element={<AuthPage />} />
            <Route
              element={
                <ProtectedRoute>
                  <AppLayout />
                </ProtectedRoute>
              }
            >
              <Route path="/dashboard" element={<DashboardPage />} />
              <Route path="/decisions/new" element={<NewDecisionPage />} />
              <Route path="/decisions/:id" element={<DecisionDetailPage />} />
              <Route path="/audit" element={<AuditExplorerPage />} />
              <Route path="/analytics" element={<AnalyticsPage />} />
              <Route path="/datasets" element={<DatasetsPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  );
}

export default App;
