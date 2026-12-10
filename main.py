from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from num2words import num2words
from decimal import Decimal, InvalidOperation

app = FastAPI(title="Лабораторная работа №3 - Вариант 4")

class NumberInput(BaseModel):
    number_string: str

def number_to_words_russian(number_str: str) -> str:
    try:
        # Заменяем запятую на точку, если пользователь ввел так
        number_str = number_str.replace(',', '.')
        # Используем Decimal для точности
        val = Decimal(number_str)
    except InvalidOperation:
        raise ValueError("Некорректный формат числа")

    # Обработка знака
    sign = ""
    if val < 0:
        sign = "минус "
        val = abs(val)

    # Разделяем на целую и дробную части
    integer_part = int(val)
    # Получаем дробную часть как строку
    fractional_part_str = str(val).split('.')[1] if '.' in str(val) else "0"
    
    # Переводим целую часть
    integer_words = num2words(integer_part, lang='ru')
    
    # Определяем правильное окончание для слова "целых"
    # 1 - целая, 2-4 - целых, 5-20 - целых, 21 - целая и т.д.
    last_two_digits = integer_part % 100
    last_digit = integer_part % 10
    if 11 <= last_two_digits <= 19:
        integer_word = "целых"
    elif last_digit == 1:
        integer_word = "целая"
    else:
        integer_word = "целых"

    result = f"{sign}{integer_words} {integer_word}"

    # Если есть дробная часть и она не равна нулю
    if fractional_part_str != "0" and val != integer_part:
        fractional_int = int(fractional_part_str)
        fractional_words = num2words(fractional_int, lang='ru')
        
        # Определяем разряд (десятые, сотые, тысячные и т.д.)
        length = len(fractional_part_str)
        if length == 1:
            # Десятые (1/10)
            frac_word = "десятая" if fractional_int % 10 == 1 and fractional_int != 11 else "десятых"
        elif length == 2:
            # Сотые (1/100)
            frac_word = "сотая" if fractional_int % 10 == 1 and fractional_int != 11 else "сотых"
        elif length == 3:
            # Тысячные (1/1000)
            frac_word = "тысячная" if fractional_int % 10 == 1 and fractional_int != 11 else "тысячных"
        else:
            frac_word = "дробных" # fallback
            
        result += f" {fractional_words} {frac_word}"

    return result

@app.post("/convert")
async def convert_number(data: NumberInput):
    try:
        # 1. Сервер принимает строку и обрабатывает
        words = number_to_words_russian(data.number_string)
        
        # 2. Сервер выводит на экран (в консоль сервера)
        print(f"Получено число: {data.number_string} -> Прописью: {words}")
        
        # 3. Сервер отправляет строку клиенту
        return {"original": data.number_string, "text_result": words}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)