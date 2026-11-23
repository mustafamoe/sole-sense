"""Shared editorial layout for the video frames and PDF illustration plates."""
from content import ROOT,GUIDE,CHAPTERS,PARTS,PART_TAGS,HARDWARE,ELECTRONICS
from PIL import Image,ImageDraw,ImageFont
import json,math
A=GUIDE/'assets';P=GUIDE/'previews';FONTS='/System/Library/Fonts/Supplemental/'
BG='#f5f3ed';INK='#172d32';MUTED='#5b6b6e';LINE='#ccd3ce';TEAL='#007e70';ORANGE='#b9562c';WHITE='#ffffff'
STATIC=['parts','hardware','electronics','wiring','hero']
def font(size,bold=False):return ImageFont.truetype(FONTS+('Arial Bold.ttf' if bold else 'Arial.ttf'),round(size))
def wrap(text,width,f):
 words=text.split();lines=[];line=''
 for word in words:
  candidate=(line+' '+word).strip()
  if f.getlength(candidate)>width and line:lines.append(line);line=word
  else:line=candidate
 if line:lines.append(line)
 return lines
def textblock(d,text,x,y,width,size=30,color=INK,bold=False,leading=1.32):
 f=font(size,bold);lines=wrap(text,width,f)
 for line in lines:d.text((x,y),line,font=f,fill=color);y+=size*leading
 return y

def paste_fit(dst,src,box):
 src=src.copy();src.thumbnail((int(box[2]),int(box[3])),Image.Resampling.LANCZOS);xy=(round(box[0]+(box[2]-src.width)/2),round(box[1]+(box[3]-src.height)/2));dst.paste(src,xy,src if src.mode=='RGBA' else None);return xy,src.size

def arrow(d,a,b,width=5,color=TEAL):
 d.line([tuple(a),tuple(b)],fill=color,width=width);ang=math.atan2(b[1]-a[1],b[0]-a[0]);n=19
 d.polygon([tuple(b),(b[0]-n*math.cos(ang-.5),b[1]-n*math.sin(ang-.5)),(b[0]-n*math.cos(ang+.5),b[1]-n*math.sin(ang+.5))],fill=color)

NOTES={'display':['Upper handle seen from below.','Wires omitted.'],'power':['Wires omitted.'],'storage':['Wires omitted.'],'controller':['Wires omitted.'],'plug':['Plug wires shown as short stubs.','Carrier goes in when closing.'],'close':['Wires omitted.'],
 'sensor':['Shown outside the shell.','Solder joints omitted.'],'shell':['Seen from below.'],'vibration':['Driver wiring omitted.'],'vibclose':['Seen from below.'],'attach':['The vibration head fits the same way.']}
# Label corners per view, in annotation order, chosen so leader lines do not cross the parts.
TL,TR,BL,BR=(40,38),(800,38),(40,925),(850,925)
POSITIONS={'display':[BL,TL,BR],'inserts':[TL,TR,BR],'close':[BR,TL,BL],'magnet':[BL,TL,TR],'carriage':[TR,(800,925),BL],'sensor':[TL,TR,BR],'layin':[TL,TR,BR],
 'shell':[TL,BL,BR],'cartridge':[TL,TR,BR],'vibration':[TL,TR,BR],'vibclose':[TL,BL,BR],'attach':[TR,BL,TL],'check':[TR,BR,BL]}
def annotated(view,phase='detail',labels=True):
 im=Image.new('RGB',(1400,1000),BG);raw=Image.open(A/f'{view}_{phase}.png');im.paste(raw,(0,0),raw)
 d=ImageDraw.Draw(im);data=json.loads((A/f'{view}_{phase}.json').read_text());entries=[(k,v) for k,v in data.items() if not k.startswith('__')]
 positions=POSITIONS.get(view,[(40,38),(800,38),(40,925)])
 if labels:
  for (name,target),(x,y) in zip(entries,positions):
   f=font(26,True);tw=f.getlength(name);w=tw+26;h=47;x=min(x,1360-w)
   sx=max(x+8,min(target[0],x+w-8));sy=y+h if target[1]>y+h else y
   d.line([(sx,sy),tuple(target)],fill=TEAL,width=2);d.ellipse((target[0]-5,target[1]-5,target[0]+5,target[1]+5),fill=TEAL)
   d.rectangle((x,y,x+w,y+h),fill=BG);d.text((x+11,y+8),name,font=f,fill=INK)
  for aa,bb in data.get('__arrows__',[]):arrow(d,aa,bb)
  used=positions[:len(entries)];free=next(c for c in [(800,925),(800,38),(40,925),(40,38)] if all(abs(c[0]-u[0])>300 or abs(c[1]-u[1])>100 for u in used))
  for i,note in enumerate(NOTES.get(view,[])):d.text((free[0],free[1]+i*33),note,font=font(24),fill=MUTED)
 return im

