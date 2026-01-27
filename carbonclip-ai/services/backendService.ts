import { ViralClip } from "../types";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export const backendService = {
  /**
   * Generate viral clips from a YouTube URL
   */
  async generateClips(videoUrl: string): Promise<ViralClip[]> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/clips/generate`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          video_url: videoUrl,
        }),
      });

      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || "Failed to generate clips");
      }

      const data = await response.json();
      
      // Transform backend response to frontend ViralClip format
      const clips: ViralClip[] = data.clips.map((clip: any) => ({
        id: clip.id,
        title: clip.title,
        summary: clip.summary || clip.metadata?.description || "",
        viralScore: clip.viral_score || clip.metadata?.virality_score || 85,
        duration: clip.duration,
        durationSeconds: clip.duration_seconds,
        startTime: clip.start_time,
        endTime: clip.end_time,
        status: clip.status,
        thumbnailUrl: clip.thumbnail_url || `https://picsum.photos/seed/${clip.id}/400/600`,
        // Add full URL for video
        videoUrl: `${API_BASE_URL}${clip.video_url}`,
        transcript: [] // Will be populated if needed
      }));

      return clips;
      
    } catch (error) {
      console.error("Error generating clips:", error);
      throw error;
    }
  },

  /**
   * Get video file URL
   */
  getVideoUrl(filename: string): string {
    return `${API_BASE_URL}/api/clips/video/${filename}`;
  },

  /**
   * Health check
   */
  async healthCheck(): Promise<boolean> {
    try {
      const response = await fetch(`${API_BASE_URL}/api/clips/health`);
      return response.ok;
    } catch {
      return false;
    }
  },
};
