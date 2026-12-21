bits 64
section .entry
global start
extern kernel, bss_end
start:
    push rdi
    mov edi,0x100000
    mov ecx,bss_end
    sub ecx,edi
    xor eax,eax
    rep stosb
    pop rdi
    jmp kernel
