from streamlit_javascript import st_javascript


def get_browser_data():

    data = st_javascript(
        """
        async function collectData() {

            return {
                width: window.innerWidth,
                height: window.innerHeight,
                screenWidth: screen.width,
                screenHeight: screen.height,
                userAgent: navigator.userAgent,
                language: navigator.language,
                platform: navigator.platform,
                clipboardSupported:
                    !!navigator.clipboard,
                hardwareConcurrency:
                    navigator.hardwareConcurrency,
                deviceMemory:
                    navigator.deviceMemory || "unknown"
            };
        }

        collectData();
        """
    )

    return data


def get_window_size():

    return st_javascript(
        """
        ({
            width: window.innerWidth,
            height: window.innerHeight
        })
        """
    )


def read_clipboard():

    return st_javascript(
        """
        async function getClipboard() {

            try {
                return await navigator.clipboard.readText();
            }

            catch(error) {

                return "ACCESS_DENIED";
            }
        }

        getClipboard();
        """
    )


def detect_dual_monitor():

    return st_javascript(
        """
        ({
            screenWidth: screen.width,
            screenHeight: screen.height,
            availWidth: screen.availWidth,
            availHeight: screen.availHeight
        })
        """
    )


def detect_virtual_machine():

    return st_javascript(
        """
        ({
            userAgent: navigator.userAgent,
            platform: navigator.platform,
            hardwareConcurrency:
                navigator.hardwareConcurrency
        })
        """
    )


def detect_remote_desktop():

    return st_javascript(
        """
        ({
            width: screen.width,
            height: screen.height,
            pixelRatio:
                window.devicePixelRatio
        })
        """
    )