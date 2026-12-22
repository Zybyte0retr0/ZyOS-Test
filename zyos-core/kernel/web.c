#include "core.h"

// Leitor de páginas, sem scripts, formulários, cookies ou sub-recursos.
typedef struct { char s[68]; unsigned color; bool title; } Row;
static Row rows[128];
static int total,first;
static char address[97];
static bool replace;
// Histórico e favorito vivem só nesta sessão, inclusive com o disco em RAM.
static char trail[6][97],favorite[97];
static int visits,current;
static bool revisit;
static bool prefix(const char *s,const char *word) {
    while(*word) if(*s++!=*word++) return false;
    return true;
}
static unsigned css(const char *p,unsigned fallback) {
    for(;*p;p++) if(prefix(p,"color:")) {
        p+=6;
        while(*p==' ') p++;
        if(*p++!='#') return fallback;
        unsigned value=0;
        for(int i=0;i<6;i++) {
            int c=*p++;
            if(c>='0' && c<='9') c-='0';
            else if((c|32)>='a' && (c|32)<='f') c=(c|32)-'a'+10;
            else return fallback;
            value=(value<<4)|c;
        }
        return value;
    }
    return fallback;
}
void web_result(const char *p,bool error) {
    zero(rows,sizeof rows); total=first=0;
    bool title=false,skip=false;
    unsigned color=error?RED:WHITE;
    int col=0;
    while(*p && total<128) {
        if(*p=='<') {
            char tag[128]; unsigned n=0;
            p++;
            while(*p && *p!='>') {
                int c=*p++;
                if(n<127) tag[n++]=c>='A'&&c<='Z'?c+32:c;
            }
            if(*p) p++;
            tag[n]=0;
            if(prefix(tag,"script") || prefix(tag,"style") || prefix(tag,"head")) skip=true;
            if(equal(tag,"/script") || equal(tag,"/style") || equal(tag,"/head")) skip=false;
            if(skip) continue;
            bool header=prefix(tag,"h1") || prefix(tag,"h2");
            if(header || tag[0]=='p' || prefix(tag,"div") || prefix(tag,"li") ||
               prefix(tag,"br") || tag[0]=='/') {
                if(col || prefix(tag,"br")) total++;
                col=0; title=header;
                color=css(tag,header?HOT:WHITE);
            }
            continue;
        }
        char c=*p++;
        if(skip) continue;
        if(c=='&' && prefix(p,"amp;")) { c='&'; p+=4; }
        else if(c=='&' && prefix(p,"lt;")) { c='<'; p+=3; }
        else if(c=='&' && prefix(p,"gt;")) { c='>'; p+=3; }
        if((uint8_t)c<=' ') {
            if(!col || rows[total].s[col-1]==' ') continue;
            c=' ';
        }
        int bytes=((uint8_t)c==195 && ((uint8_t)*p&192)==128)?2:1;
        if(col+bytes>(title?39:66)) { total++; col=0; if(total>=128) break; }
        Row *r=&rows[total];
        r->title=title; r->color=color;
        r->s[col++]=c;
        if(bytes==2) r->s[col++]=*p++;
    }
    if(col && total<128) total++;
    invalidate();
}

// Página interna, sem interpretar código da rede. Cada fase é construída
// a partir de uma sequência de jogadas reversíveis e tem solução.
static bool playing;
static unsigned board,stage,moves;
static unsigned cross(unsigned n) {
    unsigned b=1u<<n;
    return (b | (b<<3) | (b>>3) | (n%3?b>>1:0) | (n%3<2?b<<1:0))&511;
}
static void puzzle(unsigned level) {
    static const unsigned steps[]={16,257,42,341,201,181,329,127,354};
    stage=level%9;
    board=moves=0;
    for(int i=0;i<9;i++) if(steps[stage]&(1u<<i)) board^=cross(i);
}
static void play(unsigned cell) {
    if(!board || cell>=9) return;
    board^=cross(cell); moves++;
    if(!board) debug("PUZZLE SOLVED");
}
static void draw_puzzle(void) {
    text(190,284,TITLE,WHITE,"Circuito");
    text(190,337,BODY,MUTED,"Fase"); number(246,337,stage+1);
    text(302,337,BODY,MUTED,"Jogadas"); number(396,337,moves);
    text(190,386,BODY,board?HOT:MINT,board?"Apague todas as luzes.":"Circuito resolvido!");
    text(190,423,BODY,WHITE,"Cada toque inverte uma peça");
    text(190,450,BODY,WHITE,"e as vizinhas em cruz.");
    button(190,493,256,43,board?"Reiniciar  [R]":stage==8?"Jogar de novo  [Enter]":"Próxima fase  [Enter]");
    for(int i=0;i<9;i++) {
        int x=543+i%3*94,y=268+i/3*94;
        bool lit=(board>>i)&1;
        box(x,y,82,82,12,lit?HOT:LINE);
        box(x+2,y+2,78,78,10,lit?HOT:CARD);
        centered(x+41,y+31,lit?0x08090e:WHITE,(char[]){'1'+i,0});
    }
    text(153,580,BODY,MUTED,"Clique nas peças ou use 1 a 9. Início volta à página local.");
}

