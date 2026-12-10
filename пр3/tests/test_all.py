"""Тесты для УВМ (вариант 28)."""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.assembler import Assembler  # noqa: E402
from src.interpreter import VM  # noqa: E402

VECTOR_A = [1, 4, 7, 2, 5, 9, 0, 8, 3]
VECTOR_B = [9, 3, 6, 2, 1, 7, 5, 0, 4]
EXPECTED_C = [1, 3, 6, 2, 1, 7, 0, 0, 3]
ADDR_A = 100
ADDR_B = 200
ADDR_C = 300
EXPECTED_INSTRUCTIONS = [
    "LOAD_CONST 100 500",
    "LOAD_CONST 200 600",
    "MIN 500 0 700 600",
]


def check_equal(actual, expected, title):
    """Проверяет равенство и выводит понятное сообщение при ошибке."""
    assert actual == expected, (
        f"{title}: ожидалось {expected}, получено {actual}"
    )


def test_load_const():
    """Тест из спецификации: A=1, B=88, C=319."""
    binary = Assembler.encode_load_const(88, 319)
    check_equal(binary, bytes([0xC1, 0x02, 0xFC, 0x04, 0x00]), "байты")

    vm = VM()
    vm.execute(binary)
    check_equal(vm.memory[319], 88, "memory[319]")


def test_read():
    """Тест из спецификации: A=2, B=127, C=636."""
    binary = Assembler.encode_read(127, 636)
    expected = bytes([0xFA, 0x03, 0x00, 0xF8, 0x04, 0x00])
    check_equal(binary, expected, "байты")

    vm = VM()
    vm.memory[127] = 500
    vm.memory[500] = 42
    vm.execute(binary)
    check_equal(vm.memory[636], 42, "memory[636]")


def test_write():
    """Тест из спецификации: A=3, B=711, C=243."""
    binary = Assembler.encode_write(711, 243)
    expected = bytes([0x3B, 0x16, 0x00, 0xE6, 0x01, 0x00])
    check_equal(binary, expected, "байты")

    vm = VM()
    vm.memory[711] = 100
    vm.memory[243] = 800
    vm.execute(binary)
    check_equal(vm.memory[800], 100, "memory[800]")


def test_min():
    """Тест из спецификации: A=6, B=911, C=990, D=485, E=490."""
    binary = Assembler.encode_min(911, 990, 485, 490)
    expected = bytes(
        [0x7E, 0x1C, 0x00, 0xBC, 0x87, 0xF2, 0x00, 0x40, 0x3D, 0x00, 0x00]
    )
    check_equal(binary, expected, "байты")

    vm = VM()
    vm.memory[490] = 15
    vm.memory[911 + 990] = 25
    vm.execute(binary)
    check_equal(vm.memory[485], 15, "memory[485]")


def test_min_vectors():
    """Поэлементное применение min() к двум векторам длины 9."""
    program = []
    for i, val in enumerate(VECTOR_A):
        program.append(f"LOAD_CONST {val} {ADDR_A + i}")
    for i, val in enumerate(VECTOR_B):
        program.append(f"LOAD_CONST {val} {ADDR_B + i}")
    for i in range(len(VECTOR_A)):
        program.append(f"MIN {ADDR_A} {i} {ADDR_C + i} {ADDR_B + i}")

    vm = VM()
    vm.execute(Assembler.assemble('\n'.join(program)))

    result = vm.memory[ADDR_C:ADDR_C + len(EXPECTED_C)]
    check_equal(result, EXPECTED_C, "вектор C")


def test_assembler_disassembler():
    """Тест ассемблера и дизассемблера."""
    source = """
    # Тестовая программа
    LOAD_CONST 100 500
    LOAD_CONST 200 600
    MIN 500 0 700 600
    """
    binary = Assembler.assemble(source)

    offset = 0
    instructions = []
    while offset < len(binary):
        instr, size = Assembler.disassemble_instruction(binary, offset)
        instructions.append(instr)
        offset += size

    check_equal(instructions, EXPECTED_INSTRUCTIONS, "инструкции")


def test_out_of_range():
    """Слишком большая константа должна вызывать ошибку."""
    try:
        Assembler.encode_load_const(1 << 15, 0)
    except ValueError:
        return
    raise AssertionError("ожидалось ValueError")


def run_all_tests():
    """Запускает все тесты и возвращает True, если все прошли."""
    tests = [
        test_load_const,
        test_read,
        test_write,
        test_min,
        test_min_vectors,
        test_assembler_disassembler,
        test_out_of_range,
    ]
    failed = 0

    for test in tests:
        try:
            test()
            print(f"✓ {test.__name__} пройден")
        except Exception as e:
            print(f"✗ {test.__name__} провален: {e}")
            failed += 1

    print(f"Результаты: {len(tests) - failed} пройдено, {failed} провалено")
    return failed == 0


if __name__ == '__main__':
    sys.exit(0 if run_all_tests() else 1)
