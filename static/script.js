let notes = JSON.parse(localStorage.getItem("notes")) || [];

// Save note
function saveNote() {
    const text = document.getElementById("noteInput").value;

    if (text.trim() === "") return;

    notes.push(text);
    localStorage.setItem("notes", JSON.stringify(notes));

    displayNotes();
}

// Display notes
function displayNotes() {
    const list = document.getElementById("notesList");
    list.innerHTML = "";

    notes.forEach((note, index) => {
        const li = document.createElement("li");

        li.innerHTML = `
            ${note}
            <button class="delete-btn" onclick="deleteNote(${note[0]})">Delete</button>
        `;

        list.appendChild(li);
    });
}

//Delete note
function deleteNote(index) {
    notes.splice(index, 1);
    localStorage.setItem("notes", JSON.stringify(notes));
    displayNotes();
}


// Call backend for summary
async function summarizeNote() {
    const text = document.getElementById("noteInput").value;

    const response = await fetch("/summarize", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ text: text })
    });

    const data = await response.json();

    document.getElementById("summary").textContent = data.summary;
}

// Load notes on start
displayNotes();