#!/usr/bin/env python3
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from Scanner import Scanner
from parser import Parser
from tokens import EOF

# Lab 2 Allocation and Spilling Code

# --- Handle spilling ---
spillOffsets = {}
nextOffset = 40000 # Start at a large offset to avoid conflicts with any potential stack frames (Helps with k=3)

# def getStackOffset(vr):
#     global nextOffset
#     if vr not in spillOffsets:
#         spillOffsets[vr] = nextOffset
#         nextOffset += 4
#     return spillOffsets[vr]

# --- Rename Pass ---
def rename_pass(ir_list):
    sr_vr = {}
    last_use = {}
    vrCounter = 0
    nodes = []

    current = ir_list.head
    while current:
        nodes.append(current)
        current = current.next

    for i in range(len(nodes) - 1, -1, -1):
        node = nodes[i]

        if node.opcode not in ["store", "output", "nop"]:
            target = node.op3
            sr = target['sr']
            if sr is not None:
                if sr not in sr_vr or sr_vr[sr] is None:
                    sr_vr[sr] = vrCounter
                    vrCounter += 1

                target['vr'] = sr_vr[sr]
                target['nu'] = last_use.get(sr, float('inf'))

                sr_vr[sr] = None
                last_use[sr] = float('inf')

        uses = []
        if node.opcode == "store":
            if node.op1['sr'] is not None:
                uses.append(node.op1)
            if node.op3['sr'] is not None:
                uses.append(node.op3)
        elif node.opcode not in ["output", "loadI", "nop"]:
            if node.op1['sr'] is not None:
                uses.append(node.op1)
            if node.op2['sr'] is not None:
                uses.append(node.op2)

        for op in uses:
            sr = op['sr']
            if sr not in sr_vr or sr_vr[sr] is None:
                sr_vr[sr] = vrCounter
                vrCounter += 1

            op['vr'] = sr_vr[sr]
            op['nu'] = last_use.get(sr, float('inf'))
            last_use[sr] = i     

# --- Allocation Pass ---
# def allocatePass(ir_list, k):
#     # Dynamic reserved register based on k
#     reserved_idx = k - 1
#     prs = k - 1
#     prStack = list(range(prs))

#     vrToPr = {}
#     prToVr = {}
#     prNu = {}
#     vrSpilled = set()

#     constants = {} #Pre-allocate a physical register for the reserved constant if needed
#     curr = ir_list.head
#     while curr:
#         if curr.opcode == "loadI":
#             constants[curr.op3['vr']] = curr.op1['sr']
#         curr = curr.next
#     curr = ir_list.head
#     while curr:
#         used_this_op = set()
#         uses = []

#         if curr.opcode == "store":
#             uses = [curr.op1, curr.op3]
#         elif curr.opcode not in ["loadI", "output", "nop"]:
#             if curr.op1['vr'] is not None:
#                 uses.append(curr.op1)
#             if curr.op2['vr'] is not None:
#                 uses.append(curr.op2)

#         for op in uses:
#             vr = op['vr']
#             if vr not in vrToPr:
#                 if prStack:
#                     pr = prStack.pop()
#                 else:
#                     all_available = [p for p in prNu if p != reserved_idx] # Exclude reserved register from allocation
#                     candidates = [p for p in all_available if p not in used_this_op] # Prefer registers not used in this operation
                    
#                     if not candidates:
#                         candidates = all_available
                    
#                     spill_pr = max(candidates, key=lambda p: prNu[p])
#                     spill_vr = prToVr[spill_pr]

#                     if spill_vr not in constants and spill_vr not in vrSpilled:
#                         offset = getStackOffset(spill_vr)
#                         reserved_name = f"r{reserved_idx}"
#                         print(f"loadI {offset} => {reserved_name}")
#                         print(f"store r{spill_pr} => {reserved_name}")
#                         vrSpilled.add(spill_vr)
#                     del vrToPr[spill_vr]
#                     del prToVr[spill_pr]
#                     del prNu[spill_pr]
#                     pr = spill_pr 


#                 vrToPr[vr] = pr
#                 prToVr[pr] = vr
#                 prNu[pr] = op['nu']

