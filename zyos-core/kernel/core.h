#pragma once
#define WIDTH 1024
#define HEIGHT 768
#define VERSION "0.4.3"
void kernel(unsigned *fb, unsigned stride, int uefi) __attribute__((noreturn));
typedef unsigned char uint8_t;
typedef unsigned short uint16_t;
typedef unsigned int uint32_t;
typedef unsigned long long uintptr_t;
typedef _Bool bool;
enum { false, true };

enum { HOME, TERM, EDIT, FILES, INFO, SECURITY, TOOLS, CODE, SETTINGS, WEB, POWER, DESK };
enum { LEFT=128, RIGHT, UP, DOWN, F1, F2, F3, F4, F5, F6, F7, F8, F9, F10, SWITCH, RELEASE_ALT, SAVE, RUN, TAB_NEXT, STOP, SNAP_L, SNAP_R, DELETE_KEY,
       FIND_TEXT, GOTO_LINE, UNDO, REDO, LINE_START, LINE_END, CLOSE_WIN, MAX_WIN, NEW_DOC, REPLACE_TEXT, SELECT_ALL, REPLACEMENT };
typedef struct {
    unsigned primary,second,background,alpha;
} Palette;
typedef struct {
    unsigned selected,glass;
    Palette choices[5];
} Appearance;
extern Appearance appearance;
typedef struct {
    unsigned fg,subtle,primary,secondary,background,panel,card,line,tint,hot,alpha;
} Colors;
extern Colors colors;
#define WHITE colors.fg
#define MUTED colors.subtle
#define ORANGE colors.primary
#define DARK colors.background
#define PANEL colors.panel
#define CARD colors.card
#define LINE colors.line
#define HOT colors.hot
#define SECOND colors.secondary
#define TINT colors.tint
enum { MINT=0x65ff9a, RED=0xff555d, BLUE=0x65c8ff };
void theme_init(void);
void theme_apply(void);
void appearance_load(const unsigned *p);
void appearance_store(unsigned *p);
void settings_draw(void);
void settings_click(int x,int y);
void settings_key(int key);
bool settings_cancel(void);
void settings_tab(int tab);
void toggle(int which);
void settings_about(void);
void wallpaper(int y1,int y2);
void refresh_wallpaper(void);
enum { PHOTO_W=512, PHOTO_H=356 };
extern uint8_t photo[PHOTO_H][PHOTO_W][3];
extern bool photo_ready;
bool personal_wallpaper(void);
void wallpaper_preview(int x,int y,bool personal);
void symbol(int x,int y,int which);
void centered(int x,int y,unsigned c,const char *s);
unsigned blend(unsigned a,unsigned b,unsigned v);
enum { MONO, BODY, TITLE };
extern int app, mx, my;
extern bool dirty, firmware;
extern char clock_text[9], cpu[49];
extern volatile unsigned ticks;
void platform(void);
void debug(const char *s);
void input(void);
void time_read(void);
unsigned rtc_stamp(void);
void power(bool reboot);
extern void (*firmware_power)(bool reboot);
void init_ui(unsigned *fb, unsigned stride);
void draw(void);
void invalidate(void);
void init_apps(void);
void key(int ch);
void pointer(bool pressed);
void tick_ui(void);
void open_app(int which);
void app_enter(int which);
void app_key(int k);
void app_click(int x, int y);
void contents(int which);
void rect(int x,int y,int w,int h,unsigned color);
void box(int x,int y,int w,int h,int r,unsigned color);
void text(int x,int y,int font,unsigned color,const char *s);
void number(int x,int y,unsigned n);
void copy(char *dst, const char *src, unsigned size);
unsigned length(const char *s);

#define MAX_FILES 12
#define CAP 4095
typedef struct { char name[20]; unsigned binary; char data[CAP+1]; } File;
typedef struct {
    int count;
    unsigned prefs;
    File files[MAX_FILES];
} Volume;
extern Volume volume;
// Metadados opcionais dos arquivos no cabeçalho do próprio banco ZyFS.
typedef struct { unsigned id,revision,created,updated,parent,folder; } FileMeta;
typedef struct { unsigned next; FileMeta entries[MAX_FILES]; } Directory;
extern Directory directory;
void touch_file(int i);
void select_theme(unsigned i);
extern bool mounted,pending,disk_error;
void mount_fs(void);
bool sync_fs(void);
void changed(void);
void flush_task(void) __attribute__((visibility("hidden")));
int create(const char *name);
int find(const char *name);
bool equal(const char *a,const char *b);
unsigned crc32(const void *bytes,unsigned size);
void zero(void *p,unsigned n);
void move_bytes(void *dest,const void *src,unsigned n);
void *pages(unsigned n);
void release(void *p);
unsigned free_pages(void);
void schedule(void (*task)(void));
void dispatch(void);
unsigned jobs(void);
void decimal(char *dst,unsigned value);

void boot_panel(unsigned (*canvas)[WIDTH],int n,const char *label);
void boot_stage(int n,const char *label);
void button(int x,int y,int w,int h,const char *title);
extern int view_width,view_height;
bool cancel_prompt(void);
bool includes(const char *s,const char *key);
enum { NO_GRID=1, NO_CLOCK=2, NO_ICONS=4, NO_GLOW=8, NO_NET=16, USER_PHOTO=32, MANUAL_SAVE=64 };
void output(int tab,const char *s);
bool compile(int tab,const char *source);
void vm_init(void);
void cancel_vm(int tab);
int running(void);
bool busy(int tab);
void line(const char *s);
void console_exe(const File *file);
void web_init(void);
void browse(const char *address);
void web_key(int key);
void web_draw(void);
void web_click(int x,int y);
bool online(void);
const char *net_status(void);
void net_refresh(void);
void net_init(void);
void net_cancel(void);
bool http_get(const char *host);
void web_result(const char *page,bool error);
void security_key(int k);
void security_click(int x,int y);
void security_draw(void);
