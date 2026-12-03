"""Hack assembler (two-pass). Usage: python assembler.py File.asm
Extra feature (K mod 3 = 1): wrong lines print 'Line N: <message>' instead of crashing."""
import sys

COMP = {
    '0': '0101010', '1': '0111111', '-1': '0111010',
    'D': '0001100', 'A': '0110000', '!D': '0001101', '!A': '0110001',
    '-D': '0001111', '-A': '0110011', 'D+1': '0011111', 'A+1': '0110111',
    'D-1': '0001110', 'A-1': '0110010', 'D+A': '0000010', 'D-A': '0010011',
    'A-D': '0000111', 'D&A': '0000000', 'D|A': '0010101',
    'M': '1110000', '!M': '1110001', '-M': '1110011', 'M+1': '1110111',
    'M-1': '1110010', 'D+M': '1000010', 'D-M': '1010011', 'M-D': '1000111',
    'D&M': '1000000', 'D|M': '1010101',
}
DEST = {'': '000', 'M': '001', 'D': '010', 'MD': '011',
        'A': '100', 'AM': '101', 'AD': '110', 'AMD': '111'}
JUMP = {'': '000', 'JGT': '001', 'JEQ': '010', 'JGE': '011',
        'JLT': '100', 'JNE': '101', 'JLE': '110', 'JMP': '111'}


class AsmError(Exception):
    pass


def predefined():
    t = {'SP': 0, 'LCL': 1, 'ARG': 2, 'THIS': 3, 'THAT': 4,
         'SCREEN': 16384, 'KBD': 24576}
    for i in range(16):
        t['R' + str(i)] = i
    return t


def clean(line):
    i = line.find('//')
    if i != -1:
        line = line[:i]
    return ''.join(line.split())


def valid_symbol(s):
    if s == '' or s[0].isdigit():
        return False
    for ch in s:
        if not (ch.isalnum() or ch in '_.$:'):
            return False
    return True


def assemble(path):
    with open(path) as f:
        raw = f.read().split('\n')

    symbols = predefined()
    errors = []
    lines = []          # (source line number, cleaned text)
    rom = 0

    # ---------- Pass 1: remove comments/blanks, record labels ----------
    for n, text in enumerate(raw, 1):
        s = clean(text)
        if s == '':
            continue
        if s[0] == '(':
            if s[-1] != ')' or not valid_symbol(s[1:-1]):
                errors.append('Line %d: invalid label' % n)
            else:
                name = s[1:-1]
                if name in symbols:
                    errors.append('Line %d: label %s already defined' % (n, name))
                else:
                    symbols[name] = rom
            continue
        lines.append((n, s))
        rom += 1

    # ---------- Pass 2: translate ----------
    out = []
    next_var = 16
    for n, s in lines:
        try:
            if s[0] == '@':
                sym = s[1:]
                if sym == '':
                    raise AsmError('invalid instruction (empty @)')
                if sym.isdigit():
                    val = int(sym)
                    if val > 32767:
                        raise AsmError('address out of range')
                else:
                    if not valid_symbol(sym):
                        raise AsmError('invalid instruction')
                    if sym not in symbols:
                        symbols[sym] = next_var
                        next_var += 1
                    val = symbols[sym]
                bits = ''
                for i in range(14, -1, -1):
                    bits += '1' if (val >> i) & 1 else '0'
                out.append('0' + bits)
            else:
                dest, comp, jump = '', s, ''
                if '=' in s:
                    dest, comp = s.split('=', 1)
                if ';' in comp:
                    comp, jump = comp.split(';', 1)
                if dest not in DEST:
                    raise AsmError('invalid dest "%s"' % dest)
                if comp not in COMP:
                    raise AsmError('invalid instruction')
                if jump not in JUMP:
                    raise AsmError('invalid jump "%s"' % jump)
                out.append('111' + COMP[comp] + DEST[dest] + JUMP[jump])
        except AsmError as e:
            errors.append('Line %d: %s' % (n, e))

    if errors:
        for e in errors:
            print(e)
        print('Assembly failed with %d error(s). No .hack file written.' % len(errors))
        return False

    outpath = path[:-4] + '.hack' if path.endswith('.asm') else path + '.hack'
    with open(outpath, 'w') as f:
        f.write('\n'.join(out) + '\n')
    print('Wrote %s (%d instructions)' % (outpath, len(out)))
    return True


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print('Usage: python assembler.py File.asm')
        sys.exit(1)
    sys.exit(0 if assemble(sys.argv[1]) else 1)
