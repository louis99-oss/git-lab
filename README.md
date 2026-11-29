# git-lab

## Kolejkowanie na plikach (`queues_on_files`)

Kolejka prac (np. rozmów na infolinii) zapisywana w pliku `queue.csv`.
Każda praca ma status: `pending` → `in_progress` → `done`.

- `producer.py` - dodaje prace do kolejki (status `pending`),
- `consumer.py` - działa w pętli `while True`, co 5 s sprawdza plik,
  pobiera pracę (`in_progress`), wykonuje ją 30 s i oznacza jako `done`,
- `queue_file.py` - wspólna logika; dostęp do pliku chroni blokada
  `fcntl.flock`, więc kilku konsumerów nie weźmie tej samej pracy.

### Uruchomienie

```bash
python producer.py --count 100   # 100 prac na kolejkę
python consumer.py --name c1     # kilku konsumerów, każdy w osobnym terminalu
python consumer.py --name c2
python consumer.py --name c3
```
