const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;

const recognition = new SpeechRecognition();
recognition.continuous = true;
recognition.interimResults = true;
recognition.lang = "en-US";

let finalTranscript = "";

window.addEventListener("DOMContentLoaded", () => {
  const startBtn = document.getElementById("start-btn");
  const stopBtn = document.getElementById("stop-btn");
  const output = document.getElementById("output");

  if (!SpeechRecognition) {
    output.textContent = "Speech Recognition not supported in this browser.";
    return;
  }

  startBtn.onclick = () => {
    finalTranscript = "";
    recognition.start();
    output.textContent = "Listening...";
  };

  stopBtn.onclick = () => {
    recognition.stop();
    output.textContent = "Stopped listening.";
  };

  recognition.onresult = (event) => {
    let interimTranscript = "";
    for (let i = event.resultIndex; i < event.results.length; i++) {
      const transcript = event.results[i][0].transcript;
      if (event.results[i].isFinal) finalTranscript += transcript + " ";
      else interimTranscript += transcript;
    }

    const combinedText = finalTranscript + interimTranscript;

    output.textContent = combinedText;
    const streamlitMsg = { text: combinedText };
    window.parent.postMessage({ isStreamlitMessage: true, type: "streamlit:setComponentValue", ...streamlitMsg }, "*");
  };
});
