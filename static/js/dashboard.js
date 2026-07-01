const state = {
    devices: [],
    logs: [],
    selectedDeviceId: null,
    chart: null
};

const deviceIcons = {
    Device_1: "📷",
    Device_2: "⚡",
    Device_3: "🏥",
    Device_4: "🅿️",
    Device_5: "💡"
};

const elements = {
    deviceCards: document.getElementById("deviceCards"),
    cityMap: document.getElementById("cityMap"),
    deviceDetails: document.getElementById("deviceDetails"),
    searchBox: document.getElementById("searchBox"),
    logsBody: document.getElementById("logs"),
    statusBanner: document.getElementById("statusBanner"),
    statusBadge: document.getElementById("statusBadge"),
    statusTitle: document.getElementById("statusTitle"),
    statusSubtitle: document.getElementById("statusSubtitle"),
    totalDevices: document.getElementById("totalDevices"),
    activeAlerts: document.getElementById("activeAlertsCard"),
    casesToday: document.getElementById("casesTodayCard"),
    blockchainCount: document.getElementById("blockchainCountCard"),
    themeToggle: document.getElementById("themeToggle")
};

const statusState = [
    { min: 0, label: "NORMAL OPERATION", badge: "NORMAL", subtitle: "All devices are operating within expected parameters.", className: "status-card" },
    { min: 1, max: 2, label: "SUSPICIOUS ACTIVITY", badge: "SUSPICIOUS", subtitle: "Minor anomalies detected. Monitoring closely.", className: "status-card status-suspicious" },
    { min: 3, max: 4, label: "UNDER INVESTIGATION", badge: "INVESTIGATION", subtitle: "Multiple alerts active. Incident response engaged.", className: "status-card status-investigation" },
    { min: 5, label: "ATTACK DETECTED", badge: "ALERT", subtitle: "Critical threat activity identified. Immediate action required.", className: "status-card status-alert" }
];

const chartConfig = {
    type: "line",
    data: {
        labels: [],
        datasets: [{
            label: "Network Threat Score",
            data: [],
            borderColor: "#60a5fa",
            backgroundColor: "rgba(96, 165, 250, 0.18)",
            tension: 0.35,
            fill: true,
            pointRadius: 2,
            borderWidth: 3
        }]
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
            x: { grid: { display: false }, ticks: { color: "#94a3b8" } },
            y: {
                beginAtZero: true,
                suggestedMax: 1,
                ticks: { stepSize: 1, callback: value => value === 1 ? "Attack" : "Benign", color: "#94a3b8" },
                grid: { color: "rgba(148, 163, 184, 0.12)" }
            }
        },
        plugins: { legend: { display: false } },
        interaction: { intersect: false, mode: "index" }
    }
};

const getStatusMeta = activeAlerts => statusState.find(state => state.max !== undefined
    ? activeAlerts >= state.min && activeAlerts <= state.max
    : activeAlerts >= state.min) || statusState[0];

const getRiskClass = risk => risk === "LOW" ? "risk-low" : risk === "MEDIUM" ? "risk-medium" : risk === "HIGH" ? "risk-high" : "risk-critical";
const getStatusClass = status => status === "ONLINE" ? "badge-online" : "badge-attack";

const createDeviceCard = device => {
    const cpuWidth = Math.min(100, Math.max(5, device.cpu));
    const networkWidth = Math.min(100, Math.max(10, Math.round((device.network / 140) * 100)));
    const selectedClass = state.selectedDeviceId === device.device_id ? "selected-card" : "";
    return `
        <article class="device-card ${selectedClass}" data-device-id="${device.device_id}">
            <div class="device-card-top">
                <div class="device-info">
                    <span class="device-icon">${deviceIcons[device.device_id] || "💠"}</span>
                    <div>
                        <div class="device-name">${device.name}</div>
                        <div class="device-meta">
                            <span class="${getStatusClass(device.status)}">${device.status}</span>
                            <span class="${getRiskClass(device.risk)}">${device.risk}</span>
                        </div>
                    </div>
                </div>
                <span class="badge badge-online">${device.device_id}</span>
            </div>
            <div class="detail-row">
                <div class="detail-label">Location</div>
                <div class="detail-value">${device.location}</div>
            </div>
            <div class="progress-row">
                <div class="progress-label"><span>CPU</span><span>${device.cpu}%</span></div>
                <div class="progress-bar"><div class="progress-fill" style="width:${cpuWidth}%"></div></div>
            </div>
            <div class="progress-row">
                <div class="progress-label"><span>Network</span><span>${device.network} Mbps</span></div>
                <div class="progress-bar"><div class="progress-fill" style="width:${networkWidth}%"></div></div>
            </div>
        </article>
    `;
};

