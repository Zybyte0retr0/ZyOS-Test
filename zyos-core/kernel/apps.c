#include "core.h"

#define files volume.files
#define count volume.count
enum { COLS=68, ROWS=25 };
typedef struct {
    char rows[ROWS][COLS+1],cmd[COLS-1],recall[12][COLS-1];
    int used,back;
} Tab;
static Tab tabs[3];
static int tab,selected,inspected,scroll,filter;
static int doc[2],caret[2],deleting=-1;
static bool want_reboot;
#define meta directory.entries
static unsigned cwd,clipboard;
static char query[20],rename_to[20];
static int prompt;
static const char *message;
static void new_file(bool code);
static int by_id(unsigned id) {
    for(int i=0;i<count;i++) if(meta[i].id==id) return i;
    return -1;
}
static void location(unsigned id) { cwd=id; selected=filter=prompt=0; query[0]=0; message=0; }
static int previous(const char *s,int i) {
    if(i>0) i--;
    if(i && ((unsigned char)s[i]&192)==128 && (unsigned char)s[i-1]==195) i--;
    return i;
}
static int next_char(const char *s,int i) {
    return i+1+((unsigned char)s[i]==195 && ((unsigned char)s[i+1]&192)==128);
}
static bool printable(int k) { return (k>=32 && k<127) || (k>=448 && k<=511); }
static void append_key(char *s,int limit,int k) {
    int n=length(s);
    if(k=='\b') s[previous(s,n)]=0;
    if(!printable(k) || n+1+(k>255)>=limit) return;
    if(k>255) { s[n++]=(char)195; k-=320; }
    s[n++]=(char)k; s[n]=0;
}

// Um registro compacto por alteração. O histórico acompanha o arquivo,
// inclusive quando Notas e Código mostram o mesmo conteúdo.
typedef struct { uint16_t pos,ch; bool inserted; } Change;
typedef struct { Change events[48]; unsigned done,total; } History;
static History history[MAX_FILES];
typedef struct { char term[28],replacement[28]; int mode,match; bool failed; } Search;
static Search searches[2];
static const char commands[][12]={"ajuda","ls","cat","editar","code","run","hex","exe","web",
    "eco","hora","cpu","limpar","arquivos","seguranca","system","config","salvar","tarefas","energia","rede","help","clear","pwd","cd","mkdir","touch","echo","date",
    "version","sysinfo","theme","reboot","shutdown","mv","autosave",""};

