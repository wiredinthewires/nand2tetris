#N2T ASSEMBLER
from pathlib import Path
import os, re

comp = {'0': '0101010', '1': '0111111', '-1': '0111010', 'D': '0001100',
'A': '0110000', 'M': '1110000', '!D': '0001101', '!A': '0110001',
'!M': '1110001', '-D': '0001111', '-A': '0110011', '-M': '1110011',
'D+1': '0011111', 'A+1': '0110111', 'M+1': '1110111', 'D-1': '0001110',
'A-1': '0110010', 'M-1': '1110010', 'D+A': '0000010', 'D+M': '1000010',
'D-A': '0010011', 'D-M': '1010011', 'A-D': '0000111', 'M-D': '1000111',
'D&A': '0000000', 'D&M': '0000000', 'M&A': '1000000', 'D|A': '0010101', 'D|M': '1010101'}

dest = {'null': '000', 'M': '001', 'D': '010', 'MD': '011', 'A': '100', 'AM': '101', 'AD': '110', 'AMD': '111'}

jump = {'null': '000', 'JGT': '001', 'JEQ': '010', 'JGE': '011', 'JLT': '100', 'JNE': '101', 'JLE': '110', 'JMP': '111'}

preSymbols = {'R0': '0', 'R1': '1', 'R2': '2', 'R3': '3', 'R4': '4', 'R5': '5', 'R6': '6', 'R7': '7',
'R8': '8', 'R9': '9', 'R10': '10', 'R11': '11', 'R12': '12', 'R13': '13', 'R14': '14', 'R15': '15',
'SCREEN': '16384', 'KBD': '24576', 'SP': '0', 'LCL': '1', 'ARG': '2', 'THIS': '3', 'THAT': '4'}

os.chdir('C:/Users/Thanos/Desktop') #file initialization
assemblyFile = open('C:/Users/Thanos/Desktop/Pong.asm')
assemblyBlock = assemblyFile.read()
handlerFile = open('C:/Users/Thanos/Desktop/handlerFile.txt', 'w')
handlerFile.write('   @' + assemblyBlock.partition('@')[2])
handlerFile.close()
assemblyFile.close()
assemblyFile = open('C:/Users/Thanos/Desktop/handlerFile.txt')
assemblyList = assemblyFile.readlines()
assemblyFile.close()
#os.remove('C:/Users/Thanos/Desktop/handlerFile.txt')
binFile = open('C:/Users/Thanos/Desktop/Pong.hack', 'w')

shifter = 0
for index, instruction in enumerate(assemblyList):    #handles labels
    if instruction[0] == '(':
        preSymbols.setdefault(instruction[1:-2], str(index - shifter))
        shifter = shifter + 1

availableAddress = 16
compareLen = len(preSymbols)

for line in assemblyList:           #removes whitespace garbage before the command
    if line[0] == ' ':
        command = line[3:]
    else:
        command = line

    if command[0] == '(':           #skip self-referential lines
        continue

    command = command.partition(' ')[0]

    if command == '\n':             #handles newline characters
        continue

    if command[0] == '/':           #handles description
        continue

    if command[-1] == '\n':
        command = command[:-1]

    if command[0] == '@':           #handles type A instructions
        if command[1:].isdecimal():
            aInstruction = ('0' * (16 - len(str(bin(int(command[1:]))[2:])))) + str(bin(int(command[1:]))[2:])
            binFile.write(f'{aInstruction}\n')
        else:
            symbolicA = preSymbols.setdefault(command[1:], str(availableAddress))
            symbolsLen = len(preSymbols)
            if symbolsLen != compareLen:
                compareLen = symbolsLen
                availableAddress = availableAddress + 1
            aInstruction = ('0' * (16 - len(str(bin(int(symbolicA))[2:])))) + str(bin(int(symbolicA))[2:])
            binFile.write(f'{aInstruction}\n')
        continue

    lineSplit = command.partition('=') #handles type C instructions
    if lineSplit[1] == '=':
        cInstruction = '111' + comp[lineSplit[2]] + dest[lineSplit[0]] + jump['null']
    else:
        lineSplit = command.partition(';')
        cInstruction = '111' + comp[lineSplit[0]] + dest['null'] + jump[lineSplit[2]]
    binFile.write(f'{cInstruction}\n')

binFile.close()
print(preSymbols)

print('TRANSLATION COMPLETE.')
