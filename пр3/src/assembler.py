"""
Ассемблер для УВМ - транслирует текстовое представление программы в бинарный код
"""

import argparse
import struct
from typing import List, Tuple


class Assembler:
    """Ассемблер для УВМ варианта 28"""

    # Коды операций
    OP_LOAD_CONST = 1
    OP_READ = 2
    OP_WRITE = 3
    OP_MIN = 6

    # Битовые маски
    MASK_OPCODE = 0x07
    MASK_3BIT = 0x07
    MASK_14BIT = 0x3FFF
    MASK_15BIT = 0x7FFF
    MASK_22BIT = 0x3FFFFF

    # Смещения битов
    SHIFT_B_LOAD = 3
    SHIFT_C_LOAD = 18
    SHIFT_B_READ_WRITE = 3
    SHIFT_C_READ_WRITE = 25
    SHIFT_B_MIN = 3
    SHIFT_C_MIN = 25
    SHIFT_D_MIN = 39
    SHIFT_E_MIN = 61

    # Размеры команд в байтах
    SIZE_LOAD_CONST = 5
    SIZE_READ = 6
    SIZE_WRITE = 6
    SIZE_MIN = 11

    @staticmethod
    def encode_load_const(const: int, addr: int) -> bytes:
        """
        Загрузка константы (5 байт)
        A (биты 0-2): 1
        B (биты 3-17): константа (15 бит)
        C (биты 18-39): адрес (22 бита)
        """
        max_const = 1 << 15
        max_addr = 1 << 22

        if not (0 <= const < max_const):
            raise ValueError(
                f"Константа {const} вне диапазона [0, {max_const - 1}]"
            )
        if not (0 <= addr < max_addr):
            raise ValueError(
                f"Адрес {addr} вне диапазона [0, {max_addr - 1}]"
            )

        value = (Assembler.OP_LOAD_CONST |
                (const << Assembler.SHIFT_B_LOAD) |
                (addr << Assembler.SHIFT_C_LOAD))
        return value.to_bytes(Assembler.SIZE_LOAD_CONST, byteorder='little')

    @staticmethod
    def encode_read(addr_ptr: int, addr_result: int) -> bytes:
        """
        Чтение значения из памяти (6 байт)
        A (биты 0-2): 2
        B (биты 3-24): адрес указателя (22 бита)
        C (биты 25-46): адрес результата (22 бита)
        """
        max_addr = 1 << 22

        if not (0 <= addr_ptr < max_addr):
            raise ValueError(f"Адрес {addr_ptr} вне диапазона")
        if not (0 <= addr_result < max_addr):
            raise ValueError(f"Адрес {addr_result} вне диапазона")

        value = (Assembler.OP_READ |
                (addr_ptr << Assembler.SHIFT_B_READ_WRITE) |
                (addr_result << Assembler.SHIFT_C_READ_WRITE))
        return value.to_bytes(Assembler.SIZE_READ, byteorder='little')

    @staticmethod
    def encode_write(addr_src: int, addr_ptr: int) -> bytes:
        """
        Запись значения в память (6 байт)
        A (биты 0-2): 3
        B (биты 3-24): адрес источника (22 бита)
        C (биты 25-46): адрес указателя (22 бита)
        """
        max_addr = 1 << 22

        if not (0 <= addr_src < max_addr):
            raise ValueError(f"Адрес {addr_src} вне диапазона")
        if not (0 <= addr_ptr < max_addr):
            raise ValueError(f"Адрес {addr_ptr} вне диапазона")

        value = (Assembler.OP_WRITE |
                (addr_src << Assembler.SHIFT_B_READ_WRITE) |
                (addr_ptr << Assembler.SHIFT_C_READ_WRITE))
        return value.to_bytes(Assembler.SIZE_WRITE, byteorder='little')

    @staticmethod
    def encode_min(
        addr1: int, offset: int, addr_result: int, addr2: int
    ) -> bytes:
        """
        Бинарная операция min() (11 байт)
        A (биты 0-2): 6
        B (биты 3-24): адрес первого операнда (22 бита)
        C (биты 25-38): смещение (14 бит)
        D (биты 39-60): адрес результата (22 бита)
        E (биты 61-82): адрес второго операнда (22 бита)
        """
        max_addr = 1 << 22
        max_offset = 1 << 14

        if not (0 <= addr1 < max_addr):
            raise ValueError(f"Адрес {addr1} вне диапазона")
        if not (0 <= offset < max_offset):
            raise ValueError(f"Смещение {offset} вне диапазона")
        if not (0 <= addr_result < max_addr):
            raise ValueError(f"Адрес {addr_result} вне диапазона")
        if not (0 <= addr2 < max_addr):
            raise ValueError(f"Адрес {addr2} вне диапазона")

        value = (Assembler.OP_MIN |
                (addr1 << Assembler.SHIFT_B_MIN) |
                (offset << Assembler.SHIFT_C_MIN) |
                (addr_result << Assembler.SHIFT_D_MIN) |
                (addr2 << Assembler.SHIFT_E_MIN))
        return value.to_bytes(Assembler.SIZE_MIN, byteorder='little')

    @staticmethod
    def parse_line(line: str) -> Tuple[str, List[int]]:
        """Парсит одну строку ассемблерного кода"""
        if '#' in line:
            line = line.split('#', 1)[0]

        line = line.strip()
        if not line:
            return None, []

        parts = line.split()
        if not parts:
            return None, []

        command = parts[0].upper()
        try:
            args = [int(x) for x in parts[1:]]
        except ValueError:
            raise ValueError(f"Неверные аргументы в строке: {line}")

        return command, args

    @staticmethod
    def encode_instruction(command: str, args: List[int]) -> bytes:
        """Кодирует одну инструкцию в байты"""
        if command == 'LOAD_CONST':
            if len(args) != 2:
                raise ValueError("LOAD_CONST требует 2 аргумента")
            return Assembler.encode_load_const(args[0], args[1])

        elif command == 'READ':
            if len(args) != 2:
                raise ValueError("READ требует 2 аргумента")
            return Assembler.encode_read(args[0], args[1])

        elif command == 'WRITE':
            if len(args) != 2:
                raise ValueError("WRITE требует 2 аргумента")
            return Assembler.encode_write(args[0], args[1])

        elif command == 'MIN':
            if len(args) != 4:
                raise ValueError("MIN требует 4 аргумента")
            return Assembler.encode_min(args[0], args[1], args[2], args[3])

        else:
            raise ValueError(f"Неизвестная команда: {command}")

    @staticmethod
    def assemble(source_code: str) -> bytes:
        """
        Транслирует текстовый код в бинарное представление

        Поддерживаемые команды:
        - LOAD_CONST <константа> <адрес>
        - READ <адрес_указателя> <адрес_результата>
        - WRITE <адрес_источника> <адрес_указателя>
        - MIN <адрес1> <смещение> <адрес_результата> <адрес2>
        """
        binary = bytearray()
        lines = source_code.strip().split('\n')

        for line_num, line in enumerate(lines, 1):
            command, args = Assembler.parse_line(line)

            if command is None:
                continue

            try:
                instruction = Assembler.encode_instruction(command, args)
                binary.extend(instruction)
            except ValueError as e:
                raise ValueError(f"Ошибка в строке {line_num}: {e}")

        return bytes(binary)

    @staticmethod
    def decode_load_const(value: int) -> Tuple[int, int]:
        """Декодирует инструкцию LOAD_CONST"""
        const = (value >> Assembler.SHIFT_B_LOAD) & Assembler.MASK_15BIT
        addr = (value >> Assembler.SHIFT_C_LOAD) & Assembler.MASK_22BIT
        return const, addr

    @staticmethod
    def decode_read_write(value: int) -> Tuple[int, int]:
        """Декодирует инструкции READ или WRITE"""
        addr_b = (value >> Assembler.SHIFT_B_READ_WRITE) & \
                 Assembler.MASK_22BIT
        addr_c = (value >> Assembler.SHIFT_C_READ_WRITE) & \
                 Assembler.MASK_22BIT
        return addr_b, addr_c

    @staticmethod
    def decode_min(value: int) -> Tuple[int, int, int, int]:
        """Декодирует инструкцию MIN"""
        addr1 = (value >> Assembler.SHIFT_B_MIN) & Assembler.MASK_22BIT
        offset = (value >> Assembler.SHIFT_C_MIN) & Assembler.MASK_14BIT
        addr_result = (value >> Assembler.SHIFT_D_MIN) & \
                      Assembler.MASK_22BIT
        addr2 = (value >> Assembler.SHIFT_E_MIN) & Assembler.MASK_22BIT
        return addr1, offset, addr_result, addr2

    @staticmethod
    def disassemble_instruction(
        data: bytes, offset: int = 0
    ) -> Tuple[str, int]:
        """Дизассемблирует одну инструкцию, возвращает (строку, размер)"""
        if offset >= len(data):
            return None, 0

        opcode = data[offset] & Assembler.MASK_OPCODE

        if opcode == Assembler.OP_LOAD_CONST:
            return Assembler._disassemble_load_const(data, offset)
        elif opcode == Assembler.OP_READ:
            return Assembler._disassemble_read(data, offset)
        elif opcode == Assembler.OP_WRITE:
            return Assembler._disassemble_write(data, offset)
        elif opcode == Assembler.OP_MIN:
            return Assembler._disassemble_min(data, offset)
        else:
            raise ValueError(f"Неизвестный код операции: {opcode}")

    @staticmethod
    def _disassemble_load_const(data: bytes, offset: int) -> Tuple[str, int]:
        """Дизассемблирует инструкцию LOAD_CONST"""
        if offset + Assembler.SIZE_LOAD_CONST > len(data):
            raise ValueError("Неполная инструкция LOAD_CONST")

        value = int.from_bytes(
            data[offset:offset + Assembler.SIZE_LOAD_CONST],
            byteorder='little'
        )
        const, addr = Assembler.decode_load_const(value)
        return f"LOAD_CONST {const} {addr}", Assembler.SIZE_LOAD_CONST

    @staticmethod
    def _disassemble_read(data: bytes, offset: int) -> Tuple[str, int]:
        """Дизассемблирует инструкцию READ"""
        if offset + Assembler.SIZE_READ > len(data):
            raise ValueError("Неполная инструкция READ")

        value = int.from_bytes(
            data[offset:offset + Assembler.SIZE_READ],
            byteorder='little'
        )
        addr_ptr, addr_result = Assembler.decode_read_write(value)
        return f"READ {addr_ptr} {addr_result}", Assembler.SIZE_READ

    @staticmethod
    def _disassemble_write(data: bytes, offset: int) -> Tuple[str, int]:
        """Дизассемблирует инструкцию WRITE"""
        if offset + Assembler.SIZE_WRITE > len(data):
            raise ValueError("Неполная инструкция WRITE")

        value = int.from_bytes(
            data[offset:offset + Assembler.SIZE_WRITE],
            byteorder='little'
        )
        addr_src, addr_ptr = Assembler.decode_read_write(value)
        return f"WRITE {addr_src} {addr_ptr}", Assembler.SIZE_WRITE

    @staticmethod
    def _disassemble_min(data: bytes, offset: int) -> Tuple[str, int]:
        """Дизассемблирует инструкцию MIN"""
        if offset + Assembler.SIZE_MIN > len(data):
            raise ValueError("Неполная инструкция MIN")

        value = int.from_bytes(
            data[offset:offset + Assembler.SIZE_MIN],
            byteorder='little'
        )
        addr1, offset_val, addr_result, addr2 = Assembler.decode_min(value)
        instr = f"MIN {addr1} {offset_val} {addr_result} {addr2}"
        return instr, Assembler.SIZE_MIN

    @staticmethod
    def print_binary_as_hex(binary: bytes):
        """Выводит бинарный код в шестнадцатеричном формате"""
        hex_str = ', '.join(f'0x{b:02X}' for b in binary)
        print(f"Байты: {hex_str}")


def main():
    parser = argparse.ArgumentParser(
        description='Ассемблер для УВМ (вариант 28)'
    )
    parser.add_argument('input', help='Входной файл с ассемблерным кодом')
    parser.add_argument('output', help='Выходной бинарный файл')
    parser.add_argument(
        '--test', '-t', action='store_true',
        help='Режим тестирования (вывод в читаемом формате)'
    )

    args = parser.parse_args()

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
        offset = 0
        while offset < len(binary):
            try:
                instr, size = Assembler.disassemble_instruction(
                    binary, offset
                )
                if instr:
                    print(f"  {instr}")
                    offset += size
                else:
                    break
            except ValueError as e:
                print(f"  Ошибка дизассемблирования: {e}")
                break

    return 0


if __name__ == '__main__':
    exit(main())
