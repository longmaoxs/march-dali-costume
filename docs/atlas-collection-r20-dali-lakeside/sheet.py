import csv,sys,os
from PIL import Image, ImageDraw
slug=sys.argv[1]; cols=int(sys.argv[2]) if len(sys.argv)>2 else 4
rows=list(csv.DictReader(open(f'build/candidates/{slug}.csv',encoding='utf-8')))
cell=(320,320); rowsn=(len(rows)+cols-1)//cols or 1
sheet=Image.new('RGB',(cell[0]*cols, cell[1]*rowsn),'white'); d=ImageDraw.Draw(sheet)
for i,r in enumerate(rows):
    im=Image.open(r['path']).convert('RGB'); im.thumbnail((cell[0]-6,cell[1]-24))
    x=(i%cols)*cell[0]; y=(i//cols)*cell[1]
    sheet.paste(im,(x+3,y+20)); d.text((x+4,y+4), f"{r['cand_id'][-2:]} {r['pixel_size']}", fill='black')
out=f'build/candidates/_sheet_{slug}.jpg'; sheet.save(out,quality=88); print(out, sheet.size)
