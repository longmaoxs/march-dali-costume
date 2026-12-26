import sys
from PIL import Image
f,x,y,w,h=sys.argv[1],*map(int,sys.argv[2:6])
scale=int(sys.argv[6]) if len(sys.argv)>6 else 3
im=Image.open(f).convert('RGB')
c=im.crop((x,y,x+w,y+h))
c=c.resize((c.width*scale,c.height*scale),Image.LANCZOS)
out=sys.argv[7] if len(sys.argv)>7 else '/tmp/crop.png'
c.save(out)
print(out,c.width,c.height)
