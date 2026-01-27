import os
import logging
from typing import List, Dict, Any, Optional
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import VideoFileClip
from pathlib import Path

logger = logging.getLogger(__name__)

# ====== CONFIGURATION ======
CAPTION_STYLE = {
    "font_size": 85,
    "line_spacing": 20,
    "font_color": (255, 255, 255),  # Branco
    
    "outline_enabled": True,
    "outline_width": 5,
    "outline_color": (0, 0, 0),
    
    "shadow_enabled": True,
    "shadow_offset": (4, 4),
    "shadow_color": (0, 0, 0),
    "shadow_blur": 6,
    
    "bg_enabled": True,
    "bg_color": (0, 0, 0),
    "bg_padding": (40, 20),
    "bg_corner_radius": 15,
    "bg_opacity": 0.4,
    
    "position": "bottom",
    "position_offset_y": -100,
    "position_offset_x": 0,
}

WORD_COLORS = {
    "AQUI": (0, 255, 0),           # Verde
    "ESPECIAL": (255, 215, 0),     # Ouro
    "IMPORTANTE": (255, 69, 0),    # Laranja
}

ANIMATION_CONFIG = {
    "pop_enabled": True,
    "pop_scale_start": 1.25,
    "pop_scale_end": 1.0,
    "pop_duration_ms": 120,
    "pop_easing": "ease_out_cubic",
}

VIDEO_CONFIG = {
    "codec": "libx264",
    "preset": "medium",
    "crf": 23,
    "audio_codec": "aac",
}

# ====== RESPONSIVE FONT SIZES BY ASPECT RATIO ======
ASPECT_RATIO_CONFIG = {
    "9:16": {
        "font_size": 68,
        "margin_x_percent": 0.08,
        "position_y_percent": 0.85,
    },
    "16:9": {
        "font_size": 48,
        "margin_x_percent": 0.05,
        "position_y_percent": 0.88,
    },
    "1:1": {
        "font_size": 60,
        "margin_x_percent": 0.08,
        "position_y_percent": 0.82,
    },
    "4:5": {
        "font_size": 64,
        "margin_x_percent": 0.08,
        "position_y_percent": 0.85,
    },
}

def get_aspect_ratio_config(aspect_ratio: str = "9:16") -> dict:
    """Retorna configuração para o aspect ratio especificado."""
    return ASPECT_RATIO_CONFIG.get(aspect_ratio, ASPECT_RATIO_CONFIG["9:16"])

