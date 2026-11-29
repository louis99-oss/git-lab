# git-lab

## Endpointy CRUD + testy integracyjne (`python_api_crud_with_integration_tests`)

API z `python_api_sqlite` rozszerzone o pełny CRUD dla każdego zasobu
(`movies`, `links`, `ratings`, `tags`) - 16 nowych endpointów:

| Metoda   | Endpoint                 | Opis                         | Status   |
|----------|--------------------------|------------------------------|----------|
| `GET`    | `/<zasób>`               | lista                        | 200      |
| `GET`    | `/<zasób>/{id}`          | jeden element                | 200/404  |
| `POST`   | `/<zasób>`               | dodanie elementu             | 201      |
| `PUT`    | `/<zasób>/{id}`          | aktualizacja elementu        | 200/404  |
| `DELETE` | `/<zasób>/{id}`          | usunięcie elementu           | 204/404  |

Dla `links` identyfikatorem jest `movie_id`. Linki, oceny i tagi można
dodać tylko do istniejącego filmu (inaczej 404).

### Testy integracyjne

`tests/` - po kilka testów na każdy endpoint (TestClient + pytest).
Fixtury w `tests/conftest.py` tworzą dla każdego testu świeżą bazę SQLite
w pamięci z małym zestawem danych i podmieniają w aplikacji `get_db`,
więc testy nie ruszają `movies.db`.

### Uruchomienie

```bash
pip install -r requirements.txt
python load_data.py          # jednorazowo - tworzy i wypełnia movies.db
uvicorn main:app --reload
pytest -v
```
