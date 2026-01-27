import React from 'react';
import { Loader2 } from 'lucide-react';

// --- AURA DESIGN SYSTEM COMPONENTS ---

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost' | 'danger' | 'glow';
  size?: 'sm' | 'md' | 'lg';
  icon?: React.ReactNode;
  isLoading?: boolean;
}

export const Button: React.FC<ButtonProps> = ({ 
  children, variant = 'primary', size = 'md', className = '', icon, isLoading, ...props 
}) => {
  
  const baseStyles = "relative inline-flex items-center justify-center font-medium transition-all duration-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-offset-[#09090b] disabled:opacity-50 disabled:cursor-not-allowed overflow-hidden";
  
  const sizes = {
    sm: "px-3 py-1.5 text-xs",
    md: "px-5 py-2.5 text-sm",
    lg: "px-6 py-3.5 text-base"
  };

  const variants = {
    primary: "bg-white text-black hover:bg-zinc-200 focus:ring-white",
    secondary: "bg-zinc-800 text-zinc-100 border border-white/10 hover:bg-zinc-700 hover:border-white/20 focus:ring-zinc-600",
    ghost: "bg-transparent text-zinc-400 hover:text-white hover:bg-white/5",
    danger: "bg-red-500/10 text-red-400 border border-red-500/20 hover:bg-red-500/20 focus:ring-red-500",
    glow: "bg-gradient-primary text-white shadow-glow shadow-primary-glow hover:brightness-110 border border-white/20"
  };

  return (
    <button className={`${baseStyles} ${sizes[size]} ${variants[variant]} ${className}`} {...props}>
      <span className="flex items-center gap-2 relative z-10">
        {isLoading && <Loader2 className="animate-spin h-4 w-4" />}
        {children}
        {icon && <span className="ml-1 opacity-80">{icon}</span>}
      </span>
    </button>
  );
};

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  startIcon?: React.ReactNode;
}

export const Input: React.FC<InputProps> = ({ label, error, startIcon, className = '', ...props }) => {
  return (
    <div className="flex flex-col w-full font-sans space-y-1.5">
      {label && <label className="text-xs font-medium text-zinc-400 ml-1">{label}</label>}
      <div className="relative group">
        {startIcon && (
          <div className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500 group-focus-within:text-zinc-300 transition-colors">
            {startIcon}
          </div>
        )}
        <input 
          className={`w-full bg-zinc-900/50 text-zinc-100 border border-white/10 rounded-xl px-4 py-3 text-sm 
          placeholder-zinc-600 outline-none transition-all duration-200
          focus:border-primary/50 focus:ring-2 focus:ring-primary/20 focus:bg-zinc-900
          hover:border-white/20
          ${startIcon ? 'pl-10' : ''} ${className}`}
          {...props}
        />
      </div>
      {error && <span className="text-xs text-red-400 mt-1 ml-1">{error}</span>}
    </div>
  );
};

export const Badge: React.FC<{ variant?: 'success' | 'warning' | 'info' | 'neutral', children: React.ReactNode }> = ({ variant = 'neutral', children }) => {
  const styles = {
    success: "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
    warning: "bg-amber-500/10 text-amber-400 border-amber-500/20",
    info: "bg-blue-500/10 text-blue-400 border-blue-500/20",
    neutral: "bg-zinc-800 text-zinc-400 border-zinc-700",
  };
  
  return (
    <span className={`px-2.5 py-0.5 rounded-full text-[10px] uppercase tracking-wide font-bold border ${styles[variant]} flex items-center gap-1.5 w-fit`}>
       {children}
    </span>
  );
};

export const Card: React.FC<{ children: React.ReactNode, className?: string, hover?: boolean }> = ({ children, className = '', hover = false }) => {
  return (
    <div className={`
      glass-panel rounded-2xl overflow-hidden
      ${hover ? 'hover:border-white/20 transition-colors duration-300' : ''}
      ${className}
    `}>
      {children}
    </div>
  );
}