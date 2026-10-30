"""1080p assembly plates: CAD views, functional wiring and restrained labels."""
from content import ROOT, GUIDE, CHAPTERS
from PIL import Image, ImageDraw, ImageFont
import json, math
A=GUIDE/'assets'; P=GUIDE/'previews'
BG='#f5f3ed'; INK='#172d32'; MUTED='#5b6b6e'; LINE='#ccd3ce'; TEAL='#007e70'; ORANGE='#b9562c'
RED='#bc493c'; BLUE='#326da8'; FONTS='/System/Library/Fonts/Supplemental/'
def font(size,bold=False):
 return ImageFont.truetype(FONTS+('Arial Bold.ttf' if bold else 'Arial.ttf'),round(size))
def wrap(text,width,f):
 lines=[]; line=''
 for word in text.split():
  candidate=(line+' '+word).strip()
  if f.getlength(candidate)>width and line: lines.append(line);line=word
  else: line=candidate
 if line: lines.append(line)
 return lines
def textblock(d,text,x,y,width,size=30,color=INK,bold=False,leading=1.28):
 for line in wrap(text,width,font(size,bold)):
  d.text((x,y),line,font=font(size,bold),fill=color);y+=size*leading
 return y
def paste_fit(dst,src,box):
 src=src.copy();src.thumbnail((int(box[2]),int(box[3])),Image.Resampling.LANCZOS)
 xy=(round(box[0]+(box[2]-src.width)/2),round(box[1]+(box[3]-src.height)/2))
 dst.paste(src,xy,src if src.mode=='RGBA' else None);return xy,src.size
def arrow(d,a,b,width=4,color=TEAL):
 d.line([tuple(a),tuple(b)],fill=color,width=width);ang=math.atan2(b[1]-a[1],b[0]-a[0]);n=17
 d.polygon([tuple(b),(b[0]-n*math.cos(ang-.5),b[1]-n*math.sin(ang-.5)),(b[0]-n*math.cos(ang+.5),b[1]-n*math.sin(ang+.5))],fill=color)
def picture_note(d,view):
 if view=='driver':note='Display cutaway / green block shows the available envelope.'
 elif view=='route':note='Display cutaway / wire route and restraints are schematic.'
 elif view=='close':note='Fasteners shown as size envelopes; verify grip on your print.'
 elif view=='parts':note='Printed body + cap / purchased motor + custom driver.'
 else:note=None
 if note:d.text((38,968),note,font=font(22),fill=MUTED)
def annotated(view,phase='end',labels=True):
 im=Image.new('RGB',(1400,1000),BG);raw=Image.open(A/f'{view}_{phase}.png');im.paste(raw,(0,0),raw);d=ImageDraw.Draw(im)
 if labels:
  data=json.loads((A/f'{view}_{phase}.json').read_text())
  positions=[(38,30),(835,30),(38,900),(835,900)]
  if view=='parts':positions=[(38,30),(950,30),(880,900),(38,900)]
  if view=='motor':positions=[(38,30),(810,30),(38,900)]
  if view=='route':positions=[(38,900),(850,900),(38,30)]
  if view=='joint':positions=[(38,30),(38,900),(900,30)]
  for (name,target),(x,y) in zip(data.items(),positions):
   f=font(27,True);w=f.getlength(name)+26;h=48;x=min(x,1360-w)
   sx=max(x+10,min(target[0],x+w-10));sy=y+h if target[1]>y+h else y
   d.line([(sx,sy),tuple(target)],fill=TEAL,width=2);d.ellipse((target[0]-5,target[1]-5,target[0]+5,target[1]+5),fill=TEAL)
   d.rectangle((x,y,x+w,y+h),fill=BG);d.text((x+11,y+8),name,font=f,fill=INK)
 picture_note(d,view)
 return im
