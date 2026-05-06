import os, sys, re
from pathlib import Path

#DICTIONARY UNDER HERE

labelCounter = 1 #Creates different labels throughout the code to prevent loops of a mysterious nature
runningFunction = ''
labelFilePart = ''
iReturn = 1

def pushXN(x, n):
    pushSearch = {'argument':'ARG', 'local':'LCL', 'this':'THIS', 'that':'THAT'}
    return f"""
//HERE STARTS pushXN
@{pushSearch[x]}
D=M
@{n}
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
//HERE STARTS popXN
@SP
M=M-1
A=M
D=M
@TEMPVALGEN
M=D
@{popSearch[x]}
D=M
@{n}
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
//HERE STARTS pushConstant
@{n}
D=A
@SP
A=M
M=D
@SP
M=M+1"""

def pushTemp(x, n):
    return f"""
//HERE STARTS pushTemp
@5
D=A
@{n}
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
//HERE STARTS popTemp
@SP
M=M-1
A=M
D=M
@TEMPVAL
M=D
@5
D=A
@{n}
D=D+A
@TEMPADD
M=D
@TEMPVAL
D=M
@TEMPADD
A=M
M=D"""

def pushStatic(x, i):
    #pathToAddressPush = Path(sys.argv[1])
    #addressPathPush = pathToAddressPush.parts
    #@{addressPathPush[-1]}.{i}
    global labelFilePart
    return f"""
//HERE STARTS pushStatic
@{labelFilePart}.{i}
D=M
@SP
A=M
M=D
@SP
M=M+1"""

def popStatic(x, i):
    #pathToAddressPop = Path(sys.argv[1])
    #addressPathPop = pathToAddressPop.parts
    #@{addressPathPop[-1]}.{i}
    global labelFilePart
    return f"""
//HERE STARTS popStatic
@SP
M=M-1
A=M
D=M
@{labelFilePart}.{i}
M=D"""

def pushPointer(x, n):
    pushPointerSearch = {'0':'THIS', '1':'THAT'}
    return f"""
//HERE STARTS pushPointer
@{pushPointerSearch[n]}
D=M
@SP
A=M
M=D
@SP
M=M+1"""

def popPointer(x, n):
    popPointerSearch = {'0':'THIS', '1':'THAT'}
    return f"""
//HERE STARTS popPointer
@SP
M=M-1
A=M
D=M
@{popPointerSearch[n]}
M=D"""

def opAnd():
    return f"""
//HERE STARTS opAnd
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
//HERE STARTS opOr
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
//HERE STARTS opNot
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
//HERE STARTS opNeg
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
//HERE STARTS opAdd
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
//HERE STARTS opSub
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
//HERE STARTS gt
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
//HERE STARTS lt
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
//HERE STARTS eq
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

def labeler(readLabel):
    global runningFunction
    global labelFilePart
    if len(runningFunction) < 1:
        return f"""
//HERE STARTS labeler
({readLabel})"""
    else:
        return f"""
//HERE STARTS labeler
({labelFilePart}.{runningFunction}${readLabel})"""

def goto(readLabel):
    global runningFunction
    global labelFilePart
    if len(runningFunction) < 1:
        return f"""
//HERE STARTS goto
@{readLabel}
0;JMP"""
    else:
        return f"""
//HERE STARTS goto
@{labelFilePart}.{runningFunction}${readLabel}
0;JMP"""

def ifgoto(readLabel):
    global runningFunction
    global labelFilePart
    if len(runningFunction) < 1:
        return f"""
//HERE STARTS ifgoto
@SP
M=M-1
A=M
D=M
@{readLabel}
D;JNE"""
    else:
        return f"""
//HERE STARTS ifgoto
@SP
M=M-1
A=M
D=M
@{labelFilePart}.{runningFunction}${readLabel}
D;JNE"""

def function(nVars):
    global labelCounter
    global labelFilePart
    global runningFunction
    labelCounter = labelCounter + 1
    return f"""
//HERE STARTS function {runningFunction}
({labelFilePart}.{runningFunction})
@{nVars}
D=A
@COUNTDOWN{labelCounter}
M=D
(FLOOP{labelCounter})
@END{labelCounter}
D;JEQ
@0
D=A
@SP
A=M
M=D
@SP
M=M+1
@COUNTDOWN{labelCounter}
M=M-1
D=M
@FLOOP{labelCounter}
0;JMP
(END{labelCounter})"""

def callFunction(calledFunction, nArgs):
    global iReturn
    iReturn = iReturn + 1
    global labelFilePart
    global runningFunction
    if calledFunction == 'Sys.init':
        return f"""
