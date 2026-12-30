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
    """Expressive articulated stickman with a real walk/run cycle."""
    s = scale
    edge = (28, 27, 34)
    bob = math.sin(t * (13 if pose == "run" else 8)) * (8 if pose == "run" else 4)
    lean = 10 * math.sin(t * 4) if pose in ("run", "scared") else 0
    cx = cx + int(lean * s)
    cy = cy + int(bob * s)
    head_r = int(39 * s)
    head_x, head_y = cx, cy - int(108 * s)

    def pt(x, y):
        return (int(cx + x * s), int(cy + y * s))

    def limb(points, width, color=edge):
        pts = [pt(x, y) for x, y in points]
        d.line(pts, fill=color, width=max(3, int(width * s)), joint="curve")
        for x, y in points[1:-1]:
            r = max(3, int(width * s * .42))
            px, py = pt(x, y)
            d.ellipse((px-r, py-r, px+r, py+r), fill=color)

    cycle = t * (15 if pose == "run" else 9)
    swing = math.sin(cycle)
    lift = abs(math.cos(cycle))
    # Legs: alternate strides instead of sliding parallel legs.
    if pose in ("run", "walk"):
        stride = 48 if pose == "run" else 25
        knee_l = (-stride * swing, 145 - 23 * lift)
        foot_l = (-stride * swing - 18 * math.sin(cycle + .8), 224 - 28 * lift)
        knee_r = (stride * swing, 145 - 23 * abs(math.sin(cycle + math.pi)))
        foot_r = (stride * swing + 18 * math.sin(cycle + math.pi + .8), 224 - 28 * abs(math.sin(cycle + math.pi)))
    elif pose == "scared":
        tremor = 5 * math.sin(t * 28)
        knee_l, foot_l = (-35 + tremor, 145), (-52 + tremor, 222)
        knee_r, foot_r = (35 - tremor, 145), (51 - tremor, 222)
    else:
        knee_l, foot_l = (-28, 145), (-35, 225)
        knee_r, foot_r = (28, 145), (36, 225)

    # Arms are posed around moving shoulder/elbow joints.
    if pose == "run":
        arm_l = [(-27, -48), (-83 - 23*swing, -8 - 22*lift), (-55 - 36*swing, 38 - 28*lift)]
        arm_r = [(27, -48), (83 + 23*swing, -8 + 22*lift), (55 + 36*swing, 38 + 28*lift)]
    elif pose in ("scared", "surprised"):
        arm_l = [(-27, -48), (-66, -92), (-88, -125)]
        arm_r = [(27, -48), (66, -92), (88, -125)]
    elif pose == "point":
        arm_l = [(-27, -48), (-65, -8), (-86, 42)]
        arm_r = [(27, -48), (77, -92), (133, -102)]
    elif pose == "hug":
        arm_l = [(-27, -48), (-78, -5), (-58, 30)]
        arm_r = [(27, -48), (78, -5), (58, 30)]
    elif pose == "sad":
        arm_l = [(-27, -48), (-65, 5), (-48, 68)]
        arm_r = [(27, -48), (65, 5), (48, 68)]
    elif pose == "angry":
        arm_l = [(-27, -48), (-78, -15), (-62, 25)]
        arm_r = [(27, -48), (78, -15), (62, 25)]
    else:
        wave = math.sin(t * 3) * 12
        arm_l = [(-27, -48), (-68, -5-wave), (-80, 38-wave)]
        arm_r = [(27, -48), (68, -5+wave), (80, 38+wave)]

    # Back arm/leg first, then torso and front limbs.
    limb([(-10, 78), knee_l, foot_l], 13)
    limb([(10, 78), knee_r, foot_r], 13)
    # Shoes
    for fx, fy, direction in ((foot_l[0], foot_l[1], -1), (foot_r[0], foot_r[1], 1)):
        x, y = pt(fx, fy)
        d.ellipse((x-15*s, y-6*s, x+18*s, y+8*s), fill=(36,35,42), outline=edge, width=max(2,int(3*s)))
    limb(arm_l, 14)
    limb(arm_r, 14)
    # Stick body with a colored shirt stripe.
    limb([(0, -55), (0, 78)], 23, edge)
    limb([(0, -48), (0, 70)], 13, shirt)
    # Neck and head.
    d.line((cx, cy-68*s, cx, cy-66*s), fill=skin, width=max(4,int(11*s)))
    hx, hy = int(head_x), int(head_y)
    d.ellipse((hx-head_r,hy-head_r,hx+head_r,hy+head_r), fill=skin, outline=edge, width=max(3,int(5*s)))
    # Hair silhouette and eyebrows/eyes/mouth.
    d.arc((hx-head_r-2,hy-head_r-7,hx+head_r+2,hy+head_r//2),180,355,fill=(40,29,30),width=max(5,int(12*s)))
    eye_y = hy - int(3*s)
    eye_dx = int(15*s)
    if pose in ("scared", "surprised"):
        for ex in (hx-eye_dx,hx+eye_dx):
            rr=max(4,int(7*s))
            d.ellipse((ex-rr,eye_y-rr,ex+rr,eye_y+rr+5),fill="white",outline=edge,width=2)
            d.ellipse((ex-2,eye_y-1,ex+3,eye_y+5),fill=edge)
        d.ellipse((hx-7*s,hy+16*s,hx+7*s,hy+34*s),fill=(75,30,34))
        d.line((hx-25*s,hy-19*s,hx-10*s,hy-24*s),fill=edge,width=max(2,int(4*s)))
        d.line((hx+10*s,hy-24*s,hx+25*s,hy-19*s),fill=edge,width=max(2,int(4*s)))
    elif pose == "sad":
        for ex in (hx-eye_dx,hx+eye_dx):
            d.ellipse((ex-4*s,eye_y-3*s,ex+4*s,eye_y+6*s),fill=edge)
        d.arc((hx-12*s,hy+12*s,hx+12*s,hy+35*s),190,350,fill=edge,width=max(2,int(4*s)))
        d.ellipse((hx+20*s,hy+5*s,hx+27*s,hy+22*s),fill=(105,194,235))
    elif pose == "angry":
        d.line((hx-27*s,hy-18*s,hx-8*s,hy-8*s),fill=edge,width=max(3,int(5*s)))
        d.line((hx+8*s,hy-8*s,hx+27*s,hy-18*s),fill=edge,width=max(3,int(5*s)))
        d.ellipse((hx-19*s,eye_y-3*s,hx-11*s,eye_y+5*s),fill=edge)
        d.ellipse((hx+11*s,eye_y-3*s,hx+19*s,eye_y+5*s),fill=edge)
        d.line((hx-10*s,hy+24*s,hx+10*s,hy+24*s),fill=edge,width=max(3,int(4*s)))
    elif pose == "happy":
        d.arc((hx-27*s,hy-12*s,hx-5*s,hy+8*s),190,345,fill=edge,width=max(3,int(4*s)))
        d.arc((hx+5*s,hy-12*s,hx+27*s,hy+8*s),195,350,fill=edge,width=max(3,int(4*s)))
        d.arc((hx-17*s,hy+7*s,hx+17*s,hy+32*s),5,175,fill=(100,35,35),width=max(3,int(5*s)))
    else:
        for ex in (hx-eye_dx,hx+eye_dx):
            d.ellipse((ex-4*s,eye_y-3*s,ex+4*s,eye_y+5*s),fill=edge)
        d.arc((hx-15*s,hy+12*s,hx+15*s,hy+30*s),5,175,fill=edge,width=max(2,int(4*s)))
    # Small animated hand gestures make the pose read clearly.
    if pose in ("point", "scared", "surprised"):
        hx2, hy2 = pt(arm_r[-1][0], arm_r[-1][1])
        d.ellipse((hx2-7*s,hy2-7*s,hx2+7*s,hy2+7*s),fill=skin,outline=edge,width=2)


def draw_scene(text, title, idx, frame):
    im = Image.new("RGB", (W, H), (25, 30, 42))
    d = ImageDraw.Draw(im)
    t = frame / FPS
    genre = title.split(":")[0]
    low = (title + " " + text).lower()
    pulse = .5 + .5 * math.sin(t * 6)
    dark = genre in ("Horor", "Misteri", "Plot Twist")
    accent = (115, 205, 255) if dark else (255, 213, 84)

    # Scene-specific environments: each beat changes location, depth and lighting.
    if genre in ("Horor", "Misteri", "Plot Twist"):
        stages = [
            ("KAMAR GELAP", (25, 31, 49)),
            ("KORIDOR", (19, 28, 43)),
            ("PINTU", (27, 26, 39)),
            ("RUANG BELAKANG", (24, 32, 48)),
            ("LOTENG", (35, 30, 42)),
            ("RAHASIA", (16, 23, 37))
        ]
        _, bg = stages[idx % 6]
        d.rectangle((0,0,W,H), fill=bg)
        # Wall panels, floor perspective and atmospheric window light.
        d.rectangle((0,0,W,880), fill=bg)
        d.polygon([(0,880),(W,880),(W,1280),(0,1280)], fill=(31,30,40))
        if idx == 0:
            d.rectangle((75,245,300,620), fill=(18,25,42), outline=(127,112,104), width=8)
            d.line((187,245,187,620), fill=(127,112,104), width=5)
            d.rectangle((430,510,645,860), fill=(75,53,48), outline=(17,16,23), width=9)
            d.ellipse((470,130,555,215), fill=(204,210,193))
            d.rectangle((395,710,625,750), fill=(91,65,49))
            d.line((435,750,420,900), fill=(38,31,30), width=13)
            d.line((590,750,605,900), fill=(38,31,30), width=13)
        elif idx == 1:
            d.polygon([(0,180),(360,70),(720,180),(720,830),(0,830)], fill=(39,42,56))
            d.polygon([(0,830),(360,610),(720,830),(720,1050),(0,1050)], fill=(52,48,55))
            for x in (70,510):
                d.rectangle((x,270,x+125,710), fill=(20,24,38), outline=(122,103,86), width=7)
                d.ellipse((x+90,470,x+103,483), fill=(226,187,102))
            for x in range(30,720,90):
                d.line((360,610,x,1040), fill=(82,75,76), width=3)
        elif idx == 2:
            d.rectangle((165,150,555,970), fill=(91,59,48), outline=(17,18,24), width=16)
            d.rectangle((195,180,525,940), fill=(114,72,54), outline=(156,119,84), width=5)
            d.ellipse((470,550,500,580), fill=(238,191,95))
            d.polygon([(0,0),(210,0),(360,880),(0,880)], fill=(39,45,62))
            d.line((0,875,720,875), fill=(12,14,21), width=10)
        elif idx == 3:
            d.rectangle((40,210,680,850), fill=(35,40,55), outline=(91,78,71), width=12)
            d.ellipse((430,260,620,450), fill=(194,201,191))
            d.polygon([(520,430),(720,900),(330,900)], fill=(92,105,126))
            d.rectangle((75,650,260,790), fill=(63,48,45), outline=(16,18,25), width=8)
        elif idx == 4:
            d.polygon([(0,220),(360,40),(720,220),(720,900),(0,900)], fill=(66,49,48))
            for x in range(40,720,110):
                d.line((x,200,x+100,800), fill=(34,27,31), width=13)
            d.rectangle((250,690,485,855), fill=(102,72,46), outline=(24,22,25), width=9)
            d.line((270,745,460,745), fill=(48,36,30), width=7)
        else:
            d.rectangle((65,180,655,850), fill=(33,39,54), outline=(93,86,83), width=10)
            d.ellipse((240,230,485,475), fill=(100,120,139), outline=(184,187,174), width=9)
            d.rectangle((300,500,430,860), fill=(67,48,48), outline=(14,16,23), width=7)
            d.polygon([(0,850),(360,650),(720,850),(720,1280),(0,1280)], fill=(38,38,48))
        # Moonlight and floating dust.
        for k in range(12):
            x = (k*67 + int(t*13)) % W
            y = 180 + (k*91) % 620
            r = 2 + (k%3)
            d.ellipse((x-r,y-r,x+r,y+r), fill=(126,153,176))
    elif genre == "Drama":
        d.rectangle((0,0,W,H), fill=(91,125,151))
        if idx <= 2:
            # Rainy bus stop and road with a vanishing-point perspective.
            d.rectangle((0,0,W,760), fill=(112,147,171))
            d.polygon([(0,770),(720,770),(720,1280),(0,1280)], fill=(54,67,80))
            d.rectangle((60,350,660,795), fill=(61,78,90), outline=(205,213,209), width=8)
            d.rectangle((85,380,635,740), fill=(139,170,181))
            d.line((110,350,110,790), fill=(213,217,205), width=12)
            d.line((610,350,610,790), fill=(213,217,205), width=12)
            d.line((0,930,720,930), fill=(202,202,184), width=5)
            for k in range(14):
                x=(k*57+int(t*70))%W
                d.line((x,120+(k*73)%680,x-18,170+(k*73)%680), fill=(207,224,232), width=3)
        elif idx == 3:
            d.rectangle((0,0,W,900), fill=(116,147,164))
            d.rectangle((95,240,625,930), fill=(175,166,142), outline=(64,57,52), width=10)
            d.rectangle((155,330,565,850), fill=(83,103,119))
            d.ellipse((515,375,540,400), fill=(235,195,108))
            d.polygon([(0,900),(720,900),(720,1280),(0,1280)], fill=(56,58,63))
        else:
            d.rectangle((0,0,W,880), fill=(183,157,126))
            d.rectangle((70,220,650,780), fill=(87,112,123), outline=(58,51,46), width=10)
            d.rectangle((100,250,620,750), fill=(228,185,124))
            d.polygon([(0,880),(720,880),(720,1280),(0,1280)], fill=(88,75,65))
    elif genre == "Komedi":
        palettes=[(248,211,158),(177,213,224),(240,191,138),(221,205,171),(242,222,177),(184,218,190)]
        d.rectangle((0,0,W,H), fill=palettes[idx%len(palettes)])
        d.rectangle((0,0,W,850), fill=palettes[idx%len(palettes)])
        if idx in (0,1):
            d.rectangle((55,220,665,850), fill=(250,237,209), outline=(106,77,52), width=10)
            d.rectangle((95,300,290,530), fill=(114,178,207), outline=(85,69,52), width=7)
            d.rectangle((430,390,620,850), fill=(146,94,57), outline=(68,44,30), width=8)
        elif idx in (2,3):
            d.rectangle((0,0,W,820), fill=(207,225,201))
            d.rectangle((80,300,640,830), fill=(245,235,206), outline=(88,75,56), width=8)
            d.ellipse((90,150,240,300), fill=(238,207,126))
        else:
            d.rectangle((70,230,650,890), fill=(238,228,207), outline=(88,67,48), width=9)
            d.rectangle((390,340,630,875), fill=(120,76,50), outline=(65,42,31), width=8)
            d.line((390,600,630,600), fill=(65,42,31), width=8)
        d.rectangle((0,900,W,H), fill=(92,133,94))
    elif genre in ("Persahabatan","Keluarga"):
        d.rectangle((0,0,W,H), fill=(139,190,208))
        if genre == "Persahabatan":
            if idx <= 1:
                d.rectangle((25,190,695,900), fill=(230,219,185), outline=(91,73,53), width=9)
                for x in (80,285,490):
                    d.rectangle((x,270,x+135,480), fill=(111,175,202), outline=(89,75,55), width=6)
                d.rectangle((80,700,640,760), fill=(119,80,51))
            elif idx <= 3:
                d.rectangle((0,0,W,900), fill=(190,213,207))
                for x in (70,270,470):
                    d.rectangle((x,260,x+125,650), fill=(77,123,146), outline=(54,57,52), width=7)
                d.rectangle((0,790,W,900), fill=(140,102,67))
            else:
                d.rectangle((45,180,675,890), fill=(228,219,188), outline=(87,70,53), width=8)
                d.rectangle((120,600,600,680), fill=(118,79,51))
                d.rectangle((145,500,575,590), fill=(185,139,88))
        else:
            if idx in (0,1,2):
                d.rectangle((35,190,685,900), fill=(236,218,183), outline=(91,68,48), width=9)
                d.rectangle((90,320,310,560), fill=(111,179,205), outline=(75,61,48), width=7)
                d.rectangle((390,560,630,620), fill=(131,88,53))
                d.line((420,620,410,900), fill=(70,53,41), width=12)
                d.line((600,620,610,900), fill=(70,53,41), width=12)
            else:
                d.rectangle((0,0,W,900), fill=(191,207,183))
                d.rectangle((70,250,650,850), fill=(231,218,190), outline=(83,67,52), width=9)
                d.rectangle((160,680,560,750), fill=(123,82,53))
        d.rectangle((0,920,W,H), fill=(83,125,91))
    else:
        # Adventure: river, forest, trail, ancient tree, cave, discovery.
        d.rectangle((0,0,W,H), fill=(117,183,218))
        d.ellipse((500,95,625,220), fill=(255,222,133))
        if idx == 0:
            d.polygon([(0,610),(170,430),(360,620),(570,420),(720,600),(720,950),(0,950)], fill=(71,140,91))
            d.polygon([(0,760),(220,680),(470,770),(720,650),(720,1080),(0,1080)], fill=(53,146,171))
        elif idx in (1,2):
            d.polygon([(0,620),(140,360),(280,620),(430,340),(720,620),(720,930),(0,930)], fill=(52,126,82))
            for x in (80,220,510,650):
                d.rectangle((x-10,400,x+10,880), fill=(98,65,42))
                d.ellipse((x-100,240,x+100,520), fill=(44,125,70))
            d.polygon([(210,1280),(360,760),(510,1280)], fill=(190,164,108))
        elif idx == 3:
            d.rectangle((0,0,W,900), fill=(67,127,91))
            d.ellipse((90,160,630,720), fill=(45,93,63), outline=(83,135,83), width=20)
            d.ellipse((200,280,520,650), fill=(20,43,37))
        else:
            d.rectangle((0,0,W,920), fill=(74,128,100))
            d.polygon([(0,720),(160,430),(350,690),(540,410),(720,700),(720,950),(0,950)], fill=(47,100,69))
            if idx == 4:
                d.rectangle((245,720,475,860), fill=(100,76,52), outline=(32,29,24), width=9)
            else:
                d.ellipse((270,680,450,860), fill=(255,213,92), outline=(90,66,37), width=8)
                d.line((310,770,410,770), fill=(130,87,36), width=8)
        d.rectangle((0,950,W,H), fill=(63,112,78))

    # Environment animation: rain, drifting light, moving clouds and foreground depth.
    if genre == "Drama" and idx <= 2:
        for k in range(24):
            x=(k*41+int(t*105))%W
            y=(k*53+int(t*170))%900
            d.line((x,y,x-12,y+30), fill=(198,218,226), width=2)
    elif dark:
        d.ellipse((530+int(12*math.sin(t)),100,630+int(12*math.sin(t)),200), outline=(101,136,170), width=3)
    else:
        cloud_x=int((t*20)%820)-100
        d.ellipse((cloud_x,120,cloud_x+110,175), fill=(220,235,229))
        d.ellipse((cloud_x+45,95,cloud_x+165,180), fill=(220,235,229))

    # Ground line and depth shadows.
    if genre not in ("Horor","Misteri","Plot Twist"):
        d.ellipse((25,955,695,1045), fill=(47,57,57) if genre=="Drama" else (55,78,62))
    else:
        d.line((0,955,W,955), fill=(9,12,20), width=10)

    # Character blocking changes per beat; the camera follows the action.
    positions = [350, 420, 300, 445, 330, 395]
    main_x = positions[idx % 6] + int(12*math.sin(t*2.6))
    main_y = 650 + int(7*math.sin(t*7))
    pose = "walk"
    if dark and idx >= 2:
        pose = "scared" if idx in (2,3) else "surprised"
    elif genre == "Drama" and idx in (1,2):
        pose = "sad"
    elif genre == "Drama" and idx >= 3:
        pose = "happy"
    elif genre == "Komedi" and idx in (0,3,4):
        pose = "surprised" if idx == 0 else "point"
    elif genre in ("Persahabatan","Keluarga") and idx >= 3:
        pose = "hug" if idx in (3,4) else "happy"
    elif genre == "Petualangan" and idx in (1,2,3,4):
        pose = "run"
    elif genre == "Petualangan" and idx == 5:
        pose = "happy"
    elif idx == 5:
        pose = "surprised"

    shirt = (49,145,205) if not dark else (100,107,142)
    # Supporting cast enters and changes side as the scene develops.
    support_needed = genre in ("Drama","Persahabatan","Keluarga") or (genre=="Komedi" and idx>=2) or (genre=="Petualangan" and idx>=2) or (dark and idx>=4)
    if support_needed:
        sx = 150 if idx % 2 == 0 else 575
        support_pose = "sad" if genre=="Drama" and idx<3 else ("happy" if idx>=4 else "walk")
        draw_character(d, sx, 675, .72, (211,120,69), support_pose, t+1.1, skin=(218,163,120))
    if genre in ("Persahabatan","Keluarga") and idx >= 4:
        draw_character(d, 570, 690, .60, (89,151,102), "happy", t+2.0, skin=(188,135,100))
    draw_character(d, main_x, main_y, .96, shirt, pose, t)

    # Story prop is selected from the narrated line.
    px = 590 if idx % 2 == 0 else 125
    py = 790 + int(9*math.sin(t*4))
    if any(k in low for k in ("ponsel","pesan","foto","surat","paket")):
        d.rounded_rectangle((px-33,py-58,px+33,py+58),radius=12,fill=(43,55,69),outline=(15,17,22),width=5)
        d.rounded_rectangle((px-24,py-42,px+24,py+38),radius=5,fill=(126,196,216))
        d.ellipse((px-5,py+44,px+5,py+54),fill=(220,220,215))
    elif any(k in low for k in ("payung","hujan")):
        d.arc((px-62,py-50,px+62,py+55),180,360,fill=(43,93,158),width=11)
        d.line((px,py+2,px,py+82),fill=(45,47,55),width=7)
    elif any(k in low for k in ("kucing","oyen")):
        d.ellipse((px-38,py-22,px+38,py+34),fill=(222,143,64),outline=(45,35,28),width=4)
        d.polygon([(px-30,py-8),(px-28,py-50),(px-3,py-22)],fill=(222,143,64),outline=(45,35,28))
        d.polygon([(px+3,py-22),(px+28,py-50),(px+30,py-8)],fill=(222,143,64),outline=(45,35,28))
        d.ellipse((px-16,py-3,px-8,py+6),fill=(30,30,30)); d.ellipse((px+8,py-3,px+16,py+6),fill=(30,30,30))
    elif any(k in low for k in ("peta","botol","sungai")):
        d.rounded_rectangle((px-38,py-48,px+38,py+48),radius=12,fill=(211,229,207),outline=(55,75,58),width=4)
        d.line((px-23,py+20,px-2,py-12,px+20,py+12),fill=(65,125,83),width=5)
    elif any(k in low for k in ("bekal","makan","nasi")):
        d.rounded_rectangle((px-42,py-30,px+42,py+30),radius=12,fill=(220,91,67),outline=(75,43,33),width=5)
    else:
        d.rounded_rectangle((px-34,py-34,px+34,py+34),radius=10,fill=(246,217,146),outline=(73,54,38),width=5)

    # Stronger motion graphics: moving focus ring, speed lines and scene number.
    ring_r = int(31 + 8*pulse)
    focus_x = main_x + int(65*math.sin(t*1.8))
    focus_y = 455 + int(10*math.sin(t*2.2))
    d.ellipse((focus_x-ring_r,focus_y-ring_r,focus_x+ring_r,focus_y+ring_r), outline=accent, width=3)
    d.arc((focus_x-48,focus_y-48,focus_x+48,focus_y+48), int(t*110)%360, int(t*110)%360+110, fill=accent, width=6)
    if pose in ("run","scared","surprised"):
        for k in range(5):
            yy=355+k*22+int(7*math.sin(t*12+k))
            d.line((22,yy,95+int(28*pulse),yy-14),fill=accent,width=4)
    # Scene transition wipe during the opening frames of each segment.
    if t < .42:
        wipe = int(W * (1 - t/.42))
        d.rectangle((0,0,wipe,960), fill=(245,224,177) if not dark else (117,173,201))
        d.rectangle((wipe,0,min(W,wipe+9),960), fill=accent)

    # Typography and safe subtitle area.
    d.rounded_rectangle((32,42,688,120),radius=20,fill=(18,24,34),outline=(245,239,218),width=3)
    d.text((55,66),"CREATORKU  •  "+title.upper()[:28],font=font(23,True),fill=(255,255,255))
    lines = wrap(d, text, font(32,True), 590)
    ph = min(210, 35 + len(lines[:4])*42)
    d.rounded_rectangle((24,1010,696,1010+ph),radius=22,fill=(15,20,29),outline=accent,width=4)
    yy = 1025
    for line in lines[:4]:
        tw = d.textbbox((0,0),line,font=font(32,True),stroke_width=2)[2]
        d.text((max(42,(W-tw)//2),yy),line,font=font(32,True),fill=(255,229,100),stroke_width=2,stroke_fill=(25,21,20))
        yy += 42
    d.text((42,1240),f"SCENE {idx+1:02d}/06",font=font(18,True),fill=(255,255,255))
    labels = ["PEMBUKA","PETUNJUK","KONFLIK","REAKSI","PUNCAK","PENUTUP"]
    tag = labels[idx % 6]
    d.rounded_rectangle((500,1210,682,1260),radius=13,fill=(17,23,33),outline=accent,width=2)
    d.text((515,1227),tag,font=font(17,True),fill=accent)

    # Camera movement reacts to the beat: push-in on conflict/reveal, pull-back on calm.
    beat = [0.015,0.035,0.075,0.055,0.095,0.025][idx % 6]
    zoom = 1.035 + beat + .025*(.5+.5*math.sin(t*2.0+idx))
    nw, nh = int(W*zoom), int(H*zoom)
    scaled = im.resize((nw,nh),Image.Resampling.LANCZOS)
    pan_range = max(0,nw-W)
    pan = int(pan_range*(.5 + .30*math.sin(t*1.45 + idx*.9)))
    top = max(0,(nh-H)//2 + int(8*math.sin(t*1.1)))
    im = scaled.crop((pan,top,pan+W,top+H))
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
