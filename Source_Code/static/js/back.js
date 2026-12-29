(() => {
    const isHome = location.pathname === "/";
    document.addEventListener("click", e => {
        const link = e.target.closest("a[href]");
        if (!link || link.origin !== location.origin) return;
        e.preventDefault();
        if (link.pathname === "/") {
            if (!isHome && sessionStorage.getItem("fromHome")) history.back();
            else location.replace("/");
        } else if (isHome) {
            sessionStorage.setItem("fromHome", "1");
            location.assign(link.href);
        } else {
            location.replace(link.href);
        }
    });
    // Login page should not stay in Back history
    if (location.pathname === "/login") {
        document.addEventListener("submit", async e => {
            e.preventDefault();
            const response = await fetch(e.target.action, {
                method: "POST", body: new FormData(e.target)
            });
            if (response.redirected) {
                location.replace(response.url);
            } else {
                const html = await response.text();
                document.open();
                document.write(html);
                document.close();
            }
        });
    }
    // Show fresh page after Back
    window.addEventListener("pageshow", e => {
        if (e.persisted) location.reload();
    });
})();