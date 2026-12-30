import datetime, math, os, random, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
import requests

W,H,FPS=720,1280,15
OUT=Path("output"); OUT.mkdir(exist_ok=True)
# Pilot story: original mystery with a clear hook, escalation and reveal.
TITLE="PESAN SUARA DARI BESOK"
SCENES=[
 {"line":"Jam dua belas malam, ponsel Rian menerima pesan suara dari nomornya sendiri.","place":"bedroom","pose":"walk","beat":"HOOK","color":(20,28,48)},
 {"line":"Suara di pesan itu berbisik, jangan keluar kamar selama satu menit.","place":"bedroom","pose":"surprised","beat":"WARNING","color":(24,31,51)},
 {"line":"Rian tertawa gugup. Tapi rekaman berikutnya menyebut sesuatu yang belum terjadi.","place":"hall","pose":"scared","beat":"MYSTERY","color":(17,24,42)},
 {"line":"Tiga ketukan terdengar. Lampu berkedip, lalu gagang pintu bergerak sendiri.","place":"door","pose":"scared","beat":"TENSION","color":(31,25,34)},
 {"line":"Ponselnya bergetar lagi: sekarang lihat ke bawah tempat tidur.","place":"bedroom","pose":"surprised","beat":"REVEAL","color":(18,24,40)},
 {"line":"Rian menunduk perlahan. Dari kolong, muncul tangan yang menggenggam ponsel.","place":"bedroom","pose":"scared","beat":"CLIMAX","color":(12,17,31)},
 {"line":"Layar ponsel menyala. Pesan baru: jangan takut, aku adalah kamu yang kemarin.","place":"close","pose":"surprised","beat":"TWIST","color":(22,27,45)}
]
FULL=" ".join(s["line"] for s in SCENES)

def font(sz,b=False):
 p="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
 return ImageFont.truetype(p,sz) if os.path.exists(p) else ImageFont.load_default()

