from flask import Flask, render_template, request, jsonify
from mom_server import mom_data
from Aai_server import aai_data
from Appa_Server import appa_data

# Tell Flask that templates and static files are inside the 'dashboard' folder
app = Flask(
    __name__,
    template_folder="dashboard/templates",
    static_folder="dashboard/static"
)

# Map folder names to their server objects
folders = {
    "mom": mom_data,
    "aai": aai_data,
    "appa": appa_data
}

@app.route("/")
def home():
    return render_template("index.html")

# API to get contacts when a folder is clicked
@app.route("/api/contacts/<folder_name>", methods=["GET"])
def get_folder_contacts(folder_name):
    book = folders.get(folder_name.lower())
    if not book:
        return jsonify({"error": "Folder not found"}), 404
    return jsonify(book.get_contacts())

# API to add a new contact to the active folder
@app.route("/api/contacts/<folder_name>", methods=["POST"])
def add_folder_contact(folder_name):
    book = folders.get(folder_name.lower())
    if not book:
        return jsonify({"error": "Folder not found"}), 404
    
    data = request.json
    name = data.get("name", "").strip()
    number = data.get("number", "").strip()
    
    if name and number:
        updated_list = book.add_contact(name, number)
        return jsonify(updated_list)
    return jsonify({"error": "Name and number required"}), 400

# Add this route to app.py
@app.route("/api/contacts/<folder_name>/<int:index>", methods=["DELETE"])
def delete_folder_contact(folder_name, index):
    book = folders.get(folder_name.lower())
    if not book:
        return jsonify({"error": "Folder not found"}), 404
    
    updated_list = book.delete_contact(index)
    return jsonify(updated_list)
    
if __name__ == "__main__":
    app.run(debug=True)
