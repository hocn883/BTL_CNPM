function themMon(phong_id) {
  const foodEl = document.getElementById("food");
  const qtyEl  = document.getElementById("qty");
  const mon = foodEl.value;
  const sl  = qtyEl.value;
  if (!mon || !sl) {
    alert("Vui lòng chọn món và nhập số lượng!");
    return;
  }
  else{
  fetch("/api/dat_mon", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      mon_id: mon,
      so_luong: sl,
      dp_id:phong_id
    })
  })
  .then(res => res.json())
  .then(data => {console.info(data);})

  }
}
