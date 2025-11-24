import { render, screen, fireEvent } from "@testing-library/react";
import "@testing-library/jest-dom";
import { Sidebar } from "./Sidebar";
import type { WorkerConfig } from "../types";
import { describe, it, expect, vi } from "vitest";

describe("Sidebar", () => {
  const mockWorkers: WorkerConfig[] = [
    { name: "worker-1", url: "http://192.168.1.1:8080" },
    { name: "worker-2", url: "http://192.168.1.2:8080" },
  ];

  it("renders the title", () => {
    render(
      <Sidebar
        workers={mockWorkers}
        selectedWorkers={[]}
        onToggleWorker={() => {}}
        onToggleAll={() => {}}
      />,
    );
    expect(screen.getByText("ServersMonitor")).toBeInTheDocument();
  });

  it("renders the list of workers", () => {
    render(
      <Sidebar
        workers={mockWorkers}
        selectedWorkers={[]}
        onToggleWorker={() => {}}
        onToggleAll={() => {}}
      />,
    );
    expect(screen.getByText("worker-1")).toBeInTheDocument();
    expect(screen.getByText("worker-2")).toBeInTheDocument();
  });

  it("displays correct selection state", () => {
    render(
      <Sidebar
        workers={mockWorkers}
        selectedWorkers={["worker-1"]}
        onToggleWorker={() => {}}
        onToggleAll={() => {}}
      />,
    );

    // worker-1 should be selected (CheckSquare icon implies selection, but we can check class or aria if available,
    // or just check if the icon is present. The component renders CheckSquare for selected and Square for unselected)
    // Since the component doesn't have aria-labels or specific roles for the icons, we can check for the text container's parent button class
    // or we can just assume if it renders without error it's fine, but let's try to be more specific if possible.
    // The component applies different classes based on selection.

    const worker1Button = screen.getByText("worker-1").closest("button");
    const worker2Button = screen.getByText("worker-2").closest("button");

    expect(worker1Button).toHaveClass("text-blue-400");
    expect(worker2Button).toHaveClass("text-gray-400");
  });

  it("calls onToggleWorker when a worker is clicked", () => {
    const handleToggleWorker = vi.fn();
    render(
      <Sidebar
        workers={mockWorkers}
        selectedWorkers={[]}
        onToggleWorker={handleToggleWorker}
        onToggleAll={() => {}}
      />,
    );

    fireEvent.click(screen.getByText("worker-1"));
    expect(handleToggleWorker).toHaveBeenCalledWith("worker-1");

    fireEvent.click(screen.getByText("worker-2"));
    expect(handleToggleWorker).toHaveBeenCalledWith("worker-2");
  });

  it("calls onToggleAll when Select All is clicked", () => {
    const handleToggleAll = vi.fn();
    render(
      <Sidebar
        workers={mockWorkers}
        selectedWorkers={[]}
        onToggleWorker={() => {}}
        onToggleAll={handleToggleAll}
      />,
    );

    fireEvent.click(screen.getByText("Select All"));
    expect(handleToggleAll).toHaveBeenCalled();
  });
});
