from gtts import gTTS
import re
import os

def clean_text(text):
    text = re.sub(r'\*+', '', text)
    text = re.sub(r'#+\s', '', text)
    text = re.sub(r'^\s*-\s', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\s*\d+\.\s', '', text, flags=re.MULTILINE)
    text = re.sub(r'_+', '', text)
    text = re.sub(r'`+', '', text)
    text = re.sub(r'\n+', ' ', text)
    text = text.strip()
    return text

def generate_audio(text, filename="explanation.mp3"):
    # Clean markdown first
    cleaned_text = clean_text(text)

    # Split into chunks of 500 characters at sentence boundaries
    chunks = []
    sentences = cleaned_text.split('. ')
    current_chunk = ""

    for sentence in sentences:
        if len(current_chunk) + len(sentence) < 500:
            current_chunk += sentence + ". "
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            current_chunk = sentence + ". "

    if current_chunk:
        chunks.append(current_chunk.strip())

    # Generate audio for each chunk and combine
    chunk_files = []
    for i, chunk in enumerate(chunks):
        chunk_file = f"chunk_{i}.mp3"
        tts = gTTS(text=chunk, lang='en', slow=False)
        tts.save(chunk_file)
        chunk_files.append(chunk_file)

    # Combine all chunks into one file
    combine_audio_chunks(chunk_files, filename)

    # Clean up chunk files
    for chunk_file in chunk_files:
        if os.path.exists(chunk_file):
            os.remove(chunk_file)

    return filename

def combine_audio_chunks(chunk_files, output_filename):
    # Read and combine all chunk files
    combined = b""
    for chunk_file in chunk_files:
        with open(chunk_file, "rb") as f:
            combined += f.read()
    with open(output_filename, "wb") as f:
        f.write(combined)
