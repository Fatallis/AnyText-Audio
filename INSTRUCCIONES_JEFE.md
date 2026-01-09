# AnyText Audio 🔊 - Guía Rápida para Gerencia

Esta guía está diseñada para que puedas empezar a generar audios de alta calidad de inmediato.

## 1. El Primer Inicio (Configuración)
Asegúrate de tener instalado `uv` (herramienta de gestión) y luego ejecuta una única vez:
```bash
uv sync
```
*Esto descargará automáticamente todo lo necesario para que el sistema funcione en tu Mac.*

## 2. Cómo Ver la Aplicación
Para abrir la interfaz visual en tu navegador:
```bash
uv run streamlit run anytext_audio.py
```
Se abrirá una ventana donde podrás:
- **Escribir texto directo** o subir PDFs.
- **Convertir Excel a Audio:** Sube un Excel con cientos de filas y descarga un archivo ZIP con todos los audios en un solo clic.

## 3. Clonación de Voz (Tu voz en la IA)
Si quieres que la IA hable como alguien específico:
1. Ve a la sección **"🎤 Clonación"**.
2. Sube un pequeño audio (WAV o MP3) de esa persona (ej. un mensaje de WhatsApp).
3. La IA aprenderá el tono y lo usará para leer el texto.

## 4. Notas Importantes
- **Fechas Inteligentes:** Si escribes `12/05/2024`, la IA dirá automáticamente "doce de mayo de dos mil veinticuatro". No necesitas cambiar nada.
- **Calidad XTTS v2:** Es el modelo más avanzado disponible actualmente para español.
- **Ubicación de archivos:** Los audios se guardan en la carpeta descargas o donde tú elijas desde la app.
