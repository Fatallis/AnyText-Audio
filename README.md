# AnyText Audio 🔊

AnyText Audio es una herramienta profesional de conversión de texto a voz (TTS) de alta fidelidad, diseñada para procesar desde textos individuales hasta archivos complejos (PDF, EPUB) y bases de datos en Excel.

## Características Principales

- **XTTS v2 de Alta Fidelidad:** Calidad de voz asombrosa y soporte multilingüe.
- **Clonación de Voz:** Genera audios con una voz específica subiendo una muestra de solo 6-10 segundos.
- **Procesamiento por Lote (Excel):** Procesa columnas enteras de texto desde archivos Excel y descarga los audios en un archivo ZIP.
- **Normalización Inteligente:** Conversión automática de fechas (DD/MM/AAAA) a lenguaje natural para una narración fluida.
- **Soporte de Documentos:** Extracción de texto directa de PDFs y Ebooks (EPUB).

## Requisitos del Sistema

- **Python:** 3.11
- **FFmpeg:** Necesario para el procesamiento de audio.
  - MacOS: `brew install ffmpeg`
  - Windows/Linux: Ver guías oficiales de FFmpeg.

## Instalación

Este proyecto utiliza `uv` para una gestión ultra-rápida de dependencias.

1. Instalar dependencias fijadas y compatibles:
   ```bash
   uv sync
   ```

## Uso

### 1. Interfaz Visual (Streamlit)
Ideal para uso diario y carga de archivos:
```bash
uv run streamlit run anytext_audio.py
```

### 2. Procesamiento Programático (Batch)
Para automatizar grandes volúmenes de datos en Excel:
```bash
uv run python batch_process.py --excel datos.xlsx --column "Texto" --out carpeta_resultados
```

## Estructura del Proyecto

- `anytext_audio.py`: Aplicación principal (UI).
- `tts_core.py`: Lógica central del motor TTS y normalización.
- `batch_process.py`: Script para automatización por lotes.
- `bootstrap.py`: Corrector de rutas y seguridad del sistema.
- `pyproject.toml`: Configuración de dependencias (Fijado en Torch 2.4.1).

## Notas Técnicas

- **Persistencia:** Los modelos se guardan automáticamente en la carpeta de usuario para evitar errores de permisos.
- **Compatibilidad:** Se ha fijado la versión de PyTorch a 2.4.1 para garantizar la compatibilidad con el hardware Apple Silicon y evitar dependencias rotas (`torchcodec`).
