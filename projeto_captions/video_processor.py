import cv2
import numpy as np
from moviepy.editor import VideoFileClip, VideoClip
from pathlib import Path
from caption_renderer import CaptionRenderer
from config import VIDEO_CONFIG
import os

class VideoProcessor:
    def __init__(self, video_path, aspect_ratio: str = "9:16"):
        """
        Inicializa o VideoProcessor com suporte a aspect ratio responsivo.
        
        Args:
            video_path: Caminho para o arquivo de vídeo
            aspect_ratio: Proporção do vídeo (9:16, 16:9, 1:1, 4:5)
        """
        self.video_path = Path(video_path)
        self.video = VideoFileClip(str(video_path))
        self.aspect_ratio = aspect_ratio
        
        self.width = int(self.video.w)
        self.height = int(self.video.h)
        self.fps = self.video.fps
        self.duration = self.video.duration
        
        # Inicializar renderer com aspect ratio para fontes responsivas
        self.renderer = CaptionRenderer(aspect_ratio=aspect_ratio)
        
        print(f"\n[INFO] INFORMACOES DO VIDEO:")
        print(f"   Resolucao: {self.width}x{self.height}")
        print(f"   FPS: {self.fps}")
        print(f"   Duracao: {self.duration:.2f}s")
        print(f"   Aspect Ratio: {aspect_ratio}")
    
    def group_words_into_phrases(self, words_data, max_words: int = 4, max_chars: int = 25):
        """
        Agrupa palavras em frases curtas para exibição mais natural.
        
        Args:
            words_data: Lista de palavras com timestamps
            max_words: Máximo de palavras por frase (default: 4)
            max_chars: Máximo de caracteres por frase (default: 25)
            
        Returns:
            Lista de frases com timestamps agregados
        """
        if not words_data:
            return []
        
        phrases = []
        current_phrase = []
        current_text = ""
        
        for word_data in words_data:
            word_text = word_data.get('word', '')
            
            # Verificar se adicionar esta palavra excede os limites
            new_text = (current_text + " " + word_text).strip()
            
            should_break = (
                len(current_phrase) >= max_words or
                len(new_text) > max_chars or
                # Quebrar em pontuação forte
                any(p in current_text for p in ['.', '!', '?', ';'])
            )
            
            if should_break and current_phrase:
                # Finalizar frase atual
                phrases.append({
                    'word': current_text,
                    'start': current_phrase[0]['start'],
                    'end': current_phrase[-1]['end']
                })
                current_phrase = [word_data]
                current_text = word_text
            else:
                current_phrase.append(word_data)
                current_text = new_text
        
        # Adicionar última frase
        if current_phrase:
            phrases.append({
                'word': current_text,
                'start': current_phrase[0]['start'],
                'end': current_phrase[-1]['end']
            })
        
        print(f"[INFO] Agrupadas {len(words_data)} palavras em {len(phrases)} frases")
        return phrases

    def add_captions(self, words_data, output_path):
        """Adiciona captions animadas ao vídeo com frases curtas"""
        print(f"\n[*] Renderizando video com captions...")
        
        # Agrupar palavras em frases curtas para exibição mais natural
        phrases = self.group_words_into_phrases(words_data, max_words=4, max_chars=25)
        
        # Criar função que processa cada frame com acesso ao tempo
        def make_frame(t):
            """Função que processa cada frame no tempo t"""
            frame = self.video.get_frame(t)
            frame_rgb = np.copy(frame)
            
            # Procurar frase que deve estar visível no tempo 't'
            for phrase_data in phrases:
                phrase_start = phrase_data["start"]
                phrase_end = phrase_data["end"]
                
                # Se o tempo atual está dentro do período da frase
                if phrase_start <= t <= phrase_end:
                    phrase = phrase_data["word"]
                    frame_rgb = self.renderer.create_caption_frame(
                        frame_rgb, phrase, t, phrase_start, phrase_end
                    )
                    break
            
            return frame_rgb
        
        # Criar novo vídeo com frames processados
        video_with_captions = VideoClip(make_frame, duration=self.video.duration)
        video_with_captions = video_with_captions.set_fps(self.video.fps)
        
        # Copiar áudio do vídeo original
        if self.video.audio is not None:
            video_with_captions = video_with_captions.set_audio(self.video.audio)
        
        # Exportar
        print(f"[*] Salvando video em: {output_path}")
        video_with_captions.write_videofile(
            str(output_path),
            codec=VIDEO_CONFIG["codec"],
            preset=VIDEO_CONFIG["preset"],
            audio_codec=VIDEO_CONFIG["audio_codec"]
        )
        
        print(f"[OK] Video processado com sucesso!")
        return output_path
    
    def close(self):
        """Fecha o vídeo"""
        if self.video:
            self.video.close()