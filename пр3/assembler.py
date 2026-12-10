"""Упрощенная версия ассемблера для УВМ (корневая директория).

Для полной версии используйте src.assembler.
"""

from typing import Dict, List

IRInstr = Dict[str, int]

OP_LOAD_CONST = 1
OP_READ = 2
OP_WRITE = 3
OP_MIN = 6

MASK_OPCODE = 0x7
MASK_14BIT = 0x3FFF
MASK_15BIT = 0x7FFF
MASK_22BIT = 0x3FFFFF

FORMATS = {
    OP_LOAD_CONST: (5, (("B", MASK_15BIT, 3), ("C", MASK_22BIT, 18))),
    OP_READ: (6, (("B", MASK_22BIT, 3), ("C", MASK_22BIT, 25))),
    OP_WRITE: (6, (("B", MASK_22BIT, 3), ("C", MASK_22BIT, 25))),
    OP_MIN: (11, (
        ("B", MASK_22BIT, 3),
        ("C", MASK_14BIT, 25),
        ("D", MASK_22BIT, 39),
        ("E", MASK_22BIT, 61),
    )),
}

MNEMONICS = {
    "LOAD_CONST": OP_LOAD_CONST,
    "READ": OP_READ,
    "WRITE": OP_WRITE,
    "MIN": OP_MIN,
}


class Assembler:
    """Ассемблер: текст -> IR -> бинарный код."""

    @staticmethod
    def translate(text: str) -> List[IRInstr]:
        """Транслирует текст в промежуточное представление."""
        ir: List[IRInstr] = []

        for i, raw in enumerate(text.strip().splitlines(), start=1):
            line = raw.split('#', 1)[0].strip()
            if not line:
                continue
            try:
                ir.append(Assembler._parse_line(line.split()))
            except ValueError as e:
                raise ValueError(f"Строка {i}: {e}")

        return ir

    @staticmethod
    def _parse_line(parts: List[str]) -> IRInstr:
        """Разбирает одну строку (уже разбитую на слова) в команду IR."""
        op = parts[0].upper()
        if op not in MNEMONICS:
            raise ValueError(f"Неизвестная операция '{op}'")

        opcode = MNEMONICS[op]
        fields = FORMATS[opcode][1]
        Assembler._validate_args(parts, len(fields) + 1)

        cmd: IRInstr = {"A": opcode}
        for (name, _, _), arg in zip(fields, parts[1:]):
            cmd[name] = int(arg)
        return cmd

    @staticmethod
    def _validate_args(parts: List[str], expected: int) -> None:
        """Проверяет количество аргументов."""
        if len(parts) != expected:
            raise ValueError(
                f"{parts[0]} требует {expected - 1} аргументов"
            )

    @staticmethod
    def to_binary(ir: List[IRInstr]) -> bytes:
        """Преобразует IR в бинарный код."""
        binary_data = bytearray()

        for cmd in ir:
            size, fields = FORMATS[cmd["A"]]
            val = cmd["A"] & MASK_OPCODE
            for name, mask, shift in fields:
                val |= (cmd[name] & mask) << shift
            binary_data.extend(val.to_bytes(size, byteorder='little'))

        return bytes(binary_data)

    @staticmethod
    def print_instructions(ir: List[IRInstr]) -> None:
        """Выводит инструкции в читаемом формате."""
        for cmd in ir:
            print(", ".join(f"{key}={val}" for key, val in cmd.items()))
