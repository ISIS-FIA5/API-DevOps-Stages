const API_BASE_URL = "https://api-devops-stages.onrender.com";

const internshipForm = document.querySelector("#internship-form");
const internshipsList = document.querySelector("#internships-list");
const internshipCount = document.querySelector("#internship-count");
const formTitle = document.querySelector("#form-title");
const formMessage = document.querySelector("#form-message");
const submitButton = document.querySelector("#submit-button");
const cancelEditButton = document.querySelector("#cancel-edit");
const refreshButton = document.querySelector("#refresh-button");
const apiStatus = document.querySelector("#api-status");
const apiStatusLabel = document.querySelector("#api-status-label");

let editingId = null;

function setMessage(message, type) {
    formMessage.textContent = message;
    formMessage.className = `form-message is-${type}`;
    formMessage.hidden = false;
}

function clearMessage() {
    formMessage.textContent = "";
    formMessage.className = "form-message";
    formMessage.hidden = true;
}

function setApiStatus(state) {
    apiStatus.classList.remove("is-online", "is-offline");

    if (state === "online") {
        apiStatus.classList.add("is-online");
        apiStatusLabel.textContent = "API connectée";
    } else if (state === "offline") {
        apiStatus.classList.add("is-offline");
        apiStatusLabel.textContent = "API indisponible";
    } else {
        apiStatusLabel.textContent = "Connexion à l’API…";
    }
}

function getErrorMessage(payload, status) {
    if (Array.isArray(payload?.detail)) {
        return payload.detail
            .map((item) => item.msg)
            .filter(Boolean)
            .join(" ");
    }

    if (typeof payload?.detail === "string") {
        return payload.detail;
    }

    if (typeof payload?.error === "string") {
        return payload.error;
    }

    if (typeof payload?.message === "string") {
        return payload.message;
    }

    return `La requête a échoué (HTTP ${status}).`;
}

async function requestApi(path, options = {}) {
    let response;

    try {
        response = await fetch(`${API_BASE_URL}${path}`, {
            ...options,
            headers: {
                Accept: "application/json",
                ...options.headers,
            },
        });
    } catch {
        throw new Error(
            "Impossible de joindre l’API. Vérifiez qu’elle est lancée sur http://localhost:8000 et que l’origine du frontend est autorisée (CORS)."
        );
    }

    let payload;
    try {
        payload = await response.json();
    } catch {
        throw new Error(`L’API a renvoyé une réponse invalide (HTTP ${response.status}).`);
    }

    if (!response.ok) {
        throw new Error(getErrorMessage(payload, response.status));
    }

    return payload;
}

function formatDate(value) {
    const date = new Date(`${value}T00:00:00`);
    return new Intl.DateTimeFormat("fr-FR", {
        day: "2-digit",
        month: "short",
        year: "numeric",
    }).format(date);
}

function createCell(className, text) {
    const cell = document.createElement("td");
    if (className) {
        cell.className = className;
    }
    cell.textContent = text;
    return cell;
}

function createInternshipRow(internship) {
    const row = document.createElement("tr");
    const studentCell = document.createElement("td");
    const studentName = document.createElement("span");
    studentName.className = "student-name";
    studentName.textContent = internship.studentName;
    studentCell.append(studentName);

    const detailsCell = document.createElement("td");
    const title = document.createElement("span");
    title.className = "internship-title";
    title.textContent = internship.internshipTitle;
    const company = document.createElement("span");
    company.className = "company-name";
    company.textContent = internship.companyName;
    detailsCell.append(title, company);

    const period = createCell(
        "period",
        `${formatDate(internship.startDate)} – ${formatDate(internship.endDate)}`
    );

    const actionsCell = document.createElement("td");
    const actions = document.createElement("div");
    actions.className = "row-actions";

    const editButton = document.createElement("button");
    editButton.className = "action-button edit-button";
    editButton.type = "button";
    editButton.textContent = "Modifier";
    editButton.setAttribute("aria-label", `Modifier le stage de ${internship.studentName}`);
    editButton.addEventListener("click", () => startEditing(internship));

    const deleteButton = document.createElement("button");
    deleteButton.className = "action-button delete-button";
    deleteButton.type = "button";
    deleteButton.textContent = "Supprimer";
    deleteButton.setAttribute("aria-label", `Supprimer le stage de ${internship.studentName}`);
    deleteButton.addEventListener("click", () => deleteInternship(internship));

    actions.append(editButton, deleteButton);
    actionsCell.append(actions);
    row.append(studentCell, detailsCell, period, actionsCell);
    return row;
}

