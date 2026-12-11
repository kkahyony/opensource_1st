import pytest

from orderlab.pricing import subtotal


def test_subtotal_normal():
    # Arrange: 입력 / 환경 준비
    price = 10_000
    quantity = 2
    # Act: 테스트 대상 실행
    result = subtotal(price, quantity)
    # Assert: 기대 결과 검증
    assert result == 20_000


def test_subtotal_zero():
    assert subtotal(0, 3) == 0


def test_subtotal_negative():
    with pytest.raises(ValueError):
        subtotal(-100, 2)
