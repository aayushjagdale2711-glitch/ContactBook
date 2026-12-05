let activeFolder = "";

async function openFolder(folderName) {
    activeFolder = folderName;
    
    document.getElementById("current-folder-title").innerText = 
        folderName.charAt(0).toUpperCase() + folderName.slice(1) + "'s Contacts";

    document.getElementById("folder-view").classList.add("hidden");
    document.getElementById("contact-view").classList.remove("hidden");

    const response = await fetch(`/api/contacts/${folderName}`);
    const contacts = await response.json();
    renderContacts(contacts);
}

function goBack() {
    document.getElementById("contact-view").classList.add("hidden");
    document.getElementById("folder-view").classList.remove("hidden");
}

function renderContacts(contacts) {
    const tbody = document.getElementById("contact-list");
    tbody.innerHTML = "";

    contacts.forEach((contact, index) => {
        const row = `<tr>
            <td>${contact.name}</td>
            <td>${contact.number}</td>
            <td>
                <button class="delete-btn" onclick="deleteContact(${index})">Delete</button>
            </td>
        </tr>`;
        tbody.innerHTML += row;
    });
}

async function addContact() {
    const nameInput = document.getElementById("new-name");
    const numberInput = document.getElementById("new-number");

    const name = nameInput.value.trim();
    const number = numberInput.value.trim();

    if (!name || !number) {
        alert("Please enter both a contact name and number.");
        return;
    }

    const response = await fetch(`/api/contacts/${activeFolder}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: name, number: number })
    });

    if (response.ok) {
        const updatedContacts = await response.json();
        renderContacts(updatedContacts);
        nameInput.value = "";
        numberInput.value = "";
    }
}

async function deleteContact(index) {
    const response = await fetch(`/api/contacts/${activeFolder}/${index}`, {
        method: "DELETE"
    });

    if (response.ok) {
        const updatedContacts = await response.json();
        renderContacts(updatedContacts);
    }
}