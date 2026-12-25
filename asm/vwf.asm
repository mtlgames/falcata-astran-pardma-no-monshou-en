; Falcata PS1 VWF DrawText engine hook (Phase 5)
; Assemble with: armips asm/vwf.asm -erroronwarning
;
; Changes:
; 1. _start (80014408, 80014450): bump BSS end / InitHeap start from 801D4314 -> 801E7000
;    so 801D4400..801E7000 (0x12C00 bytes) is dedicated Buffer 1 for DrawText.
; 2. 800156D0..8001655C: rewrite InitDrawText, DrawText, DrawTextString, DrawTextNumber, AddText:
;    - Double-buffered 60 slots x 64 SPRTs (stride 0x500):
;        buf 0 @ 0x8010D7C4..0x801203C4 (0x12C00 bytes, original pool)
;        buf 1 @ 0x801D4400..0x801E7000 (0x12C00 bytes, dedicated BSS)
;    - DrawTextString (800158C4):
;        0x00       -> end of string
;        0x0A       -> newline (y += 12 + extra_y, x = desc->x, row++)
;        0x20..0x7E -> 1-byte proportional VWF ASCII from FONT.TIM y=84..119 (32x3 grid of 8x12)
;                      space (0x20) advances x without emitting a sprite; cap at 64 sprites
;        >= 0x80    -> original 2-byte Shift-JIS (0x8197 end, 0x81AB nl, 5 UV tables + 0x815B)
;    - DrawTextNumber (80015DA0): updated for 64-SPRT pool layout, sets w=12 h=12
;    - AddText (80016498): updated for 64-SPRT pool layout; safely returns when count == 0

.psx
.open OUT_EXE, 0x8000F800

BUF0_HI         equ 0x8011
BUF0_LO         equ -0x283C       ; 0x8010D7C4
BUF1_HI         equ 0x801D
BUF1_LO         equ 0x4400        ; 0x801D4400

CLUT_HI         equ 0x8011
CLUT_LO         equ -0x2B2C       ; 0x8010D4D4
DRMODE_HI       equ 0x8011
DRMODE_LO       equ -0x2B0C       ; 0x8010D4F4
ACTIVE_HI       equ 0x8016
ACTIVE_LO       equ -0x15AC       ; 0x8015EA54
COUNT_HI        equ 0x8016
COUNT_LO        equ -0x15A8       ; 0x8015EA58

MAX_SLOTS       equ 60
MAX_SPRTS       equ 64
FONT_V_BASE     equ 84

FN_SetDrawMode  equ 0x800B41B0
FN_catPrim      equ 0x800B5BF4
FN_addPrims     equ 0x800B5C30
FN_termPrim     equ 0x800B5C94
FN_SetSprt      equ 0x800B5DC4

; ---------------------------------------------------------------------------
; 1. Bump BSS clear end and InitHeap start from 0x801D4314 -> 0x801E7000
; ---------------------------------------------------------------------------
.org 0x80014408
    lui     $v1, 0x801E
    addiu   $v1, $v1, 0x7000

.org 0x80014450
    lui     $a0, 0x801E
    addiu   $a0, $a0, 0x7000

; ---------------------------------------------------------------------------
; 2. InitDrawText(desc_font *a0) @ 0x800156D0
; ---------------------------------------------------------------------------
.org 0x800156D0
InitDrawText:
    addiu   $sp, $sp, -0x38
    sw      $ra, 0x34($sp)
    sw      $s5, 0x30($sp)
    sw      $s4, 0x2C($sp)
    sw      $s3, 0x28($sp)
    sw      $s2, 0x24($sp)
    sw      $s1, 0x20($sp)
    sw      $s0, 0x1C($sp)
    move    $s0, $a0

    ; Clear ACTIVE_BUF[0..59] and SPRT_COUNT[0..59]
    lui     $t0, ACTIVE_HI
    addiu   $t0, $t0, ACTIVE_LO
    li      $t1, MAX_SLOTS
@@clr_slots:
    sw      $zero, 0($t0)
    sw      $zero, 4($t0)
    addiu   $t1, $t1, -1
    bnez    $t1, @@clr_slots
    addiu   $t0, $t0, 8

    ; Copy 16 u16 CLUTs from font_rec+0x26 -> 0x8010D4D4
    lui     $t0, CLUT_HI
    addiu   $t0, $t0, CLUT_LO
    addiu   $t2, $s0, 0x26
    li      $t1, 16
