function datPhong(ma_phong, time_slot, date, hours) {
    // SỬA: Lấy đúng thẻ select box
    const paymentSelect = document.getElementById('payment_method');
    const paymentMethod = paymentSelect ? paymentSelect.value : 'cash';

    // Kiểm tra xem có note không, nếu không có thì gán rỗng để tránh lỗi
    const noteElement = document.querySelector('textarea[name="note"]');
    const note = noteElement ? noteElement.value : '';

    fetch("/api/datphong", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            "phong_id": ma_phong, // Lưu ý: Code Python bạn dùng data.get("phong_id") nên ở đây key phải là "phong_id", code cũ bạn để "id" coi chừng lệch key
            "time_slot": time_slot,
            "date": date,
            "hours": hours,
            'note': note,
            'payment_method': paymentMethod
        })
    })
        .then(res => res.json())
        .then(data => {
            if (data.ok) {
                // Nếu khách chọn Stripe -> Chuyển hướng thanh toán
                if (paymentMethod === 'stripe') {
                    khoiTaoThanhToanStripe(data.hoa_don_id, data.tong_tien);
                } else {
                    // Nếu thanh toán tiền mặt -> Chuyển sang trang Step 3 (Hoàn tất)
                    // Bạn cần dòng này, nếu không bấm xong nó đứng yên
                    window.location.href = `/step3?id=${ma_phong}&hours=${hours}&date=${date}&time_slot=${time_slot}`;
                }
            } else {
                alert("Lỗi: " + data.msg);
            }
        })
        .catch(err => {
            console.error("Lỗi:", err);
        });
}

function khoiTaoThanhToanStripe(hoaDonId, tongTien) {
    fetch('/api/create-stripe-session', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            hoa_don_id: hoaDonId,
            amount: tongTien
        })
    })
        .then(res => res.json())
        .then(data => {
            if (data.url) {
                // Chuyển hướng khách sang trang của Stripe
                window.location.href = data.url;
            } else {
                alert("Lỗi tạo thanh toán: " + (data.error || "Unknown"));
            }
        })
        .catch(err => {
            console.error(err);
            alert("Lỗi kết nối cổng thanh toán");
        });
}