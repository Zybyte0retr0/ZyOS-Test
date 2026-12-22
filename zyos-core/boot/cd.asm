; El Torito, CD sem emulação. xorriso preenche a tabela a partir de +8.
bits 16
org 0x7c00
    jmp 0:start
disk_boot: db 0             ; +5, alterado só na RAM pelo MBR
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
    ; Primeiro registro antes de depender de disco, VBE ou kernel.
    mov dx,0x3f9
    xor al,al
    out dx,al
    mov dx,0x3fb
    mov al,0x80
    out dx,al
    mov dx,0x3f8
    mov al,1
    out dx,al
    inc dx
    xor al,al
    out dx,al
    mov dx,0x3fb
    mov al,3
    out dx,al
    inc dx
    out dx,al
    mov si,loader
    call log
    ; Mapa E820 em memória baixa, acima dos blocos VBE e fora da carga.
    xor ebx,ebx
    mov di,0x8400
    mov word [0x8300],0
.map:
    mov eax,0xe820
    mov edx,'PAMS'
    mov ecx,24
    mov dword [es:di+20],1
    int 0x15
    jc .map_end
    cmp eax,'PAMS'
    jne mem_error
    cmp ecx,20
    jb mem_error
    cmp ecx,24
    jb .store
    test byte [es:di+20],1
    jz .skip
.store:
    add di,24
    inc word [0x8300]
.skip:
    test ebx,ebx
    jz .map_end
    cmp di,0x9000
    jae mem_error
    jmp .map
.map_end:
    cmp word [0x8300],0
    je mem_error
    mov eax,[boot_lba]
    inc eax
    mov bp,16                 ; 32 KiB em blocos de CD ou disco USB
    cmp byte [disk_boot],0
    je .ready
    shl eax,2
    mov bp,64
.ready:
    mov [lba],eax
.read:
    mov [dap+2],bp
    mov si,dap
    mov dl,[drive]
    mov ah,0x42
    push bp
    int 0x13
    pop bp
    jc error
    movzx eax,bp
    add [lba],eax
    add word [segmento],0x800
    cmp word [segmento],0x1000 + ((payload_end-payload)/16)
    jb .read

    ; VBE 2.0: encontrar framebuffer linear BGRX, 1024 x 768.
    mov di,0x8000
    mov dword [di],'VBE2'
    mov ax,0x4f00
    int 0x10
    cmp ax,0x4f
    jne video_error
    lfs si,[0x800e]
.next:
    mov cx,[fs:si]
    add si,2
    cmp cx,0xffff
    je video_error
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
    mov al,[0x8200]
    and al,0x91              ; modo suportado, gráfico e linear
    cmp al,0x91
    jne .next
    cmp dword [0x8212],(768<<16)|1024
    jne .next
    cmp byte [0x8219],32
    jne .next
    cmp byte [0x821b],6      ; modo de cor direta
    jne .next
    mov di,0x821f
    cmp word [0x8004],0x300
    jb .masks
    mov di,0x8236            ; VBE 3, pitch e máscaras do modo linear
    mov ax,[0x8232]
    mov [0x8210],ax
.masks:
    cmp dword [di],0x08081008
    jne .next
    cmp word [di+4],8
    jne .next
    cmp word [0x8210],4096
    jb .next
    test byte [0x8210],3
    jnz .next
    movzx eax,word [0x8210]
    imul eax,768
    add eax,[0x8228]
    jc .next
    mov bx,cx
    or bx,0x4000
    mov ax,0x4f02
    int 0x10
    cmp ax,0x4f
    jne video_error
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
log:
    lodsb
    test al,al
    jz .done
    out 0xe9,al
    mov ah,al
    mov dx,0x3fd
    mov cx,4096
.wait:
    in al,dx
    test al,32
    jnz .write
    loop .wait
    jmp log
.write:
    mov al,ah
    mov dx,0x3f8
    out dx,al
    jmp log
.done:
    ret
mem_error:
    mov si,mem_msg
    jmp fatal
video_error:
    mov si,video_msg
    jmp fatal
error:
    mov si,disk_msg
fatal:
    push si
    call log
    pop si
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
loader: db 'LOADER BIOS',10,0
mem_msg: db 'PANIC BIOS E820. ZyOS sem mapa confiavel. Log na COM1.',10,0
video_msg: db 'PANIC BIOS VIDEO. ZyOS requer VBE 1024x768 BGRX. Log na COM1.',10,0
disk_msg: db 'PANIC BIOS CD. Verifique a ISO do ZyOS. Log na COM1.',10,0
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
