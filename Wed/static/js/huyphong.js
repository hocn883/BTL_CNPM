function huyPhong(huyphongId) {
  if (!confirm("Bạn có chắc muốn hủy phòng không?")) return;

  fetch(`/api/huyphong/${huyphongId}/delete`, {
    method: "POST"
  })
  .then(r => r.json())
  .then(data => {
    if (!data.ok) {
      alert(data.message || "Xóa thất bại");
      return;
    }
    location.reload();
  })
  .catch(() => alert("Lỗi server"));
}