# git-lab

## Uwierzytelnianie JWT i autoryzacja (`python_api_jwt`)

API z `python_api_crud_with_integration_tests` zabezpieczone tokenami JWT.

- `POST /login` - przyjmuje `username` i `password`, sprawdza użytkownika
  w tabeli `users` (hasło hashowane bcryptem) i zwraca token JWT
  (`sub`, `user_id`, `roles`, `iat`, `exp` - ważny 60 min),
- **wszystkie pozostałe endpointy** wymagają nagłówka
  `Authorization: Bearer <token>`; sprawdzany jest podpis i ważność
  tokena (brak/zły/wygasły token → 401),
- `POST /users` - dodaje użytkownika; tylko dla roli `ROLE_ADMIN` (→ 403),
- `GET /user_details` - zwraca dane użytkownika z payloadu tokena.

Pliki: `auth.py` (bcrypt + JWT + zależności `get_current_user`,
`require_admin`), model `User` w `models.py`, `create_user.py`
(pierwszy admin - bo `POST /users` wymaga już admina).

Klucz do podpisywania tokenów czytany jest ze zmiennej środowiskowej
`SECRET_KEY` (w kodzie jest tylko wartość deweloperska).

### Uruchomienie

```bash
pip install -r requirements.txt
python load_data.py                           # tworzy i wypełnia movies.db
python create_user.py admin admin123 --admin  # pierwszy administrator
uvicorn main:app --reload
pytest -v                                     # testy integracyjne
```

Logowanie:

```bash
curl -X POST http://127.0.0.1:8000/login \
     -H 'Content-Type: application/json' \
     -d '{"username": "admin", "password": "admin123"}'
curl http://127.0.0.1:8000/movies -H 'Authorization: Bearer <token>'
```
