// components/ControlPanel.tsx
import React from 'react';
import { AgentActionType } from '../types';

interface ControlPanelProps {
  onAction: (action: AgentActionType) => void;
  isLoading: boolean;
}

const actionButtons = [
  { type: AgentActionType.TRAIN_MODEL, label: 'Train ML Model', color: 'bg-indigo-600 hover:bg-indigo-700' },
  { type: AgentActionType.INGEST_DATA, label: 'Run Ingest Agent', color: 'bg-green-600 hover:bg-green-700' },
  { type: AgentActionType.PREDICT_DATA, label: 'Run Predict Agent', color: 'bg-purple-600 hover:bg-purple-700' },
  { type: AgentActionType.REASON_OUTPUT, label: 'Run Reason Agent', color: 'bg-orange-600 hover:bg-orange-700' },
];

const ControlPanel: React.FC<ControlPanelProps> = ({ onAction, isLoading }) => {
  return (
    <div className="p-4 bg-white rounded-lg shadow-md sticky top-4 lg:top-24">
      <h3 className="text-xl font-semibold text-gray-800 mb-4">Agent Controls</h3>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-1 gap-3">
        {actionButtons.map((button) => (
          <button
            key={button.type}
            onClick={() => onAction(button.type)}
            disabled={isLoading}
            className={`w-full py-2 px-4 rounded-md text-white font-medium transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2
              ${isLoading ? 'bg-gray-400 cursor-not-allowed' : button.color}
              ${button.type === AgentActionType.TRAIN_MODEL ? 'focus:ring-indigo-500' : ''}
              ${button.type === AgentActionType.INGEST_DATA ? 'focus:ring-green-500' : ''}
              ${button.type === AgentActionType.PREDICT_DATA ? 'focus:ring-purple-500' : ''}
              ${button.type === AgentActionType.REASON_OUTPUT ? 'focus:ring-orange-500' : ''}
            `}
          >
            {isLoading && (
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white inline-block" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
              )}
            {button.label}
          </button>
        ))}
      </div>
    </div>
  );
};

export default ControlPanel;