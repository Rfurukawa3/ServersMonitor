import React from "react";
import { Server, CheckSquare, Square } from "lucide-react";
import type { WorkerConfig } from "../types";

interface SidebarProps {
  workers: WorkerConfig[];
  selectedWorkers: string[];
  onToggleWorker: (workerName: string) => void;
  onToggleAll: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({
  workers,
  selectedWorkers,
  onToggleWorker,
  onToggleAll,
}) => {
  const allSelected =
    workers.length > 0 && selectedWorkers.length === workers.length;

  return (
    <div className="w-64 bg-gray-900 text-white h-screen flex flex-col shadow-lg">
      <div className="p-4 border-b border-gray-800 flex items-center gap-2">
        <Server className="w-6 h-6 text-blue-400" />
        <h1 className="text-xl font-bold tracking-wider">ServersMonitor</h1>
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        <h2 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-4">
          Monitored Servers
        </h2>

        <button
          onClick={onToggleAll}
          className={`w-full flex items-center gap-3 p-3 rounded-lg transition-all duration-200 mb-2 ${
            allSelected
              ? "bg-blue-600/20 text-blue-400 hover:bg-blue-600/30"
              : "text-gray-400 hover:bg-gray-800 hover:text-gray-200"
          }`}
        >
          {allSelected ? (
            <CheckSquare className="w-5 h-5" />
          ) : (
            <Square className="w-5 h-5" />
          )}
          <span className="font-medium">Select All</span>
        </button>

        <div className="space-y-2">
          {workers.map((worker) => {
            const isSelected = selectedWorkers.includes(worker.name);
            return (
              <button
                key={worker.name}
                onClick={() => onToggleWorker(worker.name)}
                className={`w-full flex items-center gap-3 p-3 rounded-lg transition-all duration-200 ${
                  isSelected
                    ? "bg-blue-600/20 text-blue-400 hover:bg-blue-600/30"
                    : "text-gray-400 hover:bg-gray-800 hover:text-gray-200"
                }`}
              >
                {isSelected ? (
                  <CheckSquare className="w-5 h-5" />
                ) : (
                  <Square className="w-5 h-5" />
                )}
                <span className="font-medium truncate">{worker.name}</span>
              </button>
            );
          })}
        </div>
      </div>

      <div className="p-4 border-t border-gray-800 text-xs text-gray-500 text-center">
        v1.0.0
      </div>
    </div>
  );
};