bool equal(const char *a,const char *b) {
    while(*a && *a==*b) { a++; b++; }
    return *a==*b;
}
static bool ends(const char *s,const char *suffix) {
    unsigned n=length(s),m=length(suffix);
    return n>=m && equal(s+n-m,suffix);
}
void output(int n,const char *s) {
    Tab *t=&tabs[n];
    do {
        move_bytes(t->rows,t->rows+1,(ROWS-1)*(COLS+1));
        int i=0;
        while(*s && *s!='\n' && i<COLS) t->rows[ROWS-1][i++]=*s++;
        t->rows[ROWS-1][i]=0;
        if(*s=='\n') s++;
    } while(*s);
    invalidate();
}
void line(const char *s) { output(tab,s); }
int find(const char *name) {
    for(int i=0;i<count;i++) if(equal(files[i].name,name)) return i;
    return -1;
}
static bool valid_name(const char *name) {
    if(!*name || length(name)>=20 || equal(name,".") || equal(name,"..") || *name==' ') return false;
    for(const unsigned char *p=(const unsigned char *)name;*p;p++) {
        if(*p==195 && p[1]>=128 && p[1]<=191) { p++; continue; }
        if(!((*p>='a' && *p<='z') || (*p>='A' && *p<='Z') ||
             (*p>='0' && *p<='9') || *p=='.' || *p=='-' || *p=='_' || *p==' ')) return false;
    }
    return true;
}
static bool protected(int id) {
    return id<=0 || equal(files[id].name,"demo.zy") || equal(files[id].name,"index.html") ||
           equal(files[id].name,"guia.txt");
}
static bool rename_file(int i,const char *name) {
    if(protected(i) || !valid_name(name) || find(name)>=0) return false;
    copy(files[i].name,name,20);
    touch_file(i); debug("ZYFS RENAME"); return true;
}
int create(const char *name) {
    if(count>=MAX_FILES || !valid_name(name) || find(name)>=0) return -1;
    int id=count++;
    copy(files[id].name,name,20);
    meta[id]=(FileMeta){.parent=cwd};
    touch_file(id);
    return id;
}
static void pwd(void) {
    int chain[MAX_FILES],n=0;
    for(int i=by_id(cwd);i>=0 && n<MAX_FILES;i=by_id(meta[i].parent)) chain[n++]=i;
    char path[1+MAX_FILES*20+1]="/";
    while(n) {
        copy(path+length(path),files[chain[--n]].name,20);
        if(n) copy(path+length(path),"/",2);
    }
    line(path);
}
static void print_date(void) {
    unsigned d=rtc_stamp();
    if(!d) { line("RTC indisponivel."); return; }
    char date[]="2000-00-00 ";
    unsigned parts[3]={d>>26,(d>>22)&15,(d>>17)&31};
    for(int j=0;j<3;j++) {
        date[2+3*j]+=parts[j]/10; date[3+3*j]+=parts[j]%10;
    }
    line(date); line(clock_text);
}
static void seed(const char *name,const char *body) {
    int id=create(name);
    if(id>=0) copy(files[id].data,body,CAP+1);
}
void init_apps(void) {
    if(!count) seed("notas.txt","");
    seed("demo.zy","# Zy / meu primeiro programa\nprint \"Quadrados\"\ni = 1\nwhile i < 6\n  print i * i\n  i = i + 1\nend\n");
    seed("index.html","<h1>ZyOS Web</h1><p style=\"color:#65ff9a\">Pagina local / pronta para editar</p>"
         "<p>Abra index.html no editor, altere o texto e pressione F11.</p><h2>Atalhos</h2>"
         "<p>F1 Iniciar | F2 Terminal | F8 Codigo | F9 Configuracoes</p>");
    seed("guia.txt","ZyOS Core " VERSION "\nF8 Codigo / F11 executar / Ctrl+S salvar\n"
         "Ctrl+F buscar / Ctrl+G linha / Ctrl+Z desfazer / Ctrl+Y refazer\n"
         "F2 Terminal / Ctrl+Tab muda a aba / Ctrl+C interrompe\n"
         "F3 Notas / F4 Arquivos / F5 System / F6 Seguranca / F7 Toolkit\n"
         "F9 Configuracoes / F10 Energia / Alt+seta encaixa\n"
         "Use o comando ajuda para aprender mais.\n");
    int id=find("demo.zy");
    doc[1]=id>=0 && !files[id].binary?id:0;
    caret[0]=length(files[0].data);
    for(int i=0;i<3;i++) {
        output(i,"ZyOS // Terminal " VERSION);
        output(i,"F8 codigo  |  F11 executar  |  ajuda");
    }
}
void app_enter(int which) {
    if(which==TOOLS) { inspected=doc[0]; scroll=0; }
    if(which==POWER) want_reboot=false;
    if(which==SETTINGS) settings_tab(0);
    if(which==FILES) { location(cwd); deleting=-1; }
}
static void edit(int id,int code) {
    if(id<0 || id>=count) { line("Nome invalido ou limite de arquivos."); return; }
    if(meta[id].folder) { open_app(FILES); location(meta[id].id); return; }
    if(files[id].binary) { open_app(TOOLS); inspected=id; return; }
    doc[code]=id;
    zero(searches+code,sizeof(Search));
    caret[code]=length(files[id].data);
    open_app(code?CODE:EDIT);
}
static void launch(int id) {
    if(id<0 || meta[id].folder) { line("Selecione um arquivo."); return; }
    File *f=&files[id];
    if(f->binary) { open_app(TERM); console_exe(f); }
    else if(ends(f->name,".html")) { open_app(WEB); browse(f->name); }
    else { open_app(TERM); compile(tab,f->data); }
}
static void run(void) {
    Tab *t=&tabs[tab];
    char *cmd=t->cmd;
    if(!*cmd) return;
    char echo[COLS+1]="> ";
    copy(echo+2,cmd,sizeof echo-2);
    line(echo);
    move_bytes(t->recall+1,t->recall,11*sizeof t->cmd);
    copy(t->recall[0],cmd,sizeof t->cmd);
    if(t->used<12) t->used++;
    t->back=0;
    char *arg=cmd;
    while(*arg && *arg!=' ') arg++;
    if(*arg) *arg++=0;
    while(*arg==' ') arg++;
    int id=find(arg);
    if(equal(cmd,"ajuda") || equal(cmd,"help")) {
        line("help | clear | echo | date | version | sysinfo | pwd | cd");
        line("mkdir NOME | touch NOME | mv ANTIGO>NOVO | autosave on/off");
        line("theme tactical/oceano | reboot | shutdown (pedem Enter)");
        line("ls | cat NOME | editar NOME | code NOME | salvar");
        line("run NOME.zy | exe ola.exe | hex NOME | web URL ou ARQUIVO");
        line("eco TEXTO | tarefas | hora | cpu | rede | limpar | energia");
        line("arquivos | seguranca | system | config | Ctrl+C parar");
        line("Setas: historico. Tab: completar. Ctrl+Tab: aba.");
    } else if(equal(cmd,"ls")) {
        for(int i=0;i<count;i++) if(meta[i].parent==cwd) line(files[i].name);
    } else if(equal(cmd,"pwd")) pwd();
    else if(equal(cmd,"cd")) {
        if(!*arg || equal(arg,"/")) location(0);
        else if(equal(arg,"..")) location(cwd?meta[by_id(cwd)].parent:0);
        else if(id>=0 && meta[id].folder && meta[id].parent==cwd) location(meta[id].id);
        else line("Pasta ausente. cd / volta a raiz.");
    } else if(equal(cmd,"mkdir") || equal(cmd,"touch")) {
        int i=create(arg);
        if(i<0) line("Nome repetido, invalido ou volume cheio (12 itens).");
        else meta[i].folder=equal(cmd,"mkdir");
    } else if(equal(cmd,"mv")) {
        char *sep=arg;
        while(*sep && *sep!='>') sep++;
        if(*sep) *sep++=0;
        int i=find(arg);
        if(i<0 || meta[i].parent!=cwd || !rename_file(i,sep)) line("Use mv antigo>novo (nome livre, ate 19 bytes).");
    } else if(equal(cmd,"version")) line("ZyOS Core " VERSION " / CEZBYTE");
    else if(equal(cmd,"sysinfo")) open_app(INFO);
    else if(equal(cmd,"date")) print_date();
    else if(equal(cmd,"theme")) {
        if(equal(arg,"tactical")) select_theme(0);
        else if(equal(arg,"oceano")) select_theme(2);
        else line("Use theme tactical ou theme oceano.");
    } else if(equal(cmd,"autosave")) {
        if(equal(arg,"on") || equal(arg,"off")) {
            if(equal(arg,"on")) volume.prefs&=~MANUAL_SAVE; else volume.prefs|=MANUAL_SAVE;
            changed();
        }
        line((volume.prefs&MANUAL_SAVE)?"Manual / Ctrl+S":"Automatico");
    } else if(equal(cmd,"reboot") || equal(cmd,"shutdown")) {
        open_app(POWER); want_reboot=equal(cmd,"reboot");
    } else if(equal(cmd,"cat")) {
        if(id<0 || files[id].binary || meta[id].folder) line("Escolha um arquivo de texto.");
        else { line(files[id].data); debug("READ"); }
    } else if(equal(cmd,"editar") || equal(cmd,"code")) {
        edit(id<0?create(arg):id,equal(cmd,"code"));
    } else if(equal(cmd,"run")) launch(*arg?id:doc[1]);
    else if(equal(cmd,"exe")) {
        if(equal(arg,"ola.exe")) console_exe(0);
        else if(id>=0 && files[id].binary) console_exe(&files[id]);
        else line("Use exe ola.exe ou exe externo.exe.");
    } else if(equal(cmd,"hex")) {
        if(*arg && id<0) line("Arquivo inexistente.");
        else { open_app(TOOLS); if(id>=0) inspected=id; }
    } else if(equal(cmd,"web")) { open_app(WEB); browse(*arg?arg:"index.html"); }
    else if(equal(cmd,"seguranca")) open_app(SECURITY);
    else if(equal(cmd,"eco") || equal(cmd,"echo")) line(arg);
    else if(equal(cmd,"hora")) line(clock_text);
    else if(equal(cmd,"cpu")) line(cpu);
    else if(equal(cmd,"rede")) {
        line(net_status());
        if(online()) line("Gateway 10.0.2.2 / HTTP por IPv4 / sem teste de internet");
        else line("Use web index.html para navegar localmente.");
    }
    else if(equal(cmd,"arquivos")) open_app(FILES);
    else if(equal(cmd,"energia")) open_app(POWER);
    else if(equal(cmd,"system") || equal(cmd,"sistema")) open_app(INFO);
    else if(equal(cmd,"config")) open_app(SETTINGS);
    else if(equal(cmd,"salvar")) line(!mounted?"Modo RAM":sync_fs()?"ZyFS OK":"Erro ZyFS");
    else if(equal(cmd,"tarefas")) {
        for(int i=0;i<3;i++) {
            char message[40]="Aba 1 / ";
            message[4]+=i;
            copy(message+8,busy(i)?"executando Zy":"livre",32);
            line(message);
        }
    } else if(equal(cmd,"limpar") || equal(cmd,"clear")) zero(t->rows,sizeof t->rows);
    else line("Comando desconhecido. Digite ajuda.");
    cmd[0]=0;
}
static void complete(Tab *t) {
    char *s=t->cmd;
    while(*s && *s!=' ') s++;
    if(*s) s++; else s=t->cmd;
    bool names=s!=t->cmd;
    const char *match=0;
    for(int i=0;names?i<count:commands[i][0]!=0;i++) {
        const char *opt=names?files[i].name:commands[i];
        unsigned k=0;
        while(s[k] && s[k]==opt[k]) k++;
        if(s[k]) continue;
        if(match) { line(match); line(opt); return; }
        match=opt;
    }
    if(match) copy(s,match,sizeof t->cmd-(s-t->cmd));
}
static void terminal_key(int k) {
    Tab *t=&tabs[tab];

    if(k=='\n') run();
    else if(k==STOP) cancel_vm(tab);
    else if(k==TAB_NEXT) tab=(tab+1)%3;
    else if(k=='\t') complete(t);
    else if(k==UP || k==DOWN) {
        if(k==UP && t->back<t->used) t->back++;
        if(k==DOWN && t->back) t->back--;
        copy(t->cmd,t->back?t->recall[t->back-1]:"",sizeof t->cmd);
    } else append_key(t->cmd,sizeof t->cmd,k);
}
static int apply(int id,Change e,bool insert) {
    char *s=files[id].data;
    int n=length(s),at=e.pos,bytes=e.ch>255?2:1;
    if(at>n || (insert?n+bytes>CAP:at+bytes>n)) return n;
    if(insert) {
        move_bytes(s+at+bytes,s+at,n-at+1);
        if(bytes==2) { s[at]=(char)195; s[at+1]=(char)(e.ch-320); }
        else s[at]=(char)e.ch;
    } else move_bytes(s+at,s+at+bytes,n-at-bytes+1);
    touch_file(id);
    return at+(insert?bytes:0);
}
static int record(int id,int pos,unsigned ch,bool insert) {
    History *h=&history[id];
    if(h->done==48) {
        move_bytes(h->events,h->events+1,47*sizeof(Change));
        h->done--;
    }
    Change e={pos,ch,insert};
    h->events[h->done++]=e;
    h->total=h->done;
    return apply(id,e,insert);
}
static unsigned value_at(const char *s,int pos) {
    if(next_char(s,pos)==pos+2) return (unsigned char)s[pos+1]+320;
    return (unsigned char)s[pos];
}

