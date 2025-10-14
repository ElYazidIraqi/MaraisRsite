document.addEventListener("DOMContentLoaded", function () {
    console.log(" Page alarmes chargée");
    chargerAlarmes();

    document.getElementById("ajouterAlarmeBtn").addEventListener("click", function () {
        document.getElementById("nomNouvelleAlarme").style.display = "inline-block";
        document.getElementById("selectSalle").style.display = "inline-block";
        document.getElementById("confirmerAjoutAlarme").style.display = "inline-block";
        chargerSalles();
    });

    document.getElementById("confirmerAjoutAlarme").addEventListener("click", function () {
        const nom = document.getElementById("nomNouvelleAlarme").value.trim();
        const idSalle = document.getElementById("selectSalle").value;

        if (!nom || !idSalle) {
            alert("Veuillez remplir les champs vides !");
            return;
            
        }

        fetch("/api/alarme/ajouter", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ identifiant_alarme: nom, id_salle: idSalle })
        })
            .then(res => res.json())
            .then(data => {
                if (data.status === "success") {
                    console.log(" Alarme ajoutée avec succès");
                    chargerAlarmes();
                    document.getElementById("nomNouvelleAlarme").value = "";
                    document.getElementById("nomNouvelleAlarme").style.display = "none";
                    document.getElementById("selectSalle").style.display = "none";
                    document.getElementById("confirmerAjoutAlarme").style.display = "none";
                } else {
                    console.error(" Erreur ajout :", data.message);
                }
            })
            .catch(err => console.error(" Erreur ajout :", err.message));
    });
});

function chargerAlarmes() {
    fetch("/api/alarmes")
        .then(res => res.json())
        .then(data => {
            console.log("🔁 Alarmes chargées :", data.length);
            const tbody = document.querySelector("#alarmes tbody");
            tbody.innerHTML = "";

            data.forEach(a => {
                const row = document.createElement("tr");
                row.innerHTML = `
                    <td class="nom">${a.identifiant_alarme}</td>
                    <td>${a.nom_emplacement || 'Salle inconnue'}</td>
                    <td>
                        <button class="btn btn-warning edit-btn" data-id="${a.id_alarme}" data-nom="${a.identifiant_alarme}">Modifier</button>
                        <button class="btn btn-danger delete-btn" data-id="${a.id_alarme}">Supprimer</button>
                        <button class="btn btn-primary trigger-btn" data-id="${a.id_alarme}">Changer d'état</button>
                    </td>
                `;
                tbody.appendChild(row);
            });

            ajouterEventListeners();
        })
        .catch(err => console.error(" Erreur chargement alarmes :", err.message));
}

function chargerSalles() {
    fetch("/api/salles")
        .then(res => res.json())
        .then(data => {
            console.log(" Salles disponibles :", data.length);
            const select = document.getElementById("selectSalle");
            select.innerHTML = "<option value=''>-- Choisir une salle --</option>";
            data.forEach(s => {
                const option = document.createElement("option");
                option.value = s.id_emplacement;
                option.textContent = s.nom_emplacement;
                select.appendChild(option);
            });
        })
        .catch(err => console.error(" Erreur chargement salles :", err.message));
}

function ajouterEventListeners() {
    // Modification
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

                fetch(`/api/alarme/modifier/${id}`, {
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ nouveau_nom: nouveauNom })
                })
                    .then(res => res.json())
                    .then(data => {
                        if (data.status === "success") {
                            tdNom.textContent = nouveauNom;
                            console.log(` Alarme ${id} renommée en "${nouveauNom}"`);
                        } else {
                            console.error(" Erreur modification :", data.message);
                            tdNom.textContent = ancienNom;
                        }
                        btnValider.remove();
                        btnAnnuler.remove();
                        btnSupprimer.style.display = "inline-block";
                        btn.style.display = "inline-block";
                    })
                    .catch(err => {
                        console.error(" Erreur modification :", err.message);
                        tdNom.textContent = ancienNom;
                        btnValider.remove();
                        btnAnnuler.remove();
                        btnSupprimer.style.display = "inline-block";
                        btn.style.display = "inline-block";
                    });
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

    // Suppression avec modale
    let modal;
    let idASupprimer = null;
    document.querySelectorAll(".delete-btn").forEach(btn => {
        btn.addEventListener("click", function () {
            idASupprimer = this.dataset.id;
            const row = this.closest("tr");
            const nom = row.querySelector("td.nom").textContent;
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
            const response = await fetch(`/api/alarme/supprimer/${idASupprimer}`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ _method: "DELETE" })
            });

            const data = await response.json();
            if (data.status === "success") {
                console.log(` Alarme supprimée (ID ${idASupprimer})`);
                chargerAlarmes();
                modal.hide();
            } else {
                console.error(" Erreur suppression :", data.message);
            }
        } catch (error) {
            console.error(" Erreur suppression :", error.message);
        }

        idASupprimer = null;
    });

    // Déclenchement MQTT
    document.querySelectorAll(".trigger-btn").forEach(btn => {
        btn.addEventListener("click", function () {
            const id = this.dataset.id;

            fetch(`/api/alarme/declencher/${id}`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ commande: "toggle" })
            })
                .then(async res => {
                    const contentType = res.headers.get("content-type");
                    const text = await res.text();

                    if (!res.ok) throw new Error("Erreur HTTP: " + text);
                    if (!contentType || !contentType.includes("application/json")) {
                        throw new Error("Réponse non JSON: " + text);
                    }

                    return JSON.parse(text);
                })
                .then(data => {
                    console.log(` Alarme ${id} déclenchée : ${data.message}`);
                })
                .catch(err => {
                    console.error(" Erreur déclenchement :", err.message);
                });
        });
    });
}
