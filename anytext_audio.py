import bootstrap
import streamlit as st
import os
from tts_core import AnyTextAudioCore
import tempfile

# Page configuration
st.set_page_config(
    page_title="AnyText Audio v0.1",
    page_icon="🔊",
    layout="wide"
)

# Custom Styling for "Wowed" Effect
st.markdown("""
<style>
    .main {
        background: linear-gradient(135deg, #1e1e2f 0%, #121212 100%);
        color: #e0e0e0;
    }
    .stButton>button {
        background: linear-gradient(90deg, #ff4b2b 0%, #ff416c 100%);
        color: white;
        border: none;
        border-radius: 20px;
        padding: 10px 25px;
        font-weight: bold;
        transition: transform 0.2s;
    }
    .stButton>button:hover {
        transform: scale(1.05);
        color: white;
    }
    .stTextArea textarea {
        background-color: #2b2b3b !important;
        color: #f0f0f0 !important;
        border: 1px solid #444 !important;
    }
    h1 {
        background: -webkit-linear-gradient(#ff4b2b, #ff416c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem !important;
    }
</style>
""", unsafe_allow_html=True)

st.title("AnyText Audio 🔊")
st.subheader("Transforma cualquier texto en audio de alta calidad")

# Initialize core
if 'core' not in st.session_state:
    st.session_state.core = AnyTextAudioCore()

col1, col2 = st.columns([2, 1])

with col1:
    input_type = st.radio("Fuente de texto:", ["Texto Directo", "Subir Archivo (Doc)", "Subir Excel (Lote)"])
    
    if input_type == "Texto Directo":
        extracted_text = st.text_area("Escribe o pega tu texto aquí:", height=300, placeholder="Escribe algo increíble...")
    elif input_type == "Subir Archivo (Doc)":
        uploaded_file = st.file_uploader("Sube un archivo (PDF, EPUB, TXT)", type=["pdf", "epub", "txt"])
        if uploaded_file:
            with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                tmp_path = tmp_file.name
            
            with st.spinner("Extrayendo texto..."):
                if uploaded_file.name.endswith(".pdf"):
                    extracted_text = st.session_state.core.extract_text_from_pdf(tmp_path)
                elif uploaded_file.name.endswith(".epub"):
                    extracted_text = st.session_state.core.extract_text_from_epub(tmp_path)
                else:
                    extracted_text = uploaded_file.getvalue().decode("utf-8")
                
                st.text_area("Texto extraído:", value=extracted_text, height=200)
            os.unlink(tmp_path)
    else: # Subir Excel (Lote)
        import pandas as pd
        excel_file = st.file_uploader("Sube un archivo Excel (.xlsx, .xls)", type=["xlsx", "xls"])
        if excel_file:
            df = pd.read_excel(excel_file)
            st.write("Vista previa:")
            st.dataframe(df.head(3))
            
            text_col = st.selectbox("Selecciona la columna de texto:", df.columns)
            selected_rows = st.multiselect("Filas a procesar (opcional, vacío = todo):", df.index.tolist())
            
            if st.button("📦 Procesar Excel por Lote"):
                rows_to_process = df.iloc[selected_rows] if selected_rows else df
                st.info(f"Procesando {len(rows_to_process)} filas...")
                
                zip_path = "audios_excel.zip"
                import zipfile
                
                with st.spinner("Generando audios..."):
                    with zipfile.ZipFile(zip_path, 'w') as zipf:
                        for idx, row in rows_to_process.iterrows():
                            text = str(row[text_col])
                            if not text.strip(): continue
                            
                            temp_wav = f"temp_{idx}.wav"
                            temp_mp3 = f"audio_fila_{idx+1}.mp3"
                            
                            st.session_state.core.generate_audio(text, output_path=temp_wav)
                            st.session_state.core.convert_to_mp3(temp_wav, temp_mp3)
                            
                            zipf.write(temp_mp3)
                            os.remove(temp_wav)
                            os.remove(temp_mp3)
                
                st.success("¡Lote completado!")
                with open(zip_path, "rb") as f:
                    st.download_button("📥 Descargar todos los audios (ZIP)", f, file_name="audios_excel.zip")

