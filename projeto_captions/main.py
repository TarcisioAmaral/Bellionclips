#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
from pathlib import Path
from config import INPUT_DIR, OUTPUT_DIR
from transcriber import Transcriber  # ← Seu Transcriber melhorado
from video_processor import VideoProcessor

def get_video_files():
    """Lista vídeos na pasta input"""
    extensions = {'.mp4', '.avi', '.mov', '.mkv', '.webm', '.flv', '.wmv'}
    files = [f for f in os.listdir(INPUT_DIR) 
             if Path(f).suffix.lower() in extensions]
    return sorted(files)

def process_video(video_filename, transcriber):
    """Processa um vídeo completo"""
    video_path = INPUT_DIR / video_filename
    stem = video_path.stem
    
    print(f"\n{'='*80}")
    print(f"[*] PROCESSANDO: {video_filename}")
    print(f"{'='*80}")
    
    try:
        # ============ [1/4] TRANSCRIÇÃO ============
        print(f"\n[1/4] TRANSCRIÇÃO (WhisperX API)")
        print("-" * 80)
        
        result = transcriber.transcribe(str(video_path))
        
        # ============ [2/4] EXTRAÇÃO DE TIMESTAMPS ============
        print(f"\n[2/4] EXTRAÇÃO DE TIMESTAMPS")
        print("-" * 80)
        
        words_data = transcriber.extract_words_with_timestamps(result)
        
        if not words_data:
            print(f"[ERRO] Nenhuma palavra foi extraida!")
            return False
        
        # Salvar JSON
        json_output = OUTPUT_DIR / f"{stem}_timestamps.json"
        transcriber.save_transcription(words_data, str(json_output))
        
        # Preview
        transcriber.print_preview(words_data, limit=30)
        
        # ============ [3/4] RENDERIZAÇÃO DE CAPTIONS ============
        print(f"\n[3/4] RENDERIZAÇÃO DE CAPTIONS")
        print("-" * 80)
        
        processor = VideoProcessor(video_path)
        output_video = OUTPUT_DIR / f"{stem}_captioned.mp4"
        
        processor.add_captions(words_data, str(output_video))
        processor.close()
        
        # ============ [4/4] CONCLUSÃO ============
        print(f"\n[4/4] FINALIZAÇÃO")
        print("-" * 80)
        
        print(f"\n[SUCESSO]")
        print(f"   Video original: {video_path.name}")
        print(f"   Timestamps: {json_output.name}")
        print(f"   Video legendado: {output_video.name}")
        
        return True
        
    except Exception as e:
        print(f"\n[ERRO] ao processar {video_filename}:")
        print(f"   {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main function"""
    print("\n")
    print("="*80)
    print(" "*80)
    print(" CAPTIONS DINAMICAS COM WhisperX API".center(80))
    print(" "*80)
    print("="*80)
    
    # Verificar pastas
    if not INPUT_DIR.exists():
        INPUT_DIR.mkdir(parents=True, exist_ok=True)
        print(f"\n[AVISO] Pasta criada: {INPUT_DIR}")
        print("[INFO] Coloque seus videos nessa pasta!")
        return
    
    # Listar vídeos
    videos = get_video_files()
    
    if not videos:
        print(f"\n[ERRO] Nenhum video encontrado em: {INPUT_DIR}")
        return
    
    print(f"\n[INFO] VIDEOS ENCONTRADOS: {len(videos)}")
    print("-" * 80)
    for i, video in enumerate(videos, 1):
        size_mb = (INPUT_DIR / video).stat().st_size / (1024 * 1024)
        print(f"   {i}. {video:40s} ({size_mb:6.1f} MB)")
    
    # Inicializar Transcriber
    print(f"\n{'='*80}")
    print("[*] Inicializando Transcriber...")
    print(f"{'='*80}\n")
    
    transcriber = Transcriber()
    
    # Processar vídeos
    print(f"\n{'='*80}\n")
    
    successful = 0
    failed = 0
    
    for video in videos:
        if process_video(video, transcriber):
            successful += 1
        else:
            failed += 1
    
    # Resumo final
    print(f"\n\n{'='*80}")
    print(f"[RESUMO FINAL]")
    print(f"{'='*80}")
    print(f"   Sucesso: {successful}")
    print(f"   Falhas: {failed}")
    print(f"   Saida: {OUTPUT_DIR}")
    print(f"{'='*80}\n")

if __name__ == "__main__":
    main()