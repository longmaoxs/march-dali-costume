import os,subprocess,sys,glob
d=sys.argv[1]
for f in sorted(glob.glob(os.path.join(d,'*'))):
    if os.path.splitext(f)[1].lower() not in ('.jpg','.jpeg','.png','.webp'): continue
    o=subprocess.run(['./work/ocr',f],capture_output=True,text=True).stdout.strip().split('\n')
    if len(o)<=1:
        print(f'{os.path.basename(f)}\tIMAGE\t{len(o)>0 and o[0] or ""}\tno-text'); continue
    for line in o:
        if line.startswith('IMAGE'): print(f'{os.path.basename(f)}\t{line}')
        elif line.startswith('BOX'):
            p=line.split('\t')
            print(f'{os.path.basename(f)}\tfrac x={p[1]} y={p[2]} w={p[3]} h={p[4]} conf={p[5]} 「{p[6]}」')
