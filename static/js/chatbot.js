// Простой чат-бот для ответов на вопросы по турам
document.addEventListener("DOMContentLoaded", function () {
    var chatBtn = document.getElementById("chatbot-toggle");
    var chatWindow = document.getElementById("chatbot-window");
    var chatInput = document.getElementById("chatbot-input");
    var chatMessages = document.getElementById("chatbot-messages");
    var chatSend = document.getElementById("chatbot-send");

    if (!chatBtn || !chatWindow) return;

    // Открыть/закрыть чат
    chatBtn.addEventListener("click", function () {
        chatWindow.classList.toggle("d-none");
        if (!chatWindow.classList.contains("d-none")) {
            chatInput.focus();
        }
    });

    // Отправить сообщение
    function sendMessage() {
        var text = chatInput.value.trim();
        if (!text) return;

        addMessage(text, "user");
        chatInput.value = "";

        setTimeout(function () {
            var reply = getBotReply(text);
            addMessage(reply, "bot");
        }, 300);
    }

    chatSend.addEventListener("click", sendMessage);
    chatInput.addEventListener("keypress", function (e) {
        if (e.key === "Enter") sendMessage();
    });

    function addMessage(text, sender) {
        var div = document.createElement("div");
        div.className = "chat-message chat-" + sender;
        div.textContent = text;
        chatMessages.appendChild(div);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function getBotReply(text) {
        var lower = text.toLowerCase();

        if (lower.indexOf("цена") !== -1 || lower.indexOf("стоим") !== -1 || lower.indexOf("сколько") !== -1) {
            return "Цены на туры от 48 000 до 180 000 рублей. Всё зависит от страны, отеля и длительности. Посмотрите каталог туров на главной странице!";
        }
        if (lower.indexOf("стран") !== -1 || lower.indexOf("куда") !== -1 || lower.indexOf("направлен") !== -1) {
            return "Мы предлагаем туры в Турцию, Египет, Таиланд, ОАЭ, Мальдивы, Кубу, Грецию, Италию и другие страны!";
        }
        if (lower.indexOf("включен") !== -1 || lower.indexOf("питан") !== -1 || lower.indexOf("еда") !== -1) {
            return "У нас есть разные типы питания: завтрак, полупансион, полный пансион, всё включено, ультра всё включено.";
        }
        if (lower.indexOf("оплат") !== -1 || lower.indexOf("плат") !== -1) {
            return "Оплата производится после подтверждения брони агентом. Вы можете оплатить тур в панели агента.";
        }
        if (lower.indexOf("брон") !== -1 || lower.indexOf("заказ") !== -1) {
            return "Чтобы забронировать тур, выберите его в каталоге и нажмите кнопку «Забронировать». Статус будет: создана → на рассмотрении → подтверждена → оплачена.";
        }
        if (lower.indexOf("ваучер") !== -1 || lower.indexOf("документ") !== -1) {
            return "После оплаты агент загружает для вас ваучер в формате PDF или DOCX. Вы сможете скачать его из раздела «Мои брони».";
        }
        if (lower.indexOf("привет") !== -1 || lower.indexOf("здравств") !== -1 || lower.indexOf("добрый") !== -1) {
            return "Здравствуйте! Я бот турфирмы TurFirm. Спрашивайте о турах, ценах, бронировании или оплате!";
        }
        if (lower.indexOf("спасибо") !== -1 || lower.indexOf("благодар") !== -1) {
            return "Пожалуйста! Обращайтесь, если будут ещё вопросы.";
        }
        if (lower.indexOf("отел") !== -1 || lower.indexOf("номер") !== -1 || lower.indexOf("звезд") !== -1) {
            return "У нас отели от 4 до 5 звёзд: Rixos Premium, Maxx Royal, Banyan Tree, Atlantis The Palm и другие.";
        }
        if (lower.indexOf("дата") !== -1 || lower.indexOf("когда") !== -1 || lower.indexOf("месяц") !== -1) {
            return "Туры доступны с мая по декабрь 2026 года. Точные даты указаны на странице каждого тура.";
        }
        if (lower.indexOf("help") !== -1 || lower.indexOf("помощ") !== -1 || lower.indexOf("что ты умеешь") !== -1) {
            return "Я могу ответить на вопросы о: ценах, странах, питании, бронировании, оплате, ваучерах, отелях и датах туров. Просто спросите!";
        }

        return "Извините, я пока не знаю, как ответить на этот вопрос. Попробуйте спросить о ценах, странах, бронировании или отелях.";
    }
});
