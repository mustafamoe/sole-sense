"""Render one 1080p24 video with narration, chapters and optional English captions."""
from content import ROOT,GUIDE,CHAPTERS,NAME
from layout import frame
from PIL import Image
import json,subprocess
A=GUIDE/'assets';OUT=ROOT/'output/video'/f'{NAME}.mp4'
timeline=json.loads((A/'timeline.json').read_text())
timeline=[dict(c,start=t['start'],end=t['end'],duration=t['duration']) for c,t in zip(CHAPTERS,timeline)]
FPS=24;total=timeline[-1]['end'];FF='/opt/homebrew/bin/ffmpeg'
# Delays align insertion with the relevant sentence in the generated narration.
DELAYS={'motor':9.25,'driver':10,'route':3,'close':7,'joint':6}
for c in timeline:
 if c['view'] in DELAYS:
  expected=241 if c['view']=='joint' else 121
  assert len(list((A/'motion'/c['view']).glob('*.png')))==expected,c['view']
cmd=[FF,'-y','-hide_banner','-loglevel','warning','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate',str(FPS),'-i','pipe:0','-i',str(A/'narration.wav'),'-i',str(GUIDE/'source/chapters.ffmetadata'),'-i',str(ROOT/'output/video'/f'{NAME}.srt'),'-map','0:v:0','-map','1:a:0','-map','3:s:0','-map_metadata','2','-map_chapters','2','-c:v','libx264','-preset','medium','-crf','18','-threads','6','-pix_fmt','yuv420p','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-c:a','aac','-b:a','160k','-ar','48000','-c:s','mov_text','-metadata:s:s:0','language=eng','-metadata:s:s:0','title=English narration','-disposition:s:0','0','-t',str(total),'-movflags','+faststart',str(OUT)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for c in timeline:
 n=c['duration']*FPS
 if c['view'] not in DELAYS:
  data=frame(c).tobytes()
  for _ in range(n):p.stdin.write(data)
 else:
  hold=round(DELAYS[c['view']]*FPS);motion=241 if c['view']=='joint' else 121;end=n-hold-motion
  assert end>0
  start=frame(c,phase='start').tobytes()
  for _ in range(hold):p.stdin.write(start)
  for f in range(motion):
   raw=Image.open(A/'motion'/c['view']/f'{f:04}.png')
   im=frame(c,raw=raw,q=f/(motion-1));p.stdin.write(im.tobytes())
  final=frame(c,phase='end').tobytes()
  for _ in range(end):p.stdin.write(final)
 print('ENCODED_CHAPTER',c['id'],c['start'],c['end'],flush=True)
p.stdin.close();assert p.wait()==0
info=json.loads(subprocess.check_output(['/opt/homebrew/bin/ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(OUT)]))
video=next(s for s in info['streams'] if s['codec_type']=='video')
assert (video['width'],video['height'])==(1920,1080)
assert video['r_frame_rate']=='24/1'
assert int(video['nb_frames'])==total*FPS
assert abs(float(info['format']['duration'])-total)<.1
assert len(info['chapters'])==len(timeline)
assert any(s['codec_type']=='audio' and s['sample_rate']=='48000' for s in info['streams'])
assert any(s['codec_type']=='subtitle' for s in info['streams'])
subprocess.run([FF,'-v','error','-i',str(OUT),'-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
(GUIDE/'validation_video.json').write_text(json.dumps({'file':str(OUT.relative_to(ROOT)),'resolution':[1920,1080],'fps':FPS,'audio_sample_rate_hz':48000,'seconds':total,'frame_count':total*FPS,'chapters':len(timeline),'narration':'Synthetic macOS Samantha voice, 163 words/minute; no music','subtitles':'English mov_text + separate SRT, aligned by narrated sentence','decoded_without_errors':True,'bytes':OUT.stat().st_size},indent=2))
print('VIDEO_VALIDATED',OUT,flush=True)
