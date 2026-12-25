; Falcata PS1 Phase 7 UI labels, cell lists, sentences, keyboard, and movie captions
; Included by asm/vwf.asm (assembled with: armips asm/vwf.asm -erroronwarning)
;
; Dedicated BSS variables in 0x801D4380..0x801D43FF (zeroed by _start, below DrawText BUF1 0x801D4400):
;   0x801D4380  s32 g_movie_idx   (-1 or 0..20)
;   0x801D4384  s32 g_movie_frame (0-based frame counter in current movie)
;   0x801D4388  s16 g_mc_idx1
;   0x801D438A  s16 g_mc_idx2
;   0x801D438C  s16 g_mc_idx3
;   0x801D438E  s16 g_mc_y0
;   0x801D4390  DR_MODE (12B) + TILE (16B) + TILE2 (16B) + OT (4B) + DRAWENV (92B? wait: use stack for DRAWENV!)
;
; Reserved DrawText slots (game uses 0..52 max):
;   54 = primary sentence (notice, goodbye_0, fallen, raid_trapped, trade_ask, recruit_ask, mc_err_1, name_prompt)
;   55 = secondary sentence (goodbye_1, raid_must, spend_ask, mc_err_2)
;   56 = tertiary sentence (raid_ask, mc_err_3 / mc_err Yes)
;   57 = mc_err "/"
;   58 = mc_err "No"
;   59 = movie caption scratch

P7_RAM_HI       equ 0x801D
P7_RAM_LO       equ 0x4380

FN_ClearOTag    equ 0x800B3AB4
FN_DrawOTag     equ 0x800B3BB4
FN_PutDrawEnv   equ 0x800B3C0C
FN_DrawSync     equ 0x800B3950
FN_SetDefDrawEnv equ 0x800B8550
FN_SetTile      equ 0x800B5D9C
FN_SetSprt_p7   equ 0x800B5DC4

; Panel IDs matching PANEL_ORDER in tools/phase7_data.py
PANEL_CONFIRM_BOX    equ 0
PANEL_MENU_SYSTEM    equ 1
PANEL_MENU_PLOT      equ 2
PANEL_MENU_PARTY     equ 3
PANEL_MENU_TALK      equ 4
PANEL_CHOICE_VISIT   equ 5
PANEL_CHOICE_CAPTURE equ 6
PANEL_FEAST_SILVER   equ 7
PANEL_PLOT_SILVER    equ 8
PANEL_SILVER_SMALL   equ 9
PANEL_ITEM_PANEL1    equ 10
PANEL_ITEM_PANEL2    equ 11
PANEL_STATUS_PANEL   equ 12
PANEL_TRADE_PANEL    equ 13
PANEL_TRADE_YN       equ 14
PANEL_SPEND_MAX      equ 15
PANEL_INVITE_SILVER  equ 16
PANEL_RECRUIT_YN     equ 17
PANEL_RAID_LABELS    equ 18

; Sentence IDs matching SENTENCE_IDS in tools/phase7_data.py
SID_GOODBYE_0     equ 23
SID_GOODBYE_1     equ 24
SID_FALLEN        equ 25
SID_RAID_TRAPPED  equ 26
SID_RAID_MUST     equ 27
SID_RAID_ASK      equ 28
SID_TRADE_ASK     equ 29
SID_SPEND_ASK     equ 30
SID_RECRUIT_ASK   equ 31
SID_MC_ERR_1      equ 32
SID_MC_ERR_2      equ 39
SID_MC_ERR_3      equ 43
SID_MC_YES        equ 45
SID_MC_SLASH      equ 46
SID_MC_NO         equ 47

; ===========================================================================
; DATA BLOBS IN VACATED EXE REGIONS
; ===========================================================================
.org 0x80012D0C
LabelsData:
    .incbin LABELS_BIN
.if org() > 0x80013034
    .error "LabelsData overflowed 0x80013034"
.endif

.org 0x800A97A0
SentencesData:
    .incbin SENTENCES_BIN
.align 4
; HookKbdCheckDup(buf $a0, entity_idx $a1, slot_idx $a2):
; Strips trailing spaces (0x20) to NUL before 0x800B29F4's 16-byte duplicate-name check.
HookKbdCheckDup:
    ori     $t0, $zero, 14
    sb      $zero, 15($a0)
@@kcd_loop:
    addu    $t1, $a0, $t0
    lbu     $t2, 0($t1)
    nop
    beqz    $t2, @@kcd_next
    ori     $v0, $zero, 0x20
    bne     $t2, $v0, @@kcd_done
    nop
    sb      $zero, 0($t1)
@@kcd_next:
    addiu   $t0, $t0, -1
    bgez    $t0, @@kcd_loop
    nop
@@kcd_done:
    j       0x800B29F4
    nop
.if org() > 0x800A9CA4
    .error "SentencesData + HookKbdCheckDup overflowed 0x800A9CA4"
.endif

.org 0x80016138
MoviesHdr:
    .incbin MOVIES_HDR_BIN
.if org() > 0x80016498
    .error "MoviesHdr overflowed 0x80016498"
.endif

; ===========================================================================
; 1. CELL LIST PITCH 13px -> 12px & EVENT_ITEMS NAME SLOTS
; ===========================================================================
.org 0x800A1CD0
    nop                             ; title_main: 12*col + 0x73
.org 0x800A1E8C
    nop                             ; title_opts1: 12*col + 0x66
.org 0x800A2010
    nop                             ; title_opts2: 12*col + 0x6C
.org 0x800A4AD8
    ori     $v1, $zero, 0x59        ; confirm: 12*col + 0x59

; title_opts1 row 2 ("1 2 3 4"): shift highlight cells 0,2,4,6 -> 1,3,5,7 (centered in 9-cell box)
.org 0x800A26F8
    sh      $v0, 0x9A($a0)
.org 0x800A270C
    sh      $v0, 0x9E($a0)
.org 0x800A2720
    sh      $v0, 0xA2($a0)
.org 0x800A2734
    sh      $v0, 0xA6($a0)

; music_list KanjiFntOpen: align x=32 (0x20), w=256 (0x100) to sky panel (32..287)
.org 0x8001833C
    ori     $a0, $zero, 0x20
.org 0x80018344
    ori     $a2, $zero, 0x100
; music_list KanjiFntPrint: center each title inside sky panel via HookMusicPrint (keeps 80018CB4 + $v0 for cover_hook.lua)
.org 0x80018CB4
    jal     HookMusicPrint

; battle banner enemy force x: 184 (0xB8) -> 190 (0xBE) to clear DEF icon
.org 0x8010CDC2
    .dh     190

; event_items name slots (tbl/name_slots.json): force [0,0], item [38,1]
.org 0x8002D3FC
    addiu   $v0, $s4, 0x5E          ; item x = win_x + 0x38 + 38
.org 0x8002D404
    addiu   $v0, $s6, 0x14          ; item y = win_y + 8 + 12 (row 1)
.org 0x8002D47C
    addiu   $v0, $s4, 0x38          ; force x = win_x + 0x38 (row 0)

; ===========================================================================
; 2. CORE HELPERS (Region B: 0x80015FD4..0x80016138, after DrawTextNumber)
; ===========================================================================
.org 0x80015FD4

; ApplyLabels(prims_base $a0, panel_id $a1)
; Preserves ALL caller registers ($a0,$a1,$v0,$v1,$t0..$t5,$s0..$s7,$ra).
ApplyLabels:
    addiu   $sp, $sp, -0x20
    sw      $v0, 0x00($sp)
    sw      $v1, 0x04($sp)
    sw      $t0, 0x08($sp)
    sw      $t1, 0x0C($sp)
    sw      $t2, 0x10($sp)
    sw      $t3, 0x14($sp)
    sw      $t4, 0x18($sp)
    sw      $t5, 0x1C($sp)

    lui     $t0, hi(LabelsData)
    addiu   $t0, $t0, lo(LabelsData)
    sll     $v0, $a1, 1
    addu    $t1, $t0, $v0
    lhu     $v0, 0x88($t1)
    nop
    addu    $t0, $t0, $v0
@@al_loop:
    lhu     $t1, 0($t0)
    ori     $v0, $zero, 0xFFFF
    beq     $t1, $v0, @@al_done
    addu    $t2, $a0, $t1
    lbu     $t3, 2($t0)             ; u
    lbu     $t4, 3($t0)             ; v
    lbu     $t5, 4($t0)             ; px
    lbu     $v1, 5($t0)             ; orig_count
    sb      $t3, 0x0C($t2)
    sb      $t4, 0x0D($t2)
    sh      $t5, 0x10($t2)
    bnez    $t5, @@al_h12
    ori     $v0, $zero, 12
    move    $v0, $zero
@@al_h12:
    sh      $v0, 0x12($t2)
    lb      $t3, 6($t0)             ; dx
    lb      $t4, 7($t0)             ; dy
    beqz    $t3, @@al_nodx
    nop
    lh      $v0, 0x08($t2)
    nop
    addu    $v0, $v0, $t3
    sh      $v0, 0x08($t2)
