function datPhong(ma_phong, time_slot, date, hours) {
  // Gửi request đến API chúng ta vừa sửa
  fetch("/api/datphong", {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      "id": ma_phong,        // ID phòng
      "time_slot": time_slot, // Giờ bắt đầu
      "date": date,          // Ngày
      "hours": hours         // Số giờ hát
    })
  })
  .then(res => res.json())
  .then(data => {
    // Nếu server trả về { ok: true }
    if (data.ok) {
      // Chuyển hướng người dùng sang trang Step 3 (Hoàn tất)
      // Kèm theo các tham số để trang Step 3 hiển thị lại thông tin
      window.location.href = `/step3?id=${ma_phong}&hours=${hours}&date=${date}&time_slot=${time_slot}`;
    } else {
      // Nếu có lỗi (ví dụ format ngày sai)
      alert(data.message || "Có lỗi xảy ra, vui lòng thử lại!");
    }
  })
  .catch(err => {
    console.error("Lỗi:", err);
    alert("Lỗi kết nối đến server. Vui lòng kiểm tra mạng!");
  });
}