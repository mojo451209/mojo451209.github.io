from PIL import Image,ImageDraw,ImageFont
F='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
im=Image.new('RGBA',(1080,1920),(0,0,0,0)); d=ImageDraw.Draw(im)
W=(243,245,240,255);K=(17,17,17,255)
def box(x0,y0,x1,y1,r): d.rounded_rectangle((x0,y0,x1,y1),r,fill=W)
box(446,340,635,410,20); box(190,417,890,525,26); box(242,515,838,623,26)
f1=ImageFont.truetype(F,40); f2=ImageFont.truetype(F,69)
d.text((540,375),"his run",font=f1,fill=K,anchor='mm')
d.text((540,472),"how i knew he was",font=f2,fill=K,anchor='mm')
d.text((540,571),"out of my league",font=f2,fill=K,anchor='mm')
im.save('cap_he.png')