@@copy_clut:
    lhu     $v0, 0($t2)
    addiu   $t2, $t2, 2
    addiu   $t1, $t1, -1
    sh      $v0, 0($t0)
    bnez    $t1, @@copy_clut
    addiu   $t0, $t0, 2

    ; Initialize 60 DR_MODE packets at 0x8010D4F4
    lui     $s2, DRMODE_HI
    addiu   $s2, $s2, DRMODE_LO
    move    $s1, $zero
@@init_drmode:
    lhu     $a3, 0x24($s0)
    sw      $zero, 0x10($sp)
    move    $a0, $s2
    move    $a1, $zero
    jal     FN_SetDrawMode
    ori     $a2, $zero, 1
    addiu   $s1, $s1, 1
    slti    $v0, $s1, MAX_SLOTS
    bnez    $v0, @@init_drmode
    addiu   $s2, $s2, 12

    ; Initialize 60 * 64 = 3840 SPRTs in both BUF0 and BUF1
    lui     $s3, BUF0_HI
    addiu   $s3, $s3, BUF0_LO
    lui     $s4, BUF1_HI
    addiu   $s4, $s4, BUF1_LO
    li      $s5, (MAX_SLOTS * MAX_SPRTS)
    ori     $s2, $zero, 12
@@init_sprts:
    jal     FN_SetSprt
    move    $a0, $s3
    sh      $s2, 0x10($s3)
    sh      $s2, 0x12($s3)
    jal     FN_SetSprt
    move    $a0, $s4
    sh      $s2, 0x10($s4)
    sh      $s2, 0x12($s4)
    addiu   $s3, $s3, 0x14
    addiu   $s5, $s5, -1
    bnez    $s5, @@init_sprts
    addiu   $s4, $s4, 0x14

    lw      $ra, 0x34($sp)
    lw      $s5, 0x30($sp)
    lw      $s4, 0x2C($sp)
    lw      $s3, 0x28($sp)
    lw      $s2, 0x24($sp)
    lw      $s1, 0x20($sp)
    lw      $s0, 0x1C($sp)
    jr      $ra
    addiu   $sp, $sp, 0x38
.if org() > 0x80015848
    .error "InitDrawText overflowed into DrawText"
.endif

; ---------------------------------------------------------------------------
; 3. DrawText(desc *a0, s16 slot a1) @ 0x80015848
; ---------------------------------------------------------------------------
.org 0x80015848
DrawText:
    addiu   $sp, $sp, -0x18
    sw      $ra, 0x10($sp)
    sll     $a1, $a1, 16
    sra     $a1, $a1, 16
    sll     $v1, $a1, 3
    lui     $at, ACTIVE_HI
    addiu   $at, $at, ACTIVE_LO
    addu    $at, $at, $v1
    lw      $v0, 0($at)
    lh      $t0, 4($a0)           ; load mode in delay slot of lw? NO: $v0 used next, $t0 independent
    xori    $v0, $v0, 1
    sw      $v0, 0($at)
    bnez    $t0, @@call_num
    nop
    jal     DrawTextString
    nop
    j       @@done
    nop
@@call_num:
    jal     DrawTextNumber
    nop
@@done:
    lw      $ra, 0x10($sp)
    nop
    jr      $ra
    addiu   $sp, $sp, 0x18
.if org() > 0x800158C4
    .error "DrawText overflowed into DrawTextString"
.endif

; ---------------------------------------------------------------------------
; 4. DrawTextString(desc *a0, s16 slot a1) @ 0x800158C4
;    (Keep exact entry address for tools/debug/string_viewer.lua)
; ---------------------------------------------------------------------------
.org 0x800158C4
DrawTextString:
    addiu   $sp, $sp, -0x48
    sw      $ra, 0x44($sp)
    sw      $fp, 0x40($sp)
    sw      $s7, 0x3C($sp)
    sw      $s6, 0x38($sp)
    sw      $s5, 0x34($sp)
    sw      $s4, 0x30($sp)
    sw      $s3, 0x2C($sp)
    sw      $s2, 0x28($sp)
    sw      $s1, 0x24($sp)
    sw      $s0, 0x20($sp)

    move    $s0, $a0              ; desc*
    sll     $fp, $a1, 16
    sra     $fp, $fp, 16          ; slot (s16)

    ; Compute slot_ptr ($s7) and save base in 0x14($sp)
    sll     $t0, $fp, 3
    lui     $at, ACTIVE_HI
    addiu   $at, $at, ACTIVE_LO
    addu    $at, $at, $t0
    lw      $v0, 0($at)
    sll     $t1, $fp, 2
    addu    $t1, $t1, $fp         ; slot * 5
    sll     $t1, $t1, 8           ; slot * 0x500
    beqz    $v0, @@use_buf0
    nop
    lui     $s7, BUF1_HI
    addiu   $s7, $s7, BUF1_LO
    j       @@got_buf
    addu    $s7, $s7, $t1
