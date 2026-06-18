from typing import List
from sqlalchemy import create_engine, ForeignKey, String, Integer, select, func, desc
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, Session

# 1. Создаем файл project.py (этот файл).

# 2. Настройка подключения к базе данных SQLite с включенным логированием (echo=True)
engine = create_engine("sqlite:///library.db", echo=True)

# 3. Вывод объекта engine
print("\n=== Объект engine ===")
print(engine)
print("=======================\n")

# 4. Описание моделей
class Base(DeclarativeBase):
    pass

class Author(Base):
    __tablename__ = "authors"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    birth_year: Mapped[int] = mapped_column(Integer)
    
    # Настройка связи: один автор может иметь много книг
    books: Mapped[List["Book"]] = relationship(back_populates="author", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Author(id={self.id}, name='{self.name}', birth_year={self.birth_year})>"

class Book(Base):
    __tablename__ = "books"
    
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    year: Mapped[int] = mapped_column(Integer)
    author_id: Mapped[int] = mapped_column(ForeignKey("authors.id"))
    
    # Настройка связи: книга принадлежит одному автору
    author: Mapped["Author"] = relationship(back_populates="books")

    def __repr__(self) -> str:
        return f"<Book(id={self.id}, title='{self.title}', year={self.year})>"

# 5. Создание таблиц в базе данных
Base.metadata.create_all(engine)

# 6. Работа с сессией
with Session(engine) as session:
    # --- Добавление данных (3 автора и 5 книг) ---
    # Предварительно очищаем таблицы для чистоты эксперимента (необязательно, но полезно при повторном запуске)
    session.query(Book).delete()
    session.query(Author).delete()
    session.commit()

    author1 = Author(name="Рэй Брэдбери", birth_year=1920)
    author2 = Author(name="Джордж Оруэлл", birth_year=1903)
    author3 = Author(name="Айзек Азимов", birth_year=1920)
    
    book1 = Book(title="451 градус по Фаренгейту", year=1953, author=author1)
    book2 = Book(title="Марсианские хроники", year=1950, author=author1)
    book3 = Book(title="1984", year=1949, author=author2)
    book4 = Book(title="Скотный двор", year=1945, author=author2)
    book5 = Book(title="Основание", year=1951, author=author3)
    
    session.add_all([author1, author2, author3, book1, book2, book3, book4, book5])
    session.commit()
    print("\n--- Данные успешно добавлены ---\n")

    # --- Вывод имен всех авторов ---
    print("\n=== Имена всех авторов ===")
    authors = session.scalars(select(Author)).all()
    for author in authors:
        print(author.name)

    # --- Изменение имени одного из авторов ---
    print("\n=== Изменение имени автора ===")
    author_to_update = session.scalars(select(Author).where(Author.name == "Джордж Оруэлл")).first()
    if author_to_update:
        author_to_update.name = "Эрик Артур Блэр (Джордж Оруэлл)"
        session.commit()
        print(f"Имя автора изменено на: {author_to_update.name}")

    # --- Удаление одной книги ---
    print("\n=== Удаление книги ===")
    book_to_delete = session.scalars(select(Book).where(Book.title == "Скотный двор")).first()
    if book_to_delete:
        session.delete(book_to_delete)
        session.commit()
        print(f"Книга '{book_to_delete.title}' успешно удалена")

    # --- Выборка: все книги, отсортированные по году (от новых к старым, DESC) ---
    print("\n=== Книги от новых к старым ===")
    books_desc = session.scalars(select(Book).order_by(desc(Book.year))).all()
    for book in books_desc:
        print(f"'{book.title}' - {book.year} год")

    # --- Выборка: книги, изданные строго после 1950 года ---
    print("\n=== Книги, изданные строго после 1950 года ===")
    books_after_1950 = session.scalars(select(Book).where(Book.year > 1950)).all()
    for book in books_after_1950:
        print(f"'{book.title}' - {book.year} год")

    # --- Выборка: поиск автора по конкретному имени ---
    print("\n=== Поиск автора по имени 'Рэй Брэдбери' ===")
    specific_author = session.scalars(select(Author).where(Author.name == "Рэй Брэдбери")).first()
    if specific_author:
        print(specific_author)

    # --- Подсчет общего количества книг ---
    print("\n=== Общее количество книг в БД ===")
    books_count = session.scalar(select(func.count(Book.id)))
    print(f"Всего книг: {books_count}")

    # --- Выборка: первые 3 книги в алфавитном порядке названий ---
    print("\n=== Первые 3 книги в алфавитном порядке ===")
    top_3_books = session.scalars(select(Book).order_by(Book.title).limit(3)).all()
    for book in top_3_books:
        print(f"'{book.title}'")
