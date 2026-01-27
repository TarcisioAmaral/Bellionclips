import React from 'react';
import { useAuth } from './AuthContext';
import { UpgradeButton } from './UpgradeButton';
import { Check, Zap, Sparkles, Crown } from 'lucide-react';

interface PricingPlan {
    id: 'FREE' | 'STARTER' | 'PRO';
    name: string;
    price: string;
    credits: string;
    features: string[];
    popular?: boolean;
    icon: React.ReactNode;
}

const PLANS: PricingPlan[] = [
    {
        id: 'FREE',
        name: 'Free',
        price: '$0',
        credits: '60 min',
        features: [
            'Basic clip generation',
            'Standard quality exports',
            'Email support',
        ],
        icon: <Zap className="text-zinc-400" size={24} />,
    },
    {
        id: 'STARTER',
        name: 'Starter',
        price: '$15',
        credits: '150 min',
        features: [
            'Everything in Free',
            'Priority processing',
            'HD quality exports',
            'Basic analytics',
        ],
        icon: <Sparkles className="text-blue-400" size={24} />,
    },
    {
        id: 'PRO',
        name: 'Pro',
        price: '$29',
        credits: '300 min',
        popular: true,
        features: [
            'Everything in Starter',
            'Fastest processing',
            '4K quality exports',
            'Advanced analytics',
            'Custom branding',
            'Priority support',
        ],
        icon: <Crown className="text-yellow-400" size={24} />,
    },
];

interface PricingCardProps {
    plan: PricingPlan;
    isCurrentPlan: boolean;
}

const PricingCard: React.FC<PricingCardProps> = ({ plan, isCurrentPlan }) => {
    const isPro = plan.id === 'PRO';

    return (
        <div
            className={`
                relative flex flex-col p-6 rounded-2xl border transition-all duration-300
                ${isPro
                    ? 'border-indigo-500/50 bg-gradient-to-br from-indigo-500/10 to-purple-500/10 shadow-lg shadow-indigo-500/20'
                    : 'border-white/10 bg-white/5 hover:border-white/20'
                }
                ${isCurrentPlan ? 'ring-2 ring-green-500/50' : ''}
            `}
        >
            {/* Popular badge */}
            {plan.popular && !isCurrentPlan && (
                <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-1 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full text-xs font-semibold text-white">
                    Most Popular
                </div>
            )}

            {/* Current plan badge */}
            {isCurrentPlan && (
                <div className="absolute -top-3 left-1/2 -translate-x-1/2 px-3 py-1 bg-green-500 rounded-full text-xs font-semibold text-white">
                    Current Plan
                </div>
            )}

            {/* Header */}
            <div className="flex items-center gap-3 mb-4">
                {plan.icon}
                <h3 className="text-xl font-bold text-white">{plan.name}</h3>
            </div>

            {/* Price */}
            <div className="mb-4">
                <span className="text-4xl font-bold text-white">{plan.price}</span>
                <span className="text-zinc-400 ml-2">/ {plan.credits}</span>
            </div>

            {/* Features */}
            <ul className="flex-1 space-y-3 mb-6">
                {plan.features.map((feature, index) => (
                    <li key={index} className="flex items-center gap-2 text-sm text-zinc-300">
                        <Check size={16} className="text-green-400 flex-shrink-0" />
                        <span>{feature}</span>
                    </li>
                ))}
            </ul>

            {/* CTA */}
            {plan.id === 'FREE' ? (
                <div className="py-2 text-center text-sm text-zinc-500">
                    {isCurrentPlan ? 'Your current plan' : 'Default plan'}
                </div>
            ) : (
                <UpgradeButton
                    plan={plan.id}
                    variant={isPro ? 'glow' : 'outline'}
                />
            )}
        </div>
    );
};

export const PricingSection: React.FC = () => {
    const { user, isAuthenticated } = useAuth();
    const currentPlan = user?.plan_type || 'FREE';

    if (!isAuthenticated) {
        return null;
    }

    return (
        <div className="py-12">
            <div className="text-center mb-10">
                <h2 className="text-3xl font-bold text-white mb-3">
                    Upgrade Your Plan
                </h2>
                <p className="text-zinc-400 max-w-lg mx-auto">
                    Get more video processing time and unlock premium features.
                </p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl mx-auto">
                {PLANS.map((plan) => (
                    <PricingCard
                        key={plan.id}
                        plan={plan}
                        isCurrentPlan={plan.id === currentPlan}
                    />
                ))}
            </div>
        </div>
    );
};

export { PricingCard };
export default PricingSection;
