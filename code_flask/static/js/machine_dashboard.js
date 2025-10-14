document.addEventListener("DOMContentLoaded", function () {
    console.log(" Page Machines chargée !");
    chargerEmplacements();

    document.getElementById("ajouterSalleBtn").addEventListener("click", function () {
        document.getElementById("nomNouvelleSalle").style.display = "inline-block";
        document.getElementById("confirmerAjoutSalle").style.display = "inline-block";
    });

    document.getElementById("confirmerAjoutSalle").addEventListener("click", function () {
        const nom = document.getElementById("nomNouvelleSalle").value.trim();

        if (!nom) {
            alert("Le nom est vide !");
            return;
        }

        const idTypeEmplacement = 2;

        fetch("/api/salle/ajouter", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                nom_salle: nom,
                id_typeemplacement: idTypeEmplacement
            })
        })
        .then(res => res.json().then(data => {
            if (!res.ok) throw new Error(data.message || "Erreur inconnue");
            return data;
        }))
        .then(data => {
            console.log(" Machine ajoutée :", nom);
            chargerEmplacements();
            document.getElementById("nomNouvelleSalle").value = "";
            document.getElementById("nomNouvelleSalle").style.display = "none";
            document.getElementById("confirmerAjoutSalle").style.display = "none";
        })
        .catch(err => {
            console.error(" Erreur ajout :", err.message);
        });
    });
});

function chargerEmplacements() {
    fetch("/api/emplacements/Machine")
        .then(res => {
            if (!res.ok) throw new Error("Erreur chargement API");
            return res.json();
        })
        .then(data => {
            console.log(" Machines chargées :", data.length);
            const tbody = document.querySelector("#salles tbody");
            tbody.innerHTML = "";

            data.forEach(e => {
                const row = document.createElement("tr");
                row.innerHTML = `
                    <td>${e.nom_emplacement}</td>
                    <td>
                        <button class="btn btn-warning edit-btn" data-id="${e.id_emplacement}" data-nom="${e.nom_emplacement}">Modifier</button>
                        <button class="btn btn-danger delete-btn" data-id="${e.id_emplacement}" data-nom="${e.nom_emplacement}">Supprimer</button>
                    </td>
                `;
                tbody.appendChild(row);
            });

            ajouterEventListeners();
        })
        .catch(err => {
            console.error(" Erreur chargement :", err.message);
        });
}

function ajouterEventListeners() {
    document.querySelectorAll(".edit-btn").forEach(btn => {
        btn.addEventListener("click", function () {
            const row = this.closest("tr");
            const tdNom = row.querySelector("td:first-child");
            const ancienNom = tdNom.textContent;
            const id = this.dataset.id;

            tdNom.innerHTML = `<input type="text" class="form-control form-control-sm" value="${ancienNom}" id="edit-input-${id}">`;

            const btnModifier = row.querySelector(".edit-btn");
            const btnSupprimer = row.querySelector(".delete-btn");
            btnModifier.style.display = "none";
            btnSupprimer.style.display = "none";

            const tdActions = btnModifier.parentElement;

            const btnValider = document.createElement("button");
            btnValider.textContent = "Confirmer";
            btnValider.className = "btn btn-success btn-sm me-1";

            const btnAnnuler = document.createElement("button");
            btnAnnuler.textContent = "Annuler";
            btnAnnuler.className = "btn btn-secondary btn-sm";

            tdActions.appendChild(btnValider);
            tdActions.appendChild(btnAnnuler);

            btnValider.addEventListener("click", async () => {
                const nouveauNom = document.getElementById(`edit-input-${id}`).value.trim();

                try {
                    const response = await fetch(`/api/salle/modifier/${id}`, {
                        method: "PUT",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({ nouveau_nom: nouveauNom })
                    });

                    const result = await response.json();
                    if (result.status === "success") {
                        tdNom.textContent = nouveauNom;
                        btnModifier.dataset.nom = nouveauNom;
                        console.log(` Machine ${id} renommée en "${nouveauNom}"`);
                    } else {
                        console.error(" Erreur modification :", result.message);
                        tdNom.textContent = ancienNom;
                    }
                } catch (error) {
                    console.error(" Erreur modification :", error.message);
                    tdNom.textContent = ancienNom;
                }

                btnValider.remove();
                btnAnnuler.remove();
                btnModifier.style.display = "inline-block";
                btnSupprimer.style.display = "inline-block";
            });

            btnAnnuler.addEventListener("click", () => {
                tdNom.textContent = ancienNom;
                btnValider.remove();
                btnAnnuler.remove();
                btnModifier.style.display = "inline-block";
                btnSupprimer.style.display = "inline-block";
            });
        });
    });

    let modal;
    let idASupprimer = null;

    document.querySelectorAll(".delete-btn").forEach(btn => {
        btn.addEventListener("click", function () {
            idASupprimer = this.dataset.id;
            const nom = this.dataset.nom;
            document.getElementById("nomASupprimer").textContent = `"${nom}"`;

            console.log(` Suppression demandée pour Machine : ${nom} (ID ${idASupprimer})`);

            const modalEl = document.getElementById("confirmationModal");
            modal = new bootstrap.Modal(modalEl);
            modal.show();
        });
    });

    document.getElementById("btnConfirmerSuppression").addEventListener("click", async function () {
        if (!idASupprimer) return;

        try {
            const response = await fetch(`/api/salle/supprimer/${idASupprimer}`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ _method: "DELETE" })
            });

            const result = await response.json();
            if (result.status === "success") {
                console.log(` Machine supprimée (ID ${idASupprimer})`);
                chargerEmplacements();
                modal.hide();
            } else {
                console.error(" Erreur suppression :", result.message);
            }
        } catch (error) {
            console.error(" Erreur suppression :", error.message);
        }

        idASupprimer = null;
    });
}
