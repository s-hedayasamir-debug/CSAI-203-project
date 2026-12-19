document.addEventListener("DOMContentLoaded", () => {
    let draggedCard = null;

    document.querySelectorAll(".task-card").forEach((card) => {
        card.addEventListener("dragstart", () => {
            draggedCard = card;
        });
        card.addEventListener("dragend", () => {
            draggedCard = null;
        });
    });

    document.querySelectorAll(".column").forEach((column) => {
        column.addEventListener("dragover", (e) => {
            e.preventDefault();
        });

        column.addEventListener("drop", async (e) => {
            e.preventDefault();
            if (!draggedCard) return;

            const newStatus = column.dataset.status;
            const taskId = draggedCard.dataset.taskId;
            const list = column.querySelector(".task-list");

            const response = await fetch(`/api/tasks/${taskId}`, {
                method: "PATCH",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ status: newStatus }),
            });

            if (response.ok) {
                list.appendChild(draggedCard);
            }
        });
    });

    document.querySelectorAll(".btn-assign").forEach((btn) => {
        btn.addEventListener("click", async () => {
            const taskId = btn.dataset.taskId;
            const card = btn.closest(".task-card");
            const input = card.querySelector(".assign-input");
            const rawValue = input.value.trim();
            const assigneeId = rawValue === "" ? null : parseInt(rawValue, 10);

            const response = await fetch(`/api/tasks/${taskId}/assign`, {
                method: "PATCH",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ assignee_id: assigneeId }),
            });

            if (response.ok) {
                const updated = await response.json();
                const label = card.querySelector(".assignee-label");
                label.textContent = updated.assignee_id ? updated.assignee_id : "Unassigned";
            }
        });
    });

    document.querySelectorAll(".btn-delete").forEach((btn) => {
        btn.addEventListener("click", async () => {
            const taskId = btn.dataset.taskId;
            const card = btn.closest(".task-card");

            const response = await fetch(`/api/tasks/${taskId}`, {
                method: "DELETE",
            });

            if (response.ok) {
                card.remove();
            }
        });
    });
});
