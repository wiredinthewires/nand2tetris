// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/04/Fill.asm

// Runs an infinite loop that listens to the keyboard input.
// When a key is pressed (any key), the program blackens the screen,
// i.e. writes "black" in every pixel;
// the screen should remain fully black as long as the key is pressed. 
// When no key is pressed, the program clears the screen, i.e. writes
// "white" in every pixel;
// the screen should remain fully clear as long as no key is pressed.

// Put your code here.

(START)
       @SCREEN
       D=A
       @addr
       M=D
       @8192
       D=A
       @counter
       M=D
(KBD_CHECK)
       @KBD
       D=M
       @black_loop
       D;JNE
       @white_loop
       D;JEQ
(black_loop)
       @counter
       D=M
       @START
       D;JEQ
       @addr
       D=M
       M=M+1
       A=D
       M=-1
       @counter
       M=M-1
       @KBD_CHECK
       0;JMP
(white_loop)
       @counter
       D=M
       @START
       D;JEQ
       @addr
       D=M
       M=M+1
       A=D
       M=0
       @counter
       M=M-1
       @KBD_CHECK
       0;JMP