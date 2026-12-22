#include "platform.h"
#include "font.h"
#include "atom.h"
#include "icons.h"

static unsigned *screen,pitch,canvas[HEIGHT][WIDTH];
static int ox,oy,scale=12,ax,ay;
static bool active;
int view_width,view_height;
static int tx(int x) { return ax+(x+ox)*scale/12; }
static int ty(int y) { return ay+(y+oy)*scale/12; }
unsigned blend(unsigned a,unsigned b,unsigned v) {
    return ((((a&0xff00ff)*(16-v)+(b&0xff00ff)*v)>>4)&0xff00ff)
         | ((((a&0xff00)*(16-v)+(b&0xff00)*v)>>4)&0xff00);
}

static void pixel(int x,int y,unsigned c) {
    if ((unsigned)x<WIDTH && (unsigned)y<HEIGHT) {
        if(boot_overlay) boot_overlay[y*boot_pitch+x]=c;
        else canvas[y][x]=c;
    }
}

void rect(int x,int y,int w,int h,unsigned c) {
    int right=tx(x+w),bottom=ty(y+h),left=tx(x);
    for(int j=ty(y);j<bottom;j++)
        for(int i=left;i<right;i++) pixel(i,j,c);
}

static void shade(int x,int y,unsigned c,unsigned a) {
    if((unsigned)x<WIDTH && (unsigned)y<HEIGHT)
        canvas[y][x]=blend(canvas[y][x],c,a);
}
void box(int x,int y,int w,int h,int r,unsigned c) {
    if(scale!=12) { rect(x,y,w,h,c); return; }
    if(w<2*r) r=w/2;
    if(h<2*r) r=h/2;
    for(int j=0;j<r;j++) {
        int v=2*(r-j)-1,offset=0;
        for(;offset<r;offset++) {
            int u=2*(r-offset)-1;
            int n=8+2*(4*r*r-u*u-v*v)/r;
            if(n>=16) break;
            if(n<=0) continue;
            int l=tx(x+offset),right=tx(x+w-1-offset),t=ty(y+j),b=ty(y+h-1-j);
            shade(l,t,c,n); shade(right,t,c,n);
            shade(l,b,c,n); shade(right,b,c,n);
        }
        rect(x+offset,y+j,w-2*offset,1,c);
        rect(x+offset,y+h-1-j,w-2*offset,1,c);
    }
    rect(x,y+r,w,h-2*r,c);
}

static int glyph(const char **s) {
    unsigned char c=*(*s)++;
    if (c>=32 && c<127) return c-32;
    if((c==0xc3 || c==0xc2) && **s) {
        c=(unsigned char)*(*s)++ + (c==0xc3?64:0);
        for(unsigned i=0;i<sizeof extended;i++) if(c==extended[i]) return 95+i;
    }
    return '?'-32;
}

static int advance(int index,int font) {
    if(font==MONO) return 10;
    int n=10;
    switch(index+32) {
    case ' ':case '.':case ',':case ':':case 'i':case '!': n=5; break;
    case '(':case ')':case 'I':case 'l': n=7; break;
    }
    if(index>=95 && extended[index-95]==237) n=5;
    return font==TITLE?n*17/10:n;
}

void text(int x,int y,int font,unsigned color,const char *s) {
    int w=font==TITLE?18:10,h=font==TITLE?32:20;

    while(*s && tx(x)<WIDTH) {
        int index=glyph(&s),a=advance(index,font);
        const unsigned char *data=font==TITLE?f18[index]:f10[index];
        for(int j=0;j<h;j++) for(int i=0;i<w;i++) {
            int v=data[(j*w+i)/2];
            v=(i&1)?v&15:v>>4;
            int u=tx(x+i-(w-a)/2),vpos=ty(y+j);
            if(v && (unsigned)vpos<HEIGHT && (unsigned)u<WIDTH) {
                unsigned *p=boot_overlay ? boot_overlay+vpos*boot_pitch+u : &canvas[vpos][u];
                *p=v==15?color:blend(*p,color,v);
            }
        }
        x+=a;
    }
}

void centered(int x,int y,unsigned c,const char *s) {
    int w=0;
    const char *p=s;
    while(*p) w+=advance(glyph(&p),BODY);
    text(x-w/2,y,BODY,c,s);
}

void number(int x,int y,unsigned n) {
    char buf[12]={0};
    int pos=11;
    do { buf[--pos]='0'+n%10; n/=10; } while(n);
    text(x,y,MONO,WHITE,buf+pos);
}

