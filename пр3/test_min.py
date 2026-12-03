import pytest
from src.vm import VM


def test_min_basic():
    vm = VM()
    vm.data_mem[10] = 42
    vm.data_mem[20] = 5
    vm.data_mem[8] = 17
    vm.program_mem = [{'A': 6, 'B': 20, 'C': 3, 'D': 30, 'E': 10}]
    vm.run()
    assert vm.data_mem[30] == 17


def test_min_vectors():
    vm = VM()
    vm.data_mem[0] = 100
    vm.data_mem[1] = 200
    for i in range(9):
        vm.data_mem[100 + i] = [1, 4, 7, 2, 5, 9, 0, 8, 3][i]
        vm.data_mem[200 + i] = [9, 3, 6, 2, 1, 7, 5, 0, 4][i]
    vm.program_mem = []
    for i in range(9):
        vm.program_mem.append({'A': 6, 'B': 0, 'C': i, 'D': 200 + i, 'E': 100 + i})
    vm.run()
    assert vm.data_mem[200:209] == [1, 3, 6, 2, 1, 7, 0, 0, 3]