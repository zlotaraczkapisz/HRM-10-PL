SECTIONS { . = 0x8036320; .text : { *(.text.stub) *(.text*) *(.rodata*) } .bad : { *(.data*) *(.bss*) *(COMMON) } /DISCARD/ : { *(.ARM*) *(.comment*) *(.note*) } }
ENTRY(h_loop)
