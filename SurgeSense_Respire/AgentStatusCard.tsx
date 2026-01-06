// components/AgentStatusCard.tsx
import React from 'react';
import { AgentState, AgentStatus } from '../types';

interface AgentStatusCardProps {
  agent: AgentState;
}

const getStatusColor = (status: AgentStatus): string => {
  switch (status) {
    case AgentStatus.RUNNING:
      return 'bg-blue-200 text-blue-800';
    case AgentStatus.COMPLETED:
      return 'bg-green-200 text-green-800';
    case AgentStatus.FAILED:
      return 'bg-red-200 text-red-800';
    case AgentStatus.PENDING:
      return 'bg-yellow-200 text-yellow-800';
    case AgentStatus.IDLE:
    default:
      return 'bg-gray-200 text-gray-800';
  }
};

const AgentStatusCard: React.FC<AgentStatusCardProps> = ({ agent }) => {
  const statusColorClass = getStatusColor(agent.status);

  return (
    <div className="flex flex-col p-4 bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-300">
      <h3 className="text-xl font-semibold text-gray-800 mb-2">{agent.name}</h3>
      <div className={`px-3 py-1 text-sm font-medium rounded-full ${statusColorClass} self-start`}>
        {agent.status}
      </div>
      {agent.lastRunMessage && (
        <p className="mt-3 text-sm text-gray-600 truncate" title={agent.lastRunMessage}>
          Last message: <span className="font-medium">{agent.lastRunMessage}</span>
        </p>
      )}
    </div>
  );
};

export default AgentStatusCard;