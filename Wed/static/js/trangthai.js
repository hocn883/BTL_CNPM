function chuyenTrangThai() {
    const value = document.getElementById("status_select").value;

    const divConfirmed = document.getElementById("div_xacnhan");
    const divCanceled = document.getElementById("div_dahuy");

    if (value === "xacnhan") {
        divConfirmed.classList.remove("d-none");
        divCanceled.classList.add("d-none");
    } else {
        divConfirmed.classList.add("d-none");
        divCanceled.classList.remove("d-none");
    }
}

