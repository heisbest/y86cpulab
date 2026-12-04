#include "cpu_common.h"

/* 每个阶段通过 CPU 结构体中的暂存值传递数据。请补全以下六个阶段。 */
void fetch(CPU *cpu)
{
    int need_regids = 0;
    int need_valC = 0;
    unsigned length = 1;

    /* 没有这些字段的指令不能沿用上一条指令的旧值。 */
    cpu->rA = RNONE;
    cpu->rB = RNONE;
    cpu->valC = 0;

    uint64_t byte0 = read_mem(cpu, cpu->pc, 1);
    if (cpu->stat != AOK) return;
    cpu->icode = (int)(byte0 >> 4);
    cpu->ifun = (int)(byte0 & 0xF);

    /* 先校验指令类别和功能码。 */
    if (cpu->icode < I_HALT || cpu->icode > I_POPQ) {
        cpu->stat = INS;
        return;
    }

    switch (cpu->icode) {
    case I_RRMOVQ:
    case I_JMP:
        if (cpu->ifun > 6) {
            cpu->stat = INS;
            return;
        }
        break;
    case I_ALU:
        if (cpu->ifun > 3) {
            cpu->stat = INS;
            return;
        }
        break;
    default:
        if (cpu->ifun != 0) {
            cpu->stat = INS;
            return;
        }
        break;
    }

    if (cpu->icode == I_HALT) {
        cpu->stat = HLT;
        return;
    }

    switch (cpu->icode) {
    case I_RRMOVQ:
    case I_IRMOVQ:
    case I_RMMOVQ:
    case I_MRMOVQ:
    case I_ALU:
    case I_PUSHQ:
    case I_POPQ:
        need_regids = 1;
        break;
    default:
        break;
    }

    switch (cpu->icode) {
    case I_IRMOVQ:
    case I_RMMOVQ:
    case I_MRMOVQ:
    case I_JMP:
    case I_CALL:
        need_valC = 1;
        break;
    default:
        break;
    }

    if (need_regids) {
        uint64_t regbyte = read_mem(cpu, cpu->pc + length, 1);
        if (cpu->stat != AOK) return;
        cpu->rA = (int)(regbyte >> 4);
        cpu->rB = (int)(regbyte & 0xF);
        length++;

        if (cpu->icode == I_IRMOVQ) {
            if (cpu->rA != RNONE || cpu->rB == RNONE) {
                cpu->stat = INS;
                return;
            }
        } else if (cpu->icode == I_PUSHQ || cpu->icode == I_POPQ) {
            if (cpu->rA == RNONE || cpu->rB != RNONE) {
                cpu->stat = INS;
                return;
            }
        } else if (cpu->rA == RNONE || cpu->rB == RNONE) {
            cpu->stat = INS;
            return;
        }
    }

    if (need_valC) {
        cpu->valC = read_mem(cpu, cpu->pc + length, 8);
        if (cpu->stat != AOK) return;
        length += 8;
    }

    cpu->valP = cpu->pc + length;
}

void decode(CPU *cpu)
{
    int srcA = RNONE;
    int srcB = RNONE;

    /* 选择产生 valA 的源寄存器。 */
    switch (cpu->icode) {
    case I_RRMOVQ:
    case I_RMMOVQ:
    case I_ALU:
    case I_PUSHQ:
        srcA = cpu->rA;
        break;
    case I_POPQ:
    case I_RET:
        /* popq 和 ret 从旧栈顶读取数据。 */
        srcA = RSP;
        break;
    default:
        break;
    }

    /* 选择产生 valB 的源寄存器。 */
    switch (cpu->icode) {
    case I_RMMOVQ:
    case I_MRMOVQ:
    case I_ALU:
        srcB = cpu->rB;
        break;
    case I_PUSHQ:
    case I_POPQ:
    case I_CALL:
    case I_RET:
        /* 所有栈操作都需要旧的栈指针来计算新栈顶。 */
        srcB = RSP;
        break;
    default:
        break;
    }

    cpu->valA = (srcA == RNONE) ? 0 : cpu->reg[srcA];
    cpu->valB = (srcB == RNONE) ? 0 : cpu->reg[srcB];
}

