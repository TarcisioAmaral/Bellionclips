import React, { useState } from 'react';
import { useAuth } from './AuthContext';
import { AlertTriangle, CreditCard, Sparkles, X } from 'lucide-react';
import { Button } from './CarbonComponents';
import { UpgradeButton } from './UpgradeButton';

interface NoCreditsModalProps {
    isOpen: boolean;
    onClose: () => void;
    requiredCredits?: number;
    videoTitle?: string;
}

/**
 * NoCreditsModal Component
 * 
 * Displayed when a user attempts to process a video but has insufficient credits.
 * Provides a friendly upgrade prompt with pricing options.
 */
export const NoCreditsModal: React.FC<NoCreditsModalProps> = ({
    isOpen,
    onClose,
    requiredCredits,
    videoTitle
}) => {
    const { user } = useAuth();

    if (!isOpen) return null;

    const currentBalance = user?.credits_balance || 0;
    const needed = requiredCredits ? requiredCredits - currentBalance : 0;

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
            {/* Backdrop */}
            <div
                className="absolute inset-0 bg-black/70 backdrop-blur-sm"
                onClick={onClose}
            />

            {/* Modal */}
            <div className="relative w-full max-w-md mx-4 bg-zinc-900 border border-white/10 rounded-2xl shadow-2xl overflow-hidden animate-in zoom-in-95 duration-200">
                {/* Header */}
                <div className="bg-gradient-to-r from-amber-500/20 to-orange-500/20 p-6 border-b border-white/10">
                    <div className="flex items-center justify-between">
                        <div className="flex items-center gap-3">
                            <div className="w-12 h-12 rounded-full bg-amber-500/20 flex items-center justify-center">
                                <AlertTriangle size={24} className="text-amber-400" />
                            </div>
                            <div>
                                <h2 className="text-xl font-bold text-white">
                                    Insufficient Credits
                                </h2>
                                <p className="text-sm text-zinc-400">
                                    You need more credits to continue
                                </p>
                            </div>
                        </div>
                        <button
                            onClick={onClose}
                            className="p-2 rounded-lg hover:bg-white/10 transition-colors"
                        >
                            <X size={20} className="text-zinc-400" />
                        </button>
                    </div>
                </div>

                {/* Content */}
                <div className="p-6 space-y-6">
                    {/* Message */}
                    <div className="text-center space-y-2">
                        <p className="text-zinc-300">
                            {videoTitle ? (
                                <>Processing <span className="font-medium text-white">"{videoTitle}"</span> requires more credits.</>
                            ) : (
                                <>You need more credits to process this video.</>
                            )}
                        </p>

                        {requiredCredits && (
                            <div className="flex items-center justify-center gap-4 py-4">
                                <div className="text-center">
                                    <p className="text-2xl font-bold text-amber-400">
                                        {currentBalance}
                                    </p>
                                    <p className="text-xs text-zinc-500">Current</p>
                                </div>
                                <div className="text-zinc-600">→</div>
                                <div className="text-center">
                                    <p className="text-2xl font-bold text-red-400">
                                        {requiredCredits}
                                    </p>
                                    <p className="text-xs text-zinc-500">Required</p>
                                </div>
                                <div className="text-zinc-600">=</div>
                                <div className="text-center">
                                    <p className="text-2xl font-bold text-white">
                                        +{needed}
                                    </p>
                                    <p className="text-xs text-zinc-500">Needed</p>
                                </div>
                            </div>
                        )}
                    </div>

                    {/* Credit info */}
                    <div className="bg-white/5 rounded-xl p-4 border border-white/10">
                        <div className="flex items-center gap-3 mb-3">
                            <CreditCard size={18} className="text-indigo-400" />
                            <p className="text-sm font-medium text-white">
                                1 credit = 1 minute of video
                            </p>
                        </div>
                        <p className="text-xs text-zinc-400">
                            Credits are deducted after successful video processing. If processing fails, no credits are deducted.
                        </p>
                    </div>

                    {/* Upgrade options */}
                    <div className="space-y-3">
                        <UpgradeButton plan="STARTER" variant="outline" className="w-full" />
                        <UpgradeButton plan="PRO" variant="glow" className="w-full" />
                    </div>

                    {/* Cancel button */}
                    <button
                        onClick={onClose}
                        className="w-full py-2 text-sm text-zinc-500 hover:text-zinc-300 transition-colors"
                    >
                        Maybe later
                    </button>
                </div>
            </div>
        </div>
    );
};

export default NoCreditsModal;
