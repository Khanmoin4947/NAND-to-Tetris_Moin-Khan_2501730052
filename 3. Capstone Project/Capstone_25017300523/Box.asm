// Box.asm - Moin Khan, Roll 2501730052, K = 52
// Box: starts at row 52, 20 rows tall, 16 * ((52 mod 4) + 1) = 16 pixels wide (1 word).
// Key pressed -> black box; key released -> box erased.
// First word of row 52 = SCREEN + 32*52 = 16384 + 1664 = 18048

(LOOP)
    @KBD
    D=M
    @PRESSED
    D;JNE           // any key down? -> black
    @color
    M=0             // no key -> white (erase)
    @DRAW
    0;JMP
(PRESSED)
    @color
    M=-1            // all 16 bits = 1 -> black
(DRAW)
    @SCREEN
    D=A
    @1664           // 32 * 52 (change this for a different start row)
    D=D+A
    @addr
    M=D             // addr = first word of row 52
    @20             // box height (change for a different height)
    D=A
    @count
    M=D
(ROW)
    @color
    D=M
    @addr
    A=M
    M=D             // paint the 1 word (16 px) of this row
    @32
    D=A
    @addr
    M=D+M           // next row = +32 words (Hack syntax is D+M, not M+D)
    @count
    M=M-1
    D=M
    @ROW
    D;JGT
    @LOOP
    0;JMP
