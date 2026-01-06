// types.ts

export enum AgentActionType {
  INGEST_DATA = 'Ingest Data',
  PREDICT_DATA = 'Predict Data',
  REASON_OUTPUT = 'Reason Output',
  TRAIN_MODEL = 'Train Model',
}

export enum AgentStatus {
  IDLE = 'Idle',
  RUNNING = 'Running',
  COMPLETED = 'Completed',
  FAILED = 'Failed',
  PENDING = 'Pending',
}

export interface AgentState {
  name: string; // e.g., "Ingest Agent", "Predict Agent", "Reason Agent", "Coordinator"
  status: AgentStatus;
  lastRunMessage?: string;
}

export interface MLAccuracy {
  value: number; // e.g., 0.85 for 85%
  lastUpdated: string; // ISO date string
}

export interface LogEntry {
  timestamp: string;
  level: 'info' | 'warn' | 'error' | 'success';
  message: string;
  agent?: string; // Optional: which agent produced the log
}
