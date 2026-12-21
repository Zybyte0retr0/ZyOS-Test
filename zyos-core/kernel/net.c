// Virtio-net PCI legado. Apenas fila RX e TX, sem offload e sem interrupções.
#include "core.h"
typedef struct { uintptr_t addr; unsigned len; uint16_t flags,next; } Descriptor;
typedef struct {
    volatile Descriptor *desc;
    volatile uint16_t *avail,*used;
    uint16_t size,seen;
    uint8_t *buffers;
} Queue;
static Queue rx,tx;
static unsigned base;
static bool has_status,link_up;
static uint8_t mac[6];

static inline uint8_t r8(uint16_t port) {
    uint8_t x; __asm__ volatile("inb %1,%0":"=a"(x):"d"(port)); return x;
}
static inline uint16_t r16(uint16_t port) {
    uint16_t x; __asm__ volatile("inw %1,%0":"=a"(x):"d"(port)); return x;
}
static inline unsigned r32(uint16_t port) {
    unsigned x; __asm__ volatile("inl %1,%0":"=a"(x):"d"(port)); return x;
}
static inline void w8(uint16_t p,uint8_t v) { __asm__ volatile("outb %0,%1"::"a"(v),"d"(p)); }
static inline void w16(uint16_t p,uint16_t v) { __asm__ volatile("outw %0,%1"::"a"(v),"d"(p)); }
static inline void w32(uint16_t p,unsigned v) { __asm__ volatile("outl %0,%1"::"a"(v),"d"(p)); }
static void fence(void) { __asm__ volatile("mfence":::"memory"); }

static void submit(Queue *q,unsigned id,unsigned len,bool receive) {
    uint16_t n=q->avail[1];
    q->desc[id]=(Descriptor){(uintptr_t)(q->buffers+2048*id),len,receive?2:0,0};
    q->avail[2+n%q->size]=id;
    fence(); q->avail[1]=n+1; fence();
    w16(base+16,receive?0:1);
}

static bool setup(Queue *q,int index) {
    w16(base+14,index);
    q->size=r16(base+12);
    if(q->size>1024 || q->size<8) return false;
    unsigned queue_pages=(18*q->size+6+4095)/4096+(8*q->size+6+4095)/4096;
    uint8_t *area=pages(queue_pages);
    q->buffers=pages(4);
    q->desc=(Descriptor *)area;
    if(!area || !q->buffers || ((uintptr_t)area&4095)) return false;
    unsigned off=16*q->size;
    q->avail=(uint16_t *)(area+off);
    q->used=(uint16_t *)(area+((off+6+q->size*2+4095)&~4095u));
    q->avail[0]=1;
    w32(base+8,(uintptr_t)area>>12);
    return true;
}
bool online(void) { return base && link_up && !(volume.prefs&NO_NET); }
const char *net_status(void) {
    if(!base) return "Offline / sem placa virtio-net";
    if(volume.prefs&NO_NET) return "Offline / desativada em F9";
    if(!link_up) return "Offline / cabo virtual desconectado";
    return has_status?"Link ativo / 10.0.2.15":"Link sem indicador / 10.0.2.15";
}
static void nic(void) {
    for(unsigned i=0;i<32;i++) {
        unsigned pci=0x80000000u|(i<<11);
        w32(0xcf8,pci);
        if(r32(0xcfc)!=0x10001af4) continue;
        w32(0xcf8,pci+16);
        unsigned bar=r32(0xcfc);
        if(!(bar&1) || bar<4 || bar>65500) continue;
        w32(0xcf8,pci+4); w16(0xcfc,r16(0xcfc)|5);
        base=bar&~3u;
        w8(base+18,0); w8(base+18,1); w8(base+18,3);
        unsigned features=r32(base);
        if(!(features&32)) break;
        has_status=(features&(1u<<16))!=0;
        w32(base+4,features&(32|(1u<<16)));
        for(int k=0;k<6;k++) mac[k]=r8(base+20+k);
        if(!setup(&rx,0) || !setup(&tx,1)) break;
        w8(base+18,7);
        for(unsigned k=0;k<8;k++) submit(&rx,k,2048,true);
        debug("VIRTIO READY");
        return;
    }
    if(base) {
        w8(base+18,0); base=0;
        release((void *)rx.desc); release(rx.buffers);
        release((void *)tx.desc); release(tx.buffers);
    }
}
static void send_frame(const uint8_t *p,unsigned len) {
    uint16_t n=tx.avail[1];
    if((uint16_t)(n-tx.used[1])>=8 || len>1500) return;
    // Fila TX consumida em ordem pelo virtio-net do QEMU.
    unsigned id=n%8;
    uint8_t *b=tx.buffers+2048*id;
    zero(b,70); move_bytes(b+10,p,len);
    submit(&tx,id,10+(len<60?60:len),false);
}

