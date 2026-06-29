window.onerror = function(message, source, lineno, colno, error) {
    console.error("Global JS Error:", message, "at", source, lineno, colno);
    return false;
};

document.addEventListener('DOMContentLoaded', () => {
    // ===========================
    // THEME TOGGLE LOGIC
    // ===========================
    const themeToggleBtn = document.getElementById('theme-toggle-btn');
    const themeToggleDot = document.getElementById('theme-toggle-dot');
    const themeIcon = document.getElementById('theme-icon');
    const themeText = document.getElementById('theme-text');
    const sidebarEl = document.querySelector('aside');
    
    let isDark = sidebarEl ? sidebarEl.classList.contains('sidebar-dark') : true;
    
    function updateThemeUI(dark) {
        if (dark) {
            if (sidebarEl) sidebarEl.classList.add('sidebar-dark');
            if (themeToggleDot) {
                themeToggleDot.classList.remove('translate-x-0');
                themeToggleDot.classList.add('translate-x-4');
            }
            if (themeIcon) themeIcon.textContent = 'dark_mode';
            if (themeText) themeText.textContent = 'Dark Mode';
        } else {
            if (sidebarEl) sidebarEl.classList.remove('sidebar-dark');
            if (themeToggleDot) {
                themeToggleDot.classList.remove('translate-x-4');
                themeToggleDot.classList.add('translate-x-0');
            }
            if (themeIcon) themeIcon.textContent = 'light_mode';
            if (themeText) themeText.textContent = 'Light Mode';
        }
    }
    
    updateThemeUI(isDark);
    
    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            isDark = !isDark;
            updateThemeUI(isDark);
        });
    }

    // ===========================
    // TOAST NOTIFICATIONS & HEADER
    // ===========================
    const headerIcons = document.querySelectorAll('header .material-symbols-outlined, header span.material-symbols-outlined');
    headerIcons.forEach(icon => {
        if (icon.textContent === 'notifications') {
            icon.addEventListener('click', () => showToast('No new notifications. System is up to date.', 'info'));
        } else if (icon.textContent === 'settings') {
            icon.addEventListener('click', () => showToast('Settings console opened. All systems operational.', 'settings'));
        } else if (icon.textContent === 'help') {
            icon.addEventListener('click', () => showToast('Help documentation loaded. Need assistance?', 'help'));
        }
    });

    function showToast(message, type = 'info') {
        let container = document.getElementById('toast-container');
        if (!container) {
            container = document.createElement('div');
            container.id = 'toast-container';
            container.className = 'fixed bottom-6 right-6 z-50 flex flex-col gap-2 pointer-events-none';
            document.body.appendChild(container);
        }
        
        const toast = document.createElement('div');
        toast.className = 'bg-surface border border-white/10 rounded-lg p-4 flex items-center gap-3 shadow-lg transform transition-all duration-300 translate-x-full opacity-0';
        
        let iconHtml = '<span class="material-symbols-outlined text-primary">info</span>';
        if (type === 'success') iconHtml = '<span class="material-symbols-outlined text-tertiary">check_circle</span>';
        else if (type === 'error') iconHtml = '<span class="material-symbols-outlined text-error">error</span>';
        
        toast.innerHTML = `
            ${iconHtml}
            <span class="text-on-surface text-sm font-medium">${message}</span>
        `;
        
        container.appendChild(toast);
        
        setTimeout(() => {
            toast.classList.remove('translate-x-full', 'opacity-0');
        }, 10);
        
        setTimeout(() => {
            toast.classList.add('translate-x-full', 'opacity-0');
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }
    window.showToast = showToast;

    // ===========================
    // DASHBOARD DATA POPULATION
    // ===========================
    let chartsInitialized = false;
    let accuracyChart = null;
    let scanDistributionChartInstance = null;
    let timelineChartInstance = null;

    async function updateDashboardData() {
        let stats = { total_scans: 0, tumors_detected: 0, healthy_scans: 0 };
        let history = [];

        // Fetch stats from the backend
        try {
            const statsRes = await fetch('/api/stats');
            if (statsRes.ok) {
                stats = await statsRes.json();
                const totalEl = document.getElementById('stat-total-scans');
                const tumorEl = document.getElementById('stat-tumors-detected');
                const healthyEl = document.getElementById('stat-healthy-scans');
                if (totalEl) totalEl.innerText = stats.total_scans.toLocaleString();
                if (tumorEl) tumorEl.innerText = stats.tumors_detected.toLocaleString();
                if (healthyEl) healthyEl.innerText = stats.healthy_scans.toLocaleString();
            }
        } catch (e) {
            console.error("Error fetching stats:", e);
        }

        // Fetch recent logs from the backend
        try {
            const historyRes = await fetch('/api/history');
            if (historyRes.ok) {
                const data = await historyRes.json();
                history = data.history || [];
                const logsBody = document.getElementById('recent-logs-tbody');
                if (logsBody) {
                    logsBody.innerHTML = '';
                    if (history.length === 0) {
                        logsBody.innerHTML = `
                            <tr>
                                <td colspan="4" class="px-6 py-8 text-center text-on-surface-variant text-sm">
                                    No scan records found. Run a segmentation to get started!
                                </td>
                            </tr>
                        `;
                    } else {
                        history.forEach(item => {
                            const tr = document.createElement('tr');
                            tr.className = 'border-b border-white/5 hover:bg-white/5 transition-colors group cursor-pointer';
                            const diagClass = item.diagnosis === 'Tumor Detected' ? 'text-error font-semibold' : 'text-tertiary';
                            tr.innerHTML = `
                                <td class="px-6 py-4 font-mono text-sm text-on-surface-variant group-hover:text-primary transition-colors">${item.case_id}</td>
                                <td class="px-6 py-4 text-on-surface-variant text-sm">${item.timestamp}</td>
                                <td class="px-6 py-4 text-sm ${diagClass}">${item.diagnosis}</td>
                                <td class="px-6 py-4 font-mono text-sm text-on-surface-variant">${item.tumor_area}</td>
                            `;
                            logsBody.appendChild(tr);
                        });
                    }
                }
            }
        } catch (e) {
            console.error("Error fetching history:", e);
        }

        // --- RENDER CHARTS ---
        if (!window.Chart) return;



        // 3. Model Accuracy History Chart
        if (chartsInitialized) return;
        chartsInitialized = true;
        
        const canvas = document.getElementById('accuracy-chart');
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        if (!ctx) return;

        const labels = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'];
        const data = [92.1, 94.5, 95.2, 97.8, 98.4, 99.1];

        if (accuracyChart) accuracyChart.destroy();
        accuracyChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Model Accuracy',
                    data: data,
                    borderColor: '#4cd6fb',
                    backgroundColor: 'rgba(76, 214, 251, 0.1)',
                    borderWidth: 3,
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: { legend: { display: false } },
                scales: {
                    y: {
                        min: 90,
                        max: 100,
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        ticks: { color: '#8892b0' }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: '#8892b0' }
                    }
                }
            }
        });
    }

    // Attach to global scope
    window.updateDashboardData = updateDashboardData;

    // ===========================
    // FETCH PATIENTS & DROPDOWN
    // ===========================
    window.fetchPatients = async function() {
        const tableBody = document.getElementById('patients-tbody');
        if (!tableBody) return;
        
        try {
            const res = await fetch('/api/patients');
            if (!res.ok) throw new Error('Failed to fetch patients');
            const patients = await res.json();
            
            tableBody.innerHTML = '';
            if (patients.length === 0) {
                tableBody.innerHTML = `
                    <tr>
                        <td colspan="4" class="px-6 py-8 text-center text-on-surface-variant text-sm">
                            No registered patients found. Register a new patient to begin.
                        </td>
                    </tr>
                `;
                return;
            }

            patients.forEach(p => {
                const tr = document.createElement('tr');
                tr.className = 'border-b border-white/5 hover:bg-white/5 transition-colors group cursor-pointer';
                const fullName = `${p.first_name} ${p.last_name}`;
                tr.innerHTML = `
                    <td class="px-6 py-4 font-mono text-sm text-on-surface-variant group-hover:text-primary transition-colors">${p.id}</td>
                    <td class="px-6 py-4 font-medium text-on-surface">${fullName}</td>
                    <td class="px-6 py-4 text-on-surface-variant">${p.dob}</td>
                    <td class="px-6 py-4 text-on-surface-variant">${p.gender}</td>
                `;
                // Add click handler to select this patient and go to upload page
                tr.addEventListener('click', () => {
                    const selectEl = document.getElementById('param-patient');
                    if (selectEl) {
                        selectEl.value = p.id;
                    }
                    switchView('upload');
                });
                tableBody.appendChild(tr);
            });
        } catch (error) {
            console.error("Error loading patients:", error);
            tableBody.innerHTML = `
                <tr>
                    <td colspan="4" class="px-6 py-8 text-center text-error text-sm font-semibold">
                        Error loading patients: ${error.message}
                    </td>
                </tr>
            `;
        }
    };

    window.populatePatientDropdown = async function() {
        const selectEl = document.getElementById('param-patient');
        if (!selectEl) return;
        
        try {
            const res = await fetch('/api/patients');
            if (!res.ok) throw new Error('Failed to fetch patients');
            const patients = await res.json();
            
            const currentValue = selectEl.value;
            selectEl.innerHTML = '<option value="">Select a patient...</option>';
            
            patients.forEach(p => {
                const opt = document.createElement('option');
                opt.value = p.id;
                opt.textContent = `${p.first_name} ${p.last_name} (ID: ${p.id})`;
                selectEl.appendChild(opt);
            });
            
            if (currentValue && patients.some(p => p.id == currentValue)) {
                selectEl.value = currentValue;
            }
        } catch (error) {
            console.error("Error populating patient dropdown:", error);
        }
    };

    // Initial fetch if we are not on login screen
    if (!document.getElementById('login-screen') || document.getElementById('login-screen').classList.contains('hidden')) {
        updateDashboardData();
        window.fetchPatients();
        window.populatePatientDropdown();
    }

    // ===========================
    // REGISTER NEW PATIENT
    // ===========================
    const btnNewPatient = document.getElementById('btn-new-patient');
    const newPatientModal = document.getElementById('new-patient-modal');
    if (btnNewPatient && newPatientModal) {
        btnNewPatient.addEventListener('click', () => {
            newPatientModal.classList.remove('hidden');
        });
    }

    window.closeNewPatientModal = function() {
        const modal = document.getElementById('new-patient-modal');
        if (modal) {
            modal.classList.add('hidden');
            const form = document.getElementById('new-patient-form');
            if (form) form.reset();
        }
    };

    window.registerPatient = async function(event) {
        event.preventDefault();
        
        const firstName = document.getElementById('patient-first-name').value.trim();
        const lastName = document.getElementById('patient-last-name').value.trim();
        const dob = document.getElementById('patient-dob').value;
        const gender = document.getElementById('patient-gender').value;
        
        if (!firstName || !lastName || !dob || !gender) {
            alert('Please fill out all required fields.');
            return;
        }
        
        const submitBtn = event.target.querySelector('button[type="submit"]');
        const origBtnText = submitBtn.innerHTML;
        submitBtn.innerHTML = '<span class="material-symbols-outlined animate-spin">sync</span><span>Registering...</span>';
        submitBtn.style.pointerEvents = 'none';
        
        try {
            const formData = new FormData();
            formData.append('first_name', firstName);
            formData.append('last_name', lastName);
            formData.append('dob', dob);
            formData.append('gender', gender);
            
            const res = await fetch('/api/patients', {
                method: 'POST',
                body: formData
            });
            
            if (!res.ok) {
                const errData = await res.json();
                throw new Error(errData.detail || 'Failed to register patient');
            }
            
            window.closeNewPatientModal();
            
            if (window.showToast) {
                window.showToast('Patient registered successfully!', 'success');
            } else {
                alert('Patient registered successfully!');
            }
            
            if (window.fetchPatients) await window.fetchPatients();
            if (window.populatePatientDropdown) await window.populatePatientDropdown();
            
        } catch (error) {
            console.error("Error registering patient:", error);
            alert("Registration failed: " + error.message);
        } finally {
            submitBtn.innerHTML = origBtnText;
            submitBtn.style.pointerEvents = 'auto';
        }
    };

    // ===========================
    // SCAN HISTORY MODAL (VIEW ALL)
    // ===========================
    const btnViewAll = document.getElementById('btn-view-all');
    const scanHistoryModal = document.getElementById('scan-history-modal');
    const historyModalTbody = document.getElementById('history-modal-tbody');
    const scanHistorySearch = document.getElementById('scan-history-search');
    let allHistoryRecords = [];

    window.closeScanHistoryModal = function() {
        if (scanHistoryModal) {
            scanHistoryModal.classList.add('hidden');
        }
        if (scanHistorySearch) {
            scanHistorySearch.value = '';
        }
    };

    function renderHistoryModalRows(records) {
        if (!historyModalTbody) return;
        historyModalTbody.innerHTML = '';
        if (records.length === 0) {
            historyModalTbody.innerHTML = `
                <tr>
                    <td colspan="5" class="px-6 py-8 text-center text-on-surface-variant text-sm">
                        No matching scan records found.
                    </td>
                </tr>
            `;
            return;
        }

        records.forEach(item => {
            const tr = document.createElement('tr');
            tr.className = 'border-b border-white/5 hover:bg-white/5 transition-colors group cursor-pointer';
            const diagClass = item.diagnosis === 'Tumor Detected' ? 'text-error font-semibold' : 'text-tertiary';
            tr.innerHTML = `
                <td class="px-6 py-4 font-mono text-sm text-on-surface-variant group-hover:text-primary transition-colors">${item.case_id}</td>
                <td class="px-6 py-4 text-on-surface-variant text-sm">${item.timestamp}</td>
                <td class="px-6 py-4 text-on-surface text-sm font-medium">${item.patient_name || 'Anonymous Patient'}</td>
                <td class="px-6 py-4 text-sm ${diagClass}">${item.diagnosis}</td>
                <td class="px-6 py-4 font-mono text-sm text-on-surface-variant">${item.tumor_area}</td>
            `;
            // Optional click handler: switch to upload view or similar if needed
            historyModalTbody.appendChild(tr);
        });
    }

    if (btnViewAll && scanHistoryModal) {
        btnViewAll.addEventListener('click', async () => {
            scanHistoryModal.classList.remove('hidden');
            if (historyModalTbody) {
                historyModalTbody.innerHTML = `
                    <tr>
                        <td colspan="5" class="px-8 py-12 text-center text-on-surface-variant">
                            <span class="material-symbols-outlined animate-spin text-primary text-3xl">sync</span>
                            <div class="mt-2 text-sm">Loading scan history...</div>
                        </td>
                    </tr>
                `;
            }
            try {
                const res = await fetch('/api/history?limit=0');
                if (res.ok) {
                    const data = await res.json();
                    allHistoryRecords = data.history || [];
                    renderHistoryModalRows(allHistoryRecords);
                } else {
                    throw new Error('Failed to fetch scan history');
                }
            } catch (e) {
                console.error("Error fetching history:", e);
                if (historyModalTbody) {
                    historyModalTbody.innerHTML = `
                        <tr>
                            <td colspan="5" class="px-6 py-8 text-center text-error text-sm font-semibold">
                                Error loading history: ${e.message}
                            </td>
                        </tr>
                    `;
                }
            }
        });
    }

    if (scanHistorySearch) {
        scanHistorySearch.addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase().trim();
            if (!query) {
                renderHistoryModalRows(allHistoryRecords);
                return;
            }
            const filtered = allHistoryRecords.filter(item => {
                const caseId = (item.case_id || '').toLowerCase();
                const timestamp = (item.timestamp || '').toLowerCase();
                const patientName = (item.patient_name || '').toLowerCase();
                const diagnosis = (item.diagnosis || '').toLowerCase();
                return caseId.includes(query) || timestamp.includes(query) || patientName.includes(query) || diagnosis.includes(query);
            });
            renderHistoryModalRows(filtered);
        });
    }
});

window.exportCSV = function() {
    let csvContent = 'data:text/csv;charset=utf-8,';
    const rows = document.querySelectorAll('.overflow-x-auto table tr');
    
    rows.forEach(function(rowArray) {
        let row = [];
        rowArray.querySelectorAll('th, td').forEach(function(cell) {
            row.push(cell.innerText.replace(/,/g, ''));
        });
        csvContent += row.join(',') + '\r\n';
    });

    const encodedUri = encodeURI(csvContent);
    const link = document.createElement('a');
    link.setAttribute('href', encodedUri);
    link.setAttribute('download', 'training_progression.csv');
    document.body.appendChild(link);
    link.click();
    link.remove();
};
