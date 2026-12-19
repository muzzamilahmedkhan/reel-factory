"""PNG poster -> 9:16 MP4 with slow zoom + background music via ffmpeg."""
import os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))

def make_video(png_path, mp4_path, music_path=None, duration=20):
    music_path = music_path or os.path.join(BASE, "music_deliberate.mp3")
    # zoompan: slow push-in 1.0 -> 1.12 over duration
    vf = ("scale=2160:3840,zoompan=z='min(zoom+0.0006,1.12)':d=1:s=1080x1920:fps=30,"
          "format=yuv420p")
    cmd = [
        "ffmpeg", "-y", "-loop", "1", "-i", png_path,
        "-stream_loop", "-1", "-i", music_path,
        "-filter_complex",
        f"[0:v]{vf}[v];[1:a]volume=0.55,afade=t=in:st=0:d=2,afade=t=out:st={duration-3}:d=3[a]",
        "-map", "[v]", "-map", "[a]",
        "-t", str(duration), "-r", "30",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", mp4_path
    ]
    subprocess.run(cmd, check=True)
    print("Saved", mp4_path)

if __name__ == "__main__":
    make_video(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
