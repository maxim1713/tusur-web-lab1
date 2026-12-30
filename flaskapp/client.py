"""Проверка запущенного приложения. При ошибке код завершения равен 1."""
import numpy as np
import requests
from PIL import Image

import picture

URL = 'http://127.0.0.1:5000/'

# страница с формой открывается
r = requests.get(URL)
print('Форма:', r.status_code)
assert r.status_code == 200 and '<form' in r.text

# капча приходит в виде картинки
r = requests.get(URL + 'captcha.png')
print('Капча:', r.status_code, r.headers['Content-Type'])
assert r.status_code == 200 and r.headers['Content-Type'] == 'image/png'

# форма без капчи и ключа не обрабатывается
r = requests.post(URL, data={'answer': '12345'})
print('Отправка без капчи: новая картинка создана -', 'Новая картинка' in r.text)
assert 'Новая картинка' not in r.text

# части 1 2 / 3 4 после сдвига стоят в порядке 3 1 / 4 2
data = np.repeat(np.array([[1, 2], [3, 4]], dtype=np.uint8)[:, :, None], 3, 2)
new = np.array(picture.shift_parts(Image.fromarray(data)))[:, :, 0].tolist()
print('Сдвиг [[1, 2], [3, 4]]:', new)
assert new == [[3, 1], [4, 2]]
print('Все проверки пройдены')
