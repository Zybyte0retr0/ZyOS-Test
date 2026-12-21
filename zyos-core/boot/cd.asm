; El Torito, CD sem emulação. xorriso preenche a tabela a partir de +8.
bits 16
org 0x7c00
    jmp 0:start
    times 12-($-$$) db 0
boot_lba: dd 0
    times 64-($-$$) db 0
start:
    cli
    xor ax,ax
    mov ds,ax
    mov es,ax
    mov ss,ax
    mov sp,0x7c00
    cld
    sti
    mov [drive],dl
    mov eax,[boot_lba]
    inc eax
    mov [lba],eax
.read:
    mov word [dap+2],16      ; 32 KiB por transferência
    mov si,dap
    mov dl,[drive]
    mov ah,0x42
    int 0x13
    jc error
    add dword [lba],16
    add word [segmento],0x800
    cmp word [segmento],0x1000 + ((payload_end-payload)/16)
    jb .read

    ; VBE 2.0: encontrar framebuffer linear BGRX, 1024 x 768.
    mov di,0x8000
    mov dword [di],'VBE2'
    mov ax,0x4f00
    int 0x10
    cmp ax,0x4f
    jne error
    lfs si,[0x800e]
.next:
    mov cx,[fs:si]
    add si,2
    cmp cx,0xffff
    je error
    mov di,0x8200
    mov ax,0x4f01
    push fs
    push si
    push cx
    int 0x10
    pop cx
    pop si
    pop fs
    cmp ax,0x4f
    jne .next
    test byte [0x8200],0x80
    jz .next
    cmp dword [0x8212],(768<<16)|1024
    jne .next
    cmp byte [0x8219],32
    jne .next
    cmp byte [0x8220],16
    jne .next
    mov bx,cx
    or bx,0x4000
    mov ax,0x4f02
    int 0x10
    cmp ax,0x4f
    jne error
    cli
    in al,0x92
    or al,2
    and al,0xfe
    out 0x92,al
    lgdt [gdtr]
    mov eax,cr0
    or eax,1
    mov cr0,eax
    jmp 8:protected
error:
    mov si,msg
.print:
    lodsb
    test al,al
    jz .halt
    mov ah,14
    xor bx,bx
    int 0x10
    jmp .print
.halt:
    cli
    hlt
    jmp .halt
msg: db 'ZyOS: verifique CD e video VBE 1024x768x32.',0
drive: db 0
align 4
dap: db 16,0
    dw 16,0
segmento: dw 0x1000
lba: dq 0
align 8
gdt: dq 0,0x00cf9a000000ffff,0x00cf92000000ffff,0x00af9a000000ffff
gdtr: dw $-gdt-1
    dd gdt
bits 32
protected:
    mov ax,16
    mov ds,ax
    mov es,ax
    mov ss,ax
    cld
    ; Mapeamento identidade dos primeiros 4 GiB, incluindo o framebuffer.
    mov edi,0x1000
    mov ecx,6144
    xor eax,eax
    rep stosd
    mov dword [0x1000],0x2003
    mov edi,0x2000
    mov eax,0x3003
    mov ecx,4
.pd:
    stosd
    add edi,4
    add eax,0x1000
    loop .pd
    mov edi,0x3000
    mov eax,0x83
    mov ecx,2048
.page:
    stosd
    add edi,4
    add eax,0x200000
    loop .page
    mov eax,0x20
    mov cr4,eax
    mov eax,0x1000
    mov cr3,eax
    mov ecx,0xc0000080
    rdmsr
    or eax,0x100
    wrmsr
    mov eax,cr0
    or eax,0x80000000
    mov cr0,eax
    jmp 24:long_mode
bits 64
long_mode:
    mov rsp,0x90000
    mov edi,[0x8228]
    movzx esi,word [0x8210]
    shr esi,2
    xor edx,edx
    mov eax,0x10000
    call rax
times 2048-($-$$) db 0
payload:
incbin "build/kernel.bin"
times (-( $-payload )) & 32767 db 0
payload_end:
%if payload_end-payload > 0x70000
%error "kernel excede a janela de carregamento"
%endif
