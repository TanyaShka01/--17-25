"""
Упрощенная версия ассемблера для УВМ (корневая директория)
Для полной версии используйте src.assembler
"""

from typing import List, Dict

IRInstr = Dict[str, int]

# Константы опкодов
OP_LOAD_CONST = 1
OP_READ = 2
OP_WRITE = 3
OP_MIN = 6

# Битовые маски
MASK_3BIT = 0x7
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


class Assembler:
    @staticmethod
    def translate(text: str) -> List[IRInstr]:
        """Транслирует текст в промежуточное представление"""
        ir: List[IRInstr] = []
        lines = text.strip().splitlines()

        for i, raw in enumerate(lines, start=1):
            line = raw.strip()
            if not line or line.startswith('#'):
                continue

            if '#' in line:
                line = line.split('#', 1)[0].strip()

            parts = line.split()
            if not parts:
                continue

            op = parts[0].upper()

            try:
                if op == 'LOAD_CONST':
                    Assembler._validate_args(parts, 3, i)
                    ir.append({
                        "A": OP_LOAD_CONST,
                        "B": int(parts[1]),
                        "C": int(parts[2])
                    })
                elif op == 'READ':
                    Assembler._validate_args(parts, 3, i)
                    ir.append({
                        "A": OP_READ,
                        "B": int(parts[1]),
                        "C": int(parts[2])
                    })
                elif op == 'WRITE':
                    Assembler._validate_args(parts, 3, i)
                    ir.append({
                        "A": OP_WRITE,
                        "B": int(parts[1]),
                        "C": int(parts[2])
                    })
                elif op == 'MIN':
                    Assembler._validate_args(parts, 5, i)
                    ir.append({
                        "A": OP_MIN,
                        "B": int(parts[1]),
                        "C": int(parts[2]),
                        "D": int(parts[3]),
                        "E": int(parts[4])
                    })
                else:
                    raise ValueError(f"Неизвестная операция '{op}'")
            except ValueError as e:
                raise ValueError(f"Строка {i}: {e}")

        return ir

    @staticmethod
    def _validate_args(parts: List[str], expected: int, line_num: int):
        """Проверяет количество аргументов"""
        if len(parts) != expected:
            op = parts[0]
            raise ValueError(
                f"{op} требует {expected - 1} аргументов"
            )

    @staticmethod
    def to_binary(ir: List[IRInstr]) -> bytes:
        """Преобразует IR в бинарный код"""
        binary_data = bytearray()

        for cmd in ir:
            a = cmd["A"]

            if a == OP_LOAD_CONST:
                val = (a & MASK_3BIT) | \
                      ((cmd["B"] & MASK_15BIT) << SHIFT_B_LOAD) | \
                      ((cmd["C"] & MASK_22BIT) << SHIFT_C_LOAD)
                binary_data.extend(val.to_bytes(5, byteorder='little'))

            elif a in (OP_READ, OP_WRITE):
                val = (a & MASK_3BIT) | \
                      ((cmd["B"] & MASK_22BIT) << SHIFT_B_RW) | \
                      ((cmd["C"] & MASK_22BIT) << SHIFT_C_RW)
                binary_data.extend(val.to_bytes(6, byteorder='little'))

            elif a == OP_MIN:
                val = (a & MASK_3BIT) | \
                      ((cmd["B"] & MASK_22BIT) << SHIFT_B_MIN) | \
                      ((cmd["C"] & MASK_14BIT) << SHIFT_C_MIN) | \
                      ((cmd["D"] & MASK_22BIT) << SHIFT_D_MIN) | \
                      ((cmd["E"] & MASK_22BIT) << SHIFT_E_MIN)
                binary_data.extend(val.to_bytes(11, byteorder='little'))

        return bytes(binary_data)

    @staticmethod
    def print_instructions(ir: List[IRInstr]) -> None:
        """Выводит инструкции в читаемом формате"""
        for cmd in ir:
            a = cmd["A"]
            if a == OP_LOAD_CONST:
                print(f"A=1, B={cmd['B']}, C={cmd['C']}")
            elif a in (OP_READ, OP_WRITE):
                print(f"A={a}, B={cmd['B']}, C={cmd['C']}")
            elif a == OP_MIN:
                parts = [
                    f"A=6",
                    f"B={cmd['B']}",
                    f"C={cmd['C']}",
                    f"D={cmd['D']}",
                    f"E={cmd['E']}"
                ]
                print(", ".join(parts))