@@al_nodx:
    beqz    $t4, @@al_nody
    nop
    lh      $v0, 0x0A($t2)
    nop
    addu    $v0, $v0, $t4
    sh      $v0, 0x0A($t2)
@@al_nody:
    addiu   $v1, $v1, -1
    blez    $v1, @@al_next
    addiu   $t2, $t2, 0x14
@@al_clr:
    sh      $zero, 0x10($t2)
    sh      $zero, 0x12($t2)
    addiu   $v1, $v1, -1
    bnez    $v1, @@al_clr
    addiu   $t2, $t2, 0x14
@@al_next:
    j       @@al_loop
    addiu   $t0, $t0, 8
@@al_done:
    lw      $v0, 0x00($sp)
    lw      $v1, 0x04($sp)
    lw      $t0, 0x08($sp)
    lw      $t1, 0x0C($sp)
    lw      $t2, 0x10($sp)
    lw      $t3, 0x14($sp)
    lw      $t4, 0x18($sp)
    lw      $t5, 0x1C($sp)
    jr      $ra
    addiu   $sp, $sp, 0x20

; McDrawOne(mc_idx $a0 (0..15), slot $a1, y $a2, rgb $a3)
McDrawOne:
    lui     $t1, hi(SentencesData)
    addiu   $t1, $t1, lo(SentencesData)
    addu    $t2, $t1, $a0
    lbu     $t2, 0x60($t2)          ; centered x from mc_x[mc_idx]
    addiu   $v0, $a0, SID_MC_ERR_1
    sll     $v0, $v0, 1
    addu    $v1, $t1, $v0
    lhu     $v0, 0($v1)
    move    $t0, $a3                ; rgb
    move    $a3, $a2                ; y
    move    $a2, $t2                ; x
    j       DrawSentenceXY
    addu    $a0, $t1, $v0           ; str_ptr

.if org() > 0x80016138
    .error "ApplyLabels + McDrawOne overflowed into MoviesHdr at 0x80016138"
.endif

; ===========================================================================
; 3. COMMAND WINDOW HEADER (80047870) + REGION C HELPERS (80047968..80047B48)
; ===========================================================================
.org 0x800478FC
    ; $v1 = cmd index (0..6), $a1 = header struct
    ori     $v0, $zero, 6
    sltu    $v0, $v0, $v1
    bnez    $v0, @@cmd_ask
    sll     $v0, $v1, 2
    lui     $at, hi(LabelsData)
    addiu   $at, $at, lo(LabelsData)
    addu    $at, $at, $v0
    lbu     $v0, 0($at)             ; u
    lbu     $v1, 1($at)             ; v
    lbu     $a0, 2($at)             ; px
    sh      $v0, 0x78($a1)
    sh      $v1, 0x7A($a1)
    sh      $a0, 0x80($a1)
    lhu     $v0, 0x14($a1)
    nop
    addiu   $v0, $v0, 0x2C          ; question x = win_x + 44
    sh      $v0, 0x38($a1)
@@cmd_ask:
    lh      $v1, 4($a1)             ; ask index (0..15)
    ori     $v0, $zero, 12
    sh      $v0, 0x86($a1)          ; h = 12
    ori     $v0, $zero, 15
    sltu    $v0, $v0, $v1
    bnez    $v0, @@cmd_ret
    sll     $v0, $v1, 2
    lui     $at, hi(LabelsData + 0x1C)
    addiu   $at, $at, lo(LabelsData + 0x1C)
    addu    $at, $at, $v0
    lbu     $v0, 0($at)             ; u
    lbu     $v1, 1($at)             ; v
    lbu     $a0, 2($at)             ; px
    sh      $v0, 0x7C($a1)
    sh      $v1, 0x7E($a1)
    sh      $a0, 0x84($a1)
@@cmd_ret:
    jr      $ra
    nop

; --- Region C helpers inside vacated 0x80047984..0x80047B48 ---

; DrawSentenceXY(str_ptr $a0, slot $a1, x $a2, y $a3, rgb_packed $t0)
; rgb_packed: 0x000000RR (same value for r,g,b; clut=0)
DrawSentenceXY:
    addiu   $sp, $sp, -0x38
    sw      $ra, 0x34($sp)
    sw      $zero, 0x10($sp)
    sh      $zero, 0x14($sp)
    sw      $a0,   0x18($sp)        ; str_ptr
    sw      $a2,   0x1C($sp)        ; x
    sw      $a3,   0x20($sp)        ; y
    ori     $v0, $zero, 40
    sh      $v0,   0x24($sp)        ; cols = 40
    ori     $v0, $zero, 3
    sh      $v0,   0x26($sp)        ; rows = 3
    sh      $zero, 0x28($sp)        ; extra_x = 0
    sh      $zero, 0x2A($sp)        ; extra_y = 0
    sh      $t0,   0x2C($sp)        ; r
    sh      $t0,   0x2E($sp)        ; g
    sh      $t0,   0x30($sp)        ; b
    sh      $zero, 0x32($sp)        ; clut = 0
    jal     DrawText
    addiu   $a0, $sp, 0x10
    lw      $ra, 0x34($sp)
    nop
    jr      $ra
    addiu   $sp, $sp, 0x38

; ClearSlot(slot $a0): sets SPRT_COUNT[slot] = 0
ClearSlot:
    sll     $v0, $a0, 3
    lui     $at, COUNT_HI
    addiu   $at, $at, COUNT_LO
    addu    $at, $at, $v0
    jr      $ra
    sw      $zero, 0($at)

; HookPartySetup: called at 800A3D7C ($a1 = sprt base-0x78, $s3 = row 0..5)
HookPartySetup:
    sll     $v0, $s3, 2
    lui     $at, hi(LabelsData + 0x5C)
    addiu   $at, $at, lo(LabelsData + 0x5C)
    addu    $at, $at, $v0
    lbu     $v0, 0($at)             ; u
    lbu     $v1, 1($at)             ; v
    lbu     $a0, 2($at)             ; px
    sb      $v0, 0x84($a1)
    sb      $v1, 0x85($a1)
    sh      $a0, 0x88($a1)
    ori     $v0, $zero, 12
    jr      $ra
    sh      $v0, 0x8A($a1)

; HookCatAndAdd54(ot $a0, dr_mode $a1) -> catPrim + AddText(ot, 54)
HookCatAndAdd54:
    addiu   $sp, $sp, -0x18
    sw      $ra, 0x14($sp)
    sw      $s0, 0x10($sp)
    jal     FN_catPrim
    move    $s0, $a0
    move    $a0, $s0
    jal     AddText
    ori     $a1, $zero, 54
    lw      $ra, 0x14($sp)
    lw      $s0, 0x10($sp)
    jr      $ra
    addiu   $sp, $sp, 0x18

; HookCatAndAdd55(ot $a0, dr_mode $a1) -> catPrim + AddText(ot, 55)
HookCatAndAdd55:
    addiu   $sp, $sp, -0x18
    sw      $ra, 0x14($sp)
    sw      $s0, 0x10($sp)
    jal     FN_catPrim
    move    $s0, $a0
    move    $a0, $s0
    jal     AddText
    ori     $a1, $zero, 55
    lw      $ra, 0x14($sp)
    lw      $s0, 0x10($sp)
    jr      $ra
    addiu   $sp, $sp, 0x18

; HookNamePromptDraw($a0 = str_addr, $a1 = x, $a2 = y) -> DrawSentenceXY(str, 54, x, y, 0x7f)
HookNamePromptDraw:
    move    $a3, $a2
    move    $a2, $a1
    ori     $a1, $zero, 54
    j       DrawSentenceXY
    ori     $t0, $zero, 0x7F