static unsigned get16(const uint8_t *p) { return (p[0]<<8)|p[1]; }
static unsigned get32(const uint8_t *p) { return (get16(p)<<16)|get16(p+2); }
static void put16(uint8_t *p,unsigned n) { p[0]=n>>8; p[1]=n; }
static void put32(uint8_t *p,unsigned n) { put16(p,n>>16); put16(p+2,n); }
static unsigned checksum(const uint8_t *p,unsigned len,unsigned sum) {
    while(len>=2) { sum+=get16(p); len-=2; p+=2; }
    if(len) sum+=*p<<8;
    while(sum>>16) sum=(sum&65535)+(sum>>16);
    return (~sum)&65535;
}
#define OUR_IP 0x0a00020fu
#define GATEWAY 0x0a000202u
enum { IDLE, ARP, SYN, RESPONSE, CLOSING };
static unsigned state,peer,route,seq,ack,srcport,dstport,timeout,received,request_len;
static uint8_t next_mac[6];
static char request[288],response[8192];

static void arp(const uint8_t *dest,unsigned target,bool reply) {
    uint8_t f[60]={0};
    for(int i=0;i<6;i++) {
        f[i]=dest?dest[i]:255; f[6+i]=f[22+i]=mac[i];
        if(dest) f[32+i]=dest[i];
    }
    put16(f+12,0x806); put16(f+14,1); put16(f+16,0x800);
    f[18]=6; f[19]=4; f[21]=reply?2:1;
    put32(f+28,OUR_IP); put32(f+38,target);
    send_frame(f,42);
}
static unsigned pseudo(unsigned len) {
    return (OUR_IP>>16)+(OUR_IP&65535)+(peer>>16)+(peer&65535)+6+len;
}
static void tcp(unsigned flags,bool data) {
    uint8_t f[400]={0},*ip=f+14,*t=ip+20;
    unsigned n=20+(data?request_len:0);
    move_bytes(f,next_mac,6); move_bytes(f+6,mac,6); put16(f+12,0x800);
    ip[0]=0x45; ip[8]=64; ip[9]=6;
    put16(ip+2,n+20); put32(ip+12,OUR_IP); put32(ip+16,peer);
    put16(ip+10,checksum(ip,20,0));
    put16(t,srcport); put16(t+2,dstport);
    put32(t+4,seq); put32(t+8,ack);
    t[12]=0x50; t[13]=flags; put16(t+14,8192);
    if(data) move_bytes(t+20,request,request_len);
    put16(t+16,checksum(t,n,pseudo(n)));
    send_frame(f,n+34);
    seq+=(data?request_len:0)+((flags&3)?1:0);
}

static void fail(const char *reason) {
    state=IDLE; web_result(reason,true); debug("HTTP ERROR");
}
static void deliver(void) {
    response[received]=0;
    if(received<12 || response[9]!='2') { fail("Resposta HTTP sem sucesso."); return; }
    for(unsigned i=0;i+4<=received;i++) {
        if(get32((uint8_t *)response+i)==0x0d0a0d0a) {
            web_result(response+i+4,false); debug("HTTP OK"); return;
        }
    }
    fail("Cabecalho HTTP invalido.");
}

