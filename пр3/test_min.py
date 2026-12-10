from vm import VM

OP_MIN = 6
VECTOR_A = [1, 4, 7, 2, 5, 9, 0, 8, 3]
VECTOR_B = [9, 3, 6, 2, 1, 7, 5, 0, 4]
EXPECTED_MIN = [1, 3, 6, 2, 1, 7, 0, 0, 3]
ADDR_A = 100
ADDR_B = 200
ADDR_RESULT = 300


def test_min_basic():
    vm = VM()
    vm.data_mem[10] = 42
    vm.data_mem[23] = 17
    vm.program_mem = [{'A': OP_MIN, 'B': 20, 'C': 3, 'D': 30, 'E': 10}]
    vm.run()
    expected = 17
    assert vm.data_mem[30] == expected


def test_min_vectors():
    vm = VM()
    for i, (a, b) in enumerate(zip(VECTOR_A, VECTOR_B)):
        vm.data_mem[ADDR_A + i] = a
        vm.data_mem[ADDR_B + i] = b
    vm.program_mem = [
        {'A': OP_MIN, 'B': ADDR_A, 'C': i,
         'D': ADDR_RESULT + i, 'E': ADDR_B + i}
        for i in range(len(VECTOR_A))
    ]
    vm.run()
    result = vm.data_mem[ADDR_RESULT:ADDR_RESULT + len(VECTOR_A)]
    assert result == EXPECTED_MIN
