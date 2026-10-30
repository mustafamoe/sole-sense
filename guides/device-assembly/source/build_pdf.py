from content import ROOT,GUIDE,CHAPTERS,NAME
from layout import annotated,SHEETS,BG,INK,MUTED,TEAL,LINE,ORANGE,START_PHASE
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from pathlib import Path
from PIL import Image
import json,hashlib,html,datetime
FONT=Path('/System/Library/Fonts/Supplemental')
pdfmetrics.registerFont(TTFont('Arial',str(FONT/'Arial.ttf')));pdfmetrics.registerFont(TTFont('Arial-Bold',str(FONT/'Arial Bold.ttf')))
OUT=ROOT/f'output/pdf/{NAME}.pdf';DATE=datetime.date.today().isoformat()
W,H=841.89,595.28;c=canvas.Canvas(str(OUT),pagesize=(W,H));c.setTitle('SoleSense - Assembly guide');c.setAuthor('SoleSense');c.setSubject(f'CAD-derived assembly guide for the complete device, {DATE}')
styles={}
for name,size,lead,col,bold in [('body',11.1,15,INK,False),('small',9,12,MUTED,False),('lead',13,17,INK,True),('check',11,14,INK,True)]:
 styles[name]=ParagraphStyle(name,fontName='Arial-Bold' if bold else 'Arial',fontSize=size,leading=lead,textColor=HexColor(col))
def txt(text,x,y,size=11,col=INK,bold=False):
 c.setFillColor(HexColor(col));c.setFont('Arial-Bold' if bold else 'Arial',size);c.drawString(x,H-y-size*.82,text)
def para(text,x,y,width,style='body'):
 p=Paragraph(text,styles[style]);ww,hh=p.wrap(width,1000);p.drawOn(c,x,H-y-hh);return y+hh
def imagefit(im,x,y,w,h):
 iw,ih=im.size;scale=min(w/iw,h/ih);dw,dh=iw*scale,ih*scale;c.drawImage(ImageReader(im),x+(w-dw)/2,H-y-(h+dh)/2,dw,dh,mask='auto')
def rule(y,x=30,x2=W-30,col=LINE,width=.7):c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.line(x,H-y,x2,H-y)
def page_header(title,kicker,num,stamp=''):
 c.setFillColor(HexColor(BG));c.rect(0,0,W,H,fill=1,stroke=0)
 txt('SOLESENSE',30,22,10,TEAL,True);txt(kicker,W-30-pdfmetrics.stringWidth(kicker,'Arial-Bold',9),23,9,MUTED,True)
 size=25
 while pdfmetrics.stringWidth(title,'Arial-Bold',size)>W-60:size-=1
 txt(title,30,55,size,INK,True);rule(95)
 txt(f'Complete device assembly  |  {DATE}',30,568,8,MUTED)
 if stamp:txt(stamp,540,568,8,MUTED)
 txt(f'{num:02}',783,566,11,TEAL,True)
 c.bookmarkPage(f'page{num}');c.addOutlineEntry(title,f'page{num}',0)
def finish():c.showPage()
NUTS=len(CHAPTERS)+1;PORTS=NUTS+1;WIRING=PORTS+1
timeline=json.loads((GUIDE/'assets/timeline.json').read_text()) if (GUIDE/'assets/timeline.json').exists() else None
for i,ch in enumerate(CHAPTERS):
 time=''
 if timeline:sec=timeline[i]['start'];time=f'VIDEO  {sec//60:02}:{sec%60:02}'
 page_header(ch['title'],ch['kicker'],i+1,time)
 if ch['view']=='parts':
  imagefit(SHEETS['parts'](),24,104,794,350);y=466
  for b in ch['body']:y=para(html.escape(b),32,y,775)+5
 else:
  if ch['view'] in SHEETS:pic=SHEETS[ch['view']]()
  elif ch['view']=='hero':pic=Image.open(GUIDE/'assets/hero_end.png')
  else:pic=annotated(ch['view'],'start' if ch['view'] in START_PHASE else 'end')
  imagefit(pic,18,110,497,355)
  y=114
  for j,b in enumerate(ch['body']):
   txt(f'{j+1:02}',535,y+1,9,TEAL,True);y=para(html.escape(b),558,y,252)+12
  if y>470:raise RuntimeError(f"Body overflow {ch['id']}: {y}")
  if ch['view'] in ['magnet','bridge','cover','chassis']:txt(f'Hidden nut pockets: see page {NUTS}.',35,469,9,MUTED)
  if ch['view'] in ['sensor','close','controller','power']:txt(f'Ports and sensor gap: see page {PORTS}.',35,469,9,MUTED)
  if ch['view'] in ['wiring','harness','vibration']:txt(f'Full wiring reference: see page {WIRING}.',35,469,9,MUTED)
  rule(481,col=TEAL,width=1.4)
  txt('CHECK',32,493,9,TEAL,True);para(html.escape(ch['check']),96,489,714,'check')
  txt(ch['hardware'],32,533,9,MUTED,True)
 finish()
