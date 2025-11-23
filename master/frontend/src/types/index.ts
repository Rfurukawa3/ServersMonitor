export interface MemoryStats {
  total: number;
  used: number;
  percent: number;
}

export interface GPUStats {
  index: number;
  name: string;
  utilization: number;
  memory: MemoryStats;
}

export interface Metrics {
  timestamp: string;
  cpu_name: string;
  cpu_utilization: number;
  memory: MemoryStats;
  gpu: GPUStats[];
}

export interface WorkerConfig {
  name: string;
  url: string;
}

export interface MasterConfig {
  workers: WorkerConfig[];
  interval: number;
  save_num: number;
}

export interface WorkerStatus {
  name: string;
  status: "online" | "offline";
  specs?: {
    cpu: string;
    gpu: string[];
    memory_total: number;
  };
  metrics?: Metrics;
}
