// Примитивный ИИ для чат-бота турфирмы
document.addEventListener("DOMContentLoaded", function () {
    var chatBtn = document.getElementById("chatbot-toggle");
    var chatWindow = document.getElementById("chatbot-window");
    var chatInput = document.getElementById("chatbot-input");
    var chatMessages = document.getElementById("chatbot-messages");
    var chatSend = document.getElementById("chatbot-send");
    var chatClose = document.getElementById("chatbot-close");

    if (!chatBtn || !chatWindow) return;

    // История сообщений (контекст)
    var messageHistory = [];
    var currentTopic = null;

    // Открыть/закрыть чат
    chatBtn.addEventListener("click", function () {
        if (chatWindow.style.display === "none" || chatWindow.style.display === "") {
            chatWindow.style.display = "flex";
        } else {
            chatWindow.style.display = "none";
        }
        if (chatWindow.style.display === "flex") {
            chatInput.focus();
        }
    });

    if (chatClose) {
        chatClose.addEventListener("click", function () {
            chatWindow.style.display = "none";
        });
    }

    // Быстрые кнопки
    var quickQuestions = [
        { text: "🔥 Горячие туры", query: "горячие туры" },
        { text: "🌍 Топ направлений", query: "топ направлений" },
        { text: "💰 Цены", query: "цены" },
        { text: "📋 Как забронировать", query: "как забронировать" },
        { text: "🔄 Возврат", query: "возврат" },
    ];

    var quickContainer = document.createElement("div");
    quickContainer.className = "chat-quick-buttons";
    quickContainer.style.cssText = "padding: 8px; display: flex; flex-wrap: wrap; gap: 4px; border-top: 1px solid #e9ecef;";

    quickQuestions.forEach(function (q) {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "btn btn-sm btn-outline-primary";
        btn.style.cssText = "font-size: 0.75rem; padding: 2px 8px; white-space: nowrap;";
        btn.textContent = q.text;
        btn.addEventListener("click", function () {
            addMessage(q.text, "user");
            setTimeout(function () {
                var reply = getAIReply(q.query);
                addMessage(reply, "bot");
                currentTopic = null;
            }, 300);
        });
        quickContainer.appendChild(btn);
    });

    var chatInputDiv = document.querySelector(".chatbot-input");
    if (chatInputDiv) {
        chatInputDiv.parentNode.insertBefore(quickContainer, chatInputDiv);
    }

    function sendMessage() {
        var text = chatInput.value.trim();
        if (!text) return;

        addMessage(text, "user");
        chatInput.value = "";

        setTimeout(function () {
            var reply = getAIReply(text);
            addMessage(reply, "bot");
            currentTopic = null;
        }, 400);
    }

    if (chatSend) chatSend.addEventListener("click", sendMessage);
    if (chatInput) {
        chatInput.addEventListener("keypress", function (e) {
            if (e.key === "Enter") sendMessage();
        });
    }

    function addMessage(text, sender) {
        var div = document.createElement("div");
        div.className = "chat-message chat-" + sender;
        div.textContent = text;
        chatMessages.appendChild(div);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        messageHistory.push({ role: sender, text: text });
    }

    // === Примитивный ИИ ===
    function getAIReply(text) {
        var lower = text.toLowerCase().replace(/[?.!,;:"]/g, "");
        var words = lower.split(" ");
        var score = {};

        // База знаний
        var knowledge = {
            "горячие туры": {
                score: 0,
                answer: "Сейчас горячие туры: Турция, Египет, ОАЭ. Цены от 48 000 ₽. Что вас интересует — страна, отель или цена?",
                tags: ["турция", "египет", "оаэ", "горяч", "топ", "популярн", "лучш"]
            },
            "цены": {
                score: 0,
                answer: "Цены на туры от 48 000 до 180 000 ₽. Всё зависит от страны и отеля. Турция и Египет — от 48 000 ₽, Мальдивы — от 120 000 ₽. Что вас интересует?",
                tags: ["цена", "стоим", "сколько", "рубл", "дешёв", "дешев", "дешевл", "дорож", "сколько стоит"]
            },
            "страны направления": {
                score: 0,
                answer: "Мы предлагаем: Турция, Египет, Таиланд, ОАЭ, Мальдивы, Куба, Греция, Италия. Какие страны вас интересуют?",
                tags: ["стран", "направлен", "куда летет", "куда полетет", "в какую стран"]
            },
            "питание": {
                score: 0,
                answer: "Типы питания: завтрак, полупансион (завтрак+ужин), полный пансион (3 приёма), всё включено, ультра всё включено. Что вас интересует?",
                tags: ["питан", "еда", "завтрак", "полупансион", "всё включено", "ультра включено", "пансион", "ресторан", "бар"]
            },
            "бронирование": {
                score: 0,
                answer: "Чтобы забронировать: 1) Выберите тур в каталоге. 2) Нажмите «Забронировать». 3) Агент подтвердит. 4) Отметьте оплату. Готовы забронировать?",
                tags: ["брон", "заказ", "оформ", "зарезервироват", "купит тур", "купить"]
            },
            "оплата": {
                score: 0,
                answer: "Оплата после подтверждения агентом. В панели агента можно оплатить тур. Доступные способы: банковская карта, наличные. Нужна помощь с оплатой?",
                tags: ["оплат", "плат", "карт", "наличн", "перевод", "рассрочк", "кредит"]
            },
            "возврат": {
                score: 0,
                answer: "Бронь можно отменить со статусом «на рассмотрении» или «создана». Зайдите в «Мои брони» → «Отменить». После оплаты возврат через агента. Нужна помощь?",
                tags: ["возврат", "отмен", "вернуть", "анул", "не нужн", "передумал", "отмена"]
            },
            "ваучер": {
                score: 0,
                answer: "После оплаты агент загружает ваучер в PDF или DOCX. Скачать его можно в разделе «Мои брони». Нужна помощь с ваучером?",
                tags: ["ваучер", "документ", "билет", "подтвержден", "pdf"]
            },
            "отели": {
                score: 0,
                answer: "У нас отели от 4 до 5 звёзд: Rixos Premium, Maxx Royal, Banyan Tree, Atlantis The Palm, Hilton. Какая категория вас интересует?",
                tags: ["отел", "номер", "звезд", "звезда", "рейтинг", "комфорт", "люкс", "роскош"]
            },
            "даты": {
                score: 0,
                answer: "Туры доступны с мая по декабрь 2026 года. Точные даты — на странице каждого тура. Планируете отпуск?",
                tags: ["дата", "когда", "месяц", "сезон", "лет", "зим", "август", "январ"]
            },
            "дети": {
                score: 0,
                answer: "Да, у нас есть туры для семей с детьми! Отели предлагают kids-клубы, детские бассейны, анимацию. Для детей до 6 лет часто бесплатно. Ищете тур для детей?",
                tags: ["дитя", "ребен", "семья", "малыш", "младен", "подросток"]
            },
            "виза": {
                score: 0,
                answer: "Для Турции и Египта — безвизовый въезд для граждан РФ. Для ОАЭ — безвиз. Для Таиланда — безвиз до 30 дней. Для Кубы и Мальдив — безвиз. Нужна ли виза — зависит от страны.",
                tags: ["виз", "документы", "паспорт", "оформить", "разрешен"]
            },
            "трансфер": {
                score: 0,
                answer: "Трансфер аэропорт-отель включён во все туры. Автобусный или индивидуальный — зависит от пакета. Нужен трансфер?",
                tags: ["трансфер", "аэропорт", "встречат", "увозит", "такси", "самолет", "перелет", "рейс"]
            },
            "погода": {
                score: 0,
                answer: "Турция — весна/осень, Египет — круглый год, ОАЭ — октябрь-апрель, Таиланд — ноябрь-март, Мальдивы — ноябрь-апрель. Какая страна вас интересует?",
                tags: ["погод", "температур", "жарко", "холод", "дождь", "солнц", "климат"]
            },
            "скидки": {
                score: 0,
                answer: "Скидки действуют на раннее бронирование (за 2-3 месяца) и last minute (за 1-2 недели). Также скидки для групп от 4 человек. Когда планируете поездку?",
                tags: ["скидк", "акци", "промокод", "бонус", "персональн", "программа лояльности"]
            },
            "медицина": {
                score: 0,
                answer: "В большинстве туров страховка включена. Для ОАЭ и Турции — базовая медицинская страховка. Для Мальдив и Кубы — рекомендуем расширенную. Нужна медицинская страховка?",
                tags: ["медицин", "страховк", "больниц", "врач", "здрав", "лекарст", "болезн", "прививк"]
            }
        };

        // Считаем сходство для каждой категории
        for (var key in knowledge) {
            knowledge[key].score = 0;
            for (var i = 0; i < words.length; i++) {
                for (var j = 0; j < knowledge[key].tags.length; j++) {
                    if (words[i].indexOf(knowledge[key].tags[j]) !== -1 ||
                        knowledge[key].tags[j].indexOf(words[i]) !== -1) {
                        knowledge[key].score += 2;
                    }
                }
            }
            // Проверяем целые фразы
            for (var j = 0; j < knowledge[key].tags.length; j++) {
                if (lower.indexOf(knowledge[key].tags[j]) !== -1) {
                    knowledge[key].score += 3;
                }
            }
        }

        // Неходим лучшую категорию
        var bestMatch = null;
        var bestScore = 0;
        for (var key in knowledge) {
            if (knowledge[key].score > bestScore) {
                bestScore = knowledge[key].score;
                bestMatch = knowledge[key];
            }
        }

        // Если есть хороший матч — отвечаем
        if (bestScore >= 2) {
            return bestMatch.answer;
        }

        // Проверяем контекст — может пользователь уточняет
        var lastBotMsg = "";
        for (var i = messageHistory.length - 1; i >= 0; i--) {
            if (messageHistory[i].role === "bot") {
                lastBotMsg = messageHistory[i].text.toLowerCase();
                break;
            }
        }

        // Короткие ответы
        if (lower === "да" || lower === "конечно" || lower === "хочу" || lower === "да да") {
            return "Отлично! Уточните, пожалуйста, что именно вас интересует — страна, отель, цена или что-то другое?";
        }
        if (lower === "нет" || lower === "нет спасибо" || lower === "не надо") {
            return "Хорошо! Если появятся вопросы — я всегда здесь. Хотите узнать о горячих турах?";
        }
        if (lower === "спасибо" || lower === "благодарю") {
            return "Пожалуйста! Обращайтесь, если будут ещё вопросы. Приятного дня! 😊";
        }
        if (lower === "привет" || lower === "здравствуй" || lower === "добрый день" || lower === "добрый вечер" || lower === "здравствуйте") {
            return "Здравствуйте! Я бот турфирмы TurFirm. Могу помочь с выбором тура, ответить о ценах, странах, питании, бронировании, оплате, ваучерах и многом другом. Что вас интересует?";
        }

        // Общий ответ на вопрос без конкретного ключевого слова
        if (lower.indexOf("?") !== -1 || lower.substring(lower.length - 1) === "?") {
            var generalAnswers = [
                "Хороший вопрос! Я могу помочь с информацией о турах, ценах, странах, питании, бронировании, оплате, ваучерах, отелях, датах и возврате. Уточните ваш вопрос?",
                "Спасибо за вопрос! Пожалуйста, уточните — вас интересуют страны, цены, отели, питание, бронирование или что-то другое?",
                "Я постараюсь помочь! Но для точного ответа мне нужно чуть больше информации. Что именно вас интересует?"
            ];
            return generalAnswers[Math.floor(Math.random() * generalAnswers.length)];
        }

        // Набираем несколько случайных вопросов из доступных
        var suggestions = "Я могу помочь с:\n";
        suggestions += "• 🔥 Горячие туры — лучшие предложения\n";
        suggestions += "• 🌍 Страны и направления\n";
        suggestions += "• 💰 Цены и скидки\n";
        suggestions += "• 🏨 Отели и звёздность\n";
        suggestions += "• 🍽️ Питание и рестораны\n";
        suggestions += "• 📋 Бронирование и оплата\n";
        suggestions += "• 🔄 Возврат и отмена\n";
        suggestions += "• ✈️ Визы и трансфер\n";
        suggestions += "• 👨‍👩‍👧‍👦 Туры для детей\n";
        suggestions += "• 🌤️ Погода по странам\n\nЧто вас интересует?";
        return suggestions;
    }
});
