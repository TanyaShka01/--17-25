.PHONY: help test assemble run clean all

PYTHON := python3
SRC_DIR := src
TEST_DIR := tests
EXAMPLES_DIR := examples

help:
	@echo "УВМ - Учебная Виртуальная Машина (Вариант 28)"
	@echo ""
	@echo "Доступные команды:"
	@echo "  make test          - Запустить все тесты"
	@echo "  make assemble      - Ассемблировать программу"
	@echo "  make run           - Выполнить бинарный файл"
	@echo "  make all           - Полный цикл (ассемблирование + выполнение)"
	@echo "  make clean         - Очистить сгенерированные файлы"
	@echo ""

test:
	@echo "Запуск тестов..."
	$(PYTHON) $(TEST_DIR)/test_all.py

assemble:
	@if [ -z "$(INPUT)" ] || [ -z "$(OUTPUT)" ]; then \
		echo "Использование: make assemble INPUT=file.asm OUTPUT=file.bin"; \
		exit 1; \
	fi
	@echo "Ассемблирование $(INPUT) -> $(OUTPUT)..."
	$(PYTHON) -m $(SRC_DIR).assembler $(INPUT) $(OUTPUT) --test

run:
	@if [ -z "$(INPUT)" ] || [ -z "$(OUTPUT)" ]; then \
		echo "Использование: make run INPUT=file.bin OUTPUT=file.json"; \
		exit 1; \
	fi
	@echo "Выполнение $(INPUT) -> $(OUTPUT)..."
	$(PYTHON) -m $(SRC_DIR).interpreter $(INPUT) $(OUTPUT) \
		--memory-range $(RANGE)

all:
	@if [ -z "$(INPUT)" ]; then \
		echo "Использование: make all INPUT=file.asm"; \
		exit 1; \
	fi
	@basename=$$(basename $(INPUT) .asm); \
	echo "Ассемблирование..."; \
	$(PYTHON) -m $(SRC_DIR).assembler $(INPUT) $$basename.bin --test; \
	echo ""; \
	echo "Выполнение..."; \
	$(PYTHON) -m $(SRC_DIR).interpreter $$basename.bin $$basename.json \
		--memory-range 0-1000; \
	echo ""; \
	echo "Содержимое памяти:"; \
	cat $$basename.json

clean:
	@echo "Очистка сгенерированных файлов..."
	find . -type f -name "*.bin" -delete
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@echo "Готово"

# Переменная для диапазона памяти (по умолчанию)
RANGE ?= 0-1000
