#Christos Krokidas, AM:4399, cse84399
#Oktai Mpoz, AM:4437, cse84437

# To run, type : python3 cutePy_4399_4437.py example.cpy

import sys

class Token:
    def __init__(self, r_string, family, line_number):
        self.r_string = r_string
        self.family = family
        self.line_number = line_number
    def __str__(self):
        return (str(self.r_string) + "\t\t\tfamily:" + str(self.family) + ",  \t\tline: " + str(self.line_number))


# Classes for Symbol Table Implementation
class Scope:
    global depth
    entityList = []
    nestingLevel = 0
    offset = 0
    def __init__(self):
        self.nestingLevel = depth + 1
        self.entityList = []
        self.offset =12

class Entity:
    name = ""
    type = ""
    startingQuad = 0
    args = []
    offset = 0
    def __init__(self, name, type, startingQuad):
        self.name = name
        self.type = type
        self.startingQuad = startingQuad
        self.args = []

class Argument:
    nextArg = None


def get_token():
    global index
    global all_tokens
    index += 1
    if (index >= len(all_tokens)):
        print("DEBUG: End Token ")                                  # For Debugging Purposes
        return (Token("",0,0))
    x = [all_tokens[index].r_string , all_tokens[index].family , all_tokens[index].line_number]
    print("DEBUG: Examining Token : {: >20} {: >20} {: >20}".format(*x))        # For Debugging Purposes
    return (all_tokens[index])

def check_next_token():
    global index
    global nextToken
    index += 1
    if (index >= len(all_tokens)):
        print("DEBUG: ---Next-- Token : End Token ")                                  # For Debugging Purposes
        return (Token("",0,0))
    nextToken = all_tokens[index]
    x = [all_tokens[index].r_string , all_tokens[index].family , all_tokens[index].line_number]
    print("DEBUG: ---Next-- Token : {: >20} {: >20} {: >20}".format(*x))            # For Debugging Purposes
    index -= 1
    return nextToken


# Final Code

def gnlvcode(variable):
    global depth
    global table
    global final
    tempScope, tempEntity = searchEntity(variable)
    x = ""
    x += "      lw t0,-4(sp) \n" 
    lvl = depth-tempScope.nestingLevel-1
    for i in range(lvl):
        x += "    lw t0,-4(sp) \n" 
    x += "      addi t0,t0,-" + str(tempEntity.offset) + " \n"
    final.append(x)


def loadvr(v, reg):
    global depth
    global final
    if (str(v).isdigit()):
        final.append("      li " + reg + "," + v + " \n") # "li reg, integer"
    else:
        tempScope, tempEntity = searchEntity(v)
        lvl = tempScope.nestingLevel
        if (lvl == depth and (tempEntity.type == "temporary" or tempEntity.type == "parameter" or tempEntity.type == "id")):
            final.append("      lw " + reg + ",-" + str(tempEntity.offset)+ "(sp) \n")
        elif (lvl == 0 and tempEntity.type == "id"):
            final.append("      lw " + reg + ",-" + str(tempEntity.offset) + "(gp) \n")
        elif (lvl < depth and (tempEntity.type == "parameter" or tempEntity.type == "id")):
            gnlvcode(v)
            final.append("      lw " + reg + ",(t0) \n")

def storerv(reg, v):
    global depth
    global final
    if ( str(v).isdigit()):
        final.append("      li " + v + "," + reg + " \n")
    else:  
        tempScope, tempEntity = searchEntity(v)
        lvl = tempScope.nestingLevel
        if (lvl == depth and (tempEntity.type == "temporary" or tempEntity.type == "parameter" or tempEntity.type == "id")):
            final.append("      sw " + reg + ",-" + str(tempEntity.offset)+ "(sp) \n")
        elif (lvl == 0 and tempEntity.type == "id"):
            final.append("      sw " + reg + ",-" + str(tempEntity.offset) + "(gp) \n")
        elif (lvl < depth and (tempEntity.type == "parameter" or tempEntity.type == "id")):
            gnlvcode(v)
            final.append("      sw " + reg + ",(t0) \n")

def riscVBlock(blockName, sQuad):
    global quadList
    global final
    global label
    for q in quadList[sQuad-1::]:
        final.append("L" + q[0] + ":        \n")
        riscVAssemblyGen(q, blockName)

