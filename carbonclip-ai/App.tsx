
import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  LayoutGrid,
  Video,
  CalendarDays,
  Settings,
  Plus,
  Search,
  Bell,
  Menu,
  Sparkles,
  Play,
  Pause,
  Scissors,
  Type,
  Smartphone,
  ChevronLeft,
  Download,
  Share2,
  Undo2,
  Redo2,
  Maximize2,
  Zap,
  Check,
  X,
  Instagram,
  Facebook,
  Linkedin,
  Youtube,
  FileCode,
  PenTool,
  Film,
  MonitorPlay,
  Crop,
  RectangleHorizontal,
  RectangleVertical,
  Square,
  AlignLeft,
  AlignCenter,
  AlignRight,
  Move,
  Trash2,
  Bookmark,
  Mic,
  Magnet,
  Link2,
  ZoomIn,
  ZoomOut,
  MousePointer2,
  Split,
  PanelLeftClose,
  PanelRightClose,
  User,
  CreditCard,
  Globe,
  Users,
  Image,
  FileText,
  LogOut,
  ChevronUp,
  AlertCircle,
  History,
  TrendingUp,
  Wand2,
  ScanFace,
  BarChart3,
  ArrowRight
} from 'lucide-react';
import { Button, Input, Badge, Card } from './components/CarbonComponents';
import { UrlInput } from './components/UrlInput';
import { ClipCard } from './components/ClipCard';
import { VideoPlayerModal } from './components/VideoPlayerModal';
import { VideoConfigModal } from './components/VideoConfigModal';
import { PipelineTracker } from './components/PipelineTracker';
import { NoCreditsModal } from './components/NoCreditsModal';
import { useJobPolling } from './hooks/useJobPolling';
import { backendService } from './services/backendService';
import { api } from './services/api';
import { Project, ViralClip, AspectRatio, TranscriptSegment, TimelineItem, TimelineState, Marker, YouTubeInfo, JobConfig } from './types';
import { AuthButton } from './components/AuthButton';

// Mock Data for Calendar
const CALENDAR_DAYS = Array.from({ length: 35 }, (_, i) => i + 1);

// Mock Data for Credit History
const CREDIT_HISTORY_MOCK = [
  { id: 1, date: "15 de nov. de 2025, 17:42", title: "Como prever o futuro (com alta taxa de acerto)", plan: "ClipBasic", amount: 21 },
  { id: 2, date: "14 de nov. de 2025, 10:15", title: "O Segredo da Produtividade em 2025", plan: "ClipBasic", amount: 15 },
  { id: 3, date: "12 de nov. de 2025, 08:30", title: "Podcast #42 - Inteligência Artificial", plan: "ClipBasic", amount: 45 },
  { id: 4, date: "08 de nov. de 2025, 14:20", title: "Tutorial React 19: Novas Features", plan: "ClipBasic", amount: 12 },
  { id: 5, date: "05 de nov. de 2025, 19:00", title: "Vlog de Viagem: Japão Dia 1", plan: "ClipBasic", amount: 30 },
  { id: 6, date: "01 de nov. de 2025, 09:00", title: "Renovação Mensal de Créditos", plan: "Sistema", amount: -60, isRefill: true },
];

// Mock Transcript Data Generator
const generateMockTranscript = (duration: number): TranscriptSegment[] => {
  const segments = [];
  let currentTime = 0;
  let count = 0;
  const phrases = [
    "So, the most important thing about sales...",
    "Is that you have to believe in the process.",
    "Because the customer will always say no first.",
    "And that is where the real game actually begins.",
    "You have to listen to what they aren't saying.",
    "Look at their body language, it tells the truth.",
    "If you master this skill, you become unstoppable.",
    "It's not about manipulation, it's about empathy.",
    "Understanding their pain is the key to closing.",
    "Once you solve their problem, the sale happens."
  ];

  while (currentTime < duration) {
    const segDuration = 2 + Math.random() * 3; // 2 to 5 seconds
    segments.push({
      id: `seg-${count}`,
      start: currentTime,
      end: Math.min(currentTime + segDuration, duration),
      text: phrases[count % phrases.length]
    });
    currentTime += segDuration;
    count++;
  }
  return segments;
};

// --- INITIAL MOCK TRACKS GENERATOR ---
const generateInitialTracks = (clip: ViralClip): { video: TimelineItem[], audio: TimelineItem[] } => {
  // Split video into a few mock clips
  const videoTracks: TimelineItem[] = [];
  const segmentDuration = clip.durationSeconds / 6;

  for (let i = 0; i < 6; i++) {
    videoTracks.push({
      id: `vid-${i}`,
      type: 'video',
      start: i * segmentDuration,
      end: (i + 1) * segmentDuration,
      layer: 0,
      title: `clip_0${i + 1}.mp4`,
      src: clip.thumbnailUrl
    });
  }

  // One long audio track
  const audioTracks: TimelineItem[] = [{
    id: 'audio-1',
    type: 'audio',
    start: 0,
    end: clip.durationSeconds,
    layer: 0,
    title: 'Background Music.mp3'
  }];

  return { video: videoTracks, audio: audioTracks };
};