def center(d,y,txt,f,fill,stroke=0):
 box=d.textbbox((0,0),txt,font=f,stroke_width=stroke)
 d.text(((W-(box[2]-box[0]))//2,y),txt,font=f,fill=fill,stroke_width=stroke,stroke_fill=(5,7,13))

def stickman(d,x,y,scale,t,pose,shirt=(72,166,220),skin=(221,170,130)):
 s=scale; edge=(16,19,27); bob=math.sin(t*8)*4*s
 x=int(x); y=int(y+bob)
 # shadow
 d.ellipse((x-58*s,y+214*s,x+58*s,y+235*s),fill=(8,12,20))
 # limb helper
 def line(points,w=12,col=edge):
  pts=[(int(x+a*s),int(y+b*s)) for a,b in points]
  d.line(pts,fill=col,width=max(2,int(w*s)),joint="curve")
  for px,py in pts[1:-1]:
   rr=max(2,int(w*s*.42)); d.ellipse((px-rr,py-rr,px+rr,py+rr),fill=col)
 cyc=t*9
 if pose in ("run","walk"):
  stride=48 if pose=="run" else 22
  legs=[[(-8,76),(-stride*math.sin(cyc),145),(-stride*math.sin(cyc)-20*math.cos(cyc),220)],
        [(8,76),(stride*math.sin(cyc),145),(stride*math.sin(cyc)+20*math.cos(cyc),220)]]
 else: legs=[[(-8,76),(-30,145),(-38,220)],[(8,76),(30,145),(38,220)]]
 for p in legs: line(p,14)
 if pose=="run":
  arms=[[(-25,-48),(-75,-5-20*math.sin(cyc)),(-95,35)],[(25,-48),(75,-5+20*math.sin(cyc)),(95,35)]]
 elif pose in ("scared","surprised"):
  arms=[[(-25,-48),(-68,-90),(-90,-125)],[(25,-48),(68,-90),(90,-125)]]
 elif pose=="point":
  arms=[[(-25,-48),(-70,-5),(-85,35)],[(25,-48),(75,-90),(135,-105)]]
 else:
  wave=math.sin(t*3)*12
  arms=[[(-25,-48),(-65,-5-wave),(-82,35-wave)],[(25,-48),(65,-5+wave),(82,35+wave)]]
 for p in arms: line(p,13)
 line([(0,-58),(0,78)],24,edge); line([(0,-48),(0,70)],13,shirt)
 # neck/head
 d.ellipse((x-43*s,y-198*s,x+43*s,y-112*s),fill=skin,outline=edge,width=max(2,int(5*s)))
 # hair cap
 d.arc((x-44*s,y-205*s,x+44*s,y-130*s),180,355,fill=(30,25,28),width=max(3,int(12*s)))
 ey=y-157*s
 if pose in ("scared","surprised"):
  for ex in (x-16*s,x+16*s):
   d.ellipse((ex-7*s,ey-8*s,ex+7*s,ey+8*s),fill="white",outline=edge,width=2)
   d.ellipse((ex-2*s,ey-2*s,ex+3*s,ey+4*s),fill=edge)
  d.ellipse((x-7*s,y-143*s,x+7*s,y-123*s),fill=(65,25,32))
 elif pose=="sad":
  d.arc((x-16*s,y-150*s,x+16*s,y-125*s),190,350,fill=edge,width=3)
  d.ellipse((x+22*s,y-149*s,x+29*s,y-129*s),fill=(105,190,235))
 else:
  for ex in (x-16*s,x+16*s): d.ellipse((ex-4*s,ey-3*s,ex+4*s,ey+5*s),fill=edge)
  d.arc((x-15*s,y-148*s,x+15*s,y-125*s),5,175,fill=edge,width=3)

def draw(scene,idx,frame):
 im=Image.new("RGB",(W,H),scene["color"]); d=ImageDraw.Draw(im)
 t=frame/FPS; place=scene["place"]; dark=(12,18,31)
 # Cinematic set dressing and depth planes
 if place in ("bedroom","close"):
  d.rectangle((0,0,W,850),fill=(28,35,55))
  d.rectangle((45,180,240,510),fill=(13,22,41),outline=(102,112,133),width=8)
  d.line((142,180,142,510),fill=(82,95,119),width=5)
  d.rectangle((425,400,655,890),fill=(74,48,43),outline=(12,15,24),width=12)
  d.ellipse((475,465,490,480),fill=(236,191,105))
  d.polygon([(0,860),(720,860),(720,1280),(0,1280)],fill=(35,34,43))
  d.rectangle((60,780,660,865),fill=(74,53,46))
  if place=="close":
   d.ellipse((500,170,650,320),outline=(106,142,174),width=4)
 elif place=="hall":
  d.polygon([(0,170),(360,60),(720,170),(720,910),(0,910)],fill=(32,39,55))
  d.polygon([(0,910),(360,650),(720,910),(720,1280),(0,1280)],fill=(43,42,51))
  for xx in (65,525):
   d.rectangle((xx,260,xx+125,750),fill=(14,22,38),outline=(112,91,76),width=8)
  for xx in range(0,720,90): d.line((360,650,xx,1100),fill=(69,65,69),width=3)
 else:
  d.rectangle((0,0,W,900),fill=(30,28,39))
  d.rectangle((170,140,550,980),fill=(83,51,43),outline=(13,15,23),width=15)
  d.rectangle((195,165,525,955),fill=(106,67,52),outline=(143,102,75),width=5)
  d.ellipse((470,550,495,575),fill=(236,184,93))
 # atmospheric light cone, dust and moving scanline
 glow=24+int(12*(.5+.5*math.sin(t*2)))
 d.ellipse((470-glow,90-glow,610+glow,230+glow),outline=(94,126,158),width=3)
 for k in range(18):
  xx=(k*47+int(t*17))%W; yy=(k*71+int(t*11))%870
  d.ellipse((xx,yy,xx+3,yy+3),fill=(108,130,153))
 # phone prop with pulsing notification
 px=570 if idx%2==0 else 140; py=780
 d.rounded_rectangle((px-36,py-65,px+36,py+65),radius=13,fill=(13,19,29),outline=(172,187,199),width=4)
 d.rounded_rectangle((px-27,py-50,px+27,py+45),radius=5,fill=(90,154,177))
 d.ellipse((px-5,py+51,px+5,py+59),fill=(210,216,218))
 rr=13+int(5*(.5+.5*math.sin(t*8)))
 d.ellipse((px+20-rr,py-47-rr,px+20+rr,py-47+rr),fill=(239,72,72))
 # Character staging changes per beat
 positions=[330,390,300,420,350,300,365]
 if idx==5:
  # mysterious hand silhouette beneath bed
  d.ellipse((230,855,480,1015),fill=(5,8,15))
  d.line((340,930,390,875,435,900),fill=(174,137,112),width=19)
  d.ellipse((422,883,450,910),fill=(174,137,112))
 stickman(d,positions[idx]+int(15*math.sin(t*2)),680,.92,t,scene["pose"])
 # Dynamic comic accents: speed lines, impact rays, focus reticle
 accent=(105,192,235)
 if idx in (2,3,5):
  for k in range(6):
   yy=340+k*25+int(7*math.sin(t*10+k))
   d.line((18,yy,100+int(18*math.sin(t*4)),yy-18),fill=accent,width=3)
 if idx in (3,5,6):
  cx=360+int(9*math.sin(t*2)); cy=470
  d.arc((cx-95,cy-95,cx+95,cy+95),int(t*120)%360,int(t*120)%360+220,fill=(245,191,92),width=5)
 # opening/scene wipe and beat typography
 if t<.32:
  x=int(W*(1-t/.32))
  d.rectangle((0,0,x,930),fill=(8,13,24))
  d.rectangle((x,0,min(W,x+8),930),fill=accent)
 d.rounded_rectangle((30,35,690,112),radius=18,fill=(8,13,23),outline=(106,151,183),width=2)
 center(d,59,TITLE,font(24,True),(245,247,250))
 # captions: one readable line group, safe from bottom UI
 words=scene["line"].split(); lines=[]; cur=""
 for word in words:
  test=(cur+" "+word).strip()
  if d.textbbox((0,0),test,font=font(29,True))[2]<610: cur=test
  else: lines.append(cur); cur=word
 if cur: lines.append(cur)
 d.rounded_rectangle((28,1000,692,1165),radius=20,fill=(7,11,19),outline=(245,190,83),width=3)
 for j,line in enumerate(lines[:3]): center(d,1020+j*43,line,font(27,True),(255,237,185),1)
 # progress marker and beat label
 d.rounded_rectangle((35,1210,685,1220),radius=5,fill=(65,73,86))
 d.rounded_rectangle((35,1210,35+int(650*(idx+1)/len(SCENES)),1220),radius=5,fill=(245,190,83))
 center(d,1230,f"{idx+1:02d} / 07     •     {scene['beat']}",font(17,True),(225,231,240))
 # Per-beat camera push/pull and animated pan
 zoom=1.025+[.02,.035,.055,.07,.085,.11,.065][idx]+.012*math.sin(t*2.1)
 nw,nh=int(W*zoom),int(H*zoom)
 scaled=im.resize((nw,nh),Image.Resampling.LANCZOS)
 maxx=nw-W; maxy=nh-H
 panx=int(maxx*(.5+.22*math.sin(t*1.2+idx)))
 pany=max(0,int(maxy*.5+7*math.sin(t*1.5)))
 return scaled.crop((panx,pany,panx+W,pany+H))

def probe(path):
 return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)],text=True).strip())