def riscVAssemblyGen(quad, blockName):
    global final
    global quadList
    global main_name
    global table
    global paramFlag
    global paramList
    operator = quad[1]
    if (operator == "jump"):
        final.append("      b L"+str(quad[4])+" \n")
    elif (operator == "+"):
        loadvr(quad[2], "t1")
        loadvr(quad[3], "t2")
        final.append("      add t1,t1,t2 \n")
        storerv("t1", quad[4])
    elif (operator == "-"):
        loadvr(quad[2], "t1")
        loadvr(quad[3], "t2")
        final.append("      sub t1,t1,t2 \n")
        storerv("t1", quad[4])
    elif (operator == "*"):
        loadvr(quad[2], "t1")
        loadvr(quad[3], "t2")
        final.append("      mul t1,t1,t2 \n")
        storerv("t1", quad[4])
    elif (operator == "//"):
        loadvr(quad[2], "t1")
        loadvr(quad[3], "t2")
        final.append("      div t1,t1,t2 \n")
        storerv("t1", quad[4])
    elif (operator == "=="):
        loadvr(quad[2], "t1")
        loadvr(quad[3], "t2")
        final.append("      beq t1,t2,L" + quad[4] + " \n")
    elif (operator == "!="):
        loadvr(quad[2], "t1")
        loadvr(quad[3], "t2")
        final.append("      bne t1,t2,L" + quad[4] + " \n")
    elif (operator == ">"):
        loadvr(quad[2], "t1")
        loadvr(quad[3], "t2")
        final.append("      bgt t1,t2,L" + quad[4] + " \n")
    elif (operator == "<"):
        loadvr(quad[2], "t1")
        loadvr(quad[3], "t2")
        final.append("      blt t1,t2,L" + quad[4] + " \n")
    elif (operator == ">="):
        loadvr(quad[2], "t1")
        loadvr(quad[3], "t2")
        final.append("      bge t1,t2,L" + quad[4] + " \n")
    elif (operator == "<="):
        loadvr(quad[2], "t1")
        loadvr(quad[3], "t2")
        final.append("      ble t1,t2,L" + quad[4] + " \n")
    elif (operator == "="):
        loadvr(quad[2], "t1")
        storerv("t1", quad[4])
    elif (operator == "out"):
        loadvr(quad[2], "a0")
        final.append("      li a7,1 \n")
        final.append("      ecall \n")
    elif (operator == "inp"):
        final.append("      li a7,5 \n")
        final.append("      ecall \n")
        storerv("a0", quad[2])
    elif (operator == "retv"):
        loadvr(quad[2], "t1")
        final.append("      lw t0,-8(sp) \n")
        final.append("      sw t1,(t0) \n")
    elif (operator == "halt"):
        final.append("      li a0,0 \n")
        final.append("      li a7,93 \n")
        final.append("      ecall \n")
    elif (operator == "begin_block" or operator == "begin_main_block"):
        if (main_name == blockName):
            final.append("      addi sp,sp," + str(table[0].offset) + " \n")
            final.append("      mv gp,sp \n")
        else:
            final.append("      sw ra,-0(sp) \n")
    elif (operator == "end_block"):
        if (main_name != blockName):
            final.append("      lw ra,-0(sp) \n")
            final.append("      jr ra \n")
    elif (operator == "par"):
        if (paramFlag == False):
            zz = int(quad[0])
            paramCounter = 0
            while (quadList[zz-1][1] != "call"):
                paramCounter+=1
                paramList.append(paramCounter)
                zz+=1
            calleeName = quadList[zz-1][2]
            calleeScope, calleeEntity = searchEntity(calleeName)
            final.append("      addi fp,sp," + str(calleeEntity.offset) + " \n")
            paramFlag = True
        if (blockName != name):
            callerScope, callerEntity = searchEntity(blockName)
            callerOffset = callerEntity.offset
            callerScope = callerScope.nestingLevel
        else:
            callerScope = 0
            callerOffset = table[0].offset
        if (quad[3] == "ret"):
            entityScope, entity = searchEntity(quad[2])
            final.append("      addi t0,sp,-" + str(entity.offset) + " \n" )
            final.append("      sw t0,-8(fp) \n")
        else:
            loadvr(quad[2], "t0")
            index = paramList.pop(0)
            d = 12+4*(index-1)
            final.append("      sw t0,-" + str(d) + "(fp) \n")
    elif (operator == "call"):
        calleeName = quad[2]
        calleeScope, calleeEntity = searchEntity(calleeName)
        calleeLevel = calleeEntity.scope
        if (blockName == name):
            callerLevel = 0
            callerFrame = table[0].offset
        else:
            callerScope, callerEntity = searchEntity(blockName)
            callerLevel = callerScope.nestingLevel
            callerFrame = callerEntity.offset
        if (paramFlag == False):
            final.append("      addi fp,sp, " + str(calleeEntity.offset) + " \n")
        if (calleeLevel == callerLevel):
            final.append("      lw t0,-4(sp) \n")
            final.append("      sw t0,-4(fp) \n")
        else:
            final.append("      sw sp,-4(fp) \n")
        final.append("      addi sp,sp," + str(calleeEntity.offset) + " \n")
        final.append("      jal L" + str(calleeEntity.startingQuad) + " \n") 
        final.append("      addi sp,sp,-" + str(calleeEntity.offset) + " \n")
        paramFlag = False
    
def writeRiscVAsm(file):
    global final
    asm = file[:len(file)-3] + "asm"
    output = open(asm, "w")
    for i in final:
        output.write(i)
    output.close()


# Symbol Table

