// Catálogo offline. Metadados externos só entram como texto no volume ZyFS.
#include "core.h"
static int index;
static const char repos[][32]={"blackarch","blackarch-guide","namcap","blackarch-keyring"};
static const char descriptions[][62]={
    "Índice de pacotes para Arch Linux.",
    "Documentação mantida pelo projeto.",
    "Análise de qualidade de pacotes Arch.",
    "Chaves públicas de assinatura do projeto."};

void security_key(int k) {
    if(k==DOWN || k==RIGHT) index=(index+1)%4;
    if(k==UP || k==LEFT) index=(index+3)%4;
    if(k>='1' && k<='4') index=k-'1';
    if(k=='\n') edit_source_list();
}
void security_click(int x,int y) {
    if(x>=151 && x<=390 && y>=253 && y<477) index=(y-253)/56;
    if(x>=419 && x<=834 && y>=489 && y<534) edit_source_list();
}
void security_draw(void) {
    text(158,189,TITLE,WHITE,"Fontes do BlackArch");
    text(158,226,BODY,MUTED,"Catálogo opcional   /   Somente leitura");
    for(int i=0;i<4;i++) {
        if(index==i) { box(151,253+i*56,235,48,8,TINT); rect(151,263+i*56,3,28,HOT); }
        text(164,267+i*56,BODY,index==i?WHITE:MUTED,repos[i]);
    }
    box(406,253,454,304,10,PANEL);
    text(423,276,BODY,HOT,"github.com/BlackArch/");
    text(423,305,MONO,WHITE,repos[index]);
    text(423,357,BODY,WHITE,descriptions[index]);
    text(423,403,BODY,MUTED,"O Core usa os metadados sem instalar");
    text(423,430,BODY,MUTED,"executáveis ou dependências do Linux.");
    button(419,489,415,45,find("fontes.txt")>=0?"Ver fontes.txt   [Enter]":"Como atualizar   [Enter]");
    text(156,579,BODY,MUTED,"Use as setas para escolher uma fonte.");
}
