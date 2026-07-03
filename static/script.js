document.addEventListener('DOMContentLoaded', () => {
    // Navigation Logic
    const navItems = document.querySelectorAll('.sidebar nav li');
    const sections = document.querySelectorAll('main section');

    navItems.forEach(item => {
        item.addEventListener('click', () => {
            const sectionId = item.getAttribute('data-section');

            // Update active state in nav
            navItems.forEach(i => i.classList.remove('active'));
            item.classList.add('active');

            // Show current section
            sections.forEach(s => s.classList.remove('active'));
            const targetSection = document.getElementById(sectionId);
            if (targetSection) {
                targetSection.classList.add('active');

                // Load section data if needed
                if (sectionId === 'elections') {
                    loadElections();
                }
            }
        });
    });

    // API Interaction Example
    async function loadElections() {
        const container = document.getElementById('elections-container');
        container.innerHTML = '<div class="loader">Loading elections...</div>';

        try {
            const response = await fetch('/api/elections');
            const elections = await response.json();

            if (elections.length === 0) {
                container.innerHTML = '<p class="empty-msg">No elections found.</p>';
                return;
            }

            container.innerHTML = elections.map(e => `
                <div class="card election-card-detailed">
                    <div class="card-header">
                        <h3>${e.election_name}</h3>
                        <span class="status ${e.status.toLowerCase()}">${e.status}</span>
                    </div>
                    <div class="card-body">
                        <p><i class="fas fa-calendar"></i> Date: ${new Date(e.election_date).toLocaleDateString()}</p>
                        <p><i class="fas fa-tag"></i> Type: ${e.election_type}</p>
                    </div>
                </div>
            `).join('');
        } catch (error) {
            console.error('Error loading elections:', error);
            container.innerHTML = '<p class="error-msg">Failed to load elections. Please try again.</p>';
        }
    }

    // Initialize with Overview
    console.log('Election Management System Initialized');
});
