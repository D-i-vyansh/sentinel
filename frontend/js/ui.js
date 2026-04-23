/**
 * MAIN UI UPDATER
 * This is the heart of your frontend. It handles all visual updates.
 */
function updateUI(data) {
    try {
        // 1. Get DOM Elements with safety checks
        const nameDisplay = document.getElementById("current-user-name");
        const emotionText = document.getElementById("emotion-text");
        const confidenceText = document.querySelector(".top-right");
        
        // Data Extraction
        const emotion = (data.status === "complete" ? data.dominant_emotion : data.emotion) || "searching...";
        const confidence = data.confidence || 0;
        const person = data.person || "Unknown";

        // 2. Update HUD Labels
        if (emotionText) emotionText.innerText = "DETECTED: " + emotion.toUpperCase();
        if (confidenceText) confidenceText.innerText = "CONFIDENCE: " + (confidence * 100).toFixed(1) + "%";

        // 3. Update the Student Name Safely
        if (nameDisplay && person !== "Unknown" && person !== null) {
            const formattedName = String(person).charAt(0).toUpperCase() + String(person).slice(1);
            nameDisplay.innerText = formattedName;
        }

        // 4. Update the Graphs & Circle (The 42% replacement)
        updateLiveVisuals(emotion);

        // 5. NEW: Add to Incident Log (Only if person is known)
        if (person !== "Unknown") {
            addIncidentEntry(person, emotion);
        }

    } catch (err) {
        // This catch block prevents the camera from stopping if a UI error happens
        console.error("UI Update Error (Loop continues):", err);
    }
}

/**
 * UPDATES THE CIRCLE AND SIDE BARS
 */
function updateLiveVisuals(emotion) {
    const scoreText = document.getElementById("live-wellbeing-text");
    const circle = document.querySelector(".circle.orange");
    const statusMsg = document.getElementById("wellbeing-status");
    const bars = document.querySelectorAll(".bar-fill");

    const scoreMap = {
        happy:    { wellbeing: 92, focus: 85, anxiety: 10, fatigue: 15 },
        neutral:  { wellbeing: 75, focus: 70, anxiety: 20, fatigue: 25 },
        sad:      { wellbeing: 45, focus: 35, anxiety: 65, fatigue: 80 },
        angry:    { wellbeing: 32, focus: 30, anxiety: 85, fatigue: 55 },
        fear:     { wellbeing: 22, focus: 20, anxiety: 90, fatigue: 65 },
        disgust:  { wellbeing: 15, focus: 40, anxiety: 55, fatigue: 45 },
        contempt: { wellbeing: 35, focus: 45, anxiety: 50, fatigue: 40 },
        "searching...": { wellbeing: 0, focus: 0, anxiety: 0, fatigue: 0 }
    };

    const scores = scoreMap[emotion.toLowerCase()] || { wellbeing: 50, focus: 50, anxiety: 50, fatigue: 50 };
    const wbScore = scores.wellbeing;

    // Update Number & Circle
    if (scoreText) scoreText.textContent = wbScore + "%";
    if (circle) circle.setAttribute("stroke-dasharray", `${wbScore}, 100`);

    // Update Status Warning Logic
    if (statusMsg) {
        if (wbScore > 60) {
            statusMsg.innerText = "STABLE: Happy";
            statusMsg.style.color = "#4CAF50";
        } else if (wbScore >= 30) {
            statusMsg.innerText = "WARNING: Stressed";
            statusMsg.style.color = "#ff9f43";
        } else {
            statusMsg.innerText = "CRITICAL: Highly Stressed";
            statusMsg.style.color = "#ff4757";
        }
    }

    // Update side bars
    if (bars.length >= 3) {
        bars[0].style.width = scores.focus + "%";
        bars[1].style.width = scores.anxiety + "%";
        bars[2].style.width = scores.fatigue + "%";
    }
}

/**
 * DYNAMIC INCIDENT LOGGER
 */
function addIncidentEntry(person, emotion) {
    const container = document.getElementById("incident-log-container");
    if (!container) return; // Safety check: stops if container is missing

    const negativeEmotions = ["sad", "angry", "fear", "disgust"];
    const currentEmotion = emotion.toLowerCase();
    
    if (!negativeEmotions.includes(currentEmotion)) return;

    const messages = {
        sad: "Persistent negative affect. Engagement low.",
        angry: "Frustration patterns detected. Potential distress.",
        fear: "High anxiety cues. Support recommended.",
        disgust: "Strong aversion cues recorded."
    };

    const now = new Date();
    const timeStr = now.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false });

    const isHighRisk = currentEmotion === "fear" || currentEmotion === "angry";
    const entryHtml = `
        <div class="log-entry ${isHighRisk ? 'high-risk' : ''}">
            <span class="time">${timeStr}</span>
            <span class="msg">Student ${person.toUpperCase()}: ${messages[currentEmotion]}</span>
        </div>
    `;

    // Remove placeholder if it's there
    const placeholder = container.querySelector(".log-placeholder");
    if (placeholder) placeholder.remove();
    
    container.insertAdjacentHTML('afterbegin', entryHtml);

    // Keep only last 5
    if (container.children.length > 5) {
        container.removeChild(container.lastChild);
    }
}

// Function for the Red Button
function triggerAlertNotification() {
    const nameDisplay = document.getElementById("current-user-name");
    const person = nameDisplay ? nameDisplay.innerText : "Student";
    
    if (person.includes("Waiting")) {
        alert("No student detected yet.");
    } else {
        alert(`SYSTEM: Distress report for ${person} has been dispatched to Counselor Singhal.`);
    }
}