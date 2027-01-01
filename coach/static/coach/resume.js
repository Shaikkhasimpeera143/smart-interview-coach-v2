"use strict";
(() => {
    const consent=document.getElementById("id_consent");
    const text=document.getElementById("id_resume");
    if (!consent || !text) return;
    const reset=()=>{consent.checked=false;};
    reset();
    text.addEventListener("input",reset);
    window.addEventListener("pageshow",reset);
    // Consent remains unchecked on initial review, edits, or browser navigation.
})();
