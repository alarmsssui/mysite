// static/main/js/scripts.js

// CSRF-токен
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}
const csrftoken = getCookie('csrftoken');

// ---------- Избранное ----------
document.querySelectorAll('.favorite-btn').forEach(btn => {
    btn.addEventListener('click', function(e) {
        e.preventDefault();
        const objType = this.dataset.objType;
        const objId = this.dataset.objId;
        fetch("/favorites/add/", {
            method: 'POST',
            headers: { 'X-CSRFToken': csrftoken },
            body: new URLSearchParams({ 'obj_type': objType, 'obj_id': objId })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                if (data.action === 'added') {
                    this.innerHTML = '<i class="bi bi-heart-fill"></i> В избранном';
                    this.classList.add('active');
                } else {
                    this.innerHTML = '<i class="bi bi-heart"></i> Добавить в избранное';
                    this.classList.remove('active');
                }
            } else {
                alert('Ошибка: ' + data.error);
            }
        });
    });
});

// ---------- Сравнение курортов ----------
const compareCheckboxes = document.querySelectorAll('.compare-checkbox');
const compareBtn = document.getElementById('compare-btn');
const compareCountSpan = document.getElementById('compare-count');

if (compareCheckboxes.length && compareBtn) {
    let compareSelected = JSON.parse(localStorage.getItem('compare_resorts') || '[]');

    function updateCompareUI() {
        compareCheckboxes.forEach(cb => {
            cb.checked = compareSelected.includes(cb.value);
        });
        if (compareSelected.length >= 2 && compareSelected.length <= 3) {
            compareBtn.style.display = 'inline-block';
            compareCountSpan.innerText = compareSelected.length;
        } else {
            compareBtn.style.display = 'none';
        }
    }

    compareCheckboxes.forEach(cb => {
        cb.addEventListener('change', function() {
            const id = this.value;
            if (this.checked) {
                if (compareSelected.length >= 3) {
                    this.checked = false;
                    alert('Можно сравнить не более 3 курортов');
                    return;
                }
                compareSelected.push(id);
            } else {
                compareSelected = compareSelected.filter(i => i !== id);
            }
            localStorage.setItem('compare_resorts', JSON.stringify(compareSelected));
            updateCompareUI();
        });
    });

    compareBtn.addEventListener('click', function() {
        if (compareSelected.length >= 2) {
            window.location.href = '/resort/compare/';
        }
    });

    updateCompareUI();
}

updateCompareUI();
// ---------- Промокод ----------
const applyPromoBtn = document.getElementById('apply-promo');
if (applyPromoBtn) {
    applyPromoBtn.addEventListener('click', function() {
        const code = document.getElementById('promo-code').value;
        fetch("/apply_promo/", {
            method: 'POST',
            headers: { 'X-CSRFToken': csrftoken },
            body: new URLSearchParams({ 'code': code })
        }).then(() => location.reload());
    });
}

// ---------- Чат ----------
const chatContainer = document.getElementById('chat-messages');
if (chatContainer) {
    let lastMsgId = 0;
    let isFetching = false;

    function loadChatMessages() {
        if (isFetching) return;
        isFetching = true;
        fetch(`/chat/messages/?last_id=${lastMsgId}`)
            .then(r => r.json())
            .then(data => {
                if (data.length) {
                    data.forEach(msg => {
                        if (!document.getElementById(`msg-${msg.id}`)) {
                            const div = document.createElement('div');
                            div.id = `msg-${msg.id}`;
                            div.className = 'message';
                            div.innerHTML = `<span class="message-user">${msg.user}:</span> <span>${msg.message}</span> <small class="text-muted">${msg.timestamp}</small>`;
                            chatContainer.appendChild(div);
                            if (msg.id > lastMsgId) lastMsgId = msg.id;
                        }
                    });
                    chatContainer.scrollTop = chatContainer.scrollHeight;
                }
            })
            .finally(() => {
                isFetching = false;
            });
    }

    setInterval(loadChatMessages, 3000);

    const sendBtn = document.getElementById('send-btn');
    if (sendBtn) {
        sendBtn.addEventListener('click', function() {
            const input = document.getElementById('message-input');
            const text = input.value.trim();
            if (!text) return;
            sendBtn.disabled = true;
            fetch("/chat/send/", {
                method: 'POST',
                headers: { 'X-CSRFToken': getCookie('csrftoken') },
                body: new URLSearchParams({ 'message': text })
            }).finally(() => {
                input.value = '';
                sendBtn.disabled = false;
                loadChatMessages();
            });
        });
    }

    loadChatMessages();
}

// ---------- Автодополнение поиска ----------
const searchInput = document.getElementById('search-input');
const resultsDiv = document.getElementById('autocomplete-results');
if (searchInput) {
    let timeoutId;
    searchInput.addEventListener('input', function() {
        clearTimeout(timeoutId);
        const query = this.value.trim();
        if (!query) {
            resultsDiv.style.display = 'none';
            return;
        }
        timeoutId = setTimeout(() => {
            fetch(`/autocomplete/?q=${encodeURIComponent(query)}`)
                .then(r => r.json())
                .then(data => {
                    if (data.length) {
                        resultsDiv.innerHTML = data.map(item => `<a class="dropdown-item" href="${item.url}">${item.name} <small class="text-muted">(${item.type})</small></a>`).join('');
                        resultsDiv.style.display = 'block';
                    } else {
                        resultsDiv.style.display = 'none';
                    }
                });
        }, 300);
    });
    document.addEventListener('click', function(e) {
        if (!searchInput.contains(e.target)) {
            resultsDiv.style.display = 'none';
        }
    });
}