import json,subprocess,sys
cfg=json.load(open(sys.argv[1])); out=sys.argv[2]; R=sys.argv[3]
vo=[("01",0.25),("02",4.75),("03",8.8),("04",14.35),("05",16.7),("06",19.95),("07",25.75)]
sfx=[("impact",0.05,1.0),("glitch",0.0,0.5),("pop",0.55,0.6),("whoosh",2.05,0.7),("ding",2.35,0.5),
("whoosh",4.55,0.8),("pop",5.25,0.6),("pop",5.45,0.5),
("whoosh",8.65,0.7),("pop",9.7,0.8),("pop",10.8,0.5),("ding",11.3,0.6),
("riser",12.9,0.6),("impact",14.3,1.0),("whoosh",14.35,0.6),("impact",15.15,0.8),("glitch",15.15,0.4),
("rip",16.6,1.0),("whoosh",17.3,0.5),("pop",17.9,0.7),
("coin",19.85,0.7),("pop",20.05,0.5)]+[("tick",21.0+i*0.025*3,0.25) for i in range(8)]+[("glitch",21.9+j*0.22,0.35) for j in range(8)]+[("impact",23.8,0.8),
("whoosh",25.55,0.8),("pop",26.6,0.7),("ding",27.4,0.6),("pop",27.2,0.5)]
args=['ffmpeg','-y','-v','error']; filt=[]; labels=[]
args+=['-i',f'{R}/sfx/beat.wav']; filt.append(f"[0]atrim=0:{cfg['duration']},volume=0.20,afade=t=in:d=0.3,afade=t=out:st={cfg['duration']-1.2}:d=1.2[bg]")
# sidechain: duck beat under VO
k=1
volines=[]
for n,t in vo:
    args+=['-i',f'{R}/vo/{n}.mp3']; filt.append(f"[{k}]aresample=48000,aformat=channel_layouts=stereo,adelay={int(t*1000)}|{int(t*1000)}[v{k}]"); volines.append(f"[v{k}]"); k+=1
filt.append(''.join(volines)+f"amix=inputs={len(volines)}:normalize=0,volume=1.6,asplit=2[vo][vosc]")
filt.append("[bg][vosc]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=300[bgd]")
sl=[]
for n,t,g in sfx:
    args+=['-i',f'{R}/sfx/{n}.wav']; filt.append(f"[{k}]volume={g*0.55},adelay={int(t*1000)}|{int(t*1000)}[s{k}]"); sl.append(f"[s{k}]"); k+=1
filt.append(''.join(sl)+f"amix=inputs={len(sl)}:normalize=0[fx]")
filt.append("[vo][bgd][fx]amix=inputs=3:normalize=0,alimiter=limit=0.9,loudnorm=I=-14:TP=-1.0:LRA=11,apad[a]")
args+=['-filter_complex',';'.join(filt),'-map','[a]','-t',str(cfg['duration']),'-ar','48000','-c:a','pcm_s16le',out]
subprocess.run(args,check=True)