class CaptioningService:
    def __init__(self, output_dir: str = "../videos_output/final", aspect_ratio: str = "9:16"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Configuração responsiva baseada no aspect ratio
        self.aspect_ratio = aspect_ratio
        self.ar_config = get_aspect_ratio_config(aspect_ratio)
        self.font_size = self.ar_config.get("font_size", CAPTION_STYLE["font_size"])
        self.margin_x_percent = self.ar_config.get("margin_x_percent", 0.08)
        self.position_y_percent = self.ar_config.get("position_y_percent", 0.85)
        
        self.font = self._load_font()
        
        logger.info(f"CaptioningService initialized for aspect ratio {aspect_ratio}")
        logger.info(f"  Font size: {self.font_size}px, Margin X: {self.margin_x_percent*100}%")
    
    def set_aspect_ratio(self, aspect_ratio: str):
        """Atualiza configuração para novo aspect ratio."""
        self.aspect_ratio = aspect_ratio
        self.ar_config = get_aspect_ratio_config(aspect_ratio)
        self.font_size = self.ar_config.get("font_size", CAPTION_STYLE["font_size"])
        self.margin_x_percent = self.ar_config.get("margin_x_percent", 0.08)
        self.position_y_percent = self.ar_config.get("position_y_percent", 0.85)
        self.font = self._load_font()
        logger.info(f"CaptioningService reconfigured for aspect ratio {aspect_ratio}")

    def _load_font(self):
        """Carrega font Komika Axis, senão tenta outras"""
        # Adjust paths to be relative to backend or absolute
        base_dir = Path(__file__).resolve().parent.parent.parent # pipes/
        font_paths = [
            base_dir / "projeto_captions/assets/fonts/KomikaAxis.ttf",
            "C:\\Windows\\Fonts\\arialbd.ttf",
            "C:\\Windows\\Fonts\\arial.ttf",
            "/Library/Fonts/Arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    logger.info(f"Font loaded: {font_path}")
                    return ImageFont.truetype(str(font_path), self.font_size)
                except Exception as e:
                    logger.warning(f"Failed to load font {font_path}: {e}")
                    continue
        
        logger.warning("Font not found, using default")
        return ImageFont.load_default()

    def get_font_size(self, size):
        """Retorna fonte com tamanho específico"""
        # For optimization, we could cache these, but for now just reload/resize
        # PIL ImageFont.truetype is efficient enough usually
        # But we need the path again. 
        # Let's verify if self.font has path attribute or just reuse the logic
        # Ideally we store the path
        if hasattr(self.font, 'path'):
             try:
                return ImageFont.truetype(self.font.path, size)
             except:
                 pass
        return ImageFont.load_default()

    def _ease_out_cubic(self, t):
        t = 1 - t
        return 1 - (t ** 3)
    
    def calculate_scale(self, time_elapsed, word_duration):
        pop_duration = ANIMATION_CONFIG["pop_duration_ms"] / 1000.0
        
        if time_elapsed < pop_duration:
            progress = time_elapsed / pop_duration
            easing = self._ease_out_cubic
            ease_progress = easing(progress)
            
            scale_start = ANIMATION_CONFIG["pop_scale_start"]
            scale_end = ANIMATION_CONFIG["pop_scale_end"]
            
            scale = scale_start + (scale_end - scale_start) * ease_progress
            return scale
        
        return 1.0

    def get_word_color(self, word):
        for key, color in WORD_COLORS.items():
            if key.lower() in word.lower():
                return color
        return CAPTION_STYLE["font_color"]

    def draw_text_outline(self, draw, position, text, font, fill_color, outline_color, outline_width):
        x, y = position
        for adj_x in range(-outline_width, outline_width + 1):
            for adj_y in range(-outline_width, outline_width + 1):
                if adj_x != 0 or adj_y != 0:
                    draw.text((x + adj_x, y + adj_y), text, font=font, fill=outline_color, anchor="mm")
        draw.text(position, text, font=font, fill=fill_color, anchor="mm")

    def create_caption_frame(self, frame_rgb, word, current_time, word_start, word_end):
        """Cria frame com legenda animada com margens responsivas ao aspect ratio."""
        img = Image.fromarray(frame_rgb.astype('uint8'), 'RGB')
        draw = ImageDraw.Draw(img, 'RGBA')
        
        height, width = frame_rgb.shape[:2]
        
        # Calcular margens laterais baseado no aspect ratio (respiro)
        margin_x = int(width * self.margin_x_percent)
        max_text_width = width - (2 * margin_x)
        
        # Calcular posição Y com base no aspect ratio ou estilo de caption
        if CAPTION_STYLE["position"] == "center":
            y = height // 2
        elif CAPTION_STYLE["position"] == "top":
            y = int(height * 0.15)
        else:  # bottom - usar position_y_percent do aspect ratio
            y = int(height * self.position_y_percent) + CAPTION_STYLE["position_offset_y"]
        
        x = width // 2 + CAPTION_STYLE["position_offset_x"]
        
        word_duration = word_end - word_start
        time_elapsed = current_time - word_start
        
        scale = self.calculate_scale(time_elapsed, word_duration)
        scaled_size = int(self.font_size * scale)
        
        # Reload font with new size
        font = self.get_font_size(scaled_size)
        
        word_color = self.get_word_color(word)
        text_upper = word.upper()
        
        # Verificar se texto cabe dentro das margens
        try:
            bbox = draw.textbbox((0, 0), text_upper, font=font)
            text_width = bbox[2] - bbox[0]
            
            # Se texto muito largo, reduzir fonte para caber com respiro
            if text_width > max_text_width:
                scale_factor = max_text_width / text_width * 0.95  # 5% de segurança
                adjusted_size = int(scaled_size * scale_factor)
                font = self.get_font_size(max(adjusted_size, 20))  # Mínimo 20px
        except Exception:
            pass  # Fallback para fonte padrão se erro
        
        if CAPTION_STYLE["outline_enabled"]:
            self.draw_text_outline(
                draw, (x, y), text_upper, font, word_color,
                CAPTION_STYLE["outline_color"], CAPTION_STYLE["outline_width"]
            )
        else:
            draw.text((x, y), text_upper, font=font, fill=word_color, anchor="mm")
        
        return np.array(img)

    def group_words_into_phrases(self, words: List[Dict], max_words: int = 4, max_chars: int = 25) -> List[Dict]:
        """
        Agrupa palavras em frases curtas para exibição mais natural.
        
        Args:
            words: Lista de palavras com timestamps
            max_words: Máximo de palavras por frase (default: 4)
            max_chars: Máximo de caracteres por frase (default: 25)
            
        Returns:
            Lista de frases com timestamps agregados
        """
        if not words:
            return []
        
        phrases = []
        current_phrase = []
        current_text = ""
        
        for word in words:
            word_text = word.get('word', '')
            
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
                current_phrase = [word]
                current_text = word_text
            else:
                current_phrase.append(word)
                current_text = new_text
        
        # Adicionar última frase
        if current_phrase:
            phrases.append({
                'word': current_text,
                'start': current_phrase[0]['start'],
                'end': current_phrase[-1]['end']
            })
        
        logger.info(f"Grouped {len(words)} words into {len(phrases)} phrases")
        return phrases

    def add_captions(self, video_path: str, transcript: List[Dict], job_id: str) -> str:
        """
        Adds captions to the video based on the transcript.
        Returns the path to the new video file.
        """
        logger.info(f"Adding captions to {video_path} for job {job_id}")
        
        # Flatten transcript to words
        words = []
        for seg in transcript:
            if 'words' in seg:
                words.extend(seg['words'])
            else:
                # Fallback: Split segment text into individual words with estimated timestamps
                text = seg.get('text', '')
                seg_words = text.split()
                if seg_words:
                    duration = seg['end'] - seg['start']
                    word_duration = duration / len(seg_words)
                    for i, w in enumerate(seg_words):
                        words.append({
                            'word': w,
                            'start': seg['start'] + (i * word_duration),
                            'end': seg['start'] + ((i + 1) * word_duration)
                        })
        
        # Sort words by start time
        words.sort(key=lambda x: x['start'])
        
        # Agrupar palavras em frases curtas para exibição mais natural
        phrases = self.group_words_into_phrases(words, max_words=4, max_chars=25)
        
        try:
            video = VideoFileClip(video_path)
            
            def process_frame(get_frame, t):
                frame = get_frame(t)
                
                # Find active phrase (frase curta agrupada)
                active_phrase = None
                for phrase in phrases:
                    if phrase['start'] <= t <= phrase['end']:
                        active_phrase = phrase
                        break
                
                if active_phrase:
                    return self.create_caption_frame(
                        frame, 
                        active_phrase['word'], 
                        t, 
                        active_phrase['start'], 
                        active_phrase['end']
                    )
                return frame

            # Apply filter
            final_video = video.fl(process_frame)
            
            # Generate unique output filename based on input
            input_stem = Path(video_path).stem
            output_filename = f"{input_stem}_captioned.mp4"
            output_path = self.output_dir / output_filename
            
            logger.info(f"Writing captioned video to {output_path}")
            final_video.write_videofile(
                str(output_path),
                codec=VIDEO_CONFIG["codec"],
                audio_codec=VIDEO_CONFIG["audio_codec"],
                preset=VIDEO_CONFIG["preset"],
                ffmpeg_params=["-pix_fmt", "yuv420p"], # Critical for browser playback
                fps=video.fps,
                threads=4 # Optional: adjust based on CPU
            )
            
            video.close()
            final_video.close()
            
            return str(output_path)

        except Exception as e:
            logger.error(f"Error adding captions: {e}")
            raise
