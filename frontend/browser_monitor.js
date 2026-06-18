if (!window.proctoring_initialized) {
    window.proctoring_initialized = true;
    window.violations = [];

    // Initialize violations from localStorage if it already exists
    try {
        const stored = localStorage.getItem("violations");
        if (stored) {
            window.violations = JSON.parse(stored);
        }
    } catch (e) {
        console.error("Error loading stored violations:", e);
    }

    function logViolation(type) {
        const event = {
            type: type,
            timestamp: new Date().toLocaleTimeString()
        };

        window.violations.push(event);
        console.log(event);

        try {
            localStorage.setItem(
                "violations",
                JSON.stringify(window.violations)
            );
        } catch (e) {
            console.error("Error saving violation:", e);
        }
    }

    /* TAB SWITCH */
    document.addEventListener(
        "visibilitychange",
        () => {
            if (document.hidden) {
                logViolation("TAB_SWITCH");
            }
        }
    );

    /* WINDOW FOCUS */
    window.addEventListener(
        "blur",
        () => {
            logViolation("WINDOW_FOCUS_LOST");
        }
    );

    /* FULLSCREEN EXIT */
    document.addEventListener(
        "fullscreenchange",
        () => {
            if (!document.fullscreenElement) {
                logViolation("FULLSCREEN_EXIT");
            }
        }
    );

    /* COPY */
    document.addEventListener(
        "copy",
        () => {
            logViolation("COPY");
        }
    );

    /* PASTE */
    document.addEventListener(
        "paste",
        () => {
            logViolation("PASTE");
        }
    );

    /* RIGHT CLICK */
    document.addEventListener(
        "contextmenu",
        (e) => {
            e.preventDefault();
            logViolation("RIGHT_CLICK");
        }
    );

    /* REFRESH */
    window.addEventListener(
        "beforeunload",
        () => {
            logViolation("REFRESH");
        }
    );

    /* DEVTOOLS */
    setInterval(() => {
        if (
            window.outerWidth - window.innerWidth > 160 ||
            window.outerHeight - window.innerHeight > 160
        ) {
            logViolation("DEVTOOLS_OPEN");
        }
    }, 1000);
}