//HERE THE FUNCTION {calledFunction} GETS CALLED
@Sysinit.itissysnowinit$ret.{iReturn}
D=A
@SP
A=M
M=D
@SP
M=M+1
@LCL
D=M
@SP
A=M
M=D
@SP
M=M+1
@ARG
D=M
@SP
A=M
M=D
@SP
M=M+1
@THIS
D=M
@SP
A=M
M=D
@SP
M=M+1
@THAT
D=M
@SP
A=M
M=D
@SP
M=M+1
D=M
@5
D=D-A
@0
D=D-A
@ARG
M=D
@SP
D=M
@LCL
M=D
@Sys.Sys.init
0;JMP
(Sysinit.itissysnowinit$ret.{iReturn})"""
    else:
        calledFunction = calledFunction.split('.')
        calledFunction = f'{calledFunction[0]}.{calledFunction[0]}.{calledFunction[1]}'
        return f"""
//HERE THE FUNCTION {calledFunction} GETS CALLED
@{labelFilePart}.{runningFunction}$ret.{iReturn}
D=A
@SP
A=M
M=D
@SP
M=M+1
@LCL
D=M
@SP
A=M
M=D
@SP
M=M+1
@ARG
D=M
@SP
A=M
M=D
@SP
M=M+1
@THIS
D=M
@SP
A=M
M=D
@SP
M=M+1
@THAT
D=M
@SP
A=M
M=D
@SP
M=M+1
D=M
@5
D=D-A
@{nArgs}
D=D-A
@ARG
M=D
@SP
D=M
@LCL
M=D
@{calledFunction}
0;JMP
({labelFilePart}.{runningFunction}$ret.{iReturn})"""

def functionReturn():
    global labelCounter
    labelCounter = labelCounter + 1
    return f"""
