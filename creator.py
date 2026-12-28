import asyncio, datetime, json, math, os, random, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts
import requests

W, H, FPS = 720, 1280, 12
OUT = Path("output")
OUT.mkdir(exist_ok=True)
VOICE = "id-ID-ArdiNeural"

TOPICS = [
 ("disiplin","Jangan tunggu motivasi datang. Mulai saja dari langkah kecil hari ini.","Kebiasaan kecil yang dilakukan terus-menerus bisa mengubah arah hidup.","Lima belas menit fokus lebih baik daripada satu jam hanya berencana.","Jauhkan gangguan saat mengerjakan hal penting.","Kalau gagal, evaluasi lalu coba lagi besok.","Hasil besar sering lahir dari tindakan sederhana yang diulang."),
 ("uang","Gaji besar tidak otomatis membuat seseorang kaya.","Biasakan mencatat uang masuk dan uang keluar.","Sisihkan tabungan di awal, bukan menunggu sisa.","Bedakan kebutuhan, keinginan, dan pembelian impulsif.","Bangun dana darurat sedikit demi sedikit.","Konsistensi mengelola uang lebih penting daripada terlihat kaya."),
 ("usaha","Usaha kecil bisa dimulai dari masalah sederhana di sekitar kita.","Perhatikan apa yang sering dibutuhkan orang.","Mulai dengan modal dan risiko yang sanggup kamu tanggung.","Uji produk dalam skala kecil sebelum membesar.","Dengarkan masukan pelanggan dan perbaiki layanan.","Jangan mengejar terlihat sukses, fokuslah memberi manfaat."),
 ("percaya diri","Jangan ukur perjalananmu dengan garis start orang lain.","Setiap orang punya waktu dan tantangannya sendiri.","Fokus pada satu kemampuan yang bisa kamu tingkatkan.","Berani mencoba lebih penting daripada menunggu sempurna.","Kesalahan adalah bahan belajar, bukan alasan berhenti.","Terus bergerak, meski kemajuannya terasa kecil.")
]

def font(size, bold=False):
    candidates = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in candidates:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(draw, text, fnt, maxw):
    words, lines, line = text.split(), [], ""
    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0,0), test, font=fnt)[2] <= maxw: line = test
        else:
            if line: lines.append(line)
            line = word
    if line: lines.append(line)
    return lines

def draw_scene(text, title, idx, frame):
    im = Image.new("RGB", (W,H), (12,18,34))
    d = ImageDraw.Draw(im)
    # soft geometric background
    d.ellipse((500,-160,900,240), fill=(25,43,72))
    d.rounded_rectangle((34,48,686,1232), radius=34, outline=(49,68,100), width=3)
    d.text((65,82), "CREATORKU  •  CERITA HARI INI", font=font(22,True), fill=(130,190,255))
    d.text((65,145), title.upper(), font=font(31,True), fill=(255,205,95))
    # animated stick figure
    cx, cy = 360, 560
    swing = math.sin(frame/5 + idx) * 42
    d.ellipse((cx-42,cy-190,cx+42,cy-106), outline=(245,248,255), width=9)
    d.line((cx,cy-105,cx,cy+80), fill=(245,248,255), width=10)
    d.line((cx,cy-55,(cx-90)+swing,cy+15), fill=(245,248,255), width=9)
    d.line((cx,cy-55,(cx+90)-swing,cy+15), fill=(245,248,255), width=9)
    d.line((cx,cy+80,(cx-75)-swing,cy+190), fill=(245,248,255), width=10)
    d.line((cx,cy+80,(cx+75)+swing,cy+190), fill=(245,248,255), width=10)
    # caption panel
    d.rounded_rectangle((70,850,650,1125), radius=28, fill=(24,36,59), outline=(74,102,145), width=2)
    lines = wrap(d, text, font(34,True), 510)
    y = 900 + max(0,(4-len(lines))*18)
    for line in lines[:5]:
        d.text((105,y), line, font=font(34,True), fill=(255,255,255))
        y += 54
    d.text((70,1160), f"IDE KECIL • LANGKAH NYATA     {idx+1}/6", font=font(18), fill=(150,170,200))
    return im

