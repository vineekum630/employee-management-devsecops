const form = document.querySelector("#employee-form");
const employeeIdInput = document.querySelector("#employee-id");
const employeeList = document.querySelector("#employee-list");
const formTitle = document.querySelector("#form-title");
const submitButton = document.querySelector("#submit-button");
const cancelEditButton = document.querySelector("#cancel-edit");
const formStatus = document.querySelector("#form-status");
const healthStatus = document.querySelector("#health-status");
const refreshButton = document.querySelector("#refresh-button");

let employees = [];

async function request(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: {
      Accept: "application/json",
      ...options.headers,
    },
  });

  if (response.status === 204) {
    return null;
  }

  const payload = await response.json();
  if (!response.ok) {
    const detail = Array.isArray(payload.detail)
      ? payload.detail.map((issue) => issue.msg).join("; ")
      : payload.detail;
    throw new Error(detail || `Request failed (${response.status}).`);
  }

  return payload;
}

function setFormMessage(message, isError = false) {
  formStatus.textContent = message;
  formStatus.classList.toggle("error", isError);
}

function createCell(value) {
  const cell = document.createElement("td");
  cell.textContent = value || "—";
  return cell;
}

function renderEmployees() {
  employeeList.replaceChildren();

  if (employees.length === 0) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = 5;
    cell.textContent = "No employees found.";
    row.append(cell);
    employeeList.append(row);
    return;
  }

  for (const employee of employees) {
    const row = document.createElement("tr");
    row.append(createCell(`${employee.first_name} ${employee.last_name}`));
    row.append(createCell(employee.email));
    row.append(createCell(employee.department));
    row.append(createCell(employee.job_title));

    const actions = document.createElement("td");
    const actionGroup = document.createElement("div");
    actionGroup.className = "row-actions";

    const editButton = document.createElement("button");
    editButton.type = "button";
    editButton.className = "secondary-button";
    editButton.textContent = "Edit";
    editButton.addEventListener("click", () => beginEdit(employee));

    const deleteButton = document.createElement("button");
    deleteButton.type = "button";
    deleteButton.textContent = "Delete";
    deleteButton.addEventListener("click", () => removeEmployee(employee));

    actionGroup.append(editButton, deleteButton);
    actions.append(actionGroup);
    row.append(actions);
    employeeList.append(row);
  }
}

async function loadEmployees() {
  employees = await request("/api/v1/employees");
  renderEmployees();
}

function resetForm() {
  form.reset();
  employeeIdInput.value = "";
  formTitle.textContent = "Add employee";
  submitButton.textContent = "Add employee";
  cancelEditButton.hidden = true;
  setFormMessage("");
}

function beginEdit(employee) {
  employeeIdInput.value = employee.id;
  form.elements.first_name.value = employee.first_name;
  form.elements.last_name.value = employee.last_name;
  form.elements.email.value = employee.email;
  form.elements.department.value = employee.department || "";
  form.elements.job_title.value = employee.job_title || "";
  formTitle.textContent = "Edit employee";
  submitButton.textContent = "Save changes";
  cancelEditButton.hidden = false;
  form.elements.first_name.focus();
}

async function removeEmployee(employee) {
  const confirmed = window.confirm(
    `Delete ${employee.first_name} ${employee.last_name}?`,
  );
  if (!confirmed) {
    return;
  }

  try {
    await request(`/api/v1/employees/${employee.id}`, { method: "DELETE" });
    await loadEmployees();
    setFormMessage("Employee deleted.");
  } catch (error) {
    setFormMessage(error.message, true);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const employeeId = employeeIdInput.value;
  const employeeData = Object.fromEntries(new FormData(form));
  delete employeeData.id;
  for (const field of ["department", "job_title"]) {
    if (employeeData[field] === "") {
      employeeData[field] = null;
    }
  }

  try {
    await request(
      employeeId
        ? `/api/v1/employees/${employeeId}`
        : "/api/v1/employees",
      {
        method: employeeId ? "PATCH" : "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(employeeData),
      },
    );
    await loadEmployees();
    resetForm();
    setFormMessage(employeeId ? "Employee updated." : "Employee added.");
  } catch (error) {
    setFormMessage(error.message, true);
  }
});

cancelEditButton.addEventListener("click", resetForm);
refreshButton.addEventListener("click", async () => {
  try {
    await loadEmployees();
    setFormMessage("Employee list refreshed.");
  } catch (error) {
    setFormMessage(error.message, true);
  }
});

async function checkHealth() {
  try {
    await request("/health");
    healthStatus.textContent = "API and database are ready";
    healthStatus.className = "health-status ok";
  } catch (error) {
    healthStatus.textContent = `API or database is unavailable: ${error.message}`;
    healthStatus.className = "health-status error";
  }
}

async function initialize() {
  await checkHealth();
  try {
    await loadEmployees();
  } catch (error) {
    employeeList.replaceChildren();
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = 5;
    cell.textContent = error.message;
    row.append(cell);
    employeeList.append(row);
  }
}

initialize();
