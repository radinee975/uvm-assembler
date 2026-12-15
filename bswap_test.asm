; Тест BSWAP: загружаем 0x12 в память по адресу 5, делаем BSWAP, сохраняем обратно
LOAD_CONST A, 0, 5
LOAD_CONST A, 0x12, 0
MEM_WRITE A, 0x12, 5
LOAD_CONST A, 5, 0
BSWAP A, 0, 5