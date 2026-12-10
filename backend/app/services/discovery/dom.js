(limits) => {
    const clean = (value, max = limits.max_attribute_length) => {
        if (value === null || value === undefined) {
            return null;
        }

        return String(value)
            .replace(/\s+/g, " ")
            .trim()
            .slice(0, max) || null;
    };

    const visible = (element) => {
        if (!element || !element.isConnected) {
            return false;
        }

        if (element.closest(
            '[hidden], [aria-hidden="true"], [inert]'
        )) {
            return false;
        }

        const style = window.getComputedStyle(element);

        if (
            style.visibility === "hidden" ||
            style.visibility === "collapse" ||
            style.display === "none"
        ) {
            return false;
        }

        const rect = element.getBoundingClientRect();

        return rect.width > 0 && rect.height > 0;
    };

    const disabled = (element) => (
        element.matches(":disabled") ||
        element.closest('[aria-disabled="true"]') !== null
    );

    const textOf = (element) => {
        if (!element) {
            return null;
        }

        return clean(
            element.innerText || "",
            limits.max_element_text
        );
    };

    const attr = (element, name) => (
        clean(element.getAttribute(name))
    );

    const labelOf = (element) => {
        const labelledBy = element.getAttribute(
            "aria-labelledby"
        );

        if (labelledBy) {
            const label = labelledBy
                .split(/\s+/)
                .map(id => document.getElementById(id))
                .filter(Boolean)
                .map(node => textOf(node) || "")
                .join(" ");

            if (label.trim()) {
                return clean(label);
            }
        }

        const ariaLabel = attr(element, "aria-label");

        if (ariaLabel) {
            return ariaLabel;
        }

        if (element.labels && element.labels.length) {
            const label = Array.from(element.labels)
                .map(node => textOf(node) || "")
                .join(" ");

            if (label.trim()) {
                return clean(label);
            }
        }

        return textOf(element) ||
            attr(element, "title") ||
            null;
    };

    const roleOf = (element) => {
        const explicit = attr(element, "role");

        if (explicit) {
            return explicit.split(" ")[0];
        }

        const tag = element.tagName.toLowerCase();

        if (tag === "button") return "button";
        if (tag === "a" && element.hasAttribute("href")) {
            return "link";
        }
        if (tag === "textarea") return "textbox";

        if (tag === "select") {
            return element.multiple || element.size > 1
                ? "listbox"
                : "combobox";
        }

        if (tag === "input") {
            switch (element.type) {
                case "button":
                case "submit":
                case "reset":
                case "image":
                    return "button";
                case "checkbox":
                    return "checkbox";
                case "radio":
                    return "radio";
                case "range":
                    return "slider";
                case "number":
                    return "spinbutton";
                case "search":
                    return "searchbox";
                case "password":
                    return null;
                case "text":
                case "email":
                case "tel":
                case "url":
                    return "textbox";
                default:
                    return null;
            }
        }

        return null;
    };

    const typeOf = (element) => {
        const tag = element.tagName.toLowerCase();
        const role = roleOf(element);

        if (tag === "input") return "input";
        if (tag === "textarea") return "textarea";
        if (tag === "select") return "select";
        if (tag === "button" || role === "button") {
            return "button";
        }
        if (tag === "a" || role === "link") {
            return "link";
        }

        return "other";
    };

    const safeUrl = (value) => {
        if (!value) {
            return null;
        }

        try {
            const url = new URL(value, document.baseURI);

            if (!["http:", "https:"].includes(url.protocol)) {
                return null;
            }

            if (url.origin !== location.origin) {
                return null;
            }

            return clean(
                url.origin + url.pathname,
                limits.max_attribute_length
            );
        } catch {
            return null;
        }
    };

    const interactiveQuery = [
        "button",
        'input:not([type="hidden"])',
        "textarea",
        "select",
        "a[href]",
        '[role="button"]',
        '[role="link"]',
        '[role="checkbox"]',
        '[role="radio"]',
        '[role="switch"]',
        '[role="combobox"]',
        '[role="textbox"]',
        '[role="tab"]',
        '[contenteditable="true"]'
    ].join(",");

    let truncated = false;

    const bounded = (items, maximum) => {
        if (items.length > maximum) {
            truncated = true;
        }

        return items.slice(0, maximum);
    };

    const allForms = Array.from(
        document.querySelectorAll("form")
    ).filter(visible);

    const formNodes = bounded(
        allForms,
        limits.max_forms
    );

    const formIds = new Map(
        formNodes.map((node, index) => [
            node,
            `form-${index + 1}`
        ])
    );

    const allInteractive = Array.from(
        document.querySelectorAll(interactiveQuery)
    ).filter(visible);

    const interactiveNodes = bounded(
        allInteractive,
        limits.max_elements
    );

    const elements = interactiveNodes.map(
        (element, index) => {
            const parent = element.parentElement?.closest(
                "[data-testid]"
            );

            const form = element.form ||
                element.closest("form");

            return {
                element_id: `element-${index + 1}`,
                element_type: typeOf(element),
                tag: element.tagName.toLowerCase(),
                text: element.matches(
                    "input, textarea, [contenteditable]"
                ) ? null : textOf(element),
                accessible_label: labelOf(element),
                id: attr(element, "id"),
                name: attr(element, "name"),
                placeholder: attr(element, "placeholder"),
                input_type: element.tagName === "INPUT"
                    ? element.type
                    : null,
                test_id: attr(element, "data-testid"),
                role: roleOf(element),
                aria_label: attr(element, "aria-label"),
                aria_labelledby: attr(
                    element, "aria-labelledby"
                ),
                aria_describedby: attr(
                    element, "aria-describedby"
                ),
                aria_expanded: attr(
                    element, "aria-expanded"
                ),
                aria_checked: attr(
                    element, "aria-checked"
                ),
                required: Boolean(
                    element.required ||
                    element.getAttribute(
                        "aria-required"
                    ) === "true"
                ),
                disabled: disabled(element),
                visible: true,
                form_id: formIds.get(form) || null,
                parent_test_id: parent
                    ? attr(parent, "data-testid")
                    : null,
                parent_text: parent
                    ? textOf(parent)
                    : null,
                selector: null
            };
        }
    );

    const headings = bounded(
        Array.from(
            document.querySelectorAll(
                "h1,h2,h3,h4,h5,h6"
            )
        ).filter(visible),
        limits.max_headings
    ).map(element => ({
        level: Number(element.tagName.slice(1)),
        text: textOf(element) || ""
    }));

    const elementIds = new Map(
        interactiveNodes.map((node, index) => [
            node,
            elements[index].element_id
        ])
    );

    const links = bounded(
        Array.from(
            document.querySelectorAll("a[href]")
        ).filter(visible),
        limits.max_links
    ).map(element => ({
        text: textOf(element),
        href: safeUrl(element.getAttribute("href")),
        accessible_label: labelOf(element),
        test_id: attr(element, "data-testid"),
        visible: true,
        element_id: elementIds.get(element) || null
    }));

    const images = bounded(
        Array.from(
            document.querySelectorAll("img")
        ).filter(visible),
        limits.max_images
    ).map(element => ({
        src: safeUrl(
            element.currentSrc ||
            element.getAttribute("src")
        ),
        alt: attr(element, "alt"),
        visible: true,
        loading_status: !element.complete
            ? "pending"
            : element.naturalWidth > 0
                ? "loaded"
                : "failed",
        natural_width: element.naturalWidth || 0,
        natural_height: element.naturalHeight || 0
    }));

    const forms = formNodes.map(form => ({
        form_id: formIds.get(form),
        id: attr(form, "id"),
        name: attr(form, "name"),
        test_id: attr(form, "data-testid"),
        accessible_label: attr(form, "aria-label"),
        method: form.method.toUpperCase(),
        action: safeUrl(form.getAttribute("action")),
        field_element_ids: elements
            .filter(item => (
                item.form_id === formIds.get(form)
            ))
            .map(item => item.element_id)
    }));

    const selects = interactiveNodes
        .filter(node => node.tagName === "SELECT")
        .map(node => ({
            element_id: elementIds.get(node),
            multiple: node.multiple,
            options: bounded(
                Array.from(node.options),
                limits.max_select_options
            ).map(option => ({
                label: clean(
                    option.label,
                    limits.max_element_text
                ) || "",
                disabled: option.disabled ||
                    Boolean(
                        option.closest("optgroup:disabled")
                    )
            }))
        }));

    const textParts = [];
    let textLength = 0;

    const walker = document.createTreeWalker(
        document.body,
        NodeFilter.SHOW_TEXT
    );

    while (walker.nextNode()) {
        const node = walker.currentNode;
        const parent = node.parentElement;

        if (!parent || !visible(parent)) {
            continue;
        }

        if (parent.closest(
            "script, style, noscript, template, " +
            "input, textarea, select, option, " +
            "[contenteditable]"
        )) {
            continue;
        }

        const text = clean(
            node.nodeValue,
            limits.max_visible_text
        );

        if (!text) {
            continue;
        }

        const remaining = limits.max_visible_text -
            textLength;

        if (remaining <= 0) {
            truncated = true;
            break;
        }

        if (text.length > remaining) {
            truncated = true;
        }

        textParts.push(text.slice(0, remaining));
        textLength += text.length + 1;
    }

    return {
        headings,
        elements,
        links,
        images,
        forms,
        selects,
        visible_text: textParts.join(" ").slice(
            0,
            limits.max_visible_text
        ),
        truncated
    };
}