#                 if vr in constants:
#                      print(f"loadI {constants[vr]} => r{pr}")
#                 elif vr in vrSpilled:
#                     offset = getStackOffset(vr)
#                     reserved_name = f"r{reserved_idx}"
#                     print(f"loadI {offset} => {reserved_name}")
#                     print(f"load {reserved_name} => r{pr}")
#             else:
#                 pr = vrToPr[vr]
#                 if op['nu'] > prNu[pr]:
#                     prNu[pr] = op['nu']
#             op['pr'] = vrToPr[vr]
#             used_this_op.add(op['pr'])

#         for op in uses:
#             if op['nu'] == float('inf'):
#                 vr = op['vr']
#                 if vr in vrToPr:
#                     pr = vrToPr[vr]
#                     prStack.append(pr)
#                     del vrToPr[vr]
#                     del prToVr[pr]
#                     del prNu[pr]

#         if curr.opcode not in ["store", "output", "nop"]:
#             vr = curr.op3['vr']
#             if prStack:
#                 pr = prStack.pop()
#             else:
#                 all_available = [p for p in prNu if p != reserved_idx]
#                 candidates = [p for p in all_available if p not in used_this_op]
                
#                 if not candidates:
#                     candidates = all_available
                
#                 spill_pr = max(candidates, key=lambda p: prNu[p])
#                 spill_vr = prToVr[spill_pr]

#                 if spill_vr not in constants and spill_vr not in vrSpilled:
#                     offset = getStackOffset(spill_vr)
#                     reserved_name = f"r{reserved_idx}"
#                     print(f"loadI {offset} => {reserved_name}")
#                     print(f"store r{spill_pr} => {reserved_name}")
#                     vrSpilled.add(spill_vr)

#                 del vrToPr[spill_vr]
#                 del prToVr[spill_pr]
#                 del prNu[spill_pr]
#                 pr = spill_pr

#             vrToPr[vr] = pr
#             prToVr[pr] = vr
#             prNu[pr] = curr.op3['nu']
#             curr.op3['pr'] = pr

#             if curr.op3['nu'] == float('inf'):
#                 prStack.append(pr)
#                 del vrToPr[vr]
#                 del prToVr[pr]
#                 del prNu[pr]

#         printAllocatedOp(curr)
#         curr = curr.next

def remove(ir_list, node):
    # Link the previous node to the next node
    if node.prev:
        node.prev.next = node.next
    else:
        ir_list.head = node.next # Node was the head
    
    # Link the next node back to the previous node
    if node.next:
        node.next.prev = node.prev
    else:
        ir_list.tail = node.prev # Node was the tail

# def lvn_pass(ir_list):
#     expr_table = {}        # (op, vn1, vn2) -> vn
#     vn_to_const = {}       # vn -> constant value
#     reg_to_vn = {}         # sr register -> vn
#     vn_to_reg = {}         # vn -> canonical sr register (the first one seen)
#     next_vn = 0

#     # reg_target is the register we want to assign a VN to
#     # assign_vn is the VN we want to assign to it
#     def assign_vn_to_reg(reg_target, assign_vn): # Trackers current active register for a given VN
#         prev_vn = reg_to_vn.get(reg_target)
#         if prev_vn is not None:
#             if vn_to_reg.get(prev_vn) == reg_target: 
#                 other_regs = [reg for reg, vn in reg_to_vn.items() if vn == prev_vn and reg != reg_target]
#                 if other_regs:
#                     vn_to_reg[prev_vn] = other_regs[0]
#                 else:
#                     del vn_to_reg[prev_vn]
#         reg_to_vn[reg_target] = assign_vn
#         if assign_vn not in vn_to_reg:
#             vn_to_reg[assign_vn] = reg_target

#     current = ir_list.head

#     while current:
#         op = current.opcode

#         # Removes bad NOPs
#         if op == "nop": 
#             temp = current.next
#             ir_list.remove(current)
#             current = temp
#             continue

#         source_attributes = [] # List of (vn, const) for each source operand
#         if op in ["add", "sub", "mult", "lshift", "rshift"]:
#             source_attributes = ['op1', 'op2']
#         elif op == "load":
#             source_attributes = ['op1']
#         elif op in ["store"]:
#             source_attributes = ['op1', 'op3']
        