def addEntity(name, type, quad):
    global table
    global depth
    anEntity = Entity(name, type, quad)
    alreadyExists = False
    for x in table[depth].entityList:
        if (x.name == anEntity.name and x.type == anEntity.type):
            print("Name " + x.name + " is already defined")
            alreadyExists = True
    if(alreadyExists == False):
        if (type == "id"):
            anEntity.offset = table[depth].offset
            table[depth].offset += 4
            table[depth].entityList.append(anEntity)
        elif (type == "temporary"):
            anEntity.offset = table[depth].offset
            table[depth].offset += 4
            table[depth].entityList.append(anEntity)
        elif (type == "parameter"):
            anEntity.offset = table[depth].offset
            table[depth].offset += 4
            table[depth].entityList.append(anEntity)
        elif (type == "function"):
            anEntity.offset = 12
            anEntity.scope = depth + 1
            table[depth].entityList.append(anEntity)
            addScope()
        elif (type == "main function"):
            anEntity.offset = 12
            anEntity.scope = depth + 1
            table[depth].entityList.append(anEntity)
            addScope()

def addScope():
    global table
    global depth
    aScope = Scope()
    depth += 1
    table.append(aScope)

def deleteScope():
    global table
    global depth
    table.pop()
    depth -= 1

def searchEntity(name):
    global table
    global token
    for scope in table[::-1]:
        for entity in scope.entityList:
            if (entity.name == name):
                return (scope, entity)
    print("Variable " + name + " isn't declared")
    sys.exit()

def existEntity(entityName, entityType):
    global table
    global depth
    depthCounter = depth
    level = table[depthCounter]
    while (len(table) != 0):
        for anEntity in level.entityList:
            if (anEntity.name == entityName and anEntity.type == entityType):
                return
        depthCounter -= 1
        if (depthCounter < 0):
            break
        level = table[depthCounter]
    print("The " + entityName + " " + entityType + " wasn't found")
    sys.exit(0)

def symbolTableGen():
    global table
    global symTable
    out = ""
    for x in table:
        if (len(table) > 1):
            out += "Nesting Level: " + str(x.nestingLevel) + "  "
        else:
            out += "Nesting Level: " + str(x.nestingLevel) + "  " + main_name + ":" + str(x.offset) + " "
        for y in x.entityList:
            if (y.type == "function" or y.type == "main function"):
                out += str(y.name) + "/" + str(y.offset) + " "   
            else:
                out += str(y.name) + "/" + str(y.offset) + " " 
        out += "\n"
    out += "========================================\n"
    symTable.append(out)

def writeSymTable(Filename):
    global symTable
    a = Filename[:len(Filename)-3] + "symb"
    output= open(a,"w")
    for i in symTable:
        output.write(i) 
    output.close()


# Intercode Generation
def genQuad(operator, operand1, operand2, operand3):
    global label
    global quadList
    label += 1
    quad = [str(label), str(operator), str(operand1), str(operand2), str(operand3)]
    quadList.append(quad)

def nextQuad():
    global label
    return (label+1)    

def newTemp():
    global tempCounter
    global variables
    temp = "%"+str(tempCounter)
    tempCounter+=1
    variables.append(temp)
    addEntity(temp, "temporary", None) 
    return (temp)

def emptyList():
    return ([])

def makeList(x):
    aList = []
    xStr = str(x)
    aList.append(xStr)
    return (aList)

def mergeList(list1, list2):
    mergedList = list1 + list2
    return (mergedList)

def backpatch(listX, labelY):
    global quadList
    y = str(labelY)
    for i in range(len(listX)):
        label = listX[i]
        for j in range(len(quadList)):
            z = quadList[j]
            if (z[0] == label):
                z[4] = y
                break

def intercodeGen(file):
    global quadList
    quads = ""
    intFile = file[:len(file)-3] + "int"
    output = open(intFile, "w")
    for i in range(len(quadList)):
        x = quadList[i]
        quads = x[0] + ":"
        for j in range(1,5):
            quads = quads + " " + str(x[j])
        quads += "\n"
        output.write(quads)
    output.close()

def cCodeGen(file):
    global quadList
    cFile = file[:len(file)-3] + "c"
    f = open(cFile, "w")
    x = "#include <stdio.h>" + "\n" + "int main(){ \n " + "int " + ",".join(variables)+ ";\n"
    f.write(x)
    for i in range(len(quadList)):
        y = quadList[i]
        quads = y[0] + " : "
        if (y[1] == "="):
            quads += y[4] + "=" + y[2] + ";"
        elif (y[1] == "+" or y[1] == "-" or y[1] == "*" or y[1] == "//"):
            quads += y[4] + "=" + y[2] + y[1] + y[3] + ";"
        elif (y[1] == "<" or y[1] == ">" or y[1] == "<=" or y[1] == ">="):
            quads += "if(" + y[2] + y[1] + y[3] + ") goto " + y[4] + ";"
        elif (y[1] == "!="):
            quads += "if(" + y[2] + "!=" + y[3] + ") goto " + y[4] + ";"
        elif (y[1] == "=="):
            quads += "if(" + y[2] + "==" + y[3] + ") goto " + y[4] + ";"
        elif (y[1] == "inp"):
            quads += "scanf(\"%d\",&" + y[2] + ");"
        elif (y[1] == "out"):
            quads += "printf(\"%d\",&" + y[2] + ");"
        elif (y[1] == "retv"):
            quads += "return " + y[2] + ";"
        elif (y[1] == "jump"):
            quads += "goto "+ str(y[4]) + ";"
        else:
            quads += ";"
        quads += "\n"
        f.write(quads)
    f.write("}")
    f.close()

