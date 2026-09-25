import os
import time
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env")

client = Groq(api_key=api_key)

filename = "Recording (2).m4a"

start = time.time()

with open(filename, "rb") as file:
    transcription = client.audio.transcriptions.create(
        file=(filename, file.read()),
        model="whisper-large-v3",
        response_format="verbose_json",
        temperature=0
    )

elapsed = time.time() - start

print("\n========== TRANSCRIPTION ==========")
print(transcription.text)

print("\n========== PERFORMANCE ==========")
print("Processing time:", round(elapsed, 2), "seconds")