static bool prefix(const char *s,const char *term) {
    while(*term) {
        int a=*s++,b=*term++;
        if(a>='A' && a<='Z') a+=32;
        if(b>='A' && b<='Z') b+=32;
        if(a!=b) return false;
    }
    return true;
}

static void locate(int k,int code) {
    Search *q=searches+code;
    unsigned len=length(q->term);
    q->failed=false;
    if(k==FIND_TEXT || k==GOTO_LINE || k==REPLACE_TEXT) {
        zero(q,sizeof *q); q->mode=k;
        return;
    }
    if(q->mode==REPLACEMENT) {
        if(k!='\n') { append_key(q->replacement,sizeof q->replacement,k); return; }
        int id=doc[code],pos=caret[code];
        const char *s=files[id].data;
        if(!prefix(s+pos,q->term) || length(s)-len+length(q->replacement)>CAP) {
            q->failed=true; return;
        }
        for(unsigned i=0;i<len;) {
            i+=next_char(s,pos)-pos;
            record(id,pos,value_at(s,pos),false);
        }
        for(int j=0;q->replacement[j];j=next_char(q->replacement,j))
            pos=record(id,pos,value_at(q->replacement,j),true);
        caret[code]=pos;
        if(doc[0]==doc[1]) { caret[!code]=pos; zero(searches+!code,sizeof *q); }
        zero(q,sizeof *q);
        debug("EDITOR REPLACED");
        return;
    }
    if(k=='\n' && len) {
        const char *s=files[doc[code]].data;
        int n=length(s),i=0;
        if(q->mode==GOTO_LINE) {
            int target=0,row=1;
            for(unsigned j=0;j<len;j++) target=target*10+(q->term[j]-'0');
            while(i<n && row<target) if(s[i++]=='\n') row++;
            if(target==row) {
                caret[code]=i; q->mode=0; debug("EDITOR LINE"); return;
            }
        } else {
            int start=caret[code]+(q->match!=0);
            for(int j=0;j<n;j++) {
                i=(start+j)%n;
                if(prefix(s+i,q->term)) {
                    caret[code]=i; q->match=len;
                    if(q->mode==REPLACE_TEXT) q->mode=REPLACEMENT;
                    debug("EDITOR FOUND"); return;
                }
            }
        }
        q->failed=true; debug("EDITOR MISSING");
    }
    if(k=='\b' || (printable(k) &&
       (q->mode!=GOTO_LINE || (k>='0' && k<='9' && len<4)))) {
        append_key(q->term,sizeof q->term,k); q->match=0;
    }
}

