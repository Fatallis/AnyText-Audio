import os
import torch
import warnings
import re
from pathlib import Path
from TTS.api import TTS
import fitz  # PyMuPDF
from ebooklib import epub
from bs4 import BeautifulSoup
import pydub

class AnyTextAudioCore:
    def __init__(self, model_name="tts_models/multilingual/multi-dataset/xtts_v2"):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model_name = model_name
        self.tts = None
        
        # Meses para normalización de fechas
        self.meses = [
            "enero", "febrero", "marzo", "abril", "mayo", "junio",
            "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
        ]

    def normalize_text(self, text):
        """
        Normaliza el texto para mejorar la pronunciación:
        - Convierte fechas DD/MM/AAAA a texto natural.
        - Limpia espacios extra.
        """
        if not text:
            return ""
        
        # 1. Normalizar fechas (DD/MM/AAAA o DD-MM-AAAA)
        # Regex para capturar fechas
        date_pattern = r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})'
        
        def replace_date(match):
            day = int(match.group(1))
            month = int(match.group(2))
            year = int(match.group(3))
            
            if 1 <= month <= 12:
                month_name = self.meses[month-1]
                return f"{day} de {month_name} de {year}"
            return match.group(0) # Si no es un mes válido, dejar igual

        text = re.sub(date_pattern, replace_date, text)
        
        # 2. Limpieza básica
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text

    def load_model(self, model_name=None):
        if model_name:
            if self.tts and self.model_name == model_name:
                return
            self.model_name = model_name
            self.tts = None # Reset to reload

        if self.tts is None:
            print(f"Loading model {self.model_name} on {self.device}...")
            self.tts = TTS(self.model_name).to(self.device)
            print("Model loaded successfully.")

    def get_speakers(self):
        try:
            if self.tts is None:
                return []
            
            # 1. Check direct tts.speakers list
            if hasattr(self.tts, "speakers") and self.tts.speakers:
                return sorted(self.tts.speakers)
            
            # 2. Check in synthesizer -> tts_model -> speaker_manager
            if hasattr(self.tts, "synthesizer"):
                synth = self.tts.synthesizer
                if hasattr(synth, "tts_model") and hasattr(synth.tts_model, "speaker_manager"):
                    mgr = synth.tts_model.speaker_manager
                    if mgr and hasattr(mgr, "speakers") and mgr.speakers:
                        return sorted(list(mgr.speakers.keys()))
                    if mgr and hasattr(mgr, "speaker_names") and mgr.speaker_names:
                        return sorted(list(mgr.speaker_names))

            # 3. Check direct speaker_manager (unlikely but safe)
            if hasattr(self.tts, "speaker_manager") and self.tts.speaker_manager:
                mgr = self.tts.speaker_manager
                if hasattr(mgr, "speakers") and mgr.speakers:
                    return sorted(list(mgr.speakers.keys()))

        except Exception as e:
            print(f"DEBUG: Error getting speakers: {e}")
        return []

    def extract_text_from_pdf(self, pdf_path):
        text = ""
        with fitz.open(pdf_path) as doc:
            for page in doc:
                text += page.get_text()
        return text

    def extract_text_from_epub(self, epub_path):
        book = epub.read_epub(epub_path)
        text = ""
        for item in book.get_items():
            if item.get_type() == 9: # ITEM_DOCUMENT
                soup = BeautifulSoup(item.get_content(), 'html.parser')
                text += soup.get_text()
        return text

    def generate_audio(self, text, speaker=None, speaker_wav=None, language="es", output_path="output.wav"):
        self.load_model()
        
        # Normalizar texto (Novedad)
        text = self.normalize_text(text)
        
        if len(text) > 10000:
            text = text[:10000]
            print("Warning: Text too long, truncated to 10000 characters for v0.1")

        # Check if model is multi-speaker
        is_multi_speaker = bool(self.get_speakers())
        
        # Pick a default speaker if model is multi-speaker and none provided
        if is_multi_speaker and not speaker and not speaker_wav:
             speakers = self.get_speakers()
             if speakers:
                 speaker = speakers[0]
                 print(f"DEBUG: Auto-selected speaker: {speaker}")
        
        # Don't pass speaker if model is single-speaker
        if not is_multi_speaker:
            speaker = None

        # XTTS v2 handling
        if "xtts_v2" in self.model_name:
            # Voice cloning: use speaker_wav, don't pass speaker
            if speaker_wav:
                self.tts.tts_to_file(
                    text=text,
                    speaker_wav=speaker_wav,
                    language=language,
                    file_path=output_path
                )
            else:
                # Use predefined speaker
                self.tts.tts_to_file(
                    text=text,
                    speaker=speaker,
                    language=language,
                    file_path=output_path
                )
        else:
            # Generic handling for other models
            if speaker:
                self.tts.tts_to_file(
                    text=text,
                    speaker=speaker,
                    file_path=output_path
                )
            else:
                self.tts.tts_to_file(
                    text=text,
                    file_path=output_path
                )
            
        return output_path

    def convert_to_mp3(self, wav_path, mp3_path):
        audio = pydub.AudioSegment.from_wav(wav_path)
        audio.export(mp3_path, format="mp3")
        return mp3_path
