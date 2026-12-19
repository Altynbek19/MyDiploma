const transcriptionForm = document.querySelector("[data-transcription-target]");

if (transcriptionForm) {
    const transcriptInput = document.getElementById(
        transcriptionForm.dataset.transcriptionTarget
    );
    const transcriptionStatus = document.querySelector("#transcription-status");
    const transcribeButton = transcriptionForm.querySelector("button");

    transcriptionForm.addEventListener("submit", async (event) => {
        event.preventDefault();

        if (transcriptInput.value.trim() &&
            !window.confirm("Replace the text in the editor with a Whisper draft?")) {
            return;
        }

        transcribeButton.disabled = true;
        transcriptInput.readOnly = true;
        transcriptionStatus.textContent = "Transcribing…";

        try {
            const endpoint = transcriptionForm.getAttribute("action") || window.location.href;
            const response = await fetch(endpoint, {
                method: "POST",
                body: new FormData(transcriptionForm),
            });
            const contentType = response.headers.get("content-type") || "";

            if (!contentType.includes("application/json")) {
                throw new Error(`Server returned HTML (HTTP ${response.status}).`);
            }

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || "Transcription failed.");
            }

            transcriptInput.value = result.transcript;
            transcriptionStatus.textContent = "Draft ready. Review it and click Save Transcript.";
        } catch (error) {
            transcriptionStatus.textContent = `Could not transcribe: ${error.message}`;
        } finally {
            transcribeButton.disabled = false;
            transcriptInput.readOnly = false;
        }
    });
}