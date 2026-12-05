import json
import os

class ContactBook:
    def __init__(self, folder_name, initial_contacts=None):
        self.folder_name = folder_name
        # Create a unique JSON file for each folder (e.g., mom_contacts.json)
        self.filename = f"{folder_name.lower()}_contacts.json"
        self.load_contacts(initial_contacts)

    def load_contacts(self, initial_contacts):
        # If the file exists, load saved contacts from it
        if os.path.exists(self.filename):
            with open(self.filename, "r") as f:
                self.contacts = json.load(f)
        else:
            # Otherwise, use initial contacts and save them to the new file
            self.contacts = initial_contacts if initial_contacts else []
            self.save_contacts()

    def save_contacts(self):
        # Save the current list of contacts into the JSON file
        with open(self.filename, "w") as f:
            json.dump(self.contacts, f, indent=4)

    def get_contacts(self):
        return self.contacts

    def add_contact(self, name, number):
        self.contacts.append({"name": name, "number": number})
        self.save_contacts()  # Save changes to file immediately
        return self.contacts

    def delete_contact(self, index):
        if 0 <= index < len(self.contacts):
            self.contacts.pop(index)
            self.save_contacts()  # Save changes to file immediately
        return self.contacts