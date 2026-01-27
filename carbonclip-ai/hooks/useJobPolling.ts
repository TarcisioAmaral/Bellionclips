import { useState, useEffect, useRef } from 'react';
import { api } from '../services/api';
import { Job, JobStatus } from '../types';

interface UseJobPollingResult {
    job: Job | null;
    loading: boolean;
    error: string | null;
    startPolling: (jobId: string) => void;
    stopPolling: (clearJob?: boolean) => void;
    resetState: () => void;
}

export const useJobPolling = (): UseJobPollingResult => {
    const [job, setJob] = useState<Job | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [pollingId, setPollingId] = useState<string | null>(null);
    const intervalRef = useRef<NodeJS.Timeout | null>(null);

    const fetchJobStatus = async (id: string) => {
        try {
            const response = await api.get(`/api/jobs/${id}`);
            // Assuming api.get returns the data directly or we need to parse it. 
            // Based on App.tsx usage: const data = await api.get('/api/health');
            // It seems api.get returns the response body.

            // Transform backend data to match frontend types
            const rawJob = response as any;
            const jobData: Job = {
                ...rawJob,
                clips: rawJob.clips?.map((clip: any) => ({
                    id: clip.id,
                    title: clip.title,
                    summary: clip.description || clip.summary || '',
                    viralScore: clip.viral_score || 85,
                    duration: clip.duration_seconds ?
                        `${Math.floor(clip.duration_seconds / 60)}:${Math.floor(clip.duration_seconds % 60).toString().padStart(2, '0')}`
                        : '0:00',
                    durationSeconds: Number(clip.duration_seconds) || 0,
                    startTime: clip.start_time || 0,
                    endTime: clip.end_time || 0,
                    status: 'ready', // Backend clips in job are ready
                    thumbnailUrl: clip.thumbnail_url || '',
                    hashtags: clip.hashtags ? (typeof clip.hashtags === 'string' ? clip.hashtags.split(' ') : clip.hashtags) : [],
                    filename: clip.filename,
                    transcript: clip.transcript || []
                })) || []
            };
            setJob(jobData);

            if (jobData.status === 'COMPLETED' || jobData.status === 'FAILED') {
                stopPolling();
            }

            if (jobData.error) {
                setError(jobData.error);
            }
        } catch (err) {
            console.error('Polling error:', err);
            setError(err instanceof Error ? err.message : 'Failed to poll job status');
            // Optionally stop polling on network error? 
            // Maybe keep trying for a bit? For now, let's keep trying.
        }
    };

    const startPolling = (id: string) => {
        setPollingId(id);
        setLoading(true);
        setError(null);
        setJob(null);

        // Initial fetch
        fetchJobStatus(id);

        // Start interval
        if (intervalRef.current) clearInterval(intervalRef.current);
        intervalRef.current = setInterval(() => {
            fetchJobStatus(id);
        }, 2000);
    };

    const stopPolling = (clearJob: boolean = false) => {
        if (intervalRef.current) {
            clearInterval(intervalRef.current);
            intervalRef.current = null;
        }
        setLoading(false);
        setPollingId(null);
        if (clearJob) {
            setJob(null);
            setError(null);
        }
    };

    const resetState = () => {
        stopPolling(true);
    };

    useEffect(() => {
        return () => {
            if (intervalRef.current) {
                clearInterval(intervalRef.current);
            }
        };
    }, []);

    return { job, loading, error, startPolling, stopPolling, resetState };
};