; HookNameCursorX($t0 = name_entry state): returns VWF x = 0x99 + sum widths[0..cursor-1] in $v0
; (0xA0 - 7 so the 16px arrow's center tip at +8px aligns dead-center over the active VWF char)
HookNameCursorX:
    lh      $v1, 0x1C($t0)          ; cursor index
    ori     $v0, $zero, 0x99
    blez    $v1, @@ncx_done
    addiu   $a0, $t0, 0x5C          ; buf ptr
    lui     $a1, hi(VwfWidths)
    addiu   $a1, $a1, lo(VwfWidths)
@@ncx_loop:
    lbu     $t1, 0($a0)
    nop
    sltiu   $t2, $t1, 0x20
    bnez    $t2, @@ncx_def
    addiu   $t1, $t1, -0x20
    addu    $t2, $a1, $t1
    lbu     $t1, 0($t2)
    j       @@ncx_add
    nop
@@ncx_def:
    ori     $t1, $zero, 6
@@ncx_add:
    addu    $v0, $v0, $t1
    addiu   $v1, $v1, -1
    bnez    $v1, @@ncx_loop
    addiu   $a0, $a0, 1
@@ncx_done:
    jr      $ra
    nop

; HookNoticeHeight: $v0 = notice case, $t1 = 9 on entry -> set $t1 = 18 for case == 2 or 10 <= case <= 22
HookNoticeHeight:
    ori     $at, $zero, 2
    beq     $v0, $at, @@nh_two
    addiu   $at, $v0, -10
    sltiu   $at, $at, 13
    beqz    $at, @@nh_ret
    nop
@@nh_two:
    ori     $t1, $zero, 18
@@nh_ret:
    j       0x8002E998
    nop

.if org() > 0x80047B48
    .error "Region C helpers overflowed 0x80047B48"
.endif

; ===========================================================================
; 4. LABEL PANEL HOOKS
; ===========================================================================

; 4a. confirm_box (8002FB1C)
.org 0x8002FB48
    move    $a0, $a1
    j       ApplyLabels
    ori     $a1, $zero, PANEL_CONFIRM_BOX

; 4b. menu_system (8003077C)
.org 0x800307A8
    move    $a0, $a1
    j       ApplyLabels
    ori     $a1, $zero, PANEL_MENU_SYSTEM

; 4c. menu_talk (8003BB0C)
.org 0x8003BB38
    move    $a0, $a1
    j       ApplyLabels
    ori     $a1, $zero, PANEL_MENU_TALK

; 4d. menu_plot (8003D300)
.org 0x8003D32C
    move    $a0, $a1
    j       ApplyLabels
    ori     $a1, $zero, PANEL_MENU_PLOT

; 4e. menu_party (8003EF00) + HookKbdCellSize in vacated 8003EF38..8003EF98
.org 0x8003EF2C
    move    $a0, $a1
    j       ApplyLabels
    ori     $a1, $zero, PANEL_MENU_PARTY

; HookKbdCellSize: $a1 = sprt base-0x9C, $v1 = ptr to (u, pad, v, w_override), $v0 = 12
HookKbdCellSize:
    lbu     $t0, 3($v1)
    lbu     $t1, 1($v1)
    sh      $v0, 0xAE($a1)
    beqz    $t0, @@kcs_def
    sh      $v0, 0xAC($a1)
    sh      $t0, 0xAC($a1)
    lh      $t2, 0xA4($a1)
    nop
    addu    $t2, $t2, $t1
    sh      $t2, 0xA4($a1)
@@kcs_def:
    jr      $ra
    nop
.if org() > 0x8003EF98
    .error "menu_party + HookKbdCellSize overflowed 0x8003EF98"
.endif

; 4f. choice_visit (80033DFC..80033E48, base $t0, leaf func)
.org 0x80033DFC
    addiu   $sp, $sp, -0x10
    sw      $ra, 0x00($sp)
    sw      $a0, 0x04($sp)
    sw      $a1, 0x08($sp)
    move    $a0, $t0
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_CHOICE_VISIT
    lw      $ra, 0x00($sp)
    lw      $a0, 0x04($sp)
    lw      $a1, 0x08($sp)
    j       0x80033E4C
    addiu   $sp, $sp, 0x10

; 4g. choice_capture (80039164..800391D4, base $t1, leaf func)
.org 0x80039164
    addiu   $sp, $sp, -0x10
    sw      $ra, 0x00($sp)
    sw      $a0, 0x04($sp)
    sw      $a1, 0x08($sp)
    move    $a0, $t1
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_CHOICE_CAPTURE
    lw      $ra, 0x00($sp)
    lw      $a0, 0x04($sp)
    lw      $a1, 0x08($sp)
    j       0x800391D4
    addiu   $sp, $sp, 0x10

; 4h. feast_silver (8003BCEC..8003BD28, base $a1, leaf func)
.org 0x8003BCEC
    addiu   $sp, $sp, -0x10
    sw      $ra, 0x00($sp)
    sw      $a0, 0x04($sp)
    sw      $a1, 0x08($sp)
    move    $a0, $a1
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_FEAST_SILVER
    lw      $ra, 0x00($sp)
    lw      $a0, 0x04($sp)
    lw      $a1, 0x08($sp)
    j       0x8003BD28
    addiu   $sp, $sp, 0x10

; 4i. plot_silver (8003D554..8003D5A0, base $a1, leaf func)
.org 0x8003D554
    addiu   $sp, $sp, -0x10
    sw      $ra, 0x00($sp)
    sw      $a0, 0x04($sp)
    sw      $a1, 0x08($sp)
    move    $a0, $a1
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_PLOT_SILVER
    lw      $ra, 0x00($sp)
    lw      $a0, 0x04($sp)
    lw      $a1, 0x08($sp)
    j       0x8003D5A0
    addiu   $sp, $sp, 0x10

; 4j. silver_small (8003EB7C..8003EBAC, base $t0, leaf func)
.org 0x8003EB7C
    addiu   $sp, $sp, -0x10
    sw      $ra, 0x00($sp)
    sw      $a0, 0x04($sp)
    sw      $a1, 0x08($sp)
    move    $a0, $t0
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_SILVER_SMALL
    lw      $ra, 0x00($sp)
    lw      $a0, 0x04($sp)
    lw      $a1, 0x08($sp)
    j       0x8003EBAC
    addiu   $sp, $sp, 0x10

; 4k. item_panel1 (8003CDC0..8003CDF4 static + 8003CE38..8003CEB8 dynamic stat)
.org 0x8003CDC0
    addiu   $sp, $sp, -0x10
    sw      $ra, 0x00($sp)
    sw      $a0, 0x04($sp)
    sw      $a1, 0x08($sp)
    move    $a0, $a1
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_ITEM_PANEL1
    lw      $ra, 0x00($sp)
    lw      $a0, 0x04($sp)
    lw      $a1, 0x08($sp)
    j       0x8003CDF4
    addiu   $sp, $sp, 0x10

.org 0x8003CE3C
    ; $v1 = stat (0..2), $a1 = prims base; SPRT at 0x324($a1), clear 0x338($a1)
    ; 0x8003CE38 is `lh $v1, 0xa8($v0)` -> fill its load-delay slot before reading $v1.
    lui     $at, hi(LabelsData + 0x74)
    sltiu   $v0, $v1, 3
    beqz    $v0, 0x8003CEB8
    sll     $v0, $v1, 2
    addiu   $at, $at, lo(LabelsData + 0x74)
    addu    $at, $at, $v0
    lbu     $v0, 0($at)
    lbu     $v1, 1($at)
    lbu     $a0, 2($at)
    sb      $v0, 0x330($a1)
    sb      $v1, 0x331($a1)
    sh      $a0, 0x334($a1)
    ori     $v0, $zero, 12
    sh      $v0, 0x336($a1)
    sh      $zero, 0x348($a1)
    sh      $zero, 0x34A($a1)
    j       0x8003CEB8
    nop

; 4l. item_panel2 (8003F438..8003F484 static + 8003F49C dynamic Yes/No + 8003F51C dynamic stat)
.org 0x8003F438
    addiu   $sp, $sp, -0x10
    sw      $ra, 0x00($sp)
    sw      $a0, 0x04($sp)
    sw      $a1, 0x08($sp)
    move    $a0, $a1
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_ITEM_PANEL2
    lw      $ra, 0x00($sp)
    lw      $a0, 0x04($sp)
    lw      $a1, 0x08($sp)
    j       0x8003F484
    addiu   $sp, $sp, 0x10

.org 0x8003F49C
    ; $v0 = owned (0=No, !=0=Yes), SPRT at 0x2D4($a1), clear 0x2E8($a1)
    ; Exactly 14 instructions (0x8003F49C..0x8003F4D0), falling through to 0x8003F4D4.
    sltu    $v0, $zero, $v0
    sll     $v0, $v0, 2
    lui     $at, hi(LabelsData + 0x80)
    addiu   $at, $at, lo(LabelsData + 0x80)
    addu    $at, $at, $v0
    lbu     $v0, 0($at)
    lbu     $v1, 1($at)
    lbu     $a0, 2($at)
    sb      $v0, 0x2E0($a1)
    sb      $v1, 0x2E1($a1)
    sh      $a0, 0x2E4($a1)
    ori     $v0, $zero, 12
    sh      $v0, 0x2E6($a1)
    sw      $zero, 0x2F8($a1)
.if org() > 0x8003F4D4
    .error "item_panel2 Yes/No patch overflowed 0x8003F4D4"
.endif

.org 0x8003F51C
    ; $v1 = stat (0..2), SPRT at 0x374($a1), clear 0x388($a1)
    ; 0x8003F518 is `lh $v1, 0xa8($v0)` -> fill its load-delay slot before reading $v1.
    lui     $at, hi(LabelsData + 0x74)
    sltiu   $v0, $v1, 3
    beqz    $v0, 0x8003F598
    sll     $v0, $v1, 2
    addiu   $at, $at, lo(LabelsData + 0x74)
    addu    $at, $at, $v0
    lbu     $v0, 0($at)
    lbu     $v1, 1($at)
    lbu     $a0, 2($at)
    sb      $v0, 0x380($a1)
    sb      $v1, 0x381($a1)
    sh      $a0, 0x384($a1)
    ori     $v0, $zero, 12
    sh      $v0, 0x386($a1)
    sh      $zero, 0x398($a1)
    sh      $zero, 0x39A($a1)
    j       0x8003F598
    nop

; 4m. status_panel (80040E20..80040F60, base $t1, leaf func) + HookKbdMove in vacated 80040E50..80040F60
.org 0x80040E20
    addiu   $sp, $sp, -0x10
    sw      $ra, 0x00($sp)
    sw      $a0, 0x04($sp)
    sw      $a1, 0x08($sp)
    move    $a0, $t1
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_STATUS_PANEL
    lw      $ra, 0x00($sp)
    lw      $a0, 0x04($sp)
    lw      $a1, 0x08($sp)
    jr      $ra
    addiu   $sp, $sp, 0x10

; HookKbdMove(state $a0): moves col/row with pad bits 1=U,2=D,4=L,8=R skipping empty cells
HookKbdMove:
    addiu   $sp, $sp, -0x20
    sw      $ra, 0x1C($sp)
    sw      $s0, 0x18($sp)
    sw      $s1, 0x14($sp)
    sw      $s2, 0x10($sp)
    sw      $s3, 0x0C($sp)
    move    $s0, $a0
    lw      $s3, 0x08($s0)          ; pad bits
    lh      $s1, 0x14($s0)          ; col (0..19)
    lh      $s2, 0x16($s0)          ; row (0..11)

    ; Horizontal step: dx = -1 (Left=4) or +1 (Right=8)
    andi    $v0, $s3, 4
    bnez    $v0, @@km_h_go
    addiu   $t2, $zero, -1
    andi    $v0, $s3, 8
    beqz    $v0, @@km_v
    ori     $t2, $zero, 1
@@km_h_go:
    ori     $t3, $zero, 20
@@km_h_lp:
    addu    $s1, $s1, $t2
    bgez    $s1, @@km_h_hi
    nop
    ori     $s1, $zero, 19
@@km_h_hi:
    slti    $v0, $s1, 20
    bnez    $v0, @@km_h_chk
    nop
    move    $s1, $zero
@@km_h_chk:
    move    $a1, $s1
    jal     KbdIsValid
    move    $a2, $s2
    bnez    $v0, @@km_v
    addiu   $t3, $t3, -1
    bnez    $t3, @@km_h_lp
    nop

    ; Vertical step: dy = +1 (Down=2) or -1 (Up=1)
@@km_v:
    andi    $v0, $s3, 2
    bnez    $v0, @@km_v_go
    ori     $t2, $zero, 1
    andi    $v0, $s3, 1
    beqz    $v0, @@km_done
    addiu   $t2, $zero, -1
@@km_v_go:
    ori     $t3, $zero, 12
@@km_v_lp:
    addu    $s2, $s2, $t2
    bgez    $s2, @@km_v_hi
    nop
    ori     $s2, $zero, 11
@@km_v_hi:
    slti    $v0, $s2, 12
    bnez    $v0, @@km_v_chk
    nop
    move    $s2, $zero
@@km_v_chk:
    move    $a1, $s1
    jal     KbdIsValid
    move    $a2, $s2
    bnez    $v0, @@km_done
    addiu   $t3, $t3, -1
    bnez    $t3, @@km_v_lp
    nop
    ori     $s2, $zero, 11
    ori     $s1, $zero, 15

@@km_done:
    sh      $s1, 0x14($s0)
    sh      $s2, 0x16($s0)
    lw      $ra, 0x1C($sp)
    lw      $s0, 0x18($sp)
    lw      $s1, 0x14($sp)
    lw      $s2, 0x10($sp)
    lw      $s3, 0x0C($sp)
    jr      $ra
    addiu   $sp, $sp, 0x20
.if org() > 0x80040F60
    .error "status_panel + HookKbdMove overflowed 0x80040F60"
.endif

; 4n. party_setup (800A3D7C + nop 800A3E04/08)
.org 0x800A3D7C
    jal     HookPartySetup
    nop
    j       0x800A3D9C
    nop
.org 0x800A3E04
    nop
    nop

; 4o. trade_panel (80062B68..80062C20, base $s0, non-leaf func) + HookMcErrYN in vacated 80062B8C..80062C20
.org 0x80062B68
    lhu     $v0, 0x1406($sp)
    nop
    addiu   $v0, $v0, -0x14
    sh      $v0, 0x29E($s0)
    move    $a0, $s0
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_TRADE_PANEL
    j       0x80062C20
    nop

; HookMcErrYN(sel $a0: 0=Yes, 1=No)
HookMcErrYN:
    addiu   $sp, $sp, -0x18
    sw      $ra, 0x14($sp)
    sw      $s0, 0x10($sp)
    sw      $s1, 0x0C($sp)
    move    $s0, $a0
    lui     $t8, P7_RAM_HI
    addiu   $t8, $t8, P7_RAM_LO
    lh      $s1, 0x0E($t8)          ; g_mc_y0
    nop
    addiu   $s1, $s1, 24            ; y = y0 + 24

    ; Yes (mc_idx=13, slot 56)
    ori     $a3, $zero, 0x7F
    beqz    $s0, @@mc_y_col
    nop
    ori     $a3, $zero, 0x4F
@@mc_y_col:
    ori     $a0, $zero, 13
    ori     $a1, $zero, 56
    jal     McDrawOne
    move    $a2, $s1

    ; "/" (mc_idx=14, slot 57)
    ori     $a0, $zero, 14
    ori     $a1, $zero, 57
    move    $a2, $s1
    jal     McDrawOne
    ori     $a3, $zero, 0x4F

    ; No (mc_idx=15, slot 58)
    ori     $a3, $zero, 0x4F
    beqz    $s0, @@mc_n_col
    nop
    ori     $a3, $zero, 0x7F
@@mc_n_col:
    ori     $a0, $zero, 15
    ori     $a1, $zero, 58
    jal     McDrawOne
    move    $a2, $s1

    lw      $ra, 0x14($sp)
    lw      $s0, 0x10($sp)
    lw      $s1, 0x0C($sp)
    jr      $ra
    addiu   $sp, $sp, 0x18
.if org() > 0x80062C20
    .error "trade_panel + HookMcErrYN overflowed 0x80062C20"
.endif

; 4p. trade_ask + trade_yn (80062EE4..80062F6C, base $s0, non-leaf) & OT at 80067E64
; Vacated tail 80062F0C..80062F6C (96B) holds HookMusicPrint (centers music_titles in sky frame 32..287).
.org 0x80062EE4
    move    $a0, $s0
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_TRADE_YN
    addiu   $a0, $s0, 0x2DC         ; sprt0 of 交換しますか？
    ori     $a1, $zero, 54
    ori     $a2, $zero, SID_TRADE_ASK
    jal     DrawSentenceAtSprt
    ori     $a3, $zero, 7
    j       0x80062F6C
    nop

HookMusicPrint:
    ori     $t1, $zero, 0x20
@@hmp_skip:
    lbu     $t0, 0($a0)
    nop
    beq     $t0, $t1, @@hmp_skip
    addiu   $a0, $a0, 1
    addiu   $a0, $a0, -1
    move    $t2, $a0
@@hmp_len:
    lbu     $t0, 0($t2)
    nop
    bnez    $t0, @@hmp_len
    addiu   $t2, $t2, 1
    subu    $t2, $t2, $a0
    addiu   $t2, $t2, -1
    sll     $t2, $t2, 3
    ori     $t0, $zero, 160
    subu    $t0, $t0, $t2
    lui     $at, 0x8016
    sh      $t0, 0x081C($at)
    j       0x800B7568
    nop
.if org() > 0x80062F6C
    .error "trade_ask + HookMusicPrint overflowed 0x80062F6C"
.endif
.org 0x80067E64
    jal     HookCatAndAdd54

; 4q. spend_ask + spend_max (80063374..800633E0, base $v1, non-leaf) & OT at 80067F68
.org 0x80063374
    ; Preserve $a0 (used at 800633F8) and $v1
    addiu   $sp, $sp, -0x10
    sw      $a0, 0x00($sp)
    sw      $v1, 0x04($sp)
    move    $a0, $v1
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_SPEND_MAX
    lw      $v1, 0x04($sp)
    nop
    addiu   $a0, $v1, 0x650         ; sprt0 of 使いますか？
    ori     $a1, $zero, 55
    ori     $a2, $zero, SID_SPEND_ASK
    jal     DrawSentenceAtSprt
    ori     $a3, $zero, 6
    lw      $a0, 0x00($sp)
    j       0x800633E0
    addiu   $sp, $sp, 0x10
.org 0x80067F68
    jal     HookCatAndAdd55

; 4r. invite_silver (800636B0..80063714, base $a0, non-leaf)
.org 0x800636B0
    lhu     $v0, 0x1406($sp)
    addiu   $s5, $s5, 1
    addiu   $v0, $v0, -0x14
    sh      $v0, 0x4D2($a0)
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_INVITE_SILVER
    slti    $v0, $s5, 2
    bnez    $v0, 0x80063434
    nop
    j       0x80063714
    nop

; 4s. recruit_ask + recruit_yn (80075BF8..80075C8C, base $s0, non-leaf) & OT at 80077C44
; Vacated tail 80075C20..80075C8C (108B) holds HookDrawTextPad (centers help_cancel/ok and YES/NO).
.org 0x80075BF8
    move    $a0, $s0
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_RECRUIT_YN
    addiu   $a0, $s0, 0x440         ; sprt0 of 仲間にしますか？
    ori     $a1, $zero, 54
    ori     $a2, $zero, SID_RECRUIT_ASK
    jal     DrawSentenceAtSprt
    ori     $a3, $zero, 8
    j       0x80075C8C
    nop

; HookDrawTextPad: called from DrawTextString with $s1 = str_ptr, $s4 = x. Adjusts $s4 for centered UI boxes.
HookDrawTextPad:
    lui     $t0, 0x800D
    addiu   $t0, $t0, -0x44C4       ; 0x800CBB3C (help_cancel_a / help_ok_a / help_ok_b)
    subu    $t0, $s1, $t0
    sltiu   $t0, $t0, 0x70
    bnez    $t0, @@hdtp_ret
    addiu   $t1, $s4, 12
    lui     $t0, 0x8010
    addiu   $t0, $t0, -0x6F28       ; 0x800F90D8 (yes_no_000 "  YES")
    beq     $s1, $t0, @@hdtp_ret
    addiu   $t1, $s4, 2
    addiu   $t0, $t0, 0x16          ; 0x800F90EE (yes_no_001 "   NO")
    beq     $s1, $t0, @@hdtp_ret
    addiu   $t1, $s4, -3
    jr      $ra
    nop
@@hdtp_ret:
    jr      $ra
    move    $s4, $t1
.if org() > 0x80075C8C
    .error "recruit_ask + HookDrawTextPad overflowed 0x80075C8C"
.endif
.org 0x80077C44
    jal     HookCatAndAdd54

; 4t. raid_labels + raid sentences (8003B5B8..8003B6B0, base $t2, leaf func) & OT at 80023C2C..80023C8C
.org 0x8003B5B8
    addiu   $sp, $sp, -0x18
    sw      $ra, 0x10($sp)
    sw      $s0, 0x14($sp)
    move    $s0, $t2
    move    $a0, $s0
    jal     ApplyLabels
    ori     $a1, $zero, PANEL_RAID_LABELS
    addiu   $a0, $s0, 0x410
    ori     $a1, $zero, 54
    ori     $a2, $zero, SID_RAID_TRAPPED
    jal     DrawSentenceAtSprt
    ori     $a3, $zero, 8
    addiu   $a0, $s0, 0x4B0
    ori     $a1, $zero, 55
    ori     $a2, $zero, SID_RAID_MUST
    jal     DrawSentenceAtSprt
    ori     $a3, $zero, 5
    addiu   $a0, $s0, 0x514
    ori     $a1, $zero, 56
    ori     $a2, $zero, SID_RAID_ASK
    jal     DrawSentenceAtSprt
    ori     $a3, $zero, 7
    lw      $ra, 0x10($sp)
    lw      $s0, 0x14($sp)
    jr      $ra
    addiu   $sp, $sp, 0x18

; MovieDrawRow(str $a0, slot $a1, x $a2, y $a3): draws 1 row of white VWF text + AddText to movie OT (0x801D4390)
MovieDrawRow:
    addiu   $sp, $sp, -0x40
    sw      $ra, 0x3C($sp)
    sw      $s0, 0x38($sp)
    move    $s0, $a1
    sw      $zero, 0x10($sp)
    sh      $zero, 0x14($sp)
    sw      $a0,   0x18($sp)
    sw      $a2,   0x1C($sp)
    sw      $a3,   0x20($sp)
    ori     $v0, $zero, 60
    sh      $v0,   0x24($sp)        ; cols = 60
    ori     $v0, $zero, 1
    sh      $v0,   0x26($sp)        ; rows = 1 (stops at 0x0A!)
    sh      $zero, 0x28($sp)
    sh      $zero, 0x2A($sp)
    ori     $v0, $zero, 0x7F
    sh      $v0,   0x2C($sp)
    sh      $v0,   0x2E($sp)
    sh      $v0,   0x30($sp)
    sh      $zero, 0x32($sp)        ; clut 0 (white)
    jal     DrawText
    addiu   $a0, $sp, 0x10
    lui     $a0, P7_RAM_HI
    addiu   $a0, $a0, P7_RAM_LO + 0x10
    jal     AddText
    move    $a1, $s0
    lw      $ra, 0x3C($sp)
    lw      $s0, 0x38($sp)
    jr      $ra
    addiu   $sp, $sp, 0x40
.if org() > 0x8003B6B4
    .error "raid + MovieDrawRow overflowed 0x8003B6B4"
.endif

.org 0x80023C2C
    addiu   $a0, $s3, 0x70
    jal     AddText
    ori     $a1, $zero, 54
    addiu   $a0, $s3, 0x70
    jal     AddText
    ori     $a1, $zero, 55
    j       0x80023CD0
    addiu   $a0, $s3, 0x70
.org 0x80023C64
    addiu   $a0, $s3, 0x70
    jal     AddText
    ori     $a1, $zero, 56
    j       0x80023C8C
    nop

; ===========================================================================
; 5. SENTENCES THROUGH DRAWTEXT (notice, goodbye, fallen, mc_err, name_prompts)
; ===========================================================================

; 5a. notice_00..22: box height (2 rows for case == 2 or 10 <= case <= 22, else 1 row), UV hook 8002EAD8, OT 80021458
.org 0x8002E988
    j       HookNoticeHeight
    ori     $t1, $zero, 9

.org 0x8002EAD8
    ; $a0 = notice state, $t2 = prims base
    addiu   $sp, $sp, -0x18
    sw      $ra, 0x10($sp)
    lh      $v1, 2($a0)             ; case 0..23 (9 = blank; 10..23 = notice_09..22)
    ori     $v0, $zero, 9
    beq     $v1, $v0, @@not_clr
    sltiu   $v0, $v1, 24
    beqz    $v0, @@not_clr
    slti    $v0, $v1, 10
    bnez    $v0, @@not_draw
    move    $a2, $v1
    addiu   $a2, $v1, -1
@@not_draw:
    addiu   $a0, $t2, 0x34
    ori     $a1, $zero, 54
    jal     DrawSentenceAtSprt
    ori     $a3, $zero, 18
    j       @@not_ret
    nop
@@not_clr:
    jal     ClearSlot
    ori     $a0, $zero, 54
@@not_ret:
    lw      $ra, 0x10($sp)
    nop
    jr      $ra
    addiu   $sp, $sp, 0x18

MoviesStr:
    .incbin MOVIES_STR_BIN
.align 4
; HookMovieFrame lives right after MoviesStr inside vacated 0x8002EAD8..0x8002F9DC
HookMovieFrame:
    addiu   $sp, $sp, -0x98
    sw      $ra, 0x94($sp)
    sw      $s7, 0x90($sp)
    sw      $s6, 0x8C($sp)
    sw      $s5, 0x88($sp)
    sw      $s4, 0x84($sp)
    sw      $s3, 0x80($sp)
    sw      $s2, 0x7C($sp)
    sw      $s1, 0x78($sp)
    sw      $s0, 0x74($sp)

    ; Original call: strSync($a0, $a1)
    jal     0x80016FF0
    nop

    ; Load movie_idx and exact STR frameCount (previous StHEADER->frameCount in g_movie_frame)
    lui     $t0, P7_RAM_HI
    addiu   $t0, $t0, P7_RAM_LO
    lw      $s0, 0x04($t0)          ; cur_frame = exact frameCount of frame just decoded
    lw      $v0, 0x00($t0)          ; movie_idx
    lui     $t1, 0x8011
    lw      $v1, -0x2EB0($t1)       ; next_frame = *(u32*)0x8010D150 (set by strNext)
    nop
    sw      $v1, 0x04($t0)          ; save for next iteration
    sltiu   $v1, $v0, 21
    beqz    $v1, @@mf_done
    sll     $v0, $v0, 1
    lui     $s1, hi(MoviesHdr)
    addiu   $s1, $s1, lo(MoviesHdr)
    addu    $v1, $s1, $v0
    lbu     $s2, 0($v1)             ; first_cap
    lbu     $s3, 1($v1)             ; count
    nop
    beqz    $s3, @@mf_done
    nop

    ; Find VRAM y_fb of the just-decoded buffer: disp[rectid].disp.y
    lui     $t0, 0x8012
    lw      $v0, 0x04C4($t0)
    nop
    sll     $v1, $v0, 2
    addu    $v1, $v1, $v0
    sll     $v1, $v1, 2
    addiu   $t0, $t0, 0x03C4
    addu    $t0, $t0, $v1
    lhu     $s4, 2($t0)             ; y_fb (0 or 240)
    move    $s5, $zero              ; drew_any flag

    ; Pointer to first caption record: MoviesHdr + 0x2C + first_cap * 12
    sll     $v0, $s2, 1
    addu    $v0, $v0, $s2
    sll     $v0, $v0, 2
    addiu   $s2, $s1, 0x2C
    addu    $s2, $s2, $v0

@@mf_loop:
    lhu     $t0, 0($s2)             ; start
    lhu     $t1, 2($s2)             ; until
    nop
    sltu    $v0, $s0, $t0
    bnez    $v0, @@mf_next
    sltu    $v0, $s0, $t1
    beqz    $v0, @@mf_next
    nop

    ; Active caption! First time this frame: set DRAWENV for (0, y_fb, 320, 240)
    bnez    $s5, @@mf_draw_cap
    ori     $s5, $zero, 1
    addiu   $a0, $sp, 0x18
    jal     MovieSetupDrawEnv
    move    $a1, $s4

@@mf_draw_cap:
    ; Locate line 0 ($s6) and optional line 1 ($s7) after 0x0A
    lhu     $t0, 4($s2)
    lui     $s6, hi(MoviesStr)
    addiu   $s6, $s6, lo(MoviesStr)
    addu    $s6, $s6, $t0
    move    $t0, $s6
    move    $s7, $zero
    ori     $t2, $zero, 0x0A
@@mf_scan:
    lbu     $t1, 0($t0)
    nop
    beqz    $t1, @@mf_scanned
    nop
    bne     $t1, $t2, @@mf_scan
    addiu   $t0, $t0, 1
    move    $s7, $t0
@@mf_scanned:
    ; text_y0 = by + (bh - (s7 ? 24 : 12)) / 2
    lbu     $t0, 7($s2)
    lbu     $t1, 9($s2)
    ori     $t2, $zero, 12
    beqz    $s7, @@mf_1line
    nop
    ori     $t2, $zero, 24
@@mf_1line:
    subu    $t1, $t1, $t2
    sra     $t1, $t1, 1
    addu    $t3, $t0, $t1
    sw      $t3, 0x10($sp)

    ; Clear 1-entry OT at 0x801D4390 (LIFO: add text FIRST, dark TILE LAST!)
    lui     $s1, P7_RAM_HI
    addiu   $s1, $s1, P7_RAM_LO + 0x10
    lui     $v0, 0x00FF
    ori     $v0, $v0, 0xFFFF
    sw      $v0, 0($s1)

    ; Optional line 1 -> slot 58
    beqz    $s7, @@mf_line0
    lbu     $a2, 11($s2)
    lw      $a3, 0x10($sp)
    sll     $a2, $a2, 1
    move    $a0, $s7
    ori     $a1, $zero, 58
    jal     MovieDrawRow
    addiu   $a3, $a3, 12

@@mf_line0:
    lbu     $a2, 10($s2)
    lw      $a3, 0x10($sp)
    sll     $a2, $a2, 1
    move    $a0, $s6
    jal     MovieDrawRow
    ori     $a1, $zero, 59

    ; Add dark TILE at head of OT (draws FIRST, behind text!) + DrawOTag
    move    $a0, $s1
    jal     MovieDrawTile
    move    $a1, $s2

@@mf_next:
    addiu   $s3, $s3, -1
    bnez    $s3, @@mf_loop
    addiu   $s2, $s2, 12

@@mf_done:
    lw      $ra, 0x94($sp)
    lw      $s7, 0x90($sp)
    lw      $s6, 0x8C($sp)
    lw      $s5, 0x88($sp)
    lw      $s4, 0x84($sp)
    lw      $s3, 0x80($sp)
    lw      $s2, 0x7C($sp)
    lw      $s1, 0x78($sp)
    lw      $s0, 0x74($sp)
    jr      $ra
    addiu   $sp, $sp, 0x98

.if org() > 0x8002F9DC
    .error "HookNotice + MoviesStr + HookMovieFrame overflowed 0x8002F9DC"
.endif

.org 0x80021458
    addiu   $a0, $s3, 0x70
    jal     AddText
    ori     $a1, $zero, 54
    j       0x800214D0
    addiu   $s0, $s3, 0x70

; 5b. goodbye_0 / goodbye_1 (8002CD68 & OT 80020E28) + HookKbdTypeChar in vacated 8002CDA4..8002CE48
.org 0x8002CD68
    addiu   $sp, $sp, -0x18
    sw      $ra, 0x10($sp)
    sw      $s0, 0x14($sp)
    move    $s0, $a1
    addiu   $a0, $s0, 0x8C
    ori     $a1, $zero, 54
    ori     $a2, $zero, SID_GOODBYE_0
    jal     DrawSentenceAtSprt
    ori     $a3, $zero, 8
    addiu   $a0, $s0, 0x12C
    ori     $a1, $zero, 55
    ori     $a2, $zero, SID_GOODBYE_1
    jal     DrawSentenceAtSprt
    ori     $a3, $zero, 13
    lw      $ra, 0x10($sp)
    lw      $s0, 0x14($sp)
    jr      $ra
    addiu   $sp, $sp, 0x18

; HookKbdTypeChar(state $a0): writes 1-byte ASCII char into 0x5C($a0)[cursor], or dispatches 0x08 -> HookKbdDel
HookKbdTypeChar:
    lh      $t0, 0x16($a0)          ; row
    lh      $t1, 0x14($a0)          ; col
    lh      $t2, 0x1C($a0)          ; cursor (0..11)
    sll     $v0, $t0, 2
    addu    $v0, $v0, $t0
    sll     $v0, $v0, 2
    addu    $v0, $v0, $t1
    sll     $v0, $v0, 1
    lui     $at, 0x8001
    addiu   $at, $at, 0x35B4
    addu    $at, $at, $v0
    lhu     $t3, 0($at)             ; ASCII char (or 0, or 8=Del)
    addiu   $t4, $a0, 0x5C          ; buf
    beqz    $t3, @@ktc_ret
    ori     $v0, $zero, 8
    bne     $t3, $v0, @@ktc_norm
    move    $v0, $zero
    j       HookKbdDel
    nop
@@ktc_norm:
    ori     $v1, $zero, 0x20
@@ktc_pad:
    beq     $v0, $t2, @@ktc_put
    addu    $at, $t4, $v0
    lbu     $t5, 0($at)
    nop
    bnez    $t5, @@ktc_next
    nop
    sb      $v1, 0($at)
@@ktc_next:
    j       @@ktc_pad
    addiu   $v0, $v0, 1
@@ktc_put:
    addu    $at, $t4, $t2
    sb      $t3, 0($at)
    sb      $zero, 15($t4)
    slti    $v0, $t2, 8
    beqz    $v0, @@ktc_ret
    addiu   $t2, $t2, 1
    sh      $t2, 0x1C($a0)
@@ktc_ret:
    jr      $ra
    nop
.if org() > 0x8002CE48
    .error "goodbye + HookKbdTypeChar overflowed 0x8002CE48"
.endif

.org 0x80020E28
    lh      $v0, 0x524($s5)
    nop
    bnez    $v0, @@gb_row2
    nop
    addiu   $a0, $s3, 0x70
    jal     AddText
    ori     $a1, $zero, 54
@@gb_row2:
    lh      $v0, 0x534($s5)
    nop
    bnez    $v0, 0x80020E84
    nop
    addiu   $a0, $s3, 0x70
    jal     AddText
    ori     $a1, $zero, 55
    j       0x80020E84
    nop

; 5c. fallen (8002D12C & OT 80020F88) + center force name at 8002D22C
.org 0x8002D12C
    addiu   $sp, $sp, -0x18
    sw      $ra, 0x10($sp)
    sw      $s0, 0x14($sp)
    move    $s0, $a1
    ori     $v0, $zero, 130         ; center "has fallen..." under fallen figure (x=130)
    sh      $v0, 0x94($s0)
    addiu   $a0, $s0, 0x8C
    ori     $a1, $zero, 54
    ori     $a2, $zero, SID_FALLEN
    jal     DrawSentenceAtSprt
    ori     $a3, $zero, 8
    move    $a1, $s0
    lw      $ra, 0x10($sp)
    lw      $s0, 0x14($sp)
    j       0x8002D190
    addiu   $sp, $sp, 0x18

.org 0x8002D22C
    addiu   $a1, $a1, 2             ; center force name ("Shaclaw") at x=130 under fallen figure

.org 0x80020F88
    addiu   $a0, $s3, 0x70
    jal     AddText
    ori     $a1, $zero, 54
    j       0x80020FB8
    nop

; 5d. mc_err_1/2/3 (init at 800A9798, Y/N highlight at 800A9244, OT at 800A9388)
.org 0x800A9798
    j       HookMcErrInit
    nop

.org 0x800A9244
    jal     HookMcErrYN
    move    $a0, $s7                ; 0 = Yes, 1 = No
    j       0x800A9384
    nop

; Region D helpers inside vacated 0x800A9258..0x800A9384 (300 bytes)
HookMcErrInit:
    ; $s7 = idx1, $fp = idx2, 0x200($sp) = idx3, $s6 = y0
    lui     $t8, P7_RAM_HI
    addiu   $t8, $t8, P7_RAM_LO
    lh      $s0, 0x200($sp)
    sh      $s7, 0x08($t8)          ; g_mc_idx1
    sh      $fp, 0x0A($t8)          ; g_mc_idx2
    sh      $s0, 0x0C($t8)          ; g_mc_idx3
    sh      $s6, 0x0E($t8)          ; g_mc_y0

    ; Row 0: mc_err_1 (slot 54)
    bltz    $s7, @@mc_clr1
    nop
    move    $a0, $s7
    ori     $a1, $zero, 54
    move    $a2, $s6
    jal     McDrawOne
    ori     $a3, $zero, 0x7F
    j       @@mc_row2
    nop
@@mc_clr1:
    jal     ClearSlot
    ori     $a0, $zero, 54

@@mc_row2:
    bltz    $fp, @@mc_clr2
    nop
    addiu   $a0, $fp, 7
    ori     $a1, $zero, 55
    addiu   $a2, $s6, 12
    jal     McDrawOne
    ori     $a3, $zero, 0x7F
    j       @@mc_row3
    nop
@@mc_clr2:
    jal     ClearSlot
    ori     $a0, $zero, 55

@@mc_row3:
    bnez    $s0, @@mc_clr3
    nop
    ori     $a0, $zero, 11          ; mc_err_3_00 (offset 7+4=11)
    ori     $a1, $zero, 56
    addiu   $a2, $s6, 24
    jal     McDrawOne
    ori     $a3, $zero, 0x7F
    j       0x800A9CA4
    nop
@@mc_clr3:
    jal     ClearSlot
    ori     $a0, $zero, 56
    j       0x800A9CA4
    nop

; MovieDrawTile(ot $a0, cap_ptr $a1): adds dark TILE at head of OT and submits DrawOTag
MovieDrawTile:
    addiu   $sp, $sp, -0x18
    sw      $ra, 0x14($sp)
    sw      $s0, 0x10($sp)
    move    $s0, $a0
    lui     $v0, 0x0300
    sw      $v0, 4($s0)
    lui     $v0, 0x600C
    ori     $v0, $v0, 0x0808
    sw      $v0, 8($s0)
    lbu     $v0, 6($a1)
    lbu     $v1, 7($a1)
    sll     $v0, $v0, 1
    sh      $v0, 12($s0)
    sh      $v1, 14($s0)
    lbu     $v0, 8($a1)
    lbu     $v1, 9($a1)
    sll     $v0, $v0, 1
    sh      $v0, 16($s0)
    sh      $v1, 18($s0)
    move    $a0, $s0
    jal     FN_catPrim
    addiu   $a1, $s0, 4
    jal     FN_DrawOTag
    move    $a0, $s0
    jal     FN_DrawSync
    move    $a0, $zero
    lw      $ra, 0x14($sp)
    lw      $s0, 0x10($sp)
    jr      $ra
    addiu   $sp, $sp, 0x18
.if org() > 0x800A9384
    .error "Region D mc_err + MovieDrawTile overflowed 0x800A9384"
.endif

; mc_err OT linker at 800A93A4..800A9424 ($s2 = buf base, ot = $s2 + 0x70)
.org 0x800A93A8
    addiu   $s0, $s2, 0x70
    move    $a0, $s0
    jal     AddText
    ori     $a1, $zero, 54
    move    $a0, $s0
    jal     AddText
    ori     $a1, $zero, 55
    move    $a0, $s0
    jal     AddText
    ori     $a1, $zero, 56
    lui     $t8, P7_RAM_HI
    addiu   $t8, $t8, P7_RAM_LO
    lh      $v0, 0x0C($t8)          ; g_mc_idx3
    ori     $v1, $zero, 1
    bne     $v0, $v1, 0x800A9424
    nop
    move    $a0, $s0
    jal     AddText
    ori     $a1, $zero, 57
    move    $a0, $s0
    jal     AddText
    ori     $a1, $zero, 58
    j       0x800A9424
    nop

; 5e. name_entry_prompts_00/01/02 (strings at 0x80013794, 0x800137B0, 0x800137CC)
; Prompt 00 in 800B1E30 (leaf func -> save $ra, $a3, $t0)
.org 0x800B1FA0
    addiu   $sp, $sp, -0x18
    sw      $ra, 0x10($sp)
    sw      $a3, 0x14($sp)
    sw      $t0, 0x0C($sp)
    lui     $a0, 0x8001
    addiu   $a0, $a0, 0x3794        ; "Enter a name!"
    ori     $a1, $zero, 0x28        ; x = 40
    jal     HookNamePromptDraw
    ori     $a2, $zero, 0x24        ; y = 36
    lw      $ra, 0x10($sp)
    lw      $a3, 0x14($sp)
    lw      $t0, 0x0C($sp)
    j       0x800B1FE8
    addiu   $sp, $sp, 0x18

; Prompt 00 OT linker at 800B2224 ($s2 + 0x70)
.org 0x800B2224
    addiu   $a0, $s2, 0x70
    jal     AddText
    ori     $a1, $zero, 54
    j       0x800B2254
    nop

; Prompt 01 in 800B2540 (non-leaf; $a2 = prims, $s1 = state)
.org 0x800B2610
    addiu   $sp, $sp, -0x10
    sw      $a2, 0x00($sp)
    lui     $a0, 0x8001
    addiu   $a0, $a0, 0x37B0        ; "Which name will you change?"
    ori     $a1, $zero, 0x4C        ; x = 76
    jal     HookNamePromptDraw
    ori     $a2, $zero, 0x4C        ; y = 76
    lw      $a2, 0x00($sp)
    j       0x800B2664
    addiu   $sp, $sp, 0x10

; Prompt 01 OT linker at 800B2788 ($s1 + 0x70)
.org 0x800B2788
    addiu   $a0, $s1, 0x70
    jal     AddText
    ori     $a1, $zero, 54
    j       0x800B27B8
    nop

; Prompt 02 in 800B286C (leaf -> save $ra)
.org 0x800B291C
    addiu   $sp, $sp, -0x10
    sw      $ra, 0x08($sp)
    lui     $a0, 0x8001
    addiu   $a0, $a0, 0x37CC        ; "That name can't be used!!"
    ori     $a1, $zero, 0x5B        ; x = 91 (centered in popup box around x=160)
    jal     HookNamePromptDraw
    ori     $a2, $zero, 0x72        ; y = 114
    lw      $ra, 0x08($sp)
    addiu   $sp, $sp, 0x10
    jr      $ra
    addiu   $sp, $sp, 0x20

; Prompt 02 OT linker at 800B2994 ($s1 + 0x70)
.org 0x800B2994
    addiu   $a0, $s1, 0x70
    jal     AddText
    ori     $a1, $zero, 54
    j       0x800B29C4
    nop

; ===========================================================================
; 6. NAME ENTRY KEYBOARD (VWF white keys, Space/Del, skip empty keys, VWF cursor, Cross->OK, trim/validation)
; ===========================================================================

; 6a0. VWF ASCII key sprite width/centering in keyboard SPRT setup (800B12CC..800B12D8)
.org 0x800B12CC
    jal     HookKbdCellSize
    ori     $v0, $zero, 12
    nop

; 6a1. Trim trailing spaces before OK duplicate-name check (800B1B38)
.org 0x800B1B38
    jal     HookKbdCheckDup

; 6a2. Cross jumps to OK (col 15, row 11) instead of empty gap col 14 (800B1CC4)
.org 0x800B1CC4
    ori     $v0, $zero, 0x0F

; 6a. Name editing cursor X uses VWF pixel widths (800B1F2C..800B1F44)
.org 0x800B1F2C
    addiu   $sp, $sp, -0x10
    sw      $ra, 0x00($sp)
    jal     HookNameCursorX
    nop
    lw      $ra, 0x00($sp)
    addiu   $sp, $sp, 0x10
    sh      $v0, 0x138C($a3)

; 6b. 1-byte ASCII character entry at 800B1C28..800B1C98 (+ HookKbdDel in vacated tail)
.org 0x800B1C28
    jal     HookKbdTypeChar
    move    $a0, $s0
    j       0x800B1CB4
    nop

; HookKbdDel: tail-jumped from HookKbdTypeChar ($a0=state, $t2=cursor, $t4=buf)
; Deletes char under cursor (shifting left) if non-NUL, else backspaces char before cursor.
HookKbdDel:
    addu    $at, $t4, $t2
    lbu     $t5, 0($at)
    nop
    beqz    $t5, @@kd_bs
    move    $v0, $t2
@@kd_sh:
    slti    $v1, $v0, 14
    beqz    $v1, @@kd_sh_end
    addu    $at, $t4, $v0
    lbu     $t5, 1($at)
    nop
    sb      $t5, 0($at)
    j       @@kd_sh
    addiu   $v0, $v0, 1
@@kd_sh_end:
    sb      $zero, 14($t4)
    jr      $ra
    sb      $zero, 15($t4)
@@kd_bs:
    blez    $t2, @@kd_ret
    addiu   $t2, $t2, -1
    addu    $at, $t4, $t2
    sb      $zero, 0($at)
    sh      $t2, 0x1C($a0)
@@kd_ret:
    jr      $ra
    nop
.if org() > 0x800B1C98
    .error "HookKbdDel overflowed into 0x800B1C98"
.endif

; Max cursor 7 -> 8 (9 chars, max 63px even for 'W's so names never overflow 64px party box)
.org 0x800B1CA4
    slti    $v0, $v0, 8
.org 0x800B1D24
    slti    $v0, $v0, 8

; 6c. Cursor skips empty keys on Left/Right/Down/Up (hook at 800B18D0) + DrawSentenceAtSprt in vacated 800B18E0..800B19B0
.org 0x800B18D0
    jal     HookKbdMove
    move    $a0, $s0
    j       0x800B19B0
    nop

; DrawSentenceAtSprt(sprt0 $a0, slot $a1, sid $a2, clear_cnt $a3)
DrawSentenceAtSprt:
    addiu   $sp, $sp, -0x40
    sw      $ra, 0x3C($sp)
    sw      $s0, 0x38($sp)
    move    $s0, $a1                ; slot

    lui     $t0, hi(SentencesData)
    addiu   $t0, $t0, lo(SentencesData)
    sll     $v0, $a2, 1
    addu    $t1, $t0, $v0
    lhu     $v0, 0($t1)
    nop
    addu    $t0, $t0, $v0           ; str_ptr

    sw      $zero, 0x10($sp)
    sh      $zero, 0x14($sp)
    sw      $t0,   0x18($sp)
    lh      $v0,   0x08($a0)
    lh      $v1,   0x0A($a0)
    ori     $t1,   $zero, SID_GOODBYE_0
    beq     $a2,   $t1, @@dsa_x
    ori     $t2,   $zero, 105
    ori     $t1,   $zero, SID_GOODBYE_1
    bne     $a2,   $t1, @@dsa_xok
    ori     $t2,   $zero, 96
@@dsa_x:
    move    $v0,   $t2
@@dsa_xok:
    sw      $v0,   0x1C($sp)
    sw      $v1,   0x20($sp)
    ori     $v0, $zero, 30
    sh      $v0,   0x24($sp)
    ori     $v0, $zero, 3
    sh      $v0,   0x26($sp)
    sh      $zero, 0x28($sp)
    sh      $zero, 0x2A($sp)
    lbu     $t1,   0x04($a0)
    lbu     $t2,   0x05($a0)
    lbu     $t3,   0x06($a0)
    sh      $t1,   0x2C($sp)
    sh      $t2,   0x2E($sp)
    sh      $t3,   0x30($sp)
    sh      $zero, 0x32($sp)

    blez    $a3, @@dsa_call
    move    $t0, $a0
@@dsa_clr:
    sh      $zero, 0x10($t0)
    sh      $zero, 0x12($t0)
    addiu   $a3, $a3, -1
    bnez    $a3, @@dsa_clr
    addiu   $t0, $t0, 0x14

@@dsa_call:
    addiu   $a0, $sp, 0x10
    jal     DrawText
    move    $a1, $s0

    lw      $ra, 0x3C($sp)
    lw      $s0, 0x38($sp)
    jr      $ra
    addiu   $sp, $sp, 0x40
.if org() > 0x800B19B0
    .error "DrawSentenceAtSprt overflowed 0x800B19B0"
.endif

; 6d. Non-empty ASCII name validation at 800B2B30..800B2B84
.org 0x800B2B30
    move    $a1, $zero
    move    $v0, $zero
@@nv_loop:
    addu    $v1, $a0, $a1
    lbu     $t0, 0($v1)
    nop
    beqz    $t0, @@nv_done
    sltiu   $t1, $t0, 0x21          ; <= 0x20 (space/ctrl)
    beqz    $t1, @@nv_ok
    addiu   $a1, $a1, 1
    slti    $t1, $a1, 16
    bnez    $t1, @@nv_loop
    nop
@@nv_done:
    jr      $ra
    nop
@@nv_ok:
    jr      $ra
    ori     $v0, $zero, 1

; ===========================================================================
; 7. KbdIsValid IN VACATED InitDrawText TAIL (0x800157DC..0x80015848, 108B)
; ===========================================================================
.org 0x800157DC

; KbdIsValid(col $a1, row $a2) -> $v0 = 1 if valid key or footer button, else 0
KbdIsValid:
    ori     $v0, $zero, 11
    bne     $a2, $v0, @@kv_tbl
    addiu   $v0, $a1, -9
    sltiu   $v1, $v0, 11
    beqz    $v1, @@kv_tbl
    ori     $v1, $zero, 0x06DB      ; valid row-11 cols: 9,10, 12,13, 15,16, 18,19
    srlv    $v1, $v1, $v0
    andi    $v1, $v1, 1
    bnez    $v1, @@kv_yes
    nop
@@kv_tbl:
    sll     $v0, $a2, 2
    addu    $v0, $v0, $a2           ; row * 5
    sll     $v0, $v0, 2             ; row * 20
    addu    $v0, $v0, $a1           ; idx
    sll     $v0, $v0, 1
    lui     $at, 0x8001
    addiu   $at, $at, 0x35B4        ; kbd_ascii_out
    addu    $at, $at, $v0
    lhu     $v0, 0($at)
    nop
    jr      $ra
    sltu    $v0, $zero, $v0
@@kv_yes:
    jr      $ra
    ori     $v0, $zero, 1
.if org() > 0x80015848
    .error "KbdIsValid overflowed into DrawText at 0x80015848"
.endif

; ===========================================================================
; 8. RUNTIME MOVIE CAPTIONS HOOKS (HookMovieStart in 0x80015D00..0x80015DA0)
; ===========================================================================

; Hook movie start (800167E0): save movie index & reset frame counter
.org 0x800167E0
    jal     HookMovieStart
    nop
    nop

; Hook movie frame right after strSync (80016974) before VSync(0)
.org 0x80016974
    jal     HookMovieFrame

.org 0x80015D00
HookMovieStart:
    ; Original instructions at 800167E0..800167E8: *(u16*)0x8010D190 = 1
    ori     $v0, $zero, 1
    lui     $at, 0x8011
    sh      $v0, -0x2E70($at)
    ; Compute movie_idx = ($a0 - 0x800EC06C) / 0x44
    lui     $t0, 0x800F
    addiu   $t0, $t0, -0x3F94       ; 0x800EC06C
    subu    $t1, $a0, $t0
    ori     $t2, $zero, 0x44
    divu    $t1, $t2
    mflo    $t3
    lui     $at, P7_RAM_HI
    addiu   $at, $at, P7_RAM_LO
    sw      $t3, 0x00($at)          ; g_movie_idx
    jr      $ra
    sw      $zero, 0x04($at)        ; g_movie_frame = 0

; MovieSetupDrawEnv(drawenv $a0, y_fb $a1)
MovieSetupDrawEnv:
    addiu   $sp, $sp, -0x20
    sw      $ra, 0x1C($sp)
    sw      $s0, 0x18($sp)
    move    $s0, $a0
    move    $a2, $a1
    move    $a1, $zero
    ori     $a3, $zero, 320
    ori     $v0, $zero, 240
    jal     FN_SetDefDrawEnv
    sw      $v0, 0x10($sp)
    sb      $zero, 0x1E($s0)        ; isbg = 0
    lui     $at, 0x800F
    lhu     $v0, -0x4A10($at)       ; FONT.TIM tpage @ 800EB5F0
    nop
    sh      $v0, 0x1C($s0)
    jal     FN_PutDrawEnv
    move    $a0, $s0
    lw      $ra, 0x1C($sp)
    lw      $s0, 0x18($sp)
    jr      $ra
    addiu   $sp, $sp, 0x20

.if org() > 0x80015DA0
    .error "HookMovieStart + MovieSetupDrawEnv overflowed into DrawTextNumber at 0x80015DA0"
.endif