// As escalas normais usam imagens distintas rasterizadas a partir do SVG.
static void sprite(int x,int y,int a,int side) {
    if(a<TERM || a>POWER || (a==POWER && side>26)) return;
    int size=side>26?38:26;
    const unsigned char *map=size==38?icon38[a-1]:icon26[a-1];
    for(int j=0;j<side;j++) {
        if((unsigned)(y+j)>=HEIGHT) continue;
        int row=(j*size+side/2)/side*size;
        for(int i=0;i<side;i++) {
            if((unsigned)(x+i)>=WIDTH) continue;
            unsigned c=icon_color[map[row+(i*size+side/2)/side]];
            unsigned coverage=((c>>24)+8)/16;
            if(coverage) {
                unsigned *out=canvas[y+j]+x+i;
                *out=blend(*out,c&0xffffff,coverage);
            }
        }
    }
}
void symbol(int x,int y,int a) {
    sprite(tx(x),ty(y),a,26*scale/12);
}

static const char names[][26]={"Iniciar","Terminal","Notas","Arquivos","Sistema","Segurança",
    "Toolkit","Código","Configurações","Navegador","Energia"};
static const char tags[][12]={"HOME","TERM","EDIT","FILES","INFO","SECURITY","TOOLS",
    "CODE","SETTINGS","WEB","POWER","DESK"};
static const int pins[]={FILES,WEB,TERM,CODE,EDIT,SETTINGS,INFO,TOOLS,SECURITY};
static const int shortcuts[]={FILES,WEB,CODE,TERM,EDIT};
enum { TOP=0,BAR=712,WW=768,WH=506,N=9,PINNED=6 };
typedef struct { int x,y,snap,width,height; bool large,hidden; } Window;
static Window win[DESK];
enum { EDGE_L=1,EDGE_R=2,EDGE_B=4,MIN_W=512,MIN_H=390 };
static int resize;
static Window original;
static int order[DESK],used,drag,dx,dy,choice,preview=-1;
static bool menu,held,content_only;
// Letras em uma janela opaca não alteram o desktop nem as outras janelas.
// Uma atualização assíncrona, nova entrada ou mudança de foco cancela o atalho.
void invalidate(void) { content_only=false; dirty=true; }
static char search[18];

static int bound(int x,int max) { return x<0?0:x>max?max:x; }
static int position(int a) {
    for(int i=0;i<used;i++) if(order[i]==a) return i;
    return -1;
}
static void focus(void) {
    app=menu?HOME:DESK;
    if(!menu) for(int i=used-1;i>=0;i--)
        if(!win[order[i]].hidden) { app=order[i]; break; }
    debug(tags[app]);
    invalidate();
}
static void remove_window(int a) {
    int pos=position(a);
    if(pos<0) return;
    for(int i=pos;i<used-1;i++) order[i]=order[i+1];
    used--;
}
static void raise_window(int a) {
    menu=false;
    remove_window(a);
    win[a].hidden=false;
    order[used++]=a;
    focus();
}
void open_app(int a) {
    if(a==HOME) {
        menu=!menu;
        choice=0;
        search[0]=0;
        focus();
    } else {
        raise_window(a);
        app_enter(a);
    }
}
static void hide(int a,bool close) {
    if(close || a==POWER) remove_window(a);
    else win[a].hidden=true;
    focus();
}

static int matches(int *result) {
    static const char aliases[][16]={"","console","texto","explorador","system","privacidade",
        "hex","codigo","configuracoes","web","desligar"};
    int n=0;
    for(int i=0;i<N;i++) for(int t=0;t<2;t++) {
        const char *s=t?aliases[pins[i]]:names[pins[i]];
        if(includes(s,search)) { result[n++]=pins[i]; break; }
    }
    return n;
}

static void snap(int a,int edge) {
    win[a].snap=edge;
    win[a].large=false;
    debug(edge<0?"SNAP LEFT":"SNAP RIGHT");
    dirty=true;
}

void key(int k) {
    if(k==RELEASE_ALT) {
        if(preview>=0) { int a=order[preview]; preview=-1; raise_window(a); }
        return;
    }
    content_only=!dirty && k>=32 && k<=126 && preview<0 && !drag &&
        (app==TERM || app==EDIT || app==CODE || app==WEB);
    dirty=true;
    if(k==SWITCH && used) {
        if(preview<0) preview=used-1;
        preview=(preview+used-1)%used;
        debug("PREVIEW"); return;
    }
    if(preview>=0) { if(k==27) preview=-1; return; }
    if(k>=F1 && k<=F7) { open_app(k-F1); return; }
    if(k==F8) { open_app(CODE); return; }
    if(k==F9) { open_app(SETTINGS); return; }
    if(k==F10) { open_app(POWER); return; }
    if(k==SAVE) { if(mounted) sync_fs(); else debug("SAVE VOLATILE"); return; }
    if(k==CLOSE_WIN && app!=DESK && !menu) { hide(app,true); return; }
    if(k==MAX_WIN && app!=DESK && !menu) {
        win[app].snap=0;
        win[app].large=!win[app].large;
        return;
    }
    if(k==27) {
        if(cancel_prompt()) return;
        if(menu) open_app(HOME);
        else if(app!=DESK) hide(app,false);
        return;
    }
    if(menu) {
        int items[N],n=matches(items);
        unsigned len=length(search);
        if(k=='\n' && n) open_app(items[choice]);
        else if((k==RIGHT || k==DOWN || k=='\t') && n)
            choice=(choice+(k==DOWN && n>3?3:1))%n;
        else if((k==LEFT || k==UP) && n)
            choice=(choice+4*n-(k==UP && n>3?3:1))%n;
        else if(k=='\b' && len) { search[len-1]=0; choice=0; }
        else if(k>=32 && k<=126 && len<sizeof search-1) {
            search[len]=k; search[len+1]=0; choice=0;
        }
        return;
    }
    if((k==SNAP_L || k==SNAP_R) && app!=DESK) snap(app,k==SNAP_L?-1:1);
    else app_key(k);
}

