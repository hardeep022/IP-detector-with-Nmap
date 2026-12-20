import React from 'react';

interface SeverityBadgeProps {
  severity: string;
  size?: 'sm' | 'md' | 'lg';
}

export const SeverityBadge: React.FC<SeverityBadgeProps> = ({ severity, size = 'md' }) => {
  const sevUpper = severity?.toUpperCase() || 'INFO';

  let colorClasses = 'bg-slate-800 text-slate-300 border-slate-700';
  if (sevUpper === 'CRITICAL') {
    colorClasses = 'bg-red-950/70 text-red-400 border-red-800/80 shadow-[0_0_10px_rgba(239,68,68,0.2)]';
  } else if (sevUpper === 'HIGH') {
    colorClasses = 'bg-orange-950/70 text-orange-400 border-orange-800/80';
  } else if (sevUpper === 'MEDIUM') {
    colorClasses = 'bg-yellow-950/70 text-yellow-400 border-yellow-800/80';
  } else if (sevUpper === 'LOW') {
    colorClasses = 'bg-blue-950/70 text-blue-400 border-blue-800/80';
  }

  const sizeClasses = size === 'sm' ? 'px-2 py-0.5 text-xs font-semibold' : size === 'lg' ? 'px-3.5 py-1 text-sm font-bold' : 'px-2.5 py-1 text-xs font-semibold';

  return (
    <span className={`inline-flex items-center rounded-md border tracking-wider uppercase ${colorClasses} ${sizeClasses}`}>
      <span className="w-1.5 h-1.5 rounded-full mr-1.5 bg-current animate-pulse"></span>
      {sevUpper}
    </span>
  );
};
