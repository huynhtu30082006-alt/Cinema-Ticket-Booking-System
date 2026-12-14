
document.addEventListener("DOMContentLoaded", () => {

    const eyeIcon = `
        <svg width="20" height="20" viewBox="0 0 24 24"
             fill="none" stroke="currentColor"
             stroke-width="1.8" stroke-linecap="round"
             stroke-linejoin="round" aria-hidden="true">
            <path d="M2 12s3.5-7 10-7 10 7 10 7
                     -3.5 7-10 7-10-7-10-7z"/>
            <circle cx="12" cy="12" r="3"/>
        </svg>
    `;

    const eyeOffIcon = `
        <svg width="20" height="20" viewBox="0 0 24 24"
             fill="none" stroke="currentColor"
             stroke-width="1.8" stroke-linecap="round"
             stroke-linejoin="round" aria-hidden="true">
            <path d="M3 3l18 18"/>
            <path d="M10.6 10.7a2 2 0 002.7 2.7"/>
            <path d="M9.9 5.2A10 10 0 0112 5
                     c6.5 0 10 7 10 7
                     a16 16 0 01-2 2.8"/>
            <path d="M6.6 6.6C3.6 8.5 2 12 2 12
                     s3.5 7 10 7a10 10 0 005.4-1.6"/>
        </svg>
    `;

    const passwordInputs = document.querySelectorAll(
        '.auth-form input[type="password"]'
    );

    passwordInputs.forEach(input => {

        const wrapper = document.createElement("div");
        wrapper.className = "password-wrapper";

        input.parentNode.insertBefore(wrapper, input);
        wrapper.appendChild(input);

        const button = document.createElement("button");

        button.type = "button";
        button.className = "password-toggle";
        button.innerHTML = eyeIcon;
        button.setAttribute("aria-label", "Show password");
        button.title = "Show password";

        wrapper.appendChild(button);

        button.addEventListener("click", () => {

            const isHidden = input.type === "password";

            input.type = isHidden ? "text" : "password";

            button.innerHTML = isHidden
                ? eyeOffIcon
                : eyeIcon;

            button.setAttribute(
                "aria-label",
                isHidden ? "Hide password" : "Show password"
            );

            button.title = isHidden
                ? "Hide password"
                : "Show password";

        });

    });

});