# Syntax Analyzer
def syntax_analyzer():
    global token
    startRule()
    print("Compilation successfully completed")

def startRule():
    global token
    addScope() 
    def_main_part()
    call_main_part()

def def_main_part():
    global token
    global index
    def_main_function()
    while (token.r_string == "def"):
        index-=1
        def_main_function()

def def_main_function():
    global token
    global main_name
    token = get_token()
    if (token.r_string == "def"):
        token = get_token()
        if (token.family == "mainfunc"):
            main_name = token.r_string
            addEntity(main_name, "main function", None) 
            token = get_token()
            if (token.r_string == "("):
                token = get_token()
                if (token.r_string == ")"):
                    token = get_token()
                    if (token.r_string == ":"):
                        token = get_token()
                        if (token.r_string == "#{"):
                            token = get_token()
                            declarations()
                            while (token.r_string == "def"):
                                def_function()
                            genQuad("begin_main_block", main_name, "_", "_") 
                            startingQuadLabel = label   
                            statements()
                            genQuad("halt", "_", "_", "_")
                            genQuad("end_main_block", main_name, "_", "_")
                            symbolTableGen()
                            riscVBlock(main_name, startingQuadLabel)
                            deleteScope()
                            if (token.r_string == "#}"):
                                token = get_token()
                            else:
                                print("1.Error, expected '#}'")
                                sys.exit(1)
                        else:
                            print("2.Error, expected '#{'")
                            sys.exit(2)
                    else:
                        print("3.Error, expected ':'")
                        sys.exit(3)
                else:
                    print("4,Error, expected ')'")
                    sys.exit(4)
            else:
                print("5.Error, expected '('")
                sys.exit(5)
        else:
            print("6.Error, expected id")
            sys.exit(6)
    else:
        print("7.Error, expected 'def'")
        sys.exit(7)
         
def def_function():
    global token
    global name
    global function_names
    if (token.r_string == "def"):
        token = get_token()
        if (token.family == "id"):
            function_names.append(token.r_string)
            name = token.r_string
            fname = token.r_string
            addEntity(fname, "function", None)
            token = get_token()
            if (token.r_string == "("):
                token = get_token()
                id_list()
                if (token.r_string == ")"):
                    token = get_token()
                    if (token.r_string == ":"):
                        token = get_token()
                        if (token.r_string == "#{"):
                            token = get_token()
                            declarations()
                            while (token.r_string == "def"):
                                def_function()
                            name = fname
                            genQuad("begin_block", fname, "_", "_")
                            idx = len(table[depth-1].entityList)-1
                            ent = table[depth-1].entityList[idx]
                            ent.startingQuad = label
                            statements()
                            ent.offset = table[depth].offset
                            genQuad("end_block", fname, "_", "_")
                            symbolTableGen()
                            riscVBlock(ent.name, ent.startingQuad)
                            deleteScope()
                            if (token.r_string == "#}"):
                                token = get_token()
                            else:
                                print("8.Error, expected '#}'")
                                sys.exit(8)
                        else:
                            print("9.Error, expected '#{'")
                            sys.exit(9)
                    else:
                        print("10.Error, expected ':'")
                        sys.exit(10)
                else:
                    print("11.Error, expected ')'")
                    sys.exit(11)
            else:
                print("12.Error, expected '('")
                sys.exit(12)
        else:
            print("13.Error, expected id")
            sys.exit(13)
    else:
        print("14.Error, expected 'def'")
        sys.exit(14)

def declarations():
    global token
    while (token.r_string == "#declare"):
        declaration_line()

def declaration_line():
    global token
    if (token.r_string == "#declare"):
        token = get_token()
        id_list()
    else:
        print("15.Error, expected '#declare'")
        sys.exit(15)

def statement():
    global token
    global nextToken
    nextToken = check_next_token()
    if (token.r_string == "if" or token.r_string == "while"):
        structured_statement()
    elif (nextToken.r_string == "=" or token.r_string == "print" or token.r_string == "return"):
        simple_statement()
    else:
        print("16.Error, expected a statement")
        sys.exit(16)
    nextToken = check_next_token()

def statements():
    global token
    global nextToken
    statement()
    while (nextToken.r_string == "=" or token.r_string == "print" or token.r_string == "return" or token.r_string == "if" or token.r_string == "while"):
        statement()

def simple_statement():
    global token
    global nextToken
    if (nextToken.r_string == "="):
        assignment_stat()
    elif (token.r_string == "print"):
        print_stat()
    elif (token.r_string == "return"):
        return_stat()
    else:
        print("17.Error, expected '=' or 'print' or 'return'")
        sys.exit(17)

def structured_statement():
    global token
    if (token.r_string == "if"):
        if_stat()
    elif (token.r_string == "while"):
        while_stat()
    else:
        print("18.Error, expected 'if' or 'while'")
        sys.exit(18)

