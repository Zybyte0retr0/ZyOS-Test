bits 64
section .entry
global start
extern kernel, bss_end
start:
    ; Só limpar a BSS depois de verificar os dois intervalos reservados.
    ; A janela baixa contém tabelas, boot, código e pilha. A arena de
    ; páginas pertence à BSS alta. O framebuffer deve ficar fora de ambas.
    cmp edi,bss_end
    jb .fail
    mov r8d,0x1000
    mov r9d,0x90000
    call .usable
    mov r8d,0x100000
    mov r9d,bss_end
    call .usable
    push rdi
    mov edi,0x100000
    mov ecx,bss_end
    sub ecx,edi
    xor eax,eax
    rep stosb
    pop rdi
    xor edx,edx
    jmp kernel
.usable:
    movzx ecx,word [0x8300]
    mov ebx,0x8400
    xor r10d,r10d
.entry:
    mov rax,[rbx]
    mov rdx,[rbx+8]
    test rdx,rdx
    jz .next
    cmp rax,r9
    jae .next
    add rdx,rax
    jc .fail
    cmp rdx,r8
    jbe .next
    cmp dword [rbx+16],1
    jne .fail
    cmp rax,r8
    ja .next
    cmp rdx,r9
    jb .next
    inc r10d
.next:
    add ebx,24
    loop .entry
    test r10d,r10d
    jz .fail
    ret
.fail:
    lea rsi,[rel .msg]
.byte:
    lodsb
    test al,al
    jz .halt
    out 0xe9,al
    mov dx,0x3f8
    out dx,al
    jmp .byte
.halt:
    cli
    hlt
    jmp .halt
.msg: db 'PANIC BIOS MEMORY. Aumente a RAM da VM. Log na COM1.',10,0
