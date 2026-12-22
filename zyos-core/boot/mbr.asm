; BIOS de disco, setores de 512 bytes. Reutiliza o carregador El Torito.
bits 16
org 0x600
    cli
    xor ax,ax
    mov ss,ax
    mov sp,0x7c00
    mov ds,ax
    mov es,ax
    cld
    mov si,sp
    mov di,0x600
    mov cx,256
    rep movsw
    jmp 0:relocated
relocated:
    sti
    push dx
    mov si,dap
    mov ah,0x42
    int 0x13
    pop dx
    jc failed
    mov byte [0x7c05],1
    jmp 0:0x7c00
failed:
    int 0x18
    hlt
    jmp failed
align 4
dap: db 16,0
    dw 4,0x7c00,0
    dq BIOS_SECTOR
times 440-($-$$) db 0
    dd 0x53594a43
    dw 0
    db 0x80,0xfe,0xff,0xff,0xef,0xfe,0xff,0xff
    dd ESP_SECTOR,ESP_COUNT
times 510-($-$$) db 0
    dw 0xaa55
