#include "core.h"

static inline void out(uint16_t port, uint8_t data) {
    __asm__ volatile("outb %0,%1" :: "a"(data),"Nd"(port));
}

static inline uint8_t in(uint16_t port) {
    uint8_t data;
    __asm__ volatile("inb %1,%0" : "=a"(data) : "Nd"(port));
    return data;
}

void debug(const char *s) {
    while (*s) out(0xe9, *s++);
    out(0xe9, '\n');
}

volatile unsigned ticks;
static struct gate {
    uint16_t low, cs;
    uint8_t ist, flags;
    uint16_t mid;
    uint32_t high, reserved;
} idt[256];

__attribute__((interrupt)) static void timer(void *frame) {
    (void)frame;
    ++ticks;
    out(0x20, 0x20);
}

static void pit(void) {
    uint16_t cs;
    __asm__ volatile("mov %%cs,%0" : "=r"(cs));
    uintptr_t address = (uintptr_t)timer;
    idt[32] = (struct gate){address,cs,0,0x8e,address>>16,address>>32,0};
    struct __attribute__((packed)) {
        uint16_t limit;
        void *base;
    } desc = {sizeof idt - 1, idt};
    __asm__ volatile("lidt %0" :: "m"(desc) : "memory");
    // PIC legado, somente IRQ0. Dispositivos PS/2 consultados a cada 10 ms.
    out(0x20,0x11); out(0xa0,0x11);
    out(0x21,32);   out(0xa1,40);
    out(0x21,4);    out(0xa1,2);
    out(0x21,1);    out(0xa1,1);
    out(0x21,0xfe); out(0xa1,0xff);
    out(0x43,0x36);
    out(0x40,11932 & 255);
    out(0x40,11932 >> 8);
}

static void send(uint16_t port, uint8_t value) {
    for (int i=0; i<50000 && (in(0x64)&2); i++) { }
    out(port,value);
}

static int read_byte(void) {
    for (int i=0; i<50000; i++)
        if (in(0x64)&1) return in(0x60);
    return -1;
}

char cpu[49], clock_text[]="00:00:00";
static int rtc(int reg) {
    out(0x70,reg);
    return in(0x71);
}

void time_read(void) {
    int mode=rtc(11);
    if (rtc(10)&128) return;
    for (int i=0; i<3; i++) {
        int n=rtc(4-2*i), pm=n&128;
        n &= 127;
        if (!(mode&4)) n=n/16*10+n%16;
        if (i==0 && !(mode&2)) n=n%12+(pm?12:0);
        clock_text[3*i]='0'+n/10;
        clock_text[3*i+1]='0'+n%10;
    }
}

void platform(void) {
    for (unsigned i=0; i<3; i++) {
        unsigned words[4];
        __asm__ volatile("cpuid" : "=a"(words[0]),"=b"(words[1]),"=c"(words[2]),"=d"(words[3])
                         : "a"(0x80000002u+i));
        for (int j=0; j<16; j++) cpu[16*i+j]=((char *)words)[j];
    }
    send(0x64,0xad); send(0x64,0xa7);
    for (int i=0; i<32 && (in(0x64)&1); i++) (void)in(0x60);
    send(0x64,0x60); send(0x60,0x44);
    send(0x64,0xae); send(0x64,0xa8);
    send(0x60,0xf4); read_byte();
    send(0x64,0xd4); send(0x60,0xf6); read_byte();
    send(0x64,0xd4); send(0x60,0xf4); read_byte();
    pit();
}

void (*firmware_power)(bool reboot);

void power(bool reboot) {
    if (firmware_power) {
        __asm__ volatile("cli");
        firmware_power(reboot);
        __asm__ volatile("sti");
    }
    if (reboot) {
        send(0x64,0xfe);
    } else {
        // Porta PM1a da máquina QEMU com SeaBIOS.
        __asm__ volatile("outw %%ax,%%dx" :: "a"(0x2000), "d"(0x604));
    }
}

static void keyboard(int scan) {
    static const char normal[]="\0\0331234567890-=\b\tqwertyuiop[]\n\0asdfghjkl;'\x60\0\\zxcvbnm,./\0*\0 ";
    static const char upper[]="\0\033!@#$%^&*()_+\b\tQWERTYUIOP{}\n\0ASDFGHJKL:\"~\0|ZXCVBNM<>?\0*\0 ";
    static bool shift, alt, ctrl;
    int code = scan&127;
    if (code==42 || code==54) shift=scan<128;
    if (code==56) { alt=scan<128; if(!alt) key(RELEASE_ALT); }
    if (code==29) ctrl=scan<128;
    if (scan>=128) return;
    int k=0;
    if (scan < (int)sizeof normal-1) k=shift?upper[scan]:normal[scan];
    if (scan>=59 && scan<=68) k=F1+scan-59;
    if (scan==87) k=RUN;
    if (scan==83) k=DELETE_KEY;
    if (scan==71) k=LINE_START;
    if (scan==79) k=LINE_END;
    if (scan==75) k=LEFT;
    if (scan==77) k=RIGHT;
    if (scan==72) k=UP;
    if (scan==80) k=DOWN;
    if (alt && k=='\t') k=SWITCH;
    if (ctrl && k=='s') k=SAVE;
    if (ctrl && k=='f') k=FIND_TEXT;
    if (ctrl && k=='g') k=GOTO_LINE;
    if (ctrl && k=='z') k=UNDO;
    if (ctrl && k=='y') k=REDO;
    if (ctrl && k=='c') k=STOP;
    if (ctrl && k=='\t') k=TAB_NEXT;
    if (alt && k==LEFT) k=SNAP_L;
    if (alt && k==RIGHT) k=SNAP_R;
    if (alt && k==F4) k=CLOSE_WIN;
    if (alt && k==UP) k=MAX_WIN;
    if (scan==91) k=F1;
    if (k) key(k);
}

static int clamp(int v,int max) {
    return v<0 ? 0 : v>=max ? max-1 : v;
}

static void mouse(int b) {
    static uint8_t packet[3], pos;
    if (!pos && !(b&8)) return;
    packet[pos++]=b;
    if (pos<3) return;
    pos=0;
    int flags=packet[0];
    if (flags&0xc0) return;
    mx=clamp(mx+packet[1]-((flags&16)?256:0),WIDTH);
    my=clamp(my-packet[2]+((flags&32)?256:0),HEIGHT);
    pointer(flags&1);
}

void input(void) {
    for (int i=0;i<64;i++) {
        int status=in(0x64);
        if (!(status&1)) break;
        int b=in(0x60);
        if (status&32) mouse(b);
        else keyboard(b);
    }
}
