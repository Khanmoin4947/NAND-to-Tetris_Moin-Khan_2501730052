// Box.asm: K=52 -> 16x20 black box, top row 52, left edge
// start address = 16384 + 32*52 = 18048
(LOOP)
    @KBD
    D=M
    @BLACK
    D;JNE
    @color
    M=0          // no key -> white
    @DRAW
    0;JMP
(BLACK)
    @color
    M=-1         // key pressed -> black
(DRAW)
    @18048
    D=A
    @addr
    M=D          // addr = first word of box
    @20
    D=A
    @rows
    M=D          // rows = 20
(ROW)
    @color
    D=M
    @addr
    A=M
    M=D          // paint one word (16 pixels)
    @32
    D=A
    @addr
    M=D+M        // next screen row
    @rows
    M=M-1
    D=M
    @ROW
    D;JGT
    @LOOP
    0;JMP
