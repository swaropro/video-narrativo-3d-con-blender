import sys; from PIL import Image,ImageDraw
a=sys.argv[1:]; I=[]
for s,t in zip(a[::2],a[1::2]):
    for x in t.split(','):
        try: im=Image.open(f'prove/{s}/{round(float(x)*24)+1000:05d}.png').convert('RGB').resize((324,576)); ImageDraw.Draw(im).text((8,8),f'{s} {x}',fill=(255,255,0)); I.append(im)
        except Exception as e: print(e)
c=min(6,len(I)); r=-(-len(I)//c); o=Image.new('RGB',(324*c,576*r)); [o.paste(x,(i%c*324,i//c*576)) for i,x in enumerate(I)]; o.save('prove/foglio.png')
