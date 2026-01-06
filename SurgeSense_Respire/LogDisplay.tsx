// components/LogDisplay.tsx
import React, { useEffect, useRef } from 'react';
import { LogEntry } from '../types';

interface LogDisplayProps {
  logs: LogEntry[];
}

const LogDisplay: React.FC<LogDisplayProps> = ({ logs }) => {
  const logEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  const getLogLevelColor = (level: LogEntry['level']): string => {
    switch (level) {
      case 'info':
        return 'text-gray-700';
      case 'success':
        return 'text-green-600';
      case 'warn':
        return 'text-yellow-600';
      case 'error':
        return 'text-red-600';
      default:
        return 'text-gray-700';
    }
  };

  return (
    <div className="p-4 bg-white rounded-lg shadow-md flex-grow overflow-hidden flex flex-col">
      <h3 className="text-xl font-semibold text-gray-800 mb-4">Activity Logs</h3>
      <div className="flex-grow overflow-y-auto max-h-[400px] lg:max-h-[600px] border border-gray-200 rounded-md p-3">
        {logs.length === 0 ? (
          <p className="text-gray-500">No recent activity.</p>
        ) : (
          logs.map((log, index) => (
            <div key={index} className="flex text-sm mb-1 last:mb-0">
              <span className="text-gray-500 w-24 flex-shrink-0">
                [{new Date(log.timestamp).toLocaleTimeString()}]
              </span>
              {log.agent && (
                <span className="text-gray-600 font-medium mr-2 flex-shrink-0">
                  [{log.agent}]
                </span>
              )}
              <span className={`${getLogLevelColor(log.level)} break-words`}>
                {log.message}
              </span>
            </div>
          ))
        )}
        <div ref={logEndRef} />
      </div>
    </div>
  );
};

export default LogDisplay;