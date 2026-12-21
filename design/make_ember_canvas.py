"""Render the Ember Power BI wallpaper (optional: Pillow). No text or data baked in.

One dark slate ground, one gold accent, one teal accent: the whole palette of the board.
"""
from pathlib import Path
from PIL import Image, ImageDraw
from math import sin

W,H,RAIL,HEADER=1440,810,232,110
GROUND=(16,21,28); SURFACE=(21,28,38); RAIL_TOP=(19,25,34); RAIL_BOT=(12,16,22)
GOLD=(224,166,63); TEAL=(88,163,155)


def blend(a,b,w):
    w=max(0.0,min(1.0,w))
    return tuple(round(x+(y-x)*w) for x,y in zip(a,b))


def paint(path):
    im=Image.new('RGB',(W,H),GROUND); draw=ImageDraw.Draw(im)
    # Faint dot grid in the body, fading away from the panels.
    for y in range(HEADER+20,H-8,28):
        for x in range(RAIL+20,W-8,28):
            draw.point((x,y),fill=blend(GROUND,(36,48,61),.55))
    # Header: slate surface that deepens to the right; a gold rule that cools towards teal.
    for x in range(RAIL,W):
        v=(x-RAIL)/(W-RAIL)
        draw.line((x,0,x,HEADER-1),fill=blend(SURFACE,GROUND,v*.85))
        rule=blend(GOLD,TEAL,min(1.0,max(0.0,(x-880)/420)))
        draw.point((x,HEADER-2),fill=blend(im.getpixel((x,HEADER-2)),rule,.55))
        draw.point((x,HEADER-1),fill=blend(im.getpixel((x,HEADER-1)),rule,.35))
    # Two crossing thread families at the right end of the header, far from the title text.
    for n in range(-10,26):
        for x in range(900,W,2):
            w=((x-900)/(W-900))**1.6
            y=round(9*n+13*sin((x-830)/120+n*.11)+(x-1060)*.06)
            if 0<=y<HEADER-4:
                draw.point((x,y),fill=blend(im.getpixel((x,y)),GOLD,.34*w))
            y=round(11*n-12*sin((x-850)/140+n*.14)-(x-1020)*.09)
            if 0<=y<HEADER-4:
                draw.point((x,y),fill=blend(im.getpixel((x,y)),TEAL,.32*w))
    # Sidebar rail: cool slate at the top sinking to near-black; 1px rule at the edge.
    for y in range(H):
        draw.line((0,y,RAIL-2,y),fill=blend(RAIL_TOP,RAIL_BOT,min(1.0,y/360)))
    draw.line((RAIL-1,0,RAIL-1,H-1),fill=(34,45,58))
    for y in range(0,HEADER):
        draw.point((RAIL-1,y),fill=blend((34,45,58),GOLD,.30*(1-y/HEADER)))
    # Woven corner motif at the foot of the rail, gold warp / teal weft.
    for y in range(690,H):
        t=(y-690)/(H-690)
        for x in range(-40,RAIL,10):
            xx=x+int((y-689)*.6+9*sin((y-680)/64))
            if 0<=xx<RAIL-2:
                draw.point((xx,y),fill=blend(im.getpixel((xx,y)),GOLD if (x//10)%2 else TEAL,.20*t))
    # Hairlines under the brand and above the filter stack on the rail.
    draw.line((18,88,214,88),fill=blend(im.getpixel((20,88)),GOLD,.45))
    draw.line((18,170,214,170),fill=blend(im.getpixel((20,170)),TEAL,.35))
    im.save(path,optimize=True)


if __name__=='__main__':paint(Path(__file__).with_name('ember-canvas.png'))
