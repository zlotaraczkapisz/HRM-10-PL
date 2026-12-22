 .syntax unified
 .cpu cortex-m4
 .thumb
 .section .text.stub,"ax"
 .global h_loop,h_meas,h_key,h_date,h_vunit,h_vlab,h_dig
 .thumb_func
h_loop: b.w loop
 .thumb_func
h_meas: push {r3,lr}
 ldr r3,=OLDMEAS+1
 blx r3
 bl meas
 ldr.w r1,[r4,#0x184]
 ldr r2,=0x447a0000
 pop {r3,pc}
 .thumb_func
h_key: mov.w r9,#0x100
 cbnz r1,1f
 cmp r0,#16
 beq 2f
 cmp r0,#2
 bne 1f
2: ldr.w r3,[r4,#0x110]
 cmp r3,#1
 bne 1f
 strb.w r2,[r4,#0x13c]
 push {r0,r1,r2,lr}
 bl key
 pop {r0,r1,r2,pc}
1: bx lr
 .thumb_func
h_date: push {r0-r3}
 ldr r2,=0x20013280
 ldr r2,[r2]
 cbz r2,3f
 ldr r3,=0x200005d0
 ldr r3,[r3]
 cmp r3,#1
 bne 3f
 add sp,#16
 push {r3,lr}
 bl render
 pop {r3,pc}
3: pop {r0-r3}
 ldr.w r12,=0x8024075
 bx r12
 .thumb_func
h_vunit: b.w capunit
 .thumb_func
h_vlab: b.w caplab
 .thumb_func
h_dig: push {r4,lr}
 add r0,sp,#0x78
 bl top
 pop.w {r4,lr}
 rsb r1,r7,r7,lsl #3
 bx lr
 .pool
