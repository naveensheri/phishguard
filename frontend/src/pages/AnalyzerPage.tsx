import AnalyzeCard from "../components/AnalyzeCard";

export default function AnalyzerPage() {
  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <div><h1 className="text-2xl font-bold">Message Analyzer</h1>
        <p className="text-sm text-[var(--color-text-secondary)]">
          Detects social-engineering indicators in emails and messages. Message content is not stored by default.
        </p></div>
      <AnalyzeCard initialTab="message" showTabs={false} />
    </div>
  );
}
