"""Pré-calcula a geometria do painel de partida. Nenhuma fonte ou SVG no boot."""
import io
import math
import subprocess
from PIL import Image
png = subprocess.check_output(['inkscape', 'assets/boot-wordmark.svg',
                               '--export-width=928', '--export-type=png','--export-filename=-'])
mask=Image.open(io.BytesIO(png)).getchannel('A').resize((232,68),Image.Resampling.BOX)
print('static const unsigned char mark_runs[]={')
for y in range(68):
    x=0
    while x<232:
        a=(mask.getpixel((x,y))+8)//17
        end=x+1
        while end<232 and (mask.getpixel((end,y))+8)//17==a:
            end+=1
        print(f'{end-x},{a},')
        x=end
print('};')
print('static const unsigned short sine[257]={')
for i in range(257):
    print(f'{round(math.sin(math.pi*i/512)*16384)},')
print('};')