#         # attr is attribute name like 'op1' or 'op2'
#         for attr in source_attributes:
#             operand = getattr(current, attr)
#             if operand and operand['sr'] is not None:
#                 sr = operand['sr']
#                 if sr not in reg_to_vn: # First time seeing this register, assign new VN
#                     reg_to_vn[sr] = next_vn
#                     vn_to_reg[next_vn] = sr
#                     next_vn += 1
#                 vn = reg_to_vn[sr]
#                 if vn in vn_to_reg:
#                     operand['sr'] = vn_to_reg[vn] # Replace with canonical register
        
#         if op == "loadI":
#             value = current.op1['sr']
#             key = ("const", value)
#             target = current.op3['sr']

#             if key in expr_table:
#                 existing_vn = expr_table[key]
#                 if existing_vn in vn_to_reg: # If the existing VN has a canonical register, we can replace this loadI with a move
#                     assign_vn_to_reg(target, existing_vn)
#                     temp = current.next
#                     ir_list.remove(current)
#                     current = temp
#                     continue
#                 else:
#                     assign_vn_to_reg(target, existing_vn) # No canonical register, but we can still reuse the VN for future optimizations
#             else:
#                 new_vn = next_vn
#                 next_vn += 1
#                 expr_table[key] = new_vn
#                 vn_to_const[new_vn] = value
#                 assign_vn_to_reg(target, new_vn)
                
#         elif op in ["add", "sub", "mult", "lshift", "rshift"]:
#             vn1 = reg_to_vn.get(current.op1['sr'])
#             vn2 = reg_to_vn.get(current.op2['sr'])
#             target = current.op3['sr']
#             key = (op, min(vn1, vn2), max(vn1, vn2)) if op in ["add", "mult"] else (op, vn1, vn2) # Commutative ops can be reordered, non-commutative cannot

#             # Constant folding
#             if vn1 in vn_to_const and vn2 in vn_to_const:
#                 con1 = vn_to_const[vn1] # con1 and con2 are the constant values for the source operands if they exist
#                 con2 = vn_to_const[vn2]
#                 result = None
#                 if op == "add":
#                     result = con1 + con2
#                 elif op == "sub":
#                     result = con1 - con2
#                 elif op == "mult":
#                     result = con1 * con2
#                 elif op == "lshift":
#                     result = con1 << con2
#                 elif op == "rshift":
#                     result = con1 >> con2
#                 const_key = ("const", result)
                
#                 if const_key in expr_table:
#                     existing_vn = expr_table[const_key]
#                     if existing_vn in vn_to_reg:
#                         assign_vn_to_reg(target, existing_vn)
#                         temp = current.next
#                         ir_list.remove(current) # Remove the current instruction since it's now redundant
#                         current = temp
#                         continue
#                     else: # Convert to folded loadI
#                         current.opcode = "loadI"
#                         current.op1['sr'] = result
#                         current.op2['sr'] = None
#                         assign_vn_to_reg(target, existing_vn)
#                 else: # Create new VN for the constant result and convert to folded loadI
#                     new_vn = next_vn
#                     next_vn += 1
#                     expr_table[const_key] = new_vn
#                     vn_to_const[new_vn] = result
#                     current.opcode = "loadI"
#                     current.op1['sr'] = result
#                     current.op2['sr'] = None
#                     assign_vn_to_reg(target, new_vn)
                    
#             elif key in expr_table: # Redundancy elimination
#                 existing_vn = expr_table[key]
#                 if existing_vn in vn_to_reg:
#                     assign_vn_to_reg(target, existing_vn)
#                     temp = current.next
#                     ir_list.remove(current) # Remove the current instruction since it's now redundant
#                     current = temp
#                     continue
#                 else:
#                     assign_vn_to_reg(target, existing_vn)
#             else:
#                 new_vn = next_vn
#                 next_vn += 1
#                 expr_table[key] = new_vn
#                 assign_vn_to_reg(target, new_vn)
                
#         elif op == "load":
#             vn1 = reg_to_vn.get(current.op1['sr'])
#             target = current.op3['sr']
#             key = (op, vn1)

