import React from "react";
import { Cpu, Database, Activity, AlertCircle } from "lucide-react";
import type { WorkerStatus } from "../types";

interface WorkerCardProps {
  status: WorkerStatus;
}

const ProgressBar: React.FC<{
  value: number;
  label: string;
  colorClass: string;
  detail?: string;
}> = ({ value, label, colorClass, detail }) => (
  <div className="mb-3">
    <div className="flex justify-between text-xs mb-1">
      <span className="text-gray-400">{label}</span>
      <div className="flex gap-2">
        {detail && <span className="text-gray-500">{detail}</span>}
        <span className="font-mono text-gray-200">{value.toFixed(1)}%</span>
      </div>
    </div>
    <div className="w-full bg-gray-700 rounded-full h-2 overflow-hidden">
      <div
        className={`h-full rounded-full transition-all duration-500 ${colorClass}`}
        style={{ width: `${Math.min(Math.max(value, 0), 100)}%` }}
      />
    </div>
  </div>
);

export const WorkerCard: React.FC<WorkerCardProps> = ({ status }) => {
  const isOnline = status.status === "online";
  const metrics = status.metrics;

  return (
    <div className="bg-gray-800 rounded-xl border border-gray-700 shadow-lg overflow-hidden hover:border-gray-600 transition-colors">
      {/* Header */}
      <div className="p-4 border-b border-gray-700 flex justify-between items-center bg-gray-800/50">
        <div className="flex items-center gap-3">
          <div
            className={`w-3 h-3 rounded-full ${isOnline ? "bg-green-500 shadow-[0_0_8px_rgba(34,197,94,0.6)]" : "bg-red-500"}`}
          />
          <h3 className="font-bold text-lg text-white">{status.name}</h3>
        </div>
        {!isOnline && (
          <div className="flex items-center gap-1 text-red-400 text-xs font-medium px-2 py-1 bg-red-400/10 rounded">
            <AlertCircle className="w-3 h-3" />
            OFFLINE
          </div>
        )}
      </div>

      {/* Body */}
      <div className="p-5 space-y-6">
        {isOnline && metrics ? (
          <>
            {/* CPU Section */}
            <div>
              <div className="flex items-center gap-2 mb-3 text-gray-300">
                <Cpu className="w-4 h-4 text-blue-400" />
                <span className="text-sm font-semibold">CPU</span>
                {metrics.cpu_name && (
                  <span
                    className="text-xs text-gray-500 ml-auto truncate max-w-[250px]"
                    title={metrics.cpu_name}
                  >
                    {metrics.cpu_name}
                  </span>
                )}
              </div>
              <ProgressBar
                value={metrics.cpu_utilization}
                label="Utilization"
                colorClass="bg-blue-500"
              />
            </div>

            {/* RAM Section */}
            <div>
              <div className="flex items-center gap-2 mb-3 text-gray-300">
                <Database className="w-4 h-4 text-purple-400" />
                <span className="text-sm font-semibold">RAM</span>
                <span className="text-xs text-gray-500 ml-auto">
                  {(metrics.memory.used / 1024 / 1024 / 1024).toFixed(1)} /{" "}
                  {(metrics.memory.total / 1024 / 1024 / 1024).toFixed(1)} GB
                </span>
              </div>
              <ProgressBar
                value={metrics.memory.percent}
                label="Usage"
                colorClass="bg-purple-500"
              />
            </div>

            {/* GPU Section */}
            {metrics.gpu.map((gpu) => (
              <div key={gpu.index} className="pt-4 border-t border-gray-700/50">
                <div className="flex items-center gap-2 mb-3 text-gray-300">
                  <Activity className="w-4 h-4 text-green-400" />
                  <span className="text-sm font-semibold">GPU {gpu.index}</span>
                  <span
                    className="text-xs text-gray-500 ml-auto truncate max-w-[250px]"
                    title={gpu.name}
                  >
                    {gpu.name}
                  </span>
                </div>
                <ProgressBar
                  value={gpu.utilization}
                  label="Core"
                  colorClass="bg-green-500"
                />
                <ProgressBar
                  value={gpu.memory.percent}
                  label="VRAM"
                  colorClass="bg-green-400/70"
                  detail={`${(gpu.memory.used / 1024 / 1024 / 1024).toFixed(1)} / ${(gpu.memory.total / 1024 / 1024 / 1024).toFixed(1)} GB`}
                />
              </div>
            ))}
          </>
        ) : (
          <div className="py-8 text-center text-gray-500 text-sm">
            Waiting for data...
          </div>
        )}
      </div>
    </div>
  );
};
