#include "core.h"

bool firmware, dirty = true;
int app, mx = 850, my = 620;

unsigned length(const char *s) {
    unsigned n = 0;
    while (s[n]) ++n;
    return n;
}

void copy(char *dst, const char *src, unsigned size) {
    while (size > 1 && *src) {
        *dst++ = *src++;
        --size;
    }
    *dst = 0;
}

void kernel(unsigned *fb, unsigned stride, int uefi) {
    firmware = uefi;
    debug(uefi ? "UEFI" : "BIOS");
    platform();
    init_ui(fb, stride);
    volume.prefs=NO_GRID;
    theme_init();
    boot_stage(1,"Vídeo e entrada PS/2");
    mount_fs();
    boot_stage(2,mounted?"Volume ZyFS online":"Sessão em memória");
    theme_apply();
    init_apps();
    schedule(flush_task);
    vm_init();
    web_init();
    time_read();
    boot_stage(3,"Interface pronta");
    draw();
    debug("DESKTOP");
    unsigned last = ticks;
    for (;;) {
        input();
        dispatch();
        if (ticks - last >= 100) {
            time_read();
            last = ticks;
            tick_ui();
        }
        if (dirty) draw();
        __asm__ volatile("sti; hlt");
    }
}

// Normaliza as letras portuguesas usadas na interface e a entrada ASCII.
static unsigned fold(const char **p) {
    unsigned c=(uint8_t)*(*p)++;
    if(c==195 && **p) {
        c=(uint8_t)*(*p)++ | 32;
        if(c>=160 && c<=165) return 'a';
        if(c==167) return 'c';
        if(c>=168 && c<=171) return 'e';
        if(c>=172 && c<=175) return 'i';
        if(c>=178 && c<=182) return 'o';
        if(c>=185 && c<=188) return 'u';
    }
    return c>='A' && c<='Z'?c+32:c;
}

bool includes(const char *s,const char *key) {
    if(!*key) return true;
    while(*s) {
        const char *a=s,*b=key;
        while(*a && *b) {
            if(fold(&a)!=fold(&b)) break;
            if(!*b) return true;
        }
        fold(&s);
    }
    return false;
}