def assignment_stat():  
    global token
    if (token.family == "id"):
        eplace = ""
        idplace = token.r_string
        x = token.r_string
        token = get_token()
        if (token.r_string == "="):
            token = get_token()
            if (token.r_string == "int"):
                token = get_token()
                if (token.r_string == "("):
                    token = get_token()
                    if (token.r_string == "input"):
                        token = get_token()
                        if (token.r_string == "("):
                            token = get_token()
                            if (token.r_string == ")"):
                                token = get_token()
                                if (token.r_string == ")"):
                                    token = get_token()
                                    if (token.r_string == ";"):
                                        genQuad("inp",idplace,"_","_")
                                        addEntity(x, "id", None)
                                        token = get_token()
                                    else:
                                        print("19.Error, expected ';'")
                                        sys.exit(19)
                                else:
                                    print("20.Error, expected ')'")
                                    sys.exit(20)
                            else:
                                print("21.Error, expected ')'")
                                sys.exit(21)
                        else:
                            print("22.Error, expected '('")
                            sys.exit(22)
                    else:
                        print("23.Error, expected 'input'")
                        sys.exit(23)
                else:
                    print("24.Error, expected '('")
                    sys.exit(24)
            else:
                eplace = expression()
                genQuad("=", eplace, "_", x)
                addEntity(x, "id", None)
                if (token.r_string == ";"):
                    token = get_token()
                else:
                    print("25.Error, expected ';'")
                    sys.exit(25)
        else:
            print("26.Error, expected '='")
            sys.exit(26)
    else:
        print("27.Error, expected id")
        sys.exit(27)

def print_stat():
    global token
    eplace = ""
    if (token.r_string == "print"):
        token = get_token()
        if (token.r_string == "("):
            token = get_token()
            eplace = expression()
            if (token.r_string == ")"):
                genQuad("out", eplace, "_", "_")
                token = get_token()
                if (token.r_string == ";"):
                    token = get_token()
                else:
                    print("28.Error, expected ';'")
                    sys.exit(28)
            else:
                print("29.Error, expected ')'")
                sys.exit(29)
        else:
            print("30.Error, expected '('")
            sys.exit(30)
    else:
        print("31.Error, expected 'print'")
        sys.exit(31)

def return_stat():
    global token
    global ret
    eplace = ""
    if (token.r_string == "return"):
        token = get_token()
        if (token.r_string == "("):
            token = get_token()
            eplace = expression()
            if (token.r_string == ")"):
                token = get_token()
                genQuad("retv", eplace, "_", "_")
                ret = True
                if (token.r_string == ";"):
                    token = get_token()
                else:
                    print("32.Error, expected ';'")
                    sys.exit(32)
            else:
                print("33.Error, expected ')'")
                sys.exit(33)
        else:
            print("34.Error, expected '('")
            sys.exit(34)
    else:
        print("35.Error, expected 'return'")
        sys.exit(35)

def if_stat():
    global token
    conditionTrue = emptyList()
    conditionFalse = emptyList()
    ifList = emptyList()
    if (token.r_string == "if"):
        token = get_token()
        if (token.r_string == "("):
            token = get_token()
            conditionTrue, conditionFalse = condition() 
            if (token.r_string == ")"):
                backpatch(conditionTrue, nextQuad())
                token = get_token()
                if (token.r_string == ":"):
                    token = get_token()
                    if (token.r_string == "#{"):
                        token = get_token()
                        statements()
                        ifList = makeList(nextQuad())
                        genQuad("jump", "_", "_", "_")
                        backpatch(conditionFalse, nextQuad()) 
                        if (token.r_string == "#}"):
                            token = get_token()
                        else:
                            print("36.Error, expected '#}'")
                            sys.exit(36)
                    else:
                        statement()
                        ifList = makeList(nextQuad())
                        genQuad("jump", "_", "_", "_")
                        backpatch(conditionFalse, nextQuad())
                    if (token.r_string == "else"):
                        token = get_token()
                        if (token.r_string == ":"):
                            token = get_token()
                            if (token.r_string == "#{"):
                                token = get_token()
                                statements()
                                if (token.r_string == "#}"):
                                    token = get_token()
                                else:
                                    print("37.Error, expected '#}'")
                                    sys.exit(37)
                            else:
                                statement()
                        else:
                            print("38.Error, expected ':'")
                            sys.exit(38)
                    backpatch(ifList, nextQuad())   
                else:
                    print("39.Error, expected ':'")
                    sys.exit(39)
            else:
                print("40.Error, expected ')'")
                sys.exit(40)
        else:
            print("41.Error, expected '('") 
            sys.exit(41)   