bool cancel_prompt(void) {
    if(app==SETTINGS) return settings_cancel();
    if(app==FILES && prompt) { prompt=0; message=0; return true; }
    if(app==FILES && deleting>=0) { deleting=-1; return true; }
    if(app!=EDIT && app!=CODE) return false;
    Search *q=searches+(app==CODE);
    if(!q->mode) return false;
    zero(q,sizeof *q);
    return true;
}

static void type_note(int k,int code) {
    if(k==FIND_TEXT || k==GOTO_LINE || k==REPLACE_TEXT || searches[code].mode) {
        locate(k,code); return;
    }
    char *s=files[doc[code]].data;
    int n=length(s),pos=caret[code];
    if(k==NEW_DOC) { new_file(code); return; }
    if(k==RUN) { launch(doc[code]); return; }
    History *h=history+doc[code];
    if(k==UNDO && h->done) {
        Change e=h->events[--h->done];
        pos=apply(doc[code],e,!e.inserted); debug("EDITOR UNDO");
    }
    if(k==REDO && h->done<h->total) {
        Change e=h->events[h->done++];
        pos=apply(doc[code],e,e.inserted); debug("EDITOR REDO");
    }
    if(k==LINE_START) while(pos && s[pos-1]!='\n') pos--;
    if(k==LINE_END) while(pos<n && s[pos]!='\n') pos++;
    if(k==LEFT && pos) pos=previous(s,pos);
    if(k==RIGHT && pos<n) pos=next_char(s,pos);
    if(k==UP || k==DOWN) {
        int start=pos;
        while(start && s[start-1]!='\n') start--;
        int next=start,col=pos-start;
        if(k==UP && start) {
            next--;
            while(next && s[next-1]!='\n') next--;
        } else if(k==DOWN) {
            while(s[next] && s[next]!='\n') next++;
            next=s[next]?next+1:start;
        }
        pos=next;
        while(col-- && s[pos] && s[pos]!='\n') pos++;
        if(pos<n && ((unsigned char)s[pos]&192)==128) pos--;
    }
    if((k=='\b' && pos) || (k==DELETE_KEY && pos<n)) {
        if(k=='\b') pos=previous(s,pos);
        pos=record(doc[code],pos,value_at(s,pos),false);
    }
    if((k=='\n' || printable(k)) && n+(k>255)<CAP) {
        pos=record(doc[code],pos,k,true);
    }
    if(k=='\t' && n+2<=CAP) {
        pos=record(doc[code],pos,' ',true);
        pos=record(doc[code],pos,' ',true);
    }
    caret[code]=pos;
    if(doc[0]==doc[1]) { caret[!code]=pos; zero(searches+!code,sizeof(Search)); }
}

