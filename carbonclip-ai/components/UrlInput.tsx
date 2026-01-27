import React, { useState } from 'react';
import { Sparkles, ArrowRight, Youtube } from 'lucide-react';
import { Button, Input, Card } from './CarbonComponents';

interface UrlInputProps {
    onSubmit: (url: string) => void;
    isLoading: boolean;
    error?: string | null;
}

export const UrlInput: React.FC<UrlInputProps> = ({ onSubmit, isLoading, error }) => {
    const [url, setUrl] = useState('');
    const [validationError, setValidationError] = useState<string | null>(null);

    const handleSubmit = (e: React.FormEvent) => {
        e.preventDefault();
        setValidationError(null);

        if (!url.trim()) {
            setValidationError('Please enter a YouTube URL');
            return;
        }

        if (!url.includes('youtube.com') && !url.includes('youtu.be')) {
            setValidationError('Please enter a valid YouTube URL');
            return;
        }

        onSubmit(url);
    };

    return (
        <Card className="w-full max-w-2xl mx-auto p-8 bg-black/40 border border-white/10 shadow-2xl backdrop-blur-xl">
            <div className="text-center mb-8">
                <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-indigo-500/20 to-purple-600/20 mb-4 border border-white/5 shadow-inner">
                    <Sparkles className="text-indigo-400" size={32} />
                </div>
                <h2 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white via-zinc-200 to-zinc-400 mb-2">
                    Create Viral Clips
                </h2>
                <p className="text-zinc-400">
                    Paste a YouTube link below to magically generate short-form content.
                </p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
                <div className="relative">
                    <Input
                        placeholder="Paste YouTube URL here..."
                        value={url}
                        onChange={(e) => {
                            setUrl(e.target.value);
                            if (validationError) setValidationError(null);
                        }}
                        startIcon={<Youtube size={18} />}
                        error={validationError || (error as string)}
                        className="h-14 text-lg"
                        disabled={isLoading}
                    />
                    <div className="absolute right-2 top-2 bottom-2">
                        <Button
                            type="submit"
                            variant="glow"
                            size="md"
                            isLoading={isLoading}
                            disabled={isLoading}
                            className="h-full px-6"
                            icon={!isLoading && <ArrowRight size={18} />}
                        >
                            Generate
                        </Button>
                    </div>
                </div>
            </form>

            <div className="mt-6 flex items-center justify-center gap-6 text-xs text-zinc-500">
                <span className="flex items-center gap-1.5">
                    <div className="w-1.5 h-1.5 rounded-full bg-emerald-500"></div>
                    Auto-Captioning
                </span>
                <span className="flex items-center gap-1.5">
                    <div className="w-1.5 h-1.5 rounded-full bg-blue-500"></div>
                    Smart Cutting
                </span>
                <span className="flex items-center gap-1.5">
                    <div className="w-1.5 h-1.5 rounded-full bg-purple-500"></div>
                    Viral Curation
                </span>
            </div>
        </Card>
    );
};
