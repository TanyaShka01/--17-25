"""Ассемблер для УВМ: транслирует текст программы в бинарный код."""

import argparse
import sys
from typing import List, NamedTuple, Optional, Tuple

OP_LOAD_CONST = 1
OP_READ = 2
OP_WRITE = 3
OP_MIN = 6

MASK_OPCODE = 0x07
OPCODE_BITS = 3
ADDR_BITS = 22
CONST_BITS = 15
OFFSET_BITS = 14

SIZE_LOAD_CONST = 5
SIZE_READ = 6
SIZE_WRITE = 6
SIZE_MIN = 11

ARGS_LOAD_CONST = 2
ARGS_MIN = 4


class Field(NamedTuple):
    """Поле команды: название, ширина в битах и сдвиг."""

    label: str
    bits: int
    shift: int


class Spec(NamedTuple):
    """Описание команды: мнемоника, опкод, размер и поля."""

    name: str
    opcode: int
    size: int
    fields: Tuple[Field, ...]


ADDR_RW = (
    Field("Адрес", ADDR_BITS, 3),
    Field("Адрес", ADDR_BITS, 25),
)

SPECS = (
    Spec("LOAD_CONST", OP_LOAD_CONST, SIZE_LOAD_CONST, (
        Field("Константа", CONST_BITS, 3),
        Field("Адрес", ADDR_BITS, 18),
    )),
    Spec("READ", OP_READ, SIZE_READ, ADDR_RW),
    Spec("WRITE", OP_WRITE, SIZE_WRITE, ADDR_RW),
    Spec("MIN", OP_MIN, SIZE_MIN, (
        Field("Адрес", ADDR_BITS, 3),
        Field("Смещение", OFFSET_BITS, 25),
        Field("Адрес", ADDR_BITS, 39),
        Field("Адрес", ADDR_BITS, 61),
    )),
)

BY_NAME = {spec.name: spec for spec in SPECS}
BY_OPCODE = {spec.opcode: spec for spec in SPECS}


