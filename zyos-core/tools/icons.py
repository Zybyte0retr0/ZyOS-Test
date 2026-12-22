"""Rasteriza os desenhos vetoriais em dois tamanhos nativos com suavização."""
import io
import subprocess
from PIL import Image

png=subprocess.check_output(['inkscape','assets/icons.svg','--export-type=png',
                             '--export-width=2400','--export-filename=-'])
sheet=Image.open(io.BytesIO(png)).convert('RGBA')
assert sheet.size==(2400,240)
# As duas escalas compartilham a mesma paleta RGBA.
atlas=Image.new('RGBA',(380,64))
for y,side in [(0,26),(26,38)]:
    scaled=sheet.resize((10*side,side),Image.Resampling.LANCZOS)
    atlas.paste(scaled,(0,y))
indexed=atlas.quantize(colors=256,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE)
pal=indexed.getpalette('RGBA')
print('static const unsigned icon_color[256]={')
for i in range(0,len(pal),4):
    r,g,b,a=pal[i:i+4]
    print(f'0x{a:02x}{r:02x}{g:02x}{b:02x},')
print('};')
for y,side,n in [(0,26,10),(26,38,9)]:
    print(f'static const unsigned char icon{side}[{n}][{side*side}]={{')
    for i in range(n):
        data=indexed.crop((i*side,y,(i+1)*side,y+side)).tobytes()
        print('{'+','.join(map(str,data))+'},')
    print('};')
