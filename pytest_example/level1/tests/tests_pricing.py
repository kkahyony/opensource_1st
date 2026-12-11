# tests/test_pricing.py
from orderlab.pricing import subtotal


def test_subtotal_normal():
    # Arrange: 입력 / 환경 준비
    price = 10_000
    quantity = 2
    # Act: 테스트 대상 실행
    result = subtotal(price, quantity)
    # Assert: 기대 결과 검증
    assert result == 20_000
    # Assert: 기대 결과 검증
    assert result == 20_000