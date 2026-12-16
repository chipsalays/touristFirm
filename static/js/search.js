// Живой поиск по турам
document.addEventListener("DOMContentLoaded", function () {
    var searchInput = document.querySelector("[name='search']");
    if (!searchInput) return;

    var debounceTimer;
    searchInput.addEventListener("input", function () {
        clearTimeout(debounceTimer);
        var query = this.value.trim();

        debounceTimer = setTimeout(function () {
            if (query.length >= 2) {
                var url = new URL(window.location.href);
                url.searchParams.set("search", query);
                window.location.href = url.toString();
            } else if (query.length === 0) {
                var url = new URL(window.location.href);
                url.searchParams.delete("search");
                window.location.href = url.toString();
            }
        }, 500);
    });
});
