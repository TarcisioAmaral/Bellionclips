from PIL import Image, ImageDraw, ImageFont
import numpy as np
from config import VIDEO_CONFIG, ANIMATION_CONFIG
import os

class CaptionGenerator:
    def __init__(self):
        self.font_size = VIDEO_CONFIG["font_size"]
        self.font_color = VIDEO_CONFIG["font_color"]
        self.outline_color = VIDEO_CONFIG["outline_color"]
        self.outline_width = VIDEO_CONFIG["outline_width"]
        self.position = VIDEO_CONFIG["position"]
        
    def get_font(self, size=None):
        """
        Carrega fonte disponível no sistema
        """
        size = size or self.font_size
        
        # Tenta carregar fontes comuns
        font_paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",  # Linux
            "C:\\Windows\\Fonts\\arial.ttf",  # Windows
            "/Library/Fonts/Arial.ttf",  # macOS
        ]
        
        for font_path in font_paths:
            if os.path.exists(font_path):
                try:
                    return ImageFont.truetype(font_path, size)
                except:
                    pass
        
        return ImageFont.load_default()
    
    def get_text_bbox(self, text, font):
        """
        Calcula bounding box do texto
        """
        img = Image.new('RGBA', (1, 1))
        draw = ImageDraw.Draw(img)
        bbox = draw.textbbox((0, 0), text, font=font)
        return bbox
    
    def draw_text_with_outline(self, draw, position, text, font):
        """
        Desenha texto com contorno
        """
        x, y = position
        
        # Desenha contorno (preto)
        for adj_x in range(-self.outline_width, self.outline_width + 1):
            for adj_y in range(-self.outline_width, self.outline_width + 1):
                if adj_x != 0 or adj_y != 0:
                    draw.text(
                        (x + adj_x, y + adj_y),
                        text,
                        font=font,
                        fill=self.outline_color,
                        anchor="mm"
                    )
        
        # Desenha texto principal (branco)
        draw.text(
            position,
            text,
            font=font,
            fill=self.font_color,
            anchor="mm"
        )
    
    def create_frame_with_caption(self, frame_array, word, frame_number, 
                                  current_time, word_start, word_end, 
                                  total_frames, fps):
        """
        Cria frame com legenda animada
        """
        img = Image.fromarray(frame_array.astype('uint8'))
        draw = ImageDraw.Draw(img, 'RGBA')
        
        width, height = img.size
        
        # Posição Y baseada na configuração
        if self.position == "bottom":
            y = int(height * 0.85)
        elif self.position == "top":
            y = int(height * 0.15)
        else:  # center
            y = height // 2
        
        x = width // 2
        
        # Calcular escala de animação (Pop)
        progress = (current_time - word_start) / max(word_end - word_start, 0.001)
        progress = np.clip(progress, 0, 1)
        
        # Animação Pop: começa em 115% e vai para 100%
        pop_progress = min(progress / (ANIMATION_CONFIG["pop_duration"] * fps / 1000), 1)
        scale = np.interp(pop_progress, [0, 1], 
                         [ANIMATION_CONFIG["pop_scale"], 1.0])
        
        # Obter fonte com tamanho ajustado
        current_font_size = int(self.font_size * scale)
        font = self.get_font(current_font_size)
        
        # Desenhar texto com contorno
        self.draw_text_with_outline(draw, (x, y), word, font)
        
        return np.array(img)