
const startButton = document.querySelector("#start-recording");
const stopButton = document.querySelector("#stop-recording");
const status = document.querySelector("#recording-status");
const preview = document.querySelector("#recording-preview");
const uploadForm = document.querySelector("#recording-upload");
const saveButton = document.querySelector("#save-recording");

let recorder;
let recording;
let previewUrl;

startButton.addEventListener("click", async () => {
startButton.disabled = true;
status.textContent = "Waiting for microphone permission…";
let stream;

try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    recorder = new MediaRecorder(stream);
    const chunks = [];

    recorder.addEventListener("dataavailable", (event) => {
        if (event.data.size > 0) {
            chunks.push(event.data);
        }
    });

    recorder.addEventListener("stop", () => {
        stream.getTracks().forEach((track) => track.stop());
        startButton.disabled = false;
        stopButton.disabled = true;

        if (chunks.length === 0) {
            status.textContent = "No audio was captured. Try again.";
            return;
        }

        recording = new Blob(chunks, { type: recorder.mimeType });
        saveButton.disabled = false;

        previewUrl = URL.createObjectURL(recording);
        preview.src = previewUrl;
        preview.hidden = false;
        status.textContent = "Recording ready to play.";
    });

    recorder.start();
    recording = null;
    saveButton.disabled = true;
    preview.hidden = true;
    stopButton.disabled = false;
    status.textContent = "Recording…";
} catch (error) {
    stream?.getTracks().forEach((track) => track.stop());
    startButton.disabled = false;
    status.textContent = `Could not start recording: ${error.message}`;
}
});

stopButton.addEventListener("click", () => {
stopButton.disabled = true;
recorder.stop();
});

saveButton.addEventListener("click", async () => {
    if (!recording || recording.size === 0) {
        status.textContent = "Record audio before saving.";
        return;
    }

    const mimeType = recording.type.split(";")[0];
    const extension = {
        "audio/webm": "webm",
        "audio/mp4": "m4a",
        "audio/ogg": "ogg",
    }[mimeType];

    if (!extension) {
        status.textContent = `Unsupported audio format: ${recording.type}`;
        return;
    }

    const formData = new FormData(uploadForm);
    const audioFile = new Blob([recording], { type: mimeType });
    formData.append("presentation_audio", audioFile, `presentation.${extension}`);

    saveButton.disabled = true;
    startButton.disabled = true;
    status.textContent = "Saving recording…";

    try {
        const response = await fetch(window.location.pathname, {
            method: "POST",
            body: formData,
        });
        const result = await response.json();

        if (!response.ok || !result.saved) {
            throw new Error(result.error || "Could not save the recording.");
        }

        window.location.reload();
    } catch (error) {
        status.textContent = `Save failed: ${error.message}`;
        saveButton.disabled = false;
        startButton.disabled = false;
    }
});