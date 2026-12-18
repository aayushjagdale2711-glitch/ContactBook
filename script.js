let activeFolder = "";

const allowedFolders = ["mom", "aai", "appa"];

// Handle API requests centrally
async function apiRequest(url, options = {}) {

    const response = await fetch(url, {
        ...options,
        credentials: "same-origin"
    });

    if (response.status === 401) {
        alert("Your session has expired. Please login again.");
        window.location.replace("/login");
        throw new Error("Session expired");
    }

    if (!response.ok) {
        const data = await response.json().catch(() => ({}));
        throw new Error(data.error || "Something went wrong.");
    }

    return response.json();
}

// Display status messages
function showMessage(message) {
    document.getElementById("status-message").textContent = message;
}

// Open a folder
async function openFolder(folderName) {

    if (!allowedFolders.includes(folderName)) {
        return;
    }

    try {

        activeFolder = folderName;

        document.getElementById("current-folder-title").innerText =
            folderName.charAt(0).toUpperCase() +
            folderName.slice(1) + "'s Contacts";

        document.getElementById("folder-view").classList.add("hidden");

        document.getElementById("contact-view").classList.remove("hidden");

        showMessage("");

        const contacts = await apiRequest(
            `/api/contacts/${folderName}`
        );

        renderContacts(contacts);

    } catch (error) {
        if (error.message !== "Session expired") {
            showMessage(error.message);
        }
    }
}

// Return to folder grid
function goBack() {

    activeFolder = "";

    document.getElementById("contact-view").classList.add("hidden");

    document.getElementById("folder-view").classList.remove("hidden");
}

// Render contacts safely
function renderContacts(contacts) {

    const tbody = document.getElementById("contact-list");

    tbody.replaceChildren();

    contacts.forEach((contact, index) => {

        const row = document.createElement("tr");

        const nameCell = document.createElement("td");
        nameCell.textContent = contact.name;

        const numberCell = document.createElement("td");
        numberCell.textContent = contact.number;

        const actionCell = document.createElement("td");

        const deleteButton = document.createElement("button");

        deleteButton.className = "delete-btn";
        deleteButton.textContent = "Delete";

        deleteButton.addEventListener("click", () => {
            deleteContact(index);
        });

        actionCell.appendChild(deleteButton);

        row.appendChild(nameCell);
        row.appendChild(numberCell);
        row.appendChild(actionCell);

        tbody.appendChild(row);
    });
}

// Add a contact
async function addContact() {

    const nameInput = document.getElementById("new-name");

    const numberInput = document.getElementById("new-number");

    const name = nameInput.value.trim();

    const number = numberInput.value.trim();

    if (!name || !number) {
        showMessage("Please enter both a contact name and number.");
        return;
    }

    if (!activeFolder) {
        showMessage("Please select a folder first.");
        return;
    }

    try {

        const updatedContacts = await apiRequest(
            `/api/contacts/${activeFolder}`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    name: name,
                    number: number
                })
            }
        );

        renderContacts(updatedContacts);

        nameInput.value = "";
        numberInput.value = "";

        showMessage("");

    } catch (error) {

        if (error.message !== "Session expired") {
            showMessage(error.message);
        }
    }
}

// Delete a contact
async function deleteContact(index) {

    if (!activeFolder) {
        return;
    }

    if (!confirm("Are you sure you want to delete this contact?")) {
        return;
    }

    try {

        const updatedContacts = await apiRequest(
            `/api/contacts/${activeFolder}/${index}`,
            {
                method: "DELETE"
            }
        );

        renderContacts(updatedContacts);

        showMessage("");

    } catch (error) {

        if (error.message !== "Session expired") {
            showMessage(error.message);
        }
    }
}
