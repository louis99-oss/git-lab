"""Tworzy użytkownika bezpośrednio w bazie (np. pierwszego administratora,
bo endpoint POST /users wymaga już zalogowanego admina).

Przykład:
    python create_user.py admin admin123 --admin
"""
import argparse

from auth import ROLE_ADMIN, hash_password
from database import Base, SessionLocal, engine
from models import User


def main() -> None:
    parser = argparse.ArgumentParser(description="Dodaje użytkownika")
    parser.add_argument("username")
    parser.add_argument("password")
    parser.add_argument("--admin", action="store_true",
                        help="nadaj rolę ROLE_ADMIN")
    args = parser.parse_args()

    Base.metadata.create_all(engine)
    roles = [ROLE_ADMIN] if args.admin else []
    with SessionLocal() as db:
        db.add(User(username=args.username,
                    hashed_password=hash_password(args.password),
                    roles=roles))
        db.commit()
    print(f"Dodano użytkownika {args.username} z rolami {roles}")


if __name__ == "__main__":
    main()
