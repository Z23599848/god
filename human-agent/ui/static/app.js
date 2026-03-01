document.addEventListener('DOMContentLoaded', () => {
    const startBtn = document.getElementById('start-btn');
    const stopBtn = document.getElementById('stop-btn');
    const goalInput = document.getElementById('goal-input');
    const userInput = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');

    const eventsContainer = document.getElementById('events');
    const globalStatus = document.getElementById('global-status');
    const spinner = document.getElementById('spinner');

    let ws;

    function connect() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        ws = new WebSocket(`${protocol}//${window.location.host}/ws`);

        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            addEvent(data);
        };

        ws.onclose = () => {
            setRunningState(false);
            addEvent({ type: 'status', message: 'Connection closed' });
        };

        ws.onerror = (err) => {
            console.error('WS Error:', err);
            addEvent({ type: 'error', message: 'WebSocket connection failed' });
        };
    }

    startBtn.addEventListener('click', () => {
        if (!ws || ws.readyState !== WebSocket.OPEN) {
            connect();
            // Wait briefly for connection
            setTimeout(sendStart, 500);
        } else {
            sendStart();
        }
    });

    function sendStart() {
        eventsContainer.innerHTML = '';
        setRunningState(true);
        ws.send(JSON.stringify({
            type: 'start',
            goal: goalInput.value.trim() || null
        }));
    }

    stopBtn.addEventListener('click', () => {
        if (ws && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: 'stop' }));
        }
    });

    sendBtn.addEventListener('click', sendMessage);
    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });

    function sendMessage() {
        const text = userInput.value.trim();
        if (text && ws && ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({ type: 'input', content: text }));
            addEvent({ type: 'perception', content: `You: ${text}`, isUser: true });
            userInput.value = '';
        }
    }

    function setRunningState(isRunning) {
        startBtn.disabled = isRunning;
        stopBtn.disabled = !isRunning;
        userInput.disabled = !isRunning;
        sendBtn.disabled = !isRunning;
        goalInput.disabled = isRunning;

        if (isRunning) {
            startBtn.textContent = 'Running...';
            spinner.style.display = 'block';
            globalStatus.classList.add('active');
        } else {
            startBtn.textContent = 'Initialize Brain';
            spinner.style.display = 'none';
            globalStatus.classList.remove('active');
            globalStatus.textContent = 'Idle';
        }
    }

    function addEvent(data) {
        const div = document.createElement('div');
        div.className = `event ${data.type}`;

        let label = data.type;
        let content = data.content || data.message;

        if (data.type === 'status') {
            globalStatus.textContent = content;
        }

        const labelSpan = document.createElement('div');
        labelSpan.className = 'event-label';
        labelSpan.textContent = label;

        const contentDiv = document.createElement('div');
        contentDiv.className = 'event-content';
        contentDiv.textContent = content;

        div.appendChild(labelSpan);
        div.appendChild(contentDiv);

        eventsContainer.appendChild(div);
        eventsContainer.scrollTop = eventsContainer.scrollHeight;

        if (data.type === 'done' || data.type === 'error') {
            globalStatus.textContent = data.type === 'done' ? 'Complete' : 'Error';
            spinner.style.display = 'none';
        }
    }
});
