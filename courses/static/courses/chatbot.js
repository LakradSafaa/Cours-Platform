document.addEventListener("DOMContentLoaded", function () {

    const chatButton = document.getElementById("chat-button");
    const chatWindow = document.getElementById("chat-window");
    const closeChat = document.getElementById("close-chat");
    const sendBtn = document.getElementById("send-btn");
    const userInput = document.getElementById("user-message");
    const chatBody = document.getElementById("chat-body");


    // =====================================================
    // VÉRIFICATION
    // =====================================================

    if (!chatButton || !chatWindow || !closeChat || !sendBtn || !userInput || !chatBody) {
        console.warn("Chatbot : certains éléments HTML sont introuvables.");
        return;
    }


    // =====================================================
    // OUVRIR LE CHAT
    // =====================================================

    chatButton.addEventListener("click", function () {

        chatWindow.classList.add("chat-open");

        userInput.focus();

    });


    // =====================================================
    // FERMER LE CHAT
    // =====================================================

    closeChat.addEventListener("click", function () {

        chatWindow.classList.remove("chat-open");

    });


    // =====================================================
    // ENVOYER AVEC LE BOUTON
    // =====================================================

    sendBtn.addEventListener("click", function () {

        sendMessage();

    });


    // =====================================================
    // ENVOYER AVEC ENTER
    // =====================================================

    userInput.addEventListener("keydown", function (event) {

        if (event.key === "Enter") {

            event.preventDefault();

            sendMessage();

        }

    });


    // =====================================================
    // RÉCUPÉRER LE CSRF TOKEN DJANGO
    // =====================================================

    function getCookie(name) {

        let cookieValue = null;

        if (document.cookie && document.cookie !== "") {

            const cookies = document.cookie.split(";");

            for (let i = 0; i < cookies.length; i++) {

                const cookie = cookies[i].trim();

                if (cookie.substring(0, name.length + 1) === name + "=") {

                    cookieValue = decodeURIComponent(
                        cookie.substring(name.length + 1)
                    );

                    break;
                }
            }
        }

        return cookieValue;
    }


    // =====================================================
    // ENVOYER MESSAGE
    // =====================================================

    function sendMessage() {

        const text = userInput.value.trim();

        if (!text) {
            return;
        }


        // Message utilisateur

        appendMessage(text, "user");

        userInput.value = "";


        // Désactiver bouton

        sendBtn.disabled = true;

        sendBtn.textContent = "…";


        // Message temporaire

        const loadingMessage = appendMessage(
            "🤖 Je réfléchis...",
            "bot",
            true
        );


        // CSRF

        const csrftoken = getCookie("csrftoken");


        fetch("/chatbot/", {

            method: "POST",

            headers: {

                "Content-Type": "application/json",

                "X-CSRFToken": csrftoken

            },

            credentials: "same-origin",

            body: JSON.stringify({

                message: text

            })

        })

        .then(function (response) {

            if (!response.ok) {

                throw new Error(
                    "Erreur serveur : " + response.status
                );

            }

            return response.json();

        })

        .then(function (data) {

            // Supprimer chargement

            if (loadingMessage) {

                loadingMessage.remove();

            }


            if (data.reply) {

                appendMessage(
                    data.reply,
                    "bot"
                );

            } else {

                appendMessage(
                    "🤖 Le serveur n'a retourné aucune réponse.",
                    "bot"
                );

            }

        })

        .catch(function (error) {

            console.error(
                "Erreur chatbot :",
                error
            );


            if (loadingMessage) {

                loadingMessage.remove();

            }


            appendMessage(
                "🤖 Impossible de contacter le serveur. Vérifiez Django.",
                "bot"
            );

        })

        .finally(function () {

            sendBtn.disabled = false;

            sendBtn.textContent = "Envoyer";

            userInput.focus();

        });

    }


    // =====================================================
    // AFFICHER MESSAGE
    // =====================================================

    function appendMessage(text, sender, loading = false) {

        const wrapper = document.createElement("div");


        if (sender === "user") {

            wrapper.className = "chat-message user-message-wrapper";


            const message = document.createElement("div");

            message.className = "chat-user-message";

            message.textContent = text;


            wrapper.appendChild(message);

        } else {

            wrapper.className = "chat-message bot-message-wrapper";


            const avatar = document.createElement("div");

            avatar.className = "chat-bot-avatar";

            avatar.textContent = "🤖";


            const message = document.createElement("div");

            message.className = "chat-bot-message";


            if (loading) {

                message.classList.add(
                    "loading-message"
                );

            }


            // Le backend peut envoyer du HTML
            message.innerHTML = text;


            wrapper.appendChild(avatar);

            wrapper.appendChild(message);

        }


        chatBody.appendChild(wrapper);


        chatBody.scrollTop =
            chatBody.scrollHeight;


        return wrapper;

    }


    // =====================================================
    // BOUTONS EXEMPLES
    // =====================================================

    window.sendExample = function (message) {

        userInput.value = message;

        sendMessage();

    };

});