static int left(Window *w) { return w->snap? (w->snap>0?512:0) : w->large?0:w->x; }
static int top(Window *w) { return w->snap||w->large?TOP:w->y; }
static int span(Window *w) { return w->snap?512:w->large?WIDTH:w->width; }
static int high(Window *w) { return w->snap||w->large?BAR-TOP:w->height; }
static bool narrow(int a) { return a==CODE || a==TERM || a==EDIT; }

// Mesma transformação no desenho e no clique. Editores e terminal
// recalculam colunas e linhas em vez de reduzir a fonte.
static void layout(int a) {
    Window *w=win+a;
    view_width=span(w); view_height=high(w);
    ax=left(w); ay=top(w); ox=-128; oy=-120;
    if(!narrow(a)) {
        scale=bound(view_width*12/WW,12);
        scale=bound((view_height-48)*12/(WH-48),scale);
        ax+=(view_width-WW*scale/12)/2;
        ay+=48+(view_height-48-(WH-48)*scale/12)/2;
        oy=-168;
    }
}
static void reset_layout(void) {
    ax=ay=ox=oy=0; scale=12;
    view_width=WW; view_height=WH;
}

static int task_item(int index) {
    for(int i=0;i<N;i++)
        if((i<PINNED || position(pins[i])>=0) && index--==0) return pins[i];
    return DESK;
}
static int task_count(void) {
    int n=PINNED;
    for(int i=PINNED;i<N;i++) if(position(pins[i])>=0) n++;
    return n;
}
static void press(void) {
    dirty=true;
    if(preview>=0) return;
    if(my>=BAR) {
        if(mx>=228 && mx<284) { open_app(HOME); return; }
        menu=false;
        if(mx<146) settings_about();
        else if(mx>=284 && mx<284+task_count()*50) {
            int a=task_item((mx-284)/50);
            if(app==a) hide(a,false);
            else if(position(a)>=0) raise_window(a);
            else open_app(a);
        } else if(mx>=1000) {
            for(int i=0;i<used;i++) win[order[i]].hidden=true;
            focus();
        } else if(mx>=764 && mx<809) { open_app(SETTINGS); settings_tab(1); }
        else if(mx>=809 && mx<896) open_app(INFO);
        else focus();
        return;
    }
    if(menu) {
        int items[N],n=matches(items);
        for(int i=0;i<n;i++) {
            int x=254+i%3*172,y=279+i/3*104;
            if(mx>=x && mx<x+172 && my>=y && my<96+y) { open_app(items[i]); return; }
        }
        if(my>=627 && my<681 && mx>=695 && mx<760) open_app(POWER);
        else if(mx<230 || mx>=794 || my<146 || my>=698) open_app(HOME);
        return;
    }
    for(int i=used-1;i>=0;i--) {
        int a=order[i];
        Window *w=&win[a];
        if(w->hidden) continue;
        int x=mx-left(w),y=my-top(w),width=span(w);
        if(x<0 || x>=width || y<0 || y>=high(w)) continue;
        if(app!=a) raise_window(a);
        resize=0;
        if(!w->snap && !w->large && y>=48) {
            int edge=y>=w->height-18?18:7;
            resize=(x<edge?EDGE_L:x>=width-edge?EDGE_R:0) |
                (y>=w->height-(edge==18 && (x<18 || x>=width-18)?18:7)?EDGE_B:0);
        }
        if(resize) {
            drag=a; original=*w; dx=mx; dy=my;
        } else if(y<48) {
            if(x>=width-48) hide(a,true);
            else if(x>=width-96) { w->snap=0; w->large=!w->large; debug(w->large?"MAX":"RESTORE"); }
            else if(x>=width-144) hide(a,false);
            else { drag=a; dx=bound(x,w->width-160); dy=y; }
        } else {
            layout(a);
            app_click((mx-ax)*12/scale-ox,(my-ay)*12/scale-oy);
            reset_layout();
        }
        return;
    }
    if(!(volume.prefs&NO_ICONS) && mx<112 && my>=18 && my<18+5*98)
        open_app(shortcuts[(my-18)/98]);
}

