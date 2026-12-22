// PE32+ de console. Os registradores contêm apenas inteiros e RVAs.
// Nenhum byte do convidado é chamado como função nativa.
#include "core.h"
static const uint8_t sample[]={
#include "ola.h"
};
static unsigned u16(const uint8_t *p) { return p[0]+(p[1]<<8); }
static unsigned u32(const uint8_t *p) { return u16(p)|(u16(p+2)<<16); }
static bool range(unsigned base,unsigned n,unsigned size) {
    return base<=size && n<=size-base;
}
static bool named(const uint8_t *map,unsigned size,unsigned pos,const char *name) {
    return range(pos,length(name)+1,size) && equal((const char *)map+pos,name);
}

static bool interpret(uint8_t *m,unsigned size,unsigned ip,unsigned imports) {
    if(!range(imports,40,size)) return false;
    unsigned dll=u32(m+imports+12),iat=u32(m+imports+16),table=u32(m+imports);
    if(!named(m,size,dll,"KERNEL32.dll") && !named(m,size,dll,"kernel32.dll")) return false;
    for(int i=20;i<40;i++) if(m[imports+i]) return false;
    if(!table) table=iat;
    if(!range(table,32,size) || !range(iat,32,size)) return false;
    unsigned api[3]={0},used=0;
    for(;used<4;used++) {
        unsigned name=u32(m+table+used*8);
        if(u32(m+table+used*8+4)) return false;
        if(!name) break;
        if(used==3 || !range(name,2,size)) return false;
        if(named(m,size,name+2,"GetStdHandle")) api[used]=1;
        else if(named(m,size,name+2,"WriteFile")) api[used]=2;
        else if(named(m,size,name+2,"ExitProcess")) api[used]=3;
        else return false;
    }
    unsigned cx=0,ax=0,dx=0,r8=0,r9=0,frame=0;
    uint8_t stack[128]={0};
    bool synchronous=false;
    for(int step=0;step<128 && range(ip,9,size);step++) {
        const uint8_t *p=m+ip;
        if(p[0]==0x90) ip++;
        else if(p[0]==0xb9) { cx=u32(p+1); ip+=5; }
        else if(u16(p)==0xb841) { r8=u32(p+2); ip+=6; }
        else if(u16(p)==0xc931) { cx=0; ip+=2; }
        else if((u32(p)&0xffffff)==0xec8348) {
            frame=p[3]; if(frame>128) return false; ip+=4;
        } else if((u32(p)&0xffffff)==0xc18948) { cx=ax; ip+=3; }
        else if((u32(p)&0xffffff)==0x158d48) { ip+=7; dx=ip+u32(p+3); }
        else if(u32(p)==0x244c8d4c) { r9=p[4]; ip+=5; }
        else if(u32(p)==0x2444c748 && p[4]==32 && !u32(p+5)) {
            synchronous=true; ip+=9;
        } else if(u16(p)==0x15ff) {
            ip+=6;
            unsigned slot=ip+u32(p+2)-iat;
            if(slot%8 || slot/8>=used) return false;
            switch(api[slot/8]) {
            case 1:
                if(cx!=0xfffffff5u) return false;
                ax=1;
                break;
            case 2: {
                if(cx!=1 || !synchronous || !range(r9,4,frame) || r9<40 ||
                   r8>512 || !range(dx,r8,size)) return false;
                char out[513]; int n=0;
                for(unsigned j=0;j<r8;j++) {
                    uint8_t c=m[dx+j];
                    if(c!='\r') out[n++]=(c>=32 && c<127)||c=='\n'?c:'?';
                }
                out[n]=0; line(out);
                move_bytes(stack+r9,&r8,4);
                ax=1; debug("PE WRITE");
                break;
            }
            case 3: {
                char result[28]="ExitProcess: ";
                decimal(result+13,cx); line(result);
                debug("PE EXIT"); return true;
            }
            default: return false;
            }
        } else return false;
    }
    return false;
}
static bool load(const uint8_t *file,unsigned n) {
    if(n<64 || u16(file)!=0x5a4d) return false;
    unsigned pos=u32(file+60);
    if(!range(pos,264,n)) return false;
    const uint8_t *pe=file+pos,*opt=pe+24;
    if(u32(pe)!=0x4550 || u16(pe+4)!=0x8664 || u16(pe+20)!=240 ||
       u16(opt)!=0x20b || u16(opt+68)!=3 || u32(opt+108)<2) return false;
    unsigned sections=u16(pe+6),size=u32(opt+56),entry=u32(opt+16);
    if(!size || size>32768 || !sections || sections>8 || !range(pos+264,40*sections,n)) return false;
    uint8_t *image=pages((size+4095)/4096);
    if(!image) return false;
    bool code=false,ok=false;
    for(unsigned i=0;i<sections;i++) {
        const uint8_t *s=opt+240+i*40;
        unsigned addr=u32(s+12),len=u32(s+16),src=u32(s+20);
        if(!range(addr,len,size) || !range(src,len,n)) goto done;
        move_bytes(image+addr,file+src,len);
        if((u32(s+36)&0x20000000) && entry>=addr && entry-addr<len) code=true;
    }
    if(code) ok=interpret(image,size,entry,u32(opt+120));
done:
    release(image);
    return ok;
}

void console_exe(const File *file) {
    if(!load(file?(const uint8_t *)file->data:sample,file?file->binary:sizeof sample)) {
        line("PE invalido ou recurso nao suportado."); debug("PE REJECT");
    }
}
