import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class ContactBook:
    def __init__(self, folder_name, initial_contacts=None):
        self.folder_name = folder_name
        self.filename = os.path.join(
            BASE_DIR, f"{folder_name.lower()}_contacts.json"
        )
        self.load_contacts(initial_contacts)

    def load_contacts(self, initial_contacts):
        if os.path.exists(self.filename):
            with open(self.filename, "r", encoding="utf-8") as f:
                self.contacts = json.load(f)
        else:
            self.contacts = list(initial_contacts) if initial_contacts else []
            self.save_contacts()

    def save_contacts(self):
        # Note: On Vercel serverless, local file writes do not persist across
        # cold starts/invocations. Use a database (e.g. Postgres/Redis) for production.
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(self.contacts, f, indent=4)

    def get_contacts(self):
        return self.contacts

    def add_contact(self, name, number):
        self.contacts.append({"name": name, "number": number})
        self.save_contacts()
        return self.contacts

    def delete_contact(self, index):
        if 0 <= index < len(self.contacts):
            self.contacts.pop(index)
            self.save_contacts()
        return self.contacts