static int visible(int rank) {
    for(int i=0;i<count;i++) {
        if(meta[i].parent!=cwd || !includes(files[i].name,query)) continue;
        bool code=ends(files[i].name,".zy") || ends(files[i].name,".html");
        if(filter==1 && !code) continue;
        if(filter==2 && (code || files[i].binary)) continue;
        if(filter==3 && !files[i].binary) continue;
        if(!rank--) return i;
    }
    return -1;
}
static void new_file(bool code) {
    char name[20];
    for(int i=1;i<=MAX_FILES;i++) {
        copy(name,code?"prog":"nota",20);
        decimal(name+4,i);
        copy(name+length(name),code?".zy":".txt",5);
        if(find(name)<0 && count<MAX_FILES) { edit(create(name),code); return; }
    }
}
static void select_file(bool source) {
    int id=visible(selected);
    if(id<0) return;
    if(meta[id].folder) { location(meta[id].id); return; }
    if(!source && ends(files[id].name,".html")) launch(id);
    else edit(id,source || ends(files[id].name,".zy"));
}
static void erase_file(int id) {
    if(id<=0 || id>=count) return;
    for(int i=0;i<count;i++) if(meta[i].parent==meta[id].id) { message="A pasta contém arquivos."; return; }
    move_bytes(meta+id,meta+id+1,(count-id-1)*sizeof(FileMeta));
    zero(meta+count-1,sizeof(FileMeta));
    move_bytes(files+id,files+id+1,(count-id-1)*sizeof(File));
    zero(&files[--count],sizeof(File));
    move_bytes(history+id,history+id+1,(count-id)*sizeof(History));
    zero(history+count,sizeof(History));
    for(int k=0;k<2;k++) {
        if(doc[k]==id) { zero(searches+k,sizeof(Search)); doc[k]=0; caret[k]=length(files[0].data); }
        else if(doc[k]>id) doc[k]--;
    }
    if(inspected==id) { inspected=0; scroll=0; }
    else if(inspected>id) inspected--;
    selected=0;
    changed();
    debug("ZYFS DELETE");
}
void toggle(int which) {
    volume.prefs^=1u<<which;
    if(which==4) net_refresh();
    changed(); debug("PREF");
}
static void confirm(void) {
    if(!sync_fs()) { debug("POWER SAVE ERROR"); return; }
    debug(want_reboot?"REBOOT":"OFF");
    power(want_reboot);
}

static void explorer_key(int k) {
    int id=visible(selected);
    if(prompt) {
        char *arg=prompt=='f'?query:rename_to;
        if(k=='\n') {
            if(prompt=='r' && !rename_file(id,arg)) { message="Nome inválido, repetido ou protegido."; return; }
            if(prompt=='r') query[0]=0;
            prompt=selected=0; message=0;
        } else {
            append_key(arg,20,k); message=0;
            if(prompt=='f') selected=0;
        }
        return;
    }
    message=0;
    if(deleting>=0) {
        if(k=='s') erase_file(deleting);
        deleting=-1;
        return;
    }
    if(k==DELETE_KEY && !protected(id)) deleting=id;
    if(k=='r' && !protected(id)) { prompt='r'; *rename_to=0; }
    if(k==FIND_TEXT) { prompt='f'; *query=0; selected=0; }
    if(k=='c' && id>=0 && !meta[id].folder) { clipboard=meta[id].id; message="Arquivo marcado. Use V para colar uma cópia."; }
    if(k=='v') {
        int source=by_id(clipboard);
        message="Marque um arquivo e confira o espaço disponível.";
        if(source>=0 && count<MAX_FILES) {
            char name[20];
            for(int n=1;n<=MAX_FILES;n++) {
                copy(name,"copia",20); decimal(name+5,n);
                const char *ext=files[source].name+length(files[source].name);
                while(ext>files[source].name && *ext!='.') ext--;
                if(*ext=='.') copy(name+length(name),ext,10);
                if(find(name)>=0) continue;
                int idx=create(name);
                if(idx<0) break;
                files[idx].binary=files[source].binary;
                move_bytes(files[idx].data,files[source].data,CAP+1);
                location(cwd); message="Cópia criada."; break;
            }
        }
    }
    if(k=='i' && id>=0) prompt='i';
    if(k=='\b') location(cwd?meta[by_id(cwd)].parent:0);
    if(k==LEFT || k==RIGHT) { filter=(filter+(k==LEFT?3:1))%4; selected=0; }
    if(k==UP && selected) selected--;
    if(k==DOWN && visible(selected+1)>=0) selected++;
    if(k=='\n' || k=='e') select_file(k=='e');
    if(k=='n' || k=='p' || k==NEW_DOC) new_file(k=='p');
}
void app_key(int k) {
    switch(app) {
    case TERM: terminal_key(k); break;
    case WEB: web_key(k); break;
    case SETTINGS: settings_key(k); break;
    case SECURITY: security_key(k); break;
    case TOOLS: {
        if(k==RIGHT || k==LEFT) {
            inspected=(inspected+(k==RIGHT?1:count-1))%count;
            scroll=0;
        }
        const File *f=&files[inspected];
        int n=f->binary?f->binary:length(f->data);
        if(k==UP && scroll) scroll-=16;
        if(k==DOWN && scroll+144<n) scroll+=16;
        break;
    }
    case CODE: case EDIT: type_note(k,app==CODE); break;
    case FILES: explorer_key(k); break;
    case POWER:
        if(k==LEFT || k==RIGHT) want_reboot=!want_reboot;
        if(k=='\n') confirm();
        break;
    }
}

