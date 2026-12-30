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

def draw_character(d, cx, cy, scale, shirt, pose, t, skin=(190,119,78)):
    s=scale; edge=(39,31,31); bob=int(4*math.sin(t*5)); cy+=bob
    stride=int(22*math.sin(t*5)) if pose in ("run","walk") else 0
    d.ellipse((cx-58*s,cy+230*s,cx+58*s,cy+254*s),fill=(35,32,35))
    d.line((cx-22*s,cy+140*s,cx-34*s+stride*s,cy+232*s),fill=edge,width=max(7,int(18*s)))
    d.line((cx+22*s,cy+140*s,cx+34*s-stride*s,cy+232*s),fill=edge,width=max(7,int(18*s)))
    d.line((cx-22*s,cy+140*s,cx-34*s+stride*s,cy+232*s),fill=(55,55,65),width=max(4,int(11*s)))
    d.line((cx+22*s,cy+140*s,cx+34*s-stride*s,cy+232*s),fill=(55,55,65),width=max(4,int(11*s)))
    arms={"scared":[(-48,-5,-88,-75),(48,-5,88,-75)],"point":[(-48,0,-78,55),(48,0,120,-25)],"hug":[(-48,0,-92,65),(48,0,92,65)],"run":[(-48,0,-100,-35),(48,0,100,65)]}.get(pose,[(-48,0,-92,35),(48,0,92,35)])
    for ax,ay,bx,by in arms:
        d.line((cx+ax*s,cy+ay*s,cx+bx*s,cy+by*s),fill=edge,width=max(8,int(23*s)))
        d.line((cx+ax*s,cy+ay*s,cx+bx*s,cy+by*s),fill=skin,width=max(5,int(15*s)))
        d.ellipse((cx+(bx-9)*s,cy+(by-9)*s,cx+(bx+9)*s,cy+(by+9)*s),fill=skin,outline=edge,width=3)
    d.rounded_rectangle((cx-61*s,cy-10*s,cx+61*s,cy+165*s),radius=int(32*s),fill=shirt,outline=edge,width=max(4,int(7*s)))
    d.rectangle((cx-16*s,cy-40*s,cx+16*s,cy+8*s),fill=skin)
    d.ellipse((cx-76*s,cy-164*s,cx+76*s,cy+12*s),fill=skin,outline=edge,width=max(4,int(7*s)))
    d.pieslice((cx-80*s,cy-178*s,cx+80*s,cy-2*s),180,360,fill=(43,31,29),outline=edge,width=4)
    if pose in ("scared","surprised"):
        d.line((cx-44*s,cy-92*s,cx-18*s,cy-104*s),fill=edge,width=5); d.line((cx+18*s,cy-104*s,cx+44*s,cy-92*s),fill=edge,width=5)
        d.ellipse((cx-39*s,cy-82*s,cx-18*s,cy-49*s),fill="white",outline=edge,width=2); d.ellipse((cx+18*s,cy-82*s,cx+39*s,cy-49*s),fill="white",outline=edge,width=2)
        d.ellipse((cx-12*s,cy-35*s,cx+12*s,cy-6*s),fill=(80,25,30))
    elif pose=="sad":
        d.line((cx-43*s,cy-100*s,cx-18*s,cy-88*s),fill=edge,width=5); d.line((cx+18*s,cy-88*s,cx+43*s,cy-100*s),fill=edge,width=5)
        d.arc((cx-22*s,cy-35*s,cx+22*s,cy+4*s),190,350,fill=edge,width=5)
        d.ellipse((cx-38*s,cy-78*s,cx-18*s,cy-52*s),fill=edge); d.ellipse((cx+18*s,cy-78*s,cx+38*s,cy-52*s),fill=edge)
        d.ellipse((cx+27*s,cy-40*s,cx+36*s,cy-19*s),fill=(95,190,235))
    elif pose=="happy":
        d.arc((cx-34*s,cy-55*s,cx+34*s,cy-5*s),5,175,fill=(91,37,34),width=7)
        d.arc((cx-44*s,cy-91*s,cx-10*s,cy-55*s),190,345,fill=edge,width=4); d.arc((cx+10*s,cy-91*s,cx+44*s,cy-55*s),195,350,fill=edge,width=4)
    elif pose=="angry":
        d.line((cx-44*s,cy-100*s,cx-15*s,cy-78*s),fill=edge,width=7); d.line((cx+15*s,cy-78*s,cx+44*s,cy-100*s),fill=edge,width=7)
        d.ellipse((cx-38*s,cy-78*s,cx-18*s,cy-53*s),fill=edge); d.ellipse((cx+18*s,cy-78*s,cx+38*s,cy-53*s),fill=edge)
        d.line((cx-16*s,cy-18*s,cx+16*s,cy-18*s),fill=edge,width=6)
    else:
        d.ellipse((cx-39*s,cy-78*s,cx-19*s,cy-52*s),fill="white",outline=edge,width=2); d.ellipse((cx+19*s,cy-78*s,cx+39*s,cy-52*s),fill="white",outline=edge,width=2)
        d.ellipse((cx-30*s,cy-72*s,cx-23*s,cy-57*s),fill=edge); d.ellipse((cx+23*s,cy-72*s,cx+30*s,cy-57*s),fill=edge)
        d.arc((cx-22*s,cy-42*s,cx+22*s,cy-5*s),5,175,fill=(91,37,34),width=5)

