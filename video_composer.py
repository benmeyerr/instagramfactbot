import glob
import random
from pathlib import Path

from moviepy import (
    VideoFileClip, AudioFileClip, CompositeVideoClip,
    CompositeAudioClip, vfx, afx,
)

from config import (
    VIDEO_WIDTH, VIDEO_HEIGHT, FPS, VIDEO_DURATION,
    BACKGROUND_DIR, MUSIC_DIR, MUSIC_VOLUME,
    PADDING_BETWEEN_FACTS, OUTPUT_DIR,
)
from text_overlay import create_text_clip


class VideoComposer:
    def __init__(self, background_path=None, music_path=None, no_music=False):
        self.background_path = background_path
        self.music_path = music_path
        self.no_music = no_music

    def select_background(self):
        if self.background_path:
            return self.background_path
        patterns = ["*.mp4", "*.avi", "*.mov", "*.mkv", "*.webm"]
        files = []
        for pat in patterns:
            files.extend(glob.glob(str(BACKGROUND_DIR / pat)))
        if not files:
            raise FileNotFoundError(
                f"No background videos found in {BACKGROUND_DIR}/\n"
                "Add .mp4 gameplay or ASMR videos to that folder."
            )
        return random.choice(files)

    def select_music(self):
        if self.no_music:
            return None
        if self.music_path:
            return self.music_path
        patterns = ["*.mp3", "*.wav", "*.ogg", "*.m4a"]
        files = []
        for pat in patterns:
            files.extend(glob.glob(str(MUSIC_DIR / pat)))
        return random.choice(files) if files else None

    def prepare_background(self, video_path, duration):
        clip = VideoFileClip(video_path)

        scale = max(VIDEO_WIDTH / clip.w, VIDEO_HEIGHT / clip.h)
        clip = clip.resized(scale)

        x_center = clip.w / 2
        y_center = clip.h / 2
        clip = clip.cropped(
            x1=x_center - VIDEO_WIDTH / 2,
            y1=y_center - VIDEO_HEIGHT / 2,
            x2=x_center + VIDEO_WIDTH / 2,
            y2=y_center + VIDEO_HEIGHT / 2,
        )

        if clip.duration < duration:
            clip = clip.with_effects([vfx.Loop(duration=duration)])
        else:
            clip = clip.subclipped(0, duration)

        return clip

    def build_timeline(self, tts_results):
        text_clips = []
        current_time = PADDING_BETWEEN_FACTS

        for item in tts_results:
            clip = create_text_clip(item["text"], item["duration"], current_time)
            text_clips.append(clip)
            current_time += item["duration"] + PADDING_BETWEEN_FACTS

        return text_clips

    def compose_audio(self, tts_results, music_path):
        audio_clips = []
        current_time = PADDING_BETWEEN_FACTS

        for item in tts_results:
            a = AudioFileClip(item["audio_path"]).with_start(current_time)
            audio_clips.append(a)
            current_time += item["duration"] + PADDING_BETWEEN_FACTS

        if music_path:
            music = AudioFileClip(music_path)
            if music.duration < VIDEO_DURATION:
                music = music.with_effects([afx.AudioLoop(duration=VIDEO_DURATION)])
            else:
                music = music.subclipped(0, VIDEO_DURATION)
            music = music.with_volume_scaled(MUSIC_VOLUME)
            audio_clips.append(music)

        return CompositeAudioClip(audio_clips)

    def render(self, tts_results, output_filename=None):
        if not output_filename:
            existing = glob.glob(str(OUTPUT_DIR / "fact_video_*.mp4"))
            num = len(existing) + 1
            output_filename = f"fact_video_{num:03d}.mp4"

        output_path = OUTPUT_DIR / output_filename

        total_content = sum(r["duration"] for r in tts_results)
        total_content += PADDING_BETWEEN_FACTS * (len(tts_results) + 1)
        video_duration = max(total_content, VIDEO_DURATION)

        print(f"  Selecting background video...")
        bg_path = self.select_background()
        print(f"  Using: {Path(bg_path).name}")

        print(f"  Processing background...")
        background = self.prepare_background(bg_path, video_duration)

        print(f"  Building text overlays...")
        text_clips = self.build_timeline(tts_results)

        print(f"  Compositing audio...")
        music_path = self.select_music()
        if music_path:
            print(f"  Using music: {Path(music_path).name}")
        audio = self.compose_audio(tts_results, music_path)

        print(f"  Rendering final video...")
        video = CompositeVideoClip(
            [background] + text_clips,
            size=(VIDEO_WIDTH, VIDEO_HEIGHT),
        )
        video = video.with_duration(video_duration)
        video = video.with_audio(audio)

        video.write_videofile(
            str(output_path),
            fps=FPS,
            codec="libx264",
            audio_codec="aac",
            bitrate="8000k",
            threads=4,
            logger="bar",
        )

        video.close()
        background.close()

        return output_path
