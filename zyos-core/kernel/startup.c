// Painel de partida. As três atualizações seguem o trabalho concluído no kernel.
#include "platform.h"
#include "boot_art.h"

enum { CX=512,CY=329,GOLD=0xffc839,AMBER=0xff7a17,ICE=0x6be7ff,
       DIM=0x66899e,INK=0x050a10,RAIL=0x203747,LIGHT=0xe4f7ff };
static unsigned (*frame)[WIDTH];

static int sin14(unsigned t) {
    int a=t&255;
    return sine[(t&256)?256-a:a]*((t&512)?-1:1);
}
static void shade(int x,int y,unsigned c,unsigned alpha) {
    if((unsigned)x>=WIDTH || (unsigned)y>=HEIGHT) return;
    unsigned *p=boot_overlay ? boot_overlay+y*boot_pitch+x : frame[y]+x;
    *p=blend(*p,c,alpha);
}
// Uma volta tem 4096 passos. Coordenadas em ponto fixo com quatro bits fracionários.
static void trace(int angle,int r1,int r2,unsigned c) {
    int t=angle>>2,f=angle&3;
    int dx=sin14(t)*(4-f)+sin14(t+1)*f;
    int dy=sin14(t-256)*(4-f)+sin14(t-255)*f;
    for(int r=r1;r<=r2;r++) {
        int px=(CX<<4)+dx*r/4096,py=(CY<<4)+dy*r/4096;
        int x=px>>4,y=py>>4,u=px&15,v=py&15;
        shade(x,y,c,((16-u)*(16-v)+8)>>4);
        shade(x+1,y,c,(u*(16-v)+8)>>4);
        shade(x,y+1,c,((16-u)*v+8)>>4);
        shade(x+1,y+1,c,(u*v+8)>>4);
    }
}
static void arc(int start,int length,int inner,int outer,unsigned c) {
    for(int a=start;a<start+length;a++) trace(a,inner,outer,c);
}
static void wordmark(void) {
    const uint8_t *run=mark_runs;
    for(int j=0;j<68;j++) {
        int x=0;
        while(x<232) {
            int w=*run++,a=*run++;
            for(int i=0;a && i<w;i++) {
                unsigned c=x+i<112?LIGHT:blend(0xffdb60,0xff8a21,j/4);
                shade(CX-116+x+i,CY-26+j,c,a==15?16:a);
            }
            x+=w;
        }
    }
}

static void bezel(void) {
    // Fundo simétrico reutilizado nas três etapas.
    unsigned fog[256];
    for(int i=0;i<256;i++) {
        int d=i-89;
        unsigned v=d*d>=6400?0:(6400-d*d)/415;
        fog[i]=blend(INK,0x0a2e40,v);
        if(i<67) fog[i]=blend(0x06101b,0x0b2333,i/6);
        if(d>=-14 && d<=14) fog[i]=blend(fog[i],0x1a6780,(14-(d<0?-d:d))/2);
    }
    rect(0,0,WIDTH,HEIGHT,INK);
    for(int y=-290;y<=290;y++) for(int x=-340;x<=340;x++) {
        int d=(x*x+y*y)>>9;
        if(d<256) frame[CY+y][CX+x]=fog[d];
    }
    for(int x=32;x<WIDTH;x+=24) for(int y=82;y<592;y+=24)
        if((x-CX)*(x-CX)+(y-CY)*(y-CY)>222*222) frame[y][x]=0x16303f;
    for(int i=0;i<2;i++) {
        int a=i?766:44;
        rect(a,CY,214,1,RAIL);
        rect(i?766:222,CY,36,1,ICE);
        for(int j=0;j<22;j++) {
            int h=j%5?3:8;
            rect(a+10*j,CY-h/2,1,h,DIM);
        }
        for(int j=0;j<3;j++) {
            int x=i?800+10*j:224-10*j;
            for(int k=-6;k<=6;k++)
                rect(x+(i?1:-1)*(k<0?-k:k),CY+k,2,1,j?RAIL:ICE);
        }
        for(int j=0;j<2;j++) {
            int x=i?984:39,y=j?731:36;
            rect(i?x-24:x,y,25,2,DIM);
            rect(x,j?y-16:y,2,18,DIM);
        }
    }
    for(int j=0;j<3;j++) for(int y=0;y<13;y++)
        rect(64+j*9+(12-y)/3,48+y,5,1,j==2?AMBER:GOLD);
    text(106,44,MONO,LIGHT,"CEZBYTE");
    text(194,44,MONO,DIM,"/  CORE " VERSION);
    text(795,44,MONO,ICE,firmware?"UEFI":"BIOS");
    text(848,44,MONO,DIM,firmware?"GOP  x86-64":"VBE  x86-64");
    arc(0,4096,151,151,0x2b5165);
    arc(0,4096,166,166,0x1d5063);
    arc(0,4096,187,187,0x28536a);
    arc(0,4096,214,214,0x214354);
    for(int i=0;i<120;i++) {
        int a=4096*i/120;
        trace(a,193,i%5?197:205,i%5?DIM:ICE);
        if(i%5==0) trace(a+1,193,205,ICE);
        if(i%10==0) arc(a+12,315,156,158,i%3?0x29627a:0x388da4);
    }
    for(int i=0;i<4;i++) {
        int a=i*1024;
        arc(a+52,286,219,220,0x559caf);
        arc(a+690,282,219,220,0x559caf);
        arc(a+368,292,227,227,0x224352);
        arc(a+426,172,229,230,0x246179);
        arc(a+986,76,212,216,GOLD);
        for(int j=0;j<7;j++) trace(a+482+10*j,232,236,DIM);
    }
    for(int i=0;i<48;i++) arc(i*4096/48+5,73,175,180,0x1f4254);
    wordmark();
    centered(CX,CY-81,ICE,"S I S T E M A");
    for(int i=0;i<3;i++) {
        int x=94+286*i;
        rect(x,614,264,2,RAIL);
        text(x,635,MONO,DIM,(const char[][4]){"01","02","03"}[i]);
        text(x+40,635,BODY,DIM,(const char[][32]){"Plataforma","Armazenamento","Ambiente"}[i]);
    }
}
void boot_panel(unsigned (*canvas)[WIDTH],int n,const char *label) {
    frame=canvas;
    if(n==1) bezel();
    int x=94+286*(n-1);
    for(int i=(n-1)*16;i<n*16;i++) {
        int a=i*4096/48;
        unsigned c=blend(GOLD,AMBER,(i%16)/2);
        arc(a+5,73,175,180,c);
        arc(a,85,171,171,AMBER);
        if(i%4==0) arc(a+8,60,184,185,0xffec99);
    }
    for(int i=0;i<3;i++) {
        int a=i*4096/3+92;
        arc(a,1170,143,145,0x103246);
        arc(a+(n-1)*320,464,143,145,ICE);
        arc(a+(n-1)*320+415,49,143,145,LIGHT);
    }
    rect(CX-46,CY+60,92,32,0x07131e);
    text(CX-20,CY+66,MONO,LIGHT,n==1?" 33%":n==2?" 67%":"100%");
    rect(x,614,264,2,GOLD);
    rect(x,614,34,2,0xffedaf);
    text(x,635,MONO,GOLD,(const char[][4]){"01","02","03"}[n-1]);
    text(x+40,635,BODY,LIGHT,(const char[][32]){"Plataforma","Armazenamento","Ambiente"}[n-1]);
    text(x,667,BODY,ICE,label);
}