//HERE STARTS RETURN
@LCL
D=M
@FRAME
M=D
@5
A=D-A
D=M
@RET_ADDR
M=D
@SP
M=M-1
A=M
D=M
@ARG
A=M
M=D
@ARG
D=M+1
@SP
M=D
@FRAME
M=M-1
A=M
D=M
@THAT
M=D
@FRAME
M=M-1
A=M
D=M
@THIS
M=D
@FRAME
M=M-1
A=M
D=M
@ARG
M=D
@FRAME
M=M-1
A=M
D=M
@LCL
M=D
@RET_ADDR
A=M
0;JMP"""

functionFinder = {'push local':pushXN, 'push argument':pushXN, 'push this':pushXN, 'push that':pushXN,
'pop local':popXN, 'pop argument':popXN, 'pop this':popXN, 'pop that':popXN,
'push constant':pushConstant, 'push temp':pushTemp, 'pop temp': popTemp,
'push static':pushStatic, 'pop static':popStatic, 'push pointer':pushPointer, 'pop pointer':popPointer,
'and':opAnd, 'or':opOr, 'not':opNot, 'add':opAdd, 'sub':opSub, 'neg':opNeg, 'gt':gt, 'lt':lt, 'eq':eq,
'label':labeler, 'goto':goto, 'if-goto':ifgoto, 'function':function, 'call':callFunction, 'return':functionReturn}

p = Path(sys.argv[1])

if p.is_file():
    vmFile = open(sys.argv[1])
    vmFileContents = vmFile.readlines()
    vmFile.close()
    assemblyFile = open(f'{sys.argv[1][:-3]}.asm', 'w')       #assemblyFile = open(f'{sys.argv[1][:-3]}.asm', 'w') sys.argv[1][:-3]
    vmFileContentsFormatted = []
    labelFilePart = f'{os.path.basename(os.path.normpath(sys.argv[1]))[:-3]}'       #labelFilePart = f'{sys.argv[1][:-3]}'

    vmFileFiltered = []
    for line in vmFileContents:
        filteredLine = re.sub(r'//.*', '', line)
        filteredLine = re.sub(r'\s+', ' ', filteredLine)
        filteredLine = re.sub(r'[^A-Za-z0-9 .-]', '', filteredLine)
        filteredLine = re.sub(r'(?<![A-Za-z0-9])\.|\.(?![A-Za-z0-9])', '', filteredLine)
        filteredLine = re.sub(r'(?<![A-Za-z0-9])-|-(?![A-Za-z0-9])', '', filteredLine).strip()
        vmFileFiltered.append(filteredLine)
    for line in vmFileFiltered:
        line = line.split(' ')
        if line[0] == 'push' or line[0] == 'pop' or line[0] == 'function' or line[0] == 'call':
            vmFileContentsFormatted.append(f'{line[0]} {line[1]} {line[2]}')
        if line[0] == 'label' or line[0] == 'goto' or line[0] == 'if-goto':
            vmFileContentsFormatted.append(f'{line[0]} {line[1]}')
        if line[0] == 'and' or line[0] == 'or' or line[0] == 'not' or line[0] == 'neg' or line[0] == 'add' or line[0] == 'sub' or line[0] == 'eq' or line[0] == 'gt' or line[0] == 'lt' or line[0] == 'return':
            vmFileContentsFormatted.append(f'{line[0]}')

    for line in vmFileContentsFormatted:
        line = line.split(' ')
    #CodeWriter Module - Writes the assembly code that implements the parsed command
        if line[0] == 'function':
            runningFunction = line[1]
        if len(line) > 2:                                                            #TSIMPA TO TRIARI PLHN TWN FUNCTIONS
            if line[0] == 'function':
                translation = functionFinder[f'{line[0]}'](line[2])
                assemblyFile.write(translation)
            elif line[0] == 'call':
                translation = functionFinder[f'{line[0]}'](line[1], line[2])
                assemblyFile.write(translation)
            else:
                translation = functionFinder[f'{line[0]} {line[1]}'](line[1], line[2])
                assemblyFile.write(translation)
        elif len(line) > 1:
            translation = functionFinder[f'{line[0]}'](line[1])
            assemblyFile.write(translation)
        else:
            translation = functionFinder[f'{line[0]}']()
            assemblyFile.write(translation)
    assemblyFile.close()

if p.is_dir():
    assemblyFileName = os.path.basename(os.path.normpath(sys.argv[1]))
    assemblyFile = open(f'{assemblyFileName}.asm', 'w')       #assemblyFile = open(f'{sys.argv[1]}.asm', 'w')
    assemblyFile.write('@256\nD=A\n@SP\nM=D')
    vmFileVerified = os.listdir(sys.argv[1])
    sysinitcounter = 0
    #vmFileContentsFormatted = []
    for fileInList in vmFileVerified[:]:
        if fileInList[-3:] != '.vm':
            vmFileVerified.remove(fileInList)
    #assemblyFile = open(f'funkel{sys.argv[1]}.asm', 'w')
    for verifiedFile in vmFileVerified:
        if sysinitcounter == 0:
            vmFileContentsFormatted = ['call Sys.init 0']
        else:
            vmFileContentsFormatted = []
        labelFilePart = f'{verifiedFile[:-3]}'   #f'{verifiedFile[:-3]}'
        print(f'The filePart is {labelFilePart}')
        #assemblyFile.write(f'\n//Here starts {verifiedFile}')
        vmFile = open(f'{sys.argv[1]}/{verifiedFile}')
        vmFileContents = vmFile.readlines()
        vmFile.close()

        vmFileFiltered = []
        for line in vmFileContents:
            filteredLine = re.sub(r'//.*', '', line)
            filteredLine = re.sub(r'\s+', ' ', filteredLine)
            filteredLine = re.sub(r'[^A-Za-z0-9 .-]', '', filteredLine)
            filteredLine = re.sub(r'(?<![A-Za-z0-9])\.|\.(?![A-Za-z0-9])', '', filteredLine)
            filteredLine = re.sub(r'(?<![A-Za-z0-9])-|-(?![A-Za-z0-9])', '', filteredLine).strip()
            vmFileFiltered.append(filteredLine)

        for line in vmFileFiltered:
            line = line.split(' ')
            if line[0] == 'push' or line[0] == 'pop' or line[0] == 'function' or line[0] == 'call':
                vmFileContentsFormatted.append(f'{line[0]} {line[1]} {line[2]}')
            if line[0] == 'label' or line[0] == 'goto' or line[0] == 'if-goto':
                vmFileContentsFormatted.append(f'{line[0]} {line[1]}')
            if line[0] == 'and' or line[0] == 'or' or line[0] == 'not' or line[0] == 'neg' or line[0] == 'add' or line[0] == 'sub' or line[0] == 'eq' or line[0] == 'gt' or line[0] == 'lt' or line[0] == 'return':
                vmFileContentsFormatted.append(f'{line[0]}')

        for line in vmFileContentsFormatted:
            line = line.split(' ')
    #CodeWriter Module - Writes the assembly code that implements the parsed command
            if line[0] == 'function':
                runningFunction = line[1]
            if len(line) > 2:                                                            #TSIMPA TO TRIARI PLHN TWN FUNCTIONS
                if line[0] == 'function':
                    translation = functionFinder[f'{line[0]}'](line[2])
                    assemblyFile.write(translation)
                elif line[0] == 'call':
                    translation = functionFinder[f'{line[0]}'](line[1], line[2])
                    assemblyFile.write(translation)
                else:
                    translation = functionFinder[f'{line[0]} {line[1]}'](line[1], line[2])
                    assemblyFile.write(translation)
            elif len(line) > 1:
                translation = functionFinder[f'{line[0]}'](line[1])
                assemblyFile.write(translation)
            else:
                translation = functionFinder[f'{line[0]}']()
                assemblyFile.write(translation)
        sysinitcounter = sysinitcounter + 1
    assemblyFile.close()
