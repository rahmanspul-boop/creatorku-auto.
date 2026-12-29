import os, subprocess, textwrap, requests
from pathlib import Path
from arbotts import ArboTTS

ROOT=Path("test_3d"); ROOT.mkdir(exist_ok=True)
MODEL=ROOT/"man.glb"
MODEL_URL="https://grab3d.com/dl/man-base-character-rigged/man-base-character-rigged.glb"
r=requests.get(MODEL_URL,timeout=180); r.raise_for_status()
if len(r.content)<1_000_000: raise RuntimeError("Model 3D terunduh tidak lengkap.")
MODEL.write_bytes(r.content)
print("MODEL_OK",len(r.content))

story = [
"Raka tinggal sendirian di rumah tua yang baru ia sewa.",
"Selama tiga malam, setiap tepat pukul dua belas, terdengar tiga ketukan dari pintu belakang.",
"Pemilik rumah sudah memperingatkan: jangan pernah membukanya, apa pun yang terjadi.",
"Malam ini, ponsel Raka bergetar. Ada pesan dari nomor tak dikenal.",
"Pesannya hanya satu kalimat: jangan menoleh ke belakang.",
"Raka membeku. Lampu ruang tengah padam satu per satu.",
"Dari belakangnya, terdengar suara yang sama persis dengan suaranya sendiri, berbisik pelan: akhirnya aku menemukanmu."
]
narration=" ".join(story)
tts=ArboTTS(tier="omar")
tts.speak(text=narration,output_file=str(ROOT/"voice.wav"),lang="id",speed=1.0)
duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(ROOT/"voice.wav")],text=True).strip())
if duration<30 or duration>40:
    raise RuntimeError(f"Durasi narasi {duration:.1f} detik di luar target 30-40 detik.")
print("VOICE_OK",duration)

# Subtitle timing is distributed by spoken-text length as a first-pass alignment.
total=sum(len(s) for s in story); cursor=0.0; srt=[]
def stamp(v):
    ms=int(round(v*1000)); h=ms//3600000; ms%=3600000; m=ms//60000; ms%=60000; sec=ms//1000; ms%=1000
    return f"{h:02}:{m:02}:{sec:02},{ms:03}"
for i,line in enumerate(story,1):
    start=duration*cursor/total
    cursor+=len(line)
    end=duration*cursor/total
    srt += [str(i),f"{stamp(start)} --> {stamp(end)}",line,""]
(ROOT/"captions.srt").write_text("\n".join(srt),encoding="utf-8")

env=os.environ.copy()
env["CHARACTER_GLB"]=str(MODEL)
env["VIDEO_SILENT"]=str(ROOT/"scene_silent.mp4")
env["VIDEO_DURATION"]=str(duration)
env["LIBGL_ALWAYS_SOFTWARE"]="1"\nenv["EGL_PLATFORM"]="surfaceless"\nsubprocess.run(["xvfb-run","-a","blender","-b","--python","test_3d/blender_scene.py"],check=True,env=env)
# Blender 5 writes numbered PNG frames; encode them to a silent MP4 with FFmpeg.
frames=ROOT/"scene_silent_frames"
subprocess.run(["ffmpeg","-y","-framerate","15","-i",str(frames/"frame_%04d.png"),
                "-c:v","libx264","-preset","veryfast","-crf","22","-pix_fmt","yuv420p",
                str(ROOT/"scene_silent.mp4")],check=True)
out=Path("output"); out.mkdir(exist_ok=True)
final=out/"CreatorKu_TEST_3D.mp4"
# Add animated headline, subtle graphic sweeps and timed subtitles over the 3D render.
vf=("subtitles=test_3d/captions.srt:force_style='FontName=DejaVu Sans,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101018,BorderStyle=3,Outline=2,Shadow=0,MarginV=90' ,"
    "drawtext=fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf:text='PESAN DARI RUMAH KOSONG':fontcolor=white:fontsize=25:borderw=2:bordercolor=black:x='(w-text_w)/2':y='h*0.08+8*sin(t*2)':enable='between(t,0,4)',"
    "drawbox=x='mod(t*180,w+300)-300':y=0:w=5:h=ih:color=0x42D6FF@0.55:t=fill")
subprocess.run(["ffmpeg","-y","-i",str(ROOT/"scene_silent.mp4"),"-i",str(ROOT/"voice.wav"),"-vf",vf,"-c:v","libx264","-preset","veryfast","-crf","22","-c:a","aac","-b:a","128k","-shortest","-movflags","+faststart",str(final)],check=True)
actual=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(final)],text=True).strip())
if not 30<=actual<=40: raise RuntimeError(f"Video final {actual:.1f} detik di luar target.")
print("TEST_VIDEO_OK",final,actual)
