(function () {
  const valueEl = document.getElementById("guest-value");
  const minusEl = document.getElementById("guest-minus");
  const plusEl = document.getElementById("guest-plus");
  let value = parseInt(valueEl.value, 10);
  if (isNaN(value)) value = 2;

  function render() {
    valueEl.value = value;
  }

  minusEl.addEventListener("click", function () {
    if (value > 1) {
      value--;
      render();
    }
  });

  plusEl.addEventListener("click", function () {
    if (value < 20) {
      value++;
      render();
    }
  });
  render();
})();