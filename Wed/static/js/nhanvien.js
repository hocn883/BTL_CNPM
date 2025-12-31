
const fmt = new Intl.NumberFormat('vi-VN');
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
            location.reload();
        } else {
            alert("Lỗi: " + data.msg);
        }
    })
    .catch(err => console.error(err));
}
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

            const row = document.getElementById(`item_mon_${phongId}_${monId}`);
            if (row) row.remove();


            if (data.new_bill) {
                const bill = data.new_bill;

                document.getElementById(`tien_phong_${phongId}`).innerText = fmt.format(bill.tien_phong) + "đ";
                document.getElementById(`tien_an_${phongId}`).innerText = fmt.format(bill.tien_an) + "đ";
                document.getElementById(`tong_tam_tinh_${phongId}`).innerText = fmt.format(bill.tong_tam_tinh) + "đ";
                document.getElementById(`vat_${phongId}`).innerText = "+" + fmt.format(bill.vat) + "đ";
                document.getElementById(`tong_thu_${phongId}`).innerText = fmt.format(bill.tong_thanh_toan) + "đ";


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
            location.reload();
        } else {
            alert("Lỗi: " + (data.msg || "Không thể thanh toán"));
        }
    })
    .catch(err => alert("Lỗi kết nối server"));
}