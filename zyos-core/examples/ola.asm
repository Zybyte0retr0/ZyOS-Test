; ZyOS: PE32+ mínimo de console. Formato plano NASM, sem SDK.
bits 64
org 0
db 'MZ'
times 60-($-$$) db 0
dd pe
times 128-($-$$) db 0
pe: db 'PE',0,0
dw 0x8664,1
dd 0,0,0
dw 240,0x23
dw 0x20b
db 1,0
dd 512,0,0,0x1000,0x1000
dq 0x140000000
dd 4096,512
dw 6,0,0,0,6,0
dd 0,8192,512,0
dw 3,0x100
dq 1048576,4096,1048576,4096
dd 0,16
%define RVA(x) (x - code + 4096)
dq 0
dd RVA(imports),40
times 10 dq 0
dd RVA(iat),32
times 3 dq 0
db '.text',0,0,0
dd 512,0x1000,512,512,0,0
dw 0,0
dd 0xe0000060
times 512-($-$$) db 0
code:
    sub rsp,56
    mov ecx,-11
    call [rel iat]
    mov rcx,rax
    lea rdx,[rel message]
    mov r8d,last-message
    lea r9,[rsp+40]
    mov qword [rsp+32],0
    call [rel iat+8]
    xor ecx,ecx
    call [rel iat+16]
message: db 'Ola do PE32+ no ZyOS!',13,10
last:
align 8
imports: dd RVA(lookup),0,0,RVA(dll),RVA(iat)
times 5 dd 0
lookup: dq RVA(handle),RVA(write),RVA(exit),0
iat: dq RVA(handle),RVA(write),RVA(exit),0
dll: db 'KERNEL32.dll',0
align 2
handle: dw 0
db 'GetStdHandle',0
align 2
write: dw 0
db 'WriteFile',0
align 2
exit: dw 0
db 'ExitProcess',0
times 1024-($-$$) db 0
