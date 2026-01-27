import React, { useState, useEffect } from 'react';
import { useAuth } from './AuthContext';
import { History, ArrowUpRight, ArrowDownRight, Gift, RefreshCw } from 'lucide-react';

// API base URL - uses Vite's import.meta.env
const API_BASE_URL = (import.meta as any).env?.VITE_API_URL || 'http://localhost:8001';

interface CreditTransaction {
    id: string;
    amount: number;
    action: string;
    balance_after: number;
    description: string | null;
    job_id: string | null;
    created_at: string;
}

interface UsageHistoryProps {
    className?: string;
    limit?: number;
}

/**
 * UsageHistory Component
 * 
 * Displays paginated credit transaction history for the authenticated user.
 */
export const UsageHistory: React.FC<UsageHistoryProps> = ({
    className = '',
    limit = 20
}) => {
    const { isAuthenticated } = useAuth();
    const [transactions, setTransactions] = useState<CreditTransaction[]>([]);
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [hasMore, setHasMore] = useState(false);
    const [offset, setOffset] = useState(0);

    const fetchHistory = async (reset = false) => {
        if (!isAuthenticated) return;

        setIsLoading(true);
        setError(null);

        try {
            const currentOffset = reset ? 0 : offset;
            const response = await fetch(
                `${API_BASE_URL}/api/credits/history?limit=${limit}&offset=${currentOffset}`,
                { credentials: 'include' }
            );

            if (!response.ok) {
                throw new Error('Failed to fetch history');
            }

            const data = await response.json();

            if (reset) {
                setTransactions(data.transactions);
                setOffset(limit);
            } else {
                setTransactions(prev => [...prev, ...data.transactions]);
                setOffset(prev => prev + limit);
            }

            setHasMore(data.has_more);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to load history');
        } finally {
            setIsLoading(false);
        }
    };

    useEffect(() => {
        fetchHistory(true);
    }, [isAuthenticated]);

    const getActionIcon = (action: string, amount: number) => {
        if (action === 'bonus') {
            return <Gift size={16} className="text-purple-400" />;
        }
        if (amount > 0) {
            return <ArrowUpRight size={16} className="text-green-400" />;
        }
        return <ArrowDownRight size={16} className="text-red-400" />;
    };

    const getActionLabel = (action: string) => {
        switch (action) {
            case 'usage': return 'Video Processing';
            case 'purchase': return 'Credit Purchase';
            case 'bonus': return 'Bonus Credits';
            default: return action;
        }
    };

    const formatDate = (dateString: string) => {
        const date = new Date(dateString);
        return new Intl.DateTimeFormat('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        }).format(date);
    };

    if (!isAuthenticated) {
        return null;
    }

    return (
        <div className={`bg-zinc-900/50 border border-white/10 rounded-2xl overflow-hidden ${className}`}>
            {/* Header */}
            <div className="flex items-center justify-between p-4 border-b border-white/10">
                <div className="flex items-center gap-3">
                    <History size={20} className="text-indigo-400" />
                    <h3 className="text-lg font-semibold text-white">Usage History</h3>
                </div>
                <button
                    onClick={() => fetchHistory(true)}
                    disabled={isLoading}
                    className="p-2 rounded-lg hover:bg-white/10 transition-colors disabled:opacity-50"
                    title="Refresh"
                >
                    <RefreshCw size={16} className={`text-zinc-400 ${isLoading ? 'animate-spin' : ''}`} />
                </button>
            </div>

            {/* Transaction list */}
            <div className="divide-y divide-white/5">
                {error && (
                    <div className="p-4 text-center text-red-400 text-sm">
                        {error}
                    </div>
                )}

                {!error && transactions.length === 0 && !isLoading && (
                    <div className="p-8 text-center text-zinc-500">
                        No transactions yet
                    </div>
                )}

                {transactions.map((tx) => (
                    <div
                        key={tx.id}
                        className="flex items-center justify-between p-4 hover:bg-white/5 transition-colors"
                    >
                        <div className="flex items-center gap-3">
                            <div className="w-8 h-8 rounded-full bg-white/5 flex items-center justify-center">
                                {getActionIcon(tx.action, tx.amount)}
                            </div>
                            <div>
                                <p className="text-sm font-medium text-white">
                                    {tx.description || getActionLabel(tx.action)}
                                </p>
                                <p className="text-xs text-zinc-500">
                                    {formatDate(tx.created_at)}
                                </p>
                            </div>
                        </div>
                        <div className="text-right">
                            <p className={`text-sm font-semibold ${tx.amount > 0 ? 'text-green-400' : 'text-red-400'}`}>
                                {tx.amount > 0 ? '+' : ''}{tx.amount}
                            </p>
                            <p className="text-xs text-zinc-500">
                                Balance: {tx.balance_after}
                            </p>
                        </div>
                    </div>
                ))}

                {isLoading && (
                    <div className="p-4 text-center">
                        <div className="inline-block w-6 h-6 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
                    </div>
                )}
            </div>

            {/* Load more */}
            {hasMore && !isLoading && (
                <div className="p-4 border-t border-white/10">
                    <button
                        onClick={() => fetchHistory()}
                        className="w-full py-2 text-sm text-indigo-400 hover:text-indigo-300 transition-colors"
                    >
                        Load more
                    </button>
                </div>
            )}
        </div>
    );
};

export default UsageHistory;
