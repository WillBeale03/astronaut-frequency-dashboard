(function () {
    const itemSelector = ".country-list-item";

    function setHighlightedCountry(item) {
        const graph = document.querySelector("#international-bubble-chart .js-plotly-plot");
        if (!graph || !window.Plotly || !graph._fullLayout) return;

        const images = graph._fullLayout.images || [];
        const selectedIndex = item ? Number(item.dataset.countryIndex) : -1;
        const updates = {};

        images.forEach((_, index) => {
            updates[`images[${index}].opacity`] =
                selectedIndex < 0 || index === selectedIndex ? 1 : 0;
        });

        window.Plotly.relayout(graph, updates);
        document.querySelectorAll(itemSelector).forEach((countryItem) => {
            const active = countryItem === item;
            countryItem.classList.toggle("is-highlighted", active);
            countryItem.setAttribute("aria-pressed", String(active));
        });
    }

    document.addEventListener("pointerover", (event) => {
        const item = event.target.closest(itemSelector);
        if (item) setHighlightedCountry(item);
    });

    document.addEventListener("pointerout", (event) => {
        const item = event.target.closest(itemSelector);
        if (item && !event.relatedTarget?.closest(itemSelector)) {
            setHighlightedCountry(null);
        }
    });

    document.addEventListener("focusin", (event) => {
        const item = event.target.closest(itemSelector);
        if (item) setHighlightedCountry(item);
    });

    document.addEventListener("focusout", (event) => {
        const item = event.target.closest(itemSelector);
        if (item && !event.relatedTarget?.closest(itemSelector)) {
            setHighlightedCountry(null);
        }
    });
})();
