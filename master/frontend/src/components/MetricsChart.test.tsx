import { render, screen } from "@testing-library/react";
import "@testing-library/jest-dom";
import { MetricsChart } from "./MetricsChart";
import { describe, it, expect, vi } from "vitest";

// Mock Recharts components
vi.mock("recharts", () => {
  const ResponsiveContainer = ({ children }: { children: React.ReactNode }) => (
    <div data-testid="responsive-container">{children}</div>
  );
  const LineChart = ({
    children,
    data,
  }: {
    children: React.ReactNode;
    data: unknown[];
  }) => (
    <div data-testid="line-chart" data-chart-data={JSON.stringify(data)}>
      {children}
    </div>
  );
  const Line = (props: unknown) => (
    <div data-testid="line" data-line-props={JSON.stringify(props)} />
  );
  const XAxis = (props: unknown) => (
    <div data-testid="x-axis" data-axis-props={JSON.stringify(props)} />
  );
  const YAxis = (props: unknown) => (
    <div data-testid="y-axis" data-axis-props={JSON.stringify(props)} />
  );
  const CartesianGrid = () => <div data-testid="cartesian-grid" />;
  const Tooltip = () => <div data-testid="tooltip" />;
  const Legend = () => <div data-testid="legend" />;

  return {
    ResponsiveContainer,
    LineChart,
    Line,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
  };
});

describe("MetricsChart", () => {
  const mockData = [
    { timestamp: "2023-01-01T10:00:00Z", value1: 10, value2: 20 },
    { timestamp: "2023-01-01T10:01:00Z", value1: 15, value2: 25 },
  ];

  const mockSeries = [
    { key: "value1", name: "Value 1", color: "#ff0000" },
    { key: "value2", name: "Value 2", color: "#00ff00" },
  ];

  it("renders the title", () => {
    render(
      <MetricsChart title="Test Chart" data={mockData} series={mockSeries} />,
    );
    expect(screen.getByText("Test Chart")).toBeInTheDocument();
  });

  it("renders the LineChart with correct data", () => {
    render(
      <MetricsChart title="Test Chart" data={mockData} series={mockSeries} />,
    );
    const lineChart = screen.getByTestId("line-chart");
    expect(lineChart).toBeInTheDocument();
    expect(JSON.parse(lineChart.getAttribute("data-chart-data")!)).toEqual(
      mockData,
    );
  });

  it("renders the correct number of Line components", () => {
    render(
      <MetricsChart title="Test Chart" data={mockData} series={mockSeries} />,
    );
    const lines = screen.getAllByTestId("line");
    expect(lines).toHaveLength(2);

    const line1Props = JSON.parse(lines[0].getAttribute("data-line-props")!);
    expect(line1Props.dataKey).toBe("value1");
    expect(line1Props.name).toBe("Value 1");
    expect(line1Props.stroke).toBe("#ff0000");

    const line2Props = JSON.parse(lines[1].getAttribute("data-line-props")!);
    expect(line2Props.dataKey).toBe("value2");
    expect(line2Props.name).toBe("Value 2");
    expect(line2Props.stroke).toBe("#00ff00");
  });

  it("renders XAxis and YAxis", () => {
    render(
      <MetricsChart title="Test Chart" data={mockData} series={mockSeries} />,
    );
    expect(screen.getByTestId("x-axis")).toBeInTheDocument();
    expect(screen.getByTestId("y-axis")).toBeInTheDocument();
  });

  it("passes custom yAxisLabel to YAxis", () => {
    render(
      <MetricsChart
        title="Test Chart"
        data={mockData}
        series={mockSeries}
        yAxisLabel="Custom Label"
      />,
    );
    const yAxis = screen.getByTestId("y-axis");
    const props = JSON.parse(yAxis.getAttribute("data-axis-props")!);
    expect(props.label.value).toBe("Custom Label");
  });
});
