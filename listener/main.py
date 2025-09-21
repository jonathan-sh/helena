import queue
from collections import deque
import os
import numpy as np
import sounddevice as sd
import soundfile as sf
from faster_whisper import WhisperModel
import gpt_bridge

# =======================
# ===== PARAMETERS ======
# =======================
SAMPLE_RATE = 16000           # Hz
CHANNELS = 1
BLOCK_SIZE = 1024             # Tamanho do bloco de áudio
BUFFER_SECONDS = 2            # Contexto de áudio antes da gravação
SILENCE_SECONDS = 1           # Tempo de silêncio para encerrar gravação
RMS_THRESHOLD = 0.01          # Sensibilidade para início da gravação
CAPTURES_DIR = "captures"     # Pasta para salvar áudios
RESPONSES_DIR = "responses"   # Pasta para salvar respostas de áudio
WHISPER_MODEL = "medium"      # Modelo Whisper
LANGUAGE = "pt"               # Idioma da transcrição

# =======================
# ===== SETUP ===========
# =======================
os.makedirs(CAPTURES_DIR, exist_ok=True)
os.makedirs(RESPONSES_DIR, exist_ok=True)

audio_queue = queue.Queue()
whisper_model = WhisperModel(WHISPER_MODEL, device="cpu", compute_type="float32")

# =======================
# ===== FUNCTIONS =======
# =======================

def audio_callback(indata, frames, time, status):
    """Callback do microfone, adiciona áudio na fila"""
    if status:
        print("⚠️", status)
    audio_queue.put(indata.copy())


def save_audio(frames, filename):
    """Salva uma lista de frames em arquivo WAV"""
    data = np.concatenate(frames, axis=0)
    sf.write(filename, data, SAMPLE_RATE, subtype="PCM_16")


def transcribe_audio(filename):
    """Transcreve arquivo de áudio usando Whisper"""
    segments, _ = whisper_model.transcribe(filename, language=LANGUAGE)
    text = " ".join([seg.text for seg in segments])
    return text.lower().strip()


def calculate_rms(frame):
    """Calcula RMS do áudio para detectar fala"""
    return np.sqrt(np.mean(frame ** 2))


def play_audio(filename):
    """Reproduz áudio usando sounddevice (cross-platform)"""
    data, samplerate = sf.read(filename, dtype="float32")
    sd.play(data, samplerate)
    sd.wait()


# =======================
# ===== MAIN LOOP =======
# =======================

def main():
    capture_id = 1
    recording = False
    frames = []
    buffer = deque(maxlen=int(SAMPLE_RATE / BLOCK_SIZE * BUFFER_SECONDS))
    silence_counter = 0

    print("🎤 Ouvindo... a gravação começará automaticamente ao detectar fala.")

    try:
        while True:
            # ===== Abrir microfone para escuta =====
            with sd.InputStream(samplerate=SAMPLE_RATE, channels=CHANNELS,
                                blocksize=BLOCK_SIZE, callback=audio_callback):
                while True:
                    audio = audio_queue.get()
                    buffer.append(audio)

                    # Calcula RMS do bloco atual
                    level = calculate_rms(audio)

                    # Inicia gravação se ultrapassar threshold
                    if not recording and level > RMS_THRESHOLD:
                        recording = True
                        frames = list(buffer)  # Inclui contexto inicial
                        silence_counter = 0
                        print("🔴 Gravação iniciada!")

                    # Acumula áudio se gravando
                    if recording:
                        frames.append(audio)

                        if level < RMS_THRESHOLD:
                            silence_counter += BLOCK_SIZE / SAMPLE_RATE
                        else:
                            silence_counter = 0

                        # Encerra gravação após período de silêncio
                        if silence_counter >= SILENCE_SECONDS:
                            recording = False
                            capture_file = os.path.join(CAPTURES_DIR, f"capture_{capture_id}.wav")
                            save_audio(frames, capture_file)
                            print(f"🛑 Gravação finalizada. Áudio salvo em: {capture_file}")

                            # Transcrição e resposta GPT
                            final_text = transcribe_audio(capture_file)
                            print("📝 Transcrição:", final_text)

                            gpt_response = gpt_bridge.ask(final_text)
                            print("💡 Resposta do GPT:", gpt_response)

                            # ===== Pausar escuta para tocar resposta =====
                            response_file = os.path.join(RESPONSES_DIR, f"response_{capture_id}.wav")
                            gpt_bridge.generate_audio(gpt_response, response_file)
                            print("▶️ Reproduzindo resposta...")
                            play_audio(response_file)

                            capture_id += 1
                            frames.clear()
                            buffer.clear()
                            print("🎤 Voltando a ouvir...")

                            # Sai do loop interno para reiniciar InputStream limpo
                            break

    except KeyboardInterrupt:
        print("\n⏹ Interrupção detectada. Encerrando...")
    except Exception as e:
        print("⚠️ Erro inesperado:", e)


if __name__ == "__main__":
    main()
