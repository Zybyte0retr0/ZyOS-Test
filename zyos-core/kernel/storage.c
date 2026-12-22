#include "core.h"

// ZyFS 1: volume IDE de 1 MiB, dois bancos alternados e commit por cabeçalho.
Volume volume;
Directory directory;
void touch_file(int i) {
    FileMeta *m=&directory.entries[i];
    if(!m->id) {
        m->id=++directory.next;
        m->created=rtc_stamp();
    }
    if(m->revision!=~0u) m->revision++;
    m->updated=rtc_stamp();
    changed();
}
bool mounted,pending,disk_error;
static unsigned generation,deadline;
static int slot;
enum { SECTORS=(sizeof(Volume)+511)/512, MAGIC=0x3153595a };
_Static_assert(SECTORS<128,"volume grande demais");
typedef struct { unsigned magic,gen,crc,check,padding[124]; } Header;

static inline void wr(uint16_t p,uint8_t x) {
    __asm__ volatile("outb %0,%1"::"a"(x),"Nd"(p));
}
static inline uint8_t rd(uint16_t p) {
    uint8_t x;
    __asm__ volatile("inb %1,%0":"=a"(x):"Nd"(p));
    return x;
}
static bool ready(bool data) {
    for(int i=0;i<4;i++) rd(0x3f6);
    // O PIT já está ativo durante a montagem. Além do prazo de dois segundos,
    // há também um limite absoluto se o dispositivo não responder.
    unsigned start=ticks;
    for(unsigned i=0;i<10000000 && ticks-start<200;i++) {
        uint8_t status=rd(0x1f7);
        if(!status || status==255) return false;
        if(status&128) continue;
        if(status&33) return false;
        if(((status&8)!=0)==data) return true;
    }
    debug("ATA TIMEOUT");
    return false;
}
static bool transfer(unsigned lba,void *ptr,bool write) {
    if(write && (!mounted || lba==0 || lba>=257)) return false;
    wr(0x1f6,0xe0);
    if(!ready(false)) return false;
    wr(0x1f2,1); wr(0x1f3,lba); wr(0x1f4,lba>>8); wr(0x1f5,0);
    wr(0x1f7,write?0x30:0x20);
    if(!ready(true)) return false;
    unsigned n=256;
    if(write) __asm__ volatile("cld; rep outsw":"+S"(ptr),"+c"(n):"d"(0x1f0):"memory");
    else __asm__ volatile("cld; rep insw":"+D"(ptr),"+c"(n):"d"(0x1f0):"memory");
    return ready(false);
}
static bool flush(void) {
    wr(0x1f7,0xe7);
    return ready(false);
}

unsigned crc32(const void *bytes,unsigned size) {
    const uint8_t *s=bytes;
    unsigned crc=~0u;
    while(size--) {
        crc^=*s++;
        for(int bit=0;bit<8;bit++) crc=(crc>>1)^((crc&1)?0xedb88320u:0);
    }
    return ~crc;
}

static bool valid(const Volume *v) {
    if(v->count<1 || v->count>MAX_FILES || v->files[0].binary) return false;
    for(int i=0;i<v->count;i++) {
        const File *f=&v->files[i];
        if(!*f->name || f->name[19] || f->binary>CAP+1) return false;
        if(!f->binary && f->data[CAP]) return false;
        for(int j=0;j<i;j++) if(equal(f->name,v->files[j].name)) return false;
    }
    return true;
}

// A identidade é estável mesmo ao compactar o vetor após uma exclusão.
// Os primeiros 96 bytes de padding continuam exclusivos dos temas da 0.4.
enum { META_OFFSET=24, META_MAGIC=0x31444d5a };
_Static_assert(112+8+sizeof(Directory)<=512,"metadados fora do cabeçalho");
static bool load_directory(Directory *d,const unsigned *p,const Volume *v) {
    if(!p[0]) {
        zero(d,sizeof *d);
        for(int i=0;i<v->count;i++) d->entries[i]=(FileMeta){.id=++d->next,.revision=1};
        return true;
    }
    if(p[0]!=META_MAGIC || p[1]!=crc32(p+2,sizeof *d)) return false;
    move_bytes(d,p+2,sizeof *d);
    if(d->next>=0xfffffffeu || d->entries[0].folder || d->entries[0].parent) return false;
    for(int i=0;i<v->count;i++) {
        FileMeta *m=&d->entries[i];
        if(!m->id || m->id>d->next || !m->revision || m->folder>1 ||
            (m->folder && (v->files[i].binary || *v->files[i].data))) return false;
        for(int j=0;j<i;j++) if(m->id==d->entries[j].id) return false;
        unsigned parent=m->parent;
        for(int n=0;parent;n++) {
            if(n>=v->count) return false;
            int j=0;
            while(j<v->count && d->entries[j].id!=parent) j++;
            if(j==v->count || !d->entries[j].folder) return false;
            parent=d->entries[j].parent;
        }
    }
    return true;
}