def parts_sheet():
 cols=10;im=Image.new('RGB',(2200,930),BG);d=ImageDraw.Draw(im)
 for i,(pid,name) in enumerate(PARTS):
  col=i%cols;row=i//cols;x=col*220+6;y=row*300+6
  d.line((x,y+282,x+206,y+282),fill=LINE,width=2)
  d.text((x+6,y+2),pid,font=font(32,True),fill=TEAL)
  paste_fit(im,Image.open(A/f'part_{pid}.png'),(x+4,y+40,202,190))
  d.text((x+6,y+236),name,font=font(22,True),fill=INK)
  if pid in PART_TAGS:d.text((x+6,y+262),PART_TAGS[pid],font=font(15,True),fill=ORANGE)
 d.text((10,906),'Each part is scaled separately for identification. Colours are illustrative.',font=font(17),fill=MUTED)
 return im

def table_sheet(rows,headers,widths,size=(1160,760),note=''):
 im=Image.new('RGB',size,BG);d=ImageDraw.Draw(im);xs=[22]
 for w in widths[:-1]:xs.append(xs[-1]+w)
 for x,h in zip(xs,headers):d.text((x,12),h,font=font(23,True),fill=TEAL)
 step=(size[1]-110)/len(rows)
 for i,row in enumerate(rows):
  y=62+i*step;d.line((20,y-10,size[0]-20,y-10),fill=LINE,width=1)
  for j,(x,cell) in enumerate(zip(xs,row)):
   buy='BUY' in cell;cell=cell.replace('  BUY','')
   if j==len(row)-1:textblock(d,cell,x,y,widths[j]-10,23)
   else:d.text((x,y),cell,font=font(26,True),fill=ORANGE if buy else INK)
   if buy:d.text((x,y+31),'BUY',font=font(16,True),fill=ORANGE)
 if note:d.text((24,size[1]-36),note,font=font(21),fill=MUTED)
 return im
def hardware_sheet():return table_sheet(HARDWARE,['FASTENER','QTY','WHERE'],[300,90,770],note='Kit: button-head, 10.9 alloy steel. Calibrate with the final screws fitted.')
def electronics_sheet():return table_sheet([(n,u) for n,u in ELECTRONICS],['MODULE','WHERE IT GOES'],[480,680],note='Sizes and sources: hardware/source/purchased_parts.json')

