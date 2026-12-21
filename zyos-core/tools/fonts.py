"""Zy Sans. Cada par hexadecimal representa uma linha de cinco pontos."""
from math import ceil

glyphs = {
    ' ': '00000000000000', '!': '04040404040004', '"': '0a0a0a00000000',
    '#': '0a0a1f0a1f0a0a', '$': '040f141e051e04', '%': '19190204081313',
    '&': '0c12140815120d', "'": '04040400000000', '(': '02040808080402',
    ')': '08040202020408', '*': '00150e1f0e1500', '+': '0004041f040400',
    ',': '0000000000040408', '-': '0000001f000000', '.': '00000000000004',
    '/': '01010204081010', '0': '0e11131519110e', '1': '040c040404040e',
    '2': '0e11010204081f', '3': '1e01010601110e', '4': '02060a121f0202',
    '5': '1f101e0101110e', '6': '0608101e11110e', '7': '1f010204080808',
    '8': '0e11110e11110e', '9': '0e11110f01020c', ':': '00000400000400',
    ';': '0000040000040408', '<': '01020408040201', '=': '00001f001f0000',
    '>': '10080402040810', '?': '0e110102040004', '@': '0e11171716100f',
    'A': '0e11111f111111', 'B': '1e11111e11111e', 'C': '0e11101010110e',
    'D': '1e11111111111e', 'E': '1f10101e10101f', 'F': '1f10101e101010',
    'G': '0e11101711110e', 'H': '1111111f111111', 'I': '0e04040404040e',
    'J': '0702020202120c', 'K': '11121418141211', 'L': '1010101010101f',
    'M': '111b1515111111', 'N': '11111915131111', 'O': '0e11111111110e',
    'P': '1e11111e101010', 'Q': '0e11111115120d', 'R': '1e11111e141211',
    'S': '0f10100e01011e', 'T': '1f040404040404', 'U': '1111111111110e',
    'V': '111111110a0a04', 'W': '1111111515150a', 'X': '11110a040a1111',
    'Y': '11110a04040404', 'Z': '1f01020408101f', '[': '0e08080808080e',
    '\\': '10100804020101', ']': '0e02020202020e', '^': '040a1100000000',
    '_': '0000000000001f', '`': '08040000000000', 'a': '00000e010f110f',
    'b': '10101e1111111e', 'c': '00000f1010100f', 'd': '01010f1111110f',
    'e': '00000e111f100e', 'f': '03041e04040404', 'g': '00000f1111110f010e',
    'h': '10101e11111111', 'i': '04000404040404', 'j': '02000202020202120c',
    'k': '10101214181412', 'l': '08080808080806', 'm': '00001a15151515',
    'n': '00001e11111111', 'o': '00000e1111110e', 'p': '00001e1111111e1010',
    'q': '00000f1111110f0101', 'r': '00001619101010', 's': '00000f100e011e',
    't': '00081e08080806', 'u': '0000111111110f', 'v': '00001111110a04',
    'w': '0000111115150a', 'x': '0000110a040a11', 'y': '0000111111110f010e',
    'z': '00001f0204081f', '{': '03040408040403', '|': '04040404040404',
    '}': '18040402040418', '~': '00000916000000',
}
letters = ''.join(chr(i) for i in range(32,127))
rows = {c: [0,0]+list(bytes.fromhex(glyphs[c])) for c in letters}
for mark, bases, accents in [('0204','aeiouAEIOU','áéíóúÁÉÍÓÚ'), ('0804','aA','àÀ'),
                              ('040a','aeoAEO','âêôÂÊÔ'), ('0a14','aoAO','ãõÃÕ')]:
    for base, accent in zip(bases, accents):
        g = rows[base].copy()
        i = 0 if base.isupper() else 1
        g[i:i+2] = bytes.fromhex(mark)
        rows[accent] = g
for base, accent in zip('cC','çÇ'):
    rows[accent] = rows[base]+[4,8]

rows["·"] = [0,0,0,0,0,4]
def raster(bits, scale):
    # Pontos vizinhos são ligados por traços, inclusive nas diagonais.
    points = {(x,y) for y,b in enumerate(bits) for x in range(5) if b & (16>>x)}
    width, height = (10,20) if scale==1 else (18,32)
    pixels = [0]*(width*height)
    sx, sy = (1.65,1.72) if scale==1 else (2.9,2.82)
    radius = 0.76 if scale==1 else 1.58
    def dot(x,y):
        cx, cy = (x+0.5)*sx+0.45, (y+0.5)*sy+0.3
        for j in range(max(0,int(cy-radius-1)),min(height,ceil(cy+radius+1))):
            for i in range(max(0,int(cx-radius-1)),min(width,ceil(cx+radius+1))):
                d = ((cx-i-0.5)**2+(cy-j-0.5)**2)**0.5
                a = round(15*max(0,min(1,radius+0.5-d)))
                pixels[j*width+i] = max(pixels[j*width+i],a)
    for x,y in points:
        dot(x,y)
        for dx,dy in [(1,0),(0,1),(1,1),(-1,1)]:
            if (x+dx,y+dy) not in points: continue
            if dx and dy and ((x+dx,y) in points or (x,y+dy) in points): continue
            for k in range(1,5): dot(x+k*dx/5,y+k*dy/5)
    return [(a<<4)|b for a,b in zip(pixels[::2],pixels[1::2])]

for scale,w,h in [(1,10,20),(2,18,32)]:
    print(f'static const unsigned char f{w}[][{w*h//2}] = {{')
    for g in rows.values():
        print('{'+','.join(map(str,raster(g,scale)))+'},')
    print('};')
print('static const unsigned char extended[] = {', ','.join(str(ord(c)) for c in list(rows)[95:]), '};')
