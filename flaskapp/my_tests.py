"""Unit-тесты. Запуск в папке flaskapp: python -m pytest -v my_tests.py"""
import hashlib
from io import BytesIO

import numpy as np
from PIL import Image

import picture
import some_app


def make_image(numbers):
    """Картинка, в которой каждая точка задана одним числом."""
    data = np.array(numbers, dtype=np.uint8)
    return Image.fromarray(np.stack([data, data, data], axis=2))


def get_numbers(image):
    """Обратное действие: числа из картинки."""
    return np.array(image)[:, :, 0].tolist()


def test_shift_clockwise():
    """Четыре части переходят на соседние места по часовой стрелке."""
    image = make_image([[1, 2], [3, 4]])
    assert get_numbers(picture.shift_parts(image)) == [[3, 1], [4, 2]]


def test_odd_size():
    """При нечетном размере последние строка и столбец отбрасываются."""
    image = make_image([[1, 2, 9], [3, 4, 9], [9, 9, 9]])
    assert get_numbers(picture.shift_parts(image)) == [[3, 1], [4, 2]]


def test_four_shifts():
    """После четырех сдвигов получается исходная картинка."""
    numbers = np.arange(48).reshape(6, 8).tolist()
    image = make_image(numbers)
    for i in range(4):
        image = picture.shift_parts(image)
    assert get_numbers(image) == numbers


def test_not_picture():
    """Файл, который не является картинкой, вызывает известную ошибку."""
    try:
        picture.load(BytesIO(b'text'))
    except picture.ERRORS:
        return
    assert False, 'ошибки не было'


def test_verify_hash():
    """Хеш в заголовке совпадает с хешем полученной страницы."""
    response = some_app.app.test_client().get('/verify')
    html = response.get_data(as_text=True)
    assert some_app.VERIFY_TOKEN in html
    text = some_app.normalize_html(html)
    right = hashlib.sha256(text.encode('utf-8')).hexdigest()
    assert response.headers['X-Verify-Hash'] == right
