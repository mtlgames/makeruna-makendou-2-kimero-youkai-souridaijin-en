; English text engine. tools/english.py assembles this onto the ROM after it has put text, letters and sheets in.
; Why and how: docs/re/text.md "English engine".
; tools/debug/warp.lua hooks $00:F097, $F2EE, $F2F3 and $01:901A: keep them in place.
lorom

!WORD = 10					; letters in a slot of the settings words: VALUE in tools/english.py
!SHEETS = $C0				; bank of message 00's sheet, 8 sheets a bank: SHEETS in tools/english.py

org $00FFD7
	db $0C					; 4 MiB

; ---- message boxes: send the message's sheet of tiles to video memory before the box is drawn
org $00F080
	jml Message				; was PHP PHD PHB SEP #$30
	nop

org $D48000					; first bank after the sheets
Message:
	php
	phd
	phb
	rep #$30
	pea $0000
	plb
	plb
	lda $07C9
	cmp #$001F				; fight quotes
	beq .text
	cmp #$0026				; scenes
	beq .text
	cmp #$0027				; intro and ending, no box
	beq .text
	cmp #$002C				; extra mode
	beq .text
.done
	sep #$30
	jml $00F085
.text
	lda $07FD
	and #$00FF
	pha
	lsr #3
	clc
	adc.w #!SHEETS
	sta $01,s				; bank
	lda $07FD
	and #$0007
	xba
	asl #4
	ora #$8000
	tay						; address
	ldx #$6800				; tiles 100-1FF, old kana
.part						; a quarter a frame: the game sends its 2 KB text map in the same blanking time
	stx $00CA
	sty $00CC
	lda $01,s
	sep #$20
	sta $00CE
	rep #$20
	lda #$0400
	sta $00C8
	phx
	phy
	ldx #$0018				; DMA channel 3: scenes use 2 and 5 for HDMA, 0, 1 and 4 for pictures and the text map
	ldy #$0030
	jsl $008057
	lda #$0001
	jsl $008006				; wait a frame
	pla
	clc
	adc #$0400
	tay
	pla
	clc
	adc #$0200
	tax
	cpx #$7000
	bne .part
	pla
	bra .done

; ---- the new level, one blank after LEVEL IS NOW: the game sets numbers flush right in 5 columns
LevelPlace:
	lda $079B				; the level, 16-bit
	cmp #$000A
	lda #$02E4
	bcc +
	lda #$02E6
+	sta $079D
	rtl

; ---- fight quotes stay as long as their English takes to read, was 120 frames for all
QuoteWait:
	phx
	php
	sep #$30
	ldx $07FD				; the message on screen
	lda.l QuoteTimes,x
-	pha
	jsl $008006				; wait A frames
	pla
	jsl $008006
	plp
	plx
	rtl
QuoteLast:					; the VS letters took 60 frames of the time already
	phx
	php
	sep #$30
	ldx $07FD
	lda.l QuoteTimes,x
	sec
	sbc #$1E
	bra -
QuoteTimes:					; tools/english.py quote_times()
	incbin "!values":200..0
org $01C210					; before a story fight: LDA #$78, JSL $008006 at each place
	jsl QuoteWait
	nop #2
org $01C225
	jsl QuoteWait
	nop #2
org $01C23D
	jsl QuoteWait
	nop #2
org $01C252
	jsl QuoteWait
	nop #2
org $01C27E					; before a versus fight
	jsl QuoteWait
	nop #2
org $01C2D7					; the last quote before any fight: LDA #$3C, after the VS letters
	jsl QuoteLast
	nop #2
org $01C6A9					; after a fight
	jsl QuoteWait
	nop #2

; ---- settings shown in the config window: slots of !WORD letters, was 7, 2 and 4
org $00F42B
	dw Difficulty, Time, Sound
org $00F5F5
Difficulty:
	sep #$30
	lda $078A
	bra Word
Time:
	sep #$30
	ldx #$00
-	lda $0788
	cmp.l Times,x
	beq +
	inx
	bra -
+	txa
	clc
	adc #$04
	bra Word
Sound:
	sep #$30
	lda $7F001F
	clc
	adc #$08
Word:
	rep #$30
	and #$00FF
	asl a
	sta $17
	asl #2
	adc $17
	asl a					; word * 20 = the bytes of a slot
	tax
	lda.w #!WORD
	sta $17
	ldy $23
-	lda.l Values,x
	bmi +					; shorter than its slot
	ora #$2000
	sta $19
	lda $07DE				; colour
	xba
	and #$FF00
	ora $19
	sta $1000,y
	iny #2
	inx #2
	dec $17
	bne -
+	rts
Times:
	db 30, 60, 99, $80
Values:						; tools/english.py value_table()
	incbin "!values":0..200	; a file, named by assemble() there: 10 slots of 20 bytes, then QuoteTimes
assert pc() <= $00F741

; ---- versus and extra lists: the portrait stands beside the wider list of fighters
org $01DAD7
	lda #$60				; player 1, was $50
org $01DBD4
	lda #$70				; player 2, was $80
org $01DCB1
	lda #$60				; extra mode, was $50

; ---- fight calls: 8x16 letters, centred. Only the places change: LDA #place / STA $07B9, place = row * 64 + column * 2
org $00A9E0
	lda #$0318				; ROUND, was $031E
org $00A9F7
	lda #$0324				; its number, was $031A
org $00AA0D
	lda #$0316				; FIGHT!, centred in 10 letters that cover ROUND 1, was $031A
org $00ABC4
	lda #$0312				; a second player joins, was $031A
org $00AC2E
	lda #$0318				; pause, was $031A
org $00B3A8
	lda #$0316				; draw, as it was
org $00B3F8
	lda #$0318				; perfect, was $0316
org $00B436
	lda #$0310				; wiping a call, two rows, was $0316
org $00B440
	lda #$0350				; was $0356
org $00B4B9
	lda #$0252				; bonus: time, was $0254
org $00B4E3
	lda #$02D2				; energy, was $02D4
org $00B50C
	lda #$0352				; magic, was $0354
org $00B536
	lda #$03D2				; perfect, was $03D0
org $00B578
	lda #$04D2				; total, was $04D4
org $00B64C
	lda #$0316				; LEVEL UP!, was $0314
org $00B678
	jsl LevelPlace				; was LDA #$02D6, STA $079D
	nop #2
org $00B6B0
	lda #$0216				; versus: rush total, was $0218
org $00B6E2
	lda #$031A				; P of P1, now half as wide and still next to the 1, was $0318
org $00B714
	lda #$041A				; P of P2, was $0418

; ---- versus: wins in a row, over the energy bars; 8x8 letters WIN, was tiles 8C-8E (人抜き)
org $018ED3
	lda #$3822
org $018EDA
	lda #$3814
org $018EE1
	lda #$3819
