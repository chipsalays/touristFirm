// Живой поиск по турам (только при Enter)
document.addEventListener("DOMContentLoaded", function () {
    var searchInput = document.querySelector("[name='search']");
    if (!searchInput) return;

    searchInput.addEventListener("keypress", function (e) {
        if (e.key === "Enter") {
            var form = searchInput.closest("form");
            if (form) {
                form.submit();
            }
        }
    });
});
