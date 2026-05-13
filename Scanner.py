from tokens import *
import sys

OPCODES = {"load", "loadI", "store", "add", "sub",
           "mult", "lshift", "rshift", "output", "nop"}

class Scanner:
    def __init__(self, filename=None):
        self.buff = "" 
        self.pos = 0 
        self.line_number = 0
        self.file = None
        if filename:
            self.file_stuff(filename)

    def file_stuff(self, filename):
        try:
            self.file = open(filename, 'r')
        except IOError:
            print(f"Error: could not open file {filename}", file=sys.stderr)
            sys.exit(1)

    def next_token(self):
        while True:
            if self.pos >= len(self.buff):
                if not self.file:
                    return Token(EOF, "", self.line_number)
                self.buff = self.file.readline()
                if not self.buff:
                    return Token(EOF, "", self.line_number)
                self.line_number += 1
                self.pos = 0

            # Skip whitespace 
            while self.pos < len(self.buff) and self.buff[self.pos] in (' ', '\t'):
                self.pos += 1
            
            # Check for EOL
            if self.pos < len(self.buff) and self.buff[self.pos] in ('\r', '\n'):
                self.pos = len(self.buff) 
                return Token(EOL, "\\n", self.line_number)

            if self.pos >= len(self.buff): continue

            #Skip Comments (//) 
            if self.buff[self.pos:self.pos+2] == "//":
                self.pos = len(self.buff)
                return Token(EOL, "\\n", self.line_number)

            #Check for EOL
            if self.buff[self.pos] in ('\r', '\n'):
                self.pos += 1
                return Token(EOL, "\\n", self.line_number)

            char = self.buff[self.pos]

            #Handle Opcodes and Registers
            if char.isalpha():
                begin = self.pos
                while self.pos < len(self.buff) and self.buff[self.pos].isalnum():
                    self.pos += 1
                lexeme = self.buff[begin:self.pos]
                
                if lexeme in OPCODES:
                    return Token(OPCODE, lexeme, self.line_number)
                elif lexeme.startswith('r') and lexeme[1:].isdigit():
                    return Token(REGISTER, lexeme, self.line_number)
                else:
                    return Token(ERROR, lexeme, self.line_number)

            #Digits (Constants)
            if char.isdigit():
                begin = self.pos
                while self.pos < len(self.buff) and self.buff[self.pos].isalnum():
                    self.pos += 1
                lexeme = self.buff[begin:self.pos]
                
                if lexeme.isdigit():
                    return Token(CONSTANT, lexeme, self.line_number)
                else:
                    return Token(ERROR, lexeme, self.line_number)

            #comma
            if char == ',':
                self.pos += 1
                return Token(COMMA, ",", self.line_number)
            #arrow
            if self.buff[self.pos:self.pos+2] == "=>":
                self.pos += 2
                return Token(ARROW, "=>", self.line_number)

            #Error for unrecognized characters
            error_char = self.buff[self.pos]
            self.pos += 1
            return Token(ERROR, error_char, self.line_number)