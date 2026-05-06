from dataclasses import dataclass

@dataclass
class Symbol:
    varType: str
    varKind: str
    varIndex: int


class SymbolTable:
    def __init__(self):
        self.classTable = {}
        self.subroutineTable = {}
        self.counter = {'STATIC': 0, 'FIELD': 0, 'ARG': 0, 'VAR': 0}

    #Empties the symbolTable for the subroutine
    def resetSubroutine(self):
        self.subroutineTable = {}
        self.counter['ARG'] = 0
        self.counter['VAR'] = 0

    def define(self, varName, varType, varKind):
        s = Symbol(varType = varType, varKind = varKind, varIndex = self.counter[varKind.upper()])
        self.counter[varKind.upper()] = self.counter[varKind.upper()] + 1
        if varKind.upper() in ['FIELD', 'STATIC']:
            self.classTable[varName] = s
        else:
            self.subroutineTable[varName] = s

    #Returns the number of variables of a given kind
    def varCount(self, varKind):
        return self.counter[varKind.upper()]

    #Returns the kind of a given variable
    def kind_of(self, varName):
        tempKind = self.subroutineTable.get(varName) or self.classTable.get(varName)
        return tempKind.varKind if tempKind else 'NONE'

    #Returns the type of a given variable
    def type_of(self, varName):
        tempType = self.subroutineTable.get(varName) or self.classTable.get(varName)
        return tempType.varType

    #Returns the index of a variable
    def index_of(self, varName):
        tempIndex = self.subroutineTable.get(varName) or self.classTable.get(varName)
        return tempIndex.varIndex