static void click_editor(int x,int y,int code) {
    zero(searches+code,sizeof(Search));
    int rows=(view_height-177)/21,cols=(view_width-78)/10-(code?5:0);
    x-=165+(code?50:0);
    y-=245;
    if(x<0 || x>=cols*10 || y<0 || y>=rows*21) return;
    char *s=files[doc[code]].data;
    int row=0,col=0;
    for(int i=0;i<caret[code];i=next_char(s,i))
        if(s[i]=='\n' || ++col==cols) { row++; col=0; }
    int target=y/21+(row>=rows?row-rows+1:0),pos=0;
    row=col=0;
    while(s[pos]) {
        if(row==target && (col>=(x+5)/10 || s[pos]=='\n' || col==cols-1)) break;
        if(s[pos]=='\n' || ++col==cols) { row++; col=0; }
        pos=next_char(s,pos);
    }
    if(pos && ((unsigned char)s[pos]&192)==128) pos--;
    caret[code]=pos;
}
void app_click(int x,int y) {
    if(app==SECURITY) security_click(x,y);
    else if(app==EDIT || app==CODE) {
        if(y>=186 && y<224 && x>=view_width-17 && x<view_width+89) key(SAVE);
        else if(y>=186 && y<224 && x>=view_width-105 && x<view_width-23) new_file(app==CODE);
        else click_editor(x,y,app==CODE);
    }
    else if(app==WEB) web_click(x,y);
    else if(app==TERM) {
        int u=154;
        int v=186;
        if(y>=v && y<v+32 && x>=u && x<u+306) tab=(x-u)/102;
    } else if(app==SETTINGS) {
        settings_click(x,y);
    } else if(app==TOOLS && y>=188 && y<224) {
        if(x>=497 && x<537) app_key(LEFT);
        if(x>=816 && x<856) app_key(RIGHT);
    } else if(app==FILES) {
        deleting=-1; prompt=0; message=0;
        if(y>=245 && y<437 && x>=146 && x<315) { filter=(y-245)/48; selected=0; }
        if(y>=270 && y<570 && x>=322 && x<874 && visible((y-270)/25)>=0) {
            selected=(y-270)/25; select_file(false);
        } else if(y>=188 && y<229 && x>=565 && x<870) new_file(x<715);
    } else if(app==POWER && y>=368 && y<428 && x>=234 && x<790) {
        if(x<500) want_reboot=false;
        if(x>=524) want_reboot=true;
    } else if(app==POWER && y>=465 && y<520 && x>=355 && x<669) confirm();
}

static void terminal(void) {
    int x=154,y=186;
    int rows=(view_height-161)/21,width=view_width-52;
    Tab *t=&tabs[tab];
    for(int i=0;i<3;i++) {
        char title[]="Aba 1  ";
        title[4]+=i;
        if(busy(i)) title[6]='*';
        box(x+i*102,y,98,32,5,i==tab?TINT:CARD);
        text(x+13+i*102,y+6,MONO,i==tab?HOT:WHITE,title);
    }
    text(x+width-119,y+6,MONO,MUTED,"Ctrl+Tab");
    int cols=(width-32)/10;
    int prompt=y+49+rows*21;
    box(x,y+37,width,rows*21+48,7,DARK);
    int r=rows;
    for(int i=ROWS-1;i>=0 && r;i--) {
        int n=length(t->rows[i]),split=n>cols?cols:0;
        if(split) text(x+10,y+44+--r*21,MONO,WHITE,t->rows[i]+split);
        if(!r) break;
        char part[COLS+1]; copy(part,t->rows[i],cols+1);
        text(x+10,y+44+--r*21,MONO,WHITE,part);
    }
    int offset=(int)length(t->cmd)-cols+1;
    char *visible_cmd=t->cmd+(offset>0?offset:0);
    text(x+8,prompt,MONO,ORANGE,">");
    text(x+24,prompt,MONO,MINT,visible_cmd);
    rect(x+24+length(visible_cmd)*10,prompt+17,9,2,MINT);
}

