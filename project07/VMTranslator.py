#Main Module - Drives the process. The VM Translator.
from pathlib import Path
import os, sys

#DICTIONARY UNDER HERE

labelCounter = 0 #Creates different labels throughout the code to prevent loops of a mysterious nature

def pushXN(x, n):
    pushSearch = {'argument':'ARG', 'local':'LCL', 'this':'THIS', 'that':'THAT'}
    return f"""
@{pushSearch[x]}
D=M
@{n[:-1]}
D=D+A
A=D
D=M
@SP
A=M
M=D
@SP
M=M+1"""

def popXN(x, n):
    popSearch = {'argument':'ARG', 'local':'LCL', 'this':'THIS', 'that':'THAT'}
    return f"""
@SP
M=M-1
A=M
D=M
@TEMPVALGEN
M=D
@{popSearch[x]}
D=M
@{n[:-1]}
D=D+A
@TEMPADDGEN
M=D
@TEMPVALGEN
D=M
@TEMPADDGEN
A=M
M=D"""

def pushConstant(x, n):
    return f"""
@{n[:-1]}
D=A
@SP
A=M
M=D
@SP
M=M+1"""

def pushTemp(x, n):
    return f"""
@5
D=A
@{n[:-1]}
D=D+A
A=D
D=M
@SP
A=M
M=D
@SP
M=M+1"""

def popTemp(x, n):
    return f"""
@SP
M=M-1
A=M
D=M
@TEMPVAL
M=D
@5
D=A
@{n[:-1]}
D=D+A
@TEMPADD
M=D
@TEMPVAL
D=M
@TEMPADD
A=M
M=D"""

def pushStatic(x, i):
    pathToAddressPush = Path(sys.argv[1])
    addressPathPush = pathToAddressPush.parts
    return f"""
@{addressPathPush[-1]}.{i[:-1]}
D=M
@SP
A=M
M=D
@SP
M=M+1"""

def popStatic(x, i):
    pathToAddressPop = Path(sys.argv[1])
    addressPathPop = pathToAddressPop.parts
    return f"""
@SP
M=M-1
A=M
D=M
@{addressPathPop[-1]}.{i[:-1]}
M=D"""

def pushPointer(x, n):
    pushPointerSearch = {'0':'THIS', '1':'THAT'}
    return f"""
@{pushPointerSearch[n[:-1]]}
D=M
@SP
A=M
M=D
@SP
M=M+1"""

def popPointer(x, n):
    popPointerSearch = {'0':'THIS', '1':'THAT'}
    return f"""
@SP
M=M-1
A=M
D=M
@{popPointerSearch[n[:-1]]}
M=D"""

def opAnd():
    return f"""
@SP
M=M-1
A=M
D=M
@SP
M=M-1
A=M
D=D&M
M=D
@SP
M=M+1"""

def opOr():
    return f"""
@SP
M=M-1
A=M
D=M
@SP
M=M-1
A=M
D=D|M
M=D
@SP
M=M+1"""

def opNot():
    return f"""
@SP
M=M-1
A=M
D=M
D=!D
M=D
@SP
M=M+1"""

def opNeg():
    return f"""
@SP
M=M-1
A=M
D=M
D=-D
M=D
@SP
M=M+1"""

def opAdd():
    return f"""
@SP
M=M-1
A=M
D=M
@SP
M=M-1
A=M
D=D+M
M=D
@SP
M=M+1"""

def opSub():
    return f"""
@SP
M=M-1
A=M
D=M
@SP
M=M-1
A=M
D=M-D
M=D
@SP
M=M+1"""

def gt():
    global labelCounter
    labelCounter = labelCounter + 1
    return f"""
@SP
M=M-1
A=M
D=M
@SP
M=M-1
A=M
D=D-M
@GREAT{str(labelCounter)}
D;JLT
@NOTGREAT{str(labelCounter)}
0;JMP
(GREAT{str(labelCounter)})
@SP
A=M
M=-1
@END{str(labelCounter)}
0;JMP
(NOTGREAT{str(labelCounter)})
@SP
A=M
M=0
@END{str(labelCounter)}
0;JMP
(END{str(labelCounter)})
@SP
M=M+1"""

def lt():
    global labelCounter
    labelCounter = labelCounter + 1
    return f"""
@SP
M=M-1
A=M
D=M
@SP
M=M-1
A=M
D=D-M
@LESS{str(labelCounter)}
D;JGT
@NOTLESS{str(labelCounter)}
0;JMP
(LESS{str(labelCounter)})
@SP
A=M
M=-1
@END{str(labelCounter)}
0;JMP
(NOTLESS{str(labelCounter)})
@SP
A=M
M=0
@END{str(labelCounter)}
0;JMP
(END{str(labelCounter)})
@SP
M=M+1"""

def eq():
    global labelCounter
    labelCounter = labelCounter + 1
    return f"""
@SP
M=M-1
A=M
D=M
@SP
M=M-1
A=M
D=D-M
@EQUAL{str(labelCounter)}
D;JEQ
@NOTEQ{str(labelCounter)}
0;JMP
(EQUAL{str(labelCounter)})
@SP
A=M
M=-1
@END{str(labelCounter)}
0;JMP
(NOTEQ{str(labelCounter)})
@SP
A=M
M=0
@END{str(labelCounter)}
0;JMP
(END{str(labelCounter)})
@SP
M=M+1"""

functionFinder = {'push local':pushXN, 'push argument':pushXN, 'push this':pushXN, 'push that':pushXN,
'pop local':popXN, 'pop argument':popXN, 'pop this':popXN, 'pop that':popXN,
'push constant':pushConstant, 'push temp':pushTemp, 'pop temp': popTemp,
'push static':pushStatic, 'pop static':popStatic, 'push pointer':pushPointer, 'pop pointer':popPointer,
'and':opAnd, 'or':opOr, 'not':opNot, 'add':opAdd, 'sub':opSub, 'neg':opNeg, 'gt':gt, 'lt':lt, 'eq':eq}

vmFile = open(sys.argv[1])
vmFileContents = vmFile.readlines()
vmFile.close()
assemblyFile = open(f'{sys.argv[1][:-3]}.asm', 'w')

#Parser Module - Parses each command into it's lexical elements
for line in vmFileContents[:]:          #Clean comments and whitespace
    if line == '\n' or line[0] == '/':
        vmFileContents.remove(line)
for line in vmFileContents:
    line = line.split(' ')

#CodeWriter Module - Writes the assembly code that implements the parsed command
    if len(line) > 1:
        str1 = functionFinder[f'{line[0]} {line[1]}'](line[1], line[2])
        assemblyFile.write(str1)
    else:
        str2 = functionFinder[f'{line[0][:-1]}']()
        assemblyFile.write(str2)

assemblyFile.close()
