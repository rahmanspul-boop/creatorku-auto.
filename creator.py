import datetime, json, math, os, random, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
import requests

W, H, FPS = 720, 1280, 15
OUT = Path("output")
OUT.mkdir(exist_ok=True)

STORIES = [
 ("Misteri","Pesan dari Rumah Kosong",[
  "Setiap malam, Raka menerima pesan dari nomor tak dikenal: jangan buka pintu belakang.",
  "Awalnya ia mengira itu hanya lelucon teman-temannya.",
  "Tapi malam itu, terdengar tiga ketukan dari pintu belakang rumahnya.",
  "Raka melihat layar ponsel. Pesan baru masuk: aku sudah di dalam.",
  "Ia berlari ke ruang depan dan melihat pintu kamar terbuka sendiri.",
  "Di lantai, ada ponselnya yang lain. Padahal ia hanya punya satu."
 ]),
 ("Komedi","Kucing yang Pura-Pura Hilang",[
  "Mila panik karena kucing kesayangannya tiba-tiba menghilang.",
  "Ia mencari ke halaman, dapur, bahkan sampai ke rumah tetangga.",
  "Satu kampung ikut membantu mencari si Oyen.",
  "Setelah dua jam, Mila mendengar suara aneh dari dalam lemari.",
  "Ia membuka pintu lemari dan menemukan Oyen sedang tidur di atas tumpukan baju.",
  "Yang bikin kesal, Oyen malah mengeong seolah-olah Mila yang mengganggu tidurnya."
 ]),
 ("Drama","Payung Terakhir",[
  "Sore itu hujan deras, dan Dimas hanya membawa satu payung.",
  "Di halte, ia melihat seorang nenek berdiri tanpa pelindung.",
  "Dimas memberikan payungnya lalu berlari menembus hujan.",
  "Keesokan harinya, seseorang mengetuk pintu rumahnya.",
  "Seorang anak kecil mengembalikan payung itu bersama sepucuk surat.",
  "Tulisan di surat itu membuat Dimas terdiam: nenek itu adalah orang yang pernah menolong ibunya."
 ]),
 ("Persahabatan","Rahasia di Balik Nilai Nol",[
  "Bima mendapat nilai nol dan takut menunjukkan hasil ujian kepada sahabatnya.",
  "Ia berbohong bahwa kertas ujiannya tertinggal di sekolah.",
  "Sahabatnya tahu ada yang disembunyikan, tetapi tidak memaksanya bercerita.",
  "Besoknya, sahabat itu datang membawa buku dan mengajak belajar bersama.",
  "Bima akhirnya mengaku dan meminta maaf karena sudah berbohong.",
  "Ternyata sahabat sejati bukan yang selalu memuji, tetapi yang tetap menemani saat kita gagal."
 ]),
 ("Plot Twist","Paket untuk Penghuni Kamar 7",[
  "Penjaga kos menerima paket tanpa nama pengirim untuk kamar nomor tujuh.",
  "Anehnya, kamar itu sudah kosong selama hampir setahun.",
  "Ia meletakkan paket di meja dan mendengar suara benda bergerak dari dalam.",
  "Saat dibuka, isinya sebuah foto penjaga kos sedang berdiri di depan pintu.",
  "Di belakang foto tertulis: terima kasih sudah menjaga kamar ini.",
  "Tanggal pada foto itu adalah besok."
 ]),
 ("Petualangan","Peta di Dalam Botol",[
  "Saat bermain di tepi sungai, Nara menemukan botol berisi peta kecil.",
  "Peta itu menunjukkan sebuah pohon tua di ujung desa.",
  "Ia mengajak kakaknya mengikuti petunjuk sebelum matahari terbenam.",
  "Di bawah pohon, mereka menemukan kotak besi yang terkubur.",
  "Isinya bukan emas, melainkan puluhan surat dari anak-anak puluhan tahun lalu.",
  "Satu surat memiliki nama Nara, padahal surat itu ditulis jauh sebelum ia lahir."
 ]),
 ("Horor","Suara dari Loteng",[
  "Sejak pindah rumah, Ardi selalu mendengar langkah kaki dari loteng.",
  "Pemilik rumah bilang loteng itu kosong dan tidak boleh dibuka.",
  "Suatu malam, suara langkah itu berhenti tepat di atas tempat tidurnya.",
  "Ardi memberanikan diri menaiki tangga sambil membawa senter.",
  "Di loteng, ia menemukan sebuah kursi menghadap ke tangga.",
  "Di kursi itu ada secarik kertas: akhirnya kamu datang juga."
 ]),
 ("Keluarga","Bekal yang Tertukar",[
  "Pagi itu, Sari tidak sengaja membawa bekal milik ayahnya.",
  "Ia baru sadar saat membuka kotak makan di sekolah.",
  "Isinya nasi sederhana dengan catatan kecil: semangat bekerja hari ini, Yah.",
  "Sari tersenyum karena tahu ayahnya menyiapkan bekal itu untuk dirinya sendiri.",
  "Sepulang sekolah, ia membuatkan bekal baru untuk ayahnya.",
  "Malam itu mereka makan bersama, dan ayah berkata bekal terbaik adalah perhatian."
 ])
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
    # Colorful 2D cartoon scene inspired by the user's reference:
    # bold outlines, expressive character, layered scenery and large captions.
    im = Image.new("RGB", (W,H), (135,205,245))
    d = ImageDraw.Draw(im)
    t = frame / FPS
    palettes = [
        ((112,198,244),(83,177,94),(39,123,65),(255,220,135)),
        ((255,185,105),(93,170,111),(42,112,71),(255,226,151)),
        ((116,190,238),(105,190,105),(44,125,70),(255,235,174)),
        ((255,173,122),(83,163,108),(35,104,69),(255,222,139)),
        ((121,196,235),(119,190,105),(41,119,70),(255,231,155)),
        ((255,190,115),(92,173,104),(37,112,66),(255,224,145))
    ]
    sky, grass, darkgrass, soil = palettes[idx % len(palettes)]
    d.rectangle((0,0,W,760), fill=sky)
    # soft clouds and sun
    for x,y in [(90,180),(470,130),(610,260)]:
        d.ellipse((x-55,y-20,x+15,y+28), fill=(255,255,245))
        d.ellipse((x-20,y-45,x+45,y+35), fill=(255,255,245))
        d.ellipse((x+15,y-18,x+78,y+30), fill=(255,255,245))
    d.ellipse((545,70,650,175), fill=(255,220,95), outline=(238,160,55), width=5)
    # distant hills
    d.ellipse((-140,420,330,820), fill=(109,190,104), outline=(48,125,70), width=5)
    d.ellipse((240,390,790,820), fill=(91,174,95), outline=(48,125,70), width=5)
    # ground and stylized garden rows
    d.rectangle((0,650,W,850), fill=grass)
    d.polygon([(0,790),(720,700),(720,920),(0,920)], fill=soil)
    for j in range(5):
        yy = 710 + j*38
        d.line((0,yy,720,yy-95), fill=(119,78,47), width=12)
        for x in range(45+(j%2)*35,720,105):
            leaf_y = yy-12
            d.ellipse((x-24,leaf_y-14,x+4,leaf_y+13), fill=(48,145,65), outline=(25,92,48), width=3)
            d.ellipse((x-2,leaf_y-25,x+27,leaf_y+4), fill=(76,177,75), outline=(25,92,48), width=3)
    # trees and foliage framing the scene
    for x,base in [(25,610),(680,620)]:
        d.rectangle((x-12,base-150,x+12,base), fill=(115,75,43), outline=(65,45,30), width=4)
        for ox,oy,r in [(-22,-165,55),(20,-185,62),(0,-225,55)]:
            d.ellipse((x+ox-r,base+oy-r,x+ox+r,base+oy+r), fill=(42,145,66), outline=(24,94,45), width=5)
    # little village hut in the distance
    d.rectangle((500,500,640,635), fill=(235,194,130), outline=(75,55,38), width=6)
    d.polygon([(480,510),(570,430),(660,510)], fill=(128,79,48), outline=(65,45,32))
    d.rectangle((552,550,590,635), fill=(95,63,42), outline=(55,38,28), width=4)
    # Replace the generic village view with a setting that matches this story.
    genre = title.split(":")[0]
    low = text.lower()
    if genre in ("Horor","Misteri","Plot Twist") or any(k in low for k in ["loteng","rumah kosong","paket","pesan","foto","kamar"]):
        d.rectangle((0,0,W,900), fill=(27,31,49))
        d.rectangle((45,180,675,880), fill=(66,57,64), outline=(25,22,28), width=9)
        for wx in (95,500):
            d.rectangle((wx,260,wx+125,470), fill=(18,25,43), outline=(155,139,112), width=7)
            d.line((wx+62,260,wx+62,470), fill=(155,139,112), width=5)
        d.rectangle((270,510,455,880), fill=(93,58,45), outline=(25,22,28), width=8)
        d.ellipse((540,65,635,160), fill=(220,220,185))
        if genre == "Horor":
            d.ellipse((530,570,650,710), fill=(18,19,30), outline=(120,92,78), width=6)
    elif genre == "Komedi" or any(k in low for k in ["kucing","oyen","lemari"]):
        d.rectangle((0,0,W,900), fill=(255,205,137))
        d.rectangle((50,300,670,880), fill=(244,224,188), outline=(82,58,42), width=8)
        d.rectangle((470,430,635,875), fill=(143,91,57), outline=(65,43,31), width=8)
        d.line((470,620,635,620), fill=(65,43,31), width=8)
        d.ellipse((80,700,300,870), fill=(245,165,83), outline=(75,48,35), width=7)
    elif genre == "Drama" or any(k in low for k in ["hujan","payung","halte","nenek"]):
        d.rectangle((0,0,W,900), fill=(105,145,177))
        d.rectangle((0,770,W,920), fill=(55,67,77))
        for x in range(20,720,42):
            d.line((x,140,x-60,380), fill=(207,224,230), width=4)
            d.line((x+20,470,x-45,680), fill=(207,224,230), width=3)
        d.rectangle((80,470,640,840), fill=(73,88,99), outline=(35,40,45), width=8)
        d.rectangle((115,510,605,790), fill=(136,164,177), outline=(220,225,220), width=5)
    elif genre in ("Persahabatan","Keluarga") or any(k in low for k in ["sekolah","ujian","bekal","ayah","ibu","belajar"]):
        d.rectangle((0,0,W,900), fill=(191,220,236))
        d.rectangle((45,220,675,875), fill=(232,204,161), outline=(68,55,44), width=8)
        d.rectangle((95,300,260,510), fill=(112,180,207), outline=(65,55,45), width=6)
        d.rectangle((420,470,585,875), fill=(112,73,48), outline=(55,39,29), width=7)
        d.rectangle((230,650,520,700), fill=(115,77,48), outline=(55,39,29), width=6)
    elif genre == "Petualangan" or any(k in low for k in ["sungai","peta","botol","pohon"]):
        d.rectangle((0,0,W,900), fill=(119,195,232))
        d.rectangle((0,650,W,900), fill=(58,142,172))
        d.ellipse((-80,360,330,830), fill=(67,151,82), outline=(35,99,54), width=6)
        d.ellipse((400,300,850,820), fill=(76,165,87), outline=(35,99,54), width=6)
        d.rectangle((530,300,585,790), fill=(112,72,43), outline=(60,42,28), width=5)
        d.ellipse((455,180,670,410), fill=(48,130,65), outline=(32,90,45), width=6)
    # scene-specific illustrative prop/card
    prop_x = 115 if idx % 2 == 0 else 605
    prop_y = 480 + int(8*math.sin(t*2))
    d.rounded_rectangle((prop_x-65,prop_y-65,prop_x+65,prop_y+65), radius=22, fill=(255,250,226), outline=(45,55,48), width=6)
    if idx % 3 == 0:
        d.ellipse((prop_x-29,prop_y-28,prop_x+29,prop_y+28), fill=(255,202,65), outline=(75,55,35), width=4)
        d.text((prop_x-13,prop_y-19), "★", font=font(30,True), fill=(130,80,25))
    elif idx % 3 == 1:
        d.rectangle((prop_x-27,prop_y-28,prop_x+27,prop_y+28), fill=(90,175,225), outline=(40,75,105), width=4)
        d.line((prop_x-15,prop_y-8,prop_x+15,prop_y-8), fill=(255,255,255), width=5)
        d.line((prop_x-15,prop_y+7,prop_x+15,prop_y+7), fill=(255,255,255), width=5)
    else:
        d.ellipse((prop_x-28,prop_y-28,prop_x+28,prop_y+28), fill=(95,190,80), outline=(30,100,45), width=4)
        d.line((prop_x,prop_y-18,prop_x,prop_y+18), fill=(235,255,220), width=4)
    # main cartoon character with thick outlines and expressive face
    phase = t * 5.2
    cx = 365 + int(22*math.sin(t*0.9))
    cy = 520 + int(8*math.sin(phase*2))
    outline = (48,37,34)
    skin = (190,112,66)
    shirt = [(36,142,205),(236,116,55),(79,165,95),(143,103,190),(225,163,55),(36,153,150)][idx%6]
    # legs and shoes
    d.line((cx-25,cy+155,cx-48+int(8*math.sin(t*5)),cy+255), fill=outline, width=22)
    d.line((cx+25,cy+155,cx+50-int(8*math.sin(t*5)),cy+255), fill=outline, width=22)
    d.line((cx-25,cy+155,cx-48+int(8*math.sin(t*5)),cy+255), fill=(55,55,65), width=13)
    d.line((cx+25,cy+155,cx+50-int(8*math.sin(t*5)),cy+255), fill=(55,55,65), width=13)
    d.ellipse((cx-80,cy+238,cx-35,cy+265), fill=(45,43,48), outline=outline, width=5)
    d.ellipse((cx+30,cy+238,cx+80,cy+265), fill=(45,43,48), outline=outline, width=5)
    # arms
    swing = int(35*math.sin(phase))
    d.line((cx-48,cy+25,cx-92,cy+65+swing), fill=outline, width=25)
    d.line((cx+48,cy+25,cx+92,cy+50-swing), fill=outline, width=25)
    d.line((cx-48,cy+25,cx-92,cy+65+swing), fill=skin, width=16)
    d.line((cx+48,cy+25,cx+92,cy+50-swing), fill=skin, width=16)
    d.ellipse((cx-112,cy+50+swing,cx-84,cy+78+swing), fill=skin, outline=outline, width=4)
    d.ellipse((cx+78,cy+35-swing,cx+106,cy+63-swing), fill=skin, outline=outline, width=4)
    # torso
    d.rounded_rectangle((cx-63,cy-10,cx+63,cy+175), radius=48, fill=shirt, outline=outline, width=7)
    for by in [35,75,115]:
        d.ellipse((cx-6,cy+by-5,cx+6,cy+by+7), fill=(255,230,175), outline=outline, width=2)
    # oversized head and hair
    d.ellipse((cx-79,cy-150,cx+79,cy+18), fill=(224,157,105), outline=outline, width=7)
    d.pieslice((cx-80,cy-157,cx+80,cy+8), 180, 360, fill=(48,37,34), outline=outline, width=5)
    # expressive eyes, eyebrows and smile
    blink = (t % 3.4) > 3.25
    if blink:
        d.line((cx-41,cy-69,cx-18,cy-69), fill=(35,30,28), width=6)
        d.line((cx+18,cy-69,cx+41,cy-69), fill=(35,30,28), width=6)
    else:
        d.ellipse((cx-39,cy-83,cx-20,cy-58), fill=(35,30,28))
        d.ellipse((cx+20,cy-83,cx+39,cy-58), fill=(35,30,28))
    mouth_open = int(5 + 7*abs(math.sin(t*8.5)))
    d.ellipse((cx-13,cy-34,cx+13,cy-34+mouth_open), fill=(105,35,35), outline=(95,35,30), width=2)
    d.ellipse((cx-58,cy-48,cx-38,cy-37), fill=(238,119,100))
    d.ellipse((cx+38,cy-48,cx+58,cy-37), fill=(238,119,100))
    # title ribbon
    d.rounded_rectangle((45,55,675,125), radius=22, fill=(35,115,76), outline=(255,255,255), width=4)
    d.text((70,73), "CREATORKU  •  " + title.upper()[:24], font=font(25,True), fill=(255,255,255), stroke_width=1, stroke_fill=(20,65,45))
    # bold yellow subtitle with dark stroke
    lines = wrap(d, text, font(36,True), 600)
    line_h = 47
    panel_h = min(230, 32 + len(lines[:4])*line_h)
    panel_top = 1030
    d.rounded_rectangle((35,panel_top,685, panel_top+panel_h), radius=20, fill=(22,28,35), outline=(255,255,255), width=4)
    y = panel_top+15
    for line in lines[:4]:
        bbox = d.textbbox((0,0),line,font=font(36,True),stroke_width=3)
        tw = bbox[2]-bbox[0]
        x = max(52,(W-tw)//2)
        d.text((x,y),line,font=font(36,True),fill=(255,224,50),stroke_width=3,stroke_fill=(35,25,20))
        y += line_h
    d.text((42,1240), f"ANIMASI CERITA  •  {idx+1}/6", font=font(17,True), fill=(255,255,255), stroke_width=2, stroke_fill=(30,45,35))
    return im

def make_voice(text, path):
    gTTS(text=text, lang="id", slow=False).save(str(path))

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
    story_index = (int(date.strftime("%Y%m%d")) * 2 + (0 if slot == "siang" else 1)) % len(STORIES)
    story = STORIES[story_index]
    genre, title, story_lines = story
    title = f"{genre}: {title}"
    lines = list(story_lines)
    work = OUT / f"{date:%Y%m%d}_{slot}"
    work.mkdir(exist_ok=True)
    segments, audios = [], []
    for i, line in enumerate(lines):
        audio = work / f"voice_{i}.mp3"
        make_voice(line, audio)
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