static int token_color(const char *s,int n) {
    if(n==5 && ((s[0]=='p' && s[1]=='r' && s[2]=='i' && s[3]=='n' && s[4]=='t') ||
       (s[0]=='w' && s[1]=='h' && s[2]=='i' && s[3]=='l' && s[4]=='e'))) return HOT;
    if(n==3 && ((s[0]=='e' && s[1]=='n' && s[2]=='d') ||
       (s[0]=='l' && s[1]=='e' && s[2]=='t'))) return HOT;
    if(n==2 && s[0]=='i' && s[1]=='f') return HOT;
    return WHITE;
}
static void notes(int code) {
    File *f=&files[doc[code]];
    Search *q=searches+code;
    int x=165,y=245;
    int rows=(view_height-177)/21,cols=(view_width-78)/10-(code?5:0);
    int width=cols*10+(code?50:0)+22;
    if(q->mode) {
        box(x-6,y-56,width-9,35,6,CARD);
        text(x,y-48,MONO,HOT,q->mode==GOTO_LINE?"Linha":q->mode==REPLACEMENT?"Troca":"Busca");
        text(x+67,y-48,MONO,WHITE,q->mode==REPLACEMENT?q->replacement:q->term);
        text(x+width-110,y-48,MONO,q->failed?RED:MINT,q->failed?"Sem item":"Enter");
    } else {
        char label[20]; copy(label,f->name,view_width<640?13:20);
        text(x,y-48,MONO,HOT,label);
        text(view_width-227,y-48,BODY,disk_error?RED:MUTED,disk_error?"Falha ZyFS":!mounted?"Temporário":pending?"Pendente":"Salvo");
        button(view_width-105,186,82,36,"Novo");
        button(view_width-17,186,106,36,"Salvar");
    }
    box(x-10,y-14,width,rows*21+25,9,DARK);
    int first=0;
    for(int pass=0;pass<2;pass++) {
        int row=0,col=0,lineno=1,end=0;
        unsigned color=WHITE;
        bool comment=false,str=false;
        for(int i=0;;i++) {
            if(i==caret[code] && !pass) { first=row>=rows?row-rows+1:0; break; }
            char ch=f->data[i];
            if(code && ch && i>=end) {
                if(!str && ch=='#') comment=true;
                if(comment) color=MUTED;
                else if(ch=='"') { str=!str; color=MINT; }
                else if(str) color=MINT;
                else if(ch>='0' && ch<='9') color=BLUE;
                else if(ch>='a' && ch<='z') {
                    end=i;
                    while(f->data[end]>='a' && f->data[end]<='z') end++;
                    color=token_color(f->data+i,end-i);
                } else color=WHITE;
            }
            if(pass && row>=first && row<first+rows) {
                int u=x+col*10+(code?50:0),v=y+(row-first)*21;
                if(code && col==0 && (!i || f->data[i-1]=='\n')) {
                    char label[12]; decimal(label,lineno); text(x,v,MONO,MUTED,label);
                }
                if(i>=caret[code] && i<caret[code]+q->match) rect(u,v,10,20,TINT);
                if(ch && ch!='\n') {
                    if((unsigned char)ch==195 && f->data[i+1]) text(u,v,MONO,color,(char[]){ch,f->data[i+1],0});
                    else if(((unsigned char)ch&192)!=128) text(u,v,MONO,color,(char[]){ch,0});
                }
                if(i==caret[code]) rect(u-1,v,2,18,ORANGE);
            }
            if(!ch) break;
            if(((unsigned char)ch&192)==128) continue;
            if(ch=='\n') { lineno++; comment=str=false; }
            if(ch=='\n' || ++col==cols) { row++; col=0; }
        }
    }
    text(x,y+rows*21+16,BODY,MUTED,length(f->data)>=CAP?"Limite de 4095 bytes. Crie outro arquivo.":q->mode?"Enter confirma   Esc volta ao editor":
         code?"F11 Rodar  Ctrl+F Busca  Ctrl+H Trocar":
              "Ctrl+S Salvar  Ctrl+F Busca  Ctrl+Z Desfazer");
}

static void explorer(void) {
    const char types[][14]={"Todos","Projetos","Documentos","Executáveis"};
    box(146,188,397,40,7,CARD);
    symbol(156,195,FILES);
    text(197,198,BODY,MUTED,mounted?"ZyFS   >":"RAM    >");
    text(297,198,BODY,WHITE,cwd?files[by_id(cwd)].name:types[filter]);
    button(565,188,145,40,"+ Código [P]");
    button(720,188,145,40,"+ Nota [N]");
    rect(317,244,1,324,LINE);
    for(int i=0;i<4;i++) {
        int y=245+i*48;
        if(i==filter) {
            box(146,y,161,43,6,TINT);
            box(146,y+10,4,23,2,HOT);
        }
        text(163,y+11,BODY,i==filter?WHITE:MUTED,types[i]);
    }
    text(347,241,BODY,MUTED,"Nome");
    text(589,241,BODY,MUTED,"Tipo");
    text(735,241,BODY,MUTED,"Tamanho");
    rect(332,265,530,1,LINE);
    for(int i=0;i<count;i++) {
        int index=visible(i);
        if(index<0) break;
        File *f=&files[index];
        int y=270+i*25;
        bool html=ends(f->name,".html"), code=ends(f->name,".zy");
        if(selected==i) box(331,y,535,25,5,TINT);
        unsigned accent=f->binary?SECOND:html?MINT:code?HOT:BLUE;
        box(343,y+5,13,15,2,accent);
        for(int j=0;j<3;j++) rect(346,y+9+3*j,7-j,1,PANEL);
        text(369,y+2,MONO,WHITE,f->name);
        text(589,y+2,BODY,MUTED,meta[index].folder?"Pasta":f->binary?"Programa":html?"HTML":code?"Código":"Texto");
        number(735,y+2,f->binary?f->binary:length(f->data));
        text(792,y+2,BODY,MUTED,"bytes");
    }
    rect(150,577,712,1,LINE);
    if(visible(0)<0) text(350,290,BODY,MUTED,"Nenhum arquivo nesta categoria.");
    int id=visible(selected);
    if(message) text(153,588,BODY,HOT,message);
    else if(prompt=='i' && id>=0) {
        text(153,588,BODY,MUTED,"ID"); number(184,588,meta[id].id);
        text(290,588,BODY,MUTED,"Revisão"); number(386,588,meta[id].revision);
        text(550,588,BODY,MUTED,"Enter para voltar");
    } else if(prompt) {
        text(153,588,BODY,MUTED,prompt=='f'?"Buscar":"Novo nome");
        text(298,588,MONO,HOT,prompt=='f'?query:rename_to);
        text(581,588,BODY,MUTED,"Enter confirma / Esc volta");
    } else if(deleting>=0) {
        text(153,588,BODY,RED,"Excluir arquivo? S confirma, N cancela.");
        text(560,588,MONO,HOT,files[deleting].name);
    } else text(153,588,BODY,MUTED,count==MAX_FILES?"Limite atingido. Del exclui arquivos criados.":"Ctrl+F Buscar   R Nome   C/V Copiar e colar   I Info   Del Excluir");
}

