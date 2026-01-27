import React, { useState, useEffect, useRef } from 'react';
import { X, Download, Share2, Hash, Calendar, Clock, Play, Pause, Volume2, VolumeX, AlertCircle } from 'lucide-react';
import { ViralClip, TranscriptSegment } from '../types';
import { Button, Badge } from './CarbonComponents';

interface VideoPlayerModalProps {
    isOpen: boolean;
    onClose: () => void;
    clip: ViralClip | null;
}

export const VideoPlayerModal: React.FC<VideoPlayerModalProps> = ({ isOpen, onClose, clip }) => {
    const videoRef = useRef<HTMLVideoElement>(null);
    const [isPlaying, setIsPlaying] = useState(false);
    const [isLoading, setIsLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);

    console.log('[VideoPlayerModal] Clip Data:', clip);

    const [isMuted, setIsMuted] = useState(false);
    const [currentTime, setCurrentTime] = useState(0);
    const [duration, setDuration] = useState(0);
    const [activeSegmentIndex, setActiveSegmentIndex] = useState<number>(-1);

    // Close on Escape key
    useEffect(() => {
        const handleKeyDown = (e: KeyboardEvent) => {
            if (e.key === 'Escape') onClose();
            if (e.code === 'Space') {
                e.preventDefault();
                togglePlay();
            }
        };
        if (isOpen) window.addEventListener('keydown', handleKeyDown);
        return () => window.removeEventListener('keydown', handleKeyDown);
    }, [isOpen, onClose]);

    // Reset state when modal opens
    useEffect(() => {
        if (isOpen && videoRef.current) {
            setIsPlaying(false);
            setCurrentTime(0);
            setError(null);
            setIsLoading(true);
            videoRef.current.load(); // Force reload
        }
    }, [isOpen, clip]);

    // Track current time and active segment
    useEffect(() => {
        const video = videoRef.current;
        if (!video) return;

        const handleTimeUpdate = () => {
            setCurrentTime(video.currentTime);
            setIsLoading(false); // If time updates, it's playing/ready

            // Find active segment
            if (clip?.transcript) {
                const index = clip.transcript.findIndex(
                    seg => currentTime >= seg.start && currentTime < seg.end
                );
                setActiveSegmentIndex(index);
            }
        };

        const handleLoadedMetadata = () => {
            setDuration(video.duration);
            setIsLoading(false);
            // Attempt auto-play if desired, but safest to wait for user
        };

        const handleCanPlay = () => {
            setIsLoading(false);
            setError(null);
        };

        const handleError = (e: any) => {
            console.error("Video Error Event:", e);
            console.error("Video Error Details:", video.error);
            setIsLoading(false);
            setError(`Erro ao carregar vídeo: ${video.error?.message || "Erro desconhecido"}`);
        };

        const handleWaiting = () => setIsLoading(true);
        const handlePlaying = () => {
            setIsLoading(false);
            setIsPlaying(true);
        };
        const handlePause = () => setIsPlaying(false);

        video.addEventListener('timeupdate', handleTimeUpdate);
        video.addEventListener('loadedmetadata', handleLoadedMetadata);
        video.addEventListener('canplay', handleCanPlay);
        video.addEventListener('error', handleError);
        video.addEventListener('waiting', handleWaiting);
        video.addEventListener('playing', handlePlaying);
        video.addEventListener('pause', handlePause);

        return () => {
            video.removeEventListener('timeupdate', handleTimeUpdate);
            video.removeEventListener('loadedmetadata', handleLoadedMetadata);
            video.removeEventListener('canplay', handleCanPlay);
            video.removeEventListener('error', handleError);
            video.removeEventListener('waiting', handleWaiting);
            video.removeEventListener('playing', handlePlaying);
            video.removeEventListener('pause', handlePause);
        };
    }, [clip, currentTime]);

    const togglePlay = () => {
        if (videoRef.current && !error) {
            if (videoRef.current.paused) {
                const playPromise = videoRef.current.play();
                if (playPromise !== undefined) {
                    playPromise
                        .catch(err => {
                            console.error("Play failed:", err);
                            // Auto-play policy or other error
                        });
                }
            } else {
                videoRef.current.pause();
            }
        }
    };

    const toggleMute = () => {
        if (videoRef.current) {
            videoRef.current.muted = !videoRef.current.muted;
            setIsMuted(!isMuted);
        }
    };

    const seekTo = (time: number) => {
        if (videoRef.current) {
            videoRef.current.currentTime = time;
        }
    };

    const formatTime = (seconds: number) => {
        const mins = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    };

    if (!isOpen || !clip) return null;

    const downloadUrl = `http://localhost:8001/api/download/${clip.filename}`;
    const videoUrl = `http://localhost:8001/api/stream/${clip.filename}`;

    // Mock transcript if not available
    const transcript: TranscriptSegment[] = clip.transcript || [
        { id: 'seg-1', start: 0, end: 5, text: 'Transcrição não disponível para este clip.' },
    ];

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
            {/* Backdrop */}
            <div
                className="absolute inset-0 bg-black/95 backdrop-blur-xl transition-opacity duration-300"
                onClick={onClose}
            ></div>

            {/* Modal Content - 3 Column Layout */}
            <div className="relative w-full max-w-[95vw] h-[90vh] bg-[#09090b] border border-white/10 rounded-2xl shadow-2xl overflow-hidden flex animate-in fade-in zoom-in-95 duration-200">

                {/* Close Button */}
                <button
                    onClick={onClose}
                    className="absolute top-4 right-4 z-20 p-2 bg-black/50 hover:bg-white/10 text-white rounded-full backdrop-blur-sm transition-colors"
                >
                    <X size={20} />
                </button>

                {/* LEFT: Transcript Panel */}
                <div className="w-80 flex-shrink-0 flex flex-col border-r border-white/5 bg-zinc-950">
                    <div className="p-4 border-b border-white/5">
                        <h3 className="text-sm font-bold text-white uppercase tracking-wider">TRANSCRIÇÃO</h3>
                        <p className="text-xs text-zinc-500 mt-1">Clique para navegar</p>
                    </div>
                    <div className="flex-1 overflow-y-auto p-4 space-y-2">
                        {transcript.map((segment, index) => (
                            <div
                                key={segment.id}
                                onClick={() => seekTo(segment.start)}
                                className={`
                                    p-3 rounded-lg cursor-pointer transition-all duration-200 group
                                    ${activeSegmentIndex === index
                                        ? 'bg-indigo-500/20 border border-indigo-500/40 text-white'
                                        : 'bg-zinc-900/50 border border-transparent hover:bg-zinc-800 hover:border-white/10 text-zinc-400'
                                    }
                                `}
                            >
                                <div className="flex items-start gap-3">
                                    <span className={`
                                        text-[10px] font-mono px-1.5 py-0.5 rounded flex-shrink-0
                                        ${activeSegmentIndex === index ? 'bg-indigo-500 text-white' : 'bg-zinc-800 text-zinc-500'}
                                    `}>
                                        {formatTime(segment.start)}
                                    </span>
                                    <p className={`text-sm leading-relaxed ${activeSegmentIndex === index ? 'text-white' : 'text-zinc-400 group-hover:text-zinc-200'}`}>
                                        {segment.text}
                                    </p>
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* CENTER: Video Player */}
                <div className="flex-1 flex flex-col bg-black">
                    {/* Video Container */}
                    <div className="flex-1 relative flex items-center justify-center p-4" onClick={togglePlay}>

                        {error ? (
                            <div className="flex flex-col items-center justify-center text-red-500 gap-2 p-4 bg-red-500/10 rounded-xl border border-red-500/20">
                                <AlertCircle size={32} />
                                <p className="text-sm font-medium text-center">{error}</p>
                                <p className="text-xs text-zinc-500 font-mono mt-2">{videoUrl}</p>
                            </div>
                        ) : (
                            <div className="relative w-full h-full flex items-center justify-center">
                                <video
                                    ref={videoRef}
                                    className="max-w-full max-h-full object-contain shadow-2xl"
                                    playsInline
                                    preload="metadata"
                                    controls // ENABLE NATIVE CONTROLS FOR DEBUGGING
                                    onLoadStart={() => console.log('[Video] Load Start', videoUrl)}
                                    onLoadedMetadata={(e) => {
                                        console.log('[Video] Loaded Metadata', e.currentTarget.duration);
                                        setDuration(e.currentTarget.duration);
                                        setIsLoading(false);
                                    }}
                                    onLoadedData={() => console.log('[Video] Loaded Data')}
                                    onCanPlay={() => {
                                        console.log('[Video] Can Play');
                                        setIsLoading(false);
                                        setError(null);
                                    }}
                                    onWaiting={() => {
                                        console.log('[Video] Waiting...');
                                        setIsLoading(true);
                                    }}
                                    onPlaying={() => {
                                        console.log('[Video] Playing');
                                        setIsPlaying(true);
                                        setIsLoading(false);
                                    }}
                                    onPause={() => {
                                        console.log('[Video] Paused');
                                        setIsPlaying(false);
                                    }}
                                    onError={(e) => {
                                        console.error('[Video] Error:', e.currentTarget.error);
                                        setError(`Erro: ${e.currentTarget.error?.message || 'Desconhecido'}`);
                                        setIsLoading(false);
                                    }}
                                >
                                    <source src={videoUrl} type="video/mp4" />
                                    Seu navegador não suporta a tag de vídeo.
                                </video>

                                {/* DEBUG OVERLAY - REMOVE AFTER FIX */}
                                <div className="absolute top-0 left-0 bg-red-900/80 text-white p-2 text-xs font-mono z-50 pointer-events-none">
                                    <p>DEBUG INFO:</p>
                                    <p>URL: {videoUrl}</p>
                                    <p>Error: {error || 'None'}</p>
                                    <p>Loading: {isLoading ? 'Yes' : 'No'}</p>
                                    <p>Playing: {isPlaying ? 'Yes' : 'No'}</p>
                                    <p>Duration: {duration}</p>
                                </div>

                                {isLoading && (
                                    <div className="absolute inset-0 flex items-center justify-center bg-black/50 z-10 pointer-events-none">
                                        <div className="w-10 h-10 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin"></div>
                                    </div>
                                )}

                                {/* Play/Pause Overlay HIDDEN FOR DEBUGGING
                                {!isPlaying && !isLoading && (
                                    <div className="absolute inset-0 flex items-center justify-center bg-black/30 animate-in fade-in duration-200 pointer-events-none">
                                        <div className="w-20 h-20 rounded-full bg-white/10 backdrop-blur-md flex items-center justify-center border border-white/20 shadow-2xl">
                                            <Play size={36} className="text-white fill-white ml-1" />
                                        </div>
                                    </div>
                                )}
                                */}
                            </div>
                        )}

                    </div>

                    {/* Custom Controls */}
                    <div className="p-4 bg-zinc-900/80 backdrop-blur-sm border-t border-white/5">
                        {/* Progress Bar */}
                        <div className="mb-3 relative group">
                            <input
                                type="range"
                                min={0}
                                max={duration || 1}
                                value={currentTime}
                                onChange={(e) => seekTo(Number(e.target.value))}
                                className="w-full h-1.5 bg-zinc-700 rounded-full appearance-none cursor-pointer [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-3 [&::-webkit-slider-thumb]:h-3 [&::-webkit-slider-thumb]:bg-indigo-500 [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:shadow-lg hover:[&::-webkit-slider-thumb]:scale-125 transition-all"
                            />
                        </div>

                        {/* Controls */}
                        <div className="flex items-center justify-between">
                            <div className="flex items-center gap-3">
                                <button
                                    onClick={(e) => { e.stopPropagation(); togglePlay(); }}
                                    className="w-10 h-10 rounded-full bg-indigo-500 hover:bg-indigo-400 text-white flex items-center justify-center transition-colors"
                                >
                                    {isPlaying ? <Pause size={18} /> : <Play size={18} className="ml-0.5" />}
                                </button>
                                <button
                                    onClick={(e) => { e.stopPropagation(); toggleMute(); }}
                                    className="w-8 h-8 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-zinc-300 flex items-center justify-center transition-colors"
                                >
                                    {isMuted ? <VolumeX size={16} /> : <Volume2 size={16} />}
                                </button>
                                <span className="text-xs text-zinc-400 font-mono">
                                    {formatTime(currentTime)} / {formatTime(duration)}
                                </span>
                            </div>
                        </div>
                    </div>
                </div>

                {/* RIGHT: Metadata Sidebar */}
                <div className="w-80 flex-shrink-0 flex flex-col border-l border-white/5 bg-zinc-900/50 backdrop-blur-xl">
                    <div className="p-6 flex-1 overflow-y-auto">
                        <div className="space-y-6">

                            {/* Header */}
                            <div>
                                <p className="text-xs text-zinc-500 uppercase tracking-wider mb-1">Título</p>
                                <h2 className="text-xl font-bold text-white leading-tight">{clip.title}</h2>
                            </div>

                            {/* Description */}
                            <div className="space-y-2">
                                <p className="text-xs text-zinc-500 uppercase tracking-wider">Descrição</p>
                                <p className="text-sm text-zinc-300 leading-relaxed">
                                    {clip.summary || "Descrição não disponível."}
                                </p>
                            </div>

                            {/* Virality Score */}
                            <div className="space-y-2">
                                <p className="text-xs text-zinc-500 uppercase tracking-wider">Viral Score</p>
                                <div className="flex items-center gap-3">
                                    <div className="text-3xl font-black text-white">{clip.viralScore || 85}</div>
                                    <div className="flex-1 h-2 bg-zinc-800 rounded-full overflow-hidden">
                                        <div
                                            className="h-full bg-gradient-to-r from-indigo-500 to-purple-500"
                                            style={{ width: `${clip.viralScore || 85}%` }}
                                        ></div>
                                    </div>
                                </div>
                            </div>

                            {/* Stats */}
                            <div className="grid grid-cols-2 gap-3">
                                <div className="bg-zinc-800/50 rounded-lg p-3 border border-white/5">
                                    <p className="text-[10px] text-zinc-500 uppercase">Duração</p>
                                    <p className="text-sm font-bold text-white flex items-center gap-1.5 mt-1">
                                        <Clock size={12} />
                                        {formatTime(clip.durationSeconds || duration)}
                                    </p>
                                </div>
                                <div className="bg-zinc-800/50 rounded-lg p-3 border border-white/5">
                                    <p className="text-[10px] text-zinc-500 uppercase">Data</p>
                                    <p className="text-sm font-bold text-white flex items-center gap-1.5 mt-1">
                                        <Calendar size={12} />
                                        {new Date().toLocaleDateString('pt-BR')}
                                    </p>
                                </div>
                            </div>

                            {/* Hashtags */}
                            <div className="space-y-2">
                                <p className="text-xs text-zinc-500 uppercase tracking-wider">Hashtags</p>
                                <div className="flex flex-wrap gap-2">
                                    {(clip.hashtags || []).map((tag, i) => (
                                        <span key={i} className="text-xs text-indigo-300 bg-indigo-500/10 px-2 py-1 rounded-md flex items-center gap-1 border border-indigo-500/20">
                                            <Hash size={10} />
                                            {tag.replace('#', '')}
                                        </span>
                                    ))}
                                </div>
                            </div>

                        </div>
                    </div>

                    {/* Footer Actions */}
                    <div className="p-6 border-t border-white/5 bg-zinc-900 space-y-3">
                        <a href={downloadUrl} download className="block w-full">
                            <Button variant="glow" size="lg" className="w-full" icon={<Download size={18} />}>
                                Download Video
                            </Button>
                        </a>
                        <Button variant="secondary" size="md" className="w-full" icon={<Share2 size={16} />}>
                            Compartilhar
                        </Button>
                    </div>
                </div>

            </div>
        </div>
    );
};
