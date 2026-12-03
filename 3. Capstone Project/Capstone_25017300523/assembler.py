#!/usr/bin/env python3
"""
assembler.py - Hack assembler (Nand to Tetris I, ETCCNT301 capstone)
Author : Moin Khan | Roll No. 2501730052 | K = 52 | K mod 3 = 1
Extra feature (K mod 3 = 1): a bad line prints "Line N: <message>" instead of crashing.

Usage:  python assembler.py Prog.asm            -> writes Prog.hack
"""
import re
import sys

# ---------------------------------------------------------------- tables
COMP = {  # a = 0 (uses A)
    '0': '101010', '1': '111111', '-1': '111010',
    'D': '001100', 'A': '110000', '!D': '001101', '!A': '110001',
    '-D': '001111', '-A': '110011', 'D+1': '011111', 'A+1': '110111',
    'D-1': '001110', 'A-1': '110010', 'D+A': '000010', 'D-A': '010011',
    'A-D': '000111', 'D&A': '000000', 'D|A': '010101',
}
COMP_M = {k.replace('A', 'M'): v for k, v in COMP.items() if 'A' in k}  # a = 1 (uses M)

DEST = {'': '000', 'M': '001', 'D': '010', 'MD': '011',
        'A': '100', 'AM': '101', 'AD': '110', 'AMD': '111'}
JUMP = {'': '000', 'JGT': '001', 'JEQ': '010', 'JGE': '011',
        'JLT': '100', 'JNE': '101', 'JLE': '110', 'JMP': '111'}

PREDEFINED = {'SP': 0, 'LCL': 1, 'ARG': 2, 'THIS': 3, 'THAT': 4,
              'SCREEN': 16384, 'KBD': 24576}
PREDEFINED.update({f'R{i}': i for i in range(16)})

SYMBOL_RE = re.compile(r'^[A-Za-z_.$:][A-Za-z0-9_.$:]*$')


class AsmError(Exception):
    """Raised for one bad line; caught by the main loop (no crash)."""


# ---------------------------------------------------------------- helpers
def clean(line):
    """Remove comments and ALL whitespace."""
    return re.sub(r'\s+', '', line.split('//')[0])


def encode_c(text):
    dest, comp, jump = '', text, ''
    if '=' in text:
        dest, comp = text.split('=', 1)
    if ';' in comp:
        comp, jump = comp.split(';', 1)

    if dest not in DEST:
        raise AsmError(f"invalid destination '{dest}' in '{text}'")
    if jump not in JUMP:
        raise AsmError(f"invalid jump '{jump}' in '{text}'")
    if comp in COMP:
        a, c = '0', COMP[comp]
    elif comp in COMP_M:
        a, c = '1', COMP_M[comp]
    else:
        raise AsmError(f"invalid instruction '{text}' (bad computation '{comp}')")
    return '111' + a + c + DEST[dest] + JUMP[jump]


# ---------------------------------------------------------------- passes
def first_pass(lines, errors):
    """Pass 1: strip comments/blanks, record (LABEL) -> ROM address."""
    symbols = dict(PREDEFINED)
    instructions = []            # (source_line_no, text)
    for no, raw in enumerate(lines, start=1):
        text = clean(raw)
        if not text:
            continue
        if text.startswith('('):
            if not text.endswith(')') or not SYMBOL_RE.match(text[1:-1]):
                errors.append(f"Line {no}: invalid label '{text}'")
            else:
                label = text[1:-1]
                if label in symbols:
                    errors.append(f"Line {no}: label '{label}' already defined")
                else:
                    symbols[label] = len(instructions)
            continue
        instructions.append((no, text))
    return symbols, instructions


def second_pass(instructions, symbols, errors):
    """Pass 2: translate each instruction to 16 bits; new variables from RAM 16."""
    out, next_var = [], 16
    for no, text in instructions:
        try:
            if text.startswith('@'):
                sym = text[1:]
                if sym.isdigit():
                    value = int(sym)
                    if value > 32767:
                        raise AsmError(f"address {value} out of range (max 32767)")
                elif SYMBOL_RE.match(sym):
                    if sym not in symbols:
                        symbols[sym] = next_var
                        next_var += 1
                    value = symbols[sym]
                else:
                    raise AsmError(f"invalid A-instruction '{text}'")
                out.append(format(value, '016b'))
            else:
                out.append(encode_c(text))
        except AsmError as e:
            errors.append(f"Line {no}: {e}")
    return out


def assemble(path):
    with open(path) as f:
        lines = f.read().splitlines()
    errors = []
    symbols, instructions = first_pass(lines, errors)
    code = second_pass(instructions, symbols, errors)
    return code, errors


def main():
    if len(sys.argv) != 2 or not sys.argv[1].endswith('.asm'):
        print('Usage: python assembler.py Prog.asm')
        return 1
    src = sys.argv[1]
    try:
        code, errors = assemble(src)
    except OSError as e:
        print(f'Cannot read file: {e}')
        return 1
    if errors:                                   # extra feature (K mod 3 = 1)
        errors.sort(key=lambda m: int(m.split(':')[0].split()[1]))
        for msg in errors:
            print(msg)
        print(f'{len(errors)} error(s) found - {src[:-4]}.hack not written.')
        return 1
    dst = src[:-4] + '.hack'
    with open(dst, 'w', newline='\n') as f:
        f.write('\n'.join(code) + '\n')
    print(f'OK: {len(code)} instructions -> {dst}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
