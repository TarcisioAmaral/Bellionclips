import React, { useState, useEffect } from 'react';
import { X, Clock, Settings, Sparkles, Play, Youtube, ChevronDown, Check, Monitor, Square, RectangleVertical, Zap, VolumeX, Type } from 'lucide-react';
import { Button, Card } from './CarbonComponents';

// Types
interface YouTubeInfo {
    title: string;
    thumbnail_url: string;
    duration: number;
    uploader?: string;
    view_count?: number;
}

interface DurationPreset {
    id: string;
    label: string;
    min_seconds: number;
    max_seconds: number;
}

interface CaptionPreset {
    id: string;
    name: string;
    preview_url?: string;
}

interface JobConfig {
    url: string;
    clip_duration_min?: number;
    clip_duration_max?: number;
    caption_style: string;
    aspect_ratio: string;
    // Premium features
    remove_silence: boolean;
    correct_transcript: boolean;
}

interface VideoConfigModalProps {
    isOpen: boolean;
    onClose: () => void;
    youtubeUrl: string;
    youtubeInfo: YouTubeInfo | null;
    isLoading: boolean;
    onSubmit: (config: JobConfig) => void;
}

// Duration presets matching backend
const DURATION_PRESETS: DurationPreset[] = [
    { id: "auto", label: "Auto (0m-3m)", min_seconds: 0, max_seconds: 180 },
    { id: "under30", label: "<30s", min_seconds: 0, max_seconds: 30 },
    { id: "30-59", label: "30s~59s", min_seconds: 30, max_seconds: 59 },
    { id: "60-89", label: "60s~89s", min_seconds: 60, max_seconds: 89 },
    { id: "90-180", label: "90s~3m", min_seconds: 90, max_seconds: 180 },
    { id: "180-300", label: "3m~5m", min_seconds: 180, max_seconds: 300 },
    { id: "300-600", label: "5m~10m", min_seconds: 300, max_seconds: 600 },
    { id: "600-900", label: "10m~15m", min_seconds: 600, max_seconds: 900 },
];

// Caption presets (matching backend)
const CAPTION_PRESETS: CaptionPreset[] = [
    { id: "karaoke", name: "Karaokê" },
    { id: "premium", name: "Premium (CapCut)" },
    { id: "standard", name: "Sem Legendas" },
];

// Aspect ratios
const ASPECT_RATIOS = [
    { id: "9:16", label: "9:16", description: "TikTok/Reels/Shorts", icon: RectangleVertical },
    { id: "16:9", label: "16:9", description: "YouTube", icon: Monitor },
    { id: "1:1", label: "1:1", description: "Instagram Feed", icon: Square },
    { id: "4:5", label: "4:5", description: "Instagram Portrait", icon: RectangleVertical },
];