// Só a entrada ou saída de uma área que muda de cor exige recompor a tela.
typedef struct { int x1,y1,x2,y2; bool hot; } Target;
static Target targets[32];
static int target_count;
static bool inside(const Target *t) {
    return mx>=t->x1 && mx<t->x2 && my>=t->y1 && my<t->y2;
}
static void cursor(void);
void pointer(bool pressed) {
    content_only=false;
    if(pressed && !held) press();
    else if(pressed && drag) {
        Window *w=&win[drag];
        if(resize) {
            if(resize&EDGE_L) {
                int right=original.x+original.width;
                w->x=bound(original.x+mx-dx,right-MIN_W);
                w->width=right-w->x;
            }
            if(resize&EDGE_R) w->width=MIN_W+bound(original.width+mx-dx-MIN_W,WIDTH-w->x-MIN_W);
            if(resize&EDGE_B) w->height=MIN_H+bound(original.height+my-dy-MIN_H,BAR-w->y-MIN_H);
        } else {
            w->snap=0; w->large=false;
            w->x=bound(mx-dx,WIDTH-w->width);
            w->y=TOP+bound(my-dy-TOP,BAR-w->height-TOP);
        }
        dirty=true;
    }
    if(!pressed && drag) {
        if(!resize) debug("WINDOW MOVED");
        if(resize) { resize=0; debug("RESIZE"); }
        else if(mx<=6 || mx>=WIDTH-7) snap(drag,mx<512?-1:1);
        else if(my<=TOP) { win[drag].snap=0; win[drag].large=true; dirty=true; }
        if(appearance.glass==2) dirty=true;
        drag=0;
    }
    held=pressed;
    for(int i=0;!dirty && i<target_count;i++)
        if(inside(targets+i)!=targets[i].hot) dirty=true;
    if(!dirty) cursor();
}

static bool over(int x,int y,int w,int h) {
    if(!active) return false;
    Target t={tx(x),ty(y),tx(x+w),ty(y+h),false};
    t.hot=inside(&t);
    if(target_count<32) targets[target_count++]=t;
    return t.hot;
}
void button(int x,int y,int w,int h,const char *title) {
    bool hot=over(x,y,w,h);
    box(x,y,w,h,5,ORANGE);
    if(!hot) box(x+1,y+1,w-2,h-2,4,CARD);
    centered(x+w/2,y+(h-20)/2,hot?DARK:HOT,title);
}

static void copy_area(int,int,int,int);
unsigned *boot_overlay;
unsigned boot_pitch;
static void compose_desktop(void);
static void present_desktop(void);

void boot_stage(int n,const char *label) {
    if(n==3) {
        // O painel de 67% permanece no vídeo enquanto o desktop é montado
        // no único canvas. Só então o anel e a legenda atingem 100%.
        compose_desktop();
        boot_pitch=pitch;
        boot_overlay=screen;
        boot_panel(canvas,n,label);
        boot_overlay=0;
        debug("BOOT READY");
        present_desktop();
        return;
    }
    boot_panel(canvas,n,label);
    if(n==1) copy_area(0,0,WIDTH,HEIGHT);
    else {
        copy_area(322,139,380,380);
        copy_area(94+286*(n-1),610,266,84);
    }
    debug(n==1?"BOOT PLATFORM":"BOOT STORAGE");
}

