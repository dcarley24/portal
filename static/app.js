// Client-side logic for Player Events and Telemetry

let playerInstance = null;
let lastPosition = 0;
let checkInterval = null;

// Telemetry Sender
async function sendEvent(type, value = null, position = 0) {
    if (typeof MODULE_ID === 'undefined') return;

    try {
        await fetch('/events', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                module_id: MODULE_ID,
                event_type: type,
                event_value: value,
                position_seconds: position
            })
        });
        console.log(`[Telemetry] Sent ${type} at ${position}s`);
    } catch (e) {
        console.error("Telemetry failed", e);
    }
}

// Page Load Event
document.addEventListener('DOMContentLoaded', () => {
    if (typeof MODULE_ID !== 'undefined') {
        sendEvent('module_view');

        // Initialize Player Monitoring
        initPlayer();
    }
});

function initPlayer() {
    // Attempt to find Kaltura player or generic Video element
    // 1. Check for standard HTML5 video (fallback or if user uses generic embed)
    const videoEl = document.querySelector('video');
    if (videoEl) {
        attachStandardListeners(videoEl);
        playerInstance = videoEl;
        return;
    }

    // 2. Check for Kaltura kWidget
    // Kaltura often embeds via iframe or div with id 'kaltura_player_...'
    // If it's an iframe, we need postMessage. 
    // If it's kWidget global (if script loaded), we can use that.

    if (window.kWidget) {
        // Implementation for kWidget if available
        // kWidget.addReadyCallback(targetId => { ... })
        console.log("kWidget detected");
    }

    // 3. Fallback: Iframe PostMessage Listener for Kaltura
    // Kaltura player sends messages like 'playerPlayed', 'playerPaused'
    window.addEventListener('message', handleKalturaMessage);
}

function attachStandardListeners(video) {
    video.addEventListener('play', () => sendEvent('play', null, video.currentTime));
    video.addEventListener('pause', () => sendEvent('pause', null, video.currentTime));
    video.addEventListener('ended', () => sendEvent('ended', null, video.duration));
    video.addEventListener('seeked', () => {
        // Detect seek direction?
        sendEvent('seek', null, video.currentTime);
    });

    // Progress Checkpoint
    checkInterval = setInterval(() => {
        if (!video.paused) {
            sendEvent('progress', null, video.currentTime);
        }
    }, 10000); // 10s
}

function handleKalturaMessage(event) {
    // Kaltura messages often come as strings or JSON
    // We log everything to console first for debugging/demo

    // Filter out react-devtools or other noise if necessary, but for now log all
    console.log("[Debug] Incoming Message:", event.data, "Origin:", event.origin);

    // Try to parse if string
    let data = event.data;
    if (typeof data === 'string') {
        try {
            data = JSON.parse(data);
            console.log("[Debug] Parsed JSON:", data);
        } catch (e) {
            // Not JSON
        }
    }
}

// Chapter Seeking
window.seekTo = function (seconds, title) {
    // 1. Visual Feedback (Faking it / confirming action)
    const container = document.querySelector('.video-container');
    let overlay = container.querySelector('.seek-feedback');

    // Create overlay if missing
    if (!overlay) {
        overlay = document.createElement('div');
        overlay.className = 'seek-feedback';
        container.appendChild(overlay);
        // Ensure container is relative for absolute positioning
        if (getComputedStyle(container).position === 'static') {
            container.style.position = 'relative';
        }
    }

    // Show overlay
    overlay.textContent = `Seeking to ${title}...`;
    overlay.classList.add('active');
    setTimeout(() => {
        overlay.classList.remove('active');
    }, 1500);

    // 2. Log Telemetry
    sendEvent('chapter_click', title, seconds);

    // 3. Attempt Control
    const videoEl = document.querySelector('video');
    if (videoEl) {
        videoEl.currentTime = seconds;
        videoEl.play();
        console.log(`[Local] Seeked to ${seconds}s`);
    } else {
        // "Shotgun" approach: Try all known Kaltura control methods involved in V2 and V7

        let commandSent = false;

        // 1. kWidget (V2) Global API
        if (window.kWidget) {
            try {
                kWidget.sendNotification('doSeek', seconds);
                kWidget.sendNotification('doPlay');
                console.log(`[kWidget] Sent doSeek ${seconds}`);
                commandSent = true;
            } catch (e) { console.log("kWidget seek failed", e); }
        }

        // 2. Iframe postMessage (V7 / Universal)
        // Try to target ONLY kaltura iframes if possible, or all.
        const iframes = document.querySelectorAll('iframe');
        iframes.forEach(iframe => {
            try {
                const win = iframe.contentWindow;

                // standard
                win.postMessage(JSON.stringify({ method: 'currentTime', value: seconds }), '*');
                win.postMessage(JSON.stringify({ method: 'play' }), '*');

                // playkit action
                win.postMessage(JSON.stringify({ action: 'seek', value: seconds }), '*');
                win.postMessage(JSON.stringify({ action: 'play' }), '*');

                // playkit messageType
                win.postMessage(JSON.stringify({ messageType: 'seek', payload: { time: seconds } }), '*');
                win.postMessage(JSON.stringify({ messageType: 'play' }), '*');

                // legacy
                win.postMessage(JSON.stringify({ method: 'seek', value: seconds }), '*');

                console.log(`[postMessage] Sent seek commands to iframe at ${seconds}s`);
                commandSent = true;
            } catch (e) {
                console.error("Iframe postMessage failed", e);
            }
        });

        if (!commandSent) {
            console.warn("No controllable player found for seek.");
        }

        console.log(`Simulated seek to ${seconds}s`);
    }
};

// Start polling for fake progress if we can't find a video player (Mocking telemetry for the demo if embed is just an iframe)
// This is to "Prove automation" even if the embed is opaque.
setInterval(() => {
    if (!playerInstance && typeof MODULE_ID !== 'undefined') {
        const iframe = document.querySelector('iframe');
        if (iframe) {
            // We assume the user is "playing" it if they are on the page for a while (Weak heuristic, but ensures data flow)
            // sendEvent('progress_simulated', 'heartbeat', 0);
        }
    }
}, 30000);
