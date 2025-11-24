document.addEventListener('DOMContentLoaded', () => {
    // Set default date and time
    const now = new Date();
    document.getElementById('date').valueAsDate = now;
    document.getElementById('time').value = now.toTimeString().slice(0, 5);

    fetchRecordings();

    document.getElementById('upload-form').addEventListener('submit', handleUpload);
});

async function fetchRecordings() {
    try {
        const response = await fetch('/api/recordings');
        const data = await response.json();
        renderRecordings(data);
    } catch (error) {
        console.error('Error fetching recordings:', error);
    }
}

async function handleUpload(e) {
    e.preventDefault();

    const form = e.target;
    const formData = new FormData(form);
    const submitBtn = form.querySelector('button[type="submit"]');

    submitBtn.disabled = true;
    submitBtn.textContent = 'Uploading...';

    try {
        const response = await fetch('/api/recordings', {
            method: 'POST',
            body: formData
        });

        if (response.ok) {
            alert('Recording uploaded successfully!');
            form.reset();
            // Reset date/time
            const now = new Date();
            document.getElementById('date').valueAsDate = now;
            document.getElementById('time').value = now.toTimeString().slice(0, 5);

            fetchRecordings();
        } else {
            const err = await response.json();
            alert('Upload failed: ' + (err.detail || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error uploading:', error);
        alert('Error uploading file.');
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Upload Recording';
    }
}

async function deleteRecording(filename) {
    console.log('Delete called for:', filename);
    if (!confirm(`Are you sure you want to delete ${filename}?`)) {
        return;
    }

    try {
        const response = await fetch(`/api/recordings/${encodeURIComponent(filename)}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            alert('Recording deleted successfully!');
            fetchRecordings();
        } else {
            alert('Delete failed');
        }
    } catch (error) {
        console.error('Error deleting:', error);
        alert('Error deleting recording');
    }
}

function renderRecordings(data) {
    const container = document.getElementById('recordings-list');
    container.innerHTML = '<h2>Manage Recordings</h2>';

    if (data.length === 0) {
        container.innerHTML += '<p style="text-align:center; color: var(--text-muted);">No recordings found.</p>';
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

        const card = document.createElement('div');
        card.className = 'recording-card';

        const safeId = record.Filename.replace(/[^a-zA-Z0-9]/g, '_');

        card.innerHTML = `
            <div class="recording-info">
                <span class="phone-number">📞 ${record['Phone Number']}</span>
                <span class="call-time">${record.Time}</span>
            </div>
            <div class="recording-info" style="font-size: 0.8rem; color: var(--text-muted); margin-top: 0.25rem;">
                ${record.Filename}
            </div>
            <audio controls preload="none">
                <source src="/recordings/${encodeURIComponent(record.Filename)}" type="audio/mpeg">
                Your browser does not support the audio element.
            </audio>
            <div class="admin-actions">
                <button class="btn-challenges btn-small" data-filename="${record.Filename}">Manage Challenges</button>
                <button class="btn-delete btn-small" data-filename="${record.Filename}">Delete</button>
            </div>
            <div id="challenges-${safeId}" class="challenges-section">
                <div id="challenges-list-${safeId}">
                    Loading...
                </div>
            </div>
        `;

        currentGroupDiv.appendChild(card);

        // Add event listeners after appending to DOM
        const challengeBtn = card.querySelector('.btn-challenges');
        const deleteBtn = card.querySelector('.btn-delete');

        challengeBtn.addEventListener('click', function () {
            toggleChallenges(this.dataset.filename);
        });

        deleteBtn.addEventListener('click', function () {
            deleteRecording(this.dataset.filename);
        });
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
                <div class="admin-actions" style="margin-top: 0.75rem;">
                    <button class="btn-primary btn-small" data-challenge-id="${challenge.id}">Add Fix</button>
                    <select class="status-select" data-filename="${filename}" data-challenge-id="${challenge.id}" style="padding: 0.375rem 0.75rem; font-size: 0.75rem;">
                        <option value="">Change Status</option>
                        <option value="Pending" ${challenge.status === 'Pending' ? 'selected' : ''}>Pending</option>
                        <option value="In Progress" ${challenge.status === 'In Progress' ? 'selected' : ''}>In Progress</option>
                        <option value="Done" ${challenge.status === 'Done' ? 'selected' : ''}>Done</option>
                    </select>
                </div>
                <div id="add-fix-${challenge.id}" style="display: none; margin-top: 0.75rem;">
                    <form data-filename="${filename}" data-challenge-id="${challenge.id}">
                        <textarea name="fix_text" placeholder="Describe the fix..." required style="margin-bottom: 0.5rem;"></textarea>
                        <button type="submit" class="btn-primary btn-small">Submit Fix</button>
                    </form>
                </div>
            `;

            listDiv.appendChild(challengeDiv);
        });

        // Add event listeners
        listDiv.querySelectorAll('[data-challenge-id]').forEach(btn => {
            if (btn.tagName === 'BUTTON') {
                btn.addEventListener('click', function () {
                    const fixForm = document.getElementById(`add-fix-${this.dataset.challengeId}`);
                    fixForm.style.display = fixForm.style.display === 'none' ? 'block' : 'none';
                });
            }
        });

        listDiv.querySelectorAll('.status-select').forEach(select => {
            select.addEventListener('change', async function () {
                if (!this.value) return;

                const formData = new FormData();
                formData.append('status', this.value);

                try {
                    const response = await fetch(`/api/challenges/${encodeURIComponent(this.dataset.filename)}/${this.dataset.challengeId}/status`, {
                        method: 'PATCH',
                        body: formData
                    });

                    if (response.ok) {
                        alert('Status updated successfully!');
                        await loadChallenges(this.dataset.filename);
                    } else {
                        alert('Failed to update status');
                    }
                } catch (error) {
                    console.error('Error updating status:', error);
                    alert('Error updating status');
                }
            });
        });

        listDiv.querySelectorAll('form').forEach(form => {
            form.addEventListener('submit', async function (e) {
                e.preventDefault();

                const formData = new FormData(this);

                try {
                    const response = await fetch(`/api/challenges/${encodeURIComponent(this.dataset.filename)}/${this.dataset.challengeId}/fix`, {
                        method: 'POST',
                        body: formData
                    });

                    if (response.ok) {
                        alert('Fix added successfully!');
                        this.reset();
                        document.getElementById(`add-fix-${this.dataset.challengeId}`).style.display = 'none';
                        await loadChallenges(this.dataset.filename);
                    } else {
                        alert('Failed to add fix');
                    }
                } catch (error) {
                    console.error('Error adding fix:', error);
                    alert('Error adding fix');
                }
            });
        });
    } catch (error) {
        console.error('Error loading challenges:', error);
        listDiv.innerHTML = '<p style="color: var(--danger-color);">Error loading challenges.</p>';
    }
}
