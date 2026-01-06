// App.tsx
import React, { useState, useEffect, useCallback } from 'react';
import AgentStatusCard from './components/AgentStatusCard';
import MLAccuracyCard from './components/MLAccuracyCard';
import ControlPanel from './components/ControlPanel';
import LogDisplay from './components/LogDisplay';
import { apiService } from './services/apiService';
import { AgentActionType, AgentState, MLAccuracy, LogEntry, AgentStatus } from './types';
import { POLLING_INTERVAL_MS, AGENT_NAMES } from './constants';

function App() {
  const [agentStates, setAgentStates] = useState<AgentState[]>([]);
  const [mlAccuracy, setMlAccuracy] = useState<MLAccuracy>({ value: 0, lastUpdated: new Date().toISOString() });
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(false);

  const addLog = useCallback((log: LogEntry) => {
    setLogs((prevLogs) => [...prevLogs, log]);
  }, []);

  // Function to fetch and update dashboard status
  const fetchDashboardStatus = useCallback(async () => {
    try {
      const { agentStates: fetchedAgentStates, mlAccuracy: fetchedMlAccuracy } =
        await apiService.getDashboardStatus();
      setAgentStates(fetchedAgentStates);
      setMlAccuracy(fetchedMlAccuracy);
    } catch (error) {
      console.error('Failed to fetch dashboard status:', error);
      addLog({
        timestamp: new Date().toISOString(),
        level: 'error',
        message: 'Failed to retrieve dashboard status.',
      });
    }
  }, [addLog]);

  // Initial fetch and polling for status updates
  useEffect(() => {
    fetchDashboardStatus(); // Initial fetch

    const intervalId = setInterval(() => {
      fetchDashboardStatus();
    }, POLLING_INTERVAL_MS);

    return () => clearInterval(intervalId);
  }, [fetchDashboardStatus]); // Re-run effect if fetchDashboardStatus changes

  const handleAction = useCallback(async (actionType: AgentActionType) => {
    if (isLoading) return;

    setIsLoading(true);
    addLog({
      timestamp: new Date().toISOString(),
      level: 'info',
      message: `Initiating ${actionType}...`,
      agent: actionType,
    });

    // Update the status of the specific agent to 'Running' immediately in UI
    if (actionType !== AgentActionType.TRAIN_MODEL) {
      setAgentStates((prevStates) =>
        prevStates.map((agent) =>
          agent.name === actionType
            ? { ...agent, status: AgentStatus.RUNNING, lastRunMessage: 'Running...' }
            : agent,
        ),
      );
    } else {
      // For training, update the coordinator or a conceptual 'Model Trainer' status
      setAgentStates((prevStates) =>
        prevStates.map((agent) =>
          agent.name === AGENT_NAMES.COORDINATOR
            ? { ...agent, status: AgentStatus.RUNNING, lastRunMessage: 'Training ML Model...' }
            : agent,
        ),
      );
    }


    try {
      if (actionType === AgentActionType.TRAIN_MODEL) {
        const { log, mlAccuracy: newAccuracy } = await apiService.trainModel();
        addLog(log);
        setMlAccuracy(newAccuracy);
      } else {
        const log = await apiService.runAgent(actionType);
        addLog(log);
      }
    } catch (response: any) { // Catch the LogEntry object from mock API service on error
      const errorLog: LogEntry = response.log ? response.log : {
        timestamp: new Date().toISOString(),
        level: 'error',
        message: 'An unknown error occurred.',
        agent: actionType,
      };
      addLog(errorLog);
    } finally {
      setIsLoading(false);
      // Ensure the latest status is fetched after the action completes
      fetchDashboardStatus();
    }
  }, [isLoading, addLog, fetchDashboardStatus]); // Dependencies for useCallback


  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-gradient-to-r from-blue-600 to-indigo-700 text-white p-4 shadow-lg sticky top-0 z-10">
        <div className="container mx-auto flex flex-col sm:flex-row justify-between items-center">
          <h1 className="text-3xl font-bold mb-2 sm:mb-0">MumbaiHacks ML Dashboard</h1>
          <p className="text-lg">Monitoring ML + 3 Agents</p>
        </div>
      </header>

      <main className="container mx-auto p-4 flex-grow grid grid-cols-1 lg:grid-cols-3 gap-6 mt-6">
        {/* Left Column for Controls and Logs (sticky on desktop) */}
        <div className="lg:col-span-1 flex flex-col space-y-6">
          <ControlPanel onAction={handleAction} isLoading={isLoading} />
          <LogDisplay logs={logs} />
        </div>

        {/* Right Column for Status Cards and ML Accuracy */}
        <div className="lg:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-6">
          <MLAccuracyCard accuracy={mlAccuracy} />
          {agentStates.map((agent) => (
            <AgentStatusCard key={agent.name} agent={agent} />
          ))}
        </div>
      </main>

      <footer className="bg-gray-800 text-white p-4 mt-6">
        <div className="container mx-auto text-center text-sm">
          &copy; {new Date().getFullYear()} MumbaiHacks. All rights reserved.
        </div>
      </footer>
    </div>
  );
}

export default App;