const createMapNode = device => {
    const mapAlert = device.status === "UNDER ATTACK" ? "map-alert" : "";
    const selectedClass = state.selectedDeviceId === device.device_id ? "selected-node" : "";
    return `
        <button type="button" class="map-node ${mapAlert} ${selectedClass}" data-device-id="${device.device_id}">
            <span class="map-node-icon">${deviceIcons[device.device_id] || "💠"}</span>
            <span class="map-node-title">${device.name}</span>
            <span class="map-node-subtitle">${device.location}</span>
        </button>
    `;
};

const renderDeviceCards = () => {
    elements.deviceCards.innerHTML = state.devices.map(createDeviceCard).join("");
    document.querySelectorAll(".device-card").forEach(card => {
        card.addEventListener("click", () => {
            const id = card.dataset.deviceId;
            const device = state.devices.find(item => item.device_id === id);
            if (device) showDetails(device);
        });
    });
};

const renderMapNodes = () => {
    elements.cityMap.innerHTML = state.devices.map(createMapNode).join("");
    document.querySelectorAll(".map-node").forEach(node => {
        node.addEventListener("click", () => {
            const id = node.dataset.deviceId;
            const device = state.devices.find(item => item.device_id === id);
            if (device) showDetails(device);
        });
    });
};

const setSelectedDevice = deviceId => {
    state.selectedDeviceId = deviceId;
    document.querySelectorAll(".device-card").forEach(card => card.classList.toggle("selected-card", card.dataset.deviceId === deviceId));
    document.querySelectorAll(".map-node").forEach(node => node.classList.toggle("selected-node", node.dataset.deviceId === deviceId));
};

const updateStatusBanner = activeAlerts => {
    const meta = getStatusMeta(activeAlerts);
    elements.statusBanner.className = meta.className;
    elements.statusBadge.textContent = meta.badge;
    elements.statusTitle.textContent = meta.label;
    elements.statusSubtitle.textContent = meta.subtitle;
};

const renderStats = () => {
    const activeAlerts = state.devices.filter(device => device.status === "UNDER ATTACK").length;
    const cases = state.logs.length;
    elements.totalDevices.textContent = state.devices.length;
    elements.activeAlerts.textContent = activeAlerts;
    elements.casesToday.textContent = cases;
    elements.blockchainCount.textContent = cases;
    updateStatusBanner(activeAlerts);
};

const renderLogs = () => {
    elements.logsBody.innerHTML = state.logs.map(log => `
        <tr>
            <td>${log.device_id}</td>
            <td>${log.attack_type}</td>
            <td>${log.confidence}%</td>
            <td>${log.timestamp}</td>
            <td>${log.block_hash}</td>
        </tr>
    `).join("");
    filterLogs();
};

const renderTimeline = () => {
    const timelineData = state.logs.slice(-20).map(log => ({
        label: log.timestamp.split(" ")[1] || log.timestamp,
        value: log.attack_type.toLowerCase() === "benign" ? 0 : 1
    }));
    state.chart.data.labels = timelineData.map(item => item.label);
    state.chart.data.datasets[0].data = timelineData.map(item => item.value);
    state.chart.update();
};

const filterLogs = () => {
    const query = elements.searchBox.value.trim().toLowerCase();
    document.querySelectorAll("#logs tr").forEach(row => {
        const deviceText = row.cells[0].textContent.toLowerCase();
        const attackText = row.cells[1].textContent.toLowerCase();
        row.style.display = deviceText.includes(query) || attackText.includes(query) ? "" : "none";
    });
};

