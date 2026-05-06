import re

class Tokenizer:
    def __init__(self, fileToTokenize):
        self.tokens = self.tokenize(fileToTokenize)
        #print(self.tokens)
        self.pointer = 0    #The pointer begins by pointing to the first token
        self.currentToken = self.tokens[self.pointer]  #The current token automatically becomes the first token

    def has_more_tokens(self):
        return self.pointer < len(self.tokens)

    def advance(self):
        self.pointer += 1
        if self.pointer < len(self.tokens):
            self.currentToken = self.tokens[self.pointer]
        else:
            pass

    def tokenize(self, jackFile):
        jackWithoutBlocks = re.sub(r'/\*.*?\*/', '', jackFile, flags=re.DOTALL)     #Removes block comments
        #print(jackWithoutBlocks)
        jackWithoutComments = re.sub(r'//.*', '', jackWithoutBlocks)       #Removes comments
        #print(jackWithoutComments)
        #tokenPattern = r'("[^"\n]*"|\d+|[a-zA-Z_]\w*|[(){};=+\-,\[\]\.\*&|<>\~/])'
        jackTokens = re.findall(r'("[^"\n]*"|\d+|[a-zA-Z_]\w*|[(){};=+\-,\[\]\.\*&|<>\~/])', jackWithoutComments)
        #jackTokens = re.findall(tokenPattern, jackWithoutComments)      #Creates the actual tokens
        return jackTokens

    def symbol(passedToken):
        return f'\t<symbol> {passedToken} </symbol>\n'

    def identifier(passedToken):
        return f'\t<identifier> {passedToken} </identifier>\n'

    def intVal(passedToken):
        return f'\t<integerConstant> {passedToken} </integerConstant>\n'

    def stringVal(passedToken):
        return f'\t<stringConstant> {passedToken[1:-1]} </stringConstant>\n'

    def keyword(passedToken):
        return f'\t<keyword> {passedToken} </keyword>\n'

    def tokenType(passedToken):
        symbolList = ['.', ',', '(', ')', '{', '}', '[', ']', '=', '-', '+', '<', '>', '~', ';', '"', '*', '|', '/']
        keyWordList = ['class', 'method', 'function', 'constructor', 'int', 'boolean', 'char', 'void',
                            'var', 'static', 'field', 'let', 'do', 'if', 'else', 'while', 'return', 'true',
                            'false', 'null', 'this']
        if passedToken in symbolList:
            return Tokenizer.symbol(passedToken)
        elif passedToken in keyWordList:
            return Tokenizer.keyword(passedToken)
        elif passedToken.isnumeric():
            return Tokenizer.intVal(passedToken)
        elif passedToken[0] == '"':
            return Tokenizer.stringVal(passedToken)
        else:
            return Tokenizer.identifier(passedToken)
