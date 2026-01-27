import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
from scipy.interpolate import interp1d
from config import (
    CAPTION_STYLE, ANIMATION_CONFIG, WORD_COLORS, FONTS_DIR, 
    ASPECT_RATIO_CONFIG, get_aspect_ratio_config
)

class CaptionRenderer:
    def __init__(self, aspect_ratio: str = "9:16"):
        """
        Inicializa o CaptionRenderer com configuração responsiva ao aspect ratio.
        
        Args:
            aspect_ratio: Proporção do vídeo (9:16, 16:9, 1:1, 4:5)
        """
        self.aspect_ratio = aspect_ratio
        self.ar_config = get_aspect_ratio_config(aspect_ratio)
        
        # Usar font_size do aspect ratio, com fallback para CAPTION_STYLE
        self.font_size = self.ar_config.get("font_size", CAPTION_STYLE["font_size"])
        self.margin_x_percent = self.ar_config.get("margin_x_percent", 0.08)
        self.position_y_percent = self.ar_config.get("position_y_percent", 0.85)
        
        self.font = self._load_font()
        
        print(f"[OK] CaptionRenderer inicializado para aspect ratio {aspect_ratio}")
        print(f"     Font size: {self.font_size}px, Margem X: {self.margin_x_percent*100}%")
    
    def _load_font(self):
        """Carrega font Komika Axis, senão tenta outras"""
        font_paths = [
            "assets/fonts/KomikaAxis.ttf", # prioridade
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "C:\\Windows\\Fonts\\arialbd.ttf",
            "C:\\Windows\\Fonts\\arial.ttf",
            "/Library/Fonts/Arial.ttf",
            "/System/Library/Fonts/Arial.ttf",
        ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    print(f"[OK] Fonte carregada: {font_path}")
                    return ImageFont.truetype(font_path, self.font_size)
                except:
                    continue
        print("[AVISO] Font nao encontrada, usando padrao")
        return ImageFont.load_default()
    
    def get_font_size(self, size):
        """Retorna fonte Komika Axis se disponível, senão tenta outras com tamanho específico"""
        font_path = None
        paths = [
            "assets/fonts/KomikaAxis.ttf", # prioridade
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "C:\\Windows\\Fonts\\arialbd.ttf",
            "/Library/Fonts/Arial.ttf",
        ]
        for p in paths:
            if os.path.exists(p):
                font_path = p
                break
        if font_path:
            try:
                return ImageFont.truetype(font_path, size)
            except:
                pass
        return ImageFont.load_default()

    
    def _ease_out_cubic(self, t):
        """Easing function: ease out cubic"""
        t = 1 - t
        return 1 - (t ** 3)
    
    def _ease_in_quad(self, t):
        """Easing function: ease in quadratic"""
        return t ** 2
    
    def get_easing(self, easing_name):
        """Retorna função de easing"""
        easing_funcs = {
            "ease_out_cubic": self._ease_out_cubic,
            "ease_in_quad": self._ease_in_quad,
            "linear": lambda t: t,
        }
        return easing_funcs.get(easing_name, lambda t: t)
    
    def calculate_scale(self, time_elapsed, word_duration):
        """
        Calcula escala para animação pop
        
        time_elapsed: tempo desde o início da palavra
        word_duration: duração total da palavra
        """
        pop_duration = ANIMATION_CONFIG["pop_duration_ms"] / 1000.0
        
        # Se ainda está no período de pop
        if time_elapsed < pop_duration:
            progress = time_elapsed / pop_duration
            easing = self.get_easing(ANIMATION_CONFIG["pop_easing"])
            ease_progress = easing(progress)
            
            scale_start = ANIMATION_CONFIG["pop_scale_start"]
            scale_end = ANIMATION_CONFIG["pop_scale_end"]
            
            scale = scale_start + (scale_end - scale_start) * ease_progress
            return scale
        
        return 1.0  # Tamanho normal após pop
    
    def get_word_color(self, word):
        """Retorna cor da palavra (customizada ou padrão)"""
        # Verificar cores customizadas
        for key, color in WORD_COLORS.items():
            if key.lower() in word.lower():
                return color
        
        # Retorna cor padrão
        return CAPTION_STYLE["font_color"]
    
    def draw_text_outline(self, draw, position, text, font, fill_color, outline_color, outline_width):
        """Desenha texto com contorno"""
        x, y = position
        
        # Desenhar contorno
        for adj_x in range(-outline_width, outline_width + 1):
            for adj_y in range(-outline_width, outline_width + 1):
                if adj_x != 0 or adj_y != 0:
                    draw.text(
                        (x + adj_x, y + adj_y),
                        text,
                        font=font,
                        fill=outline_color,
                        anchor="mm",
                    )
        
        # Desenhar texto principal
        draw.text(
            position,
            text,
            font=font,
            fill=fill_color,
            anchor="mm",
        )
    
    def create_caption_frame(self, frame_rgb, word, current_time, word_start, word_end):
        """
        Cria frame com legenda animada com margens responsivas ao aspect ratio.
        
        frame_rgb: numpy array RGB do frame
        word: palavra a renderizar
        current_time: tempo atual em segundos
        word_start, word_end: timestamps da palavra
        """
        # Converter para PIL Image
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
        
        # Calcular animação
        word_duration = word_end - word_start
        time_elapsed = current_time - word_start
        
        # Escala da animação pop
        scale = self.calculate_scale(time_elapsed, word_duration)
        
        # Fonte com escala
        scaled_size = int(self.font_size * scale)
        font = self.get_font_size(scaled_size)
        
        # Cor da palavra
        word_color = self.get_word_color(word)
        
        # Verificar se texto cabe dentro das margens
        text_upper = word.upper()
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
        
        # Desenhar com contorno
        if CAPTION_STYLE["outline_enabled"]:
            self.draw_text_outline(
                draw,
                (x, y),
                text_upper,
                font,
                word_color,
                CAPTION_STYLE["outline_color"],
                CAPTION_STYLE["outline_width"],
            )
        else:
            draw.text(
                (x, y),
                text_upper,
                font=font,
                fill=word_color,
                anchor="mm",
            )
        
        return np.array(img)