page_header('Hidden nut pockets','REFERENCE  /  PRESSURE HEAD',NUTS)
panels=[('post_nuts','CARRIAGE 44','2 M2 post nuts + 2 M2 holder-screw nuts.'),('cover_nuts','COVER 43','4 M3 cover nuts + 1 M3 service-pin nut.'),('bridge_nuts','BRIDGE 55','2 M3 mounting nuts + 1 M3 service-pin nut.'),('cassette','CASSETTE 57','Wide rail: carriage. Narrow rail: chassis. Protect both thin beams.')]
for j,(view,title,note) in enumerate(panels):
 x=30+(j%2)*400;y=110+(j//2)*220
 txt(title,x,y,11,TEAL,True);imagefit(Image.open(GUIDE/f'assets/{view}_end.png'),x,y+20,375,157);para(note,x,y+179,375,'small')
finish()
page_header('Ports and sensor gap','REFERENCE  /  HANDLE PORTS + PRESSURE SENSING',PORTS)
imagefit(Image.open(GUIDE/'assets/ports_end.png'),22,108,393,240)
para('<b>Two USB-C ports.</b> The heel opening reaches the ESP32 for programming; the side pod reaches the TP4056 charger. Both take a standard USB-C plug. <b>Switch off before programming</b>: on many boards USB 5 V meets the 5V pin through only a diode.',35,352,365,'body')
imagefit(Image.open(GUIDE/'assets/sensor_close_end.png'),430,108,380,240)
para('<b>Gap.</b> The 49E\'s branded flat face sits 5.0 mm from the magnet stack at rest, adjustable 4-6 mm with the mount slots. The stack is two discs of about Ø3 x 2 mm with matching polarity.',445,352,365,'body')
para('Estimated field: about 17 mT at rest to 50 mT at the 2 mm stop, inside the 49E\'s linear range. At 3.3 V that is roughly 0.3 V of signal over full travel. Measure your magnets; different ones change these numbers.',445,440,365,'small')
finish()
page_header('Wiring reference','REFERENCE  /  POWER + ESP32 PIN MAP + HEAD HARNESS',WIRING)
imagefit(SHEETS['wiring'](),18,104,500,357)
y=112
for title,body in [('Power','Cell to TP4056 B+/B-. OUT+ through the slide switch to boost VIN, OUT- to boost GND. Boost VOUT (5 V jumper) to the ESP32 5V pin. Measure 5 V before connecting the ESP32.'),('Pressure head','49E VCC, GND, OUT to harness 1, 2, 3, with 100 nF across VCC and GND at the sensor. Optional 4.7 kohm + 2.2 uF filter on OUT.'),('Vibration head','Harness 4 through 100 ohm to the MOSFET gate, 100 kohm gate to GND, source to GND, drain to motor -, motor + to 3V3, 1N5819 across the motor. 10 kohm from harness 3 to GND identifies the head.'),('Never','Run the motor from the raw battery (4.2 V full) or feed 5 V into any ESP32 GPIO.')]:
 txt(title,535,y,11,TEAL,True);y=para(body,535,y+17,272,'small')+12
finish()
page_header('Before the first power-up','CHECKLIST  /  TROUBLESHOOTING',WIRING+1)
checks=['Boost output measured at about 5 V before connecting the ESP32.','No wire is pinched at the handle seam or the joint.','Bridge 55 is out of the head; the entire service pin is removed.','Cartridge 49 is seated and its small lock is tightened.','Cassette is flat, with no cracks or permanent bowing.','Carriage moves gently and returns freely.','Slide switch off before plugging USB into the ESP32.']
y=118
for line in checks:
 c.setStrokeColor(HexColor(TEAL));c.setLineWidth(.8);c.rect(34,H-y-11,10,10,fill=0,stroke=1);y=para(line,56,y,345,'body')+13
y=118
for title,body in [('Nothing lights up','Check the switch, the charger OUT+/OUT- and the boost jumper. Measure the battery: below about 3 V the charger\'s protection cuts output until it charges.'),('Display stays blank','Check SDA/SCL on GPIO21/22 and 3V3/GND. Most 0.96 in modules answer at I2C address 0x3C.'),('Hall reading flat or at a rail','Check the 49E orientation and pinout, the 5 mm gap and the magnet. A reading pinned near 0 V means the vibration head\'s ID resistor, not a sensor.'),('It sticks or fails to return','Check support residue, pin removal, wire contact, rail flatness and alignment. Loosen and reseat only while unloaded.')]:
 txt(title,443,y,11,TEAL,True);y=para(body,443,y+19,362,'body')+14
finish()
page_header('Calibration handoff and sources','REFERENCE  /  SCOPE OF THIS GUIDE',WIRING+2)
y=117
for title,body in [('1. Establish a baseline','Use bench cartridge 49 and a checked reference balance. Zero in the test orientation. Confirm a smooth, unsaturated reading, averaged over many ESP32 samples.'),('2. Measure before assigning a force','Record loading and unloading at 0, 1, 2, 5, 10, 20, 50 and 75 gf only while below the stops and within sensor range. Skip unreachable points. Repeat at least five cycles.'),('3. Check drift and return','Follow the calibration guide for hold, recovery and repeated-cycle tests. Recalibrate after changing the cassette, magnets, screws or sensor gap.')]:
 txt(title,33,y,12,TEAL,True);y=para(body,33,y+23,373,'body')+18
para('Experimental bench prototype. Assembly does not establish force accuracy, spring fatigue life or patient-contact suitability.',33,470,373,'small')
y=118
for name,note in [('hardware/docs/BUILD_GUIDE.md','Assembly order, screw directions and service sequence.'),('hardware/docs/SHOPPING_LIST.md','Parts on hand, parts to buy, every fastener.'),('hardware/docs/WIRING_AND_CALIBRATION.md','Power, pin map, head harness and calibration.'),('hardware/source/purchased_parts.json','Module sizes and where each number came from.'),('hardware/source/assembly_manifest.json','Part geometry and assembly coordinates.')]:
 txt(name,445,y,10,TEAL,True);y=para(note,445,y+16,357,'small')+12
para('Colours and exploded offsets aid identification. Screws, inserts and wires are simplified. Animation is not a tool-access, collision or force simulation.',445,440,357,'small')
finish();c.save()
print('PDF_CREATED',OUT,len(CHAPTERS)+5,'pages')
sourcefiles=['hardware/docs/BUILD_GUIDE.md','hardware/docs/SHOPPING_LIST.md','hardware/docs/WIRING_AND_CALIBRATION.md','hardware/source/purchased_parts.json','hardware/source/assembly_manifest.json','hardware/source/build_model.py']
(GUIDE/'source/source_manifest.json').write_text(json.dumps({'guide_date':DATE,'sources':[{'path':p,'sha256':hashlib.sha256((ROOT/p).read_bytes()).hexdigest()} for p in sourcefiles],'geometry':'hardware/reference/*.stl, assembly orientation','limitations':'CAD-derived assembly illustration; physical fit, force calibration and fatigue are not established by this guide.'},indent=2))
(GUIDE/'validation_pdf.json').write_text(json.dumps({'file':str(OUT.relative_to(ROOT)),'pages':len(CHAPTERS)+5,'bytes':OUT.stat().st_size},indent=2))
