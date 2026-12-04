"""Present the real CPU trace for test/asum.yo; use --step to reveal rows."""
import argparse
import json
from pathlib import Path
import re
import shlex
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bin', default='./cpu', help='simulator command')
    parser.add_argument('--step', action='store_true', help='press Enter before each instruction')
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    program = root / 'test' / 'asum.yo'
    instructions = {}
    for line in program.read_text(encoding='utf-8').splitlines():
        match = re.match(r'\s*0x([0-9a-fA-F]+):\s*([0-9a-fA-F]+)\s*\|\s*(.*)', line)
        if match:
            assembly = match[3].split('#', 1)[0].strip()
            assembly = assembly.split(':', 1)[-1].strip()
            instructions[int(match[1], 16)] = assembly
    command = shlex.split(args.bin)
    if not command:
        parser.error('--bin must not be empty')
    with program.open('rb') as source:
        result = subprocess.run(command, stdin=source, capture_output=True, cwd=root, timeout=10)
    if result.returncode:
        raise SystemExit(result.stderr.decode('utf-8', errors='replace'))
    states = json.loads(result.stdout)
    (root / 'temp_answer').mkdir(exist_ok=True)
    (root / 'temp_answer' / 'asum_demo.json').write_text(
        json.dumps(states, indent=2) + '\n', encoding='utf-8')
    expected = json.loads((root / 'answer' / 'asum.json').read_text(encoding='utf-8'))
    print('asum.yo: sum four 8-byte array elements')
    print('Register values and Next PC below are AFTER the displayed instruction.')
    print('In --step mode the simulation is completed first; Enter reveals one saved state.')
    print()
    print(f'{"Step":>4} {"PC":>5}  {"Instruction":<25} {"Next":>5} {"RDI":>5} {"RSI":>3} {"RAX(hex)":>14} {"RSP":>5} {"ZF":>2}  Flow')
    pc = 0
    for number, state in enumerate(states, 1):
        assembly = instructions.get(pc, '?')
        op = assembly.split()[0]
        next_pc = state['PC']
        reg = state['REG']
        flow = ''
        if op == 'jne':
            flow = 'TAKEN -> loop' if next_pc == 0x077 else 'NOT TAKEN -> ret'
        elif op in ('call', 'ret', 'jmp'):
            flow = f'{op} -> 0x{next_pc:03x}'
        elif op == 'halt':
            flow = 'HLT'
        if args.step:
            input(f'Enter: execute 0x{pc:03x} {assembly} ')
        print(f'{number:4} {pc:05x}  {assembly:<25} {next_pc:05x} {reg["rdi"]:05x} {reg["rsi"]:3} {reg["rax"] & ((1 << 64) - 1):014x} {reg["rsp"]:05x} {state["CC"]["ZF"]:2}  {flow}', flush=True)
        pc = next_pc
    final = states[-1]
    matches = states == expected
    print(f'\nReference trace: {"PASS" if matches else "FAIL"}; {len(states)} instructions')
    print(f'Final: PC=0x{final["PC"]:03x}, RAX=0x{final["REG"]["rax"]:x}, STAT={final["STAT"]} (2=HLT)')
    print('Raw trace saved to temp_answer/asum_demo.json')
    return 0 if matches else 1


if __name__ == '__main__':
    raise SystemExit(main())