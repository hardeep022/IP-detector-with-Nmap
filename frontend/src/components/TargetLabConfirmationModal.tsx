import React from 'react';
import { ShieldAlert, CheckCircle2, Lock } from 'lucide-react';

interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => void;
  targetIp: string;
  actionTitle?: string;
}

export const TargetLabConfirmationModal: React.FC<ModalProps> = ({
  isOpen,
  onClose,
  onConfirm,
  targetIp,
  actionTitle = 'Execute Security Recon Scan'
}) => {
  const [isChecked, setIsChecked] = React.useState(false);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
      <div className="bg-[#111622] border border-blue-900/60 rounded-xl max-w-lg w-full p-6 shadow-2xl shadow-blue-950/50">
        <div className="flex items-center space-x-3 border-b border-slate-800 pb-4 mb-4">
          <div className="p-2.5 bg-blue-950/80 border border-blue-800/80 rounded-lg text-blue-400">
            <Lock className="w-6 h-6" />
          </div>
          <div>
            <h3 className="text-lg font-bold text-slate-100">{actionTitle}</h3>
            <p className="text-xs text-slate-400">Authorized Target Safeguard Verification</p>
          </div>
        </div>

        <div className="bg-slate-900/80 border border-slate-800 rounded-lg p-4 mb-5 space-y-3">
          <div className="flex items-center justify-between text-sm">
            <span className="text-slate-400">Target Host Endpoint:</span>
            <span className="font-mono font-bold text-blue-400 bg-blue-950/60 px-2 py-0.5 rounded border border-blue-800/50">
              {targetIp}
            </span>
          </div>
          <div className="flex items-center justify-between text-sm">
            <span className="text-slate-400">Scan Scope Boundary:</span>
            <span className="text-slate-200 font-semibold">Authorized Lab Environment</span>
          </div>
        </div>

        <div className="bg-amber-950/30 border border-amber-800/50 rounded-lg p-3.5 mb-5 flex items-start space-x-3">
          <ShieldAlert className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
          <p className="text-xs text-amber-200/90 leading-relaxed">
            RedOps AI strictly prohibits scanning unauthorized public internet infrastructure. By proceeding, you verify that target host <strong>{targetIp}</strong> is an explicit, authorized sandbox/lab asset.
          </p>
        </div>

        <label className="flex items-center space-x-3 cursor-pointer p-3 rounded-lg border border-slate-800 hover:border-slate-700 bg-slate-900/40 mb-6">
          <input
            type="checkbox"
            checked={isChecked}
            onChange={(e) => setIsChecked(e.target.checked)}
            className="w-4 h-4 rounded text-blue-600 focus:ring-blue-500 bg-slate-950 border-slate-700"
          />
          <span className="text-xs font-semibold text-slate-200">
            I confirm target <code className="text-blue-400">{targetIp}</code> is an Authorized Security Lab Target.
          </span>
        </label>

        <div className="flex items-center justify-end space-x-3">
          <button
            onClick={onClose}
            className="px-4 py-2 text-xs font-semibold text-slate-400 hover:text-slate-200 bg-slate-800 hover:bg-slate-700 rounded-lg transition-colors"
          >
            Cancel
          </button>
          <button
            disabled={!isChecked}
            onClick={() => {
              onConfirm();
              onClose();
            }}
            className={`px-5 py-2 text-xs font-bold rounded-lg flex items-center space-x-1.5 transition-all ${
              isChecked
                ? 'bg-blue-600 hover:bg-blue-500 text-white shadow-lg shadow-blue-600/30 cursor-pointer'
                : 'bg-slate-800 text-slate-500 cursor-not-allowed border border-slate-700'
            }`}
          >
            <CheckCircle2 className="w-4 h-4" />
            <span>Confirm & Execute</span>
          </button>
        </div>
      </div>
    </div>
  );
};