@@use_buf0:
    lui     $s7, BUF0_HI
    addiu   $s7, $s7, BUF0_LO
    addu    $s7, $s7, $t1
@@got_buf:
    sw      $s7, 0x18($sp)        ; save slot_base

    ; Preload clut value into 0x14($sp)
    lh      $t0, 0x22($s0)        ; clut index
    lui     $at, CLUT_HI
    addiu   $at, $at, CLUT_LO
    sll     $t0, $t0, 1
    addu    $at, $at, $t0
    lhu     $t0, 0($at)
    nop
    sh      $t0, 0x14($sp)        ; clut halfword

    lw      $s1, 0x08($s0)        ; str ptr
    lw      $s4, 0x0C($s0)        ; x
    jal     HookDrawTextPad       ; center help_cancel/ok (+12px) and YES (+2px) / NO (-3px)
    lw      $s3, 0x10($s0)        ; y
    move    $s2, $zero            ; sprt count
    move    $s5, $zero            ; row
    move    $s6, $zero            ; col (for SJIS wrap)
    addiu   $t0, $zero, -1
    sw      $t0, 0x10($sp)        ; return value (-1 default)

@@loop:
    lbu     $t0, 0($s1)           ; b0
    nop
    beqz    $t0, @@end_loop       ; NUL ends string
    ori     $t1, $zero, 0x0A
    beq     $t0, $t1, @@ascii_nl
    sltiu   $t1, $t0, 0x80
    beqz    $t1, @@sjis_char      ; >= 0x80 -> 2-byte Shift-JIS

    ; --- 1-byte ASCII path ---
    sltiu   $t1, $t0, 0x20
    bnez    $t1, @@skip_ctrl      ; 0x01..0x1F (other than 0x0A) -> skip 1 byte
    addiu   $s1, $s1, 1

    ; Printable ASCII 0x20..0x7F
    addiu   $t2, $t0, -0x20       ; idx = 0..95
    lui     $at, hi(VwfWidths)
    addiu   $at, $at, lo(VwfWidths)
    addu    $at, $at, $t2
    lbu     $t3, 0($at)           ; adv = VwfWidths[idx]
    ori     $t1, $zero, 0x20
    beq     $t0, $t1, @@ascii_space
    nop

    ; Non-space printable ASCII: cap at MAX_SPRTS
    slti    $t1, $s2, MAX_SPRTS
    beqz    $t1, @@end_loop
    andi    $t4, $t2, 0x1F        ; col = idx & 31
    sll     $t4, $t4, 3           ; u = col * 8
    srl     $t5, $t2, 5           ; row_g = idx >> 5 (0..2)
    sll     $t6, $t5, 3           ; row_g * 8
    sll     $t5, $t5, 2           ; row_g * 4
    addu    $t5, $t6, $t5         ; row_g * 12
    addiu   $t5, $t5, FONT_V_BASE ; v = 84 + row_g * 12

    ; Write SPRT at $s7
    lh      $t6, 0x1C($s0)        ; r
    lh      $t7, 0x1E($s0)        ; g
    lh      $t8, 0x20($s0)        ; b
    lhu     $t9, 0x14($sp)        ; clut
    sb      $t6, 0x04($s7)
    sb      $t7, 0x05($s7)
    sb      $t8, 0x06($s7)
    sh      $s4, 0x08($s7)        ; x
    sh      $s3, 0x0A($s7)        ; y
    sb      $t4, 0x0C($s7)        ; u
    sb      $t5, 0x0D($s7)        ; v
    sh      $t9, 0x0E($s7)        ; clut
    sh      $t3, 0x10($s7)        ; w = adv
    ori     $t6, $zero, 12
    sh      $t6, 0x12($s7)        ; h = 12

    addiu   $s2, $s2, 1
    addiu   $s7, $s7, 0x14
