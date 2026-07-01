let attackHistory = [];

const chart = new Chart(document.getElementById("attackChart"), {
    type: "line",
    data: {
        labels: [],
        datasets: [{
            label: "Active Attacks",
            data: [],
            borderWidth: 3,
            tension: 0.3,
            fill: false
        }]
    },
    options: {
        responsive: true,
        animation: false,
        scales: {
            y: {
                beginAtZero: true,
                suggestedMax: 5
            }
        }
    }
});

async function loadDashboard() {

    // ---------------- DEVICES ----------------

    const deviceResponse = await fetch("/devices");
    const devices = await deviceResponse.json();

    const grid = document.getElementById("devicesGrid");
    grid.innerHTML = "";

    let activeAlerts = 0;

    devices.forEach(device => {

        if (device.status === "UNDER ATTACK")
            activeAlerts++;

        grid.innerHTML += `
        <div class="device-card"
        onclick='showDevicePopup(${JSON.stringify(device)})'>

            <h3>${device.name}</h3>

            <p><b>Device ID:</b> ${device.device_id}</p>

            <p><b>Location:</b> ${device.location}</p>

            <p>
            <b>Status:</b>

            <span class="badge ${
                device.status === "ONLINE"
                    ? "badge-online"
                    : "badge-attack"
            }">

            ${device.status}

            </span>

            </p>

            <p>

            <b>Risk:</b>

            <span class="${
                device.risk === "LOW"
                    ? "risk-low"
                    : device.risk === "MEDIUM"
                    ? "risk-medium"
                    : device.risk === "HIGH"
                    ? "risk-high"
                    : "risk-critical"
            }">

            ${device.risk}

            </span>

            </p>

            <p><b>CPU:</b> ${device.cpu}%</p>

            <p><b>Network:</b> ${device.network} Mbps</p>

        </div>
        `;

        // ---------- Smart City Map ----------

        let node = document.getElementById(device.device_id);

        if (node) {

            if (device.status === "UNDER ATTACK")
                node.classList.add("attack");
            else
                node.classList.remove("attack");
        }

    });

    document.getElementById("totalDevices").innerText = devices.length;
    document.getElementById("activeAlerts").innerText = activeAlerts;

    // ---------------- SYSTEM STATUS ----------------

    const status = document.getElementById("systemStatus");
    const banner = document.getElementById("alertBanner");

    if (activeAlerts === 0) {

        status.className = "status normal";
        status.innerHTML = "NORMAL OPERATION";

        banner.classList.add("hidden");

    }

    else if (activeAlerts <= 2) {

        status.className = "status attack";
        status.innerHTML = "SUSPICIOUS ACTIVITY";

        banner.classList.remove("hidden");

    }

    else {

        status.className = "status attack";
        status.innerHTML = "ATTACK DETECTED";

        banner.classList.remove("hidden");

    }

    // ---------------- INCIDENT ----------------

    const incidentResponse = await fetch("/incident");
    const incident = await incidentResponse.json();

    const incidentDiv = document.getElementById("incident");

    if (incident.case_id) {

        incidentDiv.innerHTML = `
            <p><b>Case ID:</b> ${incident.case_id}</p>
            <p><b>Device:</b> ${incident.device_id}</p>
            <p><b>Attack:</b> ${incident.attack_type}</p>
            <p><b>Severity:</b> ${incident.severity}</p>
            <p><b>Confidence:</b> ${incident.confidence}%</p>
            <p><b>Status:</b> ${incident.status}</p>
            <p><b>Recommendation:</b> ${incident.recommendation}</p>
            <p><b>Timestamp:</b> ${incident.timestamp}</p>
            <p><b>Blockchain:</b> ${incident.block_hash.substring(0,20)}...</p>
        `;

    } else {

        incidentDiv.innerHTML = "No active incident.";

    }

    // ---------------- LOGS ----------------

    const logsResponse = await fetch("/data");
    const logs = await logsResponse.json();

    const tbody = document.getElementById("logs");
    tbody.innerHTML = "";

    logs.forEach(log => {

        tbody.innerHTML += `
        <tr>

            <td>${log.device_id}</td>

            <td>${log.attack_type}</td>

            <td>${log.confidence}%</td>

            <td>${log.timestamp}</td>

            <td>${log.block_hash}</td>

        </tr>
        `;

    });

    document.getElementById("casesToday").innerText = logs.length;
    document.getElementById("blockchainCount").innerText = logs.length;

    // ---------------- TIMELINE ----------------

    attackHistory.push(activeAlerts);

    if (attackHistory.length > 20)
        attackHistory.shift();

    chart.data.labels = attackHistory.map((_, i) => i + 1);
    chart.data.datasets[0].data = attackHistory;
    chart.update();

}

loadDashboard();

setInterval(loadDashboard, 3000);
function filterLogs(){

    let input = document.getElementById("searchBox").value.toLowerCase();

    let rows = document.querySelectorAll("#logs tr");

    rows.forEach(row=>{

        let device = row.cells[0].innerText.toLowerCase();

        row.style.display =
            device.includes(input)
            ? ""
            : "none";

    });

}
function showDevicePopup(device){

document.getElementById("devicePopup").classList.remove("hidden");

document.getElementById("popupTitle").innerHTML=device.name;

document.getElementById("popupBody").innerHTML=`

<b>Device ID:</b> ${device.device_id}<br><br>

<b>Location:</b> ${device.location}<br><br>

<b>Status:</b> ${device.status}<br><br>

<b>Risk:</b> ${device.risk}<br><br>

<b>CPU:</b> ${device.cpu}%<br><br>

<b>Network:</b> ${device.network} Mbps

`;

}

function closePopup(){

document.getElementById("devicePopup").classList.add("hidden");

}