#             if key in expr_table:
#                 existing_vn = expr_table[key]
#                 if existing_vn in vn_to_reg:
#                     assign_vn_to_reg(target, existing_vn)
#                     temp = current.next
#                     ir_list.remove(current) # Remove the current instruction since it's now redundant
#                     current = temp
#                     continue
#                 else:
#                     assign_vn_to_reg(target, existing_vn)
#             else:
#                 new_vn = next_vn
#                 next_vn += 1
#                 expr_table[key] = new_vn
#                 assign_vn_to_reg(target, new_vn)
                
#         elif op == "store": # Invalidate any expressions that depend on the memory location being stored to
#             remove_keys = [k for k in expr_table if k[0] == "load"]
#             for k in remove_keys:
#                 del expr_table[k]
                
#         current = current.next

# Lab 3 dependence graph
def dependence_graph(ir_list):
    last_def = {} # vr -> node that last defined it
    current = ir_list.head

    # Memory dependency trackers
    last_store = None
    pend_loads = []

    while current:
        sources = []

        # Memory dependencies
        if current.opcode == "load":
            if last_store is not None:
                current.parents.append(last_store)
                # Load must wait for store to finish writing (5 cycles)
                last_store.children.append((current, 5))
                current.degree += 1
            pend_loads.append(current)
            
        elif current.opcode in ["store", "output"]:
            if last_store is not None:
                current.parents.append(last_store)
                # WAW memory dependence
                weight = 5 if current.opcode == "output" else 1
                last_store.children.append((current, weight))
                current.degree += 1
            
            # Check against pending loads for RAW memory dependence
            for load_node in pend_loads:
                current.parents.append(load_node)
                # WAR memory dependence
                load_node.children.append((current, 1))
                current.degree += 1
                
            last_store = current
            pend_loads = [] # Reset loads

        # Check dependencies
        if current.opcode == "store":
            sources = [current.op1, current.op3] # op1 = value, op3 = address
        elif current.opcode == "output":
            sources = [current.op1]
        else:
            sources = [current.op1, current.op2]

        for op in sources:
            if op['vr'] is not None:
                reg = op['vr']
                if reg in last_def:
                    parentNode = last_def[reg]
                    current.parents.append(parentNode)
                    # Child must wait for the parent's full latency
                    parentNode.children.append((current, parentNode.latency))
                    current.degree += 1
                    
        # Update table
        if current.opcode not in ["store", "output", "nop"]:
            target_reg = current.op3['vr']
            if target_reg is not None:
                last_def[target_reg] = current
                
        current = current.next
        
    return ir_list

def priorities(ir_list):
    def get_priority(node):
        if node.priority > 0:
            return node.priority
        if not node.children:
            node.priority = node.latency
            return node.priority
            
        # Unpack the tuple to get the child and the specific edge weight
        max_priority_child = max((weight + get_priority(child) for child, weight in node.children), default=0)
        
        # Priority is at least its own latency, or the longest path through its children
        node.priority = max(node.latency, max_priority_child)
        return node.priority
    
    current = ir_list.head
    while current:
        if current.priority == 0:
            get_priority(current)
        current = current.next

# Helper to convert OpRecord into string for output
def format_op_string(node):
    if node is None:
        return "nop"
        
    op = node.opcode
    def fmt(operand):
        # We use the 'vr' (virtual register) from the renaming pass
        return f"r{operand['vr']}" if operand['vr'] is not None else "???"

    if op == "loadI":
        return f"loadI {node.op1['sr']} => {fmt(node.op3)}"
    elif op == "output":
        return f"output {node.op1['sr']}"
    elif op == "store":
        return f"store {fmt(node.op1)} => {fmt(node.op3)}"
    elif op == "nop":
        return "nop"
    elif node.op2['sr'] is not None:
        return f"{op} {fmt(node.op1)}, {fmt(node.op2)} => {fmt(node.op3)}"
    else:
        return f"{op} {fmt(node.op1)} => {fmt(node.op3)}"