static void info(void) {
    const char labels[][20]={"Processador","Inicialização","Páginas livres","Programas Zy","Arquivos","Interface de rede"};
    for(int i=0;i<6;i++) {
        rect(165,258+i*54,694,1,LINE);
        text(167,220+i*54,BODY,MUTED,labels[i]);
    }
    text(358,220,MONO,WHITE,cpu);
    text(358,274,MONO,WHITE,firmware?"UEFI / GOP":"BIOS / VBE");
    number(358,328,free_pages()); text(389,328,MONO,WHITE,"/ 48 x 4 KiB");
    number(358,382,running()); text(381,382,MONO,WHITE,"/ 3");
    number(358,436,count); text(392,436,MONO,WHITE,mounted?"/ 12  ZyFS":"/ 12  RAM");
    text(358,490,MONO,online()?MINT:MUTED,net_status());
    text(167,534,BODY,MUTED,"Uso da CPU");
    text(358,534,BODY,WHITE,"Indisponível");
    text(515,534,BODY,MUTED,"Vagas livres"); number(663,534,MAX_FILES-count);
    text(166,572,BODY,MUTED,"ZyOS Core " VERSION "   /   CEZBYTE   /   Tempo ativo");
    number(752,572,ticks/100);
    text(824,572,MONO,MUTED,"s");
}

static void energy(void) {
    text(234,241,TITLE,WHITE,"Encerrar a sessão?");
    text(192,292,BODY,disk_error?RED:MUTED,disk_error?"Erro no ZyFS. Verifique o disco antes de sair.":mounted?"O ZyFS salvará os arquivos antes de sair.":"Sessão em RAM. Os arquivos serão perdidos.");
    box(234,368,266,60,12,want_reboot?CARD:ORANGE);
    box(524,368,266,60,12,want_reboot?ORANGE:CARD);
    text(327,388,BODY,want_reboot?WHITE:DARK,"Desligar");
    text(618,388,BODY,want_reboot?DARK:WHITE,"Reiniciar");
    button(355,465,314,55,"Confirmar [Enter]");
}
static const char hexchars[]="0123456789ABCDEF";

static void hex(char *out,unsigned value,int digits) {
    out[digits]=0;
    while(digits) { out[--digits]=hexchars[value&15]; value>>=4; }
}

static void tools(void) {
    File *f=&files[inspected];
    unsigned crc=~0u;
    int words=0,n=f->binary?f->binary:length(f->data);
    for(int i=0;i<n;i++) {
        if(f->data[i]>' ' && (!i || f->data[i-1]<=' ')) words++;
        crc^=(uint8_t)f->data[i];
        for(int j=0;j<8;j++) crc=(crc>>1)^((crc&1)?0xedb88320u:0);
    }
    char checksum[9];
    hex(checksum,~crc,8);
    text(167,196,MONO,ORANGE,"INSPEÇÃO LOCAL");
    box(497,188,40,36,6,CARD); box(816,188,40,36,6,CARD);
    text(512,196,MONO,WHITE,"<"); text(831,196,MONO,WHITE,">");
    text(560,196,MONO,WHITE,f->name);
    text(167,242,BODY,MUTED,"Bytes"); number(237,242,n);
    text(350,242,BODY,MUTED,"Palavras"); number(450,242,words);
    text(622,242,BODY,MUTED,"CRC32"); text(696,242,MONO,MINT,checksum);
    box(158,280,707,260,9,DARK);
    text(172,293,MONO,MUTED,"POS    HEX                                               ASCII");
    for(int row=0;row<9;row++) {
        int offset=scroll+row*16,y=318+row*24;
        if(offset>=n) break;
        char buffer[5];
        hex(buffer,offset,4);
        text(172,y,MONO,ORANGE,buffer);
        for(int i=0;i<16 && offset+i<n;i++) {
            unsigned char ch=f->data[offset+i];
            hex(buffer,ch,2);
            text(242+i*27,y,MONO,WHITE,buffer);
            text(688+i*10,y,MONO,MINT,(char[]){ch<' ' || ch>126?'.':ch,0});
        }
    }
    if(!n) text(172,327,BODY,MUTED,"Arquivo vazio. Escreva em Notas ou escolha outro arquivo.");
    text(166,564,BODY,MUTED,"Esquerda e direita trocam o arquivo. Suba ou desça com as setas.");
}


void contents(int which) {
    switch(which) {
    case SECURITY: security_draw(); break;
    case TOOLS: tools(); break;
    case TERM: terminal(); break;
    case CODE: case EDIT: notes(which==CODE); break;
    case FILES: explorer(); break;
    case INFO: info(); break;
    case POWER: energy(); break;
    case WEB: web_draw(); break;
    case SETTINGS: settings_draw(); break;
    }
}
