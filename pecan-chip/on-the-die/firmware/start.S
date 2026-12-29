    .section .text.boot,"ax",@progbits
    .globl _start
_start:
    lui sp,0x14
    call verify
    lui t0,0x40
    sw a0,0(t0)
1:  j 1b
