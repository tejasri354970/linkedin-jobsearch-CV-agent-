const status = document.getElementById("status");

document.getElementById("generate").onclick = async () => {

    status.innerText = "Analyzing job...";

    let [tab] = await chrome.tabs.query({active: true, currentWindow: true});

    await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        files: ["content.js"]
    });

    chrome.tabs.sendMessage(tab.id, {action: "getJob"}, async (response) => {

        status.innerText = "AI tailoring resume...";

        let res = await fetch("http://127.0.0.1:8000/tailor", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({jobDesc: response.job})
        });

        let data = await res.json();

        document.getElementById("output").value = data.resume;
        document.getElementById("score").value = data.match;

        status.innerText = "✅ Done!";
    });
};

document.getElementById("uploadCV").onclick = async () => {

    let file = document.getElementById("cvFile").files[0];

    let formData = new FormData();
    formData.append("file", file);

    await fetch("http://127.0.0.1:8000/upload-cv", {
        method: "POST",
        body: formData
    });

    status.innerText = "✅ CV uploaded!";
};