async def make_voice(text, path):
    await edge_tts.Communicate(text, VOICE, rate="+3%", volume="+0%").save(str(path))

def probe_duration(path):
    r = subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)], text=True)
    return float(r.strip())

def render_segment(text, title, idx, audio, base):
    duration = probe_duration(audio)
    # hold each scene long enough for its spoken line
    frames = max(12, math.ceil(duration*FPS))
    proc = subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p",str(base)], stdin=subprocess.PIPE)
    try:
        for n in range(frames):
            proc.stdin.write(draw_scene(text,title,idx,n).tobytes())
        proc.stdin.close()
        if proc.wait() != 0: raise RuntimeError("Gagal membuat animasi.")
    finally:
        if proc.poll() is None: proc.kill()
    mux = base.with_name(base.stem+"_mux.mp4")
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",str(base),"-i",str(audio),"-c:v","copy","-c:a","aac","-shortest","-movflags","+faststart",str(mux)],check=True)
    return mux

def build_video(slot, date):
    seed = int(date.strftime("%Y%m%d"))*10 + (1 if slot=="siang" else 2)
    rng = random.Random(seed)
    topic = TOPICS[(seed // 3) % len(TOPICS)]
    title = topic[0]
    lines = list(topic[1:])
    # stable but different order of examples by day
    if rng.random() > .5: lines[1],lines[2] = lines[2],lines[1]
    intro = "Ada satu hal sederhana yang sering kita lupakan."
    lines = [intro] + lines[:5]
    work = OUT / f"{date:%Y%m%d}_{slot}"
    work.mkdir(exist_ok=True)
    segments, audios = [], []
    for i, line in enumerate(lines):
        audio = work / f"voice_{i}.mp3"
        asyncio.run(make_voice(line, audio))
        audios.append(audio)
        seg = render_segment(line,title,i,audio,work/f"scene_{i}.mp4")
        segments.append(seg)
    concat = work/"concat.txt"
    concat.write_text("".join(f"file '{p.resolve()}'\n" for p in segments),encoding="utf-8")
    silent = work/"joined.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)],check=True)
    audio_list = work/"audio.txt"
    audio_list.write_text("".join(f"file '{p.resolve()}'\n" for p in audios),encoding="utf-8")
    joined_audio = work/"joined.mp3"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(audio_list),"-c","copy",str(joined_audio)],check=True)
    final = OUT/f"CreatorKu_{date:%Y%m%d}_{slot}.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",str(silent),"-i",str(joined_audio),"-c:v","copy","-c:a","aac","-shortest","-movflags","+faststart",str(final)],check=True)
    return final, title

def send_telegram(video, title, slot):
    token = os.environ["BOT_TOKEN"]
    chat = os.environ.get("TELEGRAM_CHAT_ID","-1005972743962")
    url = f"https://api.telegram.org/bot{token}/sendVideo"
    caption = f"🎬 CreatorKu | {slot.title()}\nTopik: {title}\nVideo baru otomatis dibuat."
    with open(video,"rb") as f:
        r = requests.post(url,data={"chat_id":chat,"caption":caption},files={"video":(video.name,f,"video/mp4")},timeout=180)
    r.raise_for_status()
    data = r.json()
    if not data.get("ok"): raise RuntimeError(data)
    print(f"Berhasil mengirim {video.name} ke Telegram.")

if __name__ == "__main__":
    slot = sys.argv[1] if len(sys.argv)>1 else "siang"
    date = datetime.datetime.now(datetime.timezone.utc).astimezone(datetime.timezone(datetime.timedelta(hours=7))).date()
    video,title = build_video(slot,date)
    send_telegram(video,title,slot)
