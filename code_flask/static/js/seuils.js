document.addEventListener("DOMContentLoaded", function () {
    console.log(" Page seuils chargée !");
    chargerSeuils();
});

function chargerSeuils() {
    fetch("/api/seuils")
        .then(response => response.json())
        .then(data => {
            console.log(" Seuils chargés :", data.length);
            const tbody = document.querySelector("#seuils tbody");
            tbody.innerHTML = "";

            data.forEach(seuil => {
                const row = document.createElement("tr");
                row.innerHTML = `
                    <td>${seuil.nom_typemesure}</td>
                    <td class="correct">${seuil.correct_seuil}</td>
                    <td class="limite">${seuil.limite_seuil}</td>
                    <td>
                        <button class="btn btn-warning edit-btn" data-id="${seuil.id_seuil}" data-correct="${seuil.correct_seuil}" data-limite="${seuil.limite_seuil}">Modifier</button>
                    </td>
                `;
                tbody.appendChild(row);
            });

            ajouterEventListeners();
        })
        .catch(error => {
            console.error(" Erreur chargement seuils :", error.message);
        });
}

function ajouterEventListeners() {
    document.querySelectorAll(".edit-btn").forEach(btn => {
        btn.addEventListener("click", function () {
            const id = this.dataset.id;
            const row = this.closest("tr");
            const tdCorrect = row.querySelector("td.correct");
            const tdLimite = row.querySelector("td.limite");

            const ancienneCorrect = tdCorrect.textContent;
            const ancienneLimite = tdLimite.textContent;

            tdCorrect.innerHTML = `<input type="number" class="form-control form-control-sm" value="${ancienneCorrect}" id="edit-correct-${id}">`;
            tdLimite.innerHTML = `<input type="number" class="form-control form-control-sm" value="${ancienneLimite}" id="edit-limite-${id}">`;

            this.style.display = "none";

            const tdActions = this.parentElement;
            const btnValider = document.createElement("button");
            btnValider.textContent = "Confirmer";
            btnValider.className = "btn btn-success btn-sm me-1";

            const btnAnnuler = document.createElement("button");
            btnAnnuler.textContent = "Annuler";
            btnAnnuler.className = "btn btn-secondary btn-sm";

            tdActions.appendChild(btnValider);
            tdActions.appendChild(btnAnnuler);

            btnValider.addEventListener("click", () => {
                const nouvelleCorrect = document.getElementById(`edit-correct-${id}`).value;
                const nouvelleLimite = document.getElementById(`edit-limite-${id}`).value;

                fetch(`/api/seuil/modifier/${id}`, {
                    method: "PUT",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        correct_seuil: nouvelleCorrect,
                        limite_seuil: nouvelleLimite
                    })
                })
                    .then(response => response.json())
                    .then(data => {
                        if (data.status === "success") {
                            tdCorrect.textContent = nouvelleCorrect;
                            tdLimite.textContent = nouvelleLimite;
                            console.log(` Seuil ${id} modifié : Correct=${nouvelleCorrect}, Limite=${nouvelleLimite}`);
                        } else {
                            console.error(" Erreur API :", data.message);
                            alert(data.message || "Erreur");
                            tdCorrect.textContent = ancienneCorrect;
                            tdLimite.textContent = ancienneLimite;
                        }
                        resetActions();
                    })
                    .catch(error => {
                        console.error(" Erreur modification :", error.message);
                        alert("Erreur modification: " + error.message);
                        tdCorrect.textContent = ancienneCorrect;
                        tdLimite.textContent = ancienneLimite;
                        resetActions();
                    });

                function resetActions() {
                    btnValider.remove();
                    btnAnnuler.remove();
                    btn.style.display = "inline-block";
                }
            });

            btnAnnuler.addEventListener("click", () => {
                tdCorrect.textContent = ancienneCorrect;
                tdLimite.textContent = ancienneLimite;
                btnValider.remove();
                btnAnnuler.remove();
                btn.style.display = "inline-block";
            });
        });
    });
}
