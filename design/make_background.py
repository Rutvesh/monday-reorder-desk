"""Re-render the original Power BI wallpaper (optional: Pillow). No text or data baked in."""
from pathlib import Path
from PIL import Image, ImageDraw
from math import sin, pi

W,H,RAIL,HEADER=1440,810,236,110

def blend(a,b,w):
    return tuple(round(x+(y-x)*w) for x,y in zip(a,b))

def paint(path):
    im=Image.new('RGB',(W,H),'#F1F5F9');draw=ImageDraw.Draw(im)
    for y in range(H):draw.line((0,y,RAIL-1,y),fill=blend((25,36,68),(17,56,71),y/H))
    for x in range(RAIL,W):
        v=(x-RAIL)/(W-RAIL); c=blend((25,43,79),(49,69,132),v/.64) if v<.64 else blend((49,69,132),(13,99,105),(v-.64)/.36)
        draw.line((x,0,x,HEADER-1),fill=c)
    # Two crossing thread families; fade into the right edge, away from editable titles.
    for n in range(-12,29):
        for x in range(850,W,2):
            y=round(9*n+17*sin((x-820)/115+n*.12)+(x-1070)*.060)
            if 0<=y<HEADER:
                draw.line((x,y,min(x+1,W-1),y),fill=blend(im.getpixel((x,y)),(129,226,239),.29*((x-850)/(W-850))))
            y=round(10*n-16*sin((x-840)/135+n*.15)-(x-1030)*.095)
            if 0<=y<HEADER:
                draw.point((x,y),fill=blend(im.getpixel((x,y)),(234,197,254),.36*((x-850)/(W-850))))
    for x in range(-165,320,13):
        for y in range(686,H):
            xx=x+int((y-685)*.68+12*sin((y-670)/72));
            if 0<=xx<RAIL: draw.point((xx,y),fill=blend(im.getpixel((xx,y)),(97,187,182),.15*(y-685)/125))
    draw.line((RAIL,0,RAIL,H),fill='#BCCBD6');draw.line((RAIL,HEADER,W,HEADER),fill='#C4D1DD')
    draw.line((19,98,216,98),fill='#415773');draw.line((19,262,216,262),fill='#415773')
    im.save(path,optimize=True)

if __name__=='__main__':paint(Path(__file__).with_name('loom-canvas.png'))
