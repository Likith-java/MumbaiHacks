// services/apiService.ts
import {
  AgentActionType,
  AgentState,
  AgentStatus,
  LogEntry,
  MLAccuracy,
} from '../types';
import { AGENT_NAMES } from '../constants';

// --- Mock Data ---
let mockAgentStates: AgentState[] = [
  { name: AGENT_NAMES.INGEST, status: AgentStatus.IDLE },
  { name: AGENT_NAMES.PREDICT, status: AgentStatus.IDLE },
  { name: AGENT_NAMES.REASON, status: AgentStatus.IDLE },
  { name: AGENT_NAMES.COORDINATOR, status: AgentStatus.IDLE },
];

let mockMLAccuracy: MLAccuracy = {
  value: 0.75, // Initial accuracy
  lastUpdated: new Date().toISOString(),
};

const generateLogEntry = (
  level: LogEntry['level'],
  message: string,
  agent?: string,
): LogEntry => ({
  timestamp: new Date().toISOString(),
  level: level,
  message: message,
  agent: agent,
});

// --- Mock API Calls (Simulated with setTimeout) ---

export const apiService = {
  getDashboardStatus: async (): Promise<{
    agentStates: AgentState[];
    mlAccuracy: MLAccuracy;
  }> => {
    return new Promise((resolve) => {
      setTimeout(() => {
        // Simulate minor variations or status changes if desired
        resolve({
          agentStates: mockAgentStates,
          mlAccuracy: mockMLAccuracy,
        });
      }, 300); // Simulate network latency
    });
  },

  runAgent: async (actionType: AgentActionType): Promise<LogEntry> => {
    return new Promise((resolve, reject) => {
      let agentName: string;
      let successMessage: string;
      let failureMessage: string;
      let duration = Math.random() * 2000 + 1000; // 1-3 seconds

      switch (actionType) {
        case AgentActionType.INGEST_DATA:
          agentName = AGENT_NAMES.INGEST;
          successMessage = 'Data ingestion completed successfully.';
          failureMessage = 'Data ingestion failed.';
          break;
        case AgentActionType.PREDICT_DATA:
          agentName = AGENT_NAMES.PREDICT;
          successMessage = 'Prediction generated successfully.';
          failureMessage = 'Prediction failed.';
          break;
        case AgentActionType.REASON_OUTPUT:
          agentName = AGENT_NAMES.REASON;
          successMessage = 'Reasoning output generated.';
          failureMessage = 'Reasoning failed.';
          break;
        default:
          return reject(
            generateLogEntry('error', `Unknown agent action: ${actionType}`),
          );
      }

      // Set agent to Running
      mockAgentStates = mockAgentStates.map((agent) =>
        agent.name === agentName
          ? { ...agent, status: AgentStatus.RUNNING, lastRunMessage: 'Running...' }
          : agent,
      );

      setTimeout(() => {
        const success = Math.random() > 0.1; // 90% success rate

        if (success) {
          // Set agent to Completed
          mockAgentStates = mockAgentStates.map((agent) =>
            agent.name === agentName
              ? {
                  ...agent,
                  status: AgentStatus.COMPLETED,
                  lastRunMessage: successMessage,
                }
              : agent,
          );
          resolve(generateLogEntry('success', successMessage, agentName));
        } else {
          // Set agent to Failed
          mockAgentStates = mockAgentStates.map((agent) =>
            agent.name === agentName
              ? { ...agent, status: AgentStatus.FAILED, lastRunMessage: failureMessage }
              : agent,
          );
          reject(generateLogEntry('error', failureMessage, agentName));
        }
      }, duration);
    });
  },

  trainModel: async (): Promise<{ log: LogEntry; mlAccuracy: MLAccuracy }> => {
    return new Promise((resolve, reject) => {
      const agentName = AGENT_NAMES.MODEL_TRAINER;
      const successMessage = 'ML model training completed.';
      const failureMessage = 'ML model training failed.';
      const duration = Math.random() * 3000 + 2000; // 2-5 seconds

      // Temporarily set a "training" status for the coordinator or a dedicated trainer
      mockAgentStates = mockAgentStates.map((agent) =>
        agent.name === AGENT_NAMES.COORDINATOR // Use coordinator for training status
          ? { ...agent, status: AgentStatus.RUNNING, lastRunMessage: 'Training model...' }
          : agent,
      );

      setTimeout(() => {
        const success = Math.random() > 0.1; // 90% success rate

        if (success) {
          const newAccuracy = parseFloat((0.80 + Math.random() * 0.15).toFixed(2)); // 80-95%
          mockMLAccuracy = {
            value: newAccuracy,
            lastUpdated: new Date().toISOString(),
          };
          // Reset coordinator status
          mockAgentStates = mockAgentStates.map((agent) =>
            agent.name === AGENT_NAMES.COORDINATOR
              ? {
                  ...agent,
                  status: AgentStatus.IDLE,
                  lastRunMessage: `Model trained with ${newAccuracy * 100}% accuracy.`,
                }
              : agent,
          );
          resolve({
            log: generateLogEntry('success', successMessage, agentName),
            mlAccuracy: mockMLAccuracy,
          });
        } else {
          // Reset coordinator status to failed
          mockAgentStates = mockAgentStates.map((agent) =>
            agent.name === AGENT_NAMES.COORDINATOR
              ? { ...agent, status: AgentStatus.FAILED, lastRunMessage: failureMessage }
              : agent,
          );
          reject({
            log: generateLogEntry('error', failureMessage, agentName),
            mlAccuracy: mockMLAccuracy, // Return existing accuracy on failure
          });
        }
      }, duration);
    });
  },
};
