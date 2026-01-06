// components/MLAccuracyCard.tsx
import React from 'react';
import { MLAccuracy } from '../types';

interface MLAccuracyCardProps {
  accuracy: MLAccuracy;
}

const MLAccuracyCard: React.FC<MLAccuracyCardProps> = ({ accuracy }) => {
  const accuracyPercentage = (accuracy.value * 100).toFixed(2);
  const formattedDate = new Date(accuracy.lastUpdated).toLocaleString();

  // Determine color for the accuracy bar based on value
  const getProgressBarColor = (value: number) => {
    if (value >= 0.9) return 'bg-green-500'; // 90% and above
    if (value >= 0.8) return 'bg-yellow-500'; // 80-89%
    return 'bg-red-500'; // Below 80%
  };

  const progressBarColor = getProgressBarColor(accuracy.value);

  return (
    <div className="flex flex-col p-4 bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-300">
      <h3 className="text-xl font-semibold text-gray-800 mb-2">ML Model Accuracy</h3>
      <div className="flex items-baseline mb-4">
        <span className="text-4xl font-bold text-blue-600">{accuracyPercentage}</span>
        <span className="text-xl text-blue-600">%</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2.5 mb-2">
        <div
          className={`${progressBarColor} h-2.5 rounded-full`}
          style={{ width: `${accuracy.value * 100}%` }}
          role="progressbar"
          aria-valuenow={accuracy.value * 100}
          aria-valuemin={0}
          aria-valuemax={100}
        ></div>
      </div>
      <p className="text-sm text-gray-500 mt-auto">Last updated: {formattedDate}</p>
    </div>
  );
};

export default MLAccuracyCard;