"""
Упрощенная версия виртуальной машины для УВМ (корневая директория)
Для полной версии используйте src.interpreter
"""

import json
from typing import Dict, List

# Константы опкодов
OP_LOAD_CONST = 1
OP_READ = 2
OP_WRITE = 3
OP_MIN = 6

# Битовые маски
MASK_OPCODE = 0x7
MASK_14BIT = 0x3FFF
MASK_15BIT = 0x7FFF
MASK_22BIT = 0x3FFFFF

# Смещения
SHIFT_B_LOAD = 3
SHIFT_C_LOAD = 18
SHIFT_B_RW = 3
SHIFT_C_RW = 25
SHIFT_B_MIN = 3
SHIFT_C_MIN = 25
SHIFT_D_MIN = 39
SHIFT_E_MIN = 61

# Размеры команд
SIZE_LOAD_CONST = 5
SIZE_READ = 6
SIZE_WRITE = 6
SIZE_MIN = 11


class VM:
    def __init__(self, mem_size: int = 4096):
        self.data_mem: List[int] = [0] * mem_size
        self.program_mem: List[int] = []
        self.pc: int = 0

    def load_program(self, filename: str) -> None:
        """Загружает программу из бинарного файла"""
        with open(filename, 'rb') as f:
            binary = f.read()

        self.program_mem = []
        i = 0

        while i < len(binary):
            a = binary[i] & MASK_OPCODE

            if a == OP_LOAD_CONST:
                i = self._load_instruction_load_const(binary, i)
            elif a in (OP_READ, OP_WRITE):
                i = self._load_instruction_read_write(binary, i, a)
            elif a == OP_MIN:
                i = self._load_instruction_min(binary, i)
            else:
                raise ValueError(f"Неизвестный опкод A={a} в байте {i}")

    def _load_instruction_load_const(self, binary: bytes, i: int) -> int:
        """Загружает инструкцию LOAD_CONST"""
        if i + SIZE_LOAD_CONST > len(binary):
            return len(binary)

        val = int.from_bytes(
            binary[i:i + SIZE_LOAD_CONST],
            byteorder='little'
        )
        b = (val >> SHIFT_B_LOAD) & MASK_15BIT
        c = (val >> SHIFT_C_LOAD) & MASK_22BIT
        self.program_mem.append({'A': OP_LOAD_CONST, 'B': b, 'C': c})
        return i + SIZE_LOAD_CONST

    def _load_instruction_read_write(
        self, binary: bytes, i: int, opcode: int
    ) -> int:
        """Загружает инструкцию READ или WRITE"""
        if i + SIZE_READ > len(binary):
            return len(binary)

        val = int.from_bytes(binary[i:i + SIZE_READ], byteorder='little')
        b = (val >> SHIFT_B_RW) & MASK_22BIT
        c = (val >> SHIFT_C_RW) & MASK_22BIT
        self.program_mem.append({'A': opcode, 'B': b, 'C': c})
        return i + SIZE_READ

    def _load_instruction_min(self, binary: bytes, i: int) -> int:
        """Загружает инструкцию MIN"""
        if i + SIZE_MIN > len(binary):
            return len(binary)

        val = int.from_bytes(binary[i:i + SIZE_MIN], byteorder='little')
        b = (val >> SHIFT_B_MIN) & MASK_22BIT
        c = (val >> SHIFT_C_MIN) & MASK_14BIT
        d = (val >> SHIFT_D_MIN) & MASK_22BIT
        e = (val >> SHIFT_E_MIN) & MASK_22BIT
        self.program_mem.append({
            'A': OP_MIN,
            'B': b,
            'C': c,
            'D': d,
            'E': e
        })
        return i + SIZE_MIN

    def run(self) -> None:
        """Выполняет загруженную программу"""
        self.pc = 0

        while self.pc < len(self.program_mem):
            cmd = self.program_mem[self.pc]
            a = cmd['A']

            if a == OP_LOAD_CONST:
                self._execute_load_const(cmd)
            elif a == OP_READ:
                self._execute_read(cmd)
            elif a == OP_WRITE:
                self._execute_write(cmd)
            elif a == OP_MIN:
                self._execute_min(cmd)
            else:
                raise ValueError(f"Неизвестный опкод A={a}")

            self.pc += 1

    def _execute_load_const(self, cmd: Dict):
        """Выполняет LOAD_CONST"""
        self.data_mem[cmd['C']] = cmd['B']

    def _execute_read(self, cmd: Dict):
        """Выполняет READ"""
        addr_b = self.data_mem[cmd['B']]
        self.data_mem[cmd['C']] = self.data_mem[addr_b]

    def _execute_write(self, cmd: Dict):
        """Выполняет WRITE"""
        addr_b = self.data_mem[cmd['B']]
        addr_c = self.data_mem[cmd['C']]
        self.data_mem[addr_c] = self.data_mem[addr_b]

    def _execute_min(self, cmd: Dict):
        """Выполняет MIN"""
        addr_e = cmd['E']
        addr_b = cmd['B']
        addr_second = addr_b + cmd['C']
        val1 = self.data_mem[addr_e]
        val2 = self.data_mem[addr_second]
        self.data_mem[cmd['D']] = min(val1, val2)

    def dump_memory(
        self, filename: str, start: int, end: int
    ) -> None:
        """Создает дамп памяти в JSON (только непустые ячейки)"""
        dump_data = {
            str(i): self.data_mem[i]
            for i in range(start, min(end, len(self.data_mem)))
            if self.data_mem[i] != 0
        }
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(dump_data, f, indent=4, ensure_ascii=False)
