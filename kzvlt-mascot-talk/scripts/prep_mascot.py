import sys
from PIL import Image, ImageDraw, ImageFilter
from collections import deque
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA'); W,H = im.size
px = im.load()
# 1. smile mask: dark connected component from seed
dark = lambda p: p[3]>150 and sum(p[:3])<260
seen=set([(610,558)]); q=deque(seen)
while q:
    x,y=q.popleft()
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
        n=(x+dx,y+dy)
        if n not in seen and 430<=n[0]<=790 and 480<=n[1]<=590 and dark(px[n]):
            seen.add(n); q.append(n)
print('smile px', len(seen), min(p[0] for p in seen), max(p[0] for p in seen))
m = Image.new('L', im.size, 0); md=m.load()
for p in seen: md[p]=255
m = m.filter(ImageFilter.MaxFilter(7))
face = im.copy(); fd = ImageDraw.Draw(face)
fd.rectangle((0,0,W,H), fill=(147,62,174,255))
noface = Image.composite(face, im, m)
# 2. split wordmark vs mascot
shadow = Image.new('L', im.size, 0)
ImageDraw.Draw(shadow).rectangle((0,0,W,999), fill=255)
ImageDraw.Draw(shadow).rectangle((415,999,965,1026), fill=255)
mascot = Image.new('RGBA', im.size, (0,0,0,0)); mascot.paste(noface, (0,0), shadow)
word = Image.new('RGBA', im.size, (0,0,0,0)); word.paste(im, (0,0), Image.eval(shadow, lambda v:255-v))
mascot.crop((0,0,W,1030)).save(out+'/mascot-body.png')
print('mascot bbox', mascot.getbbox())
wb = word.getbbox(); print('word bbox', wb)
word.crop(wb).save(out+'/kz-wordmark.png')
