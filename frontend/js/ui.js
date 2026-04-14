function updateUI(data) {
    const emotion = data.emotion;
    const confidence = data.confidence;

    // Update emotion text
    document.getElementById("emotion-text").innerText =
        "DETECTED: " + emotion.toUpperCase();

    // Update confidence
    document.querySelector(".top-right").innerText =
        "CONFIDENCE: " + (confidence * 100).toFixed(1) + "%";

    updateScore(emotion);
}

function updateScore(emotion) {

    let scoreMap = {
        happy: 90,
        neutral: 70,
        sad: 40,
        angry: 30,
        fear: 35,
        disgust: 25,
        contempt: 30,
        surprise: 75
    };

    let score = scoreMap[emotion] || 50;

    document.querySelector(".percentage").innerText = score + "%";

    let circle = document.querySelector(".circle.orange");
    circle.setAttribute("stroke-dasharray", score + ", 100");
}

function updateUI(data) {
    try {
        const emotion = data.emotion || "unknown";
        const confidence = data.confidence || 0;

        let el = document.getElementById("emotion-text");
        if (el) {
            el.innerText = "DETECTED: " + emotion.toUpperCase();
        }

        let conf = document.querySelector(".top-right");
        if (conf) {
            conf.innerText = "CONFIDENCE: " + (confidence * 100).toFixed(1) + "%";
        }

    } catch (err) {
        console.error("UI error:", err);
    }
}