void execute(CPU *cpu)
{
    uint64_t aluA = 0;
    uint64_t aluB = 0;
    uint64_t result = 0;

    cpu->cnd = 0;

    /* 选择 ALU 的两个输入。 */
    switch (cpu->icode) {
    case I_RRMOVQ:
        aluA = cpu->valA;
        break;
    case I_IRMOVQ:
        aluA = cpu->valC;
        break;
    case I_RMMOVQ:
    case I_MRMOVQ:
        aluA = cpu->valC;
        aluB = cpu->valB;
        break;
    case I_ALU:
        aluA = cpu->valA;
        aluB = cpu->valB;
        break;
    case I_CALL:
    case I_PUSHQ:
        aluA = (uint64_t)-8;
        aluB = cpu->valB;
        break;
    case I_RET:
    case I_POPQ:
        aluA = 8;
        aluB = cpu->valB;
        break;
    default:
        break;
    }

    /* OPq 按 ifun 选择运算；其他需要 ALU 的指令都使用加法。 */
    if (cpu->icode == I_ALU) {
        switch (cpu->ifun) {
        case 0:
            result = aluB + aluA;
            cpu->of = (int)((~(aluA ^ aluB) & (result ^ aluB)) >> 63);
            break;
        case 1:
            result = aluB - aluA;
            cpu->of = (int)(((aluA ^ aluB) & (result ^ aluB)) >> 63);
            break;
        case 2:
            result = aluB & aluA;
            cpu->of = 0;
            break;
        case 3:
            result = aluB ^ aluA;
            cpu->of = 0;
            break;
        default:
            break;
        }
        cpu->zf = (result == 0);
        cpu->sf = (int)(result >> 63);
    } else {
        result = aluB + aluA;
    }
    cpu->valE = result;

    if (cpu->icode == I_RRMOVQ || cpu->icode == I_JMP)
        cpu->cnd = check_cond(cpu, cpu->ifun);
}

void memory_stage(CPU *cpu)
{
    cpu->valM = 0;

    switch (cpu->icode) {
    case I_RMMOVQ:
    case I_PUSHQ:
        write_mem(cpu, cpu->valE, 8, cpu->valA);
        break;
    case I_CALL:
        write_mem(cpu, cpu->valE, 8, cpu->valP);
        break;
    case I_MRMOVQ:
        cpu->valM = read_mem(cpu, cpu->valE, 8);
        break;
    case I_POPQ:
    case I_RET:
        cpu->valM = read_mem(cpu, cpu->valA, 8);
        break;
    default:
        break;
    }
}

void write_back(CPU *cpu)
{
    /*注意，这里面严格区分两件事，valE是在execute阶段算出来的值，valM是从内存中读取的值*/
    /*相对应的，dstE是valE想写入的位置，dstM是valM想写入的位置，popq会同时将两个值写入两个内存*/
    int dstE = RNONE;
    int dstM = RNONE;

    switch (cpu->icode) {
    case I_RRMOVQ:
        if (cpu->cnd) dstE = cpu->rB;
        break;
    case I_IRMOVQ:
    case I_ALU:
        dstE = cpu->rB;
        break;
    case I_CALL:
    case I_RET:
    case I_PUSHQ:
    case I_POPQ:
        dstE = RSP;
        break;
    default:
        break;
    }

    switch (cpu->icode) {
    case I_MRMOVQ:
    case I_POPQ:
        dstM = cpu->rA;
        break;
    default:
        break;
    }

    /* 先写 valE，再写 valM，保证 popq %rsp 时 valM 覆盖 valE。 */
    if (dstE != RNONE) cpu->reg[dstE] = cpu->valE;
    if (dstM != RNONE) cpu->reg[dstM] = cpu->valM;
}

void update_pc(CPU *cpu)
{
    if (cpu->icode == I_CALL ||
        (cpu->icode == I_JMP && cpu->cnd))
        cpu->pc = cpu->valC;
    else if (cpu->icode == I_RET)
        cpu->pc = cpu->valM;
    else
        cpu->pc = cpu->valP;
}
