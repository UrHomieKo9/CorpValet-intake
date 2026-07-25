/**
 * validation.js
 * Client-side validation for the intake form. This is purely for
 * instant feedback — validators.py re-checks everything server-side
 * regardless of what happens here.
 */
(function () {
  const form = document.getElementById("intake-form");
  if (!form) return;

  const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  const fieldConfigs = [
    { name: "full_name", type: "text", message: "Full name is required." },
    { name: "email", type: "email", message: "Enter a valid email address." },
    { name: "business_name", type: "text", message: "Business name is required." },
    { name: "entity_type", type: "select", message: "Select LLC or Corporation." },
    { name: "state_of_formation", type: "text", message: "State of formation is required." },
    { name: "registered_agent_required", type: "radio", message: "Select Yes or No." },
  ];

  function getFieldWrapper(name) {
    const el = form.querySelector(`[name="${name}"]`);
    return el ? el.closest(".field") : null;
  }

  function setError(name, message) {
    const wrapper = getFieldWrapper(name);
    if (!wrapper) return;
    wrapper.classList.add("field--error");
    let errorEl = wrapper.querySelector(".field__error");
    if (!errorEl) {
      errorEl = document.createElement("p");
      errorEl.className = "field__error";
      wrapper.appendChild(errorEl);
    }
    errorEl.textContent = message;
  }

  function clearError(name) {
    const wrapper = getFieldWrapper(name);
    if (!wrapper) return;
    wrapper.classList.remove("field--error");
    const errorEl = wrapper.querySelector(".field__error");
    if (errorEl) errorEl.remove();
  }

  function validateField(config) {
    const { name, type, message } = config;

    if (type === "radio") {
      const checked = form.querySelector(`[name="${name}"]:checked`);
      if (!checked) {
        setError(name, message);
        return false;
      }
      clearError(name);
      return true;
    }

    const el = form.querySelector(`[name="${name}"]`);
    if (!el) return true;
    const value = el.value.trim();

    if (!value) {
      setError(name, message);
      return false;
    }

    if (type === "email" && !EMAIL_PATTERN.test(value)) {
      setError(name, message);
      return false;
    }

    clearError(name);
    return true;
  }

  // Validate on blur / change for instant feedback as the user moves on.
  fieldConfigs.forEach((config) => {
    const els = form.querySelectorAll(`[name="${config.name}"]`);
    els.forEach((el) => {
      const eventName = el.tagName === "SELECT" || el.type === "radio" ? "change" : "blur";
      el.addEventListener(eventName, () => validateField(config));
    });
  });

  form.addEventListener("submit", function (event) {
    let isValid = true;
    fieldConfigs.forEach((config) => {
      if (!validateField(config)) isValid = false;
    });

    if (!isValid) {
      event.preventDefault();
      const firstError = form.querySelector(".field--error");
      if (firstError) {
        firstError.scrollIntoView({ behavior: "smooth", block: "center" });
      }
      return;
    }

    const submitBtn = document.getElementById("submit-btn");
    if (submitBtn) {
      submitBtn.disabled = true;
      submitBtn.textContent = "Submitting…";
    }
  });
})();
