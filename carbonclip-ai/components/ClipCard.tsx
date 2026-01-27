import React from 'react';
import { Play, Download, Clock, Hash } from 'lucide-react';
import { ViralClip } from '../types';
import { Card, Button, Badge } from './CarbonComponents';

interface ClipCardProps {
    clip: ViralClip;
    onClick: (clip: ViralClip) => void;
}

export const ClipCard: React.FC<ClipCardProps> = ({ clip, onClick }) => {
    // Format duration from seconds to MM:SS
    const formatDuration = (seconds: number) => {
        const mins = Math.floor(seconds / 60);
        const secs = Math.floor(seconds % 60);
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    };

    const handleDownload = (e: React.MouseEvent) => {
        e.stopPropagation();
        // The download logic is handled by the anchor tag attribute, 
        // but we might want to prevent the card click (modal open)
    };

    return (
        <div onClick={() => onClick(clip)} className="cursor-pointer group">
            <Card className="h-full flex flex-col bg-zinc-900/50 border border-white/5 hover:border-indigo-500/30 transition-all duration-300">
                {/* Thumbnail Section */}
                <div className="relative aspect-[9/16] w-full overflow-hidden bg-zinc-950">
                    {clip.thumbnailUrl ? (
                        <img
                            src={clip.thumbnailUrl}
                            alt={clip.title}
                            className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
                        />
                    ) : (
                        <video
                            src={`http://localhost:8001/api/stream/${clip.filename}`}
                            className="w-full h-full object-cover"
                            muted
                            loop
                            playsInline
                            onMouseOver={e => e.currentTarget.play()}
                            onMouseOut={e => {
                                e.currentTarget.pause();
                                e.currentTarget.currentTime = 0;
                            }}
                        />
                    )}

                    {/* Overlay */}
                    <div className="absolute inset-0 bg-black/20 group-hover:bg-black/40 transition-colors flex items-center justify-center opacity-0 group-hover:opacity-100 duration-300">
                        <div className="w-12 h-12 rounded-full bg-white/10 backdrop-blur-md flex items-center justify-center border border-white/20 shadow-xl transform scale-90 group-hover:scale-100 transition-transform">
                            <Play size={20} className="text-white fill-white ml-1" />
                        </div>
                    </div>

                    {/* Duration Badge */}
                    <div className="absolute bottom-2 right-2">
                        <div className="bg-black/60 backdrop-blur-sm text-white text-[10px] font-bold px-2 py-1 rounded-md flex items-center gap-1 border border-white/10">
                            <Clock size={10} />
                            {formatDuration(clip.durationSeconds)}
                        </div>
                    </div>
                </div>

                {/* Content Section */}
                <div className="p-4 flex flex-col flex-1 gap-3">
                    <div className="flex-1 space-y-1">
                        <h3 className="font-semibold text-zinc-100 leading-tight line-clamp-2 group-hover:text-indigo-400 transition-colors">
                            {clip.title}
                        </h3>
                        <p className="text-xs text-zinc-500 line-clamp-2">
                            {clip.summary}
                        </p>
                    </div>

                    {/* Hashtags */}
                    <div className="flex flex-wrap gap-1.5">
                        {clip.hashtags.slice(0, 3).map((tag, i) => (
                            <span key={i} className="text-[10px] text-zinc-400 bg-white/5 px-1.5 py-0.5 rounded flex items-center gap-0.5">
                                <Hash size={8} />
                                {tag.replace('#', '')}
                            </span>
                        ))}
                    </div>

                    {/* Actions */}
                    <div className="pt-2 mt-auto">
                        <a
                            href={`http://localhost:8001/api/stream/${clip.filename}`}
                            download
                            onClick={handleDownload}
                            className="w-full"
                        >
                            <Button
                                variant="secondary"
                                size="sm"
                                className="w-full text-xs"
                                icon={<Download size={14} />}
                            >
                                Download
                            </Button>
                        </a>
                    </div>
                </div>
            </Card>
        </div>
    );
};
