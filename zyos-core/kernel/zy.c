// Zy: compilador de expressões por precedência e bytecode de pilha.
// O código compilado e a pilha pertencem à tarefa, sem ponteiros para o editor.
#include "core.h"
enum { PUSH=128, LOAD, STORE, PRINT, SAY, TEST, JUMP };
typedef struct { uint8_t op; uint16_t row; unsigned arg; } Instruction;
typedef struct {
    Instruction code[512];
    char strings[2048];
    unsigned vars[26],stack[64],pc,sp,size,steps,used;
} Machine;
_Static_assert(sizeof(Machine)<=8192,"limite de duas páginas");
static Machine *machines[3];

typedef struct {
    Machine *vm;
    const char *p,*error;
    unsigned row;
} Parser;

static char peek(Parser *c) {
    while(*c->p==' ' || *c->p=='\t' || *c->p=='\r') c->p++;
    return *c->p;
}
static bool word(Parser *c,const char *key) {
    peek(c);
    const char *s=c->p;
    while(*key) if(*s++!=*key++) return false;
    if(*s>='a' && *s<='z') return false;
    c->p=s;
    return true;
}
static void emit(Parser *c,int op,unsigned arg) {
    Machine *m=c->vm;
    if(m->size==512) { c->error="muitas instrucoes"; return; }
    m->code[m->size++]=(Instruction){op,c->row,arg};
}
static int priority(int ch) {
    if(ch=='<' || ch=='>' || ch=='=') return 1;
    if(ch=='+' || ch=='-') return 2;
    if(ch=='*' || ch=='/' || ch=='%') return 3;
    return 0;
}
static void expression(Parser *c,int level,int depth) {
    if(depth>20) { c->error="expressao muito profunda"; return; }
    char ch=peek(c);
    if(ch=='(') {
        c->p++; expression(c,1,depth+1);
        if(peek(c)!=')') { c->error="falta )"; return; }
        c->p++;
    } else if(ch=='-') {
        c->p++; emit(c,PUSH,0); expression(c,4,depth+1); emit(c,'-',0);
    } else if(ch>='a' && ch<='z') {
        c->p++; emit(c,LOAD,ch-'a');
    } else if(ch>='0' && ch<='9') {
        unsigned v=0;
        while(*c->p>='0' && *c->p<='9') v=v*10+(*c->p++-'0');
        emit(c,PUSH,v);
    } else { c->error="esperava numero ou variavel"; return; }
    while(!c->error && priority(peek(c))>=level) {
        int op=*c->p++;
        expression(c,priority(op)+1,depth+1);
        emit(c,op,0);
    }
}

