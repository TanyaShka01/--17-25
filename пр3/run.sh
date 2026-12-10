#!/bin/bash
# Скрипт запуска УВМ (Linux/macOS)

echo "==================================="
echo "УВМ - Учебная Виртуальная Машина"
echo "Вариант 28"
echo "==================================="
echo ""

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "Ошибка: Python 3 не найден"
    exit 1
fi

echo "Выберите действие:"
echo "1. Запустить тесты"
echo "2. Ассемблировать программу"
echo "3. Выполнить бинарный файл"
echo "4. Полный цикл (ассемблирование + выполнение)"
echo ""

read -p "Ваш выбор (1-4): " choice

case $choice in
    1)
        echo ""
        echo "Запуск тестов..."
        python3 tests/test_all.py
        ;;
    2)
        read -p "Входной файл (.asm): " input
        read -p "Выходной файл (.bin): " output
        echo ""
        echo "Ассемблирование..."
        python3 -m src.assembler "$input" "$output" --test
        ;;
    3)
        read -p "Входной файл (.bin): " input
        read -p "Выходной файл (.json): " output
        echo ""
        echo "Выполнение..."
        python3 -m src.interpreter "$input" "$output" --memory-range 0-1000
        ;;
    4)
        read -p "Входной файл (.asm): " input
        basename="${input%.asm}"
        echo ""
        echo "Ассемблирование..."
        python3 -m src.assembler "$input" "${basename}.bin" --test
        echo ""
        echo "Выполнение..."
        python3 -m src.interpreter "${basename}.bin" "${basename}.json" \
            --memory-range 0-1000
        echo ""
        echo "Содержимое памяти:"
        cat "${basename}.json"
        ;;
    *)
        echo "Неверный выбор"
        exit 1
        ;;
esac

echo ""
