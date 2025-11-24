import { useEffect, useState, useMemo } from "react";
import { Sidebar } from "./components/Sidebar";
import { WorkerCard } from "./components/WorkerCard";
import { MetricsChart } from "./components/MetricsChart";
import {
  getMasterConfig,
  getWorkerStatus,
  getWorkerHistory,
} from "./api/client";
import type { MasterConfig, WorkerStatus, Metrics } from "./types";
import { Clock } from "lucide-react";

const COLORS = [
  "#3B82F6", // Blue
  "#10B981", // Green
  "#8B5CF6", // Purple
  "#F59E0B", // Amber
  "#EF4444", // Red
  "#EC4899", // Pink
  "#6366F1", // Indigo
  "#14B8A6", // Teal
];

const TIME_RANGES = [
  { label: "1h", value: 60 * 60 * 1000 },
  { label: "6h", value: 6 * 60 * 60 * 1000 },
  { label: "12h", value: 12 * 60 * 60 * 1000 },
  { label: "24h", value: 24 * 60 * 60 * 1000 },
  { label: "7d", value: 7 * 24 * 60 * 60 * 1000 },
  { label: "30d", value: 30 * 24 * 60 * 60 * 1000 },
  { label: "All", value: 0 },
];

function App() {
  const [config, setConfig] = useState<MasterConfig | null>(null);
  const [statuses, setStatuses] = useState<WorkerStatus[]>([]);
  const [histories, setHistories] = useState<Record<string, Metrics[]>>({});
  const [selectedWorkers, setSelectedWorkers] = useState<string[]>([]);
  const [timeRange, setTimeRange] = useState<number>(TIME_RANGES[0].value);

  const [now, setNow] = useState(0);

  // Initial load
  useEffect(() => {
    const loadConfig = async () => {
      try {
        const conf = await getMasterConfig();
        setConfig(conf);
        setSelectedWorkers(conf.workers.map((w) => w.name));
      } catch (error) {
        console.error("Failed to load config:", error);
      }
    };
    loadConfig();
  }, []);

  // Polling
  useEffect(() => {
    if (!config) return;

    const fetchData = async () => {
      try {
        // Update 'now' to current time
        setNow(Date.now());

        // Fetch Status
        const newStatuses = await getWorkerStatus();
        setStatuses(newStatuses);

        // Fetch History for selected workers
        const historyPromises = config.workers.map(async (worker) => {
          try {
            const history = await getWorkerHistory(worker.name);
            return { name: worker.name, history };
          } catch (e) {
            console.error(`Failed to fetch history for ${worker.name}`, e);
            return { name: worker.name, history: [] };
          }
        });

        const historyResults = await Promise.all(historyPromises);
        const newHistories: Record<string, Metrics[]> = {};
        historyResults.forEach(({ name, history }) => {
          newHistories[name] = history;
        });
        setHistories(newHistories);
      } catch (error) {
        console.error("Polling error:", error);
      }
    };

    fetchData(); // Initial fetch
    const intervalId = setInterval(fetchData, config.interval * 1000 || 5000);

    return () => clearInterval(intervalId);
  }, [config]);

  const toggleWorker = (name: string) => {
    setSelectedWorkers((prev) =>
      prev.includes(name) ? prev.filter((w) => w !== name) : [...prev, name],
    );
  };

  const toggleAllWorkers = () => {
    if (!config) return;
    if (selectedWorkers.length === config.workers.length) {
      setSelectedWorkers([]);
    } else {
      setSelectedWorkers(config.workers.map((w) => w.name));
    }
  };

  // Prepare chart data
  const chartData = useMemo(() => {
    // 1. Collect all timestamps from selected workers
    const allTimestamps = new Set<string>();
    const cutoff = timeRange > 0 ? now - timeRange : 0;

    selectedWorkers.forEach((workerName) => {
      const history = histories[workerName] || [];
      history.forEach((m) => {
        const ts = new Date(m.timestamp).getTime();
        if (ts >= cutoff) {
          allTimestamps.add(m.timestamp);
        }
      });
    });

    // 2. Sort timestamps
    const sortedTimestamps = Array.from(allTimestamps).sort(
      (a, b) => new Date(a).getTime() - new Date(b).getTime(),
    );

    // 3. Create data points
    return sortedTimestamps.map((timestamp) => {
      const point: Record<string, number | string> = { timestamp };
      selectedWorkers.forEach((workerName) => {
        const history = histories[workerName] || [];
        // Find metric with matching timestamp (or closest?)
        // For simplicity, exact match. Master should align them if polled together.
        const metric = history.find((m) => m.timestamp === timestamp);
        if (metric) {
          point[`${workerName}_cpu`] = metric.cpu_utilization;
          point[`${workerName}_ram`] = metric.memory.percent;
          // For GPU, we might have multiple GPUs. Let's average them or show max?
          // Design says "GPU Usage (%)". If multiple GPUs, maybe average?
          // Or maybe we only support 1 GPU for the graph for now, or average them.
          // Let's average for now.
          if (metric.gpu.length > 0) {
            const avgGpuUtil =
              metric.gpu.reduce((acc, g) => acc + g.utilization, 0) /
              metric.gpu.length;
            const avgVramUtil =
              metric.gpu.reduce((acc, g) => acc + g.memory.percent, 0) /
              metric.gpu.length;
            point[`${workerName}_gpu`] = avgGpuUtil;
            point[`${workerName}_vram`] = avgVramUtil;
          }
        }
      });
      return point;
    });
  }, [histories, selectedWorkers, timeRange, now]);

  const series = useMemo(() => {
    return selectedWorkers.map((name, index) => ({
      name,
      color: COLORS[index % COLORS.length],
    }));
  }, [selectedWorkers]);

  if (!config) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-900 text-white">
        Loading...
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-gray-900 text-gray-100 font-sans overflow-hidden">
      <Sidebar
        workers={config.workers}
        selectedWorkers={selectedWorkers}
        onToggleWorker={toggleWorker}
        onToggleAll={toggleAllWorkers}
      />

      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Top Bar */}
        <header className="h-16 bg-gray-900 border-b border-gray-800 flex items-center justify-between px-8 shadow-sm z-10">
          <h2 className="text-xl font-semibold text-white">Dashboard</h2>

          <div className="flex items-center bg-gray-800 rounded-lg p-1 border border-gray-700">
            <Clock className="w-4 h-4 text-gray-400 ml-2 mr-2" />
            {TIME_RANGES.map((range) => (
              <button
                key={range.label}
                onClick={() => setTimeRange(range.value)}
                className={`px-3 py-1 text-sm rounded-md transition-colors ${
                  timeRange === range.value
                    ? "bg-blue-600 text-white shadow-sm"
                    : "text-gray-400 hover:text-white hover:bg-gray-700"
                }`}
              >
                {range.label}
              </button>
            ))}
          </div>
        </header>

        {/* Main Content */}
        <main className="flex-1 overflow-y-auto p-8 scrollbar-thin scrollbar-thumb-gray-700 scrollbar-track-transparent">
          <div className="w-full space-y-8">
            {/* Status Cards */}
            <section>
              <h3 className="text-lg font-medium text-gray-400 mb-4 uppercase tracking-wider">
                Real-time Status
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                {config.workers
                  .filter((w) => selectedWorkers.includes(w.name))
                  .map((worker) => {
                    const status = statuses.find(
                      (s) => s.name === worker.name,
                    ) || {
                      name: worker.name,
                      status: "offline",
                    };
                    return <WorkerCard key={worker.name} status={status} />;
                  })}
              </div>
            </section>

            {/* Charts */}
            <section>
              <h3 className="text-lg font-medium text-gray-400 mb-4 uppercase tracking-wider">
                Historical Metrics
              </h3>
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <MetricsChart
                  title="CPU Utilization"
                  data={chartData}
                  series={series.map((s) => ({ ...s, key: `${s.name}_cpu` }))}
                />
                <MetricsChart
                  title="RAM Usage"
                  data={chartData}
                  series={series.map((s) => ({ ...s, key: `${s.name}_ram` }))}
                />
                <MetricsChart
                  title="GPU Utilization (Avg)"
                  data={chartData}
                  series={series.map((s) => ({ ...s, key: `${s.name}_gpu` }))}
                />
                <MetricsChart
                  title="VRAM Usage (Avg)"
                  data={chartData}
                  series={series.map((s) => ({ ...s, key: `${s.name}_vram` }))}
                />
              </div>
            </section>
          </div>
        </main>
      </div>
    </div>
  );
}

export default App;
