"""
Интерпретатор для УВМ - выполняет бинарный код и создает дамп памяти
"""

import argparse
import json
from typing import Dict, List


class VM:
    """Виртуальная машина для выполнения бинарного кода"""

    # Коды операций
    OP_LOAD_CONST = 1
    OP_READ = 2
    OP_WRITE = 3
    OP_MIN = 6

    # Битовые маски
    MASK_OPCODE = 0x07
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

    # Размеры команд
    SIZE_LOAD_CONST = 5
    SIZE_READ = 6
    SIZE_WRITE = 6
    SIZE_MIN = 11

    def __init__(self, memory_size: int = 100000):
        """Инициализация памяти УВМ"""
        self.memory: List[int] = [0] * memory_size
        self.memory_size = memory_size

    def load_const(self, const: int, addr: int):
        """Загружает константу в память по адресу"""
        self._check_address(addr)
        self.memory[addr] = const

    def read_memory(self, addr_ptr: int, addr_result: int):
        """Читает значение из памяти по адресу, хранящемуся в addr_ptr"""
        self._check_address(addr_ptr)
        target_addr = self.memory[addr_ptr]
        self._check_address(target_addr)
        self._check_address(addr_result)
        self.memory[addr_result] = self.memory[target_addr]

    def write_memory(self, addr_src: int, addr_ptr: int):
        """Записывает значение из addr_src в память по адресу из addr_ptr"""
        self._check_address(addr_src)
        self._check_address(addr_ptr)
        target_addr = self.memory[addr_ptr]
        self._check_address(target_addr)
        self.memory[target_addr] = self.memory[addr_src]

    def min_operation(
        self, addr1: int, offset: int, addr_result: int, addr2: int
    ):
        """
        Выполняет операцию min() над значениями
        Первый операнд: memory[addr2]
        Второй операнд: memory[addr1 + offset]
        Результат: memory[addr_result]
        """
        self._check_address(addr1)
        self._check_address(addr2)
        addr1_offset = addr1 + offset
        self._check_address(addr1_offset)
        self._check_address(addr_result)

        val1 = self.memory[addr2]
        val2 = self.memory[addr1_offset]
        self.memory[addr_result] = min(val1, val2)

    def _check_address(self, addr: int):
        """Проверяет корректность адреса"""
        if addr >= self.memory_size:
            raise ValueError(f"Адрес {addr} вне диапазона памяти")

    def execute(self, binary_code: bytes):
        """Выполняет бинарный код"""
        offset = 0
        instruction_count = 0

        while offset < len(binary_code):
            opcode = binary_code[offset] & VM.MASK_OPCODE

            if opcode == VM.OP_LOAD_CONST:
                offset = self._execute_load_const(binary_code, offset)
            elif opcode == VM.OP_READ:
                offset = self._execute_read(binary_code, offset)
            elif opcode == VM.OP_WRITE:
                offset = self._execute_write(binary_code, offset)
            elif opcode == VM.OP_MIN:
                offset = self._execute_min(binary_code, offset)
            else:
                raise ValueError(f"Неизвестный код операции: {opcode}")

            instruction_count += 1

        return instruction_count

    def _execute_load_const(self, binary_code: bytes, offset: int) -> int:
        """Выполняет инструкцию LOAD_CONST"""
        if offset + VM.SIZE_LOAD_CONST > len(binary_code):
            raise ValueError("Неполная инструкция LOAD_CONST")

        value = int.from_bytes(
            binary_code[offset:offset + VM.SIZE_LOAD_CONST],
            byteorder='little'
        )
        const = (value >> VM.SHIFT_B_LOAD) & VM.MASK_15BIT
        addr = (value >> VM.SHIFT_C_LOAD) & VM.MASK_22BIT

        self.load_const(const, addr)
        return offset + VM.SIZE_LOAD_CONST

    def _execute_read(self, binary_code: bytes, offset: int) -> int:
        """Выполняет инструкцию READ"""
        if offset + VM.SIZE_READ > len(binary_code):
            raise ValueError("Неполная инструкция READ")

        value = int.from_bytes(
            binary_code[offset:offset + VM.SIZE_READ],
            byteorder='little'
        )
        addr_ptr = (value >> VM.SHIFT_B_READ_WRITE) & VM.MASK_22BIT
        addr_result = (value >> VM.SHIFT_C_READ_WRITE) & VM.MASK_22BIT

        self.read_memory(addr_ptr, addr_result)
        return offset + VM.SIZE_READ

    def _execute_write(self, binary_code: bytes, offset: int) -> int:
        """Выполняет инструкцию WRITE"""
        if offset + VM.SIZE_WRITE > len(binary_code):
            raise ValueError("Неполная инструкция WRITE")

        value = int.from_bytes(
            binary_code[offset:offset + VM.SIZE_WRITE],
            byteorder='little'
        )
        addr_src = (value >> VM.SHIFT_B_READ_WRITE) & VM.MASK_22BIT
        addr_ptr = (value >> VM.SHIFT_C_READ_WRITE) & VM.MASK_22BIT

        self.write_memory(addr_src, addr_ptr)
        return offset + VM.SIZE_WRITE

    def _execute_min(self, binary_code: bytes, offset: int) -> int:
        """Выполняет инструкцию MIN"""
        if offset + VM.SIZE_MIN > len(binary_code):
            raise ValueError("Неполная инструкция MIN")

        value = int.from_bytes(
            binary_code[offset:offset + VM.SIZE_MIN],
            byteorder='little'
        )
        addr1 = (value >> VM.SHIFT_B_MIN) & VM.MASK_22BIT
        offset_val = (value >> VM.SHIFT_C_MIN) & VM.MASK_14BIT
        addr_result = (value >> VM.SHIFT_D_MIN) & VM.MASK_22BIT
        addr2 = (value >> VM.SHIFT_E_MIN) & VM.MASK_22BIT

        self.min_operation(addr1, offset_val, addr_result, addr2)
        return offset + VM.SIZE_MIN

    def dump_memory(self, start: int = 0, end: int = None) -> Dict[str, int]:
        """Создает дамп памяти в формате словаря"""
        if end is None:
            end = self.memory_size

        dump = {}
        for addr in range(start, min(end, self.memory_size)):
            if self.memory[addr] != 0:
                dump[str(addr)] = self.memory[addr]

        return dump