def wiring_sheet():
 im=Image.new('RGB',(1400,1000),BG);d=ImageDraw.Draw(im)
 d.text((30,22),'POWER',font=font(26,True),fill=TEAL)
 boxes=[('18650 cell',30,80),('TP4056 charger',30,250),('Slide switch',30,420),('TPS61088  5 V',30,590),('ESP32  5V pin',30,760)]
 for i,(label,x,y) in enumerate(boxes):
  d.rounded_rectangle((x,y,x+300,y+110),12,outline=INK,width=3,fill=WHITE);d.text((x+20,y+38),label,font=font(30,True),fill=INK)
  if i:arrow(d,(x+150,y-58),(x+150,y-4),4,INK)
 for (y,text) in [(196,'B+ / B-'),(366,'OUT+'),(536,'VIN'),(706,'VOUT 5 V')]:d.text((195,y),text,font=font(22),fill=MUTED)
 textblock(d,'Grounds common. 3V3 feeds display, microSD, head plug.',30,885,360,21,MUTED)
 textblock(d,'Switch OFF before USB to the ESP32.',30,940,360,21,ORANGE,True)
 d.text((420,22),'ESP32 PIN MAP',font=font(26,True),fill=TEAL)
 pins=[('Display SDA / SCL','GPIO21 / GPIO22'),('microSD CS / SCK','GPIO5 / GPIO18'),('microSD MISO / MOSI','GPIO19 / GPIO23'),('Button to GND','GPIO27, pull-up'),('Battery monitor (opt.)','GPIO35'),('Plug pin 1  3V3','Hall VCC / motor +'),('Plug pin 2  GND','Common ground'),('Plug pin 3  HALL_OUT','GPIO34 (ADC1)'),('Plug pin 4  MOTOR_GATE','GPIO25, 100 ohm in head')]
 for i,(a,b) in enumerate(pins):
  y=80+i*90;d.line((420,y-14,1370,y-14),fill=LINE,width=1)
  d.text((420,y),a,font=font(29,True),fill=INK);d.text((880,y),b,font=font(29),fill=INK)
 textblock(d,'Pin 1 is at the bottom in the handle and both heads. 100 nF across pins 1-2 behind the handle\'s female plug. Vibration head: 10 kohm from pin 3 to pin 2 identifies it.',420,885,950,21,MUTED)
 return im

SHEETS={'parts':parts_sheet,'hardware':hardware_sheet,'electronics':electronics_sheet,'wiring':wiring_sheet}
def frame(c,raw=None,phase='end',show_labels=True):
 im=Image.new('RGB',(1920,1080),BG);d=ImageDraw.Draw(im)
 d.text((62,34),'SOLESENSE',font=font(25,True),fill=TEAL)
 d.text((1858-font(20,True).getlength(c['kicker']),36),c['kicker'],font=font(20,True),fill=MUTED)
 title_size=58
 while font(title_size,True).getlength(c['title'])>1796:title_size-=1
 d.text((60,94),c['title'],font=font(title_size,True),fill=INK)
 d.line((62,177,1858,177),fill=LINE,width=2)
 if c['view']=='parts':paste_fit(im,parts_sheet(),(60,200,1800,760))
 else:
  if c['view'] in SHEETS:picture=SHEETS[c['view']]()
  elif c['view']=='hero':picture=Image.new('RGB',(1400,1000),BG);raw_hero=Image.open(A/'hero_end.png');picture.paste(raw_hero,(0,0),raw_hero)
  elif raw is None:picture=annotated(c['view'],phase,show_labels)
  else:picture=Image.new('RGB',(1400,1000),BG);picture.paste(raw,(0,0),raw)
  paste_fit(im,picture,(36,206,1168,760))
  d.line((1230,223,1230,926),fill=LINE,width=2)
  y=231
  for i,pt in enumerate(c['points']):
   d.text((1270,y+3),f'{i+1:02}',font=font(23,True),fill=TEAL)
   y=textblock(d,pt,1330,y,510,34,bold=True,leading=1.25)+45
  y=max(y+8,690);d.line((1270,y,1840,y),fill=TEAL,width=4)
  d.text((1270,y+22),'CHECK BEFORE CONTINUING',font=font(21,True),fill=TEAL)
  textblock(d,c['check'],1270,y+60,566,28,leading=1.3)
 d.rectangle((0,981,1920,1080),fill=INK)
 d.text((62,999),c['hardware'],font=font(24,True),fill='#ffffff')
 d.text((62,1045),'CAD-based assembly illustration  /  Pause to work  /  PDF: one step per page',font=font(18),fill='#c0d0cc')
 d.text((1710,1041),f"PDF  {CHAPTERS.index(c)+1:02}" if c in CHAPTERS else '',font=font(20,True),fill='#c0d0cc')
 return im
START_PHASE=['power','storage','close','plug','magnet','carriage','sensor','layin','shell','cartridge','vibration','vibclose','attach','check']
if __name__=='__main__':
 P.mkdir(exist_ok=True)
 for c in CHAPTERS:frame(c,phase='start' if c['view'] in START_PHASE else 'end').save(P/f"layout_{c['id']}.jpg",quality=90)
 for name,make in SHEETS.items():make().save(A/f'{name}_sheet.png')
 print('LAYOUTS',len(CHAPTERS))