class Assembler:
    """Ассемблер для УВМ варианта 28."""

    @staticmethod
    def encode(spec: Spec, args: List[int]) -> bytes:
        """Кодирует команду по ее описанию, проверяя диапазоны."""
        if len(args) != len(spec.fields):
            raise ValueError(
                f"{spec.name} требует {len(spec.fields)} аргумента(ов)"
            )

        value = spec.opcode
        for field, arg in zip(spec.fields, args):
            limit = 1 << field.bits
            if not 0 <= arg < limit:
                raise ValueError(
                    f"{field.label} {arg} вне диапазона [0, {limit - 1}]"
                )
            value |= arg << field.shift
        return value.to_bytes(spec.size, byteorder='little')

    @staticmethod
    def encode_load_const(const: int, addr: int) -> bytes:
        """Загрузка константы (5 байт): A=1, B - константа, C - адрес."""
        return Assembler.encode(BY_OPCODE[OP_LOAD_CONST], [const, addr])

    @staticmethod
    def encode_read(addr_ptr: int, addr_result: int) -> bytes:
        """Чтение (6 байт): A=2, B - адрес указателя, C - адрес результата."""
        return Assembler.encode(BY_OPCODE[OP_READ], [addr_ptr, addr_result])

    @staticmethod
    def encode_write(addr_src: int, addr_ptr: int) -> bytes:
        """Запись (6 байт): A=3, B - адрес источника, C - адрес указателя."""
        return Assembler.encode(BY_OPCODE[OP_WRITE], [addr_src, addr_ptr])

    @staticmethod
    def encode_min(
        addr1: int, offset: int, addr_result: int, addr2: int
    ) -> bytes:
        """Операция min() (11 байт): A=6, B, C - смещение, D, E."""
        return Assembler.encode(
            BY_OPCODE[OP_MIN], [addr1, offset, addr_result, addr2]
        )

    @staticmethod
    def parse_line(line: str) -> Tuple[Optional[str], List[int]]:
        """Парсит строку ассемблерного кода в (команда, аргументы)."""
        parts = line.split('#', 1)[0].split()
        if not parts:
            return None, []

        try:
            args = [int(x) for x in parts[1:]]
        except ValueError:
            raise ValueError(f"Неверные аргументы в строке: {line.strip()}")
        return parts[0].upper(), args

    @staticmethod
    def encode_instruction(command: str, args: List[int]) -> bytes:
        """Кодирует одну инструкцию в байты."""
        if command not in BY_NAME:
            raise ValueError(f"Неизвестная команда: {command}")
        return Assembler.encode(BY_NAME[command], args)

    @staticmethod
    def assemble(source_code: str) -> bytes:
        """Транслирует текстовый код в бинарное представление.

        Поддерживаемые команды:
        - LOAD_CONST <константа> <адрес>
        - READ <адрес_указателя> <адрес_результата>
        - WRITE <адрес_источника> <адрес_указателя>
        - MIN <адрес1> <смещение> <адрес_результата> <адрес2>
        """
        binary = bytearray()

        for line_num, line in enumerate(source_code.splitlines(), 1):
            try:
                command, args = Assembler.parse_line(line)
                if command is not None:
                    binary.extend(Assembler.encode_instruction(command, args))
            except ValueError as e:
                raise ValueError(f"Ошибка в строке {line_num}: {e}")

        return bytes(binary)

    @staticmethod
    def decode(data: bytes, offset: int = 0) -> Tuple[Spec, List[int]]:
        """Декодирует инструкцию по смещению: (описание, аргументы)."""
        opcode = data[offset] & MASK_OPCODE
        spec = BY_OPCODE.get(opcode)
        if spec is None:
            raise ValueError(f"Неизвестный код операции: {opcode}")
        if offset + spec.size > len(data):
            raise ValueError(f"Неполная инструкция {spec.name}")

        value = int.from_bytes(
            data[offset:offset + spec.size], byteorder='little'
        )
        args = [
            (value >> field.shift) & ((1 << field.bits) - 1)
            for field in spec.fields
        ]
        return spec, args

    @staticmethod
    def disassemble_instruction(
        data: bytes, offset: int = 0
    ) -> Tuple[Optional[str], int]:
        """Дизассемблирует одну инструкцию, возвращает (строку, размер)."""
        if offset >= len(data):
            return None, 0

        spec, args = Assembler.decode(data, offset)
        return f"{spec.name} {' '.join(map(str, args))}", spec.size

    @staticmethod
    def print_binary_as_hex(binary: bytes) -> None:
        """Выводит бинарный код в шестнадцатеричном формате."""
        hex_str = ', '.join(f'0x{b:02X}' for b in binary)
        print(f"Байты: {hex_str}")


def print_disassembly(binary: bytes) -> None:
    """Печатает дизассемблированный код программы."""
    offset = 0
    while offset < len(binary):
        try:
            instr, size = Assembler.disassemble_instruction(binary, offset)
        except ValueError as e:
            print(f"  Ошибка дизассемблирования: {e}")
            return
        print(f"  {instr}")
        offset += size


def build_parser() -> argparse.ArgumentParser:
    """Создает разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description='Ассемблер для УВМ (вариант 28)'
    )
    parser.add_argument('input', help='Входной файл с ассемблерным кодом')
    parser.add_argument('output', help='Выходной бинарный файл')
    parser.add_argument(
        '--test', '-t', action='store_true',
        help='Режим тестирования (вывод в читаемом формате)'
    )
    return parser


def main() -> int:
    """Точка входа: ассемблирует файл и записывает результат."""
    args = build_parser().parse_args()

    with open(args.input, 'r', encoding='utf-8') as f:
        source = f.read()

    try:
        binary = Assembler.assemble(source)
    except ValueError as e:
        print(f"Ошибка ассемблирования: {e}")
        return 1

    with open(args.output, 'wb') as f:
        f.write(binary)

    print(f"Программа успешно ассемблирована: {args.output}")
    print(f"Размер: {len(binary)} байт")

    if args.test:
        print("\n=== Режим тестирования ===")
        print("\nБайты программы:")
        Assembler.print_binary_as_hex(binary)
        print("\nДизассемблированный код:")
        print_disassembly(binary)

    return 0


if __name__ == '__main__':
    sys.exit(main())
