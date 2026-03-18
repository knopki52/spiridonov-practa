import os
import pickle
from abc import ABC, abstractmethod

DATA_FILE = "library_data.pkl"


class Person(ABC):
    def __init__(self, name):
        self._name = name

    @abstractmethod
    def get_info(self):
        pass

    @property
    def name(self):
        return self._name


class User(Person):
    def __init__(self, name):
        super().__init__(name)
        self._borrowed = []

    def get_info(self):
        return f"{self._name} (книг: {len(self._borrowed)})"


class Librarian(Person):
    def get_info(self):
        return f"Библиотекарь: {self._name}"


class Book:
    def __init__(self, title, author, available=True):
        self._title = title
        self._author = author
        self._available = available

    @property
    def title(self): return self._title

    @property
    def available(self): return self._available

    def borrow(self):
        if self._available:
            self._available = False
            return True
        return False

    def return_book(self):
        self._available = True

    def get_info(self):
        status = "✓" if self._available else "✗"
        return f"{self._title} - {self._author} [{status}]"


class Library:
    def __init__(self):
        self._books = []
        self._users = []
        self._librarians = [Librarian("admin")]
        self._current = None
        self._is_librarian = False
        self.load_data()

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'rb') as f:
                    data = pickle.load(f)
                    self._books = data.get('books', [])
                    self._users = data.get('users', [])
                    self._librarians = data.get('librarians', [Librarian("admin")])
                print("Данные успешно загружены")
            except:
                print("Ошибка при загрузке данных. Создана новая библиотека.")
        else:
            print("Файл с данными не найден. Создана новая библиотека.")

    def save_data(self):
        for user in self._users:
            for book in user._borrowed:
                book._available = False

        data = {
            'books': self._books,
            'users': self._users,
            'librarians': self._librarians
        }

        try:
            with open(DATA_FILE, 'wb') as f:
                pickle.dump(data, f)
            print("Данные успешно сохранены")
        except:
            print("Ошибка при сохранении данных")

    def login(self, name, is_librarian):
        if is_librarian:
            for lib in self._librarians:
                if lib.name == name:
                    self._current = lib
                    self._is_librarian = True
                    return True
        else:
            for user in self._users:
                if user.name == name:
                    self._current = user
                    self._is_librarian = False
                    return True
        return False

    def logout(self):
        self._current = None
        self.save_data()  # Автоматическое сохранение при выходе

    def add_book(self, title, author):
        self._books.append(Book(title, author))
        print(f"Книга '{title}' добавлена")
        self.save_data()  # Сохраняем после добавления

    def remove_book(self, title):
        for book in self._books:
            if book.title.lower() == title.lower():
                if not book.available:
                    print("Нельзя удалить выданную книгу")
                    return
                self._books.remove(book)
                print(f"Книга '{title}' удалена")
                self.save_data()  # Сохраняем после удаления
                return
        print("Книга не найдена")

    def register_user(self, name):
        for user in self._users:
            if user.name == name:
                print("Пользователь уже существует")
                return
        self._users.append(User(name))
        print(f"Пользователь '{name}' зарегистрирован")
        self.save_data()  # Сохраняем после регистрации

    def show_users(self):
        if not self._users:
            print("Нет пользователей")
            return
        print("\nПользователи:")
        for i, user in enumerate(self._users, 1):
            print(f"{i}. {user.get_info()}")

    def show_all_books(self):
        if not self._books:
            print("Нет книг")
            return
        print("\nВсе книги:")
        for i, book in enumerate(self._books, 1):
            print(f"{i}. {book.get_info()}")

    def show_available(self):
        available = [b for b in self._books if b.available]
        if not available:
            print("Нет доступных книг")
            return
        print("\nДоступные книги:")
        for i, book in enumerate(available, 1):
            print(f"{i}. {book.get_info()}")

    def borrow_book(self, title):
        if not self._current or self._is_librarian:
            print("Ошибка авторизации")
            return

        for book in self._books:
            if book.title.lower() == title.lower():
                if not book.available:
                    print("Книга уже выдана")
                    return
                book.borrow()
                self._current._borrowed.append(book)
                print(f"Книга '{title}' взята")
                self.save_data()  # Сохраняем после взятия книги
                return
        print("Книга не найдена")

    def return_book(self, title):
        if not self._current or self._is_librarian:
            print("Ошибка авторизации")
            return

        for book in self._current._borrowed:
            if book.title.lower() == title.lower():
                book.return_book()
                self._current._borrowed.remove(book)
                print(f"Книга '{title}' возвращена")
                self.save_data()  # Сохраняем после возврата
                return
        print("У вас нет такой книги")

    def show_my_books(self):
        if not self._current or self._is_librarian:
            print("Ошибка авторизации")
            return

        if not self._current._borrowed:
            print("У вас нет взятых книг")
            return
        print("\nВаши книги:")
        for i, book in enumerate(self._current._borrowed, 1):
            print(f"{i}. {book.get_info()}")


def main():
    lib = Library()

    while True:
        print("\n" + "=" * 40)
        print("БИБЛИОТЕКА")
        print("=" * 40)
        print("1. Войти как библиотекарь")
        print("2. Войти как пользователь")
        print("3. Выйти")

        cmd = input("Выбор: ")

        if cmd == '1':
            name = input("Имя библиотекаря (admin): ") or "admin"
            if lib.login(name, True):
                print(f"Добро пожаловать, {name}!")
                librarian_menu(lib)
            else:
                print("Доступ запрещен")

        elif cmd == '2':
            name = input("Ваше имя: ")
            if lib.login(name, False):
                print(f"Добро пожаловать, {name}!")
                user_menu(lib)
            else:
                print("Пользователь не найден")

        elif cmd == '3':
            lib.save_data()
            print("До свидания!")
            break


def librarian_menu(lib):
    while True:
        print("\n--- Меню библиотекаря ---")
        print("1. Добавить книгу")
        print("2. Удалить книгу")
        print("3. Регистрация пользователя")
        print("4. Список пользователей")
        print("5. Список всех книг")
        print("6. Выйти")

        cmd = input("Выбор: ")

        if cmd == '1':
            title = input("Название: ")
            author = input("Автор: ")
            lib.add_book(title, author)

        elif cmd == '2':
            title = input("Название книги для удаления: ")
            lib.remove_book(title)

        elif cmd == '3':
            name = input("Имя пользователя: ")
            lib.register_user(name)

        elif cmd == '4':
            lib.show_users()

        elif cmd == '5':
            lib.show_all_books()

        elif cmd == '6':
            lib.logout()
            break


def user_menu(lib):
    while True:
        print("\n--- Меню пользователя ---")
        print("1. Доступные книги")
        print("2. Взять книгу")
        print("3. Вернуть книгу")
        print("4. Мои книги")
        print("5. Выйти")

        cmd = input("Выбор: ")

        if cmd == '1':
            lib.show_available()

        elif cmd == '2':
            title = input("Название книги: ")
            lib.borrow_book(title)

        elif cmd == '3':
            title = input("Название книги: ")
            lib.return_book(title)

        elif cmd == '4':
            lib.show_my_books()

        elif cmd == '5':
            lib.logout()
            break


if __name__ == "__main__":
    main()