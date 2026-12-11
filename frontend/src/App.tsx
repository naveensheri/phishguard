import { BrowserRouter, Route, Routes } from "react-router-dom";
import Header from "./components/Header";
import Dashboard from "./pages/Dashboard";
import ScannerPage from "./pages/ScannerPage";
import AnalyzerPage from "./pages/AnalyzerPage";
import HistoryPage from "./pages/HistoryPage";
import ThreatIntelPage from "./pages/ThreatIntelPage";
import AboutPage from "./pages/AboutPage";

export default function App() {
  return (
    <BrowserRouter>
      <Header />
      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/scanner" element={<ScannerPage />} />
          <Route path="/analyzer" element={<AnalyzerPage />} />
          <Route path="/history" element={<HistoryPage />} />
          <Route path="/threat-intelligence" element={<ThreatIntelPage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="*" element={<p className="py-20 text-center text-[var(--color-text-secondary)]">Page not found.</p>} />
        </Routes>
      </main>
      <footer className="border-t border-[var(--color-border)] py-6 text-center text-xs text-[var(--color-text-muted)]">
        PhishGuard · Risk indicators only — not a guarantee of safety.
      </footer>
    </BrowserRouter>
  );
}
