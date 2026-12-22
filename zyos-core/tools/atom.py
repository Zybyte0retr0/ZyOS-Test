"""Duas órbitas inclinadas e um núcleo de cantos arredondados para o Iniciar."""
from math import cos, sin, radians, hypot

def orbit(deg, a, b, width):
    c,s=cos(radians(deg)),sin(radians(deg))
    def hit(x,y):
        u,v=(x*c+y*s)/a, (y*c-x*s)/b
        # Aproximação da distância à elipse pela normal local.
        d=abs(u*u+v*v-1)
        return d < (width-0.65*u)*hypot(u/a,v/b)
    return hit

vertical=orbit(-72,18,8.4,2.45)
horizontal=orbit(17,18,8.0,2.25)

def layer(x,y):
    if hypot(max(0,abs(x)-1.65),max(0,abs(y)-1.65))<=1.15:
        return 64
    a,b=vertical(x,y),horizontal(x,y)
    if a and (not b or x*y>0):
        return 16
    return 32 if b else 0

def mask(x,y):
    samples=[layer(x-20+(i+.5)/6,y-20+(j+.5)/6) for i in range(6) for j in range(6)]
    n=36-samples.count(0)
    if n<2:
        return 0
    return max((16,32,64),key=samples.count) | ((n*15+18)//36)

print("static const unsigned char atom[1600]={")
for y in range(40):
    print(','.join(str(mask(x,y)) for x in range(40))+',')
print("};")