@@ascii_space:
    j       @@loop
    addu    $s4, $s4, $t3         ; x += adv

@@skip_ctrl:
    j       @@loop
    nop

@@ascii_nl:
    addiu   $s1, $s1, 1
@@do_nl:
    lh      $t0, 0x1A($s0)        ; extra_y
    addiu   $s3, $s3, 12
    addu    $s3, $s3, $t0
    lh      $t1, 0x16($s0)        ; rows
    addiu   $s5, $s5, 1           ; row++
    lw      $s4, 0x0C($s0)        ; x = desc->x
    addiu   $t1, $t1, -1
    slt     $t1, $t1, $s5
    bnez    $t1, @@end_loop
    move    $s6, $zero
    j       @@loop
    nop

; --- 2-byte Shift-JIS fallback path ---
@@sjis_char:
    lbu     $t1, 1($s1)
    sll     $t0, $t0, 8
    or      $a0, $t0, $t1         ; code = (b0<<8)|b1
    ori     $t1, $zero, 0x8197    ; end code
    beq     $a0, $t1, @@end_loop
    ori     $t1, $zero, 0x81AB    ; newline code
    beq     $a0, $t1, @@sjis_nl
    nop
    addiu   $s1, $s1, 2

    ; Look up (u, v) in original 5 tables + 0x815B
    ; Table 1: 8140..8149 @ 800CB748
    addiu   $t0, $a0, 0x7EC0      ; code - 0x8140
    andi    $t0, $t0, 0xFFFF
    sltiu   $t1, $t0, 10
    beqz    $t1, @@sjis_t2
    sll     $t0, $t0, 2
    lui     $at, 0x800D
    addiu   $at, $at, -0x48B8     ; 0x800CB748
    j       @@sjis_load_uv
    addu    $at, $at, $t0
@@sjis_t2:
    ; Table 2: 824F..8258 @ 800CB770
    addiu   $t0, $a0, 0x7DB1      ; code - 0x824F
    andi    $t0, $t0, 0xFFFF
    sltiu   $t1, $t0, 10
    beqz    $t1, @@sjis_t3
    sll     $t0, $t0, 2
    lui     $at, 0x800D
    addiu   $at, $at, -0x4890     ; 0x800CB770
    j       @@sjis_load_uv
    addu    $at, $at, $t0
@@sjis_t3:
    ; Table 3: 8260..8279 @ 800CB798
    addiu   $t0, $a0, 0x7DA0      ; code - 0x8260
    andi    $t0, $t0, 0xFFFF
    sltiu   $t1, $t0, 26
    beqz    $t1, @@sjis_t4
    sll     $t0, $t0, 2
    lui     $at, 0x800D
    addiu   $at, $at, -0x4868     ; 0x800CB798
    j       @@sjis_load_uv
    addu    $at, $at, $t0
@@sjis_t4:
    ; Table 4: 829F..82F1 @ 800CB800
    addiu   $t0, $a0, 0x7D61      ; code - 0x829F
    andi    $t0, $t0, 0xFFFF
    sltiu   $t1, $t0, 83
    beqz    $t1, @@sjis_t5
    sll     $t0, $t0, 2
    lui     $at, 0x800D
    addiu   $at, $at, -0x4800     ; 0x800CB800
    j       @@sjis_load_uv
    addu    $at, $at, $t0
@@sjis_t5:
    ; Table 5: 8340..8396 @ 800CB94C
    addiu   $t0, $a0, 0x7CC0      ; code - 0x8340
    andi    $t0, $t0, 0xFFFF
    sltiu   $t1, $t0, 87
    beqz    $t1, @@sjis_t6
    sll     $t0, $t0, 2
    lui     $at, 0x800D
    addiu   $at, $at, -0x46B4     ; 0x800CB94C
    j       @@sjis_load_uv
    addu    $at, $at, $t0
@@sjis_t6:
    ; 0x815B @ 8010CD18
    ori     $t1, $zero, 0x815B
    bne     $a0, $t1, @@sjis_fallback
    nop
    lui     $at, 0x8011
    addiu   $at, $at, -0x32E8     ; 0x8010CD18
