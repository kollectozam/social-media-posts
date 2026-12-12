# Per-frame (30fps) loudness of the voiceover, used to open the mascot's mouth.
import subprocess, json, sys, numpy as np
src, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(['ffmpeg','-v','error','-i',src,'-ac','1','-ar','24000','-f','s16le','-'], capture_output=True).stdout
a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
spf = 24000 // 30
rms = np.array([np.sqrt(np.mean(a[i*spf:(i+1)*spf]**2)) for i in range(len(a)//spf)])
json.dump([round(float(x),3) for x in np.clip(rms/np.percentile(rms,95),0,1)], open(out,'w'))
