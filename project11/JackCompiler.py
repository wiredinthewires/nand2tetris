import os
import sys
from pathlib import Path
from Tokenizer import Tokenizer
from compileEngine import compileEngine

class JackCompiler:
    def compile(self, fileToAnalyze, outputFile):
        tokens = Tokenizer(fileToAnalyze)
        engine = compileEngine(tokens, outputFile)

p = Path(sys.argv[1])

if p.is_file():
    fileToProcess = open(sys.argv[1])   #Open the file I want to tokenize
    fileContents = fileToProcess.read()
    fileToProcess.close()
    #output = open(f'{sys.argv[1][:-5]}.xml', 'w')       #Files end in ".jack" so the 5 last characters must be ignored and the name kept
    output = f'{sys.argv[1][:-5]}.vm'
    compiler = JackCompiler()   #Create a JackAnalyzer object
    compiler.compile(fileContents, output)  #Use the analyze function to analyze the file
    #output.close()

if p.is_dir():
    jackFileVerified = os.listdir(sys.argv[1])
    for file in jackFileVerified[:]:
        if file[-5:] != '.jack':
            jackFileVerified.remove(file)
    for file in jackFileVerified:
        fileToProcess = open(os.path.join(sys.argv[1], file))
        fileContents = fileToProcess.read()
        fileToProcess.close()
        output = output = os.path.join(sys.argv[1], f'{file[:-5]}.vm')
        compiler = JackCompiler()
        compiler.compile(fileContents, output)
