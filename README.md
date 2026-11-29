# git-lab

## API - wstęp (`python_api`)

API w FastAPI zwracające dane o filmach z plików CSV (`data/`).

| Endpoint   | Zwraca                                  |
|------------|-----------------------------------------|
| `/`        | `{"hello": "world"}`                    |
| `/movies`  | lista filmów (`movies.csv`)             |
| `/links`   | linki do IMDb/TMDb (`links.csv`)        |
| `/ratings` | oceny (`ratings.csv`)                   |
| `/tags`    | tagi (`tags.csv`)                       |

Każdy wiersz pliku zamieniany jest na obiekt klasy z `models.py`
(`Movie`, `Link`, `Rating`, `Tag`) i serializowany przez `__dict__`.

### Uruchomienie

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Potem w przeglądarce: http://127.0.0.1:8000/movies
(dokumentacja: http://127.0.0.1:8000/docs).