void browse(const char *name) {
    net_cancel();
    if(name!=address) copy(address,name,sizeof address);
    if(!revisit && (!visits || !equal(address,trail[current]))) {
        if(visits) visits=current+1;
        if(visits==6) {
            move_bytes(trail,trail+1,5*sizeof trail[0]);
            visits--;
        }
        current=visits++;
        copy(trail[current],address,sizeof address);
    }
    replace=true;
    playing=equal(address,"zyos://jogo");
    if(playing) { puzzle(0); debug("PUZZLE"); return; }
    if(prefix(address,"http://")) {
        if(!online()) { web_result(net_status(),true); debug("HTTP OFFLINE"); }
        else if(!http_get(address+7)) web_result("Use http://IPv4:porta/caminho",true);
        else web_result("Conectando...",false);
    } else {
        int id=find(address);
        if(id<0 || volume.files[id].binary) web_result("Arquivo ausente. Use index.html ou HTTP com IPv4.",true);
        else { web_result(volume.files[id].data,false); debug("HTML LOCAL"); }
    }
}
void web_init(void) {
    net_init();
    browse("index.html");
}
static void history_move(int step) {
    int i=current+step;
    if(i<0 || i>=visits) return;
    current=i; revisit=true;
    browse(trail[i]); revisit=false;
    debug(step<0?"WEB BACK":"WEB NEXT");
}
void web_key(int k) {
    if(k==LEFT || k==RIGHT) { history_move(k==LEFT?-1:1); return; }
    if(k==LINE_START) { browse("index.html"); return; }
    if(k==LINE_END && *favorite) { browse(favorite); return; }
    if(k==NEW_DOC) { copy(favorite,address,sizeof favorite); debug("WEB FAVORITE"); return; }
    if(playing) {
        if(k>='1' && k<='9') { play(k-'1'); return; }
        if(k=='r') { puzzle(stage); return; }
        if(k=='\n') { if(!board) puzzle(stage+1); return; }
        if(k<32 && k!='\b') return;
        playing=false; total=0;
    }
    if(k==UP && first) first--;
    if(k==DOWN && first+1<total) first++;
    if(k=='\n') browse(address);
    if(k=='\b' || (k>=32 && k<127)) {
        if(replace) address[0]=0;
        replace=false;
        unsigned n=length(address);
        if(k=='\b') { if(n) address[n-1]=0; }
        else if(n<sizeof address-1) { address[n]=k; address[n+1]=0; }
    }
}
void web_click(int x,int y) {
    if(playing && y>=268 && y<550) {
        if(x>=543 && x<825 && (x-543)%94<82 && (y-268)%94<82)
            play((x-543)/94+3*((y-268)/94));
        if(x>=190 && x<446 && y>=493 && y<536) puzzle(stage+!board);
        return;
    }
    if(y>=187 && y<=229 && x>=149 && x<235) {
        history_move(x<192?-1:1); return;
    }
    if(y>=187 && y<=229 && x>=585 && x<690) {
        if(x<628 || !*favorite) web_key(NEW_DOC);
        else web_key(LINE_END);
        return;
    }
    if(y<187 || y>229) return;
    if(x>=792) browse(address);
    else if(x<310) browse("index.html");
    else if(x>=694) browse("zyos://jogo");
    else { replace=true; if(playing) { playing=false; total=0; } }
}
void web_draw(void) {
    button(149,187,39,41,"<"); button(192,187,39,41,">");
    button(235,187,73,41,"Início");
    button(585,187,39,41,"+"); button(628,187,62,41,*favorite?"Fav":"Fixar");
    button(793,187,78,41,"Ir");
    button(694,187,89,41,"Jogar");
    box(313,187,267,41,6,replace?LINE:CARD);
    unsigned n=length(address);
    text(322,197,MONO,WHITE,address+(n>24?n-24:0));
    box(149,242,722,327,7,DARK);
    if(playing) { draw_puzzle(); return; }
    int y=255;
    for(int i=first;i<total;i++) {
        Row *r=&rows[i];
        int h=r->title?44:24;
        if(y+h>565) break;
        text(172,y,r->title?TITLE:MONO,r->color,r->s);
        y+=h;
    }
    text(151,582,BODY,MUTED,"Digite arquivo ou http://IPv4:porta/ e Enter. Setas para rolar.");
}
