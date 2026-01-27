# -*- coding: utf-8 -*-
"""
Client simples para o WhisperX API Server.

Este script envia áudios para o endpoint:
    POST /v1/audio/transcriptions

e foi pensado para:

- Rodar contra o whisperx-api-server (CPU ou CUDA) na porta 9000
- Suportar:
    - align (alinhamento de palavras)
    - diarize (identificação de oradores)
    - granularidade por segmento/palavra
    - task: transcribe (mesmo idioma) ou translate (para inglês)
    - prompt inicial (initial_prompt)
    - hotwords (palavras que o modelo deve favorecer)
    - diferentes formatos de saída (json, verbose_json, srt, vtt, etc.)
    - salvamento direto em arquivo UTF-8, com JSON pretty

---------------------------------------------------------------------------

EXPLICAÇÃO DOS PARÂMETROS RELEVANTES (lado Whisper / ASR)
---------------------------------------------------------------------------

1) temperature / temperatures
   - Controla o "grau de aleatoriedade" da decodificação, igual em modelos de texto.
   - No lado do servidor, isso aparece como "temperatures" (às vezes lista).
   - Neste client, usamos um float "temperature" único.

   Recomendações práticas:
   - 0.0  → saída mais determinística, conservadora (bom para jornal, política, notícias).
   - 0.2–0.5 → pode ajudar em trechos com áudio muito ruim, mas aumenta risco do modelo "inventar".
   - >0.5 → geralmente não é desejado para transcrição séria.

   Aqui o default é 0.0.

2) initial_prompt (no client: --prompt)
   - É um texto passado ao modelo no início da transcrição.
   - Serve como contexto:
       * Ensinar vocabulário (nomes, siglas, expressões).
       * Fixar o tema ou o tipo de programa.
       * Reduzir confusões em palavras parecidas.

   Exemplo de uso:
       --prompt "Programa jornalístico sobre política brasileira. Nomes: Luiz Inácio Lula da Silva, Jorge Messias, Supremo Tribunal Federal, Senado Federal, Comissão de Constituição e Justiça, Rádio Itatiaia."

   O servidor registra isso como "initial_prompt" nas opções.

3) hotwords
   - Lista/texto com palavras que devem ser favorecidas na decodificação.
   - Ajuda o modelo a "puxar" para essas palavras quando o áudio é ambíguo.
   - Muito útil para:
       * Nomes próprios
       * Siglas
       * Termos técnicos
       * Nomes de cidades, partidos, programas, etc.

   Exemplo:
       --hotwords "Lula, Jorge Messias, STF, CCJ, Senado, Itatiaia, Belo Horizonte"

   No log do servidor, isso aparece como "hotwords".

4) task
   - Define o "modo" de operação do modelo de áudio:
       * task="transcribe" → transcreve no MESMO idioma do áudio.
           Ex.: áudio em PT → texto em PT.
       * task="translate" → traduz para inglês.
           Ex.: áudio em PT → texto em EN.

   Para uso típico (noticiário em português para análise política), mantenha:
       --task transcribe

---------------------------------------------------------------------------

FORMATO DE SAÍDA
---------------------------------------------------------------------------

- json:
    - Apenas o texto plano (ou uma versão simples do resultado).
    - Bom para casos básicos, mas não traz tudo de segmentos/palavras.

- verbose_json:
    - Estrutura completa com segments, palavras, timestamps, speakers, etc.
    - Ideal para pipelines de análise (ETL, indexação em ElasticSearch, etc.).

- vtt_json:
    - Variação em JSON mais próxima do formato de legendas WebVTT.

- text:
    - Só o texto concatenado.

- srt:
    - Legenda SRT padrão (para players, editores de vídeo, etc.).

- vtt:
    - Legenda WebVTT.

- aud:
    - Podem existir outros usos específicos, dependendo do servidor.

Este client:
- Quando a saída é JSON-like (json, verbose_json, vtt_json):
    * imprime ou grava o arquivo em UTF-8,
    * com indentação (pretty) se usar --output.

---------------------------------------------------------------------------

SUGESTÃO DE USO PARA SEU CONTEXTO (POLÍTICA / JORNALISMO)
---------------------------------------------------------------------------

Exemplo para política/jornalismo (PT-BR, com diarização, timestamps por segmento e palavra,
JSON verbose pronto para pipeline):

    python client.py ^
      --file indicacao.mp3 ^
      --language pt ^
      --task transcribe ^
      --diarize ^
      --granularity both ^
      --response-format verbose_json ^
      --prompt "Programa jornalístico sobre política brasileira. Nomes: Luiz Inácio Lula da Silva, Jorge Messias, Supremo Tribunal Federal, Senado Federal, Comissão de Constituição e Justiça, Rádio Itatiaia." ^
      --hotwords "Lula, Jorge Messias, STF, Supremo, CCJ, Senado, Itatiaia, Edilene Lopes" ^
      --output indicacao_diarize_verbose.json

Exemplo atual dos testes:

python client.py --file indicacao.mp3 --language pt --diarize --granularity both --response-format verbose_json --output indicacao_diarize_verbose.json

Isso irá gerar um JSON UTF-8 indentado com:
- segments[*].start / end
- segments[*].speaker
- segments[*].text
- segments[*].words[*] (palavra, start, end, speaker)

Pronto para alimentar o restante do seu pipeline.
"""