static void parse(Parser *c) {
    struct Block { unsigned start,test; bool loop; } blocks[16];
    unsigned depth=0;
    Machine *m=c->vm;
    while(!c->error && peek(c)) {
        if(word(c,"print")) {
            if(peek(c)=='"') {
                c->p++;
                emit(c,SAY,m->used);
                while(*c->p && *c->p!='"' && *c->p!='\n') {
                    if(m->used>=sizeof m->strings-1) { c->error="texto longo"; return; }
                    m->strings[m->used++]=*c->p++;
                }
                if(*c->p!='"' || m->used>=sizeof m->strings) { c->error="texto invalido"; return; }
                c->p++; m->strings[m->used++]=0;
            } else { expression(c,1,0); emit(c,PRINT,0); }
        } else if(word(c,"while") || word(c,"if")) {
            if(depth==16) { c->error="muitos blocos"; return; }
            bool loop=c->p[-1]=='e';
            unsigned start=m->size;
            expression(c,1,0);
            blocks[depth++]=(struct Block){start,m->size,loop};
            emit(c,TEST,0);
        } else if(word(c,"end")) {
            if(!depth) { c->error="end sem bloco"; return; }
            struct Block b=blocks[--depth];
            if(b.loop) emit(c,JUMP,b.start);
            m->code[b.test].arg=m->size;
        } else if(peek(c)!='#' && peek(c)!='\n') {
            word(c,"let");
            int v=peek(c)-'a';
            if(v<0 || v>25) { c->error="variavel deve ser a..z"; return; }
            c->p++;
            if(peek(c)!='=') { c->error="falta ="; return; }
            c->p++; expression(c,1,0); emit(c,STORE,v);
        }
        if(c->error) return;
        if(peek(c)=='#') while(*c->p && *c->p!='\n') c->p++;
        if(*c->p && *c->p!='\n') { c->error="token inesperado"; return; }
        if(*c->p) { c->p++; c->row++; }
    }
    if(depth && !c->error) c->error="falta end";
}
static void error(int tab,unsigned row,const char *reason) {
    char buf[64]="Linha ";
    decimal(buf+6,row);
    unsigned n=length(buf);
    buf[n++]=':'; buf[n++]=' ';
    copy(buf+n,reason,sizeof buf-n);
    output(tab,buf);
    debug("ZY ERROR");
}
bool busy(int tab) { return machines[tab]!=0; }
int running(void) { return busy(0)+busy(1)+busy(2); }
static void finish(int tab) {
    release(machines[tab]); machines[tab]=0;
    invalidate();
}
void cancel_vm(int tab) {
    if(busy(tab)) { finish(tab); output(tab,"Interrompido."); debug("ZY STOP"); }
}
bool compile(int tab,const char *source) {
    if(busy(tab)) { output(tab,"Aba ocupada. Ctrl+C interrompe."); return false; }
    Machine *m=pages(2);
    if(!m) { output(tab,"Sem memoria."); return false; }
    Parser c={m,source,0,1};
    parse(&c);
    if(c.error) {
        error(tab,c.row,c.error);
        release(m);
        return false;
    }
    machines[tab]=m;
    output(tab,"[Zy] Bytecode compilado");
    debug("ZY COMPILED");
    return true;
}

static void step(int tab) {
    Machine *m=machines[tab];
    if(!m) return;
    for(int budget=0;budget<64;budget++) {
        if(m->pc>=m->size) {
            finish(tab); debug("ZY DONE"); return;
        }
        Instruction i=m->code[m->pc++];
        if(++m->steps>64000) {
            error(tab,i.row,"limite de execucao"); finish(tab); return;
        }
        // A pilha só recebe bytecode gerado pelo parser com profundidade limitada.
        unsigned *s=m->stack;
        if(i.op==PUSH) s[m->sp++]=i.arg;
        else if(i.op==LOAD) s[m->sp++]=m->vars[i.arg];
        else if(i.op==STORE) m->vars[i.arg]=s[--m->sp];
        else if(i.op==TEST) { if(!s[--m->sp]) m->pc=i.arg; }
        else if(i.op==JUMP) m->pc=i.arg;
        else if(i.op==SAY) output(tab,m->strings+i.arg);
        else if(i.op==PRINT) {
            char buf[12]; unsigned v=s[--m->sp];
            if((int)v<0) { buf[0]='-'; decimal(buf+1,0u-v); }
            else decimal(buf,v);
            output(tab,buf);
        } else {
            long b=(int)s[--m->sp],a=(int)s[--m->sp];
            if(!b && (i.op=='/' || i.op=='%')) {
                error(tab,i.row,"divisao por zero"); finish(tab); return;
            }
            switch(i.op) {
            case '+': a+=b; break;
            case '-': a-=b; break;
            case '*': a*=b; break;
            case '/': a/=b; break;
            case '%': a%=b; break;
            case '<': a=a<b; break;
            case '>': a=a>b; break;
            case '=': a=a==b; break;
            }
            s[m->sp++]=a;
        }
    }
}
static void step0(void) { step(0); }
static void step1(void) { step(1); }
static void step2(void) { step(2); }
void vm_init(void) { schedule(step0); schedule(step1); schedule(step2); }
