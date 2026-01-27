
export interface TranscriptSegment {
  id: string;
  start: number; // in seconds
  end: number; // in seconds
  text: string;
}

export interface TimelineItem {
  id: string;
  type: 'video' | 'audio';
  start: number;
  end: number;
  src?: string; // For thumbnail/audio source logic
  layer: number;
  title: string;
}

export interface Marker {
  id: string;
  time: number;
  color?: string;
}

export interface TimelineState {
  transcript: TranscriptSegment[];
  videoTracks: TimelineItem[];
  audioTracks: TimelineItem[];
  markers: Marker[];
}

export interface ViralClip {
  id: string;
  title: string;
  summary: string;
  viralScore: number; // 0 to 100
  duration: string;
  durationSeconds: number; // Added for timeline logic
  startTime: string;
  endTime: string;
  status: 'processing' | 'ready' | 'failed';
  thumbnailUrl: string;
  transcript?: TranscriptSegment[]; // Optional mock transcript
  hashtags: string[];
  filename: string;
}

export interface Project {
  id: string;
  name: string;
  originalSourceUrl: string;
  createdAt: Date;
  status: 'analyzing' | 'completed';
  clips: ViralClip[];
}

export enum AspectRatio {
  NINE_SIXTEEN = '9:16',
  SIXTEEN_NINE = '16:9',
  ONE_ONE = '1:1',
  FOUR_FIVE = '4:5',
}

export interface EditorState {
  currentClip: ViralClip | null;
  aspectRatio: AspectRatio;
  captionsEnabled: boolean;
  captionStyle: string;
}

export type JobStatus =
  | 'QUEUED'
  | 'DOWNLOADING'
  | 'DOWNLOADED'
  | 'TRANSCRIBING'
  | 'TRANSCRIBED'
  | 'ANALYZING'
  | 'ANALYZED'
  | 'CUTTING'
  | 'CUT_READY'
  | 'CAPTIONING'
  | 'COMPLETED'
  | 'FAILED';

export interface Job {
  id: string;
  youtube_url: string;
  status: JobStatus;
  created_at: string;
  current_stage?: string;
  progress?: number;
  error?: string;
  clips?: ViralClip[];
  analysis_data?: any;
  // Configuration
  clip_duration_min?: number;
  clip_duration_max?: number;
  caption_style?: string;
  aspect_ratio?: string;
}

// --- New Types for Video Config ---

export interface YouTubeInfo {
  title: string;
  thumbnail_url: string;
  duration: number; // in seconds
  uploader?: string;
  view_count?: number;
  upload_date?: string;
}

export interface DurationPreset {
  id: string;
  label: string;
  min_seconds: number;
  max_seconds: number;
}

export interface CaptionPreset {
  id: string;
  name: string;
  preview_url?: string;
}

export interface JobConfig {
  url: string;
  clip_duration_min?: number;
  clip_duration_max?: number;
  caption_style: string;
  aspect_ratio: string;
  // Premium features
  remove_silence: boolean;
  correct_transcript: boolean;
}

