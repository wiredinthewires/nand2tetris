
#The VMWriter module for project 11 of the nand2tetris course. I employed some new techniques I learnt on this project
#Alway nice to be learning and trying new stuff, I hope it all works out

class VMWriter:
    def __init__(self, outputFile):
        self.output = open(outputFile, 'w')

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.output.close()

    def writePush(self, segment, index):
        self.output.write(f'push {segment} {str(index)}\n')

    def writePop(self, segment, index):
        self.output.write(f'pop {segment} {str(index)}\n')

    def writeArithmetic(self, command):
        self.output.write(f'{command}\n')

    def writeLabel(self, label):
        self.output.write(f'label {label}\n')

    def writeGoto(self, label):
        self.output.write(f'goto {label}\n')

    def writeIfGoto(self, label):
        self.output.write(f'if-goto {label}\n')

    def writeCall(self, name, nArgs):
        self.output.write(f'call {name} {str(nArgs)}\n')

    def writeFunction(self, name, nVars):
        self.output.write(f'function {name} {str(nVars)}\n')

    def writeReturn(self):
        self.output.write(f'return\n')

    def close(self):
        self.output.close()
