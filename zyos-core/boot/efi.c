// Entrada PE32+ do ZyOS. Somente os campos usados da ABI UEFI x64.
#include "platform.h"
#define EFI __attribute__((ms_abi))
typedef unsigned long long Word;
typedef Word (EFI *Service)(void);
#define ERROR(n) ((1ull<<63) | (n))

// A imagem usa endereçamento relativo a RIP. Bloco de realocação vazio.
__attribute__((section(".reloc"),used))
static const unsigned relocations[] = {0x1000,12,0};

typedef struct {
    unsigned version, width, height, format;
    unsigned masks[4], stride;
} VideoInfo;

typedef struct {
    unsigned count, current;
    VideoInfo *info;
    Word info_size;
    unsigned *base;
    Word bytes;
} VideoMode;

typedef struct Graphics {
    Word (EFI *query)(struct Graphics *, unsigned, Word *, VideoInfo **);
    Word (EFI *set)(struct Graphics *, unsigned);
    Service blit;
    VideoMode *mode;
} Graphics;

typedef struct {
    Word header[3];
    Service before_map[4];
    Word (EFI *memory_map)(Word *, void *, Word *, Word *, unsigned *);
    Service allocate_pool;
    Word (EFI *release)(void *);
    Service before_exit[19];
    Word (EFI *exit_boot)(void *, Word);
    Service before_watchdog[2];
    Word (EFI *watchdog)(Word, Word, Word, void *);
    Service before_locate[7];
    Word (EFI *locate)(const void *, void *, Graphics **);
} Boot;

typedef struct {
    Word header[3];
    Service before_reset[10];
    void (EFI *reset)(unsigned, Word, Word, void *);
} Runtime;

typedef struct {
    Word header_and_consoles[11];
    Runtime *runtime;
    Boot *boot;
} System;

_Static_assert(__builtin_offsetof(Boot,locate)==320,"UEFI LocateProtocol");
_Static_assert(__builtin_offsetof(Boot,exit_boot)==232,"UEFI ExitBootServices");
static Runtime *runtime;
static Word map[16384];

static void reset(bool reboot) {
    runtime->reset(reboot ? 0 : 2, 0, 0, 0);
}

// O firmware carrega o PE e reserva seu espaço (EfiLoaderCode/Data).
// A arena estática precisa estar integralmente contida em um desses descritores.
static bool safe_arena(Word size,Word step) {
    if(step<40 || step%8 || size>sizeof map || size%step) return false;
    for(Word off=0;off<size;off+=step) {
        const Word *entry=map+off/8;
        unsigned type=(unsigned)entry[0];
        Word pages=entry[3];
        if((type==1 || type==2) && pages<(1ull<<52) &&
           arena_inside(entry[1],pages<<12)) return true;
    }
    return false;
}

Word EFI start_efi(void *image, System *system) {
    static const unsigned gop_id[]={0x9042a9de,0x4a3823dc,0xde7afb96,0x6a5180d0};
    serial_init();
    debug("LOADER UEFI");
    Boot *bs=system->boot;
    Graphics *gop;
    Word status=bs->locate(gop_id,0,&gop);
    if(status) { debug("PANIC UEFI GOP"); return status; }
    runtime=system->runtime;
    firmware_power=reset;
    bs->watchdog(0,0,0,0);
    for(unsigned i=0;i<gop->mode->count;i++) {
        Word size;
        VideoInfo *info;
        if(gop->query(gop,i,&size,&info)) continue;
        bool ok=size>=sizeof *info && info->width==WIDTH &&
                info->height==HEIGHT && info->format==1;
        bs->release(info);
        if(!ok || gop->set(gop,i)) continue;
        unsigned *fb=gop->mode->base;
        const VideoInfo *actual=gop->mode->info;
        if(!fb || !actual || actual->width!=WIDTH || actual->height!=HEIGHT ||
           actual->format!=1) continue;
        unsigned stride=actual->stride;
        Word bytes=(Word)stride*HEIGHT*4;
        if(stride<WIDTH || bytes>gop->mode->bytes || bytes>0xffffffffu ||
           (Word)fb+bytes<(Word)fb || arena_overlaps((Word)fb,bytes)) continue;
        unsigned retries=3;
        do {
            Word key, step;
            unsigned version;
            size=sizeof map;
            status=bs->memory_map(&size,map,&key,&step,&version);
            if(status) { debug("PANIC UEFI GET MAP"); return status; }
            if(!safe_arena(size,step)) {
                debug("PANIC UEFI ARENA");
                return ERROR(9);
            }
            status=bs->exit_boot(image,key);
        } while(status==ERROR(2) && --retries);
        if(status) { debug("PANIC UEFI EXIT BOOT"); return status; }
        __asm__ volatile("cli; cld");
        kernel(fb,stride,1);
    }
    debug("PANIC UEFI VIDEO 1024x768 BGRX");
    return ERROR(3);
}
