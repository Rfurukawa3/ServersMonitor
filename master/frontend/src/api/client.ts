import axios from "axios";
import type { MasterConfig, Metrics, WorkerStatus } from "../types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/ServersMonitor/api";

const api = axios.create({
  baseURL: API_BASE_URL,
});

export const getMasterConfig = async (): Promise<MasterConfig> => {
  const response = await api.get<MasterConfig>("/config");
  return response.data;
};

export const getWorkerStatus = async (): Promise<WorkerStatus[]> => {
  const response = await api.get<WorkerStatus[]>("/status");
  return response.data;
};

export const getWorkerHistory = async (
  workerName: string,
): Promise<Metrics[]> => {
  const response = await api.get<Metrics[]>("/history", {
    params: { worker_name: workerName },
  });
  return response.data;
};
