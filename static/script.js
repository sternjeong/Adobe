const fileInput = document.getElementById("fileInput");
const caseSelect = document.getElementById("caseSelect");
const applyButton = document.getElementById("applyButton");
const statusMessage = document.getElementById("statusMessage");
const originalPreview = document.getElementById("originalPreview");
const resultPreview = document.getElementById("resultPreview");
const downloadLink = document.getElementById("downloadLink");

let selectedFile = null;

async function loadCases() {
  const res = await fetch("/api/cases");
  const cases = await res.json();
  caseSelect.innerHTML = "";
  for (const c of cases) {
    const option = document.createElement("option");
    option.value = c.id;
    option.textContent = c.name;
    caseSelect.appendChild(option);
  }
}

fileInput.addEventListener("change", () => {
  selectedFile = fileInput.files[0] || null;
  statusMessage.textContent = "";
  applyButton.disabled = !selectedFile;

  if (selectedFile) {
    originalPreview.src = URL.createObjectURL(selectedFile);
  } else {
    originalPreview.src = "";
  }
  resultPreview.src = "";
  downloadLink.style.display = "none";
});

applyButton.addEventListener("click", async () => {
  if (!selectedFile) return;

  statusMessage.style.color = "#333";
  statusMessage.textContent = "처리 중...";
  applyButton.disabled = true;

  const formData = new FormData();
  formData.append("file", selectedFile);
  formData.append("case_id", caseSelect.value);

  try {
    const res = await fetch("/api/apply", { method: "POST", body: formData });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "처리 중 오류가 발생했습니다.");
    }
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    resultPreview.src = url;
    downloadLink.href = url;
    downloadLink.style.display = "inline-block";
    statusMessage.textContent = "완료";
  } catch (e) {
    statusMessage.style.color = "#b00020";
    statusMessage.textContent = e.message;
  } finally {
    applyButton.disabled = false;
  }
});

loadCases();