static bool body(int bank,void *ptr,bool write) {
    for(unsigned i=0;i<SECTORS;i++)
        if(!transfer(2+bank*128+i,(uint8_t *)ptr+512*i,write)) return false;
    return true;
}

static bool virtual_disk(void) {
    uint16_t data[256];
    wr(0x1f6,0xa0);
    for(int i=0;i<4;i++) rd(0x3f6);
    wr(0x1f7,0xec);
    if(!ready(true)) return false;
    for(int i=0;i<256;i++) __asm__ volatile("inw %w1,%0":"=a"(data[i]):"d"(0x1f0));
    // Modelo ATA "QEMU HARDDISK", setor de identificação privado e tamanho exato.
    return data[27]==0x5145 && data[28]==0x4d55 && data[60]==2048 && !data[61];
}

// Região de leitura opcional, fora dos dois bancos de dados e preferências.
// A gravação normal do ZyFS nunca alcança o setor 257.
uint8_t photo[PHOTO_H][PHOTO_W][3];
bool photo_ready;
_Static_assert(sizeof photo%512==0 && 258+sizeof photo/512<=2048,"foto fora do disco");
static void load_photo(void) {
    unsigned head[128];
    if(!transfer(257,head,false) || head[0]!=0x3157595a) return;
    if(head[1]!=PHOTO_W || head[2]!=PHOTO_H) { debug("PHOTO INVALID"); return; }
    for(unsigned i=0;i<sizeof photo/512;i++)
        if(!transfer(258+i,(uint8_t *)photo+512*i,false)) { debug("PHOTO INVALID"); return; }
    photo_ready=crc32(photo,sizeof photo)==head[3];
    debug(photo_ready?"PHOTO READY":"PHOTO INVALID");
}

void mount_fs(void) {
    Header h;
    if(!virtual_disk() || !transfer(0,&h,false) || h.magic!=MAGIC ||
       h.gen!=0x5a594f53 || h.crc!=2048 || h.check!=crc32(&h,12)) {
        debug("RAM ONLY"); return;
    }
    Volume *v=pages(13);
    if(!v) { disk_error=true; debug("ZYFS NO MEMORY"); return; }
    bool nonblank=false;
    for(int bank=0;bank<2;bank++) {
        if(!transfer(1+128*bank,&h,false)) { disk_error=true; break; }
        if(!h.magic && !h.gen && !h.crc && !h.check) continue;
        nonblank=true;
        if(h.magic!=MAGIC || h.check!=crc32(&h,12) || h.gen<=generation) continue;
        if(!body(bank,v,false)) { disk_error=true; break; }
        if(crc32(v,sizeof *v)!=h.crc || !valid(v)) continue;
        Directory candidate;
        if(!load_directory(&candidate,h.padding+META_OFFSET,v)) {
            debug("ZYFS METADATA INVALID"); continue;
        }
        move_bytes(&directory,&candidate,sizeof candidate);
        move_bytes(&volume,v,sizeof volume);
        appearance_load(h.padding);
        generation=h.gen; slot=bank;
    }
    release(v);
    volume.prefs &= ~0xfff00u;
    if(nonblank && !generation) disk_error=true;
    mounted=!disk_error;
    debug(disk_error?"ZYFS INVALID":generation?"ZYFS RESTORED":"ZYFS NEW");
    if(!generation) volume.prefs|=NO_GRID;
    if(mounted) load_photo();
    if(mounted && !generation) changed();
}

void changed(void) {
    if(mounted) { pending=true; deadline=ticks+80; }
}

bool sync_fs(void) {
    if(!pending) return true;
    Volume *v=pages(13);
    if(!v) { disk_error=true; return false; }
    move_bytes(v,&volume,sizeof volume);
    Header h={MAGIC,generation+1,crc32(v,sizeof *v),0,{0}};
    appearance_store(h.padding);
    unsigned *p=h.padding+META_OFFSET;
    p[0]=META_MAGIC;
    p[1]=crc32(&directory,sizeof directory);
    move_bytes(p+2,&directory,sizeof directory);
    h.check=crc32(&h,12);
    int target=slot^1;
    bool ok=h.gen && body(target,v,true) && flush() &&
        transfer(1+128*target,&h,true) && flush();
    release(v);
    if(ok) { slot=target; generation=h.gen; pending=false; }
    disk_error=!ok;
    invalidate();
    debug(ok?"ZYFS SAVED":"ZYFS ERROR");
    return ok;
}
void flush_task(void) {
    if(pending && !disk_error && !(volume.prefs&MANUAL_SAVE) && (int)(ticks-deadline)>=0) sync_fs();
}