// Format seconds to MM:SS
const formatDuration = (seconds: number): string => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, '0')}`;
};

// Format views
const formatViews = (views?: number): string => {
    if (!views) return '';
    if (views >= 1_000_000) return `${(views / 1_000_000).toFixed(1)}M`;
    if (views >= 1_000) return `${(views / 1_000).toFixed(1)}K`;
    return views.toString();
};

export const VideoConfigModal: React.FC<VideoConfigModalProps> = ({
    isOpen,
    onClose,
    youtubeUrl,
    youtubeInfo,
    isLoading,
    onSubmit
}) => {
    const [selectedDuration, setSelectedDuration] = useState<DurationPreset>(DURATION_PRESETS[0]);
    const [selectedCaption, setSelectedCaption] = useState<CaptionPreset>(CAPTION_PRESETS[0]);
    const [selectedAspectRatio, setSelectedAspectRatio] = useState<string>("9:16");
    const [showDurationDropdown, setShowDurationDropdown] = useState(false);
    // Premium features state
    const [removeSilence, setRemoveSilence] = useState(false);
    const [correctTranscript, setCorrectTranscript] = useState(false);

    // Close on Escape
    useEffect(() => {
        const handleKeyDown = (e: KeyboardEvent) => {
            if (e.key === 'Escape') onClose();
        };
        if (isOpen) window.addEventListener('keydown', handleKeyDown);
        return () => window.removeEventListener('keydown', handleKeyDown);
    }, [isOpen, onClose]);

    if (!isOpen) return null;

    const handleSubmit = () => {
        const config: JobConfig = {
            url: youtubeUrl,
            clip_duration_min: selectedDuration.min_seconds,
            clip_duration_max: selectedDuration.max_seconds,
            caption_style: selectedCaption.id,
            aspect_ratio: selectedAspectRatio,
            remove_silence: removeSilence,
            correct_transcript: correctTranscript
        };
        onSubmit(config);
    };

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
            {/* Backdrop */}
            <div
                className="absolute inset-0 bg-black/90 backdrop-blur-xl"
                onClick={onClose}
            ></div>

            {/* Modal */}
            <div className="relative w-full max-w-3xl bg-[#09090b] border border-white/10 rounded-3xl shadow-2xl overflow-hidden animate-in fade-in zoom-in-95 duration-200">

                {/* Close Button */}
                <button
                    onClick={onClose}
                    className="absolute top-4 right-4 z-10 p-2 bg-black/50 hover:bg-white/10 text-white/70 hover:text-white rounded-full transition-colors"
                >
                    <X size={20} />
                </button>

                {/* Header */}
                <div className="border-b border-white/5 bg-gradient-to-r from-indigo-500/5 to-purple-500/5 p-6">
                    <div className="flex items-center gap-3 mb-2">
                        <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center">
                            <Sparkles size={20} className="text-white" />
                        </div>
                        <h2 className="text-2xl font-bold text-white">Obter clipes em 1 clique</h2>
                    </div>
                </div>

                <div className="p-6 space-y-8">

                    {/* Video Preview Section */}
                    <div className="flex flex-col items-center">
                        {youtubeInfo?.thumbnail_url ? (
                            <div className="relative rounded-xl overflow-hidden border border-white/10 shadow-2xl group">
                                <img
                                    src={youtubeInfo.thumbnail_url}
                                    alt={youtubeInfo.title}
                                    className="w-80 h-auto object-cover"
                                />
                                <div className="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
                                    <div className="w-14 h-14 rounded-full bg-white/20 backdrop-blur-sm flex items-center justify-center">
                                        <Play size={24} className="text-white fill-white ml-1" />
                                    </div>
                                </div>
                                {/* Duration Badge */}
                                <div className="absolute bottom-2 right-2 bg-black/80 text-white text-xs font-bold px-2 py-1 rounded">
                                    {formatDuration(youtubeInfo.duration)}
                                </div>
                            </div>
                        ) : (
                            <div className="w-80 h-44 rounded-xl bg-zinc-900 border border-white/5 flex items-center justify-center">
                                <Youtube size={48} className="text-zinc-700" />
                            </div>
                        )}

                        {youtubeInfo && (
                            <div className="mt-4 text-center max-w-md">
                                <h3 className="text-lg font-semibold text-white line-clamp-2">{youtubeInfo.title}</h3>
                                <div className="flex items-center justify-center gap-3 mt-2 text-xs text-zinc-500">
                                    {youtubeInfo.uploader && <span>{youtubeInfo.uploader}</span>}
                                    {youtubeInfo.view_count && <span>• {formatViews(youtubeInfo.view_count)} views</span>}
                                </div>
                            </div>
                        )}

                        <p className="text-xs text-zinc-500 mt-4 text-center max-w-sm">
                            Usar vídeos que não são seus pode violar leis de direitos autorais. Ao continuar, você confirma que este é seu próprio conteúdo original.
                        </p>
                    </div>

                    {/* Configuration Tabs */}
                    <div className="space-y-6">

                        {/* Clip Duration */}
                        <div>
                            <div className="flex items-center gap-2 mb-3">
                                <Clock size={16} className="text-zinc-400" />
                                <span className="text-sm font-medium text-zinc-300">Duração do Clipe</span>
                            </div>

                            {/* Duration Dropdown */}
                            <div className="relative">
                                <button
                                    onClick={() => setShowDurationDropdown(!showDurationDropdown)}
                                    className="w-full flex items-center justify-between px-4 py-3 bg-zinc-900 border border-white/10 rounded-xl hover:border-indigo-500/50 transition-colors"
                                >
                                    <span className="text-white font-medium">{selectedDuration.label}</span>
                                    <ChevronDown size={18} className={`text-zinc-400 transition-transform ${showDurationDropdown ? 'rotate-180' : ''}`} />
                                </button>

                                {showDurationDropdown && (
                                    <div className="absolute top-full left-0 right-0 mt-2 bg-zinc-900 border border-white/10 rounded-xl overflow-hidden z-10 shadow-xl">
                                        {DURATION_PRESETS.map((preset) => (
                                            <button
                                                key={preset.id}
                                                onClick={() => {
                                                    setSelectedDuration(preset);
                                                    setShowDurationDropdown(false);
                                                }}
                                                className={`
                                                    w-full px-4 py-3 text-left hover:bg-white/5 transition-colors flex items-center justify-between
                                                    ${selectedDuration.id === preset.id ? 'bg-indigo-500/10 text-indigo-400' : 'text-zinc-300'}
                                                `}
                                            >
                                                <span>{preset.label}</span>
                                                {selectedDuration.id === preset.id && <Check size={16} />}
                                            </button>
                                        ))}
                                    </div>
                                )}
                            </div>
                        </div>

                        {/* Caption Style */}
                        <div>
                            <div className="flex items-center gap-2 mb-3">
                                <Settings size={16} className="text-zinc-400" />
                                <span className="text-sm font-medium text-zinc-300">Predefinições rápidas</span>
                            </div>

                            <div className="flex gap-3 overflow-x-auto pb-2">
                                {CAPTION_PRESETS.map((preset) => (
                                    <button
                                        key={preset.id}
                                        onClick={() => setSelectedCaption(preset)}
                                        className={`
                                            flex-shrink-0 px-6 py-4 rounded-xl border transition-all
                                            ${selectedCaption.id === preset.id
                                                ? 'bg-indigo-500/20 border-indigo-500/50 text-indigo-300'
                                                : 'bg-zinc-900 border-white/10 text-zinc-400 hover:border-white/20'
                                            }
                                        `}
                                    >
                                        <div className="text-center">
                                            <div className="w-20 h-12 bg-zinc-800 rounded-lg mb-2 flex items-center justify-center text-xs font-bold">
                                                <span className="text-green-400">CLIPPING</span>
                                            </div>
                                            <span className="text-xs font-medium">{preset.name}</span>
                                        </div>
                                    </button>
                                ))}
                            </div>
                        </div>

                        {/* Premium Features */}
                        <div>
                            <div className="flex items-center gap-2 mb-3">
                                <Zap size={16} className="text-yellow-400" />
                                <span className="text-sm font-medium text-zinc-300">Recursos Premium</span>
                            </div>

                            <div className="space-y-3">
                                {/* Remove Silence Toggle */}
                                <button
                                    onClick={() => setRemoveSilence(!removeSilence)}
                                    className={`
                                        w-full flex items-center justify-between px-4 py-3 rounded-xl border transition-all
                                        ${removeSilence
                                            ? 'bg-indigo-500/20 border-indigo-500/50'
                                            : 'bg-zinc-900 border-white/10 hover:border-white/20'
                                        }
                                    `}
                                >
                                    <div className="flex items-center gap-3">
                                        <VolumeX size={18} className={removeSilence ? 'text-indigo-400' : 'text-zinc-400'} />
                                        <div className="text-left">
                                            <span className={`text-sm font-medium ${removeSilence ? 'text-indigo-300' : 'text-zinc-300'}`}>
                                                Remover Silêncios
                                            </span>
                                            <p className="text-xs text-zinc-500">Remove pausas e silêncios dos clipes</p>
                                        </div>
                                    </div>
                                    <div className={`w-10 h-6 rounded-full transition-colors ${removeSilence ? 'bg-indigo-500' : 'bg-zinc-700'}`}>
                                        <div className={`w-5 h-5 mt-0.5 rounded-full bg-white shadow transition-transform ${removeSilence ? 'translate-x-4 ml-0.5' : 'translate-x-0.5'}`} />
                                    </div>
                                </button>

                                {/* Correct Transcript Toggle */}
                                <button
                                    onClick={() => setCorrectTranscript(!correctTranscript)}
                                    className={`
                                        w-full flex items-center justify-between px-4 py-3 rounded-xl border transition-all
                                        ${correctTranscript
                                            ? 'bg-indigo-500/20 border-indigo-500/50'
                                            : 'bg-zinc-900 border-white/10 hover:border-white/20'
                                        }
                                    `}
                                >
                                    <div className="flex items-center gap-3">
                                        <Type size={18} className={correctTranscript ? 'text-indigo-400' : 'text-zinc-400'} />
                                        <div className="text-left">
                                            <span className={`text-sm font-medium ${correctTranscript ? 'text-indigo-300' : 'text-zinc-300'}`}>
                                                Correção IA
                                            </span>
                                            <p className="text-xs text-zinc-500">Corrige ortografia das legendas com IA</p>
                                        </div>
                                    </div>
                                    <div className={`w-10 h-6 rounded-full transition-colors ${correctTranscript ? 'bg-indigo-500' : 'bg-zinc-700'}`}>
                                        <div className={`w-5 h-5 mt-0.5 rounded-full bg-white shadow transition-transform ${correctTranscript ? 'translate-x-4 ml-0.5' : 'translate-x-0.5'}`} />
                                    </div>
                                </button>
                            </div>
                        </div>

                        {/* Aspect Ratio */}
                        <div>
                            <div className="flex items-center gap-2 mb-3">
                                <Monitor size={16} className="text-zinc-400" />
                                <span className="text-sm font-medium text-zinc-300">Escolha a proporção</span>
                            </div>

                            <div className="flex gap-3">
                                {ASPECT_RATIOS.map((ratio) => {
                                    const Icon = ratio.icon;
                                    return (
                                        <button
                                            key={ratio.id}
                                            onClick={() => setSelectedAspectRatio(ratio.id)}
                                            className={`
                                                flex-1 flex flex-col items-center gap-2 px-4 py-4 rounded-xl border transition-all
                                                ${selectedAspectRatio === ratio.id
                                                    ? 'bg-indigo-500/20 border-indigo-500/50'
                                                    : 'bg-zinc-900 border-white/10 hover:border-white/20'
                                                }
                                            `}
                                        >
                                            <Icon size={24} className={selectedAspectRatio === ratio.id ? 'text-indigo-400' : 'text-zinc-400'} />
                                            <span className={`text-sm font-bold ${selectedAspectRatio === ratio.id ? 'text-indigo-300' : 'text-zinc-300'}`}>
                                                {ratio.label}
                                            </span>
                                            <span className="text-[10px] text-zinc-500">{ratio.description}</span>
                                        </button>
                                    );
                                })}
                            </div>
                        </div>

                    </div>
                </div>

                {/* Footer */}
                <div className="border-t border-white/5 bg-zinc-900/50 p-6">
                    <Button
                        onClick={handleSubmit}
                        variant="glow"
                        size="lg"
                        className="w-full"
                        isLoading={isLoading}
                        disabled={isLoading || !youtubeInfo}
                        icon={<Sparkles size={18} />}
                    >
                        Gerar Clipes Virais
                    </Button>
                </div>
            </div>
        </div>
    );
};
