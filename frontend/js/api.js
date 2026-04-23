function captureAndSend() {
    const ctx = canvas.getContext('2d');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);

    canvas.toBlob(blob => {
        const formData = new FormData();
        formData.append("image", blob);

        fetch("http://127.0.0.1:5000/predict", {
            method: "POST",
            body: formData
        })
        .then(res => res.json())
        .then(data => {
            if (data.status === "complete") {
                // Show final result and the OK button
                alert(`Attendance Complete!\nStudent: ${data.person}\nDominant Emotion: ${data.dominant_emotion}\nFocus Level: ${data.percentage}`);
                document.getElementById("ok-btn").style.display = "block";
            }
            updateUI(data); // Pass progress data to UI
        });
    });
}

// Keep the interval, but the backend will handle the 5-second filter
setInterval(captureAndSend, 2000); 

// Reset function for the button
async function startNextStudent() {
    const response = await fetch('http://127.0.0.1:5000/reset_attendance', { method: 'POST' });
    const result = await response.json();
    
    if (result.status === "ready") {
        document.getElementById("ok-btn").style.display = "none";
        
        // NEW: Reset the name display for the next student
        document.getElementById("current-user-name").innerText = "Waiting for Detection...";
        
        alert("System ready for the next student.");
    }
}