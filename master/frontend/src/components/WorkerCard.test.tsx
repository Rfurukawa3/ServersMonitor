import { render, screen } from "@testing-library/react";
import "@testing-library/jest-dom";
import { WorkerCard } from "./WorkerCard";
import type { WorkerStatus } from "../types";
import { describe, it, expect } from "vitest";

describe("WorkerCard", () => {
  it("renders worker name and status", () => {
    const status: WorkerStatus = {
      name: "test-worker",
      status: "online",
      metrics: {
        timestamp: new Date().toISOString(),
        cpu_name: "Intel Core i9",
        cpu_utilization: 50,
        memory: { total: 100, used: 50, percent: 50 },
        gpu: [],
      },
    };

    render(<WorkerCard status={status} />);
    expect(screen.getByText("test-worker")).toBeInTheDocument();
    expect(screen.getByText("CPU")).toBeInTheDocument();
  });

  it("renders offline status", () => {
    const status: WorkerStatus = {
      name: "offline-worker",
      status: "offline",
    };

    render(<WorkerCard status={status} />);
    expect(screen.getByText("offline-worker")).toBeInTheDocument();
    expect(screen.getByText("OFFLINE")).toBeInTheDocument();
  });
});
