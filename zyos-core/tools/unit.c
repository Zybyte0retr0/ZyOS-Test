// Verificação fora do convidado com saídas dos programas capturadas em memória.
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "core.h"

void invalidate(void) {}
bool dirty;
static char last[3][512],tag[64],message[128];
void copy(char *p,const char *s,unsigned n) { snprintf(p,n,"%s",s); }
bool equal(const char *a,const char *b) { return strcmp(a,b)==0; }
unsigned length(const char *s) { return strlen(s); }
void output(int tab,const char *s) { copy(last[tab],s,sizeof last[tab]); }
void line(const char *s) {
    if(strncmp(s,"ExitProcess",11)) copy(message,s,sizeof message);
    output(0,s);
}
void debug(const char *s) { copy(tag,s,sizeof tag); }

static void memory(void) {
    assert(free_pages()==48 && !pages(0) && !pages(49));
    char *a=pages(3);
    assert(a && !((uintptr_t)a%4096));
    a[10000]=1;
    release(a+4096);
    release(a+1);
    assert(free_pages()==45);
    void *b=pages(45);
    assert(b && !pages(1));
    release(a); release(a);
    assert(free_pages()==3 && pages(3)==a && !a[10000]);
    release(a); release(b);
    assert(free_pages()==48);
    puts("Páginas OK");
}

static void language(void) {
    vm_init();
    assert(compile(0,"while 1\na=a+1\nend"));
    assert(compile(1,"let x=1\ns=0\nwhile x<8\n if x%2=1\n s=s+x\n end\n x=x+1\nend\nprint s"));
    assert(compile(2,"print -(5+2)*6"));
    assert(!compile(1,"print 1") && running()==3 && free_pages()==42);
    for(int i=0;i<4;i++) dispatch();
    assert(equal(last[1],"16") && equal(last[2],"-42") && running()==1);
    cancel_vm(0);
    assert(!running() && free_pages()==48);
    assert(!compile(0,"if 1\nprint 2") && strstr(last[0],"falta end"));
    assert(compile(0,"x=0\nprint 2/x"));
    dispatch();
    assert(strstr(last[0],"Linha 2: divisao por zero"));
    assert(compile(2,"while 1\nend"));
    for(int i=0;i<1002;i++) dispatch();
    assert(!running() && strstr(last[2],"limite de execucao") && free_pages()==48);
    assert(compile(2,"print -2147483648 / -1"));
    dispatch();
    assert(equal(last[2],"-2147483648"));
    puts("Compilador, VM e escalonador OK");
}

static void executables(void) {
    static const unsigned char sample[]={
#include "ola.h"
    };
    File f={.binary=sizeof sample};
    memcpy(f.data,sample,sizeof sample);
    console_exe(&f);
    assert(equal(tag,"PE EXIT") && equal(message,"Ola do PE32+ no ZyOS!\n") && equal(last[0],"ExitProcess: 0"));
    for(unsigned i=0;i+3<f.binary;i++) if(!memcmp(f.data+i,"Ola",3)) f.data[i]='A';
    console_exe(&f);
    assert(equal(tag,"PE EXIT") && equal(message,"Ala do PE32+ no ZyOS!\n"));
    f.data[512]=0;
    console_exe(&f);
    assert(equal(tag,"PE REJECT"));
    memcpy(f.data,sample,sizeof sample);
    for(unsigned i=0;i+9<f.binary;i++) if(!memcmp(f.data+i,"WriteFile",9)) f.data[i]='X';
    console_exe(&f);
    assert(equal(tag,"PE REJECT"));
    memcpy(f.data,sample,sizeof sample);
    for(unsigned n=0;n<sizeof sample;n++) {
        f.binary=n;
        console_exe(&f);
        assert(equal(tag,"PE REJECT") && free_pages()==48);
    }
    puts("PE de console e rejeição de entradas incompatíveis OK");
}

int main(void) { memory(); language(); executables(); return 0; }
