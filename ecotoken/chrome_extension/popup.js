// ==============================
// PROMPT COMPRESSION
// ==============================

document.getElementById("compressBtn").addEventListener("click", async () => {

    const prompt = document.getElementById("prompt").value.trim();
    const resultDiv = document.getElementById("result");

    if (!prompt) {
        resultDiv.innerText = "Please enter some text to optimize.";
        return;
    }

    resultDiv.innerText = "Optimizing...";

    try {

        const response = await fetch("http://127.0.0.1:5000/optimize", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: prompt })
        });

        const data = await response.json();

        resultDiv.innerHTML = `
            <b>Optimized Prompt:</b><br>
            ${data.compressed_prompt}

            <br><br>
            Tokens Saved: ${data.origin_tokens - data.compressed_tokens}<br>
            Electricity Saved: ${data.energy_saved}<br>
            Water Saved: ${data.water_saved}
        `;

    } catch (err) {

        resultDiv.innerText = "Error: " + err.message;

    }

});


// OPEN DASHBOARD
document.getElementById("dashboardBtn").addEventListener("click", () => {

    chrome.tabs.create({
        url: "http://127.0.0.1:5000/dashboard"
    });

});


// START ANALYSIS
document.getElementById("startAnalysis").onclick = () => {

    chrome.runtime.sendMessage({ action: "start" });

    document.getElementById("carbonResult").innerText =
        "Carbon analysis started.";

};


// STOP ANALYSIS
document.getElementById("stopAnalysis").onclick = () => {

    chrome.runtime.sendMessage({ action: "stop" });

    document.getElementById("carbonResult").innerText =
        "Carbon analysis stopped.";

};


// SHOW RESULTS
document.getElementById("showCarbon").onclick = () => {

    chrome.runtime.sendMessage({ action: "getStats" }, (stats) => {

        if (!stats) {
            document.getElementById("carbonResult").innerText =
                "Start analysis first.";
            return;
        }

        const result = calculateImpact(stats);

        document.getElementById("carbonResult").innerHTML = `
        Browsing Time: ${result.time} min<br>
        Data Used: ${result.data} MB<br>
        Energy Used: ${result.energy} kWh<br>
        CO₂ Emissions: ${result.co2} g<br><br>

        Equivalent Smartphone Charges: ${result.phone}<br>
        Equivalent Car Distance: ${result.car} km
        `;

    });

};


// CARBON CALCULATION
function calculateImpact(stats) {

    const CARBON_INTENSITY = 519;
    const KWH_PER_BYTE_DATACENTER = 0.00000000072;
    const KWH_PER_BYTE_NETWORK = 0.00000000152;
    const KWH_PER_MINUTE_DEVICE = 0.00021;

    const CO2_PER_KM_CAR = 220;
    const CO2_PER_PHONE_CHARGE = 8.3;

    const totalBytes = Number(stats.dataBytes || 0);

    const durationMinutes =
        (Number(stats.duration || 0)) / 60000;

    const dataMB =
        totalBytes / (1024 * 1024);

    const kWhDataCenter =
        totalBytes * KWH_PER_BYTE_DATACENTER;

    const kWhNetwork =
        totalBytes * KWH_PER_BYTE_NETWORK;

    const kWhDevice =
        durationMinutes * KWH_PER_MINUTE_DEVICE;

    const totalEnergy =
        kWhDataCenter + kWhNetwork + kWhDevice;

    const totalCO2 =
        totalEnergy * CARBON_INTENSITY;

    const phoneCharges =
        totalCO2 / CO2_PER_PHONE_CHARGE;

    const carDistance =
        totalCO2 / CO2_PER_KM_CAR;

    return {
        time: durationMinutes.toFixed(2),
        data: dataMB.toFixed(2),
        energy: totalEnergy.toFixed(4),
        co2: totalCO2.toFixed(2),
        phone: phoneCharges.toFixed(2),
        car: carDistance.toFixed(3)
    };

}
// TAB SWITCHING

const tabPrompt = document.getElementById("tabPrompt");
const tabCarbon = document.getElementById("tabCarbon");

const ecoSection = document.getElementById("ecoSection");
const carbonSection = document.getElementById("carbonSection");

tabPrompt.onclick = () => {

    tabPrompt.classList.add("active");
    tabCarbon.classList.remove("active");

    ecoSection.classList.add("active");
    carbonSection.classList.remove("active");

};

tabCarbon.onclick = () => {

    tabCarbon.classList.add("active");
    tabPrompt.classList.remove("active");

    carbonSection.classList.add("active");
    ecoSection.classList.remove("active");

};

// THEME SYNC
async function initTheme() {
    try {
        const response = await fetch("http://127.0.0.1:5000/api/theme");
        const data = await response.json();
        if (data.theme === 'dark') {
            document.body.classList.add('dark-theme');
        } else {
            document.body.classList.remove('dark-theme');
        }
    } catch (err) {
        console.error("Theme sync failed:", err);
    }
}

document.addEventListener("DOMContentLoaded", initTheme);