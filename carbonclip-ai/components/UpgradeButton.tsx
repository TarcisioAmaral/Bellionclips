import React, { useState } from 'react';
import { useAuth } from './AuthContext';
import { CreditCard, Sparkles, Zap, Crown } from 'lucide-react';
import { Button } from './CarbonComponents';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001';

interface UpgradeButtonProps {
    plan?: 'STARTER' | 'PRO';
    className?: string;
    variant?: 'primary' | 'outline' | 'glow';
}

export const UpgradeButton: React.FC<UpgradeButtonProps> = ({
    plan = 'PRO',
    className = '',
    variant = 'glow'
}) => {
    const { user, isAuthenticated } = useAuth();
    const [isLoading, setIsLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    // Don't show upgrade button if user already has this plan or higher
    const planHierarchy = ['FREE', 'STARTER', 'PRO'];
    const currentPlanIndex = planHierarchy.indexOf(user?.plan_type || 'FREE');
    const targetPlanIndex = planHierarchy.indexOf(plan);

    if (!isAuthenticated) {
        return null;
    }

    if (currentPlanIndex >= targetPlanIndex) {
        return (
            <div className={`flex items-center gap-2 text-sm text-green-400 ${className}`}>
                <Crown size={16} />
                <span>Current Plan</span>
            </div>
        );
    }

    const handleUpgrade = async () => {
        setIsLoading(true);
        setError(null);

        try {
            const response = await fetch(`${API_BASE_URL}/api/checkout/session`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                credentials: 'include',
                body: JSON.stringify({
                    plan: plan,
                    success_url: `${window.location.origin}?payment=success`,
                    cancel_url: `${window.location.origin}?payment=cancelled`,
                }),
            });

            if (!response.ok) {
                const data = await response.json();
                throw new Error(data.detail || 'Failed to create checkout session');
            }

            const data = await response.json();

            // Redirect to Stripe Checkout
            if (data.checkout_url) {
                window.location.href = data.checkout_url;
            } else {
                throw new Error('No checkout URL received');
            }
        } catch (err) {
            console.error('Upgrade error:', err);
            setError(err instanceof Error ? err.message : 'Failed to initiate upgrade');
            setIsLoading(false);
        }
    };

    const planConfig = {
        STARTER: {
            icon: <Zap size={16} />,
            label: 'Upgrade to Starter',
            sublabel: '$15 / 150 min',
        },
        PRO: {
            icon: <Sparkles size={16} />,
            label: 'Upgrade to PRO',
            sublabel: '$29 / 300 min',
        },
    };

    const config = planConfig[plan];

    return (
        <div className={className}>
            <Button
                onClick={handleUpgrade}
                variant={variant}
                size="md"
                disabled={isLoading}
                className="gap-2"
                icon={isLoading ? <LoadingSpinner /> : config.icon}
            >
                {isLoading ? 'Redirecting...' : config.label}
            </Button>
            {error && (
                <p className="mt-2 text-xs text-red-400">{error}</p>
            )}
        </div>
    );
};

// Simple loading spinner component
const LoadingSpinner: React.FC = () => (
    <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
        <circle
            className="opacity-25"
            cx="12"
            cy="12"
            r="10"
            stroke="currentColor"
            strokeWidth="4"
        />
        <path
            className="opacity-75"
            fill="currentColor"
            d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
        />
    </svg>
);

export default UpgradeButton;
