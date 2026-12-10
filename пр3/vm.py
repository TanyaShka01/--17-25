import json
from typing import Dict, List

from assembler import (
    FORMATS, MASK_OPCODE, OP_LOAD_CONST, OP_MIN, OP_READ, OP_WRITE
)

class VM:

    def __init__(self, mem_size: int = 4096):
        self.data_mem: List[int] = [0] * mem_size
        self.program_mem: List[Dict[str, int]] = []
        self.pc: int = 0

    def load_program(self, filename: str) -> None:
        with open(filename, 'rb') as f:
            binary = f.read()

        self.program_mem = []
        i = 0

        while i < len(binary):
            opcode = binary[i] & MASK_OPCODE
            if opcode not in FORMATS:
                raise ValueError(f"Неизвестный опкод A={opcode} в байте {i}")
            i = self._load_instruction(binary, i, opcode)

    def _load_instruction(self, binary: bytes, i: int, opcode: int) -> int:
        """Декодирует одну инструкцию и возвращает смещение следующей."""
        size, fields = FORMATS[opcode]
        if i + size > len(binary):
            return len(binary)

        val = int.from_bytes(binary[i:i + size], byteorder='little')
        cmd = {'A': opcode}
        for name, mask, shift in fields:
            cmd[name] = (val >> shift) & mask
        self.program_mem.append(cmd)
        return i + size

    def run(self) -> None:
        handlers = {
            OP_LOAD_CONST: self._execute_load_const,
            OP_READ: self._execute_read,
            OP_WRITE: self._execute_write,
            OP_MIN: self._execute_min,
        }
        self.pc = 0

        while self.pc < len(self.program_mem):
            cmd = self.program_mem[self.pc]
            handler = handlers.get(cmd['A'])
            if handler is None:
                raise ValueError(f"Неизвестный опкод A={cmd['A']}")
            handler(cmd)
            self.pc += 1

    def _execute_load_const(self, cmd: Dict) -> None:
        self.data_mem[cmd['C']] = cmd['B']

    def _execute_read(self, cmd: Dict) -> None:
        addr_b = self.data_mem[cmd['B']]
        self.data_mem[cmd['C']] = self.data_mem[addr_b]

    def _execute_write(self, cmd: Dict) -> None:
        addr_b = self.data_mem[cmd['B']]
        addr_c = self.data_mem[cmd['C']]
        self.data_mem[addr_c] = self.data_mem[addr_b]

    def _execute_min(self, cmd: Dict) -> None:
        val1 = self.data_mem[cmd['E']]
        val2 = self.data_mem[cmd['B'] + cmd['C']]
        self.data_mem[cmd['D']] = min(val1, val2)

    def dump_memory(self, filename: str, start: int, end: int) -> None:
        dump_data = {
            str(i): self.data_mem[i]
            for i in range(start, min(end, len(self.data_mem)))
            if self.data_mem[i] != 0
        }
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(dump_data, f, indent=4, ensure_ascii=False)
