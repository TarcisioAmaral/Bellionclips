# BellionClips UX Design Specification

_Created on 2025-12-03 by Sally (UX Designer)_
_Generated using BMad Method - Create UX Design Workflow v1.0_

---

## Executive Summary

**Project Vision:** BellionClips is the "One-Click Viral Studio" for creators. It unifies advanced AI video processing (transcription, curation, cutting, captioning) into a simple, seamless web experience. The goal is to empower creators to generate an entire month's worth of social media content from a single long-form video with zero manual effort.

**Target Users:** Content Creators, Social Media Managers, and Digital Marketers who need high-quality short-form content at scale but lack the time or editing skills to produce it manually.

---

## 1. Design System Foundation

### 1.1 Design System Choice

**Recommendation:** **shadcn/ui** (with Tailwind CSS)

**Rationale:**
-   **Modern & Premium:** Fits the "wow" aesthetic requirement perfectly.
-   **Flexible:** Allows for deep customization to achieve a unique brand look.
-   **React Compatible:** Native support for the existing React frontend.
-   **Accessibility:** Built-in accessibility primitives (Radix UI).
-   **Speed:** Rapid development of complex components like dashboards and video players.

**Provides:**
-   **Comprehensive component library:** Buttons, Cards, Dialogs, Sliders.
-   **Dark mode support:** Out of the box.
-   **Typography & Spacing:** Clean, professional utilities.

---

## 2. Core User Experience

### 2.1 Defining Experience

**The "Magic Link" Interaction:**
The defining experience is the **effortless transformation**. The user performs one simple action—pasting a YouTube link—and watches as the system magically produces polished, ready-to-post content.

**Core Loop:**
1.  **Input:** Paste Link -> Click Generate.
2.  **Wait (Delightful):** Watch real-time progress (Transcribing... Cutting... Polishing...).
3.  **Reward:** See a grid of high-quality viral clips.
4.  **Action:** Play, Download, or Share.

### 2.2 Novel UX Patterns

**Pattern Name:** "Transparent AI Pipeline"

**User Goal:** Understand system status and feel confidence in the AI's work without being overwhelmed by technical details.

**Interaction Flow:**
1.  User submits link.
2.  UI transitions to a "Processing Hub".
3.  Instead of a generic spinner, the UI shows a **visual pipeline** lighting up as steps complete (Download -> Transcribe -> Curate -> Cut -> Caption).
4.  **Micro-delight:** Show snippets of the transcript or "thinking" logs to make the AI feel alive.

**Visual Feedback:**
-   Progress bars for each stage.
-   Animated icons pulsing during active processing.
-   "Done" checkmarks with satisfying animation.

---

## 3. Visual Foundation

### 3.1 Color System

**Theme Direction:** "Cyber-Professional" (Dark Mode First)

**Palette:**
-   **Primary:** Electric Purple / Neon Blue gradient (evokes AI, magic, future).
-   **Background:** Deep Void Black / Charcoal (premium, cinematic).
-   **Surface:** Glassmorphism (translucent panels) to add depth.
-   **Text:** Crisp White (high contrast) and Cool Gray (secondary).
-   **Accents:** Vibrant gradients for "Generate" buttons and success states.

**Typography:**
-   **Headings:** Modern Sans-Serif (e.g., Inter or Outfit) - Bold, tight tracking.
-   **Body:** Clean Sans-Serif (e.g., Inter) - Readable, neutral.
-   **Monospace:** For logs/metadata (e.g., JetBrains Mono) - Tech feel.

---

## 4. Design Direction

### 4.1 Chosen Design Approach

**Direction:** "Immersive Studio"

**Philosophy:** The app should feel like a high-end creative tool, not a boring admin panel. Focus on the *content* (the videos).

**Key Characteristics:**
-   **Layout:** Sidebar navigation for history/settings. Main area focused on the "Creation Canvas".
-   **Density:** Spacious. Large video thumbnails.
-   **Visual Weight:** Rich. Use of glows, gradients, and shadows to highlight the "magic" elements.
-   **Interaction:** Inline expansion. Click a clip to expand it into a player view without leaving the context.

---

## 5. User Journey Flows

### 5.1 Critical User Paths

**Journey 1: The "First Time" Creation**
1.  **Entry:** Landing Page -> "Try for Free" / "Login".
2.  **Dashboard (Empty State):** "Paste your first YouTube link to go viral."
3.  **Input:** User pastes URL. System validates instantly.
4.  **Action:** Click "Generate Clips".
5.  **Feedback:** Transition to "Job Detail" view. Pipeline visualization starts.
6.  **Success:** Notification "Your clips are ready!". Grid of clips appears.
7.  **Consumption:** User clicks a clip -> Video Player Overlay opens.
8.  **Exit:** User clicks "Download".

**Journey 2: Reviewing History**
1.  **Entry:** Dashboard.
2.  **Browse:** List of past projects (thumbnail + title + date).
3.  **Search:** Filter by video title or date.
4.  **Recall:** Click a project to see its generated clips again.

---

## 6. Component Library

### 6.1 Component Strategy

**Core Components:**
-   **VideoInput:** Large, prominent input field with validation.
-   **ClipCard:** Thumbnail, Title, Duration, Download Button, Play Button.
-   **PipelineTracker:** Stepper component showing status of each backend stage.
-   **VideoPlayer:** Custom wrapper around HTML5 video with loop/autoplay controls.
-   **Sidebar:** Navigation and user profile.

---

## 7. UX Pattern Decisions

### 7.1 Consistency Rules

-   **Primary Actions:** Always top-right or center-stage. High contrast gradient background.
-   **Secondary Actions:** Outline buttons or text links.
-   **Status Indicators:** Color-coded dots (Green=Ready, Yellow=Processing, Red=Error).
-   **Transitions:** Smooth fades (300ms) for all state changes. No jarring jumps.

---

## 8. Responsive Design & Accessibility

### 8.1 Responsive Strategy

-   **Desktop:** Full "Studio" view. Sidebar + Grid.
-   **Mobile:** Stacked view. Sidebar becomes bottom nav or hamburger menu. Video player takes full screen.
-   **Accessibility:**
    -   Keyboard navigation for all inputs and player controls.
    -   ARIA labels for all icon-only buttons.
    -   High contrast text compliance.

---

## 9. Implementation Guidance

### 9.1 Completion Summary

This specification provides the blueprint for the `carbonclip-ai` frontend update.
-   **Next Step:** Implement the "Immersive Studio" design using Shadcn/UI.
-   **Focus:** Nail the "PipelineTracker" visualization to manage user expectations during long processing times.

---

## Appendix

### Related Documents

- Product Requirements: `docs/prd.md`
