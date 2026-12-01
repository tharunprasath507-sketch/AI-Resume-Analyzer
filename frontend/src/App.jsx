import { lazy, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import AppLayout from "./components/AppLayout.jsx";

const AnalysisPage = lazy(() => import("./pages/AnalysisPage.jsx"));
const AuthPage = lazy(() => import("./pages/AuthPage.jsx"));
const DashboardPage = lazy(() => import("./pages/DashboardPage.jsx"));
const HomePage = lazy(() => import("./pages/HomePage.jsx"));
const RecommendationsPage = lazy(() => import("./pages/RecommendationsPage.jsx"));
const UploadPage = lazy(() => import("./pages/UploadPage.jsx"));

export default function App() {
  return (
    <Suspense fallback={<div className="route-loading" role="status">Loading your workspace...</div>}>
      <Routes>
        <Route element={<AppLayout />}>
          <Route index element={<HomePage />} />
          <Route path="login" element={<AuthPage />} />
          <Route path="register" element={<AuthPage />} />
          <Route path="upload" element={<UploadPage />} />
          <Route path="dashboard" element={<DashboardPage />} />
          <Route path="analysis" element={<AnalysisPage />} />
          <Route path="analysis/:analysisId" element={<AnalysisPage />} />
          <Route path="recommendations" element={<RecommendationsPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </Suspense>
  );
}