export default function App() {
  const [activeTab, setActiveTab] = useState<'home' | 'projects' | 'editor' | 'calendar' | 'subscription' | 'credits'>('home');
  const [projects, setProjects] = useState<Project[]>([]);

  // Modal State
  const [selectedClip, setSelectedClip] = useState<ViralClip | null>(null);
  const [previewAspectRatio, setPreviewAspectRatio] = useState<AspectRatio>(AspectRatio.NINE_SIXTEEN);
  const [modalIsPlaying, setModalIsPlaying] = useState(false);
  const [modalCurrentTime, setModalCurrentTime] = useState(0);
  const modalVideoRef = useRef<HTMLVideoElement>(null);

  // Editor State
  const [activeClip, setActiveClip] = useState<ViralClip | null>(null);
  const [videoUrlInput, setVideoUrlInput] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  // --- JOB POLLING & MAGIC LINK STATE ---
  const [jobId, setJobId] = useState<string | null>(null);
  const { job, loading: pollingLoading, error: pollingError, startPolling, stopPolling, resetState } = useJobPolling();

  // Reset job state to allow new generation
  const resetJobState = useCallback(() => {
    setJobId(null);
    resetState(); // This clears the polling interval and the job state
    setIsAnalyzing(false);
    setPendingUrl('');
    setYoutubeInfo(null);
    setShowConfigModal(false);
  }, [resetState]);

  // --- VIDEO CONFIG MODAL STATE ---
  const [showConfigModal, setShowConfigModal] = useState(false);
  const [showNoCreditsModal, setShowNoCreditsModal] = useState(false);
  const [pendingUrl, setPendingUrl] = useState<string>('');
  const [youtubeInfo, setYoutubeInfo] = useState<YouTubeInfo | null>(null);
  const [isLoadingInfo, setIsLoadingInfo] = useState(false);

  // Step 1: User pastes URL -> Fetch YouTube info -> Show config modal
  const handleUrlSubmit = async (url: string) => {
    setIsLoadingInfo(true);
    setPendingUrl(url);
    try {
      const info = await api.get(`/api/youtube/info?url=${encodeURIComponent(url)}`);
      setYoutubeInfo(info as YouTubeInfo);
      setShowConfigModal(true);
    } catch (error) {
      console.error('Failed to fetch YouTube info:', error);
      // Still allow to proceed without preview
      setYoutubeInfo(null);
      setShowConfigModal(true);
    } finally {
      setIsLoadingInfo(false);
    }
  };

  // Step 2: User configures and submits -> Create job with config
  const handleConfigSubmit = async (config: JobConfig) => {
    setShowConfigModal(false);
    setIsAnalyzing(true);
    try {
      const response = await api.post('/api/jobs', config);
      setJobId(response.id);
      startPolling(response.id);
    } catch (error: any) {
      console.error('Failed to submit job:', error);

      // Check for 402 Payment Required (insufficient credits)
      if (error?.status === 402 || error?.message?.includes('402')) {
        setShowNoCreditsModal(true);
      } else {
        alert(`Erro ao criar job: ${error instanceof Error ? error.message : 'Erro desconhecido'}`);
      }
    } finally {
      setIsAnalyzing(false);
    }
  };

  // Legacy handler (kept for compatibility)
  const handleJobSubmit = async (url: string) => {
    handleUrlSubmit(url);
  };

  // Transform backend clip to frontend ViralClip format
  const transformClip = (backendClip: any): ViralClip => {
    const durationSeconds = backendClip.duration_seconds || 60;
    const minutes = Math.floor(durationSeconds / 60);
    const seconds = Math.floor(durationSeconds % 60);
    const durationStr = `${minutes}:${seconds.toString().padStart(2, '0')}`;

    const startTime = backendClip.start_time || 0;
    const endTime = backendClip.end_time || durationSeconds;
    const startMinutes = Math.floor(startTime / 60);
    const startSeconds = Math.floor(startTime % 60);
    const endMinutes = Math.floor(endTime / 60);
    const endSeconds = Math.floor(endTime % 60);

    console.log('[App.tsx] Transforming backend clip:', {
      id: backendClip.id,
      description: backendClip.description,
      title: backendClip.title
    });

    return {
      id: backendClip.id,
      title: backendClip.title || 'Untitled Clip',
      summary: backendClip.description || '',
      viralScore: backendClip.viral_score || 85,
      duration: durationStr,
      durationSeconds: durationSeconds,
      startTime: `${startMinutes}:${startSeconds.toString().padStart(2, '0')}`,
      endTime: `${endMinutes}:${endSeconds.toString().padStart(2, '0')}`,
      status: 'ready',
      thumbnailUrl: '', // Empty for now, will show placeholder
      hashtags: backendClip.hashtags ? backendClip.hashtags.split(' ').filter((h: string) => h) : [],
      filename: backendClip.filename || '',
      transcript: backendClip.transcript || []
    };
  };

  // Watch for job completion and transform clips
  useEffect(() => {
    if (job?.status === 'COMPLETED') {
      console.log('Job completed:', job);
      console.log('Clips count:', job.clips?.length || 0);
      job.clips?.forEach((clip: any, i: number) => {
        console.log(`Clip ${i + 1}:`, {
          id: clip.id,
          filename: clip.filename,
          title: clip.title,
          transcript_segments: clip.transcript?.length || 0,
          duration_seconds: clip.duration_seconds
        });
      });
      // Clips are already in the job object and will be rendered
    }
  }, [job]);

  // Profile & Settings State
  const [isProfileMenuOpen, setIsProfileMenuOpen] = useState(false);
  const [language, setLanguage] = useState<'pt-br' | 'en'>('pt-br');

  // Editor Internal State
  const [editorTool, setEditorTool] = useState<'layout' | 'captions' | 'ai-edit' | 'assets' | 'settings'>('layout');
  const [aspectRatio, setAspectRatio] = useState<AspectRatio>(AspectRatio.NINE_SIXTEEN);
  const [videoFit, setVideoFit] = useState<'cover' | 'contain'>('cover');
  const [captionStyle, setCaptionStyle] = useState<'bold' | 'classic' | 'term' | 'clean'>('bold');

  // --- TIMELINE STATE MANAGEMENT (Undo/Redo System) ---
  const [timelineState, setTimelineState] = useState<TimelineState>({
    transcript: [],
    videoTracks: [],
    audioTracks: [],
    markers: []
  });
  const [history, setHistory] = useState<TimelineState[]>([]);
  const [historyIndex, setHistoryIndex] = useState(-1);

  // Helper to push state to history
  const pushHistory = (newState: TimelineState) => {
    const newHistory = history.slice(0, historyIndex + 1);
    newHistory.push(newState);
    // Limit history size to 50
    if (newHistory.length > 50) newHistory.shift();

    setHistory(newHistory);
    setHistoryIndex(newHistory.length - 1);
    setTimelineState(newState);
  };

  const undo = () => {
    if (historyIndex > 0) {
      setHistoryIndex(historyIndex - 1);
      setTimelineState(history[historyIndex - 1]);
    }
  };

  const redo = () => {
    if (historyIndex < history.length - 1) {
      setHistoryIndex(historyIndex + 1);
      setTimelineState(history[historyIndex + 1]);
    }
  };

  // Timeline UI State
  const [timelineZoom, setTimelineZoom] = useState(50); // 1 to 100
  const [magnetEnabled, setMagnetEnabled] = useState(true);
  const [snappingEnabled, setSnappingEnabled] = useState(true);
  const [selectedItemId, setSelectedItemId] = useState<string | null>(null);
  const [selectedItemType, setSelectedItemType] = useState<'video' | 'audio' | 'transcript' | null>(null);

  // Interaction State
  const [isScrubbing, setIsScrubbing] = useState(false);
  const [resizingItem, setResizingItem] = useState<{ id: string, type: 'video' | 'audio' | 'transcript', edge: 'start' | 'end' } | null>(null);
  const timelineContainerRef = useRef<HTMLDivElement>(null);
  const profileMenuRef = useRef<HTMLDivElement>(null);

  // Playback State
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const playbackRef = useRef<number | null>(null);

  const handleTestConnection = async () => {
    try {
      const data = await api.get('/api/health');
      alert(`Backend Connected! Status: ${data.status}`);
    } catch (error) {
      alert(`Connection Failed: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  };

  const handleCreateProject = async () => {
    if (!videoUrlInput) return;
    setIsAnalyzing(true);

    try {
      // Call backend API to generate real clips
      const generatedClips = await backendService.generateClips(videoUrlInput);

      // Add transcript for each clip from backend response
      const processedClips = generatedClips.map(c => ({
        ...c,
        transcript: c.transcript || generateMockTranscript(c.durationSeconds)
      }));

      const newProject: Project = {
        id: `proj-${Date.now()}`,
        name: `Project ${projects.length + 1}: ${new URL(videoUrlInput).hostname}`,
        originalSourceUrl: videoUrlInput,
        createdAt: new Date(),
        status: 'completed',
        clips: processedClips
      };

      setProjects([newProject, ...projects]);
      setVideoUrlInput('');
      setActiveTab('projects');
    } catch (error) {
      console.error('Failed to create project:', error);
      alert(`Erro ao processar vídeo: ${error instanceof Error ? error.message : 'Erro desconhecido'}`);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleClipClick = (clip: ViralClip) => {
    console.log('Clip clicked:', clip);
    console.log('Clip transcript:', clip.transcript);
    console.log('Clip filename:', clip.filename);

    setSelectedClip(clip);
    setPreviewAspectRatio(AspectRatio.NINE_SIXTEEN); // Reset to default vertical on open
    setModalIsPlaying(false);
    setModalCurrentTime(0);
    // Only use mock transcript if real transcript is undefined or empty
    if (!clip.transcript || clip.transcript.length === 0) {
      console.warn('No transcript from backend, generating mock...');
      clip.transcript = generateMockTranscript(clip.durationSeconds);
    }
  };

  const handleEnterEditor = () => {
    if (selectedClip) {
      setActiveClip(selectedClip);

      const initialTranscript = selectedClip.transcript || generateMockTranscript(selectedClip.durationSeconds);
      const { video, audio } = generateInitialTracks(selectedClip);

      const initialState: TimelineState = {
        transcript: initialTranscript,
        videoTracks: video,
        audioTracks: audio,
        markers: []
      };

      setTimelineState(initialState);
      setHistory([initialState]);
      setHistoryIndex(0);

      setAspectRatio(previewAspectRatio); // Use the ratio selected in modal
      setEditorTool('captions'); // Start on captions usually
      setActiveTab('editor');
      setSelectedClip(null); // Close modal
    }
  };

  // --- MODAL PLAYBACK ENGINE ---
  const toggleModalPlay = () => {
    if (modalVideoRef.current) {
      if (modalVideoRef.current.paused) {
        modalVideoRef.current.play();
      } else {
        modalVideoRef.current.pause();
      }
    }
  };

  // Cleanup modal playback on close
  useEffect(() => {
    if (!selectedClip) {
      setModalIsPlaying(false);
      setModalCurrentTime(0);
    }
  }, [selectedClip]);


  // --- EDITOR PLAYBACK ENGINE ---
  const togglePlay = () => {
    if (isPlaying) {
      if (playbackRef.current) cancelAnimationFrame(playbackRef.current);
      setIsPlaying(false);
    } else {
      setIsPlaying(true);
      let lastTime = performance.now();

      const animate = (time: number) => {
        const delta = (time - lastTime) / 1000;
        lastTime = time;

        setCurrentTime(prev => {
          if (!activeClip) return 0;
          if (prev >= activeClip.durationSeconds) {
            setIsPlaying(false);
            return 0; // Loop or stop
          }
          return prev + delta;
        });

        playbackRef.current = requestAnimationFrame(animate);
      };
      playbackRef.current = requestAnimationFrame(animate);
    }
  };

  // --- SHORTCUTS & KEYBOARD EVENTS ---
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Only active in editor
      if (activeTab !== 'editor') return;

      const target = e.target as HTMLElement;
      const isInput = target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.isContentEditable;

      // Global Shortcuts (ignoring input focus for some)
      if (e.ctrlKey && e.key === 'z') {
        e.preventDefault();
        if (e.shiftKey) redo(); else undo();
        return;
      }

      if (e.ctrlKey && e.key === 'b') {
        e.preventDefault();
        handleSplit();
        return;
      }

      if (isInput) return; // Stop here if typing

      // Spacebar -> Toggle Play
      if (e.code === 'Space') {
        e.preventDefault();
        togglePlay();
      }

      // Deletions
      if (e.key === 'Delete' || e.key === 'Backspace') handleDelete();
      if (e.key.toLowerCase() === 'q') handleDeleteLeft();
      if (e.key.toLowerCase() === 'w') handleDeleteRight();
      if (e.key.toLowerCase() === 'm') handleAddMarker();

    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [activeTab, isPlaying, activeClip, historyIndex, history, selectedItemId, currentTime]);

  // Click outside to close profile menu
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (profileMenuRef.current && !profileMenuRef.current.contains(event.target as Node)) {
        setIsProfileMenuOpen(false);
      }
    };

    if (isProfileMenuOpen) {
      document.addEventListener('mousedown', handleClickOutside);
    }
    return () => {
      document.removeEventListener('mousedown', handleClickOutside);
    };
  }, [isProfileMenuOpen]);

  // --- TIMELINE EDITING LOGIC ---

  const handleDelete = () => {
    if (!selectedItemId) return;
    const newState = { ...timelineState };

    newState.transcript = newState.transcript.filter(t => t.id !== selectedItemId);
    newState.videoTracks = newState.videoTracks.filter(t => t.id !== selectedItemId);
    newState.audioTracks = newState.audioTracks.filter(t => t.id !== selectedItemId);
    newState.markers = newState.markers.filter(t => t.id !== selectedItemId); // If we could select markers

    pushHistory(newState);
    setSelectedItemId(null);
  };

  const handleSplit = () => {
    if (!selectedItemId || !selectedItemType) return;
    const newState = { ...timelineState };

    // Helper to split generic timeline items
    const splitCollection = (collection: any[], type: string) => {
      const index = collection.findIndex(i => i.id === selectedItemId);
      if (index === -1) return;

      const item = collection[index];
      // Check if current time is inside
      if (currentTime <= item.start || currentTime >= item.end) return;

      const oldEnd = item.end;
      const newId = `${type}-${Date.now()}`;

      // Update current item
      collection[index] = { ...item, end: currentTime };

      // Create new item
      const newItem = {
        ...item,
        id: newId,
        start: currentTime,
        end: oldEnd
      };

      collection.splice(index + 1, 0, newItem);
    };

    if (selectedItemType === 'video') splitCollection(newState.videoTracks, 'vid');
    if (selectedItemType === 'audio') splitCollection(newState.audioTracks, 'audio');
    if (selectedItemType === 'transcript') splitCollection(newState.transcript, 'seg');

    pushHistory(newState);
  };

  const handleDeleteLeft = () => {
    if (!selectedItemId || !selectedItemType) return;
    const newState = { ...timelineState };

    const trimLeft = (collection: any[]) => {
      const item = collection.find(i => i.id === selectedItemId);
      if (!item || currentTime <= item.start || currentTime >= item.end) return;
      item.start = currentTime;
    };

    if (selectedItemType === 'video') trimLeft(newState.videoTracks);
    if (selectedItemType === 'audio') trimLeft(newState.audioTracks);
    if (selectedItemType === 'transcript') trimLeft(newState.transcript);

    pushHistory(newState);
  };

  const handleDeleteRight = () => {
    if (!selectedItemId || !selectedItemType) return;
    const newState = { ...timelineState };

    const trimRight = (collection: any[]) => {
      const item = collection.find(i => i.id === selectedItemId);
      if (!item || currentTime <= item.start || currentTime >= item.end) return;
      item.end = currentTime;
    };

    if (selectedItemType === 'video') trimRight(newState.videoTracks);
    if (selectedItemType === 'audio') trimRight(newState.audioTracks);
    if (selectedItemType === 'transcript') trimRight(newState.transcript);

    pushHistory(newState);
  };

  const handleAddMarker = () => {
    const newState = { ...timelineState };
    newState.markers.push({
      id: `marker-${Date.now()}`,
      time: currentTime,
      color: 'purple'
    });
    pushHistory(newState);
  };


  // --- MOUSE INTERACTIONS (Scrubbing & Resizing) ---

  const handleTimelineMouseDown = (e: React.MouseEvent, action: 'scrub' | 'resize', itemId?: string, itemType?: 'video' | 'audio' | 'transcript', edge?: 'start' | 'end') => {
    e.stopPropagation();

    if (action === 'scrub') {
      setIsScrubbing(true);
      if (isPlaying) togglePlay();
      calculateScrubTime(e.clientX);
    } else if (action === 'resize' && itemId && itemType && edge) {
      setResizingItem({ id: itemId, type: itemType, edge });
    }
  };

  const calculateScrubTime = (clientX: number) => {
    if (!activeClip || !timelineContainerRef.current) return;
    const rect = timelineContainerRef.current.getBoundingClientRect();
    const scrollLeft = timelineContainerRef.current.scrollLeft;
    const x = clientX - rect.left + scrollLeft;
    const pxPerSecond = 20 + (timelineZoom * 2);
    const newTime = x / pxPerSecond;
    setCurrentTime(Math.max(0, Math.min(newTime, activeClip.durationSeconds)));
  };

  const calculateResize = (clientX: number) => {
    if (!resizingItem || !activeClip || !timelineContainerRef.current) return;

    const rect = timelineContainerRef.current.getBoundingClientRect();
    const scrollLeft = timelineContainerRef.current.scrollLeft;
    const x = clientX - rect.left + scrollLeft;
    const pxPerSecond = 20 + (timelineZoom * 2);
    const newTime = Math.max(0, x / pxPerSecond);

    // Create a temporary state copy without adding to history yet (perf)
    // We will only push to history on MouseUp
    const newState = { ...timelineState };
    let collection: any[] = [];

    if (resizingItem.type === 'video') collection = newState.videoTracks;
    else if (resizingItem.type === 'audio') collection = newState.audioTracks;
    else if (resizingItem.type === 'transcript') collection = newState.transcript;

    const item = collection.find(i => i.id === resizingItem.id);
    if (!item) return;

    if (resizingItem.edge === 'start') {
      // Prevent start from crossing end
      if (newTime < item.end - 0.1) {
        item.start = newTime;
      }
    } else {
      // Prevent end from crossing start
      if (newTime > item.start + 0.1) {
        item.end = newTime;
      }
    }

    setTimelineState(newState);
  };

  // Global Mouse Listeners
  useEffect(() => {
    const handleWindowMouseMove = (e: MouseEvent) => {
      if (isScrubbing) {
        e.preventDefault();
        calculateScrubTime(e.clientX);
      } else if (resizingItem) {
        e.preventDefault();
        calculateResize(e.clientX);
      }
    };

    const handleWindowMouseUp = () => {
      if (isScrubbing) {
        setIsScrubbing(false);
      }
      if (resizingItem) {
        // Commit changes to history on mouse up
        pushHistory(timelineState);
        setResizingItem(null);
      }
    };

    if (isScrubbing || resizingItem) {
      window.addEventListener('mousemove', handleWindowMouseMove);
      window.addEventListener('mouseup', handleWindowMouseUp);
    }

    return () => {
      window.removeEventListener('mousemove', handleWindowMouseMove);
      window.removeEventListener('mouseup', handleWindowMouseUp);
    };
  }, [isScrubbing, resizingItem, timelineZoom, activeClip, timelineState]); // Removed history dep to avoid loop

  const handleSelectItem = (e: React.MouseEvent, id: string, type: 'video' | 'audio' | 'transcript') => {
    e.stopPropagation();
    setSelectedItemId(id);
    setSelectedItemType(type);
  };

  const handleTranscriptUpdate = (id: string, newText: string) => {
    const newState = { ...timelineState };
    const idx = newState.transcript.findIndex(t => t.id === id);
    if (idx !== -1) {
      newState.transcript[idx].text = newText;
      setTimelineState(newState);
      // Debounce history push for text typing if needed, 
      // but for simplicity we won't push every character.
      // Ideally onBlur or debounce.
    }
  };

  // Helper to dynamically style the preview container based on aspect ratio
  const getPreviewStyle = (ratio: AspectRatio) => {
    switch (ratio) {
      case AspectRatio.ONE_ONE: return { aspectClass: 'aspect-square', widthClass: 'max-w-[450px]' };
      case AspectRatio.SIXTEEN_NINE: return { aspectClass: 'aspect-video', widthClass: 'max-w-full' };
      case AspectRatio.FOUR_FIVE: return { aspectClass: 'aspect-[4/5]', widthClass: 'max-w-[400px]' };
      case AspectRatio.NINE_SIXTEEN: default: return { aspectClass: 'aspect-[9/16]', widthClass: 'max-w-[340px]' };
    }
  };

  const currentSegment = timelineState.transcript.find(s => currentTime >= s.start && currentTime <= s.end);

  // Timeline Scale Calculation
  const pixelsPerSecond = 20 + (timelineZoom * 2);
  const totalTimelineWidth = activeClip ? activeClip.durationSeconds * pixelsPerSecond : 0;

  return (
    <div className="flex h-screen w-full overflow-hidden bg-background text-zinc-100 font-sans selection:bg-primary/30">

      {/* --- NEBULA BACKGROUND EFFECT --- */}
      <div className="fixed inset-0 z-0 pointer-events-none bg-[#050505]">
        {/* Large Ambient Orbs */}
        <div className="absolute top-[-10%] left-[20%] w-[50vw] h-[50vw] rounded-full bg-indigo-600/10 blur-[130px] animate-pulse"></div>
        <div className="absolute bottom-[-10%] right-[10%] w-[40vw] h-[40vw] rounded-full bg-purple-600/10 blur-[150px]"></div>
        <div className="absolute top-[40%] left-[-10%] w-[30vw] h-[30vw] rounded-full bg-rose-500/5 blur-[120px]"></div>
        {/* Grid Overlay */}
        <div className="absolute inset-0 bg-grid-pattern opacity-[0.15]"></div>
      </div>

      {/* Modern Glass Sidebar (Hidden in Editor) */}
      {activeTab !== 'editor' && (
        <aside className={`${sidebarOpen ? 'w-72' : 'w-20'} flex-shrink-0 z-20 transition-all duration-300 flex flex-col glass-panel border-r border-r-white/5 m-4 rounded-2xl mb-4 ml-4 h-[calc(100vh-2rem)] shadow-2xl`}>
          <div className="h-24 flex items-center px-6 border-b border-white/5">
            <div className="flex items-center gap-3 font-bold text-xl tracking-tight group">
              <div className="relative w-10 h-10 rounded-xl flex items-center justify-center overflow-hidden">
                <div className="absolute inset-0 bg-gradient-to-br from-indigo-500 to-purple-600 opacity-80 group-hover:opacity-100 transition-opacity"></div>
                <Zap className="text-white fill-white relative z-10" size={20} />
              </div>
              {sidebarOpen && <span className="text-2xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-white via-zinc-200 to-zinc-400">AuraClip</span>}
            </div>
          </div>

          <nav className="flex-1 py-6 px-3 space-y-1.5 overflow-y-auto">
            <SidebarItem icon={<LayoutGrid size={22} />} label="Home" isActive={activeTab === 'home'} expanded={sidebarOpen} onClick={() => setActiveTab('home')} />
            <SidebarItem icon={<Video size={22} />} label="Projects" isActive={activeTab === 'projects'} expanded={sidebarOpen} onClick={() => setActiveTab('projects')} />
            <SidebarItem icon={<CalendarDays size={22} />} label="Calendar" isActive={activeTab === 'calendar'} expanded={sidebarOpen} onClick={() => setActiveTab('calendar')} />
            <div className="h-px bg-white/5 my-2 mx-2"></div>
            <SidebarItem icon={<CreditCard size={22} />} label="Assinatura" isActive={activeTab === 'subscription'} expanded={sidebarOpen} onClick={() => setActiveTab('subscription')} />
          </nav>

          {/* --- USER PROFILE SECTION --- */}
          <div className="p-3 border-t border-white/5 relative" ref={profileMenuRef}>
            {isProfileMenuOpen && (
              <div className="absolute bottom-full left-3 w-64 bg-[#18181b]/95 backdrop-blur-xl border border-white/10 rounded-2xl shadow-2xl mb-2 overflow-hidden flex flex-col animate-in slide-in-from-bottom-2 duration-200 z-50">
                {/* Account Header */}
                <div className="p-4 border-b border-white/5 bg-white/5">
                  <h4 className="text-xs font-bold text-zinc-500 uppercase mb-3 tracking-wider">Contas</h4>
                  <div className="flex items-center gap-3 p-2.5 rounded-xl bg-zinc-800/50 cursor-pointer hover:bg-zinc-800 transition-colors border border-white/5">
                    <div className="w-9 h-9 rounded-full bg-gradient-to-br from-indigo-400 to-purple-500 flex items-center justify-center text-white font-bold text-sm shadow-inner">SA</div>
                    <div className="flex-1 min-w-0">
                      <div className="text-sm font-semibold text-white truncate">Simples Assim</div>
                      <div className="text-xs text-zinc-400 truncate">ag.simplesassim@gmail.com</div>
                    </div>
                    <div className="bg-emerald-500/20 p-1 rounded-full">
                      <Check size={12} className="text-emerald-400" strokeWidth={3} />
                    </div>
                  </div>
                </div>

                {/* Menu Items */}
                <div className="p-2 space-y-1">
                  <button onClick={() => { setActiveTab('subscription'); setIsProfileMenuOpen(false); }} className="w-full flex items-center gap-3 px-3 py-2.5 text-sm text-zinc-300 hover:text-white hover:bg-white/10 rounded-lg transition-colors text-left group">
                    <Users size={18} className="text-zinc-500 group-hover:text-indigo-400 transition-colors" />
                    <span className="flex-1 font-medium">Criar uma equipe</span>
                    <Badge variant="neutral">Pro</Badge>
                  </button>

                  <button className="w-full flex items-center gap-3 px-3 py-2.5 text-sm text-zinc-300 hover:text-white hover:bg-white/10 rounded-lg transition-colors text-left group">
                    <Type size={18} className="text-zinc-500 group-hover:text-purple-400 transition-colors" />
                    <span className="flex-1 font-medium">AuraClip Captions</span>
                    <span className="text-[10px] bg-zinc-800 text-zinc-400 px-1.5 py-0.5 rounded border border-white/5">Beta</span>
                  </button>

                  <button className="w-full flex items-center gap-3 px-3 py-2.5 text-sm text-zinc-300 hover:text-white hover:bg-white/10 rounded-lg transition-colors text-left group">
                    <Image size={18} className="text-zinc-500 group-hover:text-pink-400 transition-colors" />
                    <span className="flex-1 font-medium">Miniaturas</span>
                    <span className="text-[10px] bg-zinc-800 text-zinc-400 px-1.5 py-0.5 rounded border border-white/5">Novo</span>
                  </button>

                  <button onClick={() => { setActiveTab('credits'); setIsProfileMenuOpen(false); }} className="w-full flex items-center gap-3 px-3 py-2.5 text-sm text-zinc-300 hover:text-white hover:bg-white/10 rounded-lg transition-colors text-left group">
                    <History size={18} className="text-zinc-500 group-hover:text-amber-400 transition-colors" />
                    <span className="flex-1 font-medium">Histórico de créditos</span>
                  </button>

                  {/* Language Selector */}
                  <div className="px-3 py-2.5 flex items-center justify-between group hover:bg-white/5 rounded-lg transition-colors">
                    <div className="flex items-center gap-3">
                      <Globe size={18} className="text-zinc-500 group-hover:text-blue-400 transition-colors" />
                      <span className="text-sm font-medium text-zinc-300 group-hover:text-white">Idioma</span>
                    </div>
                    <div className="relative">
                      <select
                        value={language}
                        onChange={(e) => setLanguage(e.target.value as 'pt-br' | 'en')}
                        className="bg-zinc-900 border border-white/10 text-xs text-white rounded px-2 py-1 outline-none focus:border-indigo-500 appearance-none pr-6 cursor-pointer"
                      >
                        <option value="pt-br">Português</option>
                        <option value="en">English</option>
                      </select>
                      <ChevronUp size={10} className="absolute right-1.5 top-1/2 -translate-y-1/2 text-zinc-500 pointer-events-none rotate-180" />
                    </div>
                  </div>

                  <div className="h-px bg-white/5 my-1.5 mx-2"></div>

                  <button className="w-full flex items-center gap-3 px-3 py-2.5 text-sm text-red-400 hover:bg-red-500/10 rounded-lg transition-colors text-left font-medium">
                    <LogOut size={18} />
                    <span>Sair</span>
                  </button>

                </div>
              </div>
            )}

            <button
              onClick={() => setIsProfileMenuOpen(!isProfileMenuOpen)}
              className={`flex items-center gap-3 w-full p-2 rounded-xl transition-all border border-transparent ${isProfileMenuOpen ? 'bg-zinc-800 border-white/10' : 'hover:bg-white/5 hover:border-white/5'}`}
            >
              <div className="w-10 h-10 rounded-full bg-gradient-to-tr from-lime-400 to-emerald-600 text-white font-bold flex items-center justify-center shadow-lg ring-2 ring-black/50">
                S
              </div>
              {sidebarOpen && (
                <div className="flex-1 text-left">
                  <div className="text-sm font-bold text-zinc-100">Simples Assim</div>
                  <div className="text-[10px] text-zinc-400 flex items-center gap-1.5">
                    <div className="w-1.5 h-1.5 rounded-full bg-emerald-500 shadow-[0_0_8px_rgba(16,185,129,0.8)]"></div> Free Plan
                  </div>
                </div>
              )}
              {sidebarOpen && <ChevronUp size={14} className={`text-zinc-500 transition-transform ${isProfileMenuOpen ? 'rotate-180' : ''}`} />}
            </button>
          </div>
        </aside>
      )}

      {/* Main Content Area */}
      <main className={`flex-1 flex flex-col relative z-10 h-full overflow-hidden ${activeTab === 'editor' ? 'p-0' : ''}`}>

        {/* Transparent Header (Hidden in Editor) */}
        {activeTab !== 'editor' && (
          <header className="h-24 flex items-center justify-between px-10 shrink-0 z-30">
            <Button variant="ghost" size="sm" onClick={() => setSidebarOpen(!sidebarOpen)} className="text-zinc-400 hover:text-white">
              <Menu size={24} />
            </Button>

            <div className="flex items-center gap-6">
              {/* Auth Button - Sign in with Google */}
              <AuthButton showCredits={true} />
              <div className="w-10 h-10 rounded-full bg-zinc-900/60 border border-white/10 flex items-center justify-center hover:bg-white/10 cursor-pointer transition-colors backdrop-blur-md relative">
                <Bell size={20} className="text-zinc-400" />
                <div className="absolute top-2 right-2.5 w-2 h-2 bg-red-500 rounded-full border border-zinc-900"></div>
              </div>
              <Button variant="outline" size="sm" onClick={handleTestConnection} className="text-xs">
                Test Connection
              </Button>
            </div>
          </header>
        )}


        {/* Dynamic Content Container */}
        <div className={`flex-1 overflow-y-auto scrollbar-hide relative z-20 ${activeTab === 'editor' ? 'h-full flex flex-col' : 'px-10 pb-10'}`}>

          {/* --- HOME DASHBOARD (NEBULA DESIGN) --- */}
          {activeTab === 'home' && (
            <div className="max-w-6xl mx-auto pt-4 pb-20">

              {/* HERO SECTION */}
              <div className="text-center mb-20 space-y-8 relative">
                <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/5 border border-white/10 text-sm font-medium text-indigo-300 mb-4 animate-in fade-in slide-in-from-bottom-4 duration-700">
                  <Sparkles size={14} className="text-indigo-400" />
                  <span>AI-Powered Video Repurposing 2.0</span>
                </div>

                <h1 className="text-6xl md:text-8xl font-bold tracking-tight text-white leading-[1.1] animate-in fade-in slide-in-from-bottom-6 duration-700 delay-100">
                  Turn long videos into <br />
                  <span className="bg-clip-text text-transparent bg-gradient-to-r from-indigo-400 via-purple-400 to-pink-400 animate-pulse">viral shorts.</span>
                </h1>

                <p className="text-xl text-zinc-400 max-w-2xl mx-auto leading-relaxed animate-in fade-in slide-in-from-bottom-8 duration-700 delay-200">
                  AuraClip analyzes your content, identifies viral hooks, and generates edited vertical clips in seconds.
                </p>

                {/* INPUT CONSOLE OR TRACKER */}
                <div className={`relative mx-auto mt-12 group animate-in fade-in zoom-in-95 duration-700 delay-300 ${job?.status === 'COMPLETED' ? 'max-w-6xl' : 'max-w-4xl'}`}>
                  {job?.status === 'COMPLETED' ? (
                    <>
                      {/* Button to generate new video - shown above clips */}
                      <div className="flex justify-end mb-6">
                        <button
                          onClick={resetJobState}
                          className="flex items-center gap-2 px-5 py-2.5 bg-zinc-800 hover:bg-zinc-700 text-white rounded-xl transition-colors border border-white/10 hover:border-white/20"
                        >
                          <Plus size={18} />
                          <span className="font-medium">Novo Vídeo</span>
                        </button>
                      </div>
                      {job.clips && job.clips.length > 0 ? (
                        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 text-left">
                          {job.clips.map(clip => (
                            <ClipCard key={clip.id} clip={clip} onClick={handleClipClick} />
                          ))}
                        </div>
                      ) : (
                        <div className="text-center py-16 px-8 bg-zinc-900/50 border border-white/10 rounded-2xl">
                          <div className="text-6xl mb-4">🎬</div>
                          <h3 className="text-xl font-semibold text-white mb-2">Nenhum clipe encontrado</h3>
                          <p className="text-zinc-400 mb-6">Não foi possível identificar clipes virais neste vídeo com os parâmetros selecionados.</p>
                          <button
                            onClick={resetJobState}
                            className="px-6 py-3 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl transition-colors"
                          >
                            Tentar outro vídeo
                          </button>
                        </div>
                      )}
                    </>
                  ) : jobId ? (
                    <div className="space-y-4">
                      <PipelineTracker
                        currentStage={job?.current_stage || 'queued'}
                        status={job?.status || 'QUEUED'}
                        error={pollingError || job?.error}
                      />
                      {/* Cancel button during processing */}
                      <div className="flex justify-center">
                        <button
                          onClick={resetJobState}
                          className="flex items-center gap-2 px-5 py-2.5 text-zinc-400 hover:text-white hover:bg-zinc-800/50 rounded-xl transition-colors"
                        >
                          <X size={16} />
                          <span className="text-sm">Cancelar e voltar</span>
                        </button>
                      </div>
                    </div>
                  ) : (
                    <UrlInput
                      onSubmit={handleJobSubmit}
                      isLoading={isAnalyzing || isLoadingInfo}
                      error={pollingError}
                    />
                  )}
                </div>

                <div className="flex items-center justify-center gap-8 pt-6 opacity-60 grayscale hover:grayscale-0 transition-all duration-500 animate-in fade-in delay-500">
                  <span className="text-sm font-semibold text-zinc-500 uppercase tracking-widest">Trusted by 50k+ creators</span>
                </div>
              </div>

              {/* BENTO GRID FEATURES */}
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6 animate-in fade-in slide-in-from-bottom-10 duration-1000 delay-500">

                {/* Feature 1: AI Score */}
                <div className="md:col-span-2 relative group overflow-hidden rounded-3xl border border-white/10 bg-white/[0.02] hover:bg-white/[0.04] transition-colors p-8 backdrop-blur-sm">
                  <div className="absolute top-0 right-0 p-8 opacity-20 group-hover:opacity-40 transition-opacity">
                    <Sparkles size={120} className="text-indigo-500" />
                  </div>
                  <div className="relative z-10 flex flex-col h-full">
                    <div className="mb-6">
                      <div className="w-12 h-12 rounded-xl bg-indigo-500/10 border border-indigo-500/20 flex items-center justify-center mb-4">
                        <TrendingUp className="text-indigo-400" />
                      </div>
                      <h3 className="text-2xl font-bold text-white mb-2">AI Virality Score™</h3>
                      <p className="text-zinc-400 max-w-sm">Our AI analyzes millions of data points to predict which parts of your video will go viral before you even post.</p>
                    </div>

                    {/* Visual Graphic */}
                    <div className="mt-auto bg-zinc-900/50 rounded-xl border border-white/5 p-4 flex items-center gap-4 max-w-md">
                      <div className="flex-1 h-2 bg-zinc-800 rounded-full overflow-hidden">
                        <div className="h-full bg-gradient-to-r from-indigo-500 to-purple-500 w-[92%] shadow-[0_0_10px_rgba(99,102,241,0.5)]"></div>
                      </div>
                      <span className="text-xl font-bold text-white">92<span className="text-sm text-zinc-500 ml-1">/100</span></span>
                    </div>
                  </div>
                </div>

                {/* Feature 2: Face Tracking */}
                <div className="relative group overflow-hidden rounded-3xl border border-white/10 bg-white/[0.02] hover:bg-white/[0.04] transition-colors p-8 backdrop-blur-sm flex flex-col">
                  <div className="w-12 h-12 rounded-xl bg-pink-500/10 border border-pink-500/20 flex items-center justify-center mb-4">
                    <ScanFace className="text-pink-400" />
                  </div>
                  <h3 className="text-xl font-bold text-white mb-2">Active Speaker</h3>
                  <p className="text-zinc-400 text-sm mb-6">Auto-crops to keep the speaker in focus.</p>

                  <div className="mt-auto relative w-full aspect-square bg-zinc-800 rounded-xl overflow-hidden border border-white/10">
                    <img src="https://picsum.photos/seed/face/300/300" className="w-full h-full object-cover opacity-60 grayscale group-hover:grayscale-0 transition-all duration-500" />
                    <div className="absolute inset-0 flex items-center justify-center">
                      <div className="w-1/2 h-1/2 border-2 border-pink-500 rounded-lg shadow-[0_0_20px_rgba(236,72,153,0.4)] relative">
                        <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-pink-500 text-[8px] font-bold text-white px-1.5 py-0.5 rounded">DETECTED</div>
                      </div>
                    </div>
                  </div>
                </div>

                {/* Feature 3: Auto Captions */}
                <div className="relative group overflow-hidden rounded-3xl border border-white/10 bg-white/[0.02] hover:bg-white/[0.04] transition-colors p-8 backdrop-blur-sm flex flex-col">
                  <div className="w-12 h-12 rounded-xl bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center mb-4">
                    <Type className="text-emerald-400" />
                  </div>
                  <h3 className="text-xl font-bold text-white mb-2">Dynamic Captions</h3>
                  <p className="text-zinc-400 text-sm mb-6">97% accuracy with trendy styles.</p>

                  <div className="mt-auto bg-black/40 rounded-xl p-4 border border-white/5 space-y-2">
                    <div className="h-2 w-3/4 bg-zinc-700 rounded animate-pulse"></div>
                    <div className="h-4 w-full bg-emerald-500/20 border border-emerald-500/30 rounded flex items-center px-2">
                      <span className="text-[10px] font-bold text-emerald-400">viral potential found</span>
                    </div>
                    <div className="h-2 w-1/2 bg-zinc-700 rounded animate-pulse"></div>
                  </div>
                </div>

                {/* Feature 4: Speed */}
                <div className="md:col-span-2 relative group overflow-hidden rounded-3xl border border-white/10 bg-gradient-to-br from-indigo-900/20 to-purple-900/20 hover:from-indigo-900/30 hover:to-purple-900/30 transition-colors p-8 backdrop-blur-sm flex items-center justify-between">
                  <div>
                    <h3 className="text-2xl font-bold text-white mb-2">Ready to grow?</h3>
                    <p className="text-zinc-400 max-w-sm mb-6">Stop editing for hours. Start creating in seconds.</p>
                    <Button variant="secondary" className="rounded-full" icon={<ArrowRight size={16} />}>See pricing</Button>
                  </div>
                  <div className="hidden md:block relative">
                    <Wand2 size={140} className="text-white/5 rotate-12" />
                    <Zap size={60} className="text-yellow-400 absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 drop-shadow-[0_0_15px_rgba(250,204,21,0.5)]" fill="currentColor" />
                  </div>
                </div>
              </div>

            </div>
          )}

          {/* --- PROJECT LIST --- */}
          {activeTab === 'projects' && (
            <div className="max-w-7xl mx-auto pt-8">
              <div className="flex items-center justify-between mb-8">
                <div>
                  <h2 className="text-3xl font-bold tracking-tight mb-1 text-white">Library</h2>
                  <p className="text-zinc-400 text-sm">Manage your generated clips and projects.</p>
                </div>
                <div className="w-72 relative group">
                  <div className="absolute -inset-0.5 bg-gradient-to-r from-indigo-500 to-purple-500 rounded-xl opacity-0 group-hover:opacity-30 transition duration-500 blur"></div>
                  <Input startIcon={<Search size={16} />} placeholder="Search projects..." className="bg-zinc-900/80 backdrop-blur-xl border-white/10 relative" />
                </div>
              </div>
              {projects.length === 0 ? (
                <div className="border border-dashed border-white/10 rounded-3xl h-96 flex flex-col items-center justify-center text-zinc-500 bg-white/5 backdrop-blur-sm">
                  <Video size={48} className="mb-4 opacity-50" />
                  <p>No projects yet. Start by pasting a link on the dashboard.</p>
                </div>
              ) : (
                <div className="space-y-12">
                  {projects.map(project => (
                    <div key={project.id} className="space-y-4 animate-in slide-in-from-bottom-4 duration-500">
                      <div className="flex justify-between items-end border-b border-white/5 pb-2">
                        <div>
                          <h3 className="text-xl font-semibold text-white flex items-center gap-2">
                            {project.name}
                            <Badge variant="success">Completed</Badge>
                          </h3>
                          <span className="text-xs text-zinc-500 font-mono flex items-center gap-2 mt-1">
                            <CalendarDays size={12} /> {new Date(project.createdAt).toLocaleDateString()}
                          </span>
                        </div>
                      </div>
                      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-5 gap-6">
                        {project.clips.map(clip => (
                          <div key={clip.id} onClick={() => handleClipClick(clip)} className="group cursor-pointer">
                            <div className="relative aspect-[9/16] rounded-2xl overflow-hidden border border-white/10 bg-zinc-900 mb-3 shadow-lg transition-all duration-300 group-hover:border-indigo-500/50 group-hover:shadow-[0_0_30px_-5px_rgba(99,102,241,0.3)] group-hover:-translate-y-1">
                              <img src={clip.thumbnailUrl} alt={clip.title} className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-105" />
                              <div className="absolute top-3 right-3">
                                <div className="bg-black/60 backdrop-blur-md text-emerald-400 text-xs font-bold px-2.5 py-1 rounded-full border border-emerald-500/20 flex items-center gap-1 shadow-lg">
                                  <Zap size={10} fill="currentColor" />{clip.viralScore}
                                </div>
                              </div>
                              <div className="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center backdrop-blur-[2px]">
                                <div className="w-12 h-12 bg-white rounded-full flex items-center justify-center shadow-lg transform scale-50 group-hover:scale-100 transition-transform duration-300">
                                  <Play fill="black" className="ml-1" size={20} />
                                </div>
                              </div>
                            </div>
                            <h4 className="font-medium text-sm text-zinc-200 line-clamp-2 leading-snug group-hover:text-indigo-400 transition-colors">{clip.title}</h4>
                            <div className="flex items-center gap-2 mt-1 text-xs text-zinc-500">
                              <span>{clip.duration}</span>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* --- SUBSCRIPTION PAGE --- */}
          {activeTab === 'subscription' && (
            <div className="max-w-7xl mx-auto pt-8">
              <h2 className="text-3xl font-bold tracking-tight mb-8 text-white">Assinatura</h2>

              <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                {/* Plan Card */}
                <Card className="p-6 space-y-6 bg-zinc-900/40 backdrop-blur-xl border-white/10">
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="text-xl font-bold text-white">Plano Grátis</h3>
                      <div className="text-sm text-zinc-500 mt-1">ag.simplesassim@gmail.com</div>
                    </div>
                    <Badge variant="success">Ativo</Badge>
                  </div>

                  <div className="space-y-4">
                    <div className="space-y-2">
                      <div className="flex justify-between text-xs font-medium">
                        <span className="text-zinc-400">Saldo atual</span>
                        <span className="text-amber-400 flex items-center gap-1"><Zap size={10} fill="currentColor" /> 60</span>
                      </div>
                      <div className="h-1.5 w-full bg-zinc-800 rounded-full overflow-hidden">
                        <div className="h-full bg-amber-400 w-full shadow-[0_0_10px_rgba(251,191,36,0.5)]"></div>
                      </div>
                    </div>
                    <div className="space-y-2">
                      <div className="flex justify-between text-xs font-medium">
                        <span className="text-zinc-400">Créditos do próximo ciclo</span>
                        <span className="text-amber-400 flex items-center gap-1"><Zap size={10} fill="currentColor" /> 60</span>
                      </div>
                      <div className="h-1.5 w-full bg-zinc-800 rounded-full overflow-hidden">
                        <div className="h-full bg-zinc-600 w-full"></div>
                      </div>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4 text-xs text-zinc-500 border-t border-white/5 pt-4">
                    <div className="flex justify-between">
                      <span>Pacotes</span>
                      <span className="text-white">1</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Assentos</span>
                      <span className="text-white">1/1</span>
                    </div>
                    <div className="flex justify-between">
                      <span>Modelos de marca</span>
                      <span className="text-white">1/1</span>
                    </div>
                  </div>

                  <Button variant="glow" className="w-full justify-center">Upgrade</Button>
                </Card>

                {/* Features Card */}
                <Card className="p-6 flex flex-col bg-zinc-900/40 backdrop-blur-xl border-white/10">
                  <div className="flex justify-between items-center mb-6">
                    <h3 className="text-lg font-bold text-white">Recursos</h3>
                    <a href="#" className="text-xs text-indigo-400 hover:text-indigo-300 hover:underline">Comparar planos</a>
                  </div>

                  <div className="flex-1 space-y-3">
                    <FeatureItem text="60 créditos de processamento por mês" />
                    <FeatureItem text="Clipes renderizados em até 1080p" />
                    <FeatureItem text="Autoenquadrar" />
                    <FeatureItem text="Legendas IA com emoji e destaque de palavras-chave" />

                    <div className="h-px bg-white/5 my-3"></div>

                    <div className="flex items-start gap-3 text-xs text-zinc-400">
                      <AlertCircle size={14} className="text-zinc-500 mt-0.5" />
                      <span>Tem marca d'água</span>
                    </div>
                    <div className="flex items-start gap-3 text-xs text-zinc-400">
                      <AlertCircle size={14} className="text-zinc-500 mt-0.5" />
                      <span>Sem edição</span>
                    </div>
                    <div className="flex items-start gap-3 text-xs text-zinc-400">
                      <AlertCircle size={14} className="text-zinc-500 mt-0.5" />
                      <span>Após 3 dias, os clipes não poderão mais ser exportados</span>
                    </div>
                  </div>
                </Card>

                {/* Billing Card */}
                <Card className="p-6 bg-zinc-900/40 backdrop-blur-xl border-white/10">
                  <h3 className="text-lg font-bold text-white mb-6">Faturamento e pagamento</h3>

                  <div className="space-y-4 text-sm">
                    <div className="flex justify-between py-2 border-b border-white/5">
                      <span className="text-zinc-400">Próximo pagamento</span>
                      <span className="text-white font-mono">$0 / mês</span>
                    </div>
                    <div className="flex justify-between py-2 border-b border-white/5">
                      <span className="text-zinc-400">Período de renovação</span>
                      <span className="text-white">Mensal</span>
                    </div>
                    <div className="flex justify-between py-2 border-b border-white/5">
                      <span className="text-zinc-400">Data de renovação</span>
                      <span className="text-white">2 de nov. de 2025</span>
                    </div>
                  </div>

                  <div className="mt-8">
                    <h4 className="text-xs font-bold text-zinc-500 uppercase tracking-wider mb-4">Histórico de Faturas</h4>
                    <div className="text-center py-8 bg-zinc-900/50 rounded-lg border border-white/5 border-dashed">
                      <FileText size={24} className="text-zinc-600 mx-auto mb-2" />
                      <p className="text-xs text-zinc-500">Nenhuma fatura encontrada</p>
                    </div>
                  </div>
                </Card>
              </div>
            </div>
          )}

          {/* --- CREDIT HISTORY PAGE --- */}
          {activeTab === 'credits' && (
            <div className="max-w-7xl mx-auto pt-8">
              <h2 className="text-3xl font-bold tracking-tight mb-8 text-white">Histórico de uso de créditos</h2>
              <div className="border border-white/5 rounded-2xl overflow-hidden bg-zinc-900/30 backdrop-blur-xl">
                {CREDIT_HISTORY_MOCK.map((item) => (
                  <div key={item.id} className="flex items-center p-4 border-b border-white/5 last:border-0 hover:bg-white/[0.02] transition-colors group">
                    {/* Date Pill */}
                    <div className="bg-zinc-800/80 text-zinc-400 text-[11px] font-medium px-3 py-1.5 rounded-lg border border-white/5 whitespace-nowrap min-w-[150px] text-center">
                      {item.date}
                    </div>

                    {/* Title */}
                    <div className="flex-1 px-6 min-w-0">
                      <span className="text-sm text-zinc-300 font-medium truncate block group-hover:text-white transition-colors">
                        {item.title}
                      </span>
                    </div>

                    {/* Meta */}
                    <div className="flex items-center gap-6 shrink-0">
                      <span className="bg-zinc-800 text-zinc-500 text-[10px] font-bold px-2 py-1 rounded border border-white/5">
                        {item.plan}
                      </span>
                      <span className={`text-sm font-bold font-mono flex items-center gap-1 w-16 justify-end ${item.isRefill ? 'text-green-400' : 'text-amber-400'}`}>
                        {!item.isRefill && '-'} <Zap size={12} fill="currentColor" /> {Math.abs(item.amount)}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* --- EDITOR VIEW (FULL SCREEN) --- */}
          {activeTab === 'editor' && activeClip && (
            <div className="absolute inset-0 bg-[#09090b] z-50 flex flex-col">

              {/* 1. Header */}
              <div className="h-14 border-b border-white/5 flex items-center justify-between px-4 bg-zinc-900/80 backdrop-blur-md shrink-0">
                <div className="flex items-center gap-4">
                  <Button variant="ghost" size="sm" onClick={() => setActiveTab('projects')} className="rounded-full w-8 h-8 p-0 hover:bg-white/10">
                    <ChevronLeft size={18} />
                  </Button>
                  <div className="flex flex-col">
                    <span className="text-sm font-semibold text-white tracking-wide truncate max-w-[200px]">{activeClip.title}</span>
                  </div>
                </div>

                <div className="flex items-center gap-3">
                  <span className="text-xs text-zinc-500 mr-2 flex items-center gap-1"><Check size={10} /> Saved</span>
                  <Button variant="secondary" size="sm" className="h-8">Save Draft</Button>
                  <Button variant="glow" size="sm" className="h-8 shadow-[0_0_15px_rgba(99,102,241,0.4)]" icon={<Download size={14} />}>Export</Button>
                </div>
              </div>

              {/* 2. Main Workspace */}
              <div className="flex-1 flex overflow-hidden">

                {/* 2a. Left Toolbar (Navigation) */}
                <div className="w-16 border-r border-white/5 bg-zinc-900/60 backdrop-blur-sm flex flex-col items-center py-4 gap-4 z-20">
                  <ToolButton icon={<Smartphone size={18} />} label="Layout" active={editorTool === 'layout'} onClick={() => setEditorTool('layout')} />
                  <ToolButton icon={<Type size={18} />} label="Text" active={editorTool === 'captions'} onClick={() => setEditorTool('captions')} />
                  <ToolButton icon={<Sparkles size={18} />} label="AI Edit" active={editorTool === 'ai-edit'} onClick={() => setEditorTool('ai-edit')} />
                  <ToolButton icon={<Share2 size={18} />} label="Assets" active={editorTool === 'assets'} onClick={() => setEditorTool('assets')} />
                  <ToolButton icon={<Settings size={18} />} label="Settings" active={editorTool === 'settings'} onClick={() => setEditorTool('settings')} />
                </div>

                {/* 2b. Center Canvas (Video Preview) */}
                <div className="flex-1 bg-[#050505] relative flex flex-col items-center justify-center p-8 overflow-hidden bg-grid-pattern [background-size:20px_20px] [background-position:center]">
                  <div className={`
                      bg-black rounded shadow-2xl relative overflow-hidden ring-1 ring-white/10 group transition-all duration-300
                      ${getPreviewStyle(aspectRatio).aspectClass} ${getPreviewStyle(aspectRatio).widthClass}
                   `}>
                    {/* Video Simulated Layer */}
                    <img
                      src={activeClip.thumbnailUrl}
                      className={`w-full h-full object-cover opacity-90 transition-all duration-500 ${videoFit === 'contain' ? 'object-contain bg-zinc-900' : 'object-cover'}`}
                      alt="Preview"
                    />

                    {/* Caption Overlay (Synced) */}
                    {currentSegment && (
                      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[90%] text-center pointer-events-none z-10">
                        {captionStyle === 'bold' && (
                          <>
                            <span className="bg-primary text-white font-black text-xl px-3 py-1 uppercase rotate-[-2deg] inline-block mb-3 shadow-[4px_4px_0px_rgba(0,0,0,0.5)]">
                              {currentSegment.text.split(' ').slice(0, 2).join(' ')}
                            </span>
                            <h2 className="text-white font-black text-3xl drop-shadow-[0_4px_4px_rgba(0,0,0,0.8)] uppercase italic leading-[1] stroke-black text-wrap">
                              {currentSegment.text.split(' ').slice(2).join(' ')}
                            </h2>
                          </>
                        )}
                        {captionStyle === 'classic' && (
                          <h2 className="text-white font-serif text-2xl drop-shadow-md bg-black/40 px-2 py-1 inline leading-relaxed">
                            {currentSegment.text}
                          </h2>
                        )}
                        {captionStyle === 'term' && (
                          <h2 className="text-green-400 font-mono text-xl bg-black/80 px-4 py-2 border border-green-500/30 rounded inline-block">
                            {'>'} {currentSegment.text}
                          </h2>
                        )}
                        {captionStyle === 'clean' && (
                          <h2 className="text-white font-sans font-medium text-lg bg-black/20 backdrop-blur-sm px-4 py-2 rounded-lg inline-block">
                            {currentSegment.text}
                          </h2>
                        )}
                      </div>
                    )}

                    {/* Play/Pause Overlay Control */}
                    <div
                      className="absolute inset-0 flex items-center justify-center cursor-pointer"
                      onClick={togglePlay}
                    >
                      {!isPlaying && (
                        <div className="w-16 h-16 bg-white/20 backdrop-blur-sm rounded-full flex items-center justify-center hover:scale-110 transition-transform shadow-[0_0_30px_rgba(0,0,0,0.5)]">
                          <Play size={32} fill="white" className="text-white ml-1" />
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Mini Player Controls */}
                  <div className="mt-6 flex items-center gap-4 px-6 py-2 bg-zinc-900/80 backdrop-blur-md rounded-full border border-white/10 shadow-lg">
                    <button onClick={togglePlay} className="hover:text-white text-zinc-400 transition-colors">
                      {isPlaying ? <Pause size={18} fill="currentColor" /> : <Play size={18} fill="currentColor" />}
                    </button>
                    <span className="font-mono text-xs text-zinc-400 w-24 text-center border-l border-white/5 pl-4 ml-2">
                      {Math.floor(currentTime / 60).toString().padStart(2, '0')}:{(Math.floor(currentTime) % 60).toString().padStart(2, '0')} / {activeClip.duration}
                    </span>
                  </div>
                </div>

                {/* 2c. Right Panel (Dynamic Tools) */}
                <div className="w-80 border-l border-white/5 bg-zinc-900/60 backdrop-blur-md overflow-y-auto z-20">

                  {/* === LAYOUT TOOL PANEL === */}
                  {editorTool === 'layout' && (
                    <div className="animate-in slide-in-from-right-4 duration-300">
                      <div className="p-6 border-b border-white/5">
                        <h3 className="text-xs font-bold text-zinc-500 uppercase tracking-wider mb-4">Video Dimensions</h3>
                        <div className="grid grid-cols-2 gap-3 mb-6">
                          <AspectRatioBtn
                            ratio="9:16"
                            label="Portrait"
                            active={aspectRatio === AspectRatio.NINE_SIXTEEN}
                            onClick={() => setAspectRatio(AspectRatio.NINE_SIXTEEN)}
                          />
                          <AspectRatioBtn
                            ratio="16:9"
                            label="Landscape"
                            active={aspectRatio === AspectRatio.SIXTEEN_NINE}
                            onClick={() => setAspectRatio(AspectRatio.SIXTEEN_NINE)}
                          />
                          <AspectRatioBtn
                            ratio="1:1"
                            label="Square"
                            active={aspectRatio === AspectRatio.ONE_ONE}
                            onClick={() => setAspectRatio(AspectRatio.ONE_ONE)}
                          />
                          <AspectRatioBtn
                            ratio="4:5"
                            label="Social"
                            active={aspectRatio === AspectRatio.FOUR_FIVE}
                            onClick={() => setAspectRatio(AspectRatio.FOUR_FIVE)}
                          />
                        </div>

                        <h3 className="text-xs font-bold text-zinc-500 uppercase tracking-wider mb-4">Fit Mode</h3>
                        <div className="bg-zinc-900 rounded-lg p-1 flex gap-1 border border-white/5">
                          <button
                            className={`flex-1 py-1.5 text-xs font-medium rounded-md transition-all ${videoFit === 'cover' ? 'bg-zinc-700 text-white' : 'text-zinc-500 hover:text-white'}`}
                            onClick={() => setVideoFit('cover')}
                          >
                            Fill
                          </button>
                          <button
                            className={`flex-1 py-1.5 text-xs font-medium rounded-md transition-all ${videoFit === 'contain' ? 'bg-zinc-700 text-white' : 'text-zinc-500 hover:text-white'}`}
                            onClick={() => setVideoFit('contain')}
                          >
                            Fit
                          </button>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* === CAPTIONS TOOL PANEL === */}
                  {editorTool === 'captions' && (
                    <div className="animate-in slide-in-from-right-4 duration-300">
                      <div className="p-6 border-b border-white/5">
                        <h3 className="text-xs font-bold text-zinc-500 uppercase tracking-wider mb-4">Caption Style</h3>
                        <div className="grid grid-cols-2 gap-3">
                          <div
                            onClick={() => setCaptionStyle('bold')}
                            className={`p-3 rounded-xl border cursor-pointer text-center relative overflow-hidden group transition-all ${captionStyle === 'bold' ? 'bg-zinc-800 border-primary shadow-lg' : 'bg-zinc-800/30 border-white/5 hover:border-white/20'}`}
                          >
                            <span className="text-sm font-black text-yellow-400 uppercase italic">Bold</span>
                          </div>
                          <div
                            onClick={() => setCaptionStyle('classic')}
                            className={`p-3 rounded-xl border cursor-pointer text-center relative overflow-hidden group transition-all ${captionStyle === 'classic' ? 'bg-zinc-800 border-primary shadow-lg' : 'bg-zinc-800/30 border-white/5 hover:border-white/20'}`}
                          >
                            <span className="text-sm font-serif text-white">Classic</span>
                          </div>
                          <div
                            onClick={() => setCaptionStyle('term')}
                            className={`p-3 rounded-xl border cursor-pointer text-center relative overflow-hidden group transition-all ${captionStyle === 'term' ? 'bg-zinc-800 border-primary shadow-lg' : 'bg-zinc-800/30 border-white/5 hover:border-white/20'}`}
                          >
                            <span className="text-sm font-mono text-green-400">Term</span>
                          </div>
                          <div
                            onClick={() => setCaptionStyle('clean')}
                            className={`p-3 rounded-xl border cursor-pointer text-center relative overflow-hidden group transition-all ${captionStyle === 'clean' ? 'bg-zinc-800 border-primary shadow-lg' : 'bg-zinc-800/30 border-white/5 hover:border-white/20'}`}
                          >
                            <span className="text-sm font-sans text-zinc-300">Clean</span>
                          </div>
                        </div>
                      </div>

                      <div className="p-6 pb-20">
                        <div className="flex justify-between items-center mb-4">
                          <h3 className="text-xs font-bold text-zinc-500 uppercase tracking-wider">Live Transcript</h3>
                          <Badge variant="success">Editable</Badge>
                        </div>

                        <div className="space-y-2">
                          {timelineState.transcript.map((segment) => {
                            const isActive = currentTime >= segment.start && currentTime <= segment.end;
                            return (
                              <div
                                key={segment.id}
                                className={`
                                  relative group rounded-lg transition-all duration-200 border
                                  ${isActive ? 'bg-zinc-800 border-primary/50 shadow-lg scale-[1.02] z-10' : 'bg-transparent border-transparent hover:bg-white/5'}
                                `}
                              >
                                <div
                                  className="absolute left-0 top-0 bottom-0 w-1 bg-primary rounded-l-lg transition-opacity duration-200"
                                  style={{ opacity: isActive ? 1 : 0 }}
                                ></div>

                                <div className="p-3 pl-4">
                                  <div className="flex justify-between mb-1 opacity-50 text-[10px] font-mono">
                                    <span
                                      className="cursor-pointer hover:text-white"
                                      onClick={() => setCurrentTime(segment.start)}
                                    >
                                      {Math.floor(segment.start / 60).toString().padStart(2, '0')}:{(segment.start % 60).toFixed(1).toString().padStart(4, '0')}
                                    </span>
                                  </div>
                                  <textarea
                                    value={segment.text}
                                    onChange={(e) => handleTranscriptUpdate(segment.id, e.target.value)}
                                    onClick={() => setCurrentTime(segment.start)}
                                    className={`
                                        w-full bg-transparent resize-none outline-none text-sm font-medium leading-relaxed
                                        ${isActive ? 'text-white' : 'text-zinc-400 group-hover:text-zinc-300'}
                                      `}
                                    rows={2}
                                  />
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Fallback for other tools */}
                  {(editorTool === 'ai-edit' || editorTool === 'assets' || editorTool === 'settings') && (
                    <div className="h-full flex flex-col items-center justify-center text-zinc-500 p-8 text-center">
                      <Sparkles size={32} className="mb-4 opacity-20" />
                      <h3 className="text-lg font-medium text-white mb-2">Coming Soon</h3>
                      <p className="text-sm">The {editorTool.replace('-', ' ')} tool is currently under development.</p>
                    </div>
                  )}

                </div>
              </div>

              {/* 3. CAPCUT-STYLE TIMELINE PANEL */}
              <div className="h-64 border-t border-white/5 bg-[#121214] relative flex flex-col z-30 shrink-0 shadow-2xl">

                {/* A. Advanced Timeline Toolbar */}
                <div className="h-10 bg-[#0e0e10] border-b border-white/5 flex items-center justify-between px-3 select-none">

                  {/* Left Controls */}
                  <div className="flex items-center gap-1">
                    <TimelineToolbarButton icon={<Undo2 size={16} />} tooltip="Undo (Ctrl+Z)" onClick={undo} />
                    <TimelineToolbarButton icon={<Redo2 size={16} />} tooltip="Redo (Ctrl+Shift+Z)" onClick={redo} />
                    <div className="w-[1px] h-4 bg-white/10 mx-2"></div>
                    <TimelineToolbarButton icon={<Scissors size={16} />} tooltip="Split (Ctrl+B)" onClick={handleSplit} />
                    <TimelineToolbarButton icon={<PanelLeftClose size={16} />} tooltip="Delete Left (Q)" onClick={handleDeleteLeft} />
                    <TimelineToolbarButton icon={<PanelRightClose size={16} />} tooltip="Delete Right (W)" onClick={handleDeleteRight} />
                    <TimelineToolbarButton icon={<Trash2 size={16} className="text-red-400" />} tooltip="Delete (Backspace/Del)" onClick={handleDelete} />
                    <div className="w-[1px] h-4 bg-white/10 mx-2"></div>
                    <TimelineToolbarButton icon={<Bookmark size={16} className="text-amber-400" />} tooltip="Add Marker (M)" onClick={handleAddMarker} />
                  </div>

                  {/* Right Controls */}
                  <div className="flex items-center gap-3">
                    <div className="w-[1px] h-4 bg-white/10"></div>
                    <TimelineToolbarButton
                      icon={<Magnet size={16} className={magnetEnabled ? 'text-primary' : ''} />}
                      tooltip="Magnet (P)"
                      active={magnetEnabled}
                      onClick={() => setMagnetEnabled(!magnetEnabled)}
                    />
                    <TimelineToolbarButton
                      icon={<Link2 size={16} className={snappingEnabled ? 'text-primary' : ''} />}
                      tooltip="Auto-Snap (N)"
                      active={snappingEnabled}
                      onClick={() => setSnappingEnabled(!snappingEnabled)}
                    />

                    <div className="flex items-center gap-2 ml-2 bg-zinc-900 px-2 py-1 rounded border border-white/5">
                      <ZoomOut size={14} className="text-zinc-500 cursor-pointer hover:text-white" onClick={() => setTimelineZoom(Math.max(1, timelineZoom - 10))} />
                      <input
                        type="range"
                        min="1"
                        max="100"
                        value={timelineZoom}
                        onChange={(e) => setTimelineZoom(Number(e.target.value))}
                        className="w-24 h-1 bg-zinc-700 rounded-lg appearance-none cursor-pointer accent-primary"
                      />
                      <ZoomIn size={14} className="text-zinc-500 cursor-pointer hover:text-white" onClick={() => setTimelineZoom(Math.min(100, timelineZoom + 10))} />
                    </div>
                  </div>
                </div>

                {/* B. Tracks Area */}
                <div
                  className="flex-1 overflow-x-auto overflow-y-hidden relative bg-[#121214]"
                  ref={timelineContainerRef}
                  style={{ cursor: isScrubbing ? 'ew-resize' : 'default' }}
                >

                  <div className="relative h-full min-w-full" style={{ width: `${Math.max(100, (activeClip.durationSeconds * pixelsPerSecond) / 10)}%` }}>

                    {/* Interactive Time Ruler */}
                    <div
                      className="h-6 border-b border-white/5 bg-[#0e0e10] sticky top-0 z-20 flex items-end text-[10px] text-zinc-500 font-mono select-none cursor-ew-resize group"
                      onMouseDown={(e) => handleTimelineMouseDown(e, 'scrub')}
                    >
                      {/* Render Markers */}
                      {timelineState.markers.map(marker => (
                        <div
                          key={marker.id}
                          className="absolute top-0 w-2 h-4 -ml-1 z-30 cursor-pointer hover:scale-125 transition-transform"
                          style={{ left: `${marker.time * pixelsPerSecond}px` }}
                          title="Marker"
                        >
                          <svg viewBox="0 0 24 24" fill={marker.color} className="w-full h-full drop-shadow-md">
                            <path d="M12 2C10 2 8 4 8 6V18C8 20 10 22 12 22C14 22 16 20 16 18V6C16 4 14 2 12 2Z" />
                          </svg>
                        </div>
                      ))}

                      {Array.from({ length: Math.ceil(activeClip.durationSeconds / 5) }).map((_, i) => (
                        <div key={i} className="flex-1 border-l border-white/5 pl-1 h-3 flex items-center relative" style={{ width: `${pixelsPerSecond * 5}px`, flex: 'none' }}>
                          {Math.floor((i * 5) / 60).toString().padStart(2, '0')}:{(i * 5 % 60).toString().padStart(2, '0')}
                          {/* Sub ticks */}
                          <div className="absolute left-[20%] bottom-0 h-1.5 w-[1px] bg-white/5"></div>
                          <div className="absolute left-[40%] bottom-0 h-1.5 w-[1px] bg-white/5"></div>
                          <div className="absolute left-[60%] bottom-0 h-1.5 w-[1px] bg-white/5"></div>
                          <div className="absolute left-[80%] bottom-0 h-1.5 w-[1px] bg-white/5"></div>
                        </div>
                      ))}
                    </div>

                    <div className="p-4 space-y-3 relative z-0">

                      {/* Text / Overlay Track */}
                      <div className="h-8 relative w-full">
                        {timelineState.transcript.map((seg) => {
                          const isSelected = selectedItemId === seg.id;
                          return (
                            <div
                              key={seg.id}
                              onClick={(e) => handleSelectItem(e, seg.id, 'transcript')}
                              className={`
                                  absolute top-0 bottom-0 bg-[#bd5900]/80 border rounded text-[9px] text-white px-2 flex items-center overflow-hidden whitespace-nowrap cursor-pointer hover:brightness-110 group
                                  ${isSelected ? 'border-white ring-1 ring-white z-10' : 'border-[#e88800]/50'}
                                `}
                              style={{
                                left: `${seg.start * pixelsPerSecond}px`,
                                width: `${(seg.end - seg.start) * pixelsPerSecond}px`
                              }}
                            >
                              T: {seg.text}
                              {/* Resize Handles */}
                              <div
                                className="absolute left-0 top-0 bottom-0 w-2 cursor-ew-resize hover:bg-white/50 z-20"
                                onMouseDown={(e) => handleTimelineMouseDown(e, 'resize', seg.id, 'transcript', 'start')}
                              ></div>
                              <div
                                className="absolute right-0 top-0 bottom-0 w-2 cursor-ew-resize hover:bg-white/50 z-20"
                                onMouseDown={(e) => handleTimelineMouseDown(e, 'resize', seg.id, 'transcript', 'end')}
                              ></div>
                            </div>
                          )
                        })}
                      </div>

                      {/* Main Video Track (Teal) */}
                      <div className="h-16 relative w-full bg-zinc-900/50 rounded flex items-center overflow-hidden border border-white/5">
                        {/* Loop through actual state video tracks */}
                        {timelineState.videoTracks.map((clip) => {
                          const isSelected = selectedItemId === clip.id;
                          return (
                            <div
                              key={clip.id}
                              onClick={(e) => handleSelectItem(e, clip.id, 'video')}
                              className={`
                                    absolute top-0 bottom-0 bg-teal-700/80 border-r border-black/30 flex group overflow-hidden cursor-pointer
                                    ${isSelected ? 'ring-2 ring-white z-10' : ''}
                                  `}
                              style={{
                                left: `${clip.start * pixelsPerSecond}px`,
                                width: `${(clip.end - clip.start) * pixelsPerSecond}px`
                              }}
                            >
                              <div className="absolute inset-0 opacity-40 bg-cover bg-center grayscale group-hover:grayscale-0 transition-all" style={{ backgroundImage: `url(${clip.src})` }}></div>
                              <div className="absolute top-1 left-1 bg-black/40 px-1 rounded text-[8px] text-teal-200 truncate max-w-full font-mono z-10">{clip.title}</div>

                              {/* Resize Handles */}
                              <div
                                className="absolute left-0 top-0 bottom-0 w-3 cursor-ew-resize hover:bg-white/30 z-20 flex items-center justify-center"
                                onMouseDown={(e) => handleTimelineMouseDown(e, 'resize', clip.id, 'video', 'start')}
                              >
                                <div className="w-1 h-4 bg-white/50 rounded-full opacity-0 group-hover:opacity-100"></div>
                              </div>
                              <div
                                className="absolute right-0 top-0 bottom-0 w-3 cursor-ew-resize hover:bg-white/30 z-20 flex items-center justify-center"
                                onMouseDown={(e) => handleTimelineMouseDown(e, 'resize', clip.id, 'video', 'end')}
                              >
                                <div className="w-1 h-4 bg-white/50 rounded-full opacity-0 group-hover:opacity-100"></div>
                              </div>
                            </div>
                          )
                        })}
                      </div>

                      {/* Audio Track (Blue Waveform) */}
                      <div className="h-10 relative w-full">
                        {timelineState.audioTracks.map((track) => {
                          const isSelected = selectedItemId === track.id;
                          return (
                            <div
                              key={track.id}
                              className={`
                                  absolute top-0 bottom-0 bg-[#1c7bba]/20 rounded border overflow-hidden cursor-pointer group
                                  ${isSelected ? 'border-white ring-1 ring-white' : 'border-[#1c7bba]/30'}
                                `}
                              style={{
                                left: `${track.start * pixelsPerSecond}px`,
                                width: `${(track.end - track.start) * pixelsPerSecond}px`
                              }}
                              onClick={(e) => handleSelectItem(e, track.id, 'audio')}
                            >
                              <div className="absolute inset-0 flex items-center gap-[1px] opacity-70 pointer-events-none">
                                {Array.from({ length: Math.floor(((track.end - track.start) * pixelsPerSecond) / 4) }).map((_, i) => (
                                  <div
                                    key={i}
                                    className="w-1 bg-[#4db8ff]"
                                    style={{ height: `${20 + (Math.abs(Math.sin(i * 0.5) * Math.cos(i * 1.2) * Math.sin(i * 0.8)) * 60)}%` }}
                                  ></div>
                                ))}
                              </div>
                              <div className="absolute top-1 left-1 text-[9px] text-[#4db8ff] font-bold bg-black/30 px-1.5 rounded pointer-events-none">{track.title}</div>

                              {/* Resize Handles */}
                              <div
                                className="absolute left-0 top-0 bottom-0 w-2 cursor-ew-resize hover:bg-white/30 z-20"
                                onMouseDown={(e) => handleTimelineMouseDown(e, 'resize', track.id, 'audio', 'start')}
                              ></div>
                              <div
                                className="absolute right-0 top-0 bottom-0 w-2 cursor-ew-resize hover:bg-white/30 z-20"
                                onMouseDown={(e) => handleTimelineMouseDown(e, 'resize', track.id, 'audio', 'end')}
                              ></div>
                            </div>
                          )
                        })}
                      </div>

                    </div>

                    {/* Playhead (Connected to Ruler) */}
                    <div
                      className="absolute top-0 bottom-0 z-30 pointer-events-none will-change-transform"
                      style={{ transform: `translateX(${currentTime * pixelsPerSecond}px)` }}
                    >
                      {/* Playhead Cap (Interactive Handle in Ruler Area) */}
                      <div className="absolute -top-0 -left-2 w-4 h-6 bg-white transform flex items-center justify-center cursor-ew-resize pointer-events-auto"
                        onMouseDown={(e) => handleTimelineMouseDown(e, 'scrub')}
                      >
                        <div className="w-0.5 h-3 bg-zinc-400 rounded-full"></div>
                      </div>

                      {/* Triangle Indicator below ruler */}
                      <div className="absolute top-6 -left-2 w-0 h-0 border-l-[8px] border-l-transparent border-r-[8px] border-r-transparent border-t-[8px] border-t-white"></div>

                      {/* Playhead Line */}
                      <div className="absolute top-6 bottom-0 left-0 w-[1px] bg-white shadow-[0_0_4px_rgba(0,0,0,0.5)] h-[500px]"></div>
                    </div>

                  </div>
                </div>
              </div>

            </div>
          )}

          {/* --- CALENDAR VIEW --- */}
          {activeTab === 'calendar' && (
            <div className="max-w-7xl mx-auto h-full flex flex-col pb-8 pt-8 px-8">
              <div className="flex justify-between items-end mb-8">
                <div>
                  <h2 className="text-3xl font-bold tracking-tight text-white">Content Calendar</h2>
                  <p className="text-zinc-400 mt-1">Plan your viral distribution.</p>
                </div>
                <div className="flex gap-3 bg-zinc-900 p-1 rounded-xl border border-white/10">
                  <Button variant="ghost" size="sm"><ChevronLeft size={16} /></Button>
                  <span className="text-sm font-medium">October 2025</span>
                  <Button variant="ghost" size="sm"><ChevronLeft size={16} className="rotate-180" /></Button>
                </div>
              </div>

              <Card className="flex-1 p-6 bg-zinc-900/40 backdrop-blur-xl border-white/10">
                <div className="grid grid-cols-7 mb-4">
                  {['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].map(day => (
                    <div key={day} className="text-center text-xs font-bold text-zinc-500 uppercase tracking-widest">{day}</div>
                  ))}
                </div>
                <div className="grid grid-cols-7 grid-rows-5 gap-4 h-full">
                  {CALENDAR_DAYS.map((day, idx) => (
                    <div key={idx} className={`
                          relative rounded-2xl p-3 border transition-all duration-200 group
                          ${day > 31
                        ? 'border-transparent opacity-20'
                        : 'border-white/5 bg-white/[0.02] hover:bg-white/[0.05] hover:border-white/10 hover:shadow-lg'}
                        `}>
                      <span className="text-sm font-medium text-zinc-400 block mb-3">{day > 31 ? day - 31 : day}</span>

                      {/* Events */}
                      {(day === 12 || day === 15 || day === 24) && (
                        <div className="bg-indigo-500/20 border border-indigo-500/30 p-2 rounded-lg mb-2 cursor-pointer hover:bg-indigo-500/30 transition-colors group-hover:-translate-y-1 duration-200 shadow-sm">
                          <div className="flex items-center gap-2 mb-1">
                            <div className="w-1.5 h-1.5 rounded-full bg-white shadow-[0_0_5px_white]"></div>
                            <span className="text-[10px] font-bold text-indigo-100">POSTED</span>
                          </div>
                          <div className="h-1 w-full bg-indigo-500/30 rounded-full overflow-hidden">
                            <div className="h-full bg-white w-full"></div>
                          </div>
                        </div>
                      )}

                      {day === 18 && (
                        <div className="bg-purple-500/10 border border-purple-500/20 p-2 rounded-lg cursor-pointer hover:bg-purple-500/20 shadow-sm">
                          <span className="text-[10px] text-purple-400 font-bold block">Scheduled</span>
                          <span className="text-xs text-white truncate block">Tech Talk #4</span>
                        </div>
                      )}

                      {day <= 31 && (
                        <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
                          <div className="w-6 h-6 rounded-full bg-white/10 flex items-center justify-center hover:bg-white/20 cursor-pointer text-white">
                            <Plus size={12} />
                          </div>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </Card>
            </div>
          )}

        </div>
      </main>

      {/* --- VIDEO CONFIG MODAL --- */}
      <VideoConfigModal
        isOpen={showConfigModal}
        onClose={() => setShowConfigModal(false)}
        youtubeUrl={pendingUrl}
        youtubeInfo={youtubeInfo}
        isLoading={isAnalyzing}
        onSubmit={handleConfigSubmit}
      />

      {/* --- CLIP DETAIL MODAL --- */}
      {selectedClip && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-black/80 backdrop-blur-md" onClick={() => setSelectedClip(null)}></div>

          <div className="relative bg-[#09090b] w-full max-w-[95vw] rounded-3xl border border-white/10 shadow-2xl flex overflow-hidden max-h-[90vh]">
            {/* Debug Log */}
            {console.log('[Modal] Rendering with clip:', selectedClip?.id, 'summary:', selectedClip?.summary, 'filename:', selectedClip?.filename)}
            <button
              onClick={() => {
                console.log('[Modal] Closing. Clip data was:', selectedClip);
                setSelectedClip(null);
              }}
              className="absolute top-4 right-4 z-50 p-2 bg-black/50 hover:bg-zinc-800 rounded-full text-white/70 hover:text-white transition-colors"
            >
              <X size={20} />
            </button>

            {/* COLUMN 1: TRANSCRIPT (LEFT) - 20% */}
            <div className="w-[20%] flex flex-col border-r border-white/5 bg-zinc-900/30">
              <div className="flex items-center justify-between px-6 py-4 border-b border-white/5 bg-[#09090b]">
                <h3 className="text-xs font-bold text-zinc-500 uppercase tracking-wider">Transcrição</h3>
                <span className="text-xs font-mono text-zinc-600">
                  {Math.floor(modalCurrentTime / 60).toString().padStart(2, '0')}:{(Math.floor(modalCurrentTime) % 60).toString().padStart(2, '0')}
                </span>
              </div>
              <div className="flex-1 overflow-y-auto p-4 space-y-1">
                {selectedClip.transcript && selectedClip.transcript.length > 0 ? (
                  selectedClip.transcript.map((seg) => {
                    const isActive = modalCurrentTime >= seg.start && modalCurrentTime <= seg.end;
                    return (
                      <div
                        key={seg.id}
                        onClick={() => {
                          setModalCurrentTime(seg.start);
                          if (!modalIsPlaying) toggleModalPlay();
                        }}
                        className={`
                           text-xs p-3 rounded-lg cursor-pointer transition-all duration-200 border border-transparent leading-relaxed
                           ${isActive
                            ? 'bg-zinc-800 text-white font-medium border-white/10 shadow-sm'
                            : 'text-zinc-500 hover:bg-zinc-800/50 hover:text-zinc-300'}
                         `}
                      >
                        <span className="text-[9px] font-mono opacity-40 mr-2 select-none block mb-1">
                          {Math.floor(seg.start / 60).toString().padStart(2, '0')}:{(Math.floor(seg.start) % 60).toString().padStart(2, '0')}
                        </span>
                        {seg.text}
                      </div>
                    );
                  })
                ) : (
                  <div className="text-center py-8">
                    <p className="text-zinc-500 text-sm">Transcrição não disponível</p>
                    <p className="text-zinc-600 text-xs mt-2">Aguardando processamento...</p>
                  </div>
                )}
              </div>
            </div>

            {/* COLUMN 2: VIDEO PLAYER (CENTER) - 45% */}
            <div className="w-[45%] bg-black flex flex-col justify-center items-center border-r border-white/5 relative p-8">
              <div
                className={`
                    relative h-auto max-h-[90%] rounded-2xl overflow-hidden shadow-2xl ring-1 ring-white/10 
                    transition-all duration-500 ease-in-out cursor-pointer group
                    ${getPreviewStyle(previewAspectRatio).aspectClass}
                  `}
              >
                {selectedClip.filename ? (
                  <video
                    ref={modalVideoRef}
                    src={`http://localhost:8001/api/stream/${selectedClip.filename}`}
                    className="w-full h-full object-cover"
                    controls
                    onTimeUpdate={(e) => setModalCurrentTime(e.currentTarget.currentTime)}
                    onPlay={() => setModalIsPlaying(true)}
                    onPause={() => setModalIsPlaying(false)}
                    onError={(e) => console.error('Video error:', e, 'Filename:', selectedClip.filename)}
                    onLoadedData={() => console.log('Video loaded:', selectedClip.filename)}
                  />
                ) : (
                  <div className="w-full h-full flex flex-col items-center justify-center bg-zinc-900/50 p-8">
                    <div className="text-4xl mb-4">🎬</div>
                    <p className="text-zinc-400 text-center">Vídeo não disponível</p>
                    <p className="text-zinc-500 text-xs mt-2">O arquivo ainda está sendo processado</p>
                  </div>
                )}
              </div>
            </div>

            {/* COLUMN 3: DETAILS & ACTIONS (RIGHT) - 35% */}
            <div className="w-[35%] flex flex-col p-8 overflow-y-auto bg-gradient-to-b from-zinc-900/50 to-transparent">

              {/* Header Fields */}
              <div className="mb-6 space-y-4">
                <div>
                  <label className="text-xs font-bold text-zinc-500 uppercase tracking-wider mb-1.5 block">Título</label>
                  <Input
                    defaultValue={selectedClip.title}
                    className="bg-zinc-950 border-white/10 text-lg font-bold py-3"
                  />
                </div>

                <div>
                  <label className="text-xs font-bold text-zinc-500 uppercase tracking-wider mb-1.5 block">Descrição</label>
                  <textarea
                    className="w-full bg-zinc-950/50 text-zinc-300 border border-white/10 rounded-xl px-4 py-3 text-sm placeholder-zinc-600 outline-none focus:border-indigo-500/50 focus:ring-1 focus:ring-indigo-500/20 transition-all resize-none"
                    rows={3}
                    defaultValue={selectedClip.summary}
                  />
                </div>

                {/* Hashtags */}
                {selectedClip.hashtags && selectedClip.hashtags.length > 0 && (
                  <div className="flex flex-wrap gap-2">
                    {selectedClip.hashtags.map((tag, i) => (
                      <span key={i} className="text-[10px] text-zinc-400 bg-white/5 px-2 py-1 rounded-md border border-white/5">
                        #{tag.replace('#', '')}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              {/* Detailed Score Card (Resized) */}
              <div className="bg-zinc-950/60 rounded-2xl p-4 border border-white/10 mb-6 shadow-xl relative overflow-hidden group">
                <div className="absolute top-0 right-0 p-12 bg-emerald-500/5 blur-3xl rounded-full pointer-events-none group-hover:bg-emerald-500/10 transition-colors"></div>

                <div className="flex items-center justify-between mb-4 border-b border-white/5 pb-3 relative z-10">
                  <div>
                    <div className="text-[10px] font-bold text-emerald-500 uppercase tracking-widest mb-1">Viral Score Total</div>
                    <div className="text-3xl font-black text-white tracking-tight flex items-baseline gap-1">
                      {selectedClip.viralScore}
                      <span className="text-xs font-medium text-zinc-600">/100</span>
                    </div>
                  </div>
                  <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-emerald-500/20 to-teal-500/20 border border-emerald-500/30 flex items-center justify-center shadow-[0_0_15px_rgba(16,185,129,0.2)]">
                    <TrendingUp size={20} className="text-emerald-400" />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3 relative z-10">
                  <ScoreItem label="Gancho" value={Math.min(99, selectedClip.viralScore + 2)} color="text-yellow-400" bg="bg-yellow-500" />
                  <ScoreItem label="Fluxo" value={Math.max(60, selectedClip.viralScore - 8)} color="text-blue-400" bg="bg-blue-500" />
                  <ScoreItem label="Valor" value={selectedClip.viralScore} color="text-purple-400" bg="bg-purple-500" />
                  <ScoreItem label="Trend" value={Math.min(95, selectedClip.viralScore - 2)} color="text-rose-400" bg="bg-rose-500" />
                </div>
              </div>

              <div className="space-y-2">
                <ActionButton icon={<MonitorPlay className="text-rose-500" />} title="Publicar nas redes sociais" subtitle="TikTok, YouTube Shorts, Reels" />
                <ActionButton icon={<FileCode className="text-blue-500" />} title="Exportar XML" subtitle="Premiere Pro, DaVinci Resolve" />
                <a href={`http://localhost:8001/api/download/${selectedClip.filename}`} download className="w-full block">
                  <ActionButton icon={<Download className="text-orange-500" />} title="Baixar em HD" subtitle="MP4 (1080p)" />
                </a>

                <div className="h-px bg-white/5 my-4"></div>

                <button
                  onClick={handleEnterEditor}
                  className="w-full text-left flex items-center gap-4 px-4 py-4 bg-zinc-800/50 hover:bg-indigo-500/10 border border-white/5 hover:border-indigo-500/50 rounded-xl transition-all duration-200 group mb-2"
                >
                  <div className="w-10 h-10 rounded-lg bg-zinc-900 flex items-center justify-center border border-white/10 group-hover:bg-indigo-500 group-hover:border-indigo-500 transition-colors">
                    <PenTool size={20} className="text-zinc-400 group-hover:text-white" />
                  </div>
                  <div>
                    <div className="text-sm font-bold text-zinc-200 group-hover:text-white">Editar clipe</div>
                    <div className="text-xs text-zinc-500 group-hover:text-indigo-400">Ajustar legendas, cortes e layout</div>
                  </div>
                </button>

                <ActionButton icon={<Sparkles className="text-yellow-500" />} title="Gancho de IA" subtitle="Gerar nova intro viral" />
                <ActionButton icon={<Film className="text-cyan-500" />} title="Adicionar B-Roll" subtitle="Inserir imagens automáticas" />

                <div className="bg-zinc-900/30 rounded-xl p-3 border border-white/5 mt-2 transition-colors hover:bg-zinc-900/50 hover:border-white/10">
                  <div className="flex items-center gap-3 mb-3 pl-1">
                    <div className="w-8 h-8 rounded-lg bg-zinc-900/80 border border-white/5 flex items-center justify-center">
                      <Crop size={16} className="text-purple-500" />
                    </div>
                    <div>
                      <div className="text-sm font-medium text-zinc-200">Formato do vídeo</div>
                      <div className="text-[10px] text-zinc-500">Ajuste o recorte da tela</div>
                    </div>
                  </div>

                  <div className="grid grid-cols-4 gap-2">
                    <RatioSelector icon={<RectangleVertical size={14} />} label="9:16" isActive={previewAspectRatio === AspectRatio.NINE_SIXTEEN} onClick={() => setPreviewAspectRatio(AspectRatio.NINE_SIXTEEN)} />
                    <RatioSelector icon={<Square size={14} />} label="1:1" isActive={previewAspectRatio === AspectRatio.ONE_ONE} onClick={() => setPreviewAspectRatio(AspectRatio.ONE_ONE)} />
                    <RatioSelector icon={<RectangleHorizontal size={14} />} label="16:9" isActive={previewAspectRatio === AspectRatio.SIXTEEN_NINE} onClick={() => setPreviewAspectRatio(AspectRatio.SIXTEEN_NINE)} />
                    <RatioSelector icon={<RectangleVertical size={14} className="scale-y-75" />} label="4:5" isActive={previewAspectRatio === AspectRatio.FOUR_FIVE} onClick={() => setPreviewAspectRatio(AspectRatio.FOUR_FIVE)} />
                  </div>
                </div>
              </div>

              <div className="mt-8 flex gap-4 justify-center opacity-40 hover:opacity-100 transition-opacity">
                <SocialIcon icon={<Youtube size={20} />} />
                <SocialIcon icon={<Instagram size={20} />} />
                <SocialIcon icon={<Facebook size={20} />} />
                <SocialIcon icon={<Linkedin size={20} />} />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* No Credits Modal (Story 6.4) */}
      <NoCreditsModal
        isOpen={showNoCreditsModal}
        onClose={() => setShowNoCreditsModal(false)}
        videoTitle={youtubeInfo?.title}
      />

    </div>
  );
}

// --- Sub Components ---

const ScoreItem = ({ label, value, color, bg }: { label: string, value: number, color: string, bg: string }) => (
  <div className="bg-black/20 rounded-lg p-2.5 border border-white/5">
    <div className="flex justify-between items-end mb-1.5">
      <span className="text-[9px] font-bold text-zinc-500 uppercase">{label}</span>
      <span className={`text-xs font-bold ${color}`}>{value}</span>
    </div>
    <div className="h-1 w-full bg-zinc-800 rounded-full overflow-hidden">
      <div className={`h-full ${bg} rounded-full`} style={{ width: `${value}%` }}></div>
    </div>
  </div>
);

const FeatureItem = ({ text }: { text: string }) => (
  <div className="flex items-start gap-3 text-xs text-zinc-300">
    <div className="min-w-[14px] mt-0.5">
      <Check size={14} className="text-white" />
    </div>
    <span>{text}</span>
  </div>
);

const TimelineToolbarButton = ({ icon, tooltip, active, onClick }: any) => (
  <button
    onClick={onClick}
    className={`
      w-8 h-8 flex items-center justify-center rounded transition-all duration-200 group relative
      ${active ? 'bg-primary text-white' : 'hover:bg-white/10 text-zinc-400 hover:text-white'}
    `}
    title={tooltip}
  >
    {icon}
    <div className="absolute -top-8 left-1/2 -translate-x-1/2 bg-black/90 text-[10px] text-white px-2 py-1 rounded opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-40 border border-white/10">
      {tooltip}
    </div>
  </button>
)

const RatioSelector = ({ icon, label, isActive, onClick }: any) => (
  <button
    onClick={onClick}
    className={`
      flex flex-col items-center justify-center py-2.5 rounded-lg border transition-all duration-200
      ${isActive
        ? 'bg-primary text-white border-primary shadow-glow shadow-primary/30'
        : 'bg-zinc-800/50 text-zinc-400 border-transparent hover:bg-zinc-800 hover:text-white'}
    `}
  >
    <div className="mb-1 opacity-80">{icon}</div>
    <span className="text-[10px] font-bold">{label}</span>
  </button>
);

const ActionButton = ({ icon, title, subtitle, onClick }: any) => (
  <button
    onClick={onClick}
    className="w-full text-left flex items-center gap-4 px-4 py-3 hover:bg-white/5 border border-transparent hover:border-white/5 rounded-xl transition-colors group"
  >
    <div className="w-8 h-8 flex items-center justify-center rounded-lg bg-zinc-900/50 border border-white/5 group-hover:scale-110 transition-transform">
      {icon}
    </div>
    <div>
      <div className="text-sm font-medium text-zinc-200 group-hover:text-white">{title}</div>
      {subtitle && <div className="text-[10px] text-zinc-500">{subtitle}</div>}
    </div>
  </button>
);

const SocialIcon = ({ icon }: any) => (
  <div className="w-10 h-10 rounded-full bg-zinc-900 border border-white/5 flex items-center justify-center text-zinc-400 hover:text-white hover:border-white/20 transition-all cursor-pointer">
    {icon}
  </div>
);

const SidebarItem = ({ icon, label, isActive, expanded, onClick }: any) => (
  <div
    onClick={onClick}
    className={`
      flex items-center h-12 px-3.5 my-1 cursor-pointer transition-all duration-200 rounded-xl group relative overflow-hidden
      ${isActive
        ? 'bg-gradient-primary text-white shadow-lg'
        : 'text-zinc-400 hover:bg-white/5 hover:text-white'}
    `}
  >
    {isActive && <div className="absolute inset-0 bg-white/10 opacity-50"></div>}
    <span className={`${isActive ? 'text-white' : 'group-hover:text-white transition-colors'} relative z-10`}>{icon}</span>
    {expanded && <span className="ml-3 text-sm font-medium tracking-wide relative z-10">{label}</span>}
  </div>
);

const ToolButton = ({ icon, label, active, onClick }: any) => (
  <button
    onClick={onClick}
    className={`
    flex flex-col items-center justify-center w-12 h-12 rounded-xl transition-all duration-200 group
    ${active
        ? 'bg-primary text-white shadow-glow shadow-primary/50'
        : 'text-zinc-500 hover:bg-zinc-800 hover:text-zinc-300'}
  `}>
    <div className="transform group-hover:scale-110 transition-transform">{icon}</div>
    <span className="text-[9px] font-bold mt-1.5 opacity-80 uppercase tracking-tighter">{label}</span>
  </button>
);

const AspectRatioBtn = ({ ratio, label, active, onClick }: any) => (
  <button
    onClick={onClick}
    className={`
    flex flex-col items-center justify-center p-3 rounded-xl border transition-all duration-200
    ${active
        ? 'border-primary bg-primary/10 text-white shadow-[0_0_15px_rgba(99,102,241,0.2)]'
        : 'border-white/10 bg-zinc-900/50 text-zinc-500 hover:border-white/20 hover:bg-zinc-800'}
  `}>
    <div className={`border-2 rounded-[2px] mb-2 transition-colors ${active ? 'border-primary bg-primary' : 'border-zinc-500'} ${ratio === '9:16' ? 'w-3 h-5' : ratio === '16:9' ? 'w-5 h-3' : 'w-4 h-4'}`}></div>
    <span className="text-[10px] font-bold">{ratio}</span>
    {label && <span className="text-[9px] text-zinc-500 mt-1">{label}</span>}
  </button>
);
