ENTRY(_start)
SECTIONS {
  . = 0;
  .rom : { KEEP(*(.text.boot)) *(.text .text.* .rodata .rodata.* .srodata .srodata.*) }
  .ram : { *(.data .data.* .sdata .sdata.* .sbss .sbss.* .bss .bss.* COMMON) }
  /DISCARD/ : { *(.eh_frame*) *(.comment) }
  ASSERT(SIZEOF(.ram) == 0, "No mutable static state in this ROM")
  ASSERT(SIZEOF(.rom) <= 65536, "ROM overflow")
}
