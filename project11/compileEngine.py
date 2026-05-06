from Tokenizer import Tokenizer
from SymbolTable import SymbolTable
from VMWriter import VMWriter

class compileEngine:
    def __init__(self, tokenizerOutput, outputFile):
        self.tokenizerOutput = tokenizerOutput
        self.symboltable = SymbolTable()
        self.vmwriter = VMWriter(outputFile)
        self.currentClass = ''
        self.currentSubroutine = ''
        self.kindToSegment = {'field':'this', 'static':'static', 'var':'local', 'arg':'argument'}
        self.callNArgs = 0
        self.labelCounter = 0
        self.isConstructor = False
        self.isMethod = False
        self.compileClass()
        self.vmwriter.close()

    def compileClass(self):
        self.currentClass = ''
        self.tokenizerOutput.advance()
        self.currentClass = self.tokenizerOutput.currentToken
        for a in range(2):
            self.tokenizerOutput.advance()
        while self.tokenizerOutput.currentToken in ['field', 'static']:
            self.compileClassVarDec()
        while self.tokenizerOutput.currentToken in ['constructor', 'function', 'method']:
            self.compileSubroutineDec()
        self.tokenizerOutput.advance()

    def compileClassVarDec(self):
        currentKind = self.tokenizerOutput.currentToken
        self.tokenizerOutput.advance()
        currentType = self.tokenizerOutput.currentToken
        self.tokenizerOutput.advance()
        while self.tokenizerOutput.currentToken != ';':
            if self.tokenizerOutput.currentToken == ',':
                self.tokenizerOutput.advance()
            else:
                currentName = self.tokenizerOutput.currentToken
                self.symboltable.define(currentName, currentType, currentKind)
                self.tokenizerOutput.advance()
        self.tokenizerOutput.advance()

    def compileSubroutineDec(self):
        self.isConstructor = False
        self.isMethod = False
        self.symboltable.resetSubroutine()
        self.callNArgs = 0
        self.labelCounter = 0
        if self.tokenizerOutput.currentToken == 'constructor':
            self.isConstructor = True
        if self.tokenizerOutput.currentToken == 'method':
            self.isMethod = True
            self.symboltable.define('this', self.currentClass, 'arg')
        for b in range (2):
            self.tokenizerOutput.advance()
        self.currentSubroutine = self.tokenizerOutput.currentToken
        self.tokenizerOutput.advance()
        self.compileParameterList()
        self.tokenizerOutput.advance()
        self.compileSubroutineBody()

    def compileParameterList(self):
        self.tokenizerOutput.advance()
        while self.tokenizerOutput.currentToken != ')':
            if self.tokenizerOutput.currentToken == ',':
                self.tokenizerOutput.advance()
            else:
                currentType = self.tokenizerOutput.currentToken
                self.tokenizerOutput.advance()
                currentName = self.tokenizerOutput.currentToken
                self.symboltable.define(currentName, currentType, 'arg')
                self.tokenizerOutput.advance()

    def compileSubroutineBody(self):
        self.tokenizerOutput.advance()
        while self.tokenizerOutput.currentToken == 'var':
            self.compileVarDec()
        if self.isMethod:
            self.vmwriter.writeFunction(f'{self.currentClass}.{self.currentSubroutine}', self.symboltable.varCount('var'))
            self.vmwriter.writePush('argument', 0)
            self.vmwriter.writePop('pointer', 0)
        elif self.isConstructor:
            self.vmwriter.writeFunction(f'{self.currentClass}.new', self.symboltable.varCount('var'))
            self.vmwriter.writePush('constant', self.symboltable.varCount('field'))
            self.vmwriter.writeCall('Memory.alloc', 1)
            self.vmwriter.writePop('pointer', 0)
        else:
            self.vmwriter.writeFunction(f'{self.currentClass}.{self.currentSubroutine}', self.symboltable.varCount('var'))
        self.compileStatements()
        self.tokenizerOutput.advance()

    def compileVarDec(self):
        self.tokenizerOutput.advance()
        currentType = self.tokenizerOutput.currentToken
        self.tokenizerOutput.advance()
        while self.tokenizerOutput.currentToken != ';':
            if self.tokenizerOutput.currentToken == ',':
                self.tokenizerOutput.advance()
            else:
                currentName = self.tokenizerOutput.currentToken
                self.symboltable.define(currentName, currentType, 'var')
                self.tokenizerOutput.advance()
        self.tokenizerOutput.advance()

    def compileStatements(self):
        while self.tokenizerOutput.currentToken in ['let', 'if', 'while', 'do', 'return']:
            if self.tokenizerOutput.currentToken == 'let':
                self.compileLet()
            elif self.tokenizerOutput.currentToken == 'if':
                self.compileIf()
            elif self.tokenizerOutput.currentToken == 'while':
                self.compileWhile()
            elif self.tokenizerOutput.currentToken == 'do':
                self.compileDo()
            elif self.tokenizerOutput.currentToken == 'return':
                self.compileReturn()

    def compileLet(self):
        self.tokenizerOutput.advance()
        currentKind = self.symboltable.kind_of(self.tokenizerOutput.currentToken)
        currentIndex = self.symboltable.index_of(self.tokenizerOutput.currentToken)
        self.tokenizerOutput.advance()
        if self.tokenizerOutput.currentToken == '[':
            self.vmwriter.writePush(self.kindToSegment[currentKind], currentIndex)
            self.tokenizerOutput.advance()
            self.compileExpression()
            self.vmwriter.writeArithmetic('add')
            for e in range(2):
                self.tokenizerOutput.advance()
            self.compileExpression()
            self.vmwriter.writePop('temp', 0)
            self.vmwriter.writePop('pointer', 1)
            self.vmwriter.writePush('temp', 0)
            self.vmwriter.writePop('that', 0)
            self.tokenizerOutput.advance()
        else:
            self.tokenizerOutput.advance()
            self.compileExpression()
            self.vmwriter.writePop(self.kindToSegment[currentKind], currentIndex)
            self.tokenizerOutput.advance()

    def compileIf(self):
        L1 = f'{self.currentClass}.{self.currentSubroutine}${str(self.labelCounter)}'
        self.labelCounter += 1
        L2 = f'{self.currentClass}.{self.currentSubroutine}${str(self.labelCounter)}'
        self.labelCounter += 1
        self.tokenizerOutput.advance()
        self.tokenizerOutput.advance()
        self.compileExpression()
        self.vmwriter.writeArithmetic('not')
        self.vmwriter.writeIfGoto(L1)
        self.tokenizerOutput.advance()
        self.tokenizerOutput.advance()
        self.compileStatements()
        self.vmwriter.writeGoto(L2)
        self.vmwriter.writeLabel(L1)
        self.tokenizerOutput.advance()
        if self.tokenizerOutput.currentToken == 'else':
            self.tokenizerOutput.advance()
            self.tokenizerOutput.advance()
            self.compileStatements()
            self.tokenizerOutput.advance()
        self.vmwriter.writeLabel(L2)

    def compileWhile(self):
        L1 = f'{self.currentClass}.{self.currentSubroutine}${str(self.labelCounter)}'
        self.labelCounter += 1
        L2 = f'{self.currentClass}.{self.currentSubroutine}${str(self.labelCounter)}'
        self.labelCounter += 1
        self.vmwriter.writeLabel(L1)
        self.tokenizerOutput.advance()
        self.tokenizerOutput.advance()
        self.compileExpression()
        self.tokenizerOutput.advance()
        self.vmwriter.writeArithmetic('not')
        self.vmwriter.writeIfGoto(L2)
        self.tokenizerOutput.advance()
        self.compileStatements()
        self.tokenizerOutput.advance()
        self.vmwriter.writeGoto(L1)
        self.vmwriter.writeLabel(L2)

    def compileDo(self):
        self.callNArgs = 0
        functionToCall = ''
        self.tokenizerOutput.advance()
        functionToCall += str(self.tokenizerOutput.currentToken)
        self.tokenizerOutput.advance()
        if self.tokenizerOutput.currentToken == '(':
            self.callNArgs += 1
            self.vmwriter.writePush('pointer', 0)
            self.compileExpressionList()
            self.vmwriter.writeCall(f'{self.currentClass}.{functionToCall}', self.callNArgs)
            self.vmwriter.writePop('temp', 0)
        #
        else:
            if self.symboltable.kind_of(functionToCall) != 'NONE':
                varType = self.symboltable.type_of(functionToCall)
                self.vmwriter.writePush(self.kindToSegment[self.symboltable.kind_of(functionToCall)], self.symboltable.index_of(functionToCall))
                self.callNArgs += 1
                self.tokenizerOutput.advance()
                functionToCall = f'{str(self.tokenizerOutput.currentToken)}'
                self.tokenizerOutput.advance()
                self.compileExpressionList()
                self.vmwriter.writeCall(f'{varType}.{functionToCall}', self.callNArgs)
                self.vmwriter.writePop('temp', '0')
            else:
                functionToCall += str(self.tokenizerOutput.currentToken)
                self.tokenizerOutput.advance()
                functionToCall += f'{str(self.tokenizerOutput.currentToken)}'
                self.tokenizerOutput.advance()
                self.compileExpressionList()
                self.vmwriter.writeCall(functionToCall, self.callNArgs)
                self.vmwriter.writePop('temp', '0')
        self.tokenizerOutput.advance()
        self.tokenizerOutput.advance()

    def compileReturn(self):
        self.tokenizerOutput.advance()
        if self.tokenizerOutput.currentToken != ';':
            self.compileExpression()
            self.vmwriter.writeReturn()
        else:
            self.vmwriter.writePush('constant', '0')
            self.vmwriter.writeReturn()
        self.tokenizerOutput.advance()

    def compileExpression(self):
        self.compileTerm()
        ops = {'+':'add', '-':'sub', '*':'call Math.multiply 2', '/':'call Math.divide 2', '&':'and', '|':'or', '<':'lt', '>':'gt', '=':'eq'}
        while self.tokenizerOutput.currentToken in ops:
            op = self.tokenizerOutput.currentToken
            self.tokenizerOutput.advance()
            self.compileTerm()
            self.vmwriter.writeArithmetic(ops[op])

    def compileTerm(self):
        token = self.tokenizerOutput.currentToken
        if token == '(':
            self.tokenizerOutput.advance()
            self.compileExpression()
            self.tokenizerOutput.advance()
        elif token in ['-', '~']:
            self.tokenizerOutput.advance()
            self.compileTerm()
            if token == '-':
                self.vmwriter.writeArithmetic('neg')
            else:
                self.vmwriter.writeArithmetic('not')
        elif token.isdigit():
            self.vmwriter.writePush('constant', token)
            self.tokenizerOutput.advance()
        elif token.startswith('"'):
            strinExpression = token[1:-1]
            self.vmwriter.writePush('constant', len(strinExpression))
            self.vmwriter.writeCall('String.new', 1)
            for letter in strinExpression:
                self.vmwriter.writePush('constant', ord(letter))
                self.vmwriter.writeCall('String.appendChar', 2)
            self.tokenizerOutput.advance()
        elif token in ['true', 'false', 'null', 'this']:
            if token == 'false':
                self.vmwriter.writePush('constant', 0)
            elif token == 'true':
                self.vmwriter.writePush('constant', 1)
                self.vmwriter.writeArithmetic('neg')
            elif token == 'null':
                self.vmwriter.writePush('constant', 0)
            else:
                self.vmwriter.writePush('pointer', 0)
            self.tokenizerOutput.advance()
        else:
            temp = token
            self.tokenizerOutput.advance()
            if self.tokenizerOutput.currentToken == '[':
                self.vmwriter.writePush(self.kindToSegment[self.symboltable.kind_of(temp)], self.symboltable.index_of(temp))
                self.tokenizerOutput.advance()
                self.compileExpression()
                self.vmwriter.writeArithmetic('add')
                self.vmwriter.writePop('pointer', 1)
                self.vmwriter.writePush('that', 0)
                self.tokenizerOutput.advance()
            elif self.tokenizerOutput.currentToken in ['(', '.']:
                self.callNArgs = 0
                if self.tokenizerOutput.currentToken == '.':
                    if self.symboltable.kind_of(temp) != 'NONE':
                        varType = self.symboltable.type_of(temp)
                        self.callNArgs += 1
                        self.vmwriter.writePush(self.kindToSegment[self.symboltable.kind_of(temp)], self.symboltable.index_of(temp))
                        self.tokenizerOutput.advance()
                        callingFunc = f'{varType}.{self.tokenizerOutput.currentToken}'
                        self.tokenizerOutput.advance()
                    else:
                        self.callNArgs = 0
                        callingFunc = f'{temp}{self.tokenizerOutput.currentToken}'
                        self.tokenizerOutput.advance()
                        callingFunc += f'{self.tokenizerOutput.currentToken}'
                        self.tokenizerOutput.advance()
                else:
                    self.callNArgs += 1
                    self.vmwriter.writePush('pointer', 0)
                    callingFunc = f'{self.currentClass}.{temp}'
                self.compileExpressionList()
                self.vmwriter.writeCall(callingFunc, self.callNArgs)
                self.tokenizerOutput.advance()
            else:
                self.vmwriter.writePush(self.kindToSegment[self.symboltable.kind_of(temp)], self.symboltable.index_of(temp))

    def compileExpressionList(self):
        self.tokenizerOutput.advance()
        if self.tokenizerOutput.currentToken != ')':
            self.callNArgs += 1
            self.compileExpression()
            while self.tokenizerOutput.currentToken == ',':
                self.callNArgs += 1
                self.tokenizerOutput.advance()
                self.compileExpression()
