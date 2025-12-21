document.addEventListener("click", function (e) {
  // === ADD ===
  const btnAdd = e.target.closest(".js-add");
  if (btnAdd) {
    const card = btnAdd.closest(".card-body");

    const foodSelect = card.querySelector(".js-food");
    const qtyInput = card.querySelector(".js-qty");
    const list = card.querySelector(".js-food-list");

    const foodId = foodSelect.value;
    if (!foodId) return;

    const qtyAdd = parseInt(qtyInput.value, 10) || 1;
    const opt = foodSelect.options[foodSelect.selectedIndex];
    const foodName = opt.dataset.name || opt.textContent.trim(); // fallback

    let li = list.querySelector(`li[data-id="${foodId}"]`);

    if (!li) {
      li = document.createElement("li");
      li.dataset.id = foodId;
      li.dataset.qty = "0";
      li.className = "d-flex align-items-center justify-content-between gap-2 py-1";

      // text
      const span = document.createElement("span");
      span.className = "js-food-text";

      // delete button
      const del = document.createElement("button");
      del.type = "button";
      del.className = "btn btn-sm btn-outline-danger rounded-pill js-remove";
      del.textContent = "×";

      li.appendChild(span);
      li.appendChild(del);
      list.appendChild(li);
    }

    li.dataset.qty = String((parseInt(li.dataset.qty, 10) || 0) + qtyAdd);
    li.querySelector(".js-food-text").textContent = `${foodName} x${li.dataset.qty}`;

    qtyInput.value = 1;
    return;
  }

  // === REMOVE ===
  const btnRemove = e.target.closest(".js-remove");
  if (btnRemove) {
    const li = btnRemove.closest("li[data-id]");
    if (li) li.remove();
  }
});