import argparse
import json
import os
import sys
from typing import List

import requests

# Garante que tudo que for impresso vá em UTF-8 (inclusive com redirecionamento ">")
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    # Em versões mais antigas do Python ou ambientes exóticos, simplesmente ignora
    pass


def build_form_data(
    model: str | None,
    language: str | None,
    prompt: str | None,
    response_format: str,
    temperature: float,
    granularities: List[str],
    stream: bool,
    hotwords: str | None,
    suppress_numerals: bool,
    highlight_words: bool,
    align: bool,
    diarize: bool,
    chunk_size: int,
    task: str,
):
    """
    Monta o corpo multipart/form-data de acordo com o que o servidor espera.
    Observação importante: timestamp_granularities é enviado como "timestamp_granularities[]".
    """
    data = []

    if model:
        data.append(("model", model))
    if language:
        data.append(("language", language))
    if prompt:
        # Mapeia para initial_prompt no backend (depende da implementação do servidor)
        data.append(("prompt", prompt))

    data.append(("response_format", response_format))
    data.append(("temperature", str(temperature)))

    # timestamp_granularities[] → o servidor usa form.getlist("timestamp_granularities[]")
    for g in granularities:
        data.append(("timestamp_granularities[]", g))

    # flags booleanas em string "true"/"false" (FastAPI converte)
    data.append(("stream", "true" if stream else "false"))
    if hotwords:
        data.append(("hotwords", hotwords))

    data.append(("suppress_numerals", "true" if suppress_numerals else "false"))
    data.append(("highlight_words", "true" if highlight_words else "false"))
    data.append(("align", "true" if align else "false"))
    data.append(("diarize", "true" if diarize else "false"))
    data.append(("chunk_size", str(chunk_size)))
    data.append(("task", task))

    return data


def transcribe(
    base_url: str,
    audio_path: str,
    model: str | None = None,
    language: str | None = None,
    prompt: str | None = None,
    response_format: str = "json",
    temperature: float = 0.0,
    granularities: List[str] | None = None,
    stream: bool = False,
    hotwords: str | None = None,
    suppress_numerals: bool = True,
    highlight_words: bool = False,
    align: bool = True,
    diarize: bool = False,
    chunk_size: int = 30,
    task: str = "transcribe",
):
    """
    Faz a chamada POST /v1/audio/transcriptions.

    Retorna:
        - Se response_format em {json, verbose_json, vtt_json}: dict
        - Caso contrário: string (texto, srt, vtt, etc.)
    """
    if granularities is None or len(granularities) == 0:
        granularities = ["segment"]

    url = base_url.rstrip("/") + "/v1/audio/transcriptions"

    if not os.path.isfile(audio_path):
        raise FileNotFoundError(f"Arquivo de áudio não encontrado: {audio_path}")

    form_data = build_form_data(
        model=model,
        language=language,
        prompt=prompt,
        response_format=response_format,
        temperature=temperature,
        granularities=granularities,
        stream=stream,
        hotwords=hotwords,
        suppress_numerals=suppress_numerals,
        highlight_words=highlight_words,
        align=align,
        diarize=diarize,
        chunk_size=chunk_size,
        task=task,
    )

    # Tenta inferir tipo MIME simples (não é crítico, servidor só precisa do binário)
    filename = os.path.basename(audio_path)
    ext = os.path.splitext(filename)[1].lower()
    mime = {
        ".wav": "audio/wav",
        ".mp3": "audio/mpeg",
        ".m4a": "audio/mp4",
        ".flac": "audio/flac",
        ".ogg": "audio/ogg",
        ".webm": "audio/webm",
    }.get(ext, "application/octet-stream")

    with open(audio_path, "rb") as f:
        files = {
            "file": (filename, f, mime),
        }

        resp = requests.post(url, data=form_data, files=files, timeout=600)

    if resp.status_code != 200:
        # Tenta mostrar erro amigável
        try:
            err = resp.json()
        except Exception:
            err = resp.text
        raise RuntimeError(f"Erro na requisição ({resp.status_code}): {err}")

    # Para formatos "estruturados", devolvemos o JSON já decodificado
    if response_format in ("json", "verbose_json", "vtt_json"):
        return resp.json()
    else:
        # text, srt, vtt, aud...
        return resp.text