def while_stat():
    global token
    conditionTrue = emptyList()
    conditionFalse = emptyList()
    condQuad = nextQuad()
    if (token.r_string == "while"):
        token = get_token()
        if (token.r_string == "("):
            token = get_token()
            conditionTrue, conditionFalse = condition()
            if (token.r_string == ")"):
                backpatch(conditionTrue, nextQuad())
                token = get_token()
                if (token.r_string == ":"):
                    token = get_token()
                    if (token.r_string == "#{"):
                        token = get_token()
                        statements()
                        genQuad("jump", "_", "_", condQuad)
                        backpatch(conditionFalse, nextQuad())
                        if (token.r_string == "#}"):
                            token = get_token()
                        else:
                            print("42.Error, expected '#}'")
                            sys.exit(42)
                    else:
                        statement()
                        genQuad("jump", "_", "_", condQuad)
                        backpatch(conditionFalse, nextQuad())
                else:
                    print("43.Error, expected ':'")
                    sys.exit(43)
            else:
                print("44.Error, expected ')'")
                sys.exit(44)
        else:
            print("45.Error, expected '('")
            sys.exit(45)

def id_list():
    global token
    if (token.family == "id"):
        addEntity(token.r_string, "parameter", None)
        token = get_token()
        while (token.r_string ==","):
            token = get_token()
            if (token.family == "id"):
                addEntity(token.r_string, "parameter", None)
                token = get_token()
            else:
                print("46.Error, expected id")
                sys.exit(46)

def expression():
    global token
    global index
    t1place = ""
    t2place = ""
    eplace = ""
    optional_sign()
    if (token.family != "id" and token.family != "number"):
        token = get_token()
        if (token.r_string == "("):
            index -= 2
            token = get_token()
    t1place = term()
    while (token.r_string == "+" or token.r_string == "-"):
        operator = token.r_string
        ADD_OP()
        token = get_token()
        t2place = term()
        x = newTemp()
        genQuad(operator, t1place, t2place, x)
        t1place = x
    eplace = t1place
    return (eplace)

def term():
    global token
    global index
    f1place = ""
    f2place = ""
    eplace = ""
    f1place = factor()
    while (token.r_string == "*" or token.r_string == "//"):
        operator = token.r_string
        MUL_OP()
        token = get_token()
        f2place = factor()
        x = newTemp()
        genQuad(operator, f1place, f2place, x)
        f1place = x
        if (token.r_string == ")"):
            token = get_token()
            if (token.r_string == ":"):
                index -= 2
                token = get_token()
    eplace = f1place
    if (token.family == "keyword"):
        if (token.r_string != "and" and token.r_string != "or"):
            index -= 2
            token = get_token()
    return (eplace)
    
def factor():
    global token
    global name
    global function_names
    t1place = ""
    t2place = ""
    if (token.family == "number"):
        t1place = token.r_string
        token = get_token()
        return (t1place)
    elif (token.r_string == "("):
        token = get_token() 
        t1place = expression()
        if (token.r_string == ")"):
            token = get_token()
            return (t1place)
        else:
            print("47.Error, expected ')'")
            sys.exit(47)
    elif (token.family == "id"):
        t1place = token.r_string
        if (token.r_string in function_names):
            name = t1place
        token = get_token()
        t2place = idtail()
        if (t2place != ""):
            return (t2place)
        return (t1place)
    elif (token.r_string == ";"):   
        pass
    else:
        print("48.Error, expected number, or expression, or id")
        sys.exit(48)

def idtail():
    global token
    global flag
    global name
    eplace = ""
    if (token.r_string == "("):
        token = get_token()
        actual_par_list()
        if (token.r_string == ")"):
            if (flag == False):
                x = newTemp()
                genQuad("par",x,"ret","_")
                genQuad("call",name,"_","_")
                existEntity(name, "function") 
            token = get_token()
            if (flag == False):
                eplace = x
        else:
            print("49.Error, expected ')'")
            sys.exit(49)
    return (eplace)

def actual_par_list():  
    global token
    x = expression()
    genQuad("par", x, "_", "_")
    addEntity(str(x), "parameter", None)
    while (token.r_string == ","):
        x = expression()
        genQuad("par", x, "_", "_")
        addEntity(str(x), "parameter", None)

def optional_sign():
    global token
    x = ADD_OP()
    if (x != "NULL"):
        token = get_token()

def condition():
    global token
    conditionTrue = emptyList()
    conditionFalse = emptyList()
    q1CondTrue = emptyList()
    q1CondFalse = emptyList()
    q2CondTrue = emptyList()
    q2CondFalse = emptyList()
    q1CondTrue, q1CondFalse = bool_term()
    conditionTrue = q1CondTrue
    conditionFalse = q1CondFalse
    while (token.r_string == "or"):
        backpatch(conditionFalse, nextQuad())
        q2CondTrue, q2CondFalse = bool_term()
        conditionTrue = mergeList(conditionTrue, q2CondTrue)
        conditionFalse = q2CondFalse
    return (conditionTrue, conditionFalse)

def bool_term():
    global token
    conditionTrue = emptyList()
    conditionFalse = emptyList()
    q1CondTrue = emptyList()
    q1CondFalse = emptyList()
    q2CondTrue = emptyList()
    q2CondFalse = emptyList()
    q1CondTrue, q1CondFalse = bool_factor()
    conditionTrue = q1CondTrue
    conditionFalse = q1CondFalse
    while (token.r_string == "and"):
        backpatch(conditionTrue, nextQuad())
        q2CondTrue, q2CondFalse = bool_factor()
        conditionFalse = mergeList(conditionFalse, q2CondFalse)
        conditionTrue = q2CondTrue
    return (conditionTrue, conditionFalse)

