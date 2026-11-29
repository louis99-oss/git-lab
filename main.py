"""API (FastAPI + SQLAlchemy) z pełnym CRUD-em dla filmów, linków,
ocen i tagów, zabezpieczone tokenami JWT.

Uruchomienie:
    python load_data.py                          # tworzy i wypełnia movies.db
    python create_user.py admin admin123 --admin # pierwszy administrator
    uvicorn main:app --reload
"""
from fastapi import (
    APIRouter,
    Depends,
    FastAPI,
    HTTPException,
    Response,
    status,
)
from sqlalchemy import select
from sqlalchemy.orm import Session

from auth import (
    create_token,
    get_current_user,
    hash_password,
    require_admin,
    unauthorized,
    verify_password,
)
from database import get_db
from models import Link, Movie, Rating, Tag, User
from schemas import (
    LinkIn,
    LinkOut,
    LinkUpdate,
    LoginIn,
    MovieIn,
    MovieOut,
    RatingIn,
    RatingOut,
    TagIn,
    TagOut,
    TokenOut,
    UserIn,
    UserOut,
)

app = FastAPI()
# wszystkie endpointy z tego routera wymagają poprawnego tokena JWT
router = APIRouter(dependencies=[Depends(get_current_user)])


def get_or_404(db: Session, model, item_id: int):
    item = db.get(model, item_id)
    if item is None:
        raise HTTPException(status_code=404,
                            detail=f"{model.__name__} {item_id} not found")
    return item


def check_movie_exists(db: Session, movie_id: int) -> None:
    get_or_404(db, Movie, movie_id)


def save(db: Session, item):
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def delete(db: Session, item) -> Response:
    db.delete(item)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/")
def hello() -> dict:
    return {"hello": "world"}


# ---------- movies ----------

@router.get("/movies", response_model=list[MovieOut])
def get_movies(db: Session = Depends(get_db)):
    return db.scalars(select(Movie)).all()


@router.get("/movies/{movie_id}", response_model=MovieOut)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Movie, movie_id)


@router.post("/movies", response_model=MovieOut,
             status_code=status.HTTP_201_CREATED)
def create_movie(data: MovieIn, db: Session = Depends(get_db)):
    return save(db, Movie(**data.model_dump()))


@router.put("/movies/{movie_id}", response_model=MovieOut)
def update_movie(movie_id: int, data: MovieIn,
                 db: Session = Depends(get_db)):
    movie = get_or_404(db, Movie, movie_id)
    movie.title = data.title
    movie.genres = data.genres
    return save(db, movie)


@router.delete("/movies/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(movie_id: int, db: Session = Depends(get_db)):
    return delete(db, get_or_404(db, Movie, movie_id))


# ---------- links (kluczem jest movie_id) ----------

@router.get("/links", response_model=list[LinkOut])
def get_links(db: Session = Depends(get_db)):
    return db.scalars(select(Link)).all()


@router.get("/links/{movie_id}", response_model=LinkOut)
def get_link(movie_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Link, movie_id)


@router.post("/links", response_model=LinkOut,
             status_code=status.HTTP_201_CREATED)
def create_link(data: LinkIn, db: Session = Depends(get_db)):
    check_movie_exists(db, data.movie_id)
    if db.get(Link, data.movie_id) is not None:
        raise HTTPException(status_code=409,
                            detail=f"Link {data.movie_id} already exists")
    return save(db, Link(**data.model_dump()))


@router.put("/links/{movie_id}", response_model=LinkOut)
def update_link(movie_id: int, data: LinkUpdate,
                db: Session = Depends(get_db)):
    link = get_or_404(db, Link, movie_id)
    link.imdb_id = data.imdb_id
    link.tmdb_id = data.tmdb_id
    return save(db, link)


@router.delete("/links/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(movie_id: int, db: Session = Depends(get_db)):
    return delete(db, get_or_404(db, Link, movie_id))


# ---------- ratings ----------

@router.get("/ratings", response_model=list[RatingOut])
def get_ratings(db: Session = Depends(get_db)):
    return db.scalars(select(Rating)).all()


@router.get("/ratings/{rating_id}", response_model=RatingOut)
def get_rating(rating_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Rating, rating_id)


@router.post("/ratings", response_model=RatingOut,
             status_code=status.HTTP_201_CREATED)
def create_rating(data: RatingIn, db: Session = Depends(get_db)):
    check_movie_exists(db, data.movie_id)
    return save(db, Rating(**data.model_dump()))


@router.put("/ratings/{rating_id}", response_model=RatingOut)
def update_rating(rating_id: int, data: RatingIn,
                  db: Session = Depends(get_db)):
    rating = get_or_404(db, Rating, rating_id)
    check_movie_exists(db, data.movie_id)
    for field, value in data.model_dump().items():
        setattr(rating, field, value)
    return save(db, rating)


@router.delete("/ratings/{rating_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_rating(rating_id: int, db: Session = Depends(get_db)):
    return delete(db, get_or_404(db, Rating, rating_id))


# ---------- tags ----------

@router.get("/tags", response_model=list[TagOut])
def get_tags(db: Session = Depends(get_db)):
    return db.scalars(select(Tag)).all()


@router.get("/tags/{tag_id}", response_model=TagOut)
def get_tag(tag_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Tag, tag_id)


@router.post("/tags", response_model=TagOut,
             status_code=status.HTTP_201_CREATED)
def create_tag(data: TagIn, db: Session = Depends(get_db)):
    check_movie_exists(db, data.movie_id)
    return save(db, Tag(**data.model_dump()))


@router.put("/tags/{tag_id}", response_model=TagOut)
def update_tag(tag_id: int, data: TagIn, db: Session = Depends(get_db)):
    tag = get_or_404(db, Tag, tag_id)
    check_movie_exists(db, data.movie_id)
    for field, value in data.model_dump().items():
        setattr(tag, field, value)
    return save(db, tag)


@router.delete("/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(tag_id: int, db: Session = Depends(get_db)):
    return delete(db, get_or_404(db, Tag, tag_id))


# ---------- użytkownicy i uwierzytelnianie ----------

@app.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalars(
        select(User).where(User.username == data.username)
    ).first()
    # ten sam komunikat dla złego loginu i hasła - nie zdradzamy,
    # które konta istnieją
    if user is None or not verify_password(data.password,
                                           user.hashed_password):
        raise unauthorized("Invalid credentials")
    return TokenOut(access_token=create_token(user.id, user.username,
                                              user.roles))


@app.post("/users", response_model=UserOut,
          status_code=status.HTTP_201_CREATED,
          dependencies=[Depends(require_admin)])
def create_user(data: UserIn, db: Session = Depends(get_db)):
    exists = db.scalars(
        select(User).where(User.username == data.username)
    ).first()
    if exists is not None:
        raise HTTPException(status_code=409,
                            detail=f"User {data.username} already exists")
    user = User(username=data.username,
                hashed_password=hash_password(data.password),
                roles=data.roles)
    return save(db, user)


@router.get("/user_details")
def user_details(user: dict = Depends(get_current_user)) -> dict:
    """Zwraca dane użytkownika z payloadu tokena."""
    return user


app.include_router(router)
