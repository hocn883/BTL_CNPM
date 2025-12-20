function themMon(ma_mon) {
  fetch("/api/datmon", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      "id":ma_mon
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