// Estado observável da sessão. Nenhum serviço externo é consultado.
#include "core.h"
static int index;
static const char topics[][24]={"Dados locais","Rede","Programas","Privacidade"};
void security_key(int k) {
    if(k==DOWN || k==RIGHT) index=(index+1)%4;
    if(k==UP || k==LEFT) index=(index+3)%4;
    if(k>='1' && k<='4') index=k-'1';
    if(k=='\n') {
        if(index==1) { open_app(SETTINGS); settings_tab(1); }
        else open_app(index==0?FILES:index==2?INFO:TOOLS);
    }
}
void security_click(int x,int y) {
    if(x>=151 && x<=390 && y>=253 && y<477) index=(y-253)/56;
    if(x>=419 && x<=834 && y>=489 && y<534) security_key('\n');
}
void security_draw(void) {
    text(158,189,TITLE,WHITE,"Segurança e privacidade");
    text(158,226,BODY,MUTED,"Verificações desta sessão");
    for(int i=0;i<4;i++) {
        if(index==i) { box(151,253+i*56,235,48,8,TINT); rect(151,263+i*56,3,28,HOT); }
        text(164,267+i*56,BODY,index==i?WHITE:MUTED,topics[i]);
    }
    box(406,253,454,304,10,PANEL);
    const char *state[]={disk_error?"Erro de armazenamento":!mounted?"Dados em RAM":pending?"Gravação pendente":"ZyFS montado",
        net_status(),running()?"Código Zy em execução":"Nenhum programa Zy ativo",
        photo_ready?"Imagem pessoal carregada":"Sem imagem pessoal"};
    static const char a[][50]={"O CRC detecta danos acidentais.","O HTTP não protege o conteúdo.","Sem isolamento entre processos.","O disco pode conter dados pessoais."};
    static const char b[][50]={"O disco não é criptografado.","Não envie dados confidenciais.","Use apenas programas confiáveis.","Evite compartilhar o volume."};
    static const char action[][50]={"Abrir Arquivos","Configurar rede","Ver Sistema","Inspecionar arquivos"};
    text(423,276,BODY,HOT,topics[index]);
    text(423,318,BODY,WHITE,state[index]);
    text(423,376,BODY,MUTED,a[index]);
    text(423,408,BODY,MUTED,b[index]);
    button(419,489,415,45,action[index]);
    text(156,579,BODY,MUTED,"Use as setas para navegar e Enter para abrir.");
}
