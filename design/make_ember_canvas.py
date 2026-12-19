"""Render the Ember Power BI wallpaper (optional: Pillow). No text or data baked in."""
from pathlib import Path
from PIL import Image, ImageDraw
from math import sin

W,H,RAIL,HEADER=1440,810,236,110

def blend(a,b,w):
    w=max(0.0,min(1.0,w))
    return tuple(round(x+(y-x)*w) for x,y in zip(a,b))

def paint(path):
    body=(19,28,40); im=Image.new('RGB',(W,H),body); draw=ImageDraw.Draw(im)
    # Faint dotted grid in the dark body, fading away from the panels.
    for y in range(HEADER+16,H-6,24):
        for x in range(RAIL+16,W-6,24):
            draw.point((x,y),fill=blend(body,(42,58,80),.55))
    # Warm header: orange-red at the rail, ember dark at the right edge.
    for x in range(RAIL,W):
        v=(x-RAIL)/(W-RAIL)
        draw.line((x,0,x,HEADER-1),fill=blend((194,74,44),(126,40,24),v))
    # Crossed thread families on the right of the header, away from the title.
    for n in range(-10,26):
        for x in range(860,W,2):
            y=round(8*n+15*sin((x-830)/110+n*.11)+(x-1060)*.055)
            if 0<=y<HEADER:
                draw.line((x,y,min(x+1,W-1),y),fill=blend(im.getpixel((x,y)),(255,166,128),.26*((x-860)/(W-860))))
            y=round(9*n-14*sin((x-850)/130+n*.14)-(x-1020)*.085)
            if 0<=y<HEADER:
                draw.point((x,y),fill=blend(im.getpixel((x,y)),(255,214,180),.30*((x-860)/(W-860))))
    # Sidebar rail: ember orange at the top, sinking to a dark mahogany at the base.
    for y in range(H):
        c=blend((194,74,44),(142,47,29),y/230) if y<230 else blend((142,47,29),(90,34,22),(y-230)/(H-230))
        draw.line((0,y,RAIL-1,y),fill=c)
    # Woven corner motif at the bottom of the rail.
    for x in range(-150,270,12):
        for y in range(700,H):
            xx=x+int((y-699)*.68+11*sin((y-690)/70))
            if 0<=xx<RAIL:
                draw.point((xx,y),fill=blend(im.getpixel((xx,y)),(240,150,110),.16*(y-699)/(H-699)))
    draw.line((RAIL,0,RAIL,H-1),fill=(240,138,106))
    draw.line((RAIL,HEADER,W-1,HEADER),fill=(90,34,22))
    draw.line((18,96,218,96),fill=blend(im.getpixel((20,96)),(255,233,220),.45))
    draw.line((18,280,218,280),fill=blend(im.getpixel((20,280)),(255,233,220),.30))
    for y in range(0,84,2):
        draw.point((230,y),fill=(240,138,106))
    im.save(path,optimize=True)

if __name__=='__main__':paint(Path(__file__).with_name('ember-canvas.png'))
