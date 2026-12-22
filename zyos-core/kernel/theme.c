#include "core.h"
#include "style.h"

Colors colors;
Appearance appearance;
static int page,field,digits;
static char typed[7];
static const char tabs[][28]={"Personalização","Sistema","Jogos","Sobre o Sistema","Papel de parede"};

static Palette *current(void) { return &appearance.choices[appearance.selected]; }

void theme_init(void) {
    zero(&appearance,sizeof appearance);
    move_bytes(appearance.choices,defaults,sizeof defaults);
    theme_apply();
}

// Extensão independente no espaço reservado dos cabeçalhos ZyFS 1.
// Ausência ou erro de CRC recupera os padrões, preservando os arquivos.
void appearance_load(const unsigned *p) {
    theme_init();
    if(*p!=0x31495a43 || p[1]!=crc32(p+2,sizeof appearance)) return;
    Appearance a;
    move_bytes(&a,p+2,sizeof a);
    if(a.selected>=5 || a.glass>2) return;
    for(int i=0;i<5;i++) {
        Palette q=a.choices[i];
        if((q.primary|q.second|q.background)>0xffffff || q.alpha>60) return;
    }
    appearance=a;
    debug("STYLE RESTORED");
}
void appearance_store(unsigned *p) {
    *p=0x31495a43; p[1]=crc32(&appearance,sizeof appearance);
    move_bytes(p+2,&appearance,sizeof appearance);
}

static unsigned readable(unsigned c) {
    return (((c>>16)*3+((c>>8)&255)*6+(c&255))<980)?blend(c,0xffffff,8):c;
}
void theme_apply(void) {
    Palette q=*current();
    colors.background=q.background;
    colors.primary=q.primary; colors.secondary=q.second;
    colors.fg=0xf1f4fb; colors.subtle=0xaab4c7;
    colors.panel=blend(0x15171e,DARK,5);
    colors.card=blend(0x2b2e38,DARK,4);
    colors.line=blend(0x474a54,DARK,4);
    colors.tint=blend(PANEL,ORANGE,4);
    colors.hot=readable(ORANGE);
    colors.alpha=q.alpha;
    refresh_wallpaper();
    dirty=true;
}
static void update(void) {
    theme_apply(); changed(); debug("STYLE CHANGED");
}
static void select_profile(unsigned index) {
    appearance.selected=index; field=digits=0;
    update();
}
void settings_tab(int n) {
    page=n; field=digits=0;
    if(n==4) debug("WALLPAPER");
    if(n==3) debug("ABOUT");
    if(n==2) debug("GAMES");
}
void settings_about(void) { open_app(SETTINGS); settings_tab(3); }
bool settings_cancel(void) {
    if(!digits) return false;
    digits=0; return true;
}

static unsigned *channel(int k) {
    Palette *q=current();
    return k==0?&q->primary:k==1?&q->second:&q->background;
}
static void transparency(int step) {
    int n=(int)current()->alpha+step;
    current()->alpha=n<0?0:n>60?60:n;
    update();
}
static void reset(void) {
    *current()=defaults[appearance.selected]; digits=0; update();
}
static void glass_mode(void) {
    appearance.glass=(appearance.glass+1)%3;
    changed(); debug("GLASS");
}
static void set_paper(bool personal) {
    if(personal && !photo_ready) return;
    volume.prefs &= ~(NO_GLOW|USER_PHOTO);
    if(personal) volume.prefs |= USER_PHOTO;
    changed();
    debug(personal?"WALLPAPER PHOTO":"WALLPAPER SYSTEM");
}
void settings_key(int k) {
    if(page==0 && digits) {
        if(k=='\b') { --digits; return; }
        if(k>='A' && k<='F') k+=32;
        if((k>='0' && k<='9') || (k>='a' && k<='f')) {
            typed[digits-1]=k;
            if(++digits==7) {
                unsigned value=0;
                for(int i=0;i<6;i++) value=value*16+(typed[i]>'9'?typed[i]-'a'+10:typed[i]-'0');
                *channel(field)=value; digits=0;
                update(); debug("CUSTOM COLOR");
            }
        }
        return;
    }
    if(k=='\t') { settings_tab((page+1)%5); return; }
    if(k>='1' && k<='5') { toggle(k-'1'); return; }
    if(k=='p') { settings_tab(4); return; }
    if(page==4) {
        if(k=='s' || k==LEFT) set_paper(false);
        if(k=='m' || k==RIGHT) set_paper(true);
    }
    if(page) return;
    if(k==RIGHT || k==LEFT) select_profile((appearance.selected+(k==LEFT?4:1))%5);
    if(k==DOWN || k==UP) field=(field+(k==DOWN?1:2))%3;
    if(k=='#' || k=='\n') digits=1;
    if(k=='-' || k=='=' || k=='+') transparency(k=='-'?-5:5);
    if(k=='r') reset();
    if(k=='g') glass_mode();
}
static const unsigned chips[]={0xffce32,0xfc354d,0xff802e,0xbba0ff,0x489cff,
    0x4fe5cb,0xe5f1ff,0x26334d,0x10111a,0x040507};
