const root = document.querySelector(".app-shell");
const courseList = document.querySelector("#course-list");
const scheduleList = document.querySelector("#schedule-list");
const feedback = document.querySelector("#feedback");
const searchInput = document.querySelector("#course-search");

let student = null;
let courses = [];
let schedule = [];

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const payload = await response.json();
  if (!response.ok) {
    const error = new Error(payload.detail || "The request could not be completed.");
    error.payload = payload;
    throw error;
  }
  return payload;
}

function showFeedback(message, kind = "info") {
  feedback.textContent = message;
  feedback.className = `feedback ${kind}`;
  feedback.hidden = false;
}

function setText(selector, value) {
  document.querySelector(selector).textContent = value;
}

function createElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function renderSummary() {
  const eligible = courses.filter((course) => course.can_enroll).length;
  const credits = schedule.reduce((sum, course) => sum + course.credits, 0);
  setText("#available-count", String(eligible));
  setText("#schedule-count", String(schedule.length));
  setText("#credit-count", `${credits} cr`);
}

function renderSchedule() {
  scheduleList.replaceChildren();
  if (schedule.length === 0) {
    scheduleList.append(createElement("p", "empty-state", "No courses are on your schedule yet."));
    renderSummary();
    return;
  }

  for (const course of schedule) {
    const item = createElement("article", "schedule-item");
    item.append(
      createElement("strong", "", `${course.code} · Section ${course.section}`),
      createElement("span", "", course.title),
      createElement("small", "", `${course.credits} credits · Enrollment confirmed`),
    );
    scheduleList.append(item);
  }
  renderSummary();
}

function renderCourses() {
  const query = searchInput.value.trim().toLowerCase();
  const filtered = courses.filter((course) =>
    `${course.code} ${course.title} ${course.department} ${course.instructor}`
      .toLowerCase()
      .includes(query),
  );
  courseList.replaceChildren();

  if (filtered.length === 0) {
    courseList.append(createElement("p", "empty-state", "No courses match your search."));
    return;
  }

  for (const course of filtered) {
    const card = createElement("article", "course-card");
    const main = createElement("div", "course-main");
    const code = createElement("div", "course-code");
    code.append(
      createElement("strong", "", `${course.code}-${course.section}`),
      createElement("span", "", `${course.credits} credits`),
    );
    const title = createElement("h3", "course-title", course.title);
    const meta = createElement("div", "course-meta");
    meta.append(
      createElement("span", "", course.department),
      createElement("span", "", course.instructor),
    );
    const seatText = course.seats_remaining === 0
      ? "No seats remaining"
      : `${course.seats_remaining} of ${course.seat_capacity} seats remaining`;
    const seats = createElement(
      "div",
      `seat-indicator${course.seats_remaining > 0 && course.seats_remaining <= 3 ? " low" : ""}`,
      seatText,
    );
    main.append(code, title, meta, seats);

    const action = createElement("div", "course-action");
    const eligibility = createElement(
      "span",
      `eligibility ${course.can_enroll ? "success" : course.is_enrolled ? "" : "error"}`,
      course.status_message,
    );
    const button = createElement(
      "button",
      "enroll-button",
      course.is_enrolled ? "On schedule" : course.can_enroll ? "Enroll" : "Unavailable",
    );
    button.type = "button";
    button.disabled = !course.can_enroll;
    button.setAttribute("aria-label", `${button.textContent}: ${course.code} ${course.title}`);
    if (course.can_enroll) {
      button.addEventListener("click", () => submitEnrollment(course, button));
    }
    action.append(eligibility, button);
    card.append(main, action);
    courseList.append(card);
  }
}

async function loadData() {
  try {
    student = await api("/api/demo-student/");
    setText("#student-name", student.display_name);
    setText("#student-number", student.student_number);
    await refreshData();
  } catch (error) {
    showFeedback(error.message, "error");
    courseList.replaceChildren(
      createElement("p", "empty-state", "The demo data is not ready. Run the seed_demo command and reload."),
    );
    scheduleList.replaceChildren();
  }
}

async function refreshData() {
  const studentParam = encodeURIComponent(student.id);
  const [courseData, scheduleData] = await Promise.all([
    api(`/api/courses/?student_id=${studentParam}`),
    api(`/api/schedule/?student_id=${studentParam}`),
  ]);
  courses = courseData.courses;
  schedule = scheduleData.courses;
  renderCourses();
  renderSchedule();
}

async function submitEnrollment(course, button) {
  button.disabled = true;
  button.textContent = "Enrolling…";
  try {
    const result = await api("/api/enrollments/", {
      method: "POST",
      body: JSON.stringify({ student_id: student.id, course_id: course.id }),
    });
    showFeedback(`${result.course_code} enrollment confirmed. Your schedule is updated.`, "success");
    await refreshData();
  } catch (error) {
    const missing = error.payload?.missing_prerequisites;
    const message = missing?.length
      ? `Prerequisites not met: ${missing.join(", ")}.`
      : error.message;
    showFeedback(message, "error");
    await refreshData();
  } finally {
    button.textContent = "Enroll";
    button.disabled = false;
  }
}

searchInput.addEventListener("input", renderCourses);
loadData();
