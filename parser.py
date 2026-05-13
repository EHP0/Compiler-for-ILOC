import sys
from tokens import *
from Scanner import Scanner
from ir import IRList

class Parser:
    def __init__(self, filename): #Connects Scanner to Parser
        self.scanner = Scanner(filename)
        self.current = self.scanner.next_token()
        self.errors = 0
        self.ir = IRList()

    def advance(self): #Advances to the next token
        self.current = self.scanner.next_token()

    def expect(self, category, context = ""):
        if self.current.category == category:#Showcases what is found when encountering unexpected token
            lexeme = self.current.lexeme
            self.advance()
            return lexeme
        expected_name = category.replace('_', ' ')
        current_name = self.current.category
        current_lexeme = self.current.lexeme if self.current.lexeme else "EOF"
        
        message = f"expected {expected_name}"
        if context:
            message += f" for '{context}'"
        message += f", but found {current_name} ('{current_lexeme}')"
        
        self.error(message)
        return None

    def error(self, msg):
        print(f"ERROR {self.current.line}: {msg}", file=sys.stderr)
        self.errors += 1
        self.synchronize()

    def synchronize(self):
        while self.current.category not in (EOL, EOF):
            self.advance()

    def parse(self):
        while self.current.category != EOF:
            if self.current.category == EOL:
                self.advance()
                continue
            self.parse_instruction()
            if self.current.category == EOL:
                self.advance()
        return self.errors == 0

    def parse_instruction(self):
        token = self.current
        line = token.line
        if token.category != OPCODE:
            found_string = token.lexeme if token.lexeme else "EOF"
            self.error(f"Opcode missing. Found unexpected string: '{found_string}'") #Showcases string found in error message
            return False
        opcode = token.lexeme
        self.advance()

        if opcode in ("add", "sub", "mult", "lshift", "rshift"):#Handles 3-address opcodes
            self.parse_3(opcode, line)
        elif opcode in ("load", "store"):
            self.parse_binary(opcode, line)
        elif opcode == "loadI":
            self.parse_loadI(opcode, line)
        elif opcode == "nop":
            self.expect(EOL)
        elif opcode == "output":
            self.parse_output(opcode, line)
        else:
            self.error(f"unsupported opcode {opcode}")

    def parse_3(self, opcode, line): #Handles 3-address opcodes (r1, r2 => r3)
        r1 = self.expect(REGISTER)
        if r1 is None: return
        
        if self.expect(COMMA) is None: return
        
        r2 = self.expect(REGISTER)
        if r2 is None: return
        
        if self.expect(ARROW) is None: return
        
        r3 = self.expect(REGISTER)
        if r3 is None: return

        node = self.ir.append(opcode, line)#Creates new IR node
        node.op1['sr'] = int(r1[1:])#Extracts register numbers
        node.op2['sr'] = int(r2[1:])
        node.op3['sr'] = int(r3[1:])
        
        self.expect(EOL)

    def parse_binary(self, opcode, line):#Handles 2-address opcodes (r1 => r3)
        r1 = self.expect(REGISTER)
        if r1 is None: return
        
        if self.expect(ARROW) is None: return
        
        r3 = self.expect(REGISTER)
        if r3 is None: return

        node = self.ir.append(opcode, line)
        node.op1['sr'] = int(r1[1:])
        node.op3['sr'] = int(r3[1:])
        
        self.expect(EOL)

    def parse_loadI(self, opcode, line):#Handles loadI opcode (constant => r3) remember loadI loads a constant into a register
        val = self.expect(CONSTANT)
        if val is None: return
        
        if self.expect(ARROW) is None: return
        
        r3 = self.expect(REGISTER)
        if r3 is None: return

        node = self.ir.append(opcode, line)
        node.op1['sr'] = int(val)
        node.op3['sr'] = int(r3[1:])
        
        self.expect(EOL)

    def parse_output(self, opcode, line):
        val = self.expect(CONSTANT)
        if val is None: return
        
        node = self.ir.append(opcode, line)
        node.op1['sr'] = int(val)
        
        self.expect(EOL)