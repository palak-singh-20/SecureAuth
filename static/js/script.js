function togglePassword() {

    let password = document.getElementById("password");

    if (password.type === "password") {
        password.type = "text";
    } else {
        password.type = "password";
    }

}
document.addEventListener("DOMContentLoaded", function () {

    const form = document.querySelector(
        'form[action*="register"]'
    );

    if (form) {
        form.addEventListener("submit", function (event) {

            const password = document.getElementById("reg_password").value;
            const confirm = document.getElementById("confirm_password").value;

            if (password !== confirm) {
                event.preventDefault();
                alert("Passwords do not match!");
            }

        });
    }

});