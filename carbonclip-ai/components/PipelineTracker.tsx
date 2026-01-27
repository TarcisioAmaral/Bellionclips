import React from 'react';
import { Download, FileText, ScanFace, Scissors, Type, Check, Loader2, AlertCircle } from 'lucide-react';
import { Card } from './CarbonComponents';

interface PipelineTrackerProps {
    currentStage: string;
    status: string; // 'QUEUED', 'PROCESSING', 'COMPLETED', 'FAILED'
    error?: string;
}

const STAGES = [
    { id: 'downloading', label: 'Downloading', icon: Download },
    { id: 'transcribing', label: 'Transcribing', icon: FileText },
    { id: 'analyzing', label: 'Analyzing', icon: ScanFace },
    { id: 'cutting', label: 'Cutting', icon: Scissors },
    { id: 'captioning', label: 'Captioning', icon: Type },
];

export const PipelineTracker: React.FC<PipelineTrackerProps> = ({ currentStage, status, error }) => {

    const getStageStatus = (stageId: string, index: number) => {
        if (status === 'FAILED') return 'error';
        if (status === 'COMPLETED') return 'completed';

        // Find index of current stage
        const currentIndex = STAGES.findIndex(s => s.id.toLowerCase() === currentStage?.toLowerCase());

        if (index < currentIndex) return 'completed';
        if (index === currentIndex) return 'active';
        return 'pending';
    };

    return (
        <Card className="w-full max-w-4xl mx-auto p-8 bg-black/40 border border-white/10 shadow-2xl backdrop-blur-xl">
            <div className="flex items-center justify-between mb-8">
                <h3 className="text-xl font-bold text-white flex items-center gap-2">
                    <div className={`w-2 h-2 rounded-full ${status === 'PROCESSING' ? 'bg-amber-500 animate-pulse' : status === 'COMPLETED' ? 'bg-emerald-500' : 'bg-zinc-500'}`}></div>
                    AI Pipeline Status
                </h3>
                <span className="text-xs font-mono text-zinc-500 uppercase tracking-wider border border-white/10 px-2 py-1 rounded">
                    Job ID: {status}
                </span>
            </div>

            <div className="relative flex justify-between items-center w-full">
                {/* Progress Bar Background */}
                <div className="absolute top-1/2 left-0 w-full h-1 bg-zinc-800 -translate-y-1/2 z-0 rounded-full"></div>

                {/* Active Progress Bar (Simple approximation based on stage index) */}
                <div
                    className="absolute top-1/2 left-0 h-1 bg-gradient-to-r from-indigo-500 to-purple-500 -translate-y-1/2 z-0 rounded-full transition-all duration-500"
                    style={{
                        width: `${Math.max(0, (STAGES.findIndex(s => s.id.toLowerCase() === currentStage?.toLowerCase()) / (STAGES.length - 1)) * 100)}%`
                    }}
                ></div>

                {STAGES.map((stage, index) => {
                    const stageStatus = getStageStatus(stage.id, index);
                    const Icon = stage.icon;

                    return (
                        <div key={stage.id} className="relative z-10 flex flex-col items-center gap-3 group">
                            <div
                                className={`
                  w-12 h-12 rounded-full flex items-center justify-center border-2 transition-all duration-300
                  ${stageStatus === 'completed' ? 'bg-emerald-500 border-emerald-500 text-white shadow-[0_0_15px_rgba(16,185,129,0.4)]' :
                                        stageStatus === 'active' ? 'bg-zinc-900 border-indigo-500 text-indigo-400 shadow-[0_0_20px_rgba(99,102,241,0.3)] scale-110' :
                                            'bg-zinc-900 border-zinc-700 text-zinc-600'}
                `}
                            >
                                {stageStatus === 'completed' ? (
                                    <Check size={20} strokeWidth={3} />
                                ) : stageStatus === 'active' ? (
                                    <Loader2 size={20} className="animate-spin" />
                                ) : (
                                    <Icon size={20} />
                                )}
                            </div>

                            <div className="flex flex-col items-center gap-1">
                                <span
                                    className={`
                    text-xs font-bold uppercase tracking-wider transition-colors duration-300
                    ${stageStatus === 'active' ? 'text-white' :
                                            stageStatus === 'completed' ? 'text-emerald-400' :
                                                'text-zinc-600'}
                  `}
                                >
                                    {stage.label}
                                </span>
                                {stageStatus === 'active' && (
                                    <span className="text-[10px] text-zinc-400 animate-pulse">Processing...</span>
                                )}
                            </div>
                        </div>
                    );
                })}
            </div>

            {error && (
                <div className="mt-8 p-4 bg-red-500/10 border border-red-500/20 rounded-xl flex items-center gap-3 text-red-400 animate-in fade-in slide-in-from-bottom-2">
                    <AlertCircle size={20} />
                    <span className="text-sm font-medium">{error}</span>
                </div>
            )}
        </Card>
    );
};
