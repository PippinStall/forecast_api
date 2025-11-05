def test_web_index_page_loads(client):
    """Проверяет, что главная страница загружается и содержит форму."""
    response = client.get("/")
    assert response.status_code == 200
    assert "<form" in response.text
    assert "Показать прогноз" in response.text

def test_web_forecast_button_triggers_request(monkeypatch, client):
    """Проверяет, что форма делает запрос только по кнопке (через JS)."""
    # На старте данных нет
    response = client.get("/")
    assert "Температура" not in response.text