def parse_memory_range(range_str: str) -> tuple:
    """Парсит строку диапазона памяти"""
    try:
        start, end = map(int, range_str.split('-'))
        return start, end
    except ValueError:
        raise ValueError(
            "Неверный формат диапазона. Используйте формат: start-end"
        )


def load_binary_file(filename: str) -> bytes:
    """Загружает бинарный файл"""
    try:
        with open(filename, 'rb') as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл {filename} не найден")


def save_memory_dump(filename: str, dump: Dict[str, int]):
    """Сохраняет дамп памяти в JSON файл"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(dump, f, indent=2, ensure_ascii=False)


def main():
    parser = argparse.ArgumentParser(
        description='Интерпретатор для УВМ (вариант 28)'
    )
    parser.add_argument('input', help='Входной бинарный файл')
    parser.add_argument('output', help='Выходной JSON файл с дампом памяти')
    parser.add_argument(
        '--memory-range', '-r', default='0-1000',
        help='Диапазон адресов для дампа памяти (например, 0-1000)'
    )

    args = parser.parse_args()

    try:
        start, end = parse_memory_range(args.memory_range)
    except ValueError as e:
        print(f"Ошибка: {e}")
        return 1

    try:
        binary_code = load_binary_file(args.input)
    except FileNotFoundError as e:
        print(f"Ошибка: {e}")
        return 1

    vm = VM(memory_size=max(end, 100000))

    try:
        instruction_count = vm.execute(binary_code)
        print("Программа успешно выполнена")
        print(f"Выполнено инструкций: {instruction_count}")
    except ValueError as e:
        print(f"Ошибка выполнения: {e}")
        return 1

    memory_dump = vm.dump_memory(start, end)
    save_memory_dump(args.output, memory_dump)

    print(f"Дамп памяти сохранен в: {args.output}")
    print(f"Непустых ячеек памяти: {len(memory_dump)}")

    return 0


if __name__ == '__main__':
    exit(main())
