# git-lab

## Kolejkowanie w RabbitMQ (`queues_on_rabbit`)

Logika z `queues_on_files`, ale prace trafiają do kolejki `calls` w RabbitMQ.
Status pracy wynika z tego, gdzie jest wiadomość:

| status        | w RabbitMQ                                         |
|---------------|----------------------------------------------------|
| `pending`     | wiadomość czeka w kolejce (*Ready*)                |
| `in_progress` | konsumer ją pobrał, ale nie potwierdził (*Unacked*) |
| `done`        | konsumer wysłał `ack`, wiadomość znika z kolejki    |

- `producer.py` - wysyła prace do kolejki,
- `consumer.py` - działa w pętli `while True`, co 5 s sprawdza kolejkę
  (`basic_get`), wykonuje pracę 30 s i potwierdza ją (`ack`),
- `queue_rabbit.py` - połączenie z Rabbitem i deklaracja kolejki.

### Uruchomienie

```bash
docker compose up -d             # Rabbit; panel: http://localhost:8080 (guest/guest)
pip install -r requirements.txt
python producer.py --count 100   # 100 prac na kolejkę
python consumer.py --name c1     # kilku konsumerów, każdy w osobnym terminalu
python consumer.py --name c2
python consumer.py --name c3
```
