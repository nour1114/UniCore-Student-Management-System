const root = document.querySelector(".app-shell");
const courseList = document.querySelector("#course-list");
const scheduleList = document.querySelector("#schedule-list");
const feedback = document.querySelector("#feedback");
const searchInput = document.querySelector("#course-search");
const authScreen = document.querySelector("#auth-screen");
const signInForm = document.querySelector("#sign-in-form");
const authFeedback = document.querySelector("#auth-feedback");
const signInButton = document.querySelector("#sign-in-button");
const demoSignInButton = document.querySelector("#demo-sign-in-button");
const appShell = document.querySelector(".app-shell");

const SIGNED_OUT_KEY = "unicore_signed_out";
let student = null;
let courses = [];
let schedule = [];
let csrfToken = "";
let demoMode = false;

async function api(path, options = {}) {
  const method = (options.method || "GET").toUpperCase();
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (!["GET", "HEAD", "OPTIONS", "TRACE"].includes(method) && csrfToken) {
    headers["X-CSRFToken"] = csrfToken;
  }
  const response = await fetch(path, {
    credentials: "same-origin",
    ...options,
    headers,
  });
  const contentType = response.headers.get("content-type") || "";
  let payload = null;
  if (contentType.includes("application/json")) {
    payload = await response.json();
  }
  if (!response.ok) {
    const detail =
      payload?.detail ||
      (response.status === 403
        ? "Request was blocked by security checks. Refresh the page and try again."
        : `The request could not be completed (${response.status}).`);
    const error = new Error(detail);
    error.payload = payload;
    throw error;
  }
  if (payload === null) {
    throw new Error("The server returned an unexpected response.");
  }
  return payload;
}

async function updateCsrfToken() {
  const result = await api("/api/auth/csrf/");
  csrfToken = result.csrfToken;
}

function showFeedback(message, kind = "info") {
  feedback.textContent = message;
  feedback.className = `feedback ${kind}`;
  feedback.hidden = false;
}

function setText(selector, value) {
  document.querySelector(selector).textContent = value;
}

function showSignIn(message = "") {
  appShell.hidden = true;
  authScreen.hidden = false;
  demoSignInButton.hidden = !demoMode;
  authFeedback.textContent = message;
  authFeedback.hidden = !message;
}

function showPortal(profile) {
  student = profile;
  setText("#student-name", profile.display_name);
  setText("#student-number", profile.student_number);
  authScreen.hidden = true;
  appShell.hidden = false;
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

async function startDemoSession() {
  await updateCsrfToken();
  const session = await api("/api/auth/demo-login/", {
    method: "POST",
    body: "{}",
  });
  await updateCsrfToken();
  sessionStorage.removeItem(SIGNED_OUT_KEY);
  showPortal(session.student);
  await refreshData();
}

async function loadData() {
  try {
    await updateCsrfToken();
    const session = await api("/api/auth/session/");
    demoMode = Boolean(session.demo_mode);
    if (!session.authenticated) {
      if (demoMode && !sessionStorage.getItem(SIGNED_OUT_KEY)) {
        await startDemoSession();
        return;
      }
      showSignIn();
      return;
    }
    showPortal(session.student);
    await refreshData();
  } catch (error) {
    showSignIn(error.message);
  }
}

async function refreshData() {
  const [courseData, scheduleData] = await Promise.all([
    api("/api/courses/"),
    api("/api/schedule/"),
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
      body: JSON.stringify({ course_id: course.id }),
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
signInForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  signInButton.disabled = true;
  authFeedback.hidden = true;
  try {
    await updateCsrfToken();
    const form = new FormData(signInForm);
    const session = await api("/api/auth/login/", {
      method: "POST",
      body: JSON.stringify({
        username: form.get("username"),
        password: form.get("password"),
      }),
    });
    await updateCsrfToken();
    sessionStorage.removeItem(SIGNED_OUT_KEY);
    signInForm.reset();
    showPortal(session.student);
    await refreshData();
  } catch (error) {
    authFeedback.textContent = error.message;
    authFeedback.hidden = false;
  } finally {
    signInButton.disabled = false;
  }
});
demoSignInButton.addEventListener("click", async () => {
  demoSignInButton.disabled = true;
  authFeedback.hidden = true;
  try {
    await startDemoSession();
  } catch (error) {
    authFeedback.textContent = error.message;
    authFeedback.hidden = false;
  } finally {
    demoSignInButton.disabled = false;
  }
});
document.querySelector("#sign-out-button").addEventListener("click", async () => {
  try {
    await api("/api/auth/logout/", { method: "POST", body: "{}" });
    sessionStorage.setItem(SIGNED_OUT_KEY, "1");
    student = null;
    courses = [];
    schedule = [];
    showSignIn();
  } catch (error) {
    showFeedback(error.message, "error");
  }
});
loadData();