const renderInvestigationEmpty = device => {
    elements.deviceDetails.innerHTML = `
        <div class="empty-state">
            <p>Loading forensic details for <strong>${device.name}</strong>...</p>
        </div>
    `;
};

const renderInvestigationDetails = (device, incident) => {
    const incidentExists = incident && incident.case_id;
    const incidentDetails = incidentExists ? `
        <div class="detail-card">
            <div class="detail-row">
                <span class="detail-label">Latest Attack</span>
                <span class="detail-value">${incident.attack_type}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Confidence</span>
                <span class="detail-value">${incident.confidence}%</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Blockchain Hash</span>
                <span class="detail-value">${incident.block_hash}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Recommendation</span>
                <span class="detail-value">${incident.recommendation}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Timestamp</span>
                <span class="detail-value">${incident.timestamp}</span>
            </div>
        </div>
        <div class="action-group">
            <a href="/download-evidence/${device.device_id}" class="action-btn primary">⬇ Download Blockchain Evidence</a>
            <a href="/download-report" class="action-btn secondary">📄 Generate PDF Report</a>
        </div>
    ` : `
        <div class="detail-card">
            <div class="detail-row">
                <span class="detail-value">No incident data is available for this device yet.</span>
            </div>
        </div>
        <div class="action-group">
            <button class="action-btn secondary disabled">No evidence available</button>
        </div>
    `;

    elements.deviceDetails.innerHTML = `
        <div class="detail-card">
            <div class="detail-row">
                <span class="detail-label">Device Name</span>
                <span class="detail-value">${device.name}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Device ID</span>
                <span class="detail-value">${device.device_id}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Location</span>
                <span class="detail-value">${device.location}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Status</span>
                <span class="detail-value">${device.status}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Risk Level</span>
                <span class="detail-value">${device.risk}</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">CPU Usage</span>
                <span class="detail-value">${device.cpu}%</span>
            </div>
            <div class="detail-row">
                <span class="detail-label">Network Usage</span>
                <span class="detail-value">${device.network} Mbps</span>
            </div>
        </div>
        ${incidentDetails}
    `;
};

const showDetails = async device => {
    setSelectedDevice(device.device_id);
    renderInvestigationEmpty(device);
    const panel = document.getElementById("investigationPanel");
    if (panel) panel.scrollIntoView({ behavior: "smooth", block: "start" });
    const response = await fetch(`/device/${device.device_id}`);
    const incident = await response.json();
    renderInvestigationDetails(device, incident);
};

const initializeTheme = () => {
    const themeToggle = document.getElementById("themeToggle");
    if (!themeToggle) return;

    const setButtonText = isDark => {
        themeToggle.innerHTML = isDark ? "☀ Light Mode" : "🌙 Dark Mode";
    };

    const applyTheme = isDark => {
        document.body.classList.toggle("dark", isDark);
        setButtonText(isDark);
    };

    applyTheme(localStorage.getItem("theme") === "dark");

    themeToggle.addEventListener("click", () => {
        const isDark = !document.body.classList.contains("dark");
        applyTheme(isDark);
        localStorage.setItem("theme", isDark ? "dark" : "light");
    });
};

const initializeChart = () => {
    const chartCanvas = document.getElementById("attackChart");
    state.chart = new Chart(chartCanvas, chartConfig);
};

const refreshDashboard = async () => {
    const [devicesResponse, logsResponse] = await Promise.all([fetch("/devices"), fetch("/data")]);
    state.devices = await devicesResponse.json();
    state.logs = await logsResponse.json();
    renderStats();
    renderDeviceCards();
    renderMapNodes();
    renderTimeline();
    renderLogs();
    if (state.selectedDeviceId) {
        const selectedDevice = state.devices.find(device => device.device_id === state.selectedDeviceId);
        if (selectedDevice) setSelectedDevice(selectedDevice.device_id);
    }
};

const initializeSearch = () => {
    elements.searchBox.addEventListener("input", filterLogs);
};

const initDashboard = () => {
    initializeTheme();
    initializeChart();
    initializeSearch();
    refreshDashboard();
    setInterval(refreshDashboard, 5000);
};

document.addEventListener("DOMContentLoaded", initDashboard);

