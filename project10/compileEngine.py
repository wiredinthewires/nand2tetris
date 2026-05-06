from Tokenizer import Tokenizer

class compileEngine:
    def __init__(self, tokenizerOutput, outputFile):
        self.tokenizerOutput = tokenizerOutput
        self.outputFile = outputFile
        self.indentationLevel = 0
        self.compileClass()

    def compileClass(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<class>\n")
        self.indentationLevel = self.indentationLevel + 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + f"<keyword> {self.tokenizerOutput.currentToken} </keyword>\n")
        self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + f"<identifier> {self.tokenizerOutput.currentToken} </identifier>\n")
        self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + f"<symbol> {self.tokenizerOutput.currentToken} </symbol>\n")
        self.tokenizerOutput.advance()
        while self.tokenizerOutput.currentToken in ['field', 'static']:
            self.compileClassVarDec()
        while self.tokenizerOutput.currentToken in ['constructor', 'function', 'method']:
            self.compileSubroutineDec()
        self.outputFile.write(" " * (self.indentationLevel * 2) + f"<symbol> {self.tokenizerOutput.currentToken} </symbol>\n")
        self.tokenizerOutput.advance()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</class>\n")

    def compileClassVarDec(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<classVarDec>\n")
        self.indentationLevel = self.indentationLevel + 1
        while self.tokenizerOutput.currentToken != ';':
            tag = "keyword" if self.tokenizerOutput.currentToken in ['static', 'field', 'int', 'char', 'boolean'] else "identifier"
            if self.tokenizerOutput.currentToken == ',': tag = "symbol"
            self.outputFile.write(" " * (self.indentationLevel * 2) + f"<{tag}> {self.tokenizerOutput.currentToken} </{tag}>\n")
            self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ; </symbol>\n")
        self.tokenizerOutput.advance()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</classVarDec>\n")

    def compileSubroutineDec(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<subroutineDec>\n")
        self.indentationLevel = self.indentationLevel + 1
        while self.tokenizerOutput.currentToken != '(':
            tag = "keyword" if self.tokenizerOutput.currentToken in ['constructor', 'function', 'method', 'void', 'int', 'char', 'boolean'] else "identifier"
            self.outputFile.write(" " * (self.indentationLevel * 2) + f"<{tag}> {self.tokenizerOutput.currentToken} </{tag}>\n")
            self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ( </symbol>\n")
        self.tokenizerOutput.advance()
        self.compileParameterList()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ) </symbol>\n")
        self.tokenizerOutput.advance()
        self.compileSubroutineBody()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</subroutineDec>\n")

    def compileParameterList(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<parameterList>\n")
        self.indentationLevel = self.indentationLevel + 1
        while self.tokenizerOutput.currentToken != ')':
            tag = "keyword" if self.tokenizerOutput.currentToken in ['int', 'char', 'boolean'] else "identifier"
            if self.tokenizerOutput.currentToken == ',': tag = "symbol"
            self.outputFile.write(" " * (self.indentationLevel * 2) + f"<{tag}> {self.tokenizerOutput.currentToken} </{tag}>\n")
            self.tokenizerOutput.advance()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</parameterList>\n")

    def compileSubroutineBody(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<subroutineBody>\n")
        self.indentationLevel = self.indentationLevel + 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> { </symbol>\n")
        self.tokenizerOutput.advance()
        while self.tokenizerOutput.currentToken == 'var':
            self.compileVarDec()
        self.compileStatements()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> } </symbol>\n")
        self.tokenizerOutput.advance()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</subroutineBody>\n")

    def compileVarDec(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<varDec>\n")
        self.indentationLevel = self.indentationLevel + 1
        while self.tokenizerOutput.currentToken != ';':
            tag = "keyword" if self.tokenizerOutput.currentToken in ['var', 'int', 'char', 'boolean'] else "identifier"
            if self.tokenizerOutput.currentToken == ',': tag = "symbol"
            self.outputFile.write(" " * (self.indentationLevel * 2) + f"<{tag}> {self.tokenizerOutput.currentToken} </{tag}>\n")
            self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ; </symbol>\n")
        self.tokenizerOutput.advance()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</varDec>\n")

    def compileStatements(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<statements>\n")
        self.indentationLevel = self.indentationLevel + 1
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
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</statements>\n")

    def compileLet(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<letStatement>\n")
        self.indentationLevel = self.indentationLevel + 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<keyword> let </keyword>\n")
        self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + f"<identifier> {self.tokenizerOutput.currentToken} </identifier>\n")
        self.tokenizerOutput.advance()
        if self.tokenizerOutput.currentToken == '[':
            self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> [ </symbol>\n")
            self.tokenizerOutput.advance()
            self.compileExpression()
            self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ] </symbol>\n")
            self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> = </symbol>\n")
        self.tokenizerOutput.advance()
        self.compileExpression()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ; </symbol>\n")
        self.tokenizerOutput.advance()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</letStatement>\n")

    def compileIf(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<ifStatement>\n")
        self.indentationLevel = self.indentationLevel + 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<keyword> if </keyword>\n")
        self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ( </symbol>\n")
        self.tokenizerOutput.advance()
        self.compileExpression()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ) </symbol>\n")
        self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> { </symbol>\n")
        self.tokenizerOutput.advance()
        self.compileStatements()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> } </symbol>\n")
        self.tokenizerOutput.advance()
        if self.tokenizerOutput.currentToken == 'else':
            self.outputFile.write(" " * (self.indentationLevel * 2) + "<keyword> else </keyword>\n")
            self.tokenizerOutput.advance()
            self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> { </symbol>\n")
            self.tokenizerOutput.advance()
            self.compileStatements()
            self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> } </symbol>\n")
            self.tokenizerOutput.advance()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</ifStatement>\n")

    def compileWhile(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<whileStatement>\n")
        self.indentationLevel = self.indentationLevel + 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<keyword> while </keyword>\n")
        self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ( </symbol>\n")
        self.tokenizerOutput.advance()
        self.compileExpression()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ) </symbol>\n")
        self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> { </symbol>\n")
        self.tokenizerOutput.advance()
        self.compileStatements()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> } </symbol>\n")
        self.tokenizerOutput.advance()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</whileStatement>\n")

    def compileDo(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<doStatement>\n")
        self.indentationLevel = self.indentationLevel + 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<keyword> do </keyword>\n")
        self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + f"<identifier> {self.tokenizerOutput.currentToken} </identifier>\n")
        self.tokenizerOutput.advance()
        if self.tokenizerOutput.currentToken == '.':
            self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> . </symbol>\n")
            self.tokenizerOutput.advance()
            self.outputFile.write(" " * (self.indentationLevel * 2) + f"<identifier> {self.tokenizerOutput.currentToken} </identifier>\n")
            self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ( </symbol>\n")
        self.tokenizerOutput.advance()
        self.compileExpressionList()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ) </symbol>\n")
        self.tokenizerOutput.advance()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ; </symbol>\n")
        self.tokenizerOutput.advance()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</doStatement>\n")

    def compileReturn(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<returnStatement>\n")
        self.indentationLevel = self.indentationLevel + 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<keyword> return </keyword>\n")
        self.tokenizerOutput.advance()
        if self.tokenizerOutput.currentToken != ';':
            self.compileExpression()
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ; </symbol>\n")
        self.tokenizerOutput.advance()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</returnStatement>\n")

    def compileExpression(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<expression>\n")
        self.indentationLevel = self.indentationLevel + 1
        self.compileTerm()
        ops = ['+', '-', '*', '/', '&', '|', '<', '>', '=']
        while self.tokenizerOutput.currentToken in ops:
            val = self.tokenizerOutput.currentToken
            if val == '<': val = '&lt;'
            elif val == '>': val = '&gt;'
            elif val == '&': val = '&amp;'
            self.outputFile.write(" " * (self.indentationLevel * 2) + f"<symbol> {val} </symbol>\n")
            self.tokenizerOutput.advance()
            self.compileTerm()
        self.indentationLevel = self.indentationLevel + 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</expression>\n")

    def compileTerm(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<term>\n")
        self.indentationLevel = self.indentationLevel + 1
        token = self.tokenizerOutput.currentToken

        if token == '(':
            self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ( </symbol>\n")
            self.tokenizerOutput.advance()
            self.compileExpression()
            self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ) </symbol>\n")
            self.tokenizerOutput.advance()
        elif token in ['-', '~']:
            self.outputFile.write(" " * (self.indentationLevel * 2) + f"<symbol> {token} </symbol>\n")
            self.tokenizerOutput.advance()
            self.compileTerm()
        elif token.isdigit():
            self.outputFile.write(" " * (self.indentationLevel * 2) + f"<integerConstant> {token} </integerConstant>\n")
            self.tokenizerOutput.advance()
        elif token.startswith('"'):
            self.outputFile.write(" " * (self.indentationLevel * 2) + f"<stringConstant> {token[1:-1]} </stringConstant>\n")
            self.tokenizerOutput.advance()
        elif token in ['true', 'false', 'null', 'this']:
            self.outputFile.write(" " * (self.indentationLevel * 2) + f"<keyword> {token} </keyword>\n")
            self.tokenizerOutput.advance()
        else:
            temp = token
            self.tokenizerOutput.advance()
            if self.tokenizerOutput.currentToken == '[':
                self.outputFile.write(" " * (self.indentationLevel * 2) + f"<identifier> {temp} </identifier>\n")
                self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> [ </symbol>\n")
                self.tokenizerOutput.advance()
                self.compileExpression()
                self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ] </symbol>\n")
                self.tokenizerOutput.advance()
            elif self.tokenizerOutput.currentToken in ['(', '.']:
                self.outputFile.write(" " * (self.indentationLevel * 2) + f"<identifier> {temp} </identifier>\n")
                if self.tokenizerOutput.currentToken == '.':
                    self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> . </symbol>\n")
                    self.tokenizerOutput.advance()
                    self.outputFile.write(" " * (self.indentationLevel * 2) + f"<identifier> {self.tokenizerOutput.currentToken} </identifier>\n")
                    self.tokenizerOutput.advance()
                self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ( </symbol>\n")
                self.tokenizerOutput.advance()
                self.compileExpressionList()
                self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> ) </symbol>\n")
                self.tokenizerOutput.advance()
            else:
                self.outputFile.write(" " * (self.indentationLevel * 2) + f"<identifier> {temp} </identifier>\n")

        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</term>\n")

    def compileExpressionList(self):
        self.outputFile.write(" " * (self.indentationLevel * 2) + "<expressionList>\n")
        self.indentationLevel = self.indentationLevel + 1
        if self.tokenizerOutput.currentToken != ')':
            self.compileExpression()
            while self.tokenizerOutput.currentToken == ',':
                self.outputFile.write(" " * (self.indentationLevel * 2) + "<symbol> , </symbol>\n")
                self.tokenizerOutput.advance()
                self.compileExpression()
        self.indentationLevel = self.indentationLevel - 1
        self.outputFile.write(" " * (self.indentationLevel * 2) + "</expressionList>\n")
