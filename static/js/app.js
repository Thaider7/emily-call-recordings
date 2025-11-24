document.addEventListener('DOMContentLoaded', () => {
    fetchRecordings();
});

async function fetchRecordings() {
    try {
        const response = await fetch('/api/recordings');
        const data = await response.json();

        updateKPI(data.length);
        renderRecordings(data);
    } catch (error) {
        console.error('Error fetching recordings:', error);
    }
}

function updateKPI(total) {
    const kpiElement = document.getElementById('total-calls');
    // Animate the number
    let start = 0;
    const duration = 1000;
    const startTime = performance.now();

    function animate(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);

        // Ease out quart
        const ease = 1 - Math.pow(1 - progress, 4);

        const current = Math.floor(start + (total - start) * ease);
        kpiElement.textContent = current;

        if (progress < 1) {
            requestAnimationFrame(animate);
        } else {
            kpiElement.textContent = total;
        }
    }

    requestAnimationFrame(animate);
}

function renderRecordings(data) {
    const container = document.getElementById('recordings-list');
    container.innerHTML = '';

    if (data.length === 0) {
        container.innerHTML = '<p style="text-align:center; color: var(--text-muted);">No recordings found.</p>';
        return;
    }

    let currentDate = null;
    let currentGroupDiv = null;

    data.forEach(record => {
        if (record.Date !== currentDate) {
            currentDate = record.Date;

            const dateDiv = document.createElement('div');
            dateDiv.className = 'date-group';

            const header = document.createElement('div');
            header.className = 'date-header';
            const dateObj = new Date(record.Date + 'T00:00:00');
            header.textContent = dateObj.toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' });

            dateDiv.appendChild(header);
            container.appendChild(dateDiv);
            currentGroupDiv = dateDiv;
        }

        // Create Recording Card
        const card = document.createElement('div');
        card.className = 'recording-card';

        card.innerHTML = `
            <div class="recording-info">
                <span class="phone-number">📞 ${record['Phone Number']}</span>
                <span class="call-time">${record.Time}</span>
            </div>
            <audio controls preload="none">
                <source src="/recordings/${encodeURIComponent(record.Filename)}" type="audio/mpeg">
                Your browser does not support the audio element.
            </audio>
            <button class="btn-challenges" onclick="toggleChallenges('${record.Filename.replace(/'/g, "\\'")}')">View Challenges</button>
            <div id="challenges-${record.Filename.replace(/[^a-zA-Z0-9]/g, '_')}" class="challenges-section">
                <div class="add-challenge-form">
                    <h3 style="margin-top: 0;">Add Challenge</h3>
                    <form onsubmit="addChallenge(event, '${record.Filename.replace(/'/g, "\\'")}')">
                        <div class="form-group">
                            <label>Your Name</label>
                            <input type="text" name="user" required>
                        </div>
                        <div class="form-group">
                            <label>Challenge/Comment</label>
                            <textarea name="comment" required></textarea>
                        </div>
                        <button type="submit" class="btn-primary">Submit Challenge</button>
                    </form>
                </div>
                <div id="challenges-list-${record.Filename.replace(/[^a-zA-Z0-9]/g, '_')}">
                    Loading...
                </div>
            </div>
        `;

        currentGroupDiv.appendChild(card);
    });
}

async function toggleChallenges(filename) {
    const safeId = filename.replace(/[^a-zA-Z0-9]/g, '_');
    const section = document.getElementById(`challenges-${safeId}`);

    if (section.classList.contains('active')) {
        section.classList.remove('active');
    } else {
        section.classList.add('active');
        await loadChallenges(filename);
    }
}

async function loadChallenges(filename) {
    const safeId = filename.replace(/[^a-zA-Z0-9]/g, '_');
    const listDiv = document.getElementById(`challenges-list-${safeId}`);

    try {
        const response = await fetch(`/api/challenges/${encodeURIComponent(filename)}`);
        const challenges = await response.json();

        if (challenges.length === 0) {
            listDiv.innerHTML = '<p style="color: var(--text-muted); text-align: center;">No challenges yet.</p>';
            return;
        }

        listDiv.innerHTML = '<h3>Challenges</h3>';
        challenges.forEach(challenge => {
            const challengeDiv = document.createElement('div');
            challengeDiv.className = 'challenge-item';

            let fixesHTML = '';
            if (challenge.fixes && challenge.fixes.length > 0) {
                fixesHTML = '<div class="challenge-fixes"><strong>Fixes:</strong>';
                challenge.fixes.forEach(fix => {
                    fixesHTML += `
                        <div class="fix-item">
                            ${fix.fix_text}
                            <div class="fix-timestamp">${fix.timestamp}</div>
                        </div>
                    `;
                });
                fixesHTML += '</div>';
            }

            const statusClass = challenge.status.toLowerCase().replace(' ', '-');

            challengeDiv.innerHTML = `
                <div class="challenge-header">
                    <span class="challenge-user">${challenge.user}</span>
                    <span class="status-badge status-${statusClass}">${challenge.status}</span>
                </div>
                <div class="challenge-timestamp">${challenge.timestamp}</div>
                <div class="challenge-comment">${challenge.comment}</div>
                ${fixesHTML}
            `;

            listDiv.appendChild(challengeDiv);
        });
    } catch (error) {
        console.error('Error loading challenges:', error);
        listDiv.innerHTML = '<p style="color: var(--danger-color);">Error loading challenges.</p>';
    }
}

async function addChallenge(event, filename) {
    event.preventDefault();

    const form = event.target;
    const formData = new FormData(form);

    try {
        const response = await fetch(`/api/challenges/${encodeURIComponent(filename)}`, {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            form.reset();
            await loadChallenges(filename);
        } else {
            alert('Failed to add challenge');
        }
    } catch (error) {
        console.error('Error adding challenge:', error);
        alert('Error adding challenge');
    }
}