def bool_factor():
    global token
    global label
    relop = ""
    e1place = ""
    e2place = ""
    eCondTrue = emptyList()
    eCondFalse = emptyList()
    if (token.r_string == "not"):
        token = get_token()
        if (token.r_string == "["):
            token = get_token()
            eCondTrue,eCondFalse = condition()
            if (token.r_string == "]"):
                token = get_token()
            else:
                print("50.Error, expected ']'")
                sys.exit(50)
        else:
            print("51.Error, expected '['")
            sys.exit(51)
    elif (token.r_string == "["):
            token = get_token()
            eCondTrue,eCondFalse = condition()
            if (token.r_string == "]"):
                token = get_token()
            else:
                print("52.Error, expected ']'")
                sys.exit(52)
    else:
        e1place = expression()
        relop = REL_OP()
        token = get_token()
        e2place = expression()
        x = nextQuad()
        eCondTrue = makeList(x)
        genQuad(relop,e1place,e2place,"_")
        x = nextQuad()
        eCondFalse = makeList(x)
        genQuad("jump","_","_","_")
    return (eCondTrue, eCondFalse)

def call_main_part():
    global token
    if (token.r_string == "if"):
        token = get_token()
        if (token.r_string == "__name__"):
            token = get_token()
            if (token.r_string == "=="):
                token = get_token()
                if (token.r_string == "\"__main__\""):
                    token = get_token()
                    if (token.r_string == ":"):
                        token = get_token()
                        main_function_call()
                        while (token.family == "mainfunc"):
                            main_function_call()
                    else:
                        print("53.Error, expected ':'")
                        sys.exit(53)
                else:
                    print("54.Error, expected '__main__'")
                    sys.exit(54)
            else:
                print("55.Error, expected '=='")
                sys.exit(55)
        else:
            print("56.Error, expected '__name__'")
            sys.exit(56)
    else:
        print("57.Error, expected 'if'")
        sys.exit(57)

def main_function_call():
    global token
    if (token.family == "mainfunc"):
        token = get_token()
        if (token.r_string == "("):
            token = get_token()
            if (token.r_string == ")"):
                token = get_token()
                if (token.r_string == ";"):
                    token = get_token()
                else:
                    print("58.Error, expected ';'")
                    sys.exit(58)
            else:
                print("59.Error, expected ')'")
                sys.exit(59)
        else:
            print("60.Error, expected '('")
            sys.exit(60) 
    else:
        print("61.Error, expected id") 
        sys.exit(61)

def ADD_OP():
    global token
    if (token.r_string == "+"):
        return "+"
    elif (token.r_string == "-"):
        return "-"
    else:
        return "NULL"

def MUL_OP():
    global token
    if (token.r_string == "*"):
        return "*"
    elif (token.r_string == "//"):
        return "//"

def REL_OP():
    global token
    if (token.r_string == ">"):
        return ">"
    elif (token.r_string == "<"):
        return "<"
    elif (token.r_string == ">="):
        return ">="
    elif (token.r_string == "<="):
        return "<="
    elif (token.r_string == "=="):
        return "=="
    elif (token.r_string == "!="):
        return "!="
    else:
        print("62.Error, Invalid Rel Operator")
        sys.exit(62)
        


# Lexical Analyzer    
def lexical_analyzer():
    while (not eof_flag):
        token = lex()                                                       
        new_token = Token(token[0],token[1],token[2])
        if(new_token.family!=0): 
            x = [new_token.r_string , new_token.family , new_token.line_number]
            print("DEBUG:  Creating Token : {: >20} {: >20} {: >20}".format(*x))
        all_tokens.append(new_token) 
    all_tokens.pop()

