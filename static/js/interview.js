/**
 * Interview page - submit answers, show AI feedback, timer, voice input
 * Communicates with Flask API routes using fetch() and JSON
 */

(function () {
    if (typeof INTERVIEW_DATA === 'undefined') return;

    const questions = INTERVIEW_DATA.questions;
    const interviewId = INTERVIEW_DATA.interviewId;
    const category = INTERVIEW_DATA.category;

    let currentIndex = 0;
    let timerInterval = null;
    let secondsLeft = 120;
    let questionStartTime = Date.now();

    // DOM elements
    const questionText = document.getElementById('questionText');
    const questionType = document.getElementById('questionType');
    const answerInput = document.getElementById('answerInput');
    const submitBtn = document.getElementById('submitBtn');
    const nextBtn = document.getElementById('nextBtn');
    const feedbackPanel = document.getElementById('feedbackPanel');
    const timerDisplay = document.getElementById('timerDisplay');
    const timerBox = document.getElementById('questionTimer');
    const progressBar = document.getElementById('interviewProgressBar');
    const currentQEl = document.getElementById('currentQ');
    const voiceBtn = document.getElementById('voiceBtn');
    const voiceStatus = document.getElementById('voiceStatus');
    const followupBtn = document.getElementById('followupBtn');

    loadQuestion(0);
    startTimer();

    function loadQuestion(index) {
        const q = questions[index];
        if (!q) return;

        currentIndex = index;
        questionText.textContent = q.question_text;
        questionType.textContent = q.question_type || 'technical';
        answerInput.value = '';
        currentQEl.textContent = index + 1;

        feedbackPanel.classList.add('d-none');
        hideAiStatusBadge();
        submitBtn.classList.remove('d-none');
        nextBtn.classList.add('d-none');
        submitBtn.disabled = false;

        progressBar.style.width = ((index) / questions.length) * 100 + '%';
        resetTimer();
        questionStartTime = Date.now();
    }

    function startTimer() {
        clearInterval(timerInterval);
        timerInterval = setInterval(function () {
            secondsLeft--;
            updateTimerDisplay();
            if (secondsLeft <= 30) timerBox.classList.add('warning');
            if (secondsLeft <= 0) {
                clearInterval(timerInterval);
                timerDisplay.textContent = "Time's up!";
            }
        }, 1000);
    }

    function resetTimer() {
        clearInterval(timerInterval);
        secondsLeft = 120;
        timerBox.classList.remove('warning');
        updateTimerDisplay();
        startTimer();
    }

    function updateTimerDisplay() {
        const mins = Math.floor(secondsLeft / 60);
        const secs = secondsLeft % 60;
        timerDisplay.textContent =
            String(mins).padStart(2, '0') + ':' + String(secs).padStart(2, '0');
    }

    function getTimeTaken() {
        return Math.floor((Date.now() - questionStartTime) / 1000);
    }

    /**
     * Parse JSON safely from fetch response
     */
    async function parseJsonResponse(response) {
        const text = await response.text();
        try {
            return JSON.parse(text);
        } catch (e) {
            console.error('[InterviewAI] Invalid JSON:', text);
            return { success: false, error: 'Invalid server response' };
        }
    }

    /**
     * Show AI vs fallback badge on feedback panel
     */
    function showAiStatusBadge(aiPowered, message) {
        let badge = document.getElementById('aiStatusBadge');
        if (!badge) {
            badge = document.createElement('div');
            badge.id = 'aiStatusBadge';
            badge.className = 'mb-2 small';
            feedbackPanel.insertBefore(badge, feedbackPanel.firstChild);
        }
        if (aiPowered) {
            badge.innerHTML = '<span class="badge bg-success"><i class="bi bi-robot"></i> AI Evaluated</span>';
        } else {
            badge.innerHTML = '<span class="badge bg-warning text-dark"><i class="bi bi-exclamation-triangle"></i> ' +
                (message || 'Fallback mode - check Flask terminal') + '</span>';
        }
    }

    function hideAiStatusBadge() {
        const badge = document.getElementById('aiStatusBadge');
        if (badge) badge.remove();
    }

    /**
     * Update feedback UI with evaluation data from API
     */
    function showFeedback(evalData, aiPowered, message) {
        feedbackPanel.classList.remove('d-none');
        showAiStatusBadge(aiPowered, message);

        document.getElementById('scoreValue').textContent = evalData.score;
        document.getElementById('feedbackText').textContent = evalData.feedback;
        document.getElementById('strengthsText').textContent = evalData.strengths;
        document.getElementById('weaknessesText').textContent = evalData.weaknesses;
        document.getElementById('suggestionsText').textContent = evalData.suggestions;

        // Animate score for visual feedback
        feedbackPanel.classList.add('fade-in');
    }

    // Submit answer to Flask API
    submitBtn.addEventListener('click', async function () {
        const answer = answerInput.value.trim();
        if (!answer) {
            alert('Please enter an answer before submitting.');
            return;
        }

        const q = questions[currentIndex];
        if (!q || !q.id) {
            alert('Question data error. Refresh the page.');
            return;
        }

        submitBtn.disabled = true;
        showLoading('AI is evaluating your answer...');

        try {
            const response = await fetch('/api/interview/' + interviewId + '/submit', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                },
                body: JSON.stringify({
                    question_id: q.id,
                    answer: answer,
                    time_taken: getTimeTaken(),
                }),
            });

            const data = await parseJsonResponse(response);
            hideLoading();

            console.log('[InterviewAI] Submit response:', data);

            if (response.ok && data.success && data.evaluation) {
                showFeedback(data.evaluation, data.ai_powered, data.message);
                submitBtn.classList.add('d-none');
                nextBtn.classList.remove('d-none');
                clearInterval(timerInterval);
            } else {
                const errMsg = data.error || data.message || 'Evaluation failed';
                alert(errMsg + '\n\nCheck Flask terminal for [InterviewAI ERROR] logs.');
                submitBtn.disabled = false;
            }
        } catch (err) {
            hideLoading();
            console.error('[InterviewAI] Network error:', err);
            alert('Network error. Is Flask running on http://127.0.0.1:5000 ?');
            submitBtn.disabled = false;
        }
    });

    // Next question or complete interview
    nextBtn.addEventListener('click', async function () {
        if (currentIndex < questions.length - 1) {
            loadQuestion(currentIndex + 1);
            return;
        }

        showLoading('Saving final results...');
        try {
            const response = await fetch('/api/interview/' + interviewId + '/complete', {
                method: 'POST',
                headers: { 'Accept': 'application/json' },
            });
            const data = await parseJsonResponse(response);
            hideLoading();

            if (response.ok && data.success) {
                window.location.href = '/interview/' + interviewId + '/results';
            } else {
                alert(data.error || 'Could not complete interview.');
            }
        } catch (err) {
            hideLoading();
            alert('Error completing interview.');
        }
    });

    // Voice input
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = 'en-US';

        voiceBtn.addEventListener('click', function () {
            voiceStatus.textContent = 'Listening...';
            voiceBtn.classList.add('btn-danger');
            recognition.start();
        });

        recognition.onresult = function (event) {
            answerInput.value = (answerInput.value + ' ' + event.results[0][0].transcript).trim();
            voiceStatus.textContent = 'Voice captured!';
            voiceBtn.classList.remove('btn-danger');
        };

        recognition.onerror = function () {
            voiceStatus.textContent = 'Voice error - type your answer instead.';
            voiceBtn.classList.remove('btn-danger');
        };

        recognition.onend = function () {
            voiceBtn.classList.remove('btn-danger');
        };
    } else {
        voiceBtn.disabled = true;
        voiceStatus.textContent = 'Voice not supported in this browser';
    }

    // Follow-up question
    followupBtn.addEventListener('click', async function () {
        const answer = answerInput.value.trim();
        if (!answer) {
            alert('Enter an answer first.');
            return;
        }

        showLoading('Generating follow-up question...');
        try {
            const response = await fetch('/api/interview/followup', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    question: questions[currentIndex].question_text,
                    answer: answer,
                    category: category,
                }),
            });
            const data = await parseJsonResponse(response);
            hideLoading();

            if (response.ok && data.success && data.followup) {
                document.getElementById('followupPanel').classList.remove('d-none');
                document.getElementById('followupText').textContent = data.followup.question;
            } else {
                alert(data.error || 'Follow-up failed. Check Flask terminal.');
            }
        } catch (err) {
            hideLoading();
            alert('Network error getting follow-up.');
        }
    });
})();
