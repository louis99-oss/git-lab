# git-lab

## API + kolejkowanie w RabbitMQ (`python_api_rabbit`)

Endpoint liczący osoby na zdjęciu z internetu (detektor HOG z OpenCV).

| Endpoint                   | Opis                                                    |
|----------------------------|---------------------------------------------------------|
| `POST /analyze_img_sync`   | analiza w samym endpoincie - zwraca `people_count`      |
| `POST /analyze_img`        | **producer**: zapisuje pracę w bazie i wrzuca ją na kolejkę, odpowiada od razu (`202`, `job_id`) |
| `GET /analyze_img/{id}`    | status pracy (`pending` / `in_progress` / `done` / `error`) i wynik |

- `detector.py` - pobranie zdjęcia i wykrywanie osób (HOG + NMS),
- `consumer.py` - osobny proces (można uruchomić n razy): bierze prace
  z kolejki, analizuje zdjęcie, zapisuje wynik do `jobs.db`, potem `ack`,
- `database.py` - tabela `jobs` (SQLAlchemy + SQLite),
- `rabbit.py`, `docker-compose.yml` - RabbitMQ,
- `load_test.py` - wysyła n równoczesnych requestów i mierzy czasy.

Body requestu: `{"url": "https://.../zdjecie.jpg"}`

### Wnioski z testu obciążeniowego

10 równoczesnych requestów do `/analyze_img_sync`: najszybsza odpowiedź
5,3 s, najwolniejsza 14,5 s (jedna analiza trwa ok. 0,8 s) - requesty
czekają na siebie, a przy 20-30 czasy rosną dalej. W wersji z kolejką
endpoint odpowiada od razu, a pracę dzielą między siebie consumery.

### Uruchomienie

```bash
pip install -r requirements.txt
docker compose up -d          # RabbitMQ, panel: http://localhost:8080
uvicorn main:app --reload
python consumer.py            # w osobnych terminalach, np. 3 razy
python load_test.py --count 30 --endpoint /analyze_img_sync
python load_test.py --count 30 --endpoint /analyze_img
```
