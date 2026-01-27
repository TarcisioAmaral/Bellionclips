import os
from pathlib import Path

# Diretórios
BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "videos_input"
OUTPUT_DIR = BASE_DIR / "videos_output"
FONTS_DIR = BASE_DIR / "assets" / "fonts"

INPUT_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)
FONTS_DIR.mkdir(exist_ok=True)

# ====== WHISPERX CONFIG ======
WHISPER_CONFIG = {
    "model": "base",  # tiny, base, small, medium, large
    "language": "pt",
    "force_cuda": False,  # Forcar uso de GPU mesmo se CPU estiver disponivel
    "batch_size_gpu": 32,  # Batch size para GPU (ajuste conforme memoria)
    "batch_size_cpu": 16,  # Batch size para CPU
}

# ====== CAPTION STYLE ======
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

# ====== CORES POR PALAVRA ======
WORD_COLORS = {
    "AQUI": (0, 255, 0),           # Verde
    "ESPECIAL": (255, 215, 0),     # Ouro
    "IMPORTANTE": (255, 69, 0),    # Laranja
}

# ====== ANIMAÇÃO POP ======
ANIMATION_CONFIG = {
    "pop_enabled": True,
    "pop_scale_start": 1.25,
    "pop_scale_end": 1.0,
    "pop_duration_ms": 120,
    "pop_easing": "ease_out_cubic",
    
    "exit_style": "cut",
    "exit_duration_ms": 0,
}

# ====== VÍDEO ======
VIDEO_CONFIG = {
    "codec": "libx264",
    "preset": "medium",
    "crf": 23,
    "audio_codec": "aac",
}

# ====== RESPONSIVE FONT SIZES BY ASPECT RATIO ======
# Configuração de tamanhos de fonte e margens proporcionais ao aspect ratio
# Garante legibilidade sem cropping e com respiro/espaço lateral adequado
ASPECT_RATIO_CONFIG = {
    "9:16": {
        "font_size": 68,
        "resolution": (1080, 1920),
        "margin_x_percent": 0.08,  # 8% de margem lateral
        "position_y_percent": 0.85,  # 85% do topo (posição bottom)
    },
    "16:9": {
        "font_size": 48,
        "resolution": (1920, 1080),
        "margin_x_percent": 0.05,  # 5% margem lateral (mais espaço horizontal)
        "position_y_percent": 0.88,  # Mais embaixo em landscape
    },
    "1:1": {
        "font_size": 60,
        "resolution": (1080, 1080),
        "margin_x_percent": 0.08,  # 8% margem lateral
        "position_y_percent": 0.82,  # Mais acima em quadrado
    },
    "4:5": {
        "font_size": 64,
        "resolution": (1080, 1350),
        "margin_x_percent": 0.08,  # 8% margem lateral
        "position_y_percent": 0.85,  # Similar ao 9:16
    },
}

def get_aspect_ratio_config(aspect_ratio: str = "9:16") -> dict:
    """
    Retorna configuração de caption para o aspect ratio especificado.
    Fallback para 9:16 se ratio não suportado.
    """
    return ASPECT_RATIO_CONFIG.get(aspect_ratio, ASPECT_RATIO_CONFIG["9:16"])