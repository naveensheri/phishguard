import AnalyzeCard from "../components/AnalyzeCard";

export default function ScannerPage() {
  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div><h1 className="text-2xl font-bold">URL Scanner</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Structural analysis of a link. The URL is never visited — features are derived from the text alone.
        </p></div>
      <AnalyzeCard initialTab="url" showTabs={false} />
    </div>
  );
}
