from flask import Flask, request, Response
import json
import os

app = Flask(__name__)
DATA_FILE = "books.json"

def load_books():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as file:
        return json.load(file)

def save_books(books):
    with open(DATA_FILE, "w") as file:
        json.dump(books, file, ensure_ascii=True, indent=2)

def find_book(book_id):
    books = load_books()
    return next((book for book in books if book["id"] == book_id), None)

@app.route("/")
def home():
    return """
    <h1>Book Guide</h1>
    <p>API to add, search, update, or delete books.</p>
    <ul>
        <li>GET /books - List all books</li>
        <li>GET /books/&lt;id&gt; - Get details of a specific book</li>
        <li>POST /books - Add a new book</li>
        <li>PUT /books/&lt;id&gt; - Edit a book</li>
        <li>DELETE /books/&lt;id&gt; - Delete a book</li>
    </ul>
    """

@app.route("/books", methods=["GET"])
def all_books():
    books = load_books()
    return Response(json.dumps(books, ensure_ascii=True, indent=2),
                    content_type="application/json")

@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    book = find_book(book_id)
    if not book:
        return {"error": "Book not found"}, 404
    return Response(json.dumps(book, ensure_ascii=True, indent=2),
                    content_type="application/json")

@app.route("/books", methods=["POST"])
def add_book():
    data = request.get_json()
    required = {"title", "author", "rate", "status", "genre"}
    if not data or not required.issubset(data):
        return {"error": "Please provide all required fields: title, author, rate, status, genre"}, 400

    books = load_books()
    new_id = max([b["id"] for b in books], default=0) + 1

    new_book = {
        "id": new_id,
        "title": data["title"],
        "author": data["author"],
        "rate": float(data["rate"]),
        "status": data["status"],
        "genre": data["genre"]
    }

    books.append(new_book)
    save_books(books)
    return Response(json.dumps(new_book, ensure_ascii=True, indent=2),
                    content_type="application/json"), 201

@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    data = request.get_json()
    book = find_book(book_id)
    if not book:
        return {"error": "Book not found"}, 404

    books = load_books()
    for i in range(len(books)):
        if books[i]["id"] == book_id:
            for key in ["title", "author", "rate", "status", "genre"]:
                if key in data:
                    books[i][key] = data[key]
            updated_book = books[i]
            break

    save_books(books)
    return Response(json.dumps(updated_book, ensure_ascii=True, indent=2),
                    content_type="application/json")

@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    books = load_books()
    book = find_book(book_id)
    if not book:
        return {"error": "Book not found"}, 404

    books = [b for b in books if b["id"] != book_id]
    save_books(books)
    return {"message": "Book successfully deleted"}, 200

if __name__ == "__main__":
    app.run(debug=True)
