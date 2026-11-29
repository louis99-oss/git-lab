# git-lab

## Kolejkowanie na SQLite (`queues_on_sqlite`)

Logika z `queues_on_files`, ale prace są zapisywane w bazie SQLite
(`queue.db`, tabela `jobs`) zamiast w pliku CSV.
Każda praca ma status: `pending` → `in_progress` → `done`.

- `producer.py` - dodaje prace do kolejki (status `pending`),
- `consumer.py` - działa w pętli `while True`, co 5 s sprawdza bazę,
  pobiera pracę (`in_progress`), wykonuje ją 30 s i oznacza jako `done`,
- `queue_db.py` - wspólna logika; pobranie pracy odbywa się w transakcji
  `BEGIN IMMEDIATE`, więc kilku konsumerów nie weźmie tej samej pracy.

### Uruchomienie

```bash
python producer.py --count 100   # 100 prac na kolejkę
python consumer.py --name c1     # kilku konsumerów, każdy w osobnym terminalu
python consumer.py --name c2
python consumer.py --name c3
```

Podgląd stanu kolejki:

```bash
sqlite3 queue.db "SELECT status, COUNT(*) FROM jobs GROUP BY status"
```