@@sjis_load_uv:
    lhu     $t4, 0($at)           ; u
    lhu     $t5, 2($at)           ; v
    j       @@sjis_emit
    nop
@@sjis_fallback:
    ori     $t4, $zero, 0x6C
    move    $t5, $zero
@@sjis_emit:
    slti    $t1, $s2, MAX_SPRTS
    beqz    $t1, @@end_loop
    lh      $t6, 0x1C($s0)        ; r
    lh      $t7, 0x1E($s0)        ; g
    lh      $t8, 0x20($s0)        ; b
    lhu     $t9, 0x14($sp)        ; clut
    sb      $t6, 0x04($s7)
    sb      $t7, 0x05($s7)
    sb      $t8, 0x06($s7)
    sh      $s4, 0x08($s7)
    sh      $s3, 0x0A($s7)
    sb      $t4, 0x0C($s7)
    sb      $t5, 0x0D($s7)
    sh      $t9, 0x0E($s7)
    ori     $t6, $zero, 12
    sh      $t6, 0x10($s7)        ; w = 12
    sh      $t6, 0x12($s7)        ; h = 12
    addiu   $s2, $s2, 1
    addiu   $s7, $s7, 0x14

    ; Advance SJIS column / row
    lh      $t0, 0x14($s0)        ; cols
    addiu   $s6, $s6, 1
    addiu   $t0, $t0, -1
    slt     $t0, $t0, $s6
    beqz    $t0, @@sjis_next_col
    nop
    lh      $t0, 0x1A($s0)        ; extra_y
    addiu   $s3, $s3, 12
    addu    $s3, $s3, $t0
    lh      $t1, 0x16($s0)        ; rows
    addiu   $s5, $s5, 1
    lw      $s4, 0x0C($s0)
    addiu   $t1, $t1, -1
    slt     $t1, $t1, $s5
    beqz    $t1, @@loop
    move    $s6, $zero
    j       @@end_loop
    sw      $s2, 0x10($sp)        ; overflow return = sprt_i
@@sjis_next_col:
    lh      $t0, 0x18($s0)        ; extra_x
    addiu   $s4, $s4, 12
    j       @@loop
    addu    $s4, $s4, $t0

@@sjis_nl:
    j       @@do_nl
    addiu   $s1, $s1, 2

; --- Finalize: store count, link SPRT chain ---
@@end_loop:
    sll     $t0, $fp, 3
    lui     $at, COUNT_HI
    addiu   $at, $at, COUNT_LO
    addu    $at, $at, $t0
    sw      $s2, 0($at)

    slti    $v0, $s2, 2
    bnez    $v0, @@ret
    lw      $s0, 0x18($sp)        ; slot_base
    addiu   $s1, $s2, -1          ; link count = sprt_i - 1
@@link_loop:
    move    $a0, $s0
    jal     FN_catPrim
    addiu   $a1, $s0, 0x14
    addiu   $s1, $s1, -1
    bnez    $s1, @@link_loop
    addiu   $s0, $s0, 0x14
    jal     FN_termPrim
    move    $a0, $s0

@@ret:
    lw      $v0, 0x10($sp)
    lw      $ra, 0x44($sp)
    lw      $fp, 0x40($sp)
    lw      $s7, 0x3C($sp)
    lw      $s6, 0x38($sp)
    lw      $s5, 0x34($sp)
    lw      $s4, 0x30($sp)
    lw      $s3, 0x2C($sp)
    lw      $s2, 0x28($sp)
    lw      $s1, 0x24($sp)
    lw      $s0, 0x20($sp)
    jr      $ra
    addiu   $sp, $sp, 0x48

; 96-byte advance width table for ASCII 0x20..0x7F
.align 4
VwfWidths:
    .incbin WIDTHS_BIN
.if org() > 0x80015DA0
    .error "DrawTextString + VwfWidths overflowed into DrawTextNumber"
.endif

