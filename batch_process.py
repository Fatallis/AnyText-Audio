import bootstrap
import pandas as pd
import os
from tts_core import AnyTextAudioCore
from tqdm import tqdm
import argparse

def batch_process(excel_path, text_column, output_dir="output_audio", speaker=None, speaker_wav=None, language="es"):
    """
    Procesa un archivo Excel y genera audios para cada fila de una columna.
    """
    # Inicializar el núcleo y cargar modelo (XTTS v2 por defecto)
    core = AnyTextAudioCore()
    core.load_model()
    
    # Leer Excel
    print(f"Leyendo Excel: {excel_path}...")
    df = pd.read_excel(excel_path)
    
    if text_column not in df.columns:
        print(f"Error: La columna '{text_column}' no existe en el Excel.")
        return

    # Crear carpeta de salida
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        print(f"Carpeta creada: {output_dir}")

    print(f"Iniciando procesamiento de {len(df)} filas...")
    
    for index, row in tqdm(df.iterrows(), total=len(df), desc="Generando audios"):
        text = str(row[text_column])
        if not text.strip():
            continue
            
        filename = f"audio_{index+1}.wav"
        output_path = os.path.join(output_dir, filename)
        
        try:
            core.generate_audio(
                text=text,
                speaker=speaker,
                speaker_wav=speaker_wav,
                language=language,
                output_path=output_path
            )
            # Opcional: convertir a mp3
            mp3_path = output_path.replace(".wav", ".mp3")
            core.convert_to_mp3(output_path, mp3_path)
            os.remove(output_path) # Limpiar wav temporal
            
        except Exception as e:
            print(f"\nError en fila {index+1}: {e}")

    print(f"\n✅ Procesamiento completado. Audios guardados en: {output_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AnyText Audio Batch Processor")
    parser.add_argument("--excel", required=True, help="Ruta al archivo Excel")
    parser.add_argument("--column", required=True, help="Nombre de la columna con el texto")
    parser.add_argument("--out", default="batch_output", help="Carpeta de salida")
    parser.add_argument("--speaker", help="Nombre del speaker (opcional)")
    parser.add_argument("--wav", help="Ruta al audio para clonación (opcional)")
    parser.add_argument("--lang", default="es", help="Idioma (es, en, etc.)")
    
    args = parser.parse_args()
    
    batch_process(
        excel_path=args.excel,
        text_column=args.column,
        output_dir=args.out,
        speaker=args.speaker,
        speaker_wav=args.wav,
        language=args.lang
    )
