// Déclenche le code JS une fois que le HTML est totalement chargé
document.addEventListener("DOMContentLoaded", function () {
    console.log(" Page sondes chargée !"); // Log pour vérifier que le JS s'exécute

    chargerSondes(); // Appelle l'API pour afficher les sondes dans le tableau

    // Bouton "Ajouter une sonde"
    document.getElementById("ajouterSondeBtn").addEventListener("click", function () {
        // Affiche les champs de formulaire cachés
        document.getElementById("nomNouvelleSonde").style.display = "inline-block";
        document.getElementById("selectEmplacement").style.display = "inline-block";
        document.getElementById("confirmerAjoutSonde").style.display = "inline-block";

        // Charge les emplacements depuis le serveur (API)
        chargerListeEmplacements();
    });

    // Bouton "Confirmer" l'ajout d'une sonde
    document.getElementById("confirmerAjoutSonde").addEventListener("click", function () {
        const nom = document.getElementById("nomNouvelleSonde").value.trim();
        const emplacementId = document.getElementById("selectEmplacement").value;

        if (!nom) {
            alert("Nom vide !");
            return;
        }

        if (!emplacementId) {
            alert("Veuillez choisir un emplacement !");
            return;
        }

        // Envoie les données via POST au backend
        fetch("/api/sonde/ajouter", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                identifiant_sonde: nom,
                id_emplacement: emplacementId
            })
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    console.log(`Sonde ajoutée : ${nom}`);
                    chargerSondes(); // Recharge le tableau

                    // Reset champs + cache les éléments
                    document.getElementById("nomNouvelleSonde").value = "";
                    document.getElementById("selectEmplacement").value = "";
                    document.getElementById("nomNouvelleSonde").style.display = "none";
                    document.getElementById("selectEmplacement").style.display = "none";
                    document.getElementById("confirmerAjoutSonde").style.display = "none";
                } else {
                    console.error(" Erreur ajout :", data.message);
                }
            })
            .catch(err => {
                console.error(" Erreur ajout :", err.message);
            });
    });
});

// Fonction pour charger et afficher les sondes
function chargerSondes() {
    fetch("/api/sondes")
        .then(res => res.json())
        .then(data => {
            console.log(" Sondes chargées :", data.length);
            const tbody = document.querySelector("#sondes tbody");
            tbody.innerHTML = "";

            data.forEach(s => {
                const row = document.createElement("tr");
                row.innerHTML = `
                    <td class="nom">${s.identifiant_sonde}</td>
                    <td>${s.nom_emplacement}</td>
                    <td>
                        <button class="btn btn-warning edit-btn" data-id="${s.id_sonde}" data-nom="${s.identifiant_sonde}">Modifier</button>
                        <button class="btn btn-danger delete-btn" data-id="${s.id_sonde}">Supprimer</button>
                    </td>
                `;
                tbody.appendChild(row);
            });

            ajouterEventListeners(); // Active les boutons modif/suppr
        })
        .catch(err => {
            console.error(" Erreur chargement sondes :", err.message);
        });
}

// Charge les options d'emplacement dans le <select>
function chargerListeEmplacements() {
    fetch("/api/emplacements")
        .then(res => res.json())
        .then(data => {
            console.log(" Emplacements chargés :", data.length);
            const select = document.getElementById("selectEmplacement");
            select.innerHTML = "<option value=''>-- Choisir un emplacement --</option>";
            data.forEach(e => {
                const option = document.createElement("option");
                option.value = e.id_emplacement;
                option.textContent = e.nom_emplacement;
                select.appendChild(option);
            });
        })
        .catch(err => {
            console.error(" Erreur chargement emplacements :", err.message);
        });
}

// Gère les clics sur "Modifier" et "Supprimer"
function ajouterEventListeners() {
    document.querySelectorAll(".edit-btn").forEach(btn => {
        btn.addEventListener("click", function () {
            const id = this.dataset.id;
            const row = this.closest("tr");
            const tdNom = row.querySelector("td.nom");
            const ancienNom = tdNom.textContent;

            tdNom.innerHTML = `<input type="text" class="form-control form-control-sm" value="${ancienNom}" id="edit-input-${id}">`;

            this.style.display = "none";
            const btnSupprimer = row.querySelector(".delete-btn");
            btnSupprimer.style.display = "none";

            const btnValider = document.createElement("button");
            btnValider.textContent = "Confirmer";
            btnValider.className = "btn btn-success btn-sm me-1";

            const btnAnnuler = document.createElement("button");
            btnAnnuler.textContent = "Annuler";
            btnAnnuler.className = "btn btn-secondary btn-sm";

            const tdActions = this.parentElement;
            tdActions.appendChild(btnValider);
            tdActions.appendChild(btnAnnuler);

            btnValider.addEventListener("click", () => {
                const nouveauNom = document.getElementById(`edit-input-${id}`).value;

                fetch(`/api/sonde/modifier/${id}`, {
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ nouveau_nom: nouveauNom })
                })
                    .then(res => res.json())
                    .then(data => {
                        if (data.status === "success") {
                            tdNom.textContent = nouveauNom;
                            console.log(` Sonde ${id} renommée en \"${nouveauNom}\"`);
                        } else {
                            tdNom.textContent = ancienNom;
                            console.error(" Erreur modification :", data.message);
                            alert(data.message || "Erreur");
                        }
                        reset();
                    })
                    .catch(err => {
                        tdNom.textContent = ancienNom;
                        console.error("Erreur modification :", err.message);
                        alert("Erreur modification: " + err.message);
                        reset();
                    });

                function reset() {
                    btnValider.remove();
                    btnAnnuler.remove();
                    btnSupprimer.style.display = "inline-block";
                    btn.style.display = "inline-block";
                }
            });

            btnAnnuler.addEventListener("click", () => {
                tdNom.textContent = ancienNom;
                btnValider.remove();
                btnAnnuler.remove();
                btnSupprimer.style.display = "inline-block";
                btn.style.display = "inline-block";
            });
        });
    });

    let modal;
    let idASupprimer = null;

    document.querySelectorAll(".delete-btn").forEach(btn => {
        btn.addEventListener("click", function () {
            idASupprimer = this.dataset.id;
            const row = this.closest("tr");
            const nom = row.querySelector("td.nom").textContent;
            console.log(` Suppression demandée pour la sonde : ${nom} (ID ${idASupprimer})`);

            document.getElementById("nomASupprimer").textContent = `\"${nom}\"`;
            const modalEl = document.getElementById("confirmationModal");
            modal = new bootstrap.Modal(modalEl);
            modal.show();
        });
    });

    document.getElementById("btnConfirmerSuppression").addEventListener("click", async function () {
        if (!idASupprimer) return;

        try {
            const response = await fetch(`/api/sonde/supprimer/${idASupprimer}`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ _method: "DELETE" })
            });

            const data = await response.json();
            if (data.status === "success") {
                console.log(` Sonde ${idASupprimer} supprimée avec succès`);
                chargerSondes();
                modal.hide();
            } else {
                console.error("Erreur suppression :", data.message);
                alert(data.message || "Erreur lors de la suppression");
            }
        } catch (error) {
            console.error(" Erreur suppression :", error.message);
            alert("Erreur: " + error.message);
        }

        idASupprimer = null;
    });
}
