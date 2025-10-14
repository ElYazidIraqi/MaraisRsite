document.addEventListener("DOMContentLoaded", function () {
    console.log(" Page dashboard chargée");
    chargerSalles();

    document.getElementById("ajouterSalleBtn").addEventListener("click", function () {
        document.getElementById("nomNouvelleSalle").style.display = "inline-block";
        document.getElementById("confirmerAjoutSalle").style.display = "inline-block";
    });

    document.getElementById("confirmerAjoutSalle").addEventListener("click", function () {
        const nomSalle = document.getElementById("nomNouvelleSalle").value.trim();

        if (!nomSalle) {
            alert("Le nom de la salle est vide !");
            return;
        }

        fetch("/api/salle/ajouter", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                nom_salle: nomSalle,
                id_typeemplacement: 1
            })
        })
            .then(response => response.json())
            .then(data => {
                if (data.status === "success") {
                    console.log("Salle ajoutée :", nomSalle);
                    chargerSalles();
                    document.getElementById("nomNouvelleSalle").value = "";
                } else {
                    console.error(" Erreur ajout :", data.message);
                }
            })
            .catch(err => console.error(" Erreur réseau :", err.message));
    });
});

function chargerSalles() {
    fetch('/api/emplacements/Salle')
        .then(response => {
            if (!response.ok) throw new Error("Erreur de chargement");
            return response.json();
        })
        .then(data => {
            console.log(" Salles chargées :", data.length);
            const tbody = document.querySelector("#salles tbody");
            tbody.innerHTML = "";

            data.forEach(salle => {
                const row = document.createElement("tr");
                row.innerHTML = `
                    <td>${salle.nom_emplacement}</td>
                    <td>
                        <button class="btn btn-warning edit-btn" data-id="${salle.id_emplacement}" data-nom="${salle.nom_emplacement}">Modifier</button>
                        <button class="btn btn-danger delete-btn" data-id="${salle.id_emplacement}" data-nom="${salle.nom_emplacement}">Supprimer</button>
                    </td>
                `;
                tbody.appendChild(row);
            });

            ajouterEventListeners();
        })
        .catch(error => console.error(" Erreur chargement :", error.message));
}

function ajouterEventListeners() {
    document.querySelectorAll(".edit-btn").forEach(editButton => {
        const newEditBtn = editButton.cloneNode(true);
        editButton.parentNode.replaceChild(newEditBtn, editButton);

        newEditBtn.addEventListener("click", function () {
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
                const nouveauNom = document.getElementById(`edit-input-${id}`).value;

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
                        console.log(` Salle ${id} renommée en "${nouveauNom}"`);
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
            console.log(` Suppression demandée pour : ${nom} (ID ${idASupprimer})`);
            document.getElementById("nomASupprimer").textContent = `"${nom}"`;

            const modalEl = document.getElementById("confirmationModal");
            modal = new bootstrap.Modal(modalEl);
            modal.show();
        });
    });

    document.getElementById("btnConfirmerSuppression").addEventListener("click", async function () {
        if (!idASupprimer) return;

        try {
            const res = await fetch(`/api/salle/supprimer/${idASupprimer}`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ _method: "DELETE" })
            });

            const data = await res.json();
            if (data.status === "success") {
                console.log(` Salle supprimée (ID ${idASupprimer})`);
                chargerSalles();
                modal.hide();
            } else {
                console.error(" Erreur suppression :", data.message);
            }
        } catch (err) {
            console.error(" Erreur suppression :", err.message);
        }

        idASupprimer = null;
    });
}
