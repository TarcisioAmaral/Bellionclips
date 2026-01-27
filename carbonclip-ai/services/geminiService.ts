import { GoogleGenAI, Type } from "@google/genai";
import { ViralClip } from "../types";

// Initialize Gemini
const ai = new GoogleGenAI({ apiKey: process.env.API_KEY });

export const analyzeVideoContext = async (videoUrl: string, description: string): Promise<ViralClip[]> => {
  const model = "gemini-2.5-flash";

  const prompt = `
    You are an expert video editor and viral content strategist for a platform like TikTok and YouTube Shorts.
    Analyze the following video context (URL: ${videoUrl}) and Description: "${description}".
    
    Imagine you have watched this video. Identify 3 to 5 distinct segments that have high potential to go viral.
    For each segment, provide:
    1. A catchy title.
    2. A viral score from 60 to 99 based on hook potential.
    3. A short summary of why it's interesting.
    4. A fictitious start and end time (e.g., "02:15", "03:45").
    
    Return the response in JSON format.
  `;

  try {
    const response = await ai.models.generateContent({
      model: model,
      contents: prompt,
      config: {
        responseMimeType: "application/json",
        responseSchema: {
          type: Type.ARRAY,
          items: {
            type: Type.OBJECT,
            properties: {
              title: { type: Type.STRING },
              viralScore: { type: Type.NUMBER },
              summary: { type: Type.STRING },
              startTime: { type: Type.STRING },
              endTime: { type: Type.STRING },
            },
            required: ["title", "viralScore", "summary", "startTime", "endTime"]
          }
        }
      }
    });

    const data = JSON.parse(response.text || "[]");

    return data.map((item: any, index: number) => ({
      id: `clip-${Date.now()}-${index}`,
      title: item.title,
      summary: item.summary,
      viralScore: item.viralScore,
      duration: "1:30", // Placeholder duration
      durationSeconds: 90,
      startTime: item.startTime,
      endTime: item.endTime,
      status: 'ready',
      thumbnailUrl: `https://picsum.photos/seed/${index + 123}/400/600` // Vertical placeholder
    }));

  } catch (error) {
    console.error("Error analyzing video context:", error);
    // Fallback data for demo purposes if API fails or key is missing
    return [
      {
        id: 'fallback-1',
        title: 'O Segredo da Produtividade',
        summary: 'Uma explicação incrível sobre como gerenciar o tempo.',
        viralScore: 92,
        duration: '01:05',
        durationSeconds: 65,
        startTime: '04:20',
        endTime: '05:25',
        status: 'ready',
        thumbnailUrl: 'https://picsum.photos/seed/prod/400/600'
      },
      {
        id: 'fallback-2',
        title: 'Erro Comum em Startups',
        summary: 'O maior erro que fundadores cometem no início.',
        viralScore: 85,
        duration: '00:58',
        durationSeconds: 58,
        startTime: '10:15',
        endTime: '11:13',
        status: 'ready',
        thumbnailUrl: 'https://picsum.photos/seed/startup/400/600'
      }
    ];
  }
};