def build():
 now=datetime.datetime.now(datetime.timezone.utc).astimezone(datetime.timezone(datetime.timedelta(hours=7)))
 work=OUT/"creator2_pilot"; work.mkdir(exist_ok=True)
 voice=work/"narration.mp3"; gTTS(text=FULL,lang="id",slow=False).save(str(voice))
 audio_len=probe(voice)
 # Keep the pilot in the requested 30–40 second range; narration is fitted gently if needed.
 target=max(30,min(39,audio_len))
 atempo=max(.85,min(1.25,audio_len/target))
 fitted=work/"voice_fit.mp3"
 subprocess.run(["ffmpeg","-y","-loglevel","error","-i",str(voice),"-filter:a",f"atempo={atempo:.4f}","-vn",str(fitted)],check=True)
 actual=probe(fitted)
 scene_len=actual/len(SCENES)
 clips=[]
 for idx,scene in enumerate(SCENES):
  path=work/f"scene_{idx}.mp4"; frames=math.ceil(scene_len*FPS)
  proc=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p",str(path)],stdin=subprocess.PIPE)
  for n in range(frames): proc.stdin.write(draw(scene,idx,n).tobytes())
  proc.stdin.close()
  if proc.wait()!=0: raise RuntimeError("Render adegan gagal")
  clips.append(path)
 listing=work/"concat.txt"; listing.write_text("".join(f"file '{p.resolve()}'\n" for p in clips),encoding="utf-8")
 silent=work/"silent.mp4"
 subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(silent)],check=True)
 final=OUT/f"CreatorKu2_PILOT_{now:%Y%m%d_%H%M}.mp4"
 subprocess.run(["ffmpeg","-y","-loglevel","error","-i",str(silent),"-i",str(fitted),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-shortest","-movflags","+faststart",str(final)],check=True)
 dur=probe(final)
 if not 30<=dur<=40: raise RuntimeError(f"Durasi di luar target: {dur:.1f} detik")
 return final,dur

def send(path,dur):
 token=os.environ["BOT_TOKEN"]; chat=os.environ.get("TELEGRAM_CHAT_ID","-1005972743962")
 with open(path,"rb") as f:
  r=requests.post(f"https://api.telegram.org/bot{token}/sendVideo",data={"chat_id":chat,"caption":f"🎬 CreatorKu 2.0 — Pilot\n{TITLE}\nDurasi: {dur:.1f} detik"},files={"video":(path.name,f,"video/mp4")},timeout=240)
 r.raise_for_status(); data=r.json()
 if not data.get("ok"): raise RuntimeError(data)
 print(f"Berhasil mengirim {path.name} ({dur:.1f}s) ke Telegram.")

if __name__=="__main__":
 path,duration=build(); print(f"RENDERED={path} DURATION={duration:.2f}")
 send(path,duration)