def circuit():
 im=Image.new('RGB',(1400,1000),BG);d=ImageDraw.Draw(im)
 d.text((38,30),'FUNCTIONAL WIRING',font=font(30,True),fill=TEAL)
 d.text((38,75),'Use your driver documentation for the actual pins.',font=font(26),fill=MUTED)
 # Three labelled blocks; lines are electrical connections, not a board layout.
 for box in [(60,170,370,445),(65,600,535,795),(765,600,1310,795)]:
  d.rounded_rectangle(box,radius=12,fill='#ffffff',outline=LINE,width=3)
 textblock(d,'Regulated\n',85,195,250,29,bold=True)
 d.text((85,239),'3.0 V supply',font=font(32,True),fill=INK)
 d.text((85,290),'Current limited',font=font(25),fill=MUTED)
 d.text((85,370),'Motor rail',font=font(24),fill=TEAL)
 d.line([(370,210),(1040,210),(1040,295)],fill=RED,width=6)
 d.text((430,165),'RED  /  +',font=font(27,True),fill=RED)
 d.ellipse((955,295,1125,465),fill='#e8d5ad',outline=INK,width=3)
 d.text((984,340),'1201',font=font(34,True),fill=INK)
 d.text((988,391),'motor',font=font(22),fill=INK)
 d.text((1070,245),'+',font=font(29,True),fill=RED)
 d.text((1070,466),'−',font=font(29,True),fill=BLUE)
 d.line([(1040,465),(1040,515),(1190,515),(1190,600)],fill=BLUE,width=6)
 d.text((1090,475),'BLUE / OUT',font=font(23,True),fill=BLUE)
 d.line([(740,210),(740,540),(855,540),(855,600)],fill=RED,width=5)
 d.ellipse((733,203,747,217),fill=RED)
 d.text((770,500),'Motor power',font=font(22),fill=RED)
 d.text((90,626),'Controller / test control',font=font(29,True),fill=INK)
 d.text((90,676),'Logic signal into the driver',font=font(25),fill=MUTED)
 d.text((90,725),'Check logic compatibility',font=font(23),fill=TEAL)
 arrow(d,(535,685),(765,685),5)
 d.text((565,640),'CONTROL',font=font(22,True),fill=TEAL)
 d.text((790,627),'Suitable DC motor driver',font=font(30,True),fill=INK)
 d.text((790,680),'Verify flyback protection',font=font(27),fill=MUTED)
 d.text((790,726),'No motor current through GPIO',font=font(23),fill=TEAL)
 d.line([(60,400),(25,400),(25,870),(1035,870),(1035,795)],fill=INK,width=5)
 d.line([(465,795),(465,870)],fill=INK,width=5)
 d.ellipse((458,863,472,877),fill=INK)
 d.text((550,888),'COMMON GROUND / SUPPLY −',font=font(26,True),fill=INK)
 d.text((38,967),'Block diagram only / select and wire the driver before installation.',font=font(22),fill=MUTED)
 return im
def motion_note(view,q):
 if view=='joint':
  if q<.14:return '1  RETRACT THE SLIDER'
  if q<.30:return '2  UNLOCK THE COLLAR'
  if q<.53:return '3  WITHDRAW STRAIGHT'
  if q<.74:return '4  REINSERT WITH KEY ALIGNED'
  if q<.90:return '5  LOCK THE COLLAR'
  return '6  PUSH THE SLIDER FORWARD'
 if view=='close':return 'SEAT THE CAP' if q<.45 else 'INSERT THE THREE FIT-TESTED SCREWS'
 return None
def frame(c,raw=None,phase='end',show_labels=True,q=None):
 im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
 d.text((62,34),'SOLESENSE  /  R08',font=font(25,True),fill=TEAL)
 kfont=font(20,True);d.text((1858-kfont.getlength(c['kicker']),36),c['kicker'],font=kfont,fill=MUTED)
 title_size=58
 while font(title_size,True).getlength(c['title'])>1796:title_size-=1
 d.text((60,94),c['title'],font=font(title_size,True),fill=INK);d.line((62,177,1858,177),fill=LINE,width=2)
 if c['view']=='circuit':picture=circuit()
 elif raw is None:picture=annotated(c['view'],phase,show_labels)
 else:
  picture=Image.new('RGB',(1400,1000),BG);picture.paste(raw,(0,0),raw);picture_note(ImageDraw.Draw(picture),c['view'])
 if q is not None and motion_note(c['view'],q):
  pd=ImageDraw.Draw(picture);pd.text((38,30),motion_note(c['view'],q),font=font(27,True),fill=TEAL)
 paste_fit(im,picture,(36,206,1168,760))
 d.line((1230,223,1230,926),fill=LINE,width=2);y=231
 for i,pt in enumerate(c['points']):
  d.text((1270,y+3),f'{i+1:02}',font=font(23,True),fill=TEAL)
  y=textblock(d,pt,1330,y,510,34,bold=True,leading=1.25)+45
 y=max(y+8,690);d.line((1270,y,1840,y),fill=TEAL,width=4)
 d.text((1270,y+22),'CHECK BEFORE CONTINUING',font=font(21,True),fill=TEAL)
 end=textblock(d,c['check'],1270,y+60,566,28)
 assert end<960,(c['id'],end)
 d.rectangle((0,981,1920,1080),fill=INK)
 hf=font(24,True)
 assert hf.getlength(c['hardware'])<1796,c['id']
 d.text((62,999),c['hardware'],font=hf,fill='#ffffff')
 d.text((62,1045),'CAD-based assembly illustration  /  Pause to work  /  Power off for assembly',font=font(18),fill='#c0d0cc')
 index=next(i for i,x in enumerate(CHAPTERS,1) if x['id']==c['id'])
 d.text((1754,1041),f'{index:02} / 09',font=font(20,True),fill='#c0d0cc')
 return im
if __name__=='__main__':
 P.mkdir(exist_ok=True)
 for c in CHAPTERS:
  frame(c).save(P/f"layout_{c['id']}.jpg",quality=95)
  if c['view'] not in ['hero','parts','circuit']:frame(c,phase='start').save(P/f"layout_{c['id']}_start.jpg",quality=95)
