
import sqlite3

def main_menu():
    library = Library()

    while True:
        print("\n=== Library System ===")
        print("1. Add book")
        print("2. List all books")
        print("3. Search book")
        print("4. Lend book")
        print("5. Return book")
        print("6. Quit")

        option = input("Chose an option: ")

        if option == "1":
            title = input("Title: ")
            author = input("Author: ")
            genre = input("Genre: ")
            isbn = input("ISBN: ")
            library.add_book(title, author, genre, isbn)

        elif option == "2":
            library.list_books()

        elif option == "3":
            term = input("Write Title or Author to search: ")
            results = library.search_book(term)
            for book in results:
                print(book)

        elif option == "4":
            library.list_books()  # 👈 Shows list First
            book_id = input("Enter the book NUMBER to lend: ")
            library.lend_book(book_id)

        elif option == "5":
            library.list_books()
            book_id = input("Enter the book NUMBER to return: ")
            library.return_book(book_id)

        elif option == "6":
            print("Leaving the system...")
            break

        else:
            print("Invalid input! Try again.")
        

class Book:

    def __init__(self, title, author, genre, isbn):
        self.title = title
        self.author = author
        self.genre = genre
        self.isbn = isbn
        self.available = True # Starts Available

    def __str__(self):
        status = "Available" if self.available else "Borrowed"
        return f" '{self.title}' by {self.author} - {self.genre} - {status}"
        
class Library:


    def __init__(self):
        self.conn = sqlite3.connect('library.db') #Conection to data base
        self.cursor = self.conn.cursor() # Cursor to execute queries
        self._setup_database()
        print("✅ Connect to data base")

    def _setup_database(self):

        """Configure the database automatically"""

        self.cursor.execute('''
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            genre TEXT,
            isbn TEXT UNIQUE,
            available BOOLEAN DEFAULT 1
            )
         ''')
        
        self.conn.commit()

    def add_book(self, title, author, genre, isbn):

        """Add books to the Database"""

        try:
            self.cursor.execute(
                "INSERT INTO books (title, author, genre, isbn) VALUES (?, ?, ?, ?)",
                (title, author, genre, isbn)
            )

            # Saves on the data base
            self.conn.commit() 
            print(f"Book '{title}' added successfully!")
            return True
    
              # ISBN already exists
        except sqlite3.IntegrityError:
            print("ERROR: ISBN already exists!")
            return False
        
        except Exception as e:
            print(f"ERROR adding book: {e}")
            return False


    def search_book(self, term):

        """Search books by title or author"""

        try:
            # Search in the database with SQL
            self.cursor.execute(
                "SELECT * FROM books WHERE title LIKE ? OR author LIKE ?",
                (f"%{term}%", f"%{term}%") # % For parcial search
            )
            books = self.cursor.fetchall()

            found_books = []
            for book_data in books:
                book_id, title, author, genre, isbn, available = book_data

                # Creates a Book object to return
                temp_book = Book(title, author, genre, isbn)
                temp_book.available = bool(available)
                found_books.append(temp_book)

            return found_books
        
        except Exception as e:
            print(f"Error searching books: {e}")
            return []
    

    def list_books(self):

        """List all books from database"""

        try:
            # Search for the books in database
            self.cursor.execute("SELECT * FROM books")
            books = self.cursor.fetchall()

            if not books:
                print("No books found!")
                return 
            
            # Converts results to Book object
            for i, book_data in enumerate(books, 1):
                book_id, title, author, genre, isbn, available = book_data

                # Creates a temporary Book object to use __str__
                temp_book = Book(title, author, genre, isbn)
                temp_book.available = bool(available) # Converts 1/0 to True/False

                print(f"{i}. {temp_book}")

        except Exception as e:
            print(f"Error listing books: {e}")    


    def lend_book(self, book_id):

        """Marks a book as borrowed using ID"""

        try:
            # Converts to INT
            book_id = int(book_id)
        
            # Chechks if the book exists and if is available
            self.cursor.execute(
            "SELECT title, available FROM books WHERE id = ?", 
            (book_id,)
            )

            result = self.cursor.fetchone()
        
            if not result:
                print("Book not found!")
                return False
            
            title, available = result
        
            if available == 1:
                self.cursor.execute(
                    "UPDATE books SET available = 0 WHERE id = ?",
                    (book_id,)
                )

                self.conn.commit()

                print(f"Book '{title}' lended successfully!")
                return True
         
            else:
                print("Book already lended!")
                return False
            
        except ValueError:
           print("Please enter a valid number!")
           return False
     
        except Exception as e:
           print(f"Error lending book: {e}")
           return False    

    
    def return_book(self, book_id): 

        """Marks a Book as returned using ID"""

        try:
            # Converts to INT
            book_id = int(book_id)

            # Checks if the Book exist and is borrowed
            self.cursor.execute(
                "SELECT title, available FROM books WHERE id = ?",
                (book_id,)
            )

            result = self.cursor.fetchone()

            if not result:
                print("Book not found!")
                return False
            
            title, available = result

            if available == 0: # Book borrowed
                # UPDATE to mark as available
                self.cursor.execute(
                    "UPDATE books SET available = 1 WHERE id = ?",
                    (book_id,)
                )

                self.conn.commit()

                print(f"Book '{title}' returned successfully!")
                return True
            
            else:
                print("This book was already available!")
                return False
            
        except ValueError:
            print("Please enter a valid number!")
            return False
        
        except Exception as e:
            print(f"Error returnig book: {e}")
            return False

main_menu()

 