// Faixas de luz: perfis cúbicos e uma paleta por camada, sem imagem de fundo.
enum { STRIPS=9 };
static const int knots[STRIPS+1][9]={
    {0,0,0,0,0,0,0,0,0},
    {387,344,297,264,206,120,68,92,174},
    {432,400,346,315,281,194,100,92,138},
    {484,458,405,360,319,275,154,117,140},
    {501,488,465,419,350,290,267,211,164},
    {534,545,517,447,403,364,286,274,242},
    {604,601,558,492,471,422,382,307,285},
    {654,665,618,568,555,468,412,411,394},
    {722,724,706,657,598,586,534,487,487},
    {748,748,748,748,748,748,748,748,748}
};
static uint16_t contour[STRIPS+1][WIDTH];
static unsigned gradients[STRIPS][256];
static unsigned interpolate(unsigned a,unsigned b,unsigned m) {
    unsigned r=(((a&0xff00ff)*(256-m)+(b&0xff00ff)*m)>>8)&0xff00ff;
    return r | ((((a&0xff00)*(256-m)+(b&0xff00)*m)>>8)&0xff00);
}
void refresh_wallpaper(void) {
    for(int k=0;k<=STRIPS;k++) for(int x=0;x<WIDTH;x++) {
        const int *v=knots[k];
        int i=x/128,u=x%128;
        int a=v[i?i-1:0],b=v[i],c=v[i+1],d=v[i<7?i+2:8];
        // Coeficientes fixos com seis bits fracionários para suavizar as curvas.
        int y=64*b+u*((c-a)*64+u*((2*a-5*b+4*c-d)*64+(3*b-3*c+d-a)*u/2)/128)/256;
        int prev=k?contour[k-1][x]+64:0;
        contour[k][x]=y<prev?prev:y;
    }
    unsigned deep=DARK,coal=blend(deep,0x5e697f,4),steel=blend(deep,0xa5b0c1,6);
    unsigned a=ORANGE,b=SECOND,fire=blend(a,b,7),shade=blend(deep,b,4);
    unsigned g[STRIPS][5]={
        {deep,deep,blend(coal,deep,10),blend(deep,a,2),blend(deep,a,5)},
        {blend(a,0xffffff,6),a,blend(a,fire,7),blend(deep,fire,7),shade},
        {blend(coal,a,8),blend(coal,a,1),coal,deep,deep},
        {blend(steel,deep,3),coal,blend(coal,deep,7),deep,blend(deep,b,3)},
        {a,fire,b,blend(deep,b,10),blend(deep,b,2)},
        {blend(steel,fire,4),coal,blend(coal,deep,9),deep,blend(deep,b,5)},
        {blend(b,0xffffff,4),b,blend(deep,b,8),shade,deep},
        {steel,blend(steel,coal,11),coal,deep,deep},
        {blend(steel,b,4),coal,blend(coal,deep,7),deep,deep}
    };
    for(int k=0;k<STRIPS;k++) for(int n=0;n<256;n++) {
        int j=n<12?0:n<70?1:n<157?2:3;
        int stops[]={0,12,70,157,256};
        unsigned c=interpolate(g[k][j],g[k][j+1],(n-stops[j])*256/(stops[j+1]-stops[j]));
        gradients[k][n]=c;
    }
}
bool personal_wallpaper(void) {
    return photo_ready && (volume.prefs&USER_PHOTO) && !(volume.prefs&NO_GLOW);
}
static inline unsigned rgb(const uint8_t *p) {
    return ((unsigned)p[0]<<16) | ((unsigned)p[1]<<8) | p[2];
}
static inline unsigned midpoint(unsigned a,unsigned b) {
    return (a&b)+(((a^b)&0xfefefe)>>1);
}
// A foto é ampliada em duas passagens sem filtro de cor nem imagem auxiliar.
static void photo_row(unsigned *line,int row) {
    for(int i=0;i<PHOTO_W;i++) line[2*i]=rgb(photo[row][i]);
    for(int i=1;i<WIDTH-1;i+=2) line[i]=midpoint(line[i-1],line[i+1]);
    line[WIDTH-1]=line[WIDTH-2];
}
static void show_photo(void) {
    for(int y=0;y<BAR;y+=2) photo_row(canvas[y],y/2);
    for(int y=1;y<BAR;y+=2) {
        unsigned *a=canvas[y-1],*b=canvas[y+1<BAR?y+1:y-1];
        for(int i=0;i<WIDTH;i++) canvas[y][i]=midpoint(a[i],b[i]);
    }
}
static int luminosity(int x,int k) {
    int light=x<260?9+x/10:x<700?35+(x-260)/2:255-(x-700)/6;
    if(k==1 && x>=640) return light*(WIDTH-x)/384;
    if(k==4) return light+bound(x/6,255-light);
    if(k==7) return light/2;
    return light;
}
void wallpaper_preview(int x,int y,bool personal) {
    for(int i=0;i<224;i++) {
        int u=i*WIDTH/224,k=0;
        for(int j=0;j<156;j++) {
            int v=j*BAR/156;
            unsigned c;
            if(personal) c=rgb(photo[v/2][u/2]);
            else {
                while(k+1<STRIPS && (contour[k+1][u]>>6)<=v) ++k;
                int a=contour[k][u]>>6,b=contour[k+1][u]>>6;
                c=interpolate(DARK,gradients[k][(v-a)*256/(b-a)],luminosity(u,k));
            }
            pixel(tx(x+i),ty(y+j),c);
        }
    }
}
void wallpaper(int y1,int y2) {
    if(volume.prefs&NO_GLOW) { rect(0,y1,WIDTH,y2-y1,DARK); return; }
    // Limita o conjunto de páginas de 4 KiB tocadas no laço interno.
    uint8_t band[WIDTH];
    zero(band,sizeof band);
    for(int row=y1;row<y2;row+=24) for(int x=0;x<WIDTH;x++) {
        int limit=row+24<y2?row+24:y2;
        for(int k=band[x];k<STRIPS;k++) {
            int f=contour[k][x],y=f>>6,end=contour[k+1][x]>>6;
            if(y>=limit) break;
            band[x]=k;
            if(end<=row) continue;
            unsigned amount=luminosity(x,k);
            int step=65535/(end-y),t=0;
            if(y<row) { t=step*(row-y); y=row; }
            else if(k && y>0) {
                unsigned c=interpolate(DARK,gradients[k][0],amount);
                canvas[y][x]=interpolate(c,canvas[y-1][x],(f&63)*4);
                y++; t+=step;
            }
            if(end>limit) end=limit;
            for(;y<end;y++,t+=step)
                canvas[y][x]=interpolate(DARK,gradients[k][t>>8],amount);
        }
    }
}

