console.log("✅ Content script running");

chrome.runtime.onMessage.addListener((req, sender, sendResponse) => {

    if (req.action === "getJob") {

        // Click all "See more" buttons
        document.querySelectorAll("button").forEach(btn => {
            if (btn.innerText.toLowerCase().includes("see more")) {
                btn.click();
            }
        });

        setTimeout(() => {

            let sections = [];

            document.querySelectorAll(
                '.jobs-box__html-content, .jobs-description__content'
            ).forEach(el => {
                sections.push(el.innerText);
            });

            let fullText = sections.join("\n\n");

            console.log("✅ FULL JOB LENGTH:", fullText.length);

            sendResponse({ job: fullText });

        }, 800); // wait for expansion

        return true; // async response
    }
});
