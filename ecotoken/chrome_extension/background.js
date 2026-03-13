let stats = {};
let tracking = false;
let duration = 0;
let timer = null;


// SAVE DATA
function saveStats() {
    chrome.storage.local.set({
        stats: stats,
        duration: duration
    });
}


// MESSAGE HANDLER
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {

    // START ANALYSIS
    if (msg.action === "start") {

        stats = {};
        duration = 0;
        tracking = true;

        if (timer) clearInterval(timer);

        timer = setInterval(() => {

            if (tracking) {
                duration += 2000;
                saveStats();
            }

        }, 2000);

        saveStats();
    }


    // STOP ANALYSIS
    if (msg.action === "stop") {

        tracking = false;

        if (timer) {
            clearInterval(timer);
            timer = null;
        }

        saveStats();
    }


    // GET STATS
    if (msg.action === "getStats") {

        chrome.storage.local.get(["stats", "duration"], (data) => {

            const totalBytes =
                Object.values(data.stats || {})
                    .reduce((a, b) => a + b, 0);

            sendResponse({
                dataBytes: totalBytes,
                duration: data.duration || 0
            });

        });

        return true;
    }

});


// NETWORK TRACKING
chrome.webRequest.onCompleted.addListener(

    (details) => {

        if (!tracking) return;

        let size = 0;

        if (details.responseHeaders) {

            const header = details.responseHeaders.find(
                h => h.name.toLowerCase() === "content-length"
            );

            if (header) {
                size = parseInt(header.value);
            }

        }

        if (!size) {

            switch (details.type) {

                case "image":
                    size = 200000;
                    break;

                case "script":
                    size = 80000;
                    break;

                case "stylesheet":
                    size = 50000;
                    break;

                case "xmlhttprequest":
                case "fetch":
                    size = 120000;
                    break;

                case "media":
                    size = 500000;
                    break;

                default:
                    size = 40000;
            }

        }

        const origin = new URL(details.url).hostname;

        if (!stats[origin]) {
            stats[origin] = 0;
        }

        stats[origin] += size;

        saveStats();

    },

    { urls: ["<all_urls>"] },
    ["responseHeaders"]
);