def main():
    parser = argparse.ArgumentParser(description="Cliente para WhisperX API Server")

    parser.add_argument(
        "--url",
        default="http://localhost:9000",
        help="URL base do servidor (default: http://localhost:9000)",
    )
    parser.add_argument(
        "--file",
        required=True,
        help="Caminho do arquivo de áudio (wav, mp3, m4a, etc.)",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Nome do modelo Whisper (por padrão usa o config.whisper.model do servidor)",
    )
    parser.add_argument(
        "--language",
        default="pt",
        help="Idioma da transcrição (default: pt)",
    )
    parser.add_argument(
        "--prompt",
        default=None,
        help="Prompt inicial (initial_prompt) para guiar a transcrição (contexto, nomes, tema, etc.).",
    )
    parser.add_argument(
        "--response-format",
        default="json",
        choices=["json", "verbose_json", "vtt_json", "text", "srt", "vtt", "aud"],
        help="Formato de resposta (default: json)",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.0,
        help="Temperatura da transcrição (default: 0.0 - mais determinístico).",
    )
    parser.add_argument(
        "--granularity",
        default="segment",
        choices=["segment", "word", "both"],
        help='Granularidade dos timestamps: "segment", "word" ou "both" (segment+word). Default: segment',
    )
    parser.add_argument(
        "--stream",
        action="store_true",
        help="Habilita stream (no servidor atual está marcado como não funcional, mas mantido por compatibilidade).",
    )
    parser.add_argument(
        "--hotwords",
        default=None,
        help="Hotwords (palavras/siglas/nome próprios que o modelo deve favorecer).",
    )
    parser.add_argument(
        "--no-suppress-numerals",
        action="store_true",
        help="Desabilita suppress_numerals (por padrão é True).",
    )
    parser.add_argument(
        "--highlight-words",
        action="store_true",
        help="Destacar palavras na saída (útil para srt/vtt).",
    )
    parser.add_argument(
        "--no-align",
        action="store_true",
        help="Desabilita alinhamento (align=False).",
    )
    parser.add_argument(
        "--diarize",
        action="store_true",
        help="Habilita diarização (diarize=True).",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=30,
        help="Tamanho do chunk em segundos para processamento (default: 30).",
    )
    parser.add_argument(
        "--task",
        default="transcribe",
        choices=["transcribe", "translate"],
        help='Task do Whisper: "transcribe" (mesmo idioma) ou "translate" (para inglês). Default: transcribe.',
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Se definido, salva a saída neste arquivo (UTF-8). JSON sai pretty (indent=2).",
    )

    args = parser.parse_args()

    # Monta granularities conforme opção
    if args.granularity == "segment":
        granularities = ["segment"]
    elif args.granularity == "word":
        granularities = ["word"]
    else:  # both
        granularities = ["segment", "word"]

    suppress_numerals = not args.no_suppress_numerals
    align = not args.no_align
    diarize = args.diarize

    try:
        result = transcribe(
            base_url=args.url,
            audio_path=args.file,
            model=args.model,
            language=args.language,
            prompt=args.prompt,
            response_format=args.response_format,
            temperature=args.temperature,
            granularities=granularities,
            stream=args.stream,
            hotwords=args.hotwords,
            suppress_numerals=suppress_numerals,
            highlight_words=args.highlight_words,
            align=align,
            diarize=diarize,
            chunk_size=args.chunk_size,
            task=args.task,
        )
    except Exception as e:
        print(f"[ERRO] {e}", file=sys.stderr)
        sys.exit(1)

    # Se pediu para salvar em arquivo, grava em UTF-8 e pretty se for JSON
    if args.output:
        try:
            with open(args.output, "w", encoding="utf-8") as f:
                if args.response_format in ("json", "verbose_json", "vtt_json"):
                    json.dump(result, f, ensure_ascii=False, indent=2)
                else:
                    f.write(result)
        except Exception as e:
            print(f"[ERRO ao salvar arquivo de saída] {e}", file=sys.stderr)
            sys.exit(1)

        print(f"[OK] Saída salva em: {args.output}")
    else:
        # Imprime resultado em UTF-8
        if args.response_format in ("json", "verbose_json", "vtt_json"):
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            # srt, vtt, text, aud...
            print(result)


if __name__ == "__main__":
    main()
