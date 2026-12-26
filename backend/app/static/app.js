async function submitStatusUpdate(event, issueId) {
  event.preventDefault();
  const form = event.target;
  const alertBox = document.getElementById("action-feedback");
  const statusVal = form.status.value;
  const noteVal = form.resolution_note.value.trim();

  const payload = { status: statusVal };
  if (noteVal) payload.resolution_note = noteVal;

  try {
    const res = await fetch(`/issues/${issueId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      alertBox.className = "alert alert-danger";
      alertBox.textContent = data.detail || `Request failed (${res.status})`;
      return;
    }
    alertBox.className = "alert alert-success";
    alertBox.textContent = `Status updated to "${data.status}". Reloading...`;
    setTimeout(() => window.location.reload(), 500);
  } catch (err) {
    alertBox.className = "alert alert-danger";
    alertBox.textContent = "Network error while updating status.";
  }
}
