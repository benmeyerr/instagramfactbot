import time
from pathlib import Path

from gtts import gTTS
from moviepy import AudioFileClip


class TTSEngine:
    def __init__(self, output_dir):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.generated_files = []

    def generate(self, text, filename):
        filepath = self.output_dir / filename
        tts = gTTS(text=text, lang="en", slow=False)
        tts.save(str(filepath))
        self.generated_files.append(filepath)
        return filepath

    def get_audio_duration(self, filepath):
        clip = AudioFileClip(str(filepath))
        duration = clip.duration
        clip.close()
        return duration

    def generate_all(self, facts):
        results = []
        for i, fact in enumerate(facts):
            print(f"  Generating TTS for fact {i + 1}/{len(facts)}...")
            filepath = self.generate(fact, f"fact_{i:03d}.mp3")
            time.sleep(0.3)
            duration = self.get_audio_duration(filepath)
            results.append({
                "text": fact,
                "audio_path": str(filepath),
                "duration": duration,
            })
        return results

    def cleanup(self):
        for f in self.generated_files:
            try:
                f.unlink()
            except OSError:
                pass
