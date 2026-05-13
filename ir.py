# Double linked list to store IR nodes that was referred to in the document
class OpRecord:
    def set_latency(self, opcode):#Sets the latency of an IR node based on its opcode
        if opcode in ['load', 'store']: return 5
        if opcode == "mult": return 3
        return 1
    def set_unit(self, opcode):#Sets the functional unit of an IR node based on its opcode
        if opcode in ['load', 'store', 'output']: return 0
        if opcode == "mult": return 1
        return -1
    def __init__(self, opcode, line):#Initializes an IR node
        self.opcode = opcode
        self.line = line        
        self.op1 = {'sr': None, 'vr': None, 'pr': None, 'nu': None}
        self.op2 = {'sr': None, 'vr': None, 'pr': None, 'nu': None}
        self.op3 = {'sr': None, 'vr': None, 'pr': None, 'nu': None}      
        self.next = None 
        self.prev = None 

        # Stuff needed for lab 3
        self.latency = self.set_latency(opcode)
        self.functional_unit = self.set_unit(opcode)
        self.parents = []
        self.children = []
        self.priority = 0
        self.degree = 0

class IRList:
    def __init__(self):#Initializes the IR list
        self.head = None
        self.tail = None

    def append(self, opcode, line):#Appends a new IR node to the list
        new_node = OpRecord(opcode, line)
        if not self.head:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            new_node.prev = self.tail
            self.tail = new_node
        return new_node