; ---------------------------------------------------------------------------
; 5. DrawTextNumber(desc *a0, s16 slot a1) @ 0x80015DA0
; ---------------------------------------------------------------------------
.org 0x80015DA0
DrawTextNumber:
    addiu   $sp, $sp, -0x40
    sw      $ra, 0x3C($sp)
    sw      $s7, 0x38($sp)
    sw      $s6, 0x34($sp)
    sw      $s5, 0x30($sp)
    sw      $s4, 0x2C($sp)
    sw      $s3, 0x28($sp)
    sw      $s2, 0x24($sp)
    sw      $s1, 0x20($sp)
    sw      $s0, 0x1C($sp)

    move    $s0, $a0              ; desc*
    sll     $s5, $a1, 16
    sra     $s5, $s5, 16          ; slot (s16)

    ; Compute slot_ptr ($s7) and save slot_base in 0x10($sp)
    sll     $t0, $s5, 3
    lui     $at, ACTIVE_HI
    addiu   $at, $at, ACTIVE_LO
    addu    $at, $at, $t0
    lw      $v0, 0($at)
    sll     $t1, $s5, 2
    addu    $t1, $t1, $s5
    sll     $t1, $t1, 8           ; slot * 0x500
    beqz    $v0, @@n_buf0
    nop
    lui     $s7, BUF1_HI
    addiu   $s7, $s7, BUF1_LO
    j       @@n_got_buf
    addu    $s7, $s7, $t1
@@n_buf0:
    lui     $s7, BUF0_HI
    addiu   $s7, $s7, BUF0_LO
    addu    $s7, $s7, $t1
@@n_got_buf:
    sw      $s7, 0x14($sp)

    ; Preload clut halfword -> 0x10($sp)
    lh      $t0, 0x22($s0)
    lui     $at, CLUT_HI
    addiu   $at, $at, CLUT_LO
    sll     $t0, $t0, 1
    addu    $at, $at, $t0
    lhu     $t0, 0($at)
    nop
    sh      $t0, 0x10($sp)

    ; Compute val = desc->num % 1000
    lw      $s4, 0($s0)
    ori     $t0, $zero, 1000
    div     $s4, $t0
    mfhi    $s4                   ; val (0..999)

    lw      $s3, 0x0C($s0)        ; x
    lw      $s1, 0x10($s0)        ; y
    move    $s2, $zero            ; sprt count
    move    $s6, $zero            ; started flag

    ; --- Hundreds digit (if mode >= 3) ---
    ori     $t0, $zero, 100
    div     $s4, $t0
    mflo    $t2                   ; d0
    mfhi    $s4                   ; rem
    lh      $t0, 0x04($s0)        ; mode (digits)
    nop
    slti    $t1, $t0, 3
    bnez    $t1, @@tens
    nop
    beqz    $t2, @@h_adv
    nop
    ori     $s6, $zero, 1
    jal     @@emit_digit
    move    $a0, $t2
@@h_adv:
    lh      $t0, 0x18($s0)
    addiu   $s3, $s3, 12
    addu    $s3, $s3, $t0

    ; --- Tens digit (if mode >= 2) ---
@@tens:
    ori     $t0, $zero, 10
    div     $s4, $t0
    mflo    $t2                   ; d1
    mfhi    $s4                   ; d2
    lh      $t0, 0x04($s0)
    nop
    slti    $t1, $t0, 2
    bnez    $t1, @@ones
    nop
    bnez    $t2, @@t_draw
    nop
    beqz    $s6, @@t_adv
    nop
@@t_draw:
    jal     @@emit_digit
    move    $a0, $t2
@@t_adv:
    lh      $t0, 0x18($s0)
    addiu   $s3, $s3, 12
    addu    $s3, $s3, $t0

    ; --- Ones digit (if mode >= 1) ---
@@ones:
    lh      $t0, 0x04($s0)
    nop
    blez    $t0, @@n_finish
    nop
    jal     @@emit_digit
    move    $a0, $s4

@@n_finish:
    sll     $t0, $s5, 3
    lui     $at, COUNT_HI
    addiu   $at, $at, COUNT_LO
    addu    $at, $at, $t0
    sw      $s2, 0($at)

    slti    $v0, $s2, 2
    bnez    $v0, @@n_ret
    lw      $s0, 0x14($sp)
    addiu   $s1, $s2, -1
@@n_link:
    move    $a0, $s0
    jal     FN_catPrim
    addiu   $a1, $s0, 0x14
    addiu   $s1, $s1, -1
    bnez    $s1, @@n_link
    addiu   $s0, $s0, 0x14
    jal     FN_termPrim
    move    $a0, $s0