static void big_symbol(int x,int y,int a) {
    sprite(x,y,a,38);
}
static void background(void) {
    if(personal_wallpaper()) show_photo();
    else wallpaper(0,BAR);
    if(!personal_wallpaper() && !(volume.prefs&NO_GRID)) {
        for(int i=0;i<WIDTH;i+=32) for(int j=0;j<BAR;j++) canvas[j][i]=blend(canvas[j][i],HOT,1);
        for(int j=0;j<BAR;j+=32) for(int i=0;i<WIDTH;i++) canvas[j][i]=blend(canvas[j][i],HOT,1);
    }
    if(!(volume.prefs&NO_ICONS)) for(int i=0;i<5;i++) {
        int y=26+i*98,a=shortcuts[i];
        big_symbol(37,y,a);
        centered(57,y+48,0x050507,names[a]);
        centered(56,y+47,0xf7f7fa,names[a]);
    }
}

void init_ui(unsigned *fb,unsigned stride) {
    screen=fb;
    pitch=stride;
    app=DESK;
    reset_layout();
    for(int a=TERM;a<DESK;a++) {
        win[a].width=WW;
        win[a].height=WH;
        win[a].x=128+(a%3-1)*34;
        if(a==FILES || a==WEB) win[a].x=128;
        win[a].y=100+(a%3-1)*28;
    }
}

// CPU sem aceleração 3D: o modo automático compõe apenas transparência.
// O desfoque manual usa uma grade de amostras em vez de um segundo framebuffer.
static unsigned coarse[97][129];
static void material(int x,int y,int w,int h,int radius,unsigned base,unsigned alpha,int layers) {
    bool blur=appearance.glass==2 && !drag && alpha;
    if(appearance.glass==1) alpha=0;
    if(blur) {
        for(int j=0;j<=h/8+1 && j<97;j++) for(int i=0;i<=w/8+1 && i<129;i++) {
            int px=bound(x+i*8,WIDTH-1),py=bound(y+j*8,HEIGHT-1);
            unsigned a=canvas[py][px],b=canvas[bound(py+4,HEIGHT-1)][px];
            coarse[j][i]=blend(blend(a,b,8),canvas[py][bound(px+4,WIDTH-1)],5);
        }
    }
    for(int j=0;j<h;j++) {
        int inset=0,q=j<radius?radius-j:j>=h-radius?j-h+radius+1:0;
        while(q && (radius-inset)*(radius-inset)+q*q>radius*radius) inset++;
        int row=y+j;
        unsigned *p=canvas[row]+x;
        unsigned tone=blend(base,0x8592ac,j<h/5?1:0);
        if(!alpha && w-2*inset>=2) {
            unsigned edge=blend(tone,0xf6faff,j==0?5:2);
            unsigned fill=j==0 || j==h-1?edge:tone;
            for(int i=inset+1;i<w-inset-1;i++) p[i]=fill;
            p[inset]=p[w-inset-1]=edge;
            continue;
        }
        // Se houver texto sob o painel, reduza a mistura nessa faixa.
        int lo=w,hi=0;
        if(!blur && alpha>1) for(int k=0;k<layers;k++) {
            Window *below=&win[order[k]];
            if(below->hidden || row<top(below) || row>=top(below)+high(below)) continue;
            int a=left(below)-x,b=a+span(below);
            if(a<lo) lo=a;
            if(b>hi) hi=b;
        }
        for(int i=inset;i<w-inset;i++) {
            unsigned under=p[i];
            if(blur) {
                unsigned *a=coarse[j/8]+i/8,*b=coarse[j/8+1]+i/8;
                under=blend(blend(a[0],a[1],i%8*2),blend(b[0],b[1],i%8*2),j%8*2);
            }
            unsigned c=blend(tone,under,i>=lo && i<hi?1:alpha);
            if(j==0 || i==inset || i==w-inset-1 || j==h-1)
                c=blend(c,0xf6faff,j==0?5:2);
            p[i]=c;
        }
    }
}

