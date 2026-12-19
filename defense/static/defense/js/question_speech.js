const readQuestionButton = document.querySelector("#read-question");
const questionText = document.querySelector("#question-text");
const speechStatus = document.querySelector("#speech-status");
const startAnswerButton = document.querySelector("#start-recording");

if ("speechSynthesis" in window) {
    const speech = window.speechSynthesis;
    readQuestionButton.hidden = false;

    readQuestionButton.addEventListener("click", () => {
        if (startAnswerButton.disabled) {
            speechStatus.textContent = "Finish recording before playing the question.";
            return;
        }

        speech.cancel();
        speechStatus.textContent = "";

        const question = new SpeechSynthesisUtterance(questionText.textContent.trim());
        question.lang = "en-US";
        question.onerror = (event) => {
            if (!["canceled", "interrupted"].includes(event.error)) {
                speechStatus.textContent = "Could not read the question aloud.";
            }
        };

        speech.speak(question);
    });

    startAnswerButton.addEventListener("click", () => {
        speech.cancel();
        speechStatus.textContent = "";
    });
}

console.log("Hello world!")