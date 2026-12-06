import os
from flask import Flask, render_template, request, jsonify
from mom_server import mom_data
from Aai_server import aai_data
from Appa_Server import appa_data

# Point Flask to the exact root folder where app.py and index.html live
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    template_folder=BASE_DIR,
    static_folder=BASE_DIR,
    static_url_path=""
)

folders = {
    "mom": mom_data,
    "aai": aai_data,
    "appa": appa_data
}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/contacts/<folder_name>", methods=["GET"])
def get_folder_contacts(folder_name):
    book = folders.get(folder_name.lower())
    if not book:
        return jsonify({"error": "Folder not found"}), 404
    return jsonify(book.get_contacts())

@app.route("/api/contacts/<folder_name>", methods=["POST"])
def add_folder_contact(folder_name):
    book = folders.get(folder_name.lower())
    if not book:
        return jsonify({"error": "Folder not found"}), 404
    
    data = request.get_json(silent=True) or {}
    name = data.get("name", "").strip()
    number = data.get("number", "").strip()
    
    if name and number:
        updated_list = book.add_contact(name, number)
        return jsonify(updated_list)
    return jsonify({"error": "Name and number required"}), 400

@app.route("/api/contacts/<folder_name>/<int:index>", methods=["DELETE"])
def delete_folder_contact(folder_name, index):
    book = folders.get(folder_name.lower())
    if not book:
        return jsonify({"error": "Folder not found"}), 404
    
    updated_list = book.delete_contact(index)
    return jsonify(updated_list)

if __name__ == "__main__":
    app.run(debug=True)
