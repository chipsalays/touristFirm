// Валидация формы регистрации на клиенте
document.addEventListener("DOMContentLoaded", function () {
    var form = document.querySelector("form[method='post']");
    if (!form) return;

    var action = form.getAttribute("action") || "";

    // Регистрация
    if (action.indexOf("register") !== -1) {
        validateRegistration(form);
    }

    // Создание тура
    if (action.indexOf("create") !== -1 || action.indexOf("edit") !== -1) {
        validateTourForm(form);
    }
});

function validateRegistration(form) {
    var password = form.querySelector("[name='password1']");
    var password2 = form.querySelector("[name='password2']");
    var username = form.querySelector("[name='username']");
    var email = form.querySelector("[name='email']");

    if (!password) return;

    password.addEventListener("input", function () {
        checkPasswordStrength(this.value, password);
    });

    form.addEventListener("submit", function (e) {
        var valid = true;

        if (username && !username.value.trim()) {
            showError(username, "Имя пользователя не может быть пустым");
            valid = false;
        }

        if (email && !validateEmail(email.value)) {
            showError(email, "Введите корректный email");
            valid = false;
        }

        if (password.value.length < 8) {
            showError(password, "Пароль должен быть не менее 8 символов");
            valid = false;
        }

        if (password.value !== password2.value) {
            showError(password2, "Пароли не совпадают");
            valid = false;
        }

        if (!valid) {
            e.preventDefault();
        }
    });
}

function checkPasswordStrength(password, input) {
    var feedback = input.nextElementSibling;
    if (!feedback || !feedback.classList.contains("invalid-feedback")) {
        feedback = document.createElement("div");
        feedback.className = "invalid-feedback";
        input.parentNode.insertBefore(feedback, input.nextSibling);
    }

    if (password.length === 0) {
        feedback.textContent = "";
        input.classList.remove("is-invalid");
        return;
    }

    var hasNumber = /\d/.test(password);
    var hasLetter = /[a-zA-Zа-яА-Я]/.test(password);
    var hasSpecial = /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password);

    if (password.length < 8) {
        feedback.textContent = "Минимум 8 символов";
        input.classList.add("is-invalid");
    } else if (!hasNumber || !hasLetter) {
        feedback.textContent = "Пароль должен содержать буквы и цифры";
        input.classList.add("is-invalid");
    } else {
        feedback.textContent = "";
        input.classList.remove("is-invalid");
    }
}

function validateTourForm(form) {
    var price = form.querySelector("[name='price']");
    var from = form.querySelector("[name='available_from']");
    var to = form.querySelector("[name='available_to']");

    if (price) {
        price.addEventListener("input", function () {
            if (this.value && parseFloat(this.value) <= 0) {
                this.classList.add("is-invalid");
            } else {
                this.classList.remove("is-invalid");
            }
        });
    }

    form.addEventListener("submit", function (e) {
        var valid = true;

        if (from && to && from.value && to.value) {
            if (new Date(to.value) < new Date(from.value)) {
                e.preventDefault();
                alert("Дата окончания не может быть раньше даты начала");
                return;
            }
        }

        if (price && price.value && parseFloat(price.value) <= 0) {
            e.preventDefault();
            alert("Цена должна быть больше нуля");
            return;
        }
    });
}

function validateEmail(email) {
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function showError(input, message) {
    input.classList.add("is-invalid");
    var feedback = input.nextElementSibling;
    if (feedback && feedback.classList.contains("invalid-feedback")) {
        feedback.textContent = message;
    } else {
        feedback = document.createElement("div");
        feedback.className = "invalid-feedback";
        feedback.textContent = message;
        input.parentNode.insertBefore(feedback, input.nextSibling);
    }
}