def schedule_pass(ir_list):
    finished = []
    activeOps = []
    pend_edges = [] #(child, cycle to release)
    current = ir_list.head
    # Initialize root nodes
    while current:
        if current.degree == 0:
            finished.append(current)
        current = current.next
    cycle = 1

    # Runs the rest till completion
    while finished or activeOps or pend_edges:
        pending = [] # still pending edges that haven't released yet
        for child, release_cycle in pend_edges:
            if cycle >= release_cycle:
                    child.degree -= 1
                    if child.degree == 0:
                        finished.append(child)
            else:
                pending.append((child, release_cycle))
        pend_edges = pending

        still_active = []
        for node, finish_cycle in activeOps:
            if cycle < finish_cycle:
                still_active.append((node, finish_cycle))
        activeOps = still_active

        finished.sort(key=lambda x: (x.priority, -x.line), reverse=True)
        op0 = None
        op1 = None
        for i in range(len(finished)):
            if finished[i].functional_unit in [0, -1]: 
                op0 = finished.pop(i)
                break

        # f1
        for i in range(len(finished)):
            if finished[i].functional_unit in [1, -1]: 
                op1 = finished.pop(i)
                break

        # Issue ops and register their children for future release
        if op0:
            activeOps.append((op0, cycle + op0.latency))
            for child, weight in op0.children:
                pend_edges.append((child, cycle + weight))
                
        if op1:
            activeOps.append((op1, cycle + op1.latency))
            for child, weight in op1.children:
                pend_edges.append((child, cycle + weight))

        # Print cycle
        if op0 or op1 or activeOps:
            str0 = format_op_string(op0)
            str1 = format_op_string(op1)
            print(f"[{str0} ; {str1}]")

        cycle += 1
                
            


# --- Output the allocated code ---
def print_help():
    print("CSCE 434, Lab 3 Instruction Scheduler")
    print("  -h : prints this message (requires no filename)")
    print("  -p : scan and parse only, then print the original unmodified code")
    
def printAllocatedOp(node):
    op = node.opcode
    def fmt(operand):
        return f"r{operand['pr']}" if operand['pr'] is not None else "???"

    if op == "loadI":
        print(f"loadI {node.op1['sr']} => {fmt(node.op3)}")
    elif op == "output":
        print(f"output {node.op1['sr']}")
    elif op == "store":
        print(f"store {fmt(node.op1)} => {fmt(node.op3)}")
    elif op == "nop":
        print("nop")
    elif node.op2['sr'] is not None:
        print(f"{op} {fmt(node.op1)}, {fmt(node.op2)} => {fmt(node.op3)}")
    else:
        print(f"{op} {fmt(node.op1)} => {fmt(node.op3)}")

def print_ir(ir_list, use_vr=False):
    current = ir_list.head
    while current:
        op = current.opcode
        reg = 'vr' if use_vr else 'sr'
        if op == "loadI":
            print(f"loadI {current.op1['sr']} => r{current.op3[reg]}")
        elif op == "output":
            print(f"output {current.op1['sr']}")
        elif op == "store":
            print(f"store r{current.op1[reg]} => r{current.op3[reg]}")
        elif op == "nop":
            print("nop")
        elif current.op2['sr'] is not None:
            print(f"{op} r{current.op1[reg]}, r{current.op2[reg]} => r{current.op3[reg]}")
        else:
            print(f"{op} r{current.op1[reg]} => r{current.op3[reg]}")
        current = current.next

def main():
    args = sys.argv[1:]
    
    if not args or "-h" in args:
        print_help()
        return

    mode_p = "-p" in args
    filename = args[-1] # The pathname to the file is always the last argument

    # Validate file path
    if not os.path.exists(filename):
        print(f"Error: File {filename} not found.", file=sys.stderr) 
        sys.exit(1)

    p = Parser(filename)
    if not p.parse():
        sys.exit(1)
    p.ir.remove = lambda node: remove(p.ir, node)
    if mode_p:
        # Print unchanged code 
        print_ir(p.ir)
    else:
        # lvn_pass(p.ir) 
        rename_pass(p.ir) 
        dependence_graph(p.ir)
        priorities(p.ir)
        schedule_pass(p.ir)

if __name__ == "__main__":
    main()