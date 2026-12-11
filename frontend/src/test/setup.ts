import "@testing-library/jest-dom/vitest";

// Charts need ResizeObserver, which jsdom lacks.
globalThis.ResizeObserver = class { observe() {} unobserve() {} disconnect() {} };

// Integration tests talk to a real running backend (default http://localhost:8000).
const API: string = import.meta.env.VITE_PHISHGUARD_API ?? "http://localhost:8000";
const realFetch = globalThis.fetch;
globalThis.fetch = ((input: RequestInfo | URL, init?: RequestInit) =>
  realFetch(typeof input === "string" && input.startsWith("/") ? API + input : input, init)) as typeof fetch;

import { afterEach, beforeEach } from "vitest";
import { cleanup } from "@testing-library/react";

beforeEach(() => window.history.pushState({}, "", "/"));
afterEach(() => cleanup());
