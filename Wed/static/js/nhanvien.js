// Định dạng tiền tệ VNĐ
const fmt = new Intl.NumberFormat('vi-VN');

// API Thêm Món
function themMon(datPhongId, phongId) {
    const monId = document.getElementById(`food_select_${phongId}`).value;
    const soLuong = document.getElementById(`food_qty_${phongId}`).value;

    fetch('/api/them_mon', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            dat_phong_id: datPhongId,
            mon_an_id: monId,
            so_luong: soLuong
        })
    })
        .then(res => res.json())
        .then(data => {
            if (data.ok) {
                location.reload(); // Thêm món xong reload để hiện dòng mới
            } else {
                alert("Lỗi: " + data.msg);
            }
        })
        .catch(err => console.error(err));
}

// API Xóa Món (Không Reload trang)
function xoaMon(datPhongId, monId, phongId) {
    if (!confirm("Bạn có chắc muốn xóa món này khỏi đơn?")) return;

    fetch('/api/xoa_mon', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            dat_phong_id: datPhongId,
            mon_an_id: monId
        })
    })
        .then(res => res.json())
        .then(data => {
            if (data.ok) {
                // 1. Xóa dòng HTML tương ứng
                const row = document.getElementById(`item_mon_${phongId}_${monId}`);
                if (row) row.remove();

                // 2. Cập nhật các con số tiền từ dữ liệu server trả về
                if (data.new_bill) {
                    const bill = data.new_bill;
                    // Cập nhật text của các thẻ span
                    document.getElementById(`tien_phong_${phongId}`).innerText = fmt.format(bill.tien_phong) + "đ";
                    document.getElementById(`tien_an_${phongId}`).innerText = fmt.format(bill.tien_an) + "đ";
                    document.getElementById(`tong_tam_tinh_${phongId}`).innerText = fmt.format(bill.tong_tam_tinh) + "đ";
                    document.getElementById(`vat_${phongId}`).innerText = "+" + fmt.format(bill.vat) + "đ";
                    document.getElementById(`tong_thu_${phongId}`).innerText = fmt.format(bill.tong_thanh_toan) + "đ";

                    // Cập nhật giảm giá nếu có
                    const rowGiamGia = document.getElementById(`row_giam_gia_${phongId}`);
                    if (bill.giam_gia > 0) {
                        rowGiamGia.style.display = 'flex';
                        document.getElementById(`giam_gia_${phongId}`).innerText = "-" + fmt.format(bill.giam_gia) + "đ";
                    } else {
                        rowGiamGia.style.display = 'none';
                    }
                }
            } else {
                alert("Lỗi: " + data.msg);
            }
        })
        .catch(err => console.error("Lỗi kết nối:", err));
}

// API Thanh Toán
function thanhToan(datPhongId, tongTien) {
    if (!confirm(`Xác nhận thanh toán?\nKhách cần trả: ${fmt.format(tongTien)}đ`)) return;

    fetch('/api/thanh_toan_hoan_tat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({dat_phong_id: datPhongId})
    })
        .then(res => res.json())
        .then(data => {
            if (data.ok) {
                alert("Thanh toán thành công!");
                location.reload(); // Thanh toán xong bắt buộc reload để reset phòng về trống
            } else {
                alert("Lỗi: " + (data.msg || "Không thể thanh toán"));
            }
        })
        .catch(err => alert("Lỗi kết nối server"));
}

function thanhToanStripe(datPhongId, tongTien, hoaDonId) {
    fetch('/api/create-stripe-session', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            hoa_don_id: hoaDonId, // Bạn cần truyền ID hóa đơn vào đây
            amount: tongTien
        })
    })
        .then(res => res.json())
        .then(data => {
            if (data.url) {
                // Chuyển hướng khách sang trang thanh toán của Stripe
                window.location.href = data.url;
            } else {
                alert("Lỗi: " + data.error);
            }
        })
        .catch(err => console.error("Lỗi:", err));
}