@@n_ret:
    move    $v0, $zero
    lw      $ra, 0x3C($sp)
    lw      $s7, 0x38($sp)
    lw      $s6, 0x34($sp)
    lw      $s5, 0x30($sp)
    lw      $s4, 0x2C($sp)
    lw      $s3, 0x28($sp)
    lw      $s2, 0x24($sp)
    lw      $s1, 0x20($sp)
    lw      $s0, 0x1C($sp)
    jr      $ra
    addiu   $sp, $sp, 0x40

; Helper: emit digit $a0 (0..9) at ($s3, $s1) into $s7, increment $s2 and $s7
@@emit_digit:
    sll     $t0, $a0, 2
    lui     $at, 0x800D
    addiu   $at, $at, -0x4890     ; 0x800CB770 digits table
    addu    $at, $at, $t0
    lhu     $t4, 0($at)           ; u
    lhu     $t5, 2($at)           ; v
    lh      $t6, 0x1C($s0)        ; r
    lh      $t7, 0x1E($s0)        ; g
    lh      $t8, 0x20($s0)        ; b
    lhu     $t9, 0x10($sp)        ; clut
    sb      $t6, 0x04($s7)
    sb      $t7, 0x05($s7)
    sb      $t8, 0x06($s7)
    sh      $s3, 0x08($s7)
    sh      $s1, 0x0A($s7)
    sb      $t4, 0x0C($s7)
    sb      $t5, 0x0D($s7)
    sh      $t9, 0x0E($s7)
    ori     $t6, $zero, 12
    sh      $t6, 0x10($s7)        ; w = 12
    sh      $t6, 0x12($s7)        ; h = 12
    addiu   $s2, $s2, 1
    jr      $ra
    addiu   $s7, $s7, 0x14
.if org() > 0x80015FD4
    .error "DrawTextNumber overflowed past 0x80015FD4"
.endif

; ---------------------------------------------------------------------------
; 6. AddText(u_long *ot a0, s16 slot a1) @ 0x80016498
; ---------------------------------------------------------------------------
.org 0x80016498
AddText:
    addiu   $sp, $sp, -0x20
    sw      $ra, 0x18($sp)
    sw      $s1, 0x14($sp)
    sw      $s0, 0x10($sp)

    move    $s1, $a0              ; ot
    sll     $s0, $a1, 16
    sra     $s0, $s0, 16          ; slot (s16)

    sll     $t0, $s0, 3
    lui     $at, COUNT_HI
    addiu   $at, $at, COUNT_LO
    addu    $at, $at, $t0
    lw      $v0, 0($at)           ; count
    lui     $t2, ACTIVE_HI
    blez    $v0, @@a_ret          ; safe no-op when count == 0
    addiu   $t2, $t2, ACTIVE_LO

    addu    $t2, $t2, $t0
    lw      $v1, 0($t2)           ; active buf (0 or 1)
    sll     $t1, $s0, 2
    addu    $t1, $t1, $s0
    sll     $t1, $t1, 8           ; slot * 0x500
    beqz    $v1, @@a_buf0
    nop
    lui     $a1, BUF1_HI
    addiu   $a1, $a1, BUF1_LO
    j       @@a_got_buf
    addu    $a1, $a1, $t1
@@a_buf0:
    lui     $a1, BUF0_HI
    addiu   $a1, $a1, BUF0_LO
    addu    $a1, $a1, $t1
@@a_got_buf:
    ; last = first + (count - 1) * 0x14
    addiu   $v0, $v0, -1
    sll     $a2, $v0, 2
    addu    $a2, $a2, $v0
    sll     $a2, $a2, 2
    addu    $a2, $a1, $a2
    jal     FN_addPrims
    move    $a0, $s1

    ; Add DR_MODE packet for this slot
    sll     $t0, $s0, 1
    addu    $t0, $t0, $s0
    sll     $t0, $t0, 2           ; slot * 12
    lui     $t1, DRMODE_HI
    addiu   $t1, $t1, DRMODE_LO
    addu    $a1, $t1, $t0
    jal     FN_catPrim
    move    $a0, $s1

@@a_ret:
    lw      $ra, 0x18($sp)
    lw      $s1, 0x14($sp)
    lw      $s0, 0x10($sp)
    jr      $ra
    addiu   $sp, $sp, 0x20
.if org() > 0x80016560
    .error "AddText overflowed past 0x80016560"
.endif

.include "asm/phase7.asm"

.close