// Cobertura dos dois pixels vizinhos a uma linha com inclinação de 45 graus.
static void slash(int x,int y,int sign,unsigned c) {
    if((unsigned)x>=WIDTH || y<1 || y>=HEIGHT-1) return;
    canvas[y][x]=c;
    for(int d=-1;d<=1;d+=2) {
        unsigned *p=&canvas[y+sign*d][x];
        *p=blend(*p,c,7);
    }
}
static void start_menu(void) {
    material(230,146,564,552,16,PANEL,colors.alpha*16/100,used);
    box(256,173,512,46,23,LINE);
    box(257,174,510,44,22,CARD);
    box(277,188,15,15,7,MUTED); box(279,190,11,11,5,CARD);
    for(int j=0;j<7;j++) slash(289+j,200+j,1,MUTED);
    text(313,186,BODY,*search?WHITE:MUTED,*search?search:"Pesquisar aplicativos");
    text(268,244,BODY,WHITE,*search?"Resultados":"Fixados");
    text(627,244,BODY,MUTED,"ZyOS Core " VERSION);
    int items[N],n=matches(items);
    for(int i=0;i<n;i++) {
        int x=254+i%3*172,y=279+i/3*104,a=items[i];
        bool hot=over(x,y,172,96);
        if(choice==i || hot) {
            box(x+4,y,164,96,11,hot?TINT:CARD);
            if(choice==i) box(x+72,y+91,28,3,1,HOT);
        }
        big_symbol(x+67,y+13,a);
        centered(x+86,y+61,WHITE,names[a]);
    }
    if(!n) centered(512,411,MUTED,"Nenhum aplicativo encontrado");
    rect(256,614,512,1,LINE);
    text(268,634,BODY,WHITE,"Convidado");
    text(268,656,BODY,MUTED,mounted?"Disco virtual ZyFS":"Sessão em RAM");
    if(over(695,627,65,54)) box(695,627,65,54,9,LINE);
    symbol(714,641,POWER);
}

static void window(int a) {
    Window *w=&win[a];
    int x=left(w),y=top(w),width=span(w),height=high(w);
    int r=w->large||w->snap?0:12;
    active=app==a && preview<0;
    bool glass=a==FILES || a==SETTINGS || a==SECURITY;
    if(glass) material(x,y,width,height,r,PANEL,colors.alpha*16/100,position(a));
    else {
        box(x,y,width,height,r,active?HOT:LINE);
        box(x+1,y+1,width-2,height-2,r,PANEL);
    }
    if(active) {
        rect(x,y+16,1,height-32,HOT);
        rect(x+width-1,y+16,1,height-32,HOT);
    }
    rect(x+6,y+47,width-12,1,LINE);
    symbol(x+16,y+12,a);
    text(x+54,y+13,BODY,active?WHITE:MUTED,names[a]);
    int right=x+width;
    for(int i=1;i<=3;i++) if(over(right-i*48,y,48,47))
        rect(right-i*48+1,y+1,46,45,i==1?RED:ORANGE);
    rect(right-126,y+25,12,2,WHITE);
    rect(right-78,y+17,13,13,WHITE);
    rect(right-76,y+19,9,9,PANEL);
    if(w->large) {
        rect(right-82,y+21,13,13,WHITE);
        rect(right-80,y+23,9,9,PANEL);
    }
    for(int j=0;j<13;j++) {
        slash(right-31+j,y+17+j,1,WHITE);
        slash(right-31+j,y+29-j,-1,WHITE);
    }
    layout(a);
    contents(a);
    reset_layout();
    if(!w->large && !w->snap)
        for(int i=0;i<3;i++) for(int j=0;j<=i;j++)
            rect(right-8-4*j,y+height-8-4*(i-j),2,2,active?HOT:MUTED);
    active=false;
}

static void clock_area(void) {
    rect(896,BAR+1,103,55,PANEL);
    text(909,730,MONO,WHITE,clock_text);
}

// Máscara com cobertura de 4 bits. O núcleo e a órbita usam o perfil ativo.
static void start_atom(void) {
    unsigned ramp[40];
    for(int x=0;x<40;x++) {
        unsigned neutral=blend(0x545761,0x999ca5,bound(x,16));
        ramp[x]=x<19?blend(neutral,HOT,bound((x-9)*2,16)):
                         blend(HOT,SECOND,bound(x-20,16));
    }
    for(int y=0;y<40;y++) for(int x=0;x<40;x++) {
        unsigned m=atom[y*40+x];
        if(!m) continue;
        unsigned c=(m&64)?ORANGE:(m&32)?ramp[x]:
                   blend(0x989da5,0x545864,bound((x+y-18)/2,16));
        unsigned *dest=&canvas[720+y][236+x];
        *dest=(m&15)==15?c:blend(*dest,c,m&15);
    }
}

