import json
import os

class ContactBook:
    def __init__(self, folder_name, initial_contacts=None):
        self.folder_name = folder_name
        self.filename = f"{folder_name.lower()}_contacts.json"
        self.contacts = initial_contacts if initial_contacts else []
        self.load_contacts()

    def load_contacts(self):
        # Try loading from file if it exists (works locally)
        try:
            if os.path.exists(self.filename):
                with open(self.filename, "r") as f:
                    self.contacts = json.load(f)
        except Exception:
            pass  # Ignore file errors on read-only environments like Vercel

    def save_contacts(self):
        # Try saving to file (will pass silently if filesystem is read-only on Vercel)
        try:
            with open(self.filename, "w") as f:
                json.dump(self.contacts, f, indent=4)
        except Exception:
            pass 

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
