import { describe, it, expect } from "vitest";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import App from "../App";

// Requires the PhishGuard backend running (see README). Exercises the real UI -> API -> DB path.
describe("PhishGuard UI flow", () => {
  it("analyzes a safe demo URL and shows an explainable result", async () => {
    render(<App />);
    await userEvent.click(screen.getByRole("button", { name: "Safe" }));
    const panel = await screen.findByTestId("result-panel");
    expect(within(panel).getByText("www.google.com")).toBeInTheDocument();
    expect(within(panel).getAllByText("SAFE").length).toBeGreaterThan(0);
    expect(within(panel).getByText(/No risk factors were triggered/)).toBeInTheDocument();
  });

  it("analyzes a dangerous demo URL and lists detection factors", async () => {
    render(<App />);
    await userEvent.click(screen.getByRole("button", { name: "Dangerous" }));
    const panel = await screen.findByTestId("result-panel");
    expect(within(panel).getAllByText("DANGEROUS").length).toBeGreaterThan(0);
    expect(within(panel).getByText("Ip Address Host")).toBeInTheDocument();
    expect(within(panel).getByText("Why is this flagged?")).toBeInTheDocument();
    expect(within(panel).getByText("Rule-based score")).toBeInTheDocument();
    expect(within(panel).getByText("Final combined score")).toBeInTheDocument();
  });

  it("shows a validation message for empty input", async () => {
    render(<App />);
    await userEvent.click(screen.getByRole("button", { name: "Analyze Threat" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Please enter a URL");
  });

  it("renders XSS payloads as inert text", async () => {
    render(<App />);
    await userEvent.type(screen.getByLabelText("URL to analyze"), "http://example.com/<img src=x onerror=alert(1)>");
    await userEvent.click(screen.getByRole("button", { name: "Analyze Threat" }));
    await screen.findByTestId("result-panel");
    expect(document.querySelector("img[onerror]")).toBeNull();
  });

  it("analyzes a phishing message from the Message tab", async () => {
    render(<App />);
    await userEvent.click(screen.getByRole("tab", { name: /message/i }));
    await userEvent.click(screen.getByRole("button", { name: "Phishing sample" }));
    const panel = await screen.findByTestId("result-panel");
    expect(within(panel).getAllByText("DANGEROUS").length).toBeGreaterThan(0);
    expect(within(panel).getByText("Urgency Language")).toBeInTheDocument();
    expect(within(panel).getByText("Unavailable")).toBeInTheDocument(); // no ML for messages
  });

  it("dashboard shows stats and scan history lists + filters scans", async () => {
    render(<App />);
    await waitFor(() => expect(screen.getByText("Total scans").nextSibling?.textContent).not.toBe("0"));
    await userEvent.click(screen.getAllByRole("link", { name: /Scan History/ })[0]);
    await screen.findByRole("heading", { name: "Scan History" });
    expect((await screen.findAllByText("www.google.com")).length).toBeGreaterThan(0);
    await userEvent.selectOptions(screen.getByLabelText("Filter by risk level"), "DANGEROUS");
    await waitFor(() => expect(screen.queryAllByText("www.google.com")).toHaveLength(0));
    await userEvent.click((await screen.findAllByText(/Risk: \d+/))[0]);
    expect(await screen.findByRole("dialog")).toBeInTheDocument();
  });
});