def lex():
    global line 
    global eof_flag
    char1 = "" 
    char2 = input_file.read(1)  
    if (char2 == ""):  
        eof_flag = True
        return (0, 0, 0)
    while (char2 == " " or char2 == "\n" or char2 == "\t"):       
        if (char2 == "\n"): 
            line = line + 1
        char2 = input_file.read(1)   
        if (char2 == ""):  
            eof_flag = True
            return (0, 0, 0)
    while (char2 == "#"):
        char1 = char2
        char2 = input_file.read(1)
        if (char2.isalpha()):
            char1 = char1 + char2
            char2 = input_file.read(1) 
            while (char2.isalpha()):     
                char1 = char1 + char2
                char2 = input_file.read(1)
                if (char1 == "#declare"):
                    return (char1, "keyword", line)
            print ("#declare keyword not found at " + str(line) + ", found " + str(char1) + " instead.")
            sys.exit(63)
        if (char2 == "{" or char2 == "}"):
            char1 = char1 + char2
            return (char1, "groupSymbol", line)
        if (char2 == "$"):
            char1, char2, line = comment(char1,char2,line)
        while (char2 == " " or char2 == "\n" or char2 == "\t"): 
            if (char2 == "\n"):
                line = line + 1
            char2 = input_file.read(1) 
        if (char2 == ""): 
            eof_flag = True
    if (char2.isdigit()):  
        char1 = char2
        char2 = input_file.read(1) 
        while (char2.isdigit()): 
            char1 = char1 + char2
            char2 = input_file.read(1)  
        if (char2.isalpha()):  
            print ("Letter \"" + char2 + "\" directly after number \"" + str(char1) + "\" at line " + str(line))
            sys.exit(64)
        input_file.seek(input_file.tell() - 1)  
        if (int(char1) <= -4294967295 or int(char1) >= 4294967295):
            print ("Number is out of range at line " + str(line))
            sys.exit(65)
        return (char1, "number", line) 
    elif (char2.isalpha()): 
        letter_counter = 1
        char1 = char2
        char2 = input_file.read(1) 
        while (char2.isalpha() or char2.isdigit() or char2 == "_"):  
            letter_counter += 1  
            if (letter_counter <= 30): 
                char1 = char1 + char2
            else:                      
                print ("Identifier over characher limit at " + str(line) + ", use <= 30 characters ")
                sys.exit(66)
            char2 = input_file.read(1)  
        input_file.seek(input_file.tell() - 1) 
        if (char1 in keywords):         
            return (char1, "keyword", line) 
        elif ("main_" in char1):
            char2 = input_file.read(1)
            if (char2 == "("):
                input_file.seek(input_file.tell() - 1) 
                return (char1, "mainfunc", line) 
        else:
            return (char1, "id", line)   
    elif (char2 == "+" or char2 == "-"):
        char1 = char2
        return (char1, "addOperator", line)   
    elif (char2 == "*" or char2 == "/"):
        char1 = char2
        char2 = input_file.read(1)
        if (char2 == "/"):
            char1 = char1 + char2   
            return (char1, "mulOperator", line) 
        return (char1, "mulOperator", line)  
    elif (char2 == "[" or char2 == "]" or char2 == "(" or char2 == ")"):
        char1 = char2
        return (char1, "groupSymbol", line)
    elif (char2 == "," or char2 == ";" or char2 == ":"):
        char1 = char2
        return (char1, "delimiter", line) 
    elif (char2 == "="):
        char1 = char2
        char2 = input_file.read(1) 
        if (char2 == "="):
            char1 = char1 + char2
            return (char1, "relOperator", line) 
        return (char1, "assignment", line)
    elif (char2 == "<"):
        char1 = char2
        char2 = input_file.read(1)   
        if (char2 == "="):
            char1 = char1 + char2
            return (char1, "relOperator", line)   
        else:
            input_file.seek(input_file.tell() - 1)    
            return (char1, "relOperator", line)    
    elif (char2 == ">"):
        char1 = char2
        char2 = input_file.read(1) 
        if (char2 == "="):
            char1 = char1 + char2
            return (char1, "relOperator", line)  
        else:
            input_file.seek(input_file.tell() - 1)     
            return (char1, "relOperator", line)   
    elif (char2 == "!"):
        char1 = char2
        char2 = input_file.read(1)   
        if (char2 == "="):
            char1 = char1 + char2
            return (char1, "relOperator", line) 
    elif (char2 == "_" or char2 == "\""):
        char1 = char2
        char2 = input_file.read(1) 
        while (char2.isalpha() or char2.isdigit() or char2 == "_" or char2 == "\""):   
            char1 = char1 + char2
            char2 = input_file.read(1)  
        input_file.seek(input_file.tell() - 1) 
        if (char1 in keywords):
            return (char1, "keyword", line) 
    else:
        print ("Invalid Character \"" + char2 + "\" at line " + str(line))
        sys.exit(67)

def comment(char1,char2,line):            
    char1 = char2
    char2 = input_file.read(1)  
    comment_line_start = line
    if (char2 != "#"):
        char1 = char2
        char2 = input_file.read(1)
        while (char2 != "$"):
            if (char2 == "\n"): 
                line = line + 1
            if (char2 == ""): 
                print ("Comment section not closed, comment starts at line " + str(comment_line_start))
                sys.exit(68)
            char2 = input_file.read(1)   
        if (char2 == "$"):
            char2 = input_file.read(1)  
        return (char1,char2,line)


def main():
    print("=================================   Lexical Analyzer   =================================")
    lexical_analyzer()
    print("=================================   Syntax Analyzer   =================================")
    syntax_analyzer()
    intercodeGen(sys.argv[1])
    cCodeGen(sys.argv[1])
    writeSymTable(sys.argv[1])
    writeRiscVAsm(sys.argv[1])


if (__name__ == "__main__"):

    final = []
    paramFlag = False
    paramList = []
    
    
    depth = -1
    table = []
    symTable = []
    ret = False
    
    
    label = 0
    quadList = []
    tempCounter = 0
    variables = []
    main_name = ""
    name = ""
    flag = False
    function_names = []

    line = 1  
    all_tokens = []
    token = 0
    nextToken = 0
    index = -1
    eof_flag = False
    keywords = {"#declare", "main_","print","return","if","while","\"__main__\"", "__name__"}
    input_file = open(sys.argv[1],"r")

    main()