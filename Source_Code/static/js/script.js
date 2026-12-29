// ---------- Signup page: country and state ----------
const countrySelect = document.getElementById("country");
const indiaState = document.getElementById("indiaState");
if (countrySelect && indiaState) {
    const indiaGroup = document.getElementById("indiaStateGroup");
    const otherGroup = document.getElementById("otherStateGroup");
    const otherState = document.getElementById("otherState");
    const states = [
        "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar",
        "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh",
        "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh",
        "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland",
        "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
        "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand",
        "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
        "Dadra and Nagar Haveli and Daman and Diu", "Delhi",
        "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry"];
    states.forEach(state => indiaState.add(new Option(state, state)));
    countrySelect.addEventListener("change", function () {
        const isIndia = this.value === "India";
        const isOther = this.value !== "" && !isIndia;
        indiaGroup.style.display = isIndia ? "flex" : "none";
        otherGroup.style.display = isOther ? "flex" : "none";
        indiaState.required = isIndia;
        otherState.required = isOther;
        if (!isIndia) indiaState.value = "";
        if (!isOther) otherState.value = "";
    });
}
// ---------- AI assistant ----------
const chatHistory = [];
const aiInput = document.getElementById("aiQuestion");
if (aiInput) {
    aiInput.addEventListener("input", function () {
        this.style.height = "auto";
        this.style.height = Math.min(this.scrollHeight, 120) + "px";
        this.style.overflowY = this.scrollHeight > 120 ? "auto" : "hidden";
    });
}
function formatAIResponse(text) {
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/^\[MED\]\s*(.*)(\r?\n)*/m,
            '<div class="chat-med-title"><strong>$1</strong>' +
            '<img src="/static/uploads/Medicine_image.png" alt=""></div>')
        .replace(/^#{1,6}\s*(.*)$/gm, "<strong>$1</strong>")
        .replace(/^\s*[*-]\s+/gm, "• ")
        .replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>")
        .replace(/\*(.*?)\*/g, "<em>$1</em>")
        .replace(/\r?\n/g, "<br>");
}
function addMessage(className, text) {
    const chat = document.getElementById("chatMessages");
    const box = document.createElement("div");
    box.className = className;
    box.textContent = text;
    chat.appendChild(box);
    chat.scrollTop = chat.scrollHeight;
    return box;
}
let aiBusy = false;
async function sendMessage(message = null) {
    const question = message || aiInput.value.trim();
    if (!question || aiBusy) return;
    aiBusy = true;
    const sendButton = document.querySelector(".chat-input button");
    sendButton.disabled = true;
    addMessage("user-message", question);
    aiInput.value = "";
    aiInput.style.height = "55px";
    const reply = addMessage("bot-message", "Thinking...");
    const heading = document.querySelector(".medicine-heading h3");
    const context = [
        heading ? "Medicine on screen: " + heading.textContent : "",
        chatHistory.length ? "Earlier chat:\n" + chatHistory.join("\n") : "",
        "Current question: " + question
    ].filter(Boolean).join("\n\n");
    try {
        const response = await fetch("/ask-ai", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question: context })
        });
        if (!response.ok) throw new Error("Request failed");
        const data = await response.json();
        reply.innerHTML = formatAIResponse(data.answer || "No response received.");
        if (data.success) {
            chatHistory.push("User: " + question, "Assistant: " + data.answer);
            chatHistory.splice(0, chatHistory.length - 6);
        }
    } catch (error) {
        reply.textContent = "Something went wrong. Please try again.";
    }
    aiBusy = false;
    sendButton.disabled = false;
    const chat = document.getElementById("chatMessages");
    const asked = reply.previousElementSibling;
    chat.scrollTop += asked.getBoundingClientRect().top - chat.getBoundingClientRect().top;
}
function sendSuggestion(question) {
    sendMessage(question);
}
// ---------- Medicine suggestions ----------
const searchInput = document.getElementById("medicineSearch");
let suggestTimer;
if (searchInput) {
    searchInput.addEventListener("input", function () {
        clearTimeout(suggestTimer);
        suggestTimer = setTimeout(async () => {
            const response = await fetch("/suggest?q=" + encodeURIComponent(searchInput.value));
            const data = await response.json();
            document.getElementById("medicineList")
                .replaceChildren(...data.names.map(name => new Option(name)));
        }, 300);
    });
}
// ---------- Medicine details translation ----------
function setupTranslation() {
const info = document.querySelector(".medicine-info");
if (info) {
    const parts = [...info.querySelectorAll(
        ".detail-section h4, .detail-section p, .detail-section li, small, .medical-disclaimer"
    )].filter(el => !(el.tagName === "P" &&
/Active Ingredients|Price/.test(el.previousElementSibling?.textContent || "")));
    const english = parts.map(el => el.textContent.trim());
    const menu = document.createElement("div");
    menu.style.cssText = "display:flex;justify-content:flex-end;align-items:center;gap:8px;";
    menu.innerHTML = `
        <span></span>
        <select hidden style="padding:6px;border-radius:8px;">
            <option>English</option>
            <option value="Hindi">हिन्दी</option>
            <option value="Marathi">मराठी</option>
        </select>
        <button type="button" title="Language"
            style="font-size:24px;border:none;background:none;cursor:pointer;">⋮</button>`;
        const title = info.closest(".medicine-card").querySelector("h2");
    title.style.display = "flex";
    title.style.alignItems = "center";
    menu.style.marginLeft = "auto";
    menu.style.fontSize = "14px";
    title.appendChild(menu);
    const status = menu.querySelector("span");
    const select = menu.querySelector("select");
    menu.querySelector("button").onclick = () => select.hidden = !select.hidden;
    select.onchange = async () => {
        const language = select.value;
        let texts = english;
        if (language !== "English") {
            status.textContent = "Translating...";
            select.disabled = true;
            try {
                const response = await fetch("/translate", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ texts: english, language })
                });
                const data = await response.json();
                if (!data.success) throw new Error("Translation failed");
                texts = data.texts;
            } catch (error) {
                status.textContent = "Translation failed. Try again.";
                select.disabled = false;
                return;
            }
        }
        parts.forEach((el, i) => el.textContent = texts[i]);
        status.textContent = "";
        select.disabled = false;
    };
}
}
setupTranslation();
// ---------- Upload box ----------
const uploadBox = document.getElementById("uploadBox");
if (uploadBox) {
    const fileInput = document.getElementById("medicineImage");
    const fileText = document.getElementById("fileText");
    const showName = () => fileText.textContent =
        fileInput.files[0]?.name || "Drag & drop an image or click to upload";
    fileInput.addEventListener("change", showName);
    uploadBox.addEventListener("dragover", e => e.preventDefault());
    uploadBox.addEventListener("drop", e => {
        e.preventDefault();
        fileInput.files = e.dataTransfer.files;
        showName();
    });
    uploadBox.closest("form").addEventListener("submit", e => {
        if (!fileInput.files.length) {
            e.preventDefault();
            fileText.textContent = "Please select an image first.";
        }
    });
}
// ---------- Search without page reload ----------
document.addEventListener("submit", async e => {
    const card = document.querySelector(".medicine-card");
    if (e.defaultPrevented || !card) return;
    e.preventDefault();
    const form = e.target;
    const body = new FormData(form);
        const button = e.submitter;
    const label = button?.textContent;
    if (button) {
        button.disabled = true;
        if (form.querySelector("#medicineImage")) button.textContent = "Reading photo...";
    }
    card.style.opacity = "0.4";
    card.scrollIntoView({ behavior: "smooth" });
    try {
        const response = await fetch(form.action, { method: "POST", body });
        if (!response.ok) throw new Error(response.status);
        const page = new DOMParser().parseFromString(await response.text(), "text/html");
        card.innerHTML = page.querySelector(".medicine-card").innerHTML;
        setupTranslation();
        document.querySelector(".search-card .error-message")?.remove();
        const error = page.querySelector(".error-message");
        if (error) document.querySelector(".search-card").appendChild(error);
        (error || card).scrollIntoView({ behavior: "smooth" });
    } catch (err) {
        alert("Something went wrong. Please try again.");
    }
    card.style.opacity = "1";
        if (button) {
        button.disabled = false;
        button.textContent = label;
    }
});
// ---------- Take Photo: phone camera or laptop webcam ----------
async function takePhoto() {
    const input = document.getElementById("medicineImage");
    if (/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent) || !navigator.mediaDevices) {
        input.setAttribute("capture", "environment");
        input.click();
        input.removeAttribute("capture");
        return;
    }
    let stream;
    try {
        stream = await navigator.mediaDevices.getUserMedia({ video: true });
    } catch (error) {
        alert("Camera not available. Please allow camera permission.");
        return;
    }
    const box = document.createElement("div");
    box.className = "camera-box";
    box.innerHTML = `<video autoplay playsinline muted></video>
        <div><button type="button">Capture</button>
        <button type="button">Cancel</button></div>`;
    document.body.appendChild(box);
    const video = box.querySelector("video");
    video.srcObject = stream;
    const [capture, cancel] = box.querySelectorAll("button");
    const close = () => {
        stream.getTracks().forEach(track => track.stop());
        box.remove();
    };
    cancel.onclick = close;
    capture.onclick = () => {
        if (!video.videoWidth) return;
        const canvas = document.createElement("canvas");
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        canvas.getContext("2d").drawImage(video, 0, 0);
        canvas.toBlob(blob => {
            const data = new DataTransfer();
            data.items.add(new File([blob], "camera.jpg", { type: "image/jpeg" }));
            input.files = data.files;
            input.dispatchEvent(new Event("change"));
            close();
        }, "image/jpeg", 0.92);
    };
}
// ---------- Photo preview ----------
document.getElementById("medicineImage")?.addEventListener("change", e => {
    document.getElementById("photoPreview")?.remove();
    const file = e.target.files[0];
    if (!file) return;
    const img = document.createElement("img");
    img.id = "photoPreview";
    img.src = URL.createObjectURL(file);
    img.style.cssText = "display:block;margin:8px auto;max-height:120px;border-radius:10px;";
    document.getElementById("fileText").after(img);
});