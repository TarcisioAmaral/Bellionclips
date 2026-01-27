import React from 'react';
import { useAuth } from './AuthContext';
import { Zap, AlertTriangle } from 'lucide-react';

interface CreditBalanceProps {
    className?: string;
    showLabel?: boolean;
    variant?: 'default' | 'compact' | 'header';
}

/**
 * CreditBalance Component
 * Displays the user's current credit balance with optional low-credit warning.
 * 1 credit = 1 minute of video processing time.
 */
export const CreditBalance: React.FC<CreditBalanceProps> = ({
    className = '',
    showLabel = true,
    variant = 'default'
}) => {
    const { user, isAuthenticated } = useAuth();

    if (!isAuthenticated || !user) {
        return null;
    }

    const credits = user.credits_balance ?? 0;
    const isLowCredits = credits < 15; // Less than 15 minutes remaining
    const isCriticalCredits = credits <= 0;

    // Color based on credit level
    const getColorClasses = () => {
        if (isCriticalCredits) {
            return 'text-red-400 bg-red-500/10 border-red-500/30';
        }
        if (isLowCredits) {
            return 'text-amber-400 bg-amber-500/10 border-amber-500/30';
        }
        return 'text-indigo-400 bg-indigo-500/10 border-indigo-500/30';
    };

    // Icon based on credit level
    const CreditIcon = isCriticalCredits || isLowCredits ? AlertTriangle : Zap;

    if (variant === 'compact') {
        return (
            <div className={`flex items-center gap-1.5 ${className}`}>
                <CreditIcon size={14} className={isLowCredits ? 'text-amber-400' : 'text-indigo-400'} />
                <span className={`text-sm font-medium ${isLowCredits ? 'text-amber-400' : 'text-zinc-300'}`}>
                    {credits}
                </span>
            </div>
        );
    }

    if (variant === 'header') {
        return (
            <div
                className={`
                    flex items-center gap-2 px-3 py-1.5 rounded-lg border
                    transition-colors duration-200
                    ${getColorClasses()}
                    ${className}
                `}
                title={`${credits} credits remaining (${credits} minutes of video processing)`}
            >
                <CreditIcon size={16} className="flex-shrink-0" />
                <span className="text-sm font-semibold">
                    {credits}
                </span>
                {showLabel && (
                    <span className="text-xs opacity-70 hidden sm:inline">
                        credits
                    </span>
                )}
                {isLowCredits && !isCriticalCredits && (
                    <span className="text-xs opacity-70 hidden md:inline">
                        (low)
                    </span>
                )}
                {isCriticalCredits && (
                    <span className="text-xs opacity-70 hidden md:inline">
                        (empty)
                    </span>
                )}
            </div>
        );
    }

    // Default variant
    return (
        <div
            className={`
                flex items-center gap-2 px-4 py-2 rounded-xl border
                ${getColorClasses()}
                ${className}
            `}
        >
            <CreditIcon size={18} />
            <div className="flex flex-col">
                <span className="text-lg font-bold leading-tight">
                    {credits}
                </span>
                {showLabel && (
                    <span className="text-xs opacity-70">
                        credits remaining
                    </span>
                )}
            </div>
            {isLowCredits && (
                <span className="ml-2 text-xs px-2 py-0.5 rounded-full bg-current/10">
                    {isCriticalCredits ? 'Empty' : 'Low'}
                </span>
            )}
        </div>
    );
};

export default CreditBalance;