static void taskbar(void) {
    material(0,BAR,WIDTH,56,0,0x101116,0,0);
    rect(0,BAR,WIDTH,1,LINE);
    if(over(0,BAR,146,56)) box(8,718,130,44,8,CARD);
    text(22,730,BODY,WHITE,"ZyOS");
    text(79,730,BODY,MUTED,"Core");
    bool lit=menu || over(228,BAR,56,56);
    box(232,717,48,46,12,lit?blend(0x181a20,HOT,10):0x2b2d33);
    box(233,718,46,44,11,0x050506);
    start_atom();
    int n=task_count();
    for(int i=0;i<n;i++) {
        int a=task_item(i),x=284+i*50;
        if(app==a || over(x,BAR,50,56)) box(x+2,718,46,44,7,app==a?TINT:LINE);
        symbol(x+12,727,a);
        if(position(a)>=0) box(x+(app==a?13:18),759,app==a?24:14,3,1,app==a?HOT:MUTED);
    }
    if(over(764,BAR,45,56)) box(765,718,43,44,6,LINE);
    unsigned link=online()?MINT:MUTED;
    rect(775,731,23,15,link); rect(777,733,19,11,PANEL);
    rect(785,746,3,4,link); rect(780,750,13,2,link);
    if(!online()) for(int i=0;i<19;i++) slash(776+i,747-i,-1,RED);
    box(817,736,8,8,4,disk_error?RED:!mounted?MUTED:pending?ORANGE:MINT);
    text(833,730,BODY,WHITE,disk_error?"Erro":mounted?(pending?"Editado":"ZyFS"):"RAM");
    rect(891,726,1,29,LINE);
    if(!(volume.prefs&NO_CLOCK)) clock_area();
    rect(1003,725,1,30,MUTED);
}

static void switcher(void) {
    int a=order[preview];
    box(290,239,444,258,12,ORANGE);
    box(291,240,442,256,11,CARD);
    symbol(319,253,a);
    text(357,255,MONO,HOT,names[a]);
    text(609,255,MONO,MUTED,"ALT+TAB");
    rect(316,292,392,163,DARK);
    ax=384; ay=288; ox=-128; oy=-120; scale=4;
    contents(a);
    ax=ay=ox=oy=0; scale=12;
    for(int i=0;i<used;i++) rect(512-used*11+i*22,474,17,3,i==preview?ORANGE:MUTED);
}

static void copy_area(int x,int y,int width,int height) {
    int end=x+width>WIDTH?WIDTH:x+width;
    for(int j=y;j<y+height && j<HEIGHT;j++) {
        unsigned *dest=screen+j*pitch;
        int i=x;
        for(;i+8<=end;i+=8) __builtin_memcpy(dest+i,canvas[j]+i,32);
        for(;i<end;i++) dest[i]=canvas[j][i];
    }
}
static void cursor(void) {
    static int old_x,old_y;
    copy_area(old_x,old_y,15,21);
    for(int j=0;j<20 && my+j<HEIGHT;j++) {
        for(int i=0;i<=j*2/3 && mx+i<WIDTH;i++) {
            int edge=j*2-i*3;
            unsigned c=(!i || j==19)?0x111119:edge<4?blend(0x111119,0xffffff,edge*4):0xffffff;
            if(edge<2) c=blend(canvas[my+j][mx+i],c,edge?12:6);
            screen[(my+j)*pitch+mx+i]=c;
        }
    }
    old_x=mx; old_y=my;
}

void tick_ui(void) {
    if(position(INFO)>=0 && !win[INFO].hidden) invalidate();
    if(!dirty && !(volume.prefs&NO_CLOCK)) {
        clock_area();
        copy_area(896,BAR,103,56);
        cursor();
    }
}

void draw(void) {
    if(content_only) {
        target_count=0;
        Window *w=&win[app];
        window(app);
        active=true;
        taskbar();
        active=false;
        copy_area(left(w),top(w),span(w),high(w));
        copy_area(0,BAR,WIDTH,HEIGHT-BAR);
        cursor();
        dirty=content_only=false;
        debug("FRAME");
        return;
    }
    compose_desktop();
    present_desktop();
}

static void compose_desktop(void) {
    target_count=0;
    int first=0;
    for(int i=0;i<used;i++)
        if(!win[order[i]].hidden && win[order[i]].large) first=i;
    if(!used || win[order[first]].hidden || !win[order[first]].large) background();
    for(int i=first;i<used;i++) if(!win[order[i]].hidden) window(order[i]);
    active=true;
    taskbar();
    if(menu) start_menu();
    active=false;
    if(preview>=0) switcher();
}

static void present_desktop(void) {
    copy_area(0,0,WIDTH,HEIGHT);
    cursor();
    dirty=false;
    debug("FRAME");
}
