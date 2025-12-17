function datPhong(ma_phong,time_slot,date,hours) {
  fetch("/api/datphong", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      "id":ma_phong,
      "time_slot":time_slot,
      "date":date,
      "hours":hours
    })
  })
  .then(res => res.json())
  .then(data => {
    console.log("Server trả về:", data);
  })
  .catch(err => {
    console.error("Lỗi:", err);
  });
}