with col2:
    st.write("### 🛠 Configuración de Voz")
    
    model_options = {
        "XTTS v2 (Alta Calidad + Clonación)": "tts_models/multilingual/multi-dataset/xtts_v2"
    }
    
    selected_model_name = st.selectbox("Modelo TTS:", list(model_options.keys()))
    model_path = model_options[selected_model_name]
    
    # Ensure model is potentially loaded
    if st.button("🔄 Cargar/Actualizar Modelo"):
        with st.status(f"Cargando {selected_model_name}...", expanded=True) as status:
            st.session_state.core.load_model(model_path)
            status.update(label="✅ Modelo cargado", state="complete", expanded=False)
            st.rerun() # Rerun to update speaker list
    
    speakers = st.session_state.core.get_speakers()
    selected_speaker = None
    
    if speakers:
        selected_speaker = st.selectbox("👤 Seleccionar Voz:", speakers)
    elif st.session_state.core.tts is not None:
        st.warning("El modelo no tiene voces predefinidas o no es multi-voz.")
    else:
        st.info("Pulsa 'Cargar Modelo' para ver las voces disponibles.")
    
    language = st.selectbox("🌐 Idioma:", ["en", "es", "fr", "de", "it", "pt", "pl", "tr", "ru", "nl", "cs", "ar", "zh-cn", "hu", "ko", "ja"], index=1)
    
    st.write("---")
    st.write("### 🎤 Clonación (Opcional)")
    st.info("Solo disponible para XTTS v2")
    speaker_wav = st.file_uploader("Subir audio de muestra (.wav o .mp3)", type=["wav", "mp3"])
    
    if st.button("🚀 Generar Audio", key="gen_btn", use_container_width=True):
        if not extracted_text:
            st.error("Por favor, proporciona algún texto.")
        else:
            with st.spinner("Generando audio... esto puede tardar unos momentos..."):
                try:
                    # Save and convert speaker wav to proper format if provided
                    s_wav_path = None
                    if speaker_wav:
                        import pydub
                        # First save the uploaded file
                        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{speaker_wav.name.split('.')[-1]}") as tmp_orig:
                            tmp_orig.write(speaker_wav.getvalue())
                            tmp_orig_path = tmp_orig.name
                        
                        # Convert to 22050Hz mono WAV (XTTS compatible)
                        audio = pydub.AudioSegment.from_file(tmp_orig_path)
                        audio = audio.set_frame_rate(22050).set_channels(1)
                        
                        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_wav:
                            s_wav_path = tmp_wav.name
                        
                        audio.export(s_wav_path, format="wav")
                        os.unlink(tmp_orig_path)
                    
                    output_wav = "output.wav"
                    st.session_state.core.generate_audio(
                        text=extracted_text,
                        speaker=selected_speaker,
                        speaker_wav=s_wav_path,
                        language=language,
                        output_path=output_wav
                    )
                    
                    output_mp3 = "output.mp3"
                    st.session_state.core.convert_to_mp3(output_wav, output_mp3)
                    
                    st.success("¡Audio generado con éxito!")
                    st.audio(output_mp3)
                    
                    with open(output_mp3, "rb") as f:
                        st.download_button(
                            label="📥 Descargar MP3",
                            data=f,
                            file_name="anytext_audio.mp3",
                            mime="audio/mp3",
                            use_container_width=True
                        )
                    
                    if s_wav_path:
                        os.unlink(s_wav_path)
                        
                except Exception as e:
                    st.error(f"Error durante la generación: {str(e)}")
                    st.info("Tip: Si el error es sobre 'speaker', intenta cargar el modelo de nuevo y seleccionar una voz de la lista.")

st.info("AnyText Audio v0.1 - Potenciado por Coqui TTS")
