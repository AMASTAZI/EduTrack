function openAssignModal(apprenantId) {
    // Charger dynamiquement les options de parents
    fetch(`/admin/utilisateurs/apprenant/${apprenantId}/assign-parent/`)
      .then(res => res.json())
      .then(data => {
        document.getElementById("assignOptions").innerHTML =
          `<label>Choisir un parent</label>
           <select name="parent_id" required>${data.options}</select>`;
      });
  
    // Définir l'action du formulaire
    document.getElementById("assignForm").action = `/admin/utilisateurs/apprenant/${apprenantId}/assign-parent/`;
  
    // Ouvrir le modal
    document.getElementById("assignModal").style.display = "block";
  }
  
  document.getElementById("assignForm").addEventListener("submit", function(e) {
    e.preventDefault();
    const form = this;
    const url = form.action;
    const formData = new FormData(form);
  
    fetch(url, {
      method: "POST",
      headers: { "X-CSRFToken": getCookie("csrftoken") },
      body: formData
    })
    .then(res => res.json())
    .then(data => {
      if (data.status === "success") {
        alert(data.message);
  
        // Mettre à jour la cellule parent dans le tableau sans recharger
        const apprenantRow = document.querySelector(`tr[data-apprenant-id="${url.split("/")[3]}"] .parent-cell`);
        if (apprenantRow) {
          apprenantRow.innerHTML = `<span class="badge badge-info">${data.parent_nom}</span>`;
        }
  
        closeModal("assignModal");
      } else {
        alert(data.message);
      }
    });
  });
  