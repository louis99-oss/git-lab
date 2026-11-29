# git-lab
## Modularyzacja, importy (`python_modularization`)

**Zadanie 1** - pakiet `magazine` (`Product`, `Order`, `utils`) i `main.py`,
który importuje tylko moduł `Product`.

**Zadanie 2** - klasy z zajęć OOP (branch `python_oop`) wydzielone do
osobnych plików w pakiecie `oop/` (po jednej klasie na moduł):
`student`, `library`, `employee`, `book`, `order`, `property`, `house`,
`flat`, `brewery`.

- wewnątrz pakietu - importy zależne (relatywne), np.
  `from .property import Property` w `house.py`,
- w pliku uruchomieniowym `oop_main.py` - importy niezależne (absolutne),
  np. `from oop.house import House`.

```bash
pip install -r requirements.txt
python oop_main.py
python oop_main.py --breweries --city Berlin
```
