import React from 'react';
import { useAuth } from './AuthContext';
import { LogIn, LogOut, User as UserIcon } from 'lucide-react';
import { Button } from './CarbonComponents';
import { CreditBalance } from './CreditBalance';

interface AuthButtonProps {
    className?: string;
    showCredits?: boolean;
}

export const AuthButton: React.FC<AuthButtonProps> = ({ className = '', showCredits = true }) => {
    const { user, isLoading, isAuthenticated, login, logout } = useAuth();

    if (isLoading) {
        return (
            <div className={`flex items-center gap-2 ${className}`}>
                <div className="w-8 h-8 rounded-full bg-white/10 animate-pulse" />
                <div className="h-4 w-20 rounded bg-white/10 animate-pulse" />
            </div>
        );
    }

    if (!isAuthenticated) {
        return (
            <Button
                onClick={login}
                variant="glow"
                size="md"
                className={`gap-2 ${className}`}
                icon={<GoogleIcon />}
            >
                Sign in with Google
            </Button>
        );
    }

    return (
        <div className={`flex items-center gap-4 ${className}`}>
            {/* Credits display with low-credit warning */}
            {showCredits && (
                <CreditBalance variant="header" />
            )}

            {/* User dropdown */}
            <div className="relative group">
                <button className="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-white/5 transition-colors">
                    {user?.picture_url ? (
                        <img
                            src={user.picture_url}
                            alt={user.name}
                            className="w-8 h-8 rounded-full border border-white/10"
                        />
                    ) : (
                        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center">
                            <UserIcon size={16} className="text-white" />
                        </div>
                    )}
                    <span className="text-sm font-medium text-white/90">{user?.name}</span>
                </button>

                {/* Dropdown menu */}
                <div className="absolute right-0 top-full mt-1 w-48 py-1 bg-zinc-900/95 backdrop-blur-lg border border-white/10 rounded-lg shadow-xl opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-50">
                    <div className="px-4 py-2 border-b border-white/10">
                        <p className="text-sm text-white font-medium truncate">{user?.name}</p>
                        <p className="text-xs text-zinc-400 truncate">{user?.email}</p>
                    </div>
                    <div className="px-4 py-2 border-b border-white/10">
                        <p className="text-xs text-zinc-500">Plan</p>
                        <p className="text-sm text-white">{user?.plan_type || 'FREE'}</p>
                    </div>
                    <button
                        onClick={logout}
                        className="w-full flex items-center gap-2 px-4 py-2 text-sm text-red-400 hover:bg-red-500/10 transition-colors"
                    >
                        <LogOut size={14} />
                        Sign out
                    </button>
                </div>
            </div>
        </div>
    );
};

// Google icon SVG component
const GoogleIcon: React.FC = () => (
    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path
            d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
            fill="#4285F4"
        />
        <path
            d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
            fill="#34A853"
        />
        <path
            d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
            fill="#FBBC05"
        />
        <path
            d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
            fill="#EA4335"
        />
    </svg>
);

export default AuthButton;