def draw_scene(text, title, idx, frame):
    im=Image.new("RGB",(W,H),(30,35,48)); d=ImageDraw.Draw(im); t=frame/FPS
    genre=title.split(":")[0]; low=(title+" "+text).lower()
    # Distinct location, weather and lighting for every genre/story.
    if genre in ("Horor","Misteri","Plot Twist"):
        d.rectangle((0,0,W,H),fill=(25,29,46)); d.ellipse((545,80,640,175),fill=(218,218,188))
        d.rectangle((35,220,685,900),fill=(65,57,65),outline=(23,21,29),width=10)
        d.polygon([(20,245),(360,80),(700,245)],fill=(43,37,47),outline=(20,18,25))
        for x in (90,510):
            d.rectangle((x,315,x+120,490),fill=(17,25,43),outline=(153,132,105),width=7)
            d.line((x+60,315,x+60,490),fill=(153,132,105),width=5)
        d.rectangle((280,540,455,900),fill=(91,57,47),outline=(25,21,25),width=8)
    elif genre=="Drama":
        d.rectangle((0,0,W,H),fill=(101,132,158)); d.rectangle((0,760,W,950),fill=(47,57,68))
        d.rectangle((55,420,665,850),fill=(75,88,98),outline=(34,40,47),width=8)
        d.rectangle((95,465,625,800),fill=(139,166,178),outline=(220,224,218),width=5)
        for x in range(10,730,45): d.line((x,120,x-70,410),fill=(205,222,230),width=4)
        d.rectangle((70,850,650,900),fill=(65,62,60))
    elif genre=="Komedi":
        d.rectangle((0,0,W,H),fill=(255,211,153)); d.rectangle((35,190,685,900),fill=(246,232,207),outline=(99,70,48),width=9)
        d.rectangle((470,340,645,880),fill=(142,91,56),outline=(65,42,30),width=8); d.line((470,590,645,590),fill=(65,42,30),width=7)
    elif genre in ("Persahabatan","Keluarga"):
        d.rectangle((0,0,W,H),fill=(154,202,222)); d.rectangle((35,210,685,900),fill=(238,218,183),outline=(91,67,49),width=9)
        d.rectangle((85,290,255,500),fill=(103,172,202),outline=(70,55,44),width=7)
        d.rectangle((470,390,625,880),fill=(119,78,50),outline=(64,43,30),width=8)
        d.rectangle((225,680,515,730),fill=(135,91,54),outline=(64,43,30),width=6)
    else:
        d.rectangle((0,0,W,H),fill=(111,183,220)); d.polygon([(0,680),(220,520),(420,690),(720,510),(720,950),(0,950)],fill=(75,145,99))
        d.polygon([(0,790),(260,690),(430,780),(720,690),(720,950),(0,950)],fill=(54,135,168))
        for x in (65,650):
            d.rectangle((x-12,390,x+12,740),fill=(103,69,43))
            d.ellipse((x-90,270,x+90,480),fill=(43,126,68),outline=(28,83,48),width=5)
    # Ground depth and foreground details
    d.rectangle((0,920,W,960),fill=(34,34,42) if genre in ("Horor","Misteri","Plot Twist") else (71,113,76))
    # Change the actual setting as the story advances, not just the character pose.
    if idx==1:
        d.rectangle((0,180,W,920),fill=(22,34,48) if genre in ("Horor","Misteri","Plot Twist") else (116,160,184))
        for x in (80,560):
            d.rectangle((x,300,x+95,610),fill=(18,27,40) if genre in ("Horor","Misteri","Plot Twist") else (190,218,228),outline=(180,165,135),width=7)
        d.rectangle((285,470,435,920),fill=(77,53,43),outline=(22,18,18),width=8)
    elif idx==2:
        d.rectangle((0,180,W,920),fill=(34,48,57) if genre in ("Horor","Misteri","Plot Twist") else (121,171,196))
        d.polygon([(0,400),(360,180),(720,400),(720,920),(0,920)],fill=(53,64,70) if genre in ("Horor","Misteri","Plot Twist") else (95,150,104))
        for x in range(35,720,110):
            d.line((x,920,360+(x-360)//3,430),fill=(102,90,76),width=5)
    elif idx==3:
        d.rectangle((0,180,W,920),fill=(38,43,58) if genre in ("Horor","Misteri","Plot Twist") else (185,207,211))
        d.rectangle((70,270,650,900),fill=(75,60,56),outline=(20,20,24),width=9)
        d.rectangle((115,325,605,850),fill=(17,28,42) if genre in ("Horor","Misteri","Plot Twist") else (132,180,195))
        d.ellipse((500,330,625,455),fill=(235,207,126) if genre not in ("Horor","Misteri","Plot Twist") else (164,187,205))
    elif idx>=4:
        d.rectangle((0,180,W,920),fill=(42,38,52) if genre in ("Horor","Misteri","Plot Twist") else (157,190,174))
        d.rectangle((40,610,680,900),fill=(67,57,53),outline=(28,25,24),width=7)
        for x in (130,590):
            d.ellipse((x-45,260,x+45,350),fill=(220,196,155) if genre not in ("Horor","Misteri","Plot Twist") else (120,128,145))
            d.line((x,350,x,700),fill=(40,38,43),width=8)
    # Action and framing change across the six beats.
    pose="walk"
    if genre in ("Horor","Misteri","Plot Twist") and idx>=2: pose="scared" if idx in (2,3) else "surprised"
    elif genre=="Drama" and idx in (1,2): pose="sad"
    elif genre=="Drama" and idx>=3: pose="happy"
    elif genre=="Komedi" and idx==0: pose="surprised"
    elif genre=="Komedi" and idx>=3: pose="point"
    elif genre in ("Persahabatan","Keluarga") and idx>=3: pose="happy" if idx==5 else "hug"
    elif genre=="Petualangan" and idx in (1,2,3,4): pose="run"
    elif genre=="Petualangan" and idx==5: pose="happy"
    main_x=350+int(24*math.sin(t*1.2)); main_y=570
    shirt=(42,139,199) if genre not in ("Horor","Misteri") else (92,91,119)
    # Supporting cast appears when the plot introduces a second person.
    support=(genre in ("Drama","Persahabatan","Keluarga") or (genre=="Komedi" and idx>=2) or (genre=="Petualangan" and idx>=2) or (genre in ("Horor","Plot Twist") and idx>=4))
    if support:
        sx=135 if idx%2==0 else 585
        draw_character(d,sx,620,0.66,(205,112,66),"sad" if genre=="Drama" else "walk",t,skin=(218,163,120))
    draw_character(d,main_x,main_y,0.92,shirt,pose,t)
    # Hand-drawn plot prop changes according to the actual story.
    px=575 if idx%2==0 else 145; py=770+int(6*math.sin(t*3))
    d.rounded_rectangle((px-48,py-48,px+48,py+48),radius=14,fill=(249,239,207),outline=(45,37,32),width=5)
    if any(k in low for k in ("ponsel","pesan","foto","surat","paket")):
        d.rounded_rectangle((px-24,py-38,px+24,py+38),radius=8,fill=(54,65,78),outline=(20,20,24),width=4); d.rectangle((px-16,py-24,px+16,py+20),fill=(135,199,218))
    elif any(k in low for k in ("payung","hujan")):
        d.arc((px-40,py-35,px+40,py+40),180,360,fill=(42,91,151),width=9); d.line((px,py,px,py+42),fill=(42,48,58),width=6)
    elif any(k in low for k in ("kucing","oyen")):
        d.ellipse((px-30,py-20,px+30,py+30),fill=(222,143,64),outline=(45,35,28),width=4)
        d.polygon([(px-25,py-10),(px-20,py-42),(px-2,py-20)],fill=(222,143,64),outline=(45,35,28)); d.polygon([(px+2,py-20),(px+22,py-42),(px+25,py-10)],fill=(222,143,64),outline=(45,35,28))
    elif any(k in low for k in ("peta","botol","sungai")):
        d.rectangle((px-28,py-30,px+28,py+30),fill=(226,202,140),outline=(80,61,40),width=3); d.line((px-18,py+12,px-4,py-10,px+12,py+8),fill=(70,111,83),width=4)
    elif any(k in low for k in ("bekal","makan","nasi")):
        d.rounded_rectangle((px-33,py-23,px+33,py+25),radius=9,fill=(221,92,69),outline=(75,43,33),width=4)
    else: d.ellipse((px-25,py-25,px+25,py+25),fill=(255,205,75),outline=(90,60,25),width=4)
    # clean title and subtitles
    d.rounded_rectangle((35,48,685,120),radius=18,fill=(24,31,43),outline=(245,239,218),width=3)
    d.text((58,69),"CREATORKU  •  "+title.upper()[:28],font=font(24,True),fill=(255,255,255))
    lines=wrap(d,text,font(34,True),590); ph=min(220,38+len(lines[:4])*44)
    d.rounded_rectangle((30,1015,690,1015+ph),radius=18,fill=(19,24,31),outline=(255,224,68),width=4)
    yy=1030
    for line in lines[:4]:
        tw=d.textbbox((0,0),line,font=font(34,True),stroke_width=2)[2]
        d.text((max(48,(W-tw)//2),yy),line,font=font(34,True),fill=(255,224,60),stroke_width=2,stroke_fill=(30,24,20)); yy+=44
    d.text((42,1240),f"SCENE {idx+1:02d}/06",font=font(18,True),fill=(255,255,255))
    # Animated motion-graphic accents and scene cue.
    pulse=0.5+0.5*math.sin(t*6)
    accent=(255,218,75) if genre not in ("Horor","Misteri","Plot Twist") else (110,205,255)
    gx=620-int(34*((t*1.8)%1.0))
    d.rounded_rectangle((gx,150,gx+12,150+int(70+45*pulse)),radius=6,fill=accent)
    d.ellipse((48,150,66+int(8*pulse),168+int(8*pulse)),outline=accent,width=4)
    if pose in ("run","scared","surprised"):
        for k in range(3):
            yy=320+k*24+int(8*math.sin(t*8+k))
            d.line((35,yy,105+int(18*pulse),yy-10),fill=accent,width=4)
    labels={0:"PEMBUKA",1:"PETUNJUK",2:"KONFLIK",3:"REAKSI",4:"PUNCAK",5:"PENUTUP"}
    tag=labels.get(idx,"ADEGAN")
    d.rounded_rectangle((500,1215,682,1260),radius=12,fill=(20,25,34),outline=accent,width=2)
    d.text((516,1227),tag,font=font(17,True),fill=accent)
    # Subtle animated camera push-in / pull-back and pan.
    # Camera zoom timing uses elapsed seconds, independent of render frame count.
    zoom=1.025+0.075*(0.5+0.5*math.sin(t*0.8+idx*0.85))
    nw,nh=int(W*zoom),int(H*zoom)
    scaled=im.resize((nw,nh),Image.Resampling.LANCZOS)
    pan=int(10*math.sin(t*1.3+idx))
    left=max(0,min(nw-W,(nw-W)//2+pan))
    top=max(0,(nh-H)//2)
    im=scaled.crop((left,top,left+W,top+H))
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
