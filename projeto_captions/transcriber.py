import whisperx
import json
from config import WHISPER_CONFIG, OUTPUT_DIR
from pathlib import Path
import torch
import time

class Transcriber:
    def __init__(self):
        """Inicializa WhisperX Local"""
        print("[OK] Transcriber WhisperX (Local) inicializado\n")
        
        # Detectar device e configurar GPU
        force_cuda = WHISPER_CONFIG.get("force_cuda", False)
        
        if torch.cuda.is_available() or force_cuda:
            if not torch.cuda.is_available() and force_cuda:
                print("[AVISO] GPU forçada mas CUDA não disponível! Usando CPU.")
                self.device = "cpu"
                self.compute_type = "float32"
                self.batch_size = WHISPER_CONFIG.get("batch_size_cpu", 16)
            else:
                self.device = "cuda"
                gpu_name = torch.cuda.get_device_name(0)
                gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)
                print(f"[OK] GPU NVIDIA detectada (CUDA)")
                print(f"   GPU: {gpu_name}")
                print(f"   Memoria GPU: {gpu_memory:.1f} GB")
                self.compute_type = "float16"  # Mais rapido na GPU
                self.batch_size = WHISPER_CONFIG.get("batch_size_gpu", 32)
        else:
            self.device = "cpu"
            print("[INFO] Usando CPU (considere usar GPU)")
            self.compute_type = "float32"
            self.batch_size = WHISPER_CONFIG.get("batch_size_cpu", 16)
        
        self.model_name = WHISPER_CONFIG["model"]
        self.language = WHISPER_CONFIG["language"]
        
        print(f"   Modelo: {self.model_name}")
        print(f"   Idioma: {self.language}")
        print(f"   Device: {self.device}")
        print(f"   Compute Type: {self.compute_type}")
        print(f"   Batch Size: {self.batch_size}\n")
        
        # Carregar modelo
        print("[*] Carregando modelo WhisperX...")
        start = time.time()
        
        self.model = whisperx.load_model(
            self.model_name,
            device=self.device,
            compute_type=self.compute_type,
            language=self.language
        )
        
        elapsed = time.time() - start
        print(f"[OK] Modelo carregado em {elapsed:.2f}s\n")
    
    def transcribe(self, video_path):
        """
        Transcreve vídeo com WhisperX local
        Retorna resultado com timestamps PRECISOS por palavra
        """
        print(f"[*] Transcrevendo: {Path(video_path).name}")
        
        try:
            # Step 1: Transcrever
            print("[*] Etapa 1: Transcricao...")
            start = time.time()
            
            result = self.model.transcribe(
                str(video_path),
                batch_size=self.batch_size,
                language=self.language
            )
            
            elapsed = time.time() - start
            print(f"   [OK] Concluido em {elapsed:.2f}s")
            
            # Step 2: Alinhar (CRÍTICO para timestamps precisos)
            print("[*] Etapa 2: Alinhando timestamps...")
            start = time.time()
            
            model_a, metadata = whisperx.load_align_model(
                language_code=self.language,
                device=self.device
            )
            
            aligned_result = whisperx.align(
                result["segments"],
                model_a,
                metadata,
                str(video_path),
                device=self.device,
                return_char_alignments=False
            )
            
            # Atualizar o resultado com os segmentos alinhados
            result["segments"] = aligned_result["segments"]
            
            elapsed = time.time() - start
            print(f"   [OK] Concluido em {elapsed:.2f}s\n")
            
            # Debug
            self._debug_response(result)
            
            return result
            
        except Exception as e:
            print(f"[ERRO] ERRO na transcricao: {str(e)}")
            raise
    
    def _debug_response(self, result):
        """Debug da resposta"""
        print("="*80)
        print("[DEBUG] DEBUG - RESPOSTA DO WhisperX")
        print("="*80)
        
        print(f"\n[INFO] Chaves: {list(result.keys())}")
        
        if "segments" in result:
            segs = result["segments"]
            print(f"[OK] Segmentos: {len(segs)}")
            
            total_words = 0
            for i, seg in enumerate(segs[:3]):
                print(f"\n   Segmento {i+1}:")
                print(f"      Texto: {seg.get('text', '')[:60]}...")
                print(f"      Tempo: {seg.get('start', 0):.2f}s - {seg.get('end', 0):.2f}s")
                
                if "words" in seg and seg["words"]:
                    words = seg["words"]
                    print(f"      Palavras: {len(words)}")
                    total_words += len(words)
                    
                    # Primeiras 3
                    for word in words[:3]:
                        print(f"         - {word['word']:15s} {word['start']:.3f}s - {word['end']:.3f}s")
            
            if len(segs) > 3:
                print(f"\n   ... (+{len(segs) - 3} segmentos)")
            
            print(f"\n[INFO] Total de palavras: {total_words}")
        
        print("="*80 + "\n")
    
    def extract_words_with_timestamps(self, result):
        """
        Extrai palavras com timestamps PRECISOS do WhisperX
        """
        words_data = []
        
        print("[*] Extraindo palavras com timestamps...\n")
        
        if "segments" not in result or not result["segments"]:
            print("[ERRO] ERRO: Nenhum segmento encontrado!")
            return []
        
        print(f"[*] Processando {len(result['segments'])} segmentos...\n")
        
        total_words = 0
        
        for segment_idx, segment in enumerate(result["segments"]):
            if not isinstance(segment, dict):
                continue
            
            # Se tem words com timestamps precisos (ideal!)
            if "words" in segment and segment["words"]:
                for word_info in segment["words"]:
                    if isinstance(word_info, dict) and "word" in word_info:
                        try:
                            word = word_info["word"].strip()
                            start = float(word_info["start"])
                            end = float(word_info["end"])
                            
                            if word and end > start:
                                words_data.append({
                                    "word": word,
                                    "start": start,
                                    "end": end,
                                    "confidence": word_info.get("confidence", 1.0),
                                })
                                total_words += 1
                        except (ValueError, TypeError):
                            continue
            
            # Fallback: dividir texto
            elif "text" in segment:
                self._process_segment_text(words_data, segment)
                total_words += len(segment.get("text", "").split())
        
        print(f"[OK] Extracao Concluida:")
        print(f"   Total de palavras: {total_words}")
        
        if words_data:
            duration = words_data[-1]["end"]
            print(f"   Duracao: {duration:.2f}s")
            print(f"   Media: {len(words_data)/max(duration, 0.1):.1f} palavras/segundo\n")
        else:
            print(f"   [ALERTA] Nenhuma palavra extraida!\n")
        
        return words_data
    
    def _process_segment_text(self, words_data, segment):
        """Helper: processa texto de um segmento"""
        text = segment.get("text", "").strip()
        seg_start = float(segment.get("start", 0))
        seg_end = float(segment.get("end", 0))
        
        palavras = [p.strip() for p in text.split() if p.strip()]
        
        if not palavras or seg_end <= seg_start:
            return
        
        dur_total = seg_end - seg_start
        dur_por_palavra = dur_total / len(palavras)
        
        for i, palavra in enumerate(palavras):
            words_data.append({
                "word": palavra,
                "start": seg_start + (i * dur_por_palavra),
                "end": seg_start + ((i + 1) * dur_por_palavra),
                "confidence": 0.9,
            })
    
    def save_transcription(self, words_data, output_path):
        """Salva transcrição"""
        if not words_data:
            print("[ERRO] Nenhuma palavra para salvar!")
            return
        
        output_dict = {
            "metadata": {
                "total_words": len(words_data),
                "duration": words_data[-1]["end"] if words_data else 0,
                "method": "WhisperX Local (Aligned)",
                "first_word": words_data[0]["word"] if words_data else "",
                "last_word": words_data[-1]["word"] if words_data else "",
            },
            "words": words_data
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_dict, f, ensure_ascii=False, indent=2)
        
        print(f"[OK] Transcricao salva: {Path(output_path).name}")
        print(f"   Total: {len(words_data)} palavras")
        if words_data:
            print(f"   Duracao: {words_data[-1]['end']:.2f}s")
            print(f"   Primeiro: '{words_data[0]['word']}'")
            print(f"   Ultimo: '{words_data[-1]['word']}'\n")
    
    def print_preview(self, words_data, limit=40):
        """Preview da transcrição"""
        if not words_data:
            print("[ERRO] Sem palavras para preview!\n")
            return
        
        print("\n[PREVIEW] PREVIEW DA TRANSCRICAO:")
        print("-" * 100)
        print(f"{'#':>3} | {'PALAVRA':25} | {'INÍCIO':>10} | {'FIM':>10} | {'DURAÇÃO':>8} | {'CONFIANÇA':>10}")
        print("-" * 100)
        
        for i, word_data in enumerate(words_data[:limit], 1):
            word = word_data['word']
            start = word_data['start']
            end = word_data['end']
            duration = end - start
            conf = word_data.get('confidence', 1.0)
            
            print(f"{i:3d} | {word:25s} | {start:10.3f}s | {end:10.3f}s | {duration:8.3f}s | {conf:9.0%}")
        
        if len(words_data) > limit:
            print(f"... (+{len(words_data) - limit} palavras)\n")
        
        print("-" * 100 + "\n")