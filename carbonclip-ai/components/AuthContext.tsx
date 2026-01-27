import React, { createContext, useContext, useState, useEffect, useCallback, ReactNode } from 'react';

// User data from auth API
interface User {
    id: string;
    email: string;
    name: string;
    picture_url?: string;
    plan_type: string;
    credits_balance: number;
}

interface AuthContextType {
    user: User | null;
    isLoading: boolean;
    isAuthenticated: boolean;
    login: () => void;
    logout: () => Promise<void>;
    refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

// API base URL - adjust based on your backend
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8001';

interface AuthProviderProps {
    children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
    const [user, setUser] = useState<User | null>(null);
    const [isLoading, setIsLoading] = useState(true);

    // Check authentication status on mount
    const fetchUser = useCallback(async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/api/auth/me`, {
                credentials: 'include', // Include cookies
            });

            if (response.ok) {
                const userData = await response.json();
                setUser(userData);
            } else {
                setUser(null);
            }
        } catch (error) {
            console.error('Auth check failed:', error);
            setUser(null);
        } finally {
            setIsLoading(false);
        }
    }, []);

    useEffect(() => {
        // Check for auth success/error in URL params
        const params = new URLSearchParams(window.location.search);
        const authSuccess = params.get('auth_success');
        const authError = params.get('auth_error');

        if (authSuccess === 'true') {
            // Clean URL and fetch user
            window.history.replaceState({}, '', window.location.pathname);
        }

        if (authError) {
            console.error('Auth error:', authError);
            window.history.replaceState({}, '', window.location.pathname);
        }

        fetchUser();
    }, [fetchUser]);

    // Redirect to OAuth login
    const login = useCallback(() => {
        window.location.href = `${API_BASE_URL}/api/auth/login`;
    }, []);

    // Logout user
    const logout = useCallback(async () => {
        try {
            await fetch(`${API_BASE_URL}/api/auth/logout`, {
                method: 'POST',
                credentials: 'include',
            });
            setUser(null);
        } catch (error) {
            console.error('Logout failed:', error);
        }
    }, []);

    // Refresh user data
    const refreshUser = useCallback(async () => {
        await fetchUser();
    }, [fetchUser]);

    const value = {
        user,
        isLoading,
        isAuthenticated: !!user,
        login,
        logout,
        refreshUser,
    };

    return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

// Hook to use auth context
export const useAuth = (): AuthContextType => {
    const context = useContext(AuthContext);
    if (context === undefined) {
        throw new Error('useAuth must be used within an AuthProvider');
    }
    return context;
};

export default AuthContext;