static void receive(const uint8_t *f,unsigned size) {
    if(size<42) return;
    if(get16(f+12)==0x806 && get32(f+38)==OUR_IP) {
        if(get16(f+20)==1) arp(f+22,get32(f+28),true);
        if(state==ARP && get16(f+20)==2 && get32(f+28)==route) {
            move_bytes(next_mac,f+22,6); state=SYN; tcp(2,false);
        }
        return;
    }
    if(state<SYN || get16(f+12)!=0x800 || size<54) return;
    const uint8_t *ip=f+14,*t=ip+20;
    unsigned total=get16(ip+2);
    if(ip[0]!=0x45 || ip[9]!=6 || (get16(ip+6)&0x3fff) ||
       get32(ip+12)!=peer || get32(ip+16)!=OUR_IP || total<40 || total+14>size ||
       checksum(ip,20,0) || get16(t)!=dstport || get16(t+2)!=srcport ||
       checksum(t,total-20,pseudo(total-20))) return;
    unsigned h=(t[12]>>4)*4,flags=t[13];
    if(h<20 || h+20>total) return;
    if(flags&4) { if(state==CLOSING) state=IDLE; else fail("Conexao recusada."); return; }
    if(!(flags&16) || get32(t+8)!=seq) return;
    if(state==SYN) {
        if(!(flags&2)) return;
        ack=get32(t+4)+1;
        tcp(16,false); tcp(24,true); state=RESPONSE;
        return;
    }
    if(state==CLOSING) { state=IDLE; return; }
    if(get32(t+4)!=ack) { tcp(16,false); return; }
    unsigned payload=total-20-h;
    if(received+payload>=sizeof response) { tcp(20,false); fail("Resposta excede 8191 bytes."); return; }
    move_bytes(response+received,t+h,payload);
    received+=payload; ack+=payload;
    if(flags&1) {
        ack++; tcp(17,false); state=CLOSING; deliver();
    } else if(payload) tcp(16,false);
}

void net_refresh(void) {
    link_up=base && (!has_status || (r16(base+26)&1));
    if(!online()) {
        if(state!=IDLE && state!=CLOSING) fail(net_status());
        state=IDLE;
    }
    debug(!base?"NET ABSENT":(volume.prefs&NO_NET)?"NET DISABLED":
          !link_up?"NET DOWN":has_status?"NET LINK":"NET UNKNOWN");
    invalidate();
}
static void network_task(void) {
    static unsigned next_poll;
    if(has_status && (int)(ticks-next_poll)>=0) {
        next_poll=ticks+10;
        if(link_up!=(bool)(r16(base+26)&1)) net_refresh();
    }
    for(int i=0;i<8 && rx.seen!=rx.used[1];i++) {
        fence();
        volatile unsigned *item=(volatile unsigned *)(rx.used+2+4*(rx.seen%rx.size));
        unsigned id=item[0],n=item[1];
        rx.seen++;
        if(id>=8) continue;
        if(online() && n>=10 && n<=2048) receive(rx.buffers+2048*id+10,n-10);
        submit(&rx,id,2048,true);
    }
    if(state && (int)(ticks-timeout)>=0) {
        if(state==CLOSING) state=IDLE;
        else fail("Tempo esgotado.");
    }
}
void net_init(void) {
    nic();
    net_refresh();
    if(base) schedule(network_task);
}
void net_cancel(void) {
    if(state==RESPONSE) tcp(20,false);
    state=IDLE;
}
static int digits(const char **p) {
    int v=0;
    if(**p<'0' || **p>'9') return -1;
    while(**p>='0' && **p<='9') {
        v=v*10+*(*p)++-'0';
        if(v>65535) return -1;
    }
    return v;
}
bool http_get(const char *host) {
    const char *p=host;
    if(!online() || length(host)>96) return false;
    peer=0;
    for(int i=0;i<4;i++) {
        int v=digits(&p);
        if(v<0 || v>255 || (i<3 && *p++!='.')) return false;
        peer=(peer<<8)|v;
    }
    dstport=80;
    if(*p==':') {
        p++; int port=digits(&p);
        if(port<1) return false;
        dstport=port;
    }
    if(*p && *p!='/') return false;
    for(const char *q=host;*q;q++) if(*q<=32 || *q>126) return false;
    copy(request,"GET ",5);
    copy(request+4,*p?p:"/",98);
    copy(request+length(request)," HTTP/1.0\r\nHost: ",24);
    copy(request+length(request),host,p-host+1);
    copy(request+length(request),"\r\nConnection: close\r\n\r\n",32);
    request_len=length(request);
    route=(peer>>8)==(OUR_IP>>8)?peer:GATEWAY;
    srcport=49000+ticks%15000; seq=100000+ticks*113; ack=received=0;
    timeout=ticks+750;
    state=ARP;
    arp(0,route,false);
    return true;
}
