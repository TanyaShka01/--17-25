"""Интерпретатор для УВМ: выполняет бинарный код и создает дамп памяти."""

import argparse
import json
import sys
from typing import Dict, Optional, Tuple

from .assembler import (
    Assembler, OP_LOAD_CONST, OP_MIN, OP_READ, OP_WRITE
)

DEFAULT_MEMORY_SIZE = 100000
DEFAULT_RANGE = '0-1000'


class VM:
    """Виртуальная машина для выполнения бинарного кода."""

    def __init__(self, memory_size: int = DEFAULT_MEMORY_SIZE):
        """Инициализация памяти УВМ."""
        self.memory = [0] * memory_size
        self.memory_size = memory_size

    def load_const(self, const: int, addr: int) -> None:
        """Загружает константу в память по адресу."""
        self._check_address(addr)
        self.memory[addr] = const

    def read_memory(self, addr_ptr: int, addr_result: int) -> None:
        """Читает значение из памяти по адресу, хранящемуся в addr_ptr."""
        self._check_address(addr_ptr)
        target_addr = self.memory[addr_ptr]
        self._check_address(target_addr)
        self._check_address(addr_result)
        self.memory[addr_result] = self.memory[target_addr]

    def write_memory(self, addr_src: int, addr_ptr: int) -> None:
        """Записывает значение из addr_src по адресу из addr_ptr."""
        self._check_address(addr_src)
        self._check_address(addr_ptr)
        target_addr = self.memory[addr_ptr]
        self._check_address(target_addr)
        self.memory[target_addr] = self.memory[addr_src]

    def min_operation(
        self, addr1: int, offset: int, addr_result: int, addr2: int
    ) -> None:
        """Выполняет min().

        Первый операнд: memory[addr2]
        Второй операнд: memory[addr1 + offset]
        Результат: memory[addr_result]
        """
        addr1_offset = addr1 + offset
        for addr in (addr1, addr2, addr1_offset, addr_result):
            self._check_address(addr)

        val1 = self.memory[addr2]
        val2 = self.memory[addr1_offset]
        self.memory[addr_result] = min(val1, val2)

    def _check_address(self, addr: int) -> None:
        """Проверяет корректность адреса."""
        if addr >= self.memory_size:
            raise ValueError(f"Адрес {addr} вне диапазона памяти")

    def execute(self, binary_code: bytes) -> int:
        """Выполняет бинарный код, возвращает число инструкций."""
        handlers = {
            OP_LOAD_CONST: self.load_const,
            OP_READ: self.read_memory,
            OP_WRITE: self.write_memory,
            OP_MIN: self.min_operation,
        }
        offset = 0
        instruction_count = 0

        while offset < len(binary_code):
            spec, args = Assembler.decode(binary_code, offset)
            handlers[spec.opcode](*args)
            offset += spec.size
            instruction_count += 1

        return instruction_count

    def dump_memory(
        self, start: int = 0, end: Optional[int] = None
    ) -> Dict[str, int]:
        """Создает дамп непустых ячеек памяти в виде словаря."""
        if end is None:
            end = self.memory_size

        return {
            str(addr): self.memory[addr]
            for addr in range(start, min(end, self.memory_size))
            if self.memory[addr] != 0
        }


def parse_memory_range(range_str: str) -> Tuple[int, int]:
    """Парсит строку диапазона памяти вида start-end."""
    try:
        start, end = map(int, range_str.split('-'))
    except ValueError:
        raise ValueError(
            "Неверный формат диапазона. Используйте формат: start-end"
        )
    return start, end


def load_binary_file(filename: str) -> bytes:
    """Загружает бинарный файл."""
    try:
        with open(filename, 'rb') as f:
            return f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл {filename} не найден")


def save_memory_dump(filename: str, dump: Dict[str, int]) -> None:
    """Сохраняет дамп памяти в JSON файл."""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(dump, f, indent=2, ensure_ascii=False)


def build_parser() -> argparse.ArgumentParser:
    """Создает разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        description='Интерпретатор для УВМ (вариант 28)'
    )
    parser.add_argument('input', help='Входной бинарный файл')
    parser.add_argument('output', help='Выходной JSON файл с дампом памяти')
    parser.add_argument(
        '--memory-range', '-r', default=DEFAULT_RANGE,
        help='Диапазон адресов для дампа памяти (например, 0-1000)'
    )
    return parser


def run(args: argparse.Namespace) -> None:
    """Выполняет программу и сохраняет дамп памяти."""
    start, end = parse_memory_range(args.memory_range)
    binary_code = load_binary_file(args.input)

    vm = VM(memory_size=max(end, DEFAULT_MEMORY_SIZE))
    instruction_count = vm.execute(binary_code)
    print("Программа успешно выполнена")
    print(f"Выполнено инструкций: {instruction_count}")

    memory_dump = vm.dump_memory(start, end)
    save_memory_dump(args.output, memory_dump)
    print(f"Дамп памяти сохранен в: {args.output}")
    print(f"Непустых ячеек памяти: {len(memory_dump)}")


def main() -> int:
    """Точка входа: выполняет бинарный файл."""
    try:
        run(build_parser().parse_args())
    except (ValueError, FileNotFoundError) as e:
        print(f"Ошибка: {e}")
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
