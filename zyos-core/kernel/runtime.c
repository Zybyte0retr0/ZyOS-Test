#include "platform.h"

// Arena privada. O linker reserva a mesma região nos dois carregadores.
enum { BLOCKS=48, PAGE=4096 };
static unsigned char pool[BLOCKS][PAGE] __attribute__((aligned(PAGE)));
static unsigned char spans[BLOCKS];
static unsigned available=BLOCKS;

// A arena é parte da BSS. Não há páginas avulsas do firmware na lista livre.
bool arena_inside(uintptr_t start,uintptr_t bytes) {
    uintptr_t pos=(uintptr_t)pool;
    return pos>=start && bytes>=sizeof pool && pos-start<=bytes-sizeof pool;
}

bool arena_overlaps(uintptr_t start,uintptr_t bytes) {
    uintptr_t pos=(uintptr_t)pool;
    return bytes && (start<pos ? pos-start<bytes : start-pos<sizeof pool);
}

void zero(void *p,unsigned n) {
    unsigned char *d=p;
    while(n--) *d++=0;
}

void move_bytes(void *dest,const void *src,unsigned n) {
    unsigned char *d=dest;
    const unsigned char *s=src;
    if((uintptr_t)d>(uintptr_t)s) {
        while(n) { --n; d[n]=s[n]; }
    } else while(n--) *d++=*s++;
}

unsigned free_pages(void) { return available; }

void *pages(unsigned n) {
    if(!n || n>available) return 0;
    unsigned run=0;
    for(unsigned i=0;i<BLOCKS;i++) {
        run=spans[i]?0:run+1;
        if(run!=n) continue;
        unsigned start=i+1-n;
        spans[start]=n;
        for(unsigned j=start+1;j<=i;j++) spans[j]=255;
        available-=n;
        zero(pool[start],n*PAGE);
        return pool[start];
    }
    return 0;
}

void release(void *p) {
    uintptr_t offset=(uintptr_t)p-(uintptr_t)pool;
    if(offset>=sizeof pool || offset%PAGE) return;
    unsigned i=offset/PAGE,n=spans[i];
    if(!n || n>BLOCKS-i) return;
    available+=n;
    zero(spans+i,n);
}

void decimal(char *dst,unsigned value) {
    unsigned n=0;
    do { dst[n++]='0'+value%10; value/=10; } while(value);
    dst[n]=0;
    for(unsigned i=0;i<n/2;i++) {
        char tmp=dst[i]; dst[i]=dst[n-i-1]; dst[n-i-1]=tmp;
    }
}

// Rodízio cooperativo. Cada passo devolve o controle ao dispatcher.
static void (*tasks[8])(void);
static unsigned total;
void schedule(void (*task)(void)) {
    if(total<8) tasks[total++]=task;
}
unsigned jobs(void) { return total; }
void dispatch(void) {
    static unsigned next;
    for(unsigned i=0;i<total;i++) tasks[(next+i)%total]();
    if(total) next=(next+1)%total;
}
