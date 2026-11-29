# git-lab

## API z SQLite i SQLAlchemy (`python_api_sqlite`)

API z `python_api` przepięte z plików CSV na bazę SQLite (`movies.db`)
obsługiwaną przez SQLAlchemy.

- `database.py` - silnik, sesja i zależność `get_db` dla FastAPI,
- `models.py` - tabele `movies`, `links`, `ratings`, `tags`,
- `schemas.py` - schematy Pydantic (jak dane wyglądają w JSON-ie),
- `load_data.py` - tworzy schemat bazy i ładuje dane z `data/*.csv`,
- `main.py` - endpointy `/movies`, `/links`, `/ratings`, `/tags`.

### Uruchomienie

```bash
pip install -r requirements.txt
python load_data.py          # jednorazowo - tworzy i wypełnia movies.db
uvicorn main:app --reload
```
