"""Build CEZBYTE's five seamless loops from analytic surfaces, no external assets."""
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[1] / 'linux/overlay/usr/share/zyos/motion'
W, H = 1280, 720
sin, cos, exp = np.sin, np.cos, np.exp
y, x = np.ogrid[-1:1:complex(H), -W/H:W/H:complex(W)]
x, y = x.astype('f'), y.astype('f')
stars = np.zeros((H, W), 'f')
rng = np.random.default_rng(71)
for i, j, v in zip(rng.integers(1,H-1,410), rng.integers(1,W-1,410), rng.random(410)):
    stars[i-1:i+2,j-1:j+2] = (v**4)*np.array([[4,20,4],[20,150,20],[4,20,4]])


def frame(name, t):
    if name == 'horizon':
        h = y-.045+.049*x*x
        d = abs(h)
        beam = exp(-((x-.31*sin(t))/.69)**2)
        wave = sin(210*d + 7*sin(5*x+t) + 12*sin(d*36-2*t) + 3*t)
        sea = np.where(h>0, .44+.34*wave+.22*sin(340*h+30*x+2*t), 1)
        a = (190*beam+48)*exp(-d*15)*sea+240*exp(-280*d)+48*beam*exp(-d*3.5)
        rgb = a+4, .68*a+5, 9+.21*a+stars*(h<0)
    elif name == 'carbon':
        a = np.zeros_like(stars)
        for i in range(5):
            d = y+.27*x+.54-.29*i+.21*sin(1.8*x+.52*i+.38*sin(t))+.06*sin(3*x+2*i+t)
            a = np.where(d>0, 4+exp(-d*7)*(21+38*cos(4*x+t+i)**4)+88*exp(-d*230),a)
        rgb = a*.88+2, a*.94+4, a*1.09+7
    elif name in ('eclipse','orbit'):
        u, v = x-.11*cos(t), y-(.04*sin(t) if name=='eclipse' else 1.85+.035*sin(t))
        r = .55 if name=='eclipse' else 1.94
        d = np.hypot(u,v)-r
        hot = exp(-((u+.29*sin(t))**2+(v+r)**2)*4)
        corona = (48+145*hot)*exp(-abs(d)*7)+170*exp(-abs(d)*105)
        glow = np.where(d>0, corona + 12*exp(-d), corona*exp(40*d))
        a = stars*(d>0)
        if name == 'eclipse':
            rgb = 4+glow+a, 2+.19*glow+.002*glow**2+a, 6+.12*glow+a
        else:
            z = np.sqrt(np.maximum(0,r*r-u*u-v*v))
            cloud = 14*(sin(8*u+3*z+sin(t)) + sin(21*u+19*z+sin(4*z+t)))**2
            light = np.maximum(0,-.7*u-.52*v-.81*z)
            ocean = np.where(d<0, light*(13+cloud),0)
            rgb = 2+a+ocean*.55+.42*glow, 4+a+ocean*.74+.76*glow, 10+a+ocean+glow
    else:
        a = np.zeros_like(stars)
        for i,(cx,cy,size,phase) in enumerate(particles):
            u = int(cx+size*3*cos(t+phase))
            v = int(cy+size*4*sin(t+phase))
            sl = np.s_[max(0,v-46):min(H,v+46),max(0,u-46):min(W,u+46)]
            yy,xx = np.ogrid[sl]
            d = ((xx-u)**2+(yy-v)**2)/size**2
            a[sl] += (exp(-d)+.13*exp(-d*.035))*(165+75*sin(t+phase)) / max(1,size*.48)
        a += 25*exp(-2*x*x-3*(y-.85)**2)
        rgb = a+5, a*.68+4, a*.21+5
    return np.stack(rgb, axis=2).clip(0,255).astype('uint8')


particles = rng.uniform([0,0,.7,0],[W,H,6,6.28],(145,4))
names = ['horizon','carbon','eclipse','gold','orbit']
OUT.mkdir(exist_ok=True, parents=True)
for name in names:
    Image.fromarray(frame(name, 0)).save(OUT/(name+'.jpg'), quality=92)
for name in names:
    with subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
                           '-s','1280x720','-r','24','-i','-','-an','-c:v','libx264','-threads','3',
                           '-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',OUT/(name+'.mp4')],
                          stdin=subprocess.PIPE) as encoder:
        for n in range(192):
            encoder.stdin.write(frame(name, n*np.pi/96).tobytes())
    if encoder.returncode:
        raise SystemExit(encoder.returncode)
