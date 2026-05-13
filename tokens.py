OPCODE   = "OPCODE"
REGISTER = "REGISTER"
CONSTANT = "CONSTANT"
COMMA    = "COMMA"
ARROW    = "ARROW"
EOL      = "EOL"
EOF      = "EOF"
ERROR    = "ERROR"


class Token:
    def __init__(self, category, lexeme, line):
        self.category = category
        self.lexeme = lexeme
        self.line = line

    def __repr__(self):
        return f"{self.line} {self.category} {self.lexeme}"
