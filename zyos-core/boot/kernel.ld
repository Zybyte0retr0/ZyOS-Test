ENTRY(start)
SECTIONS {
    . = 0x10000;
    .text : { *(.entry) *(.text*) }
    .rodata : { *(.rodata*) }
    . = ALIGN(4096);
    .data : { *(.data*) }
    . = 0x100000;
    .bss (NOLOAD) : { *(.bss*) *(COMMON) }
    bss_end = .;
    /DISCARD/ : { *(.comment) *(.note*) *(.eh_frame*) }
}