function renderInternships(internships) {
    internshipCount.textContent = String(internships.length);
    internshipsList.replaceChildren();

    if (internships.length === 0) {
        const emptyRow = document.createElement("tr");
        const emptyCell = createCell("table-state", "Aucun stage pour le moment. Ajoutez-en un avec le formulaire.");
        emptyCell.colSpan = 4;
        emptyRow.append(emptyCell);
        internshipsList.append(emptyRow);
        return;
    }

    internships.forEach((internship) => {
        internshipsList.append(createInternshipRow(internship));
    });
}

async function loadInternships() {
    setApiStatus("loading");

    try {
        const internships = await requestApi("/internships");
        if (!Array.isArray(internships)) {
            throw new Error("La réponse de l’API n’est pas une liste de stages.");
        }

        renderInternships(internships);
        setApiStatus("online");
        return true;
    } catch (error) {
        setApiStatus("offline");
        internshipCount.textContent = "—";
        internshipsList.replaceChildren();
        const errorRow = document.createElement("tr");
        const errorCell = createCell(
            "table-state",
            "Les stages n’ont pas pu être chargés. Vérifiez que l’API est lancée puis actualisez."
        );
        errorCell.colSpan = 4;
        errorRow.append(errorCell);
        internshipsList.append(errorRow);
        setMessage(error.message, "error");
        return false;
    }
}

function resetForm() {
    internshipForm.reset();
    editingId = null;
    formTitle.textContent = "Ajouter un stage";
    submitButton.textContent = "Enregistrer le stage";
    cancelEditButton.hidden = true;
}

function startEditing(internship) {
    editingId = internship.id;
    internshipForm.elements.studentName.value = internship.studentName;
    internshipForm.elements.companyName.value = internship.companyName;
    internshipForm.elements.internshipTitle.value = internship.internshipTitle;
    internshipForm.elements.startDate.value = internship.startDate;
    internshipForm.elements.endDate.value = internship.endDate;
    formTitle.textContent = "Modifier le stage";
    submitButton.textContent = "Enregistrer les modifications";
    cancelEditButton.hidden = false;
    clearMessage();
    internshipForm.scrollIntoView({ behavior: "smooth", block: "center" });
    internshipForm.elements.studentName.focus({ preventScroll: true });
}

async function saveInternship(event) {
    event.preventDefault();
    clearMessage();

    const formData = new FormData(internshipForm);
    const internship = {
        studentName: formData.get("studentName").trim(),
        companyName: formData.get("companyName").trim(),
        internshipTitle: formData.get("internshipTitle").trim(),
        startDate: formData.get("startDate"),
        endDate: formData.get("endDate"),
    };

    if (internship.endDate < internship.startDate) {
        setMessage("La date de fin doit être postérieure ou égale à la date de début.", "error");
        return;
    }

    const isEditing = editingId !== null;
    const path = isEditing ? `/internships/${editingId}` : "/internships";
    const options = {
        method: isEditing ? "PUT" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(internship),
    };

    submitButton.disabled = true;
    try {
        await requestApi(path, options);
        resetForm();
        const loaded = await loadInternships();
        if (loaded) {
            setMessage(isEditing ? "Le stage a été modifié." : "Le stage a été ajouté.", "success");
        }
    } catch (error) {
        setMessage(error.message, "error");
    } finally {
        submitButton.disabled = false;
    }
}

async function deleteInternship(internship) {
    const confirmed = window.confirm(
        `Supprimer le stage de ${internship.studentName} chez ${internship.companyName} ?`
    );
    if (!confirmed) {
        return;
    }

    clearMessage();
    try {
        await requestApi(`/internships/${internship.id}`, { method: "DELETE" });
        if (editingId === internship.id) {
            resetForm();
        }

        const loaded = await loadInternships();
        if (loaded) {
            setMessage("Le stage a été supprimé.", "success");
        }
    } catch (error) {
        setMessage(error.message, "error");
    }
}

internshipForm.addEventListener("submit", saveInternship);
cancelEditButton.addEventListener("click", () => {
    resetForm();
    clearMessage();
});
refreshButton.addEventListener("click", loadInternships);

loadInternships();