void settings_click(int x,int y) {
    if(x>=142 && x<338 && y>=258 && y<508) { settings_tab((y-258)/50); return; }
    if(page==1 && x>=355 && x<869 && y>=239 && y<524) { toggle((y-239)/57); return; }
    if(page==4 && y>=237 && y<470) {
        if(x>=357 && x<599) set_paper(false);
        if(x>=618 && x<860) set_paper(true);
    }
    if(page!=0) return;
    if(x>=359 && x<869 && y>=236 && y<324) select_profile((x-359)/102);
    if(x>=358 && x<861 && y>=345 && y<408) {
        int f=(x-358)/168;
        digits=field==f?1:0; field=f;
    }
    if(x>=363 && x<863 && y>=414 && y<452) {
        *channel(field)=chips[(x-363)/50]; digits=0; update();
    }
    if(x>=541 && x<=812 && y>=463 && y<501) {
        current()->alpha=((x-541)*60+135)/271; update();
    }
    if(x>=359 && x<691 && y>=508 && y<=552) glass_mode();
    if(x>=706 && x<866 && y>=508 && y<=552) reset();
}
static void personal(void) {
    const char labels[][14]={"Primária","Secundária","Fundo"};
    for(unsigned i=0;i<5;i++) {
        Palette t=appearance.choices[i];
        int x=359+i*102;
        box(x,236,94,61,8,i==appearance.selected?HOT:LINE);
        box(x+2,238,90,57,7,t.background);
        for(int j=0;j<77;j++) {
            int h=(j-37)*(j-37)/76;
            rect(x+8+j,266-h,1,3,t.primary);
            rect(x+8+j,268-h+j/5,1,3,t.second);
        }
        centered(x+47,302,i==appearance.selected?HOT:WHITE,theme_names[i]);
    }
    for(int i=0;i<3;i++) {
        int x=358+i*168;
        unsigned c=*channel(i);
        text(x+1,338,BODY,i==field?HOT:MUTED,labels[i]);
        box(x,361,158,42,6,field==i?HOT:LINE);
        box(x+1,362,156,40,6,CARD);
        box(x+10,370,24,24,5,c);
        char value[8]="#000000";
        for(int j=0;j<6;j++)
            value[j+1]=field==i && digits?(j<digits-1?typed[j]:'_'):"0123456789ABCDEF"[(c>>(20-j*4))&15];
        text(x+47,372,MONO,WHITE,value);
    }
    for(int i=0;i<10;i++) {
        box(365+i*50,416,36,33,8,LINE);
        box(366+i*50,417,34,31,7,chips[i]);
    }
    text(359,474,BODY,WHITE,"Transparência");
    unsigned a=colors.alpha,pos=541+a*271/60;
    box(541,481,271,6,3,LINE); rect(541,481,pos-541,6,HOT);
    box(pos-8,476,16,16,8,WHITE);
    number(827,474,a); text(848,474,BODY,MUTED,"%");
    button(359,509,332,42,appearance.glass==1?"Vidro desativado":appearance.glass==2?"Vidro com desfoque · CPU":"Vidro automático · simples");
    button(706,509,158,42,"Restaurar");
    text(359,568,BODY,MUTED,digits?"Digite seis dígitos hexadecimais. Esc cancela.":"Selecione uma cor. Enter edita o código HEX.");
}
static void about(void) {
    box(358,241,505,95,10,0x000000);
    text(378,254,TITLE,WHITE,"ZyOS");
    text(380,296,BODY,HOT,"Desenvolvido por CEZBYTE  /  Zybyte_retr0");
    const char items[][16]={"Nome","Desenvolvedor","Versão","Arquitetura","Inicialização","Vídeo"};
    for(int i=0;i<6;i++) {
        int y=360+i*38;
        rect(362,y-6,495,1,LINE);
        text(370,y,BODY,MUTED,items[i]);
        const char *v=i==0?"ZyOS":i==1?"CEZBYTE":i==2?"Core " VERSION:i==3?"x86-64":
                    i==4?(firmware?"UEFI / GOP":"BIOS / VBE"):"1024 x 768   ·   CPU";
        text(541,y,BODY,WHITE,v);
    }
}
static void wallpaper_settings(void) {
    bool enabled=!(volume.prefs&NO_GLOW);
    for(int i=0;i<2;i++) {
        int x=357+261*i;
        bool ready=!i || photo_ready;
        bool selected=enabled && personal_wallpaper()==i;
        box(x,237,242,174,10,selected?HOT:LINE);
        box(x+2,239,238,170,8,CARD);
        if(ready) {
            wallpaper_preview(x+9,246,i);
            button(x,423,242,43,i?"Minha imagem [M]":"Do sistema [S]");
        } else {
            centered(x+121,299,WHITE,"Sem imagem");
            centered(x+121,329,MUTED,"Importe pelo kit");
            centered(x+121,434,MUTED,"Minha imagem");
        }
    }
    text(358,486,BODY,HOT,!enabled?"Papel de parede desativado":
         personal_wallpaper()?"Em uso  /  Minha imagem":"Em uso  /  Do sistema");
    text(358,520,BODY,WHITE,"O fundo do sistema acompanha o tema.");
    text(358,548,BODY,WHITE,"Sua imagem mantém as cores originais.");
    text(358,581,BODY,MUTED,"Veja como importar uma foto no guia do kit.");
}
void settings_draw(void) {
    text(155,189,TITLE,WHITE,"ZyOS");
    text(156,222,BODY,MUTED,"CEZBYTE");
    for(int i=0;i<5;i++) {
        int y=258+i*50;
        if(i==page) { box(142,y,192,44,7,TINT); box(142,y+10,4,24,2,HOT); }
        text(160,y+12,BODY,i==page?WHITE:MUTED,tabs[i]);
    }
    text(151,566,BODY,disk_error?RED:MUTED,disk_error?"Erro no ZyFS":!mounted?"Modo RAM":pending?"Salvando...":"ZyFS atualizado");
    text(359,184,TITLE,WHITE,tabs[page]);
    if(page==0) personal();
    if(page==1) {
        const char options[][34]={"Grade na área de trabalho","Relógio na bandeja","Ícones do desktop","Papel de parede","Permitir tráfego de rede"};
        for(int i=0;i<5;i++) {
            int y=239+57*i;
            bool on=!(volume.prefs&(1u<<i));
            box(357,y,506,51,8,CARD);
            number(372,y+16,i+1); text(404,y+16,BODY,WHITE,options[i]);
            box(785,y+11,62,28,14,on?HOT:LINE);
            box(on?822:788,y+14,22,22,11,0x121316);
        }
        text(362,548,BODY,online()?MINT:MUTED,net_status());
    }
    if(page==2) {
        text(361,246,BODY,HOT,"Vídeo do Core");
        text(361,277,BODY,WHITE,"Framebuffer por CPU. Sem driver 3D.");
        text(361,314,BODY,MUTED,"Desative o vidro para reduzir o trabalho da CPU.");
        text(361,379,BODY,HOT,"Jogos no computador");
        text(361,413,BODY,WHITE,"Steam e Epic dependem do sistema do PC.");
        text(361,449,BODY,WHITE,"Consulte o guia de jogos no kit do ZyOS.");
        text(361,511,BODY,MUTED,"LoL e VALORANT exigem o Vanguard no Windows.");
    }
    if(page==3) about();
    if(page==4) wallpaper_settings();
}

void select_theme(unsigned i) { if(i<5) select_profile(i); }
