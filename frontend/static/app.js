const authScreen = document.querySelector("#auth-screen");
const signInForm = document.querySelector("#sign-in-form");
const authFeedback = document.querySelector("#auth-feedback");
const signInButton = document.querySelector("#sign-in-button");
const demoQuickBox = document.querySelector("#demo-quick-login");
const appShell = document.querySelector(".app-shell");
const feedback = document.querySelector("#feedback");
const demoRoleSwitcher = document.querySelector("#demo-role-switcher");

const courseList = document.querySelector("#course-list");
const scheduleList = document.querySelector("#schedule-list");
const searchInput = document.querySelector("#course-search");
const openSeatsToggle = document.querySelector("#open-seats-only");

const SIGNED_OUT_KEY = "unicore_signed_out";
const PAGE_META = {
  "student-dashboard": { eyebrow: "STUDENT SERVICES / OVERVIEW", title: "Student Dashboard", role: "student" },
  "course-registration": { eyebrow: "STUDENT SERVICES / REGISTRATION", title: "Course Registration", role: "student" },
  "tuition-and-fees": { eyebrow: "STUDENT SERVICES / BILLING", title: "Tuition & Fees", role: "student" },
  "academic-progress": { eyebrow: "STUDENT SERVICES / DEGREE AUDIT", title: "Academic Progress & Graduation Tracker", role: "student" },
  "instructor-dashboard": { eyebrow: "FACULTY OPERATIONS / TEACHING", title: "Instructor Dashboard", role: "instructor" },
  "admin-portal": { eyebrow: "ADMINISTRATION / INSTITUTIONAL HUB", title: "Administrator & Faculty Portal", role: "admin" },
};

let currentSession = null;
let currentPage = "student-dashboard";
let csrfToken = "";
let demoMode = false;

let courses = [];
let schedule = [];
let activeCategory = "All";
let tuitionData = null;
let activeTuitionTerm = "All";
let progressData = null;
let activeProgressTerm = "All";
let adminData = null;

function setText(selector, value) {
  const el = document.querySelector(selector);
  if (el) el.textContent = value;
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function formatMoney(value) {
  return `$${Number(value || 0).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

function showFeedback(message, kind = "info") {
  feedback.textContent = message;
  feedback.className = `feedback ${kind}`;
  feedback.hidden = false;
}

function clearFeedback() {
  feedback.hidden = true;
}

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
        ? "Access denied for the current role."
        : `The request could not be completed (${response.status}).`);
    const error = new Error(detail);
    error.status = response.status;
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

function initials(name) {
  return (name || "UC")
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0].toUpperCase())
    .join("");
}

function applyProfileHeader(session) {
  currentSession = session;
  demoMode = Boolean(session.demo_mode);
  const profile = session.student || session.staff || {};
  const name = profile.display_name || "UniCore User";
  const subtitle =
    session.role === "student"
      ? `${profile.student_number} · ${profile.standing || "Student"}`
      : `${profile.staff_number || ""} · ${profile.department || session.role}`;
  setText("#student-name", name);
  setText("#student-number", subtitle);
  setText("#profile-avatar", initials(name));
  demoRoleSwitcher.hidden = !demoMode;
  document.querySelectorAll("[data-switch-role]").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.switchRole === session.role);
  });
}

function showSignIn(message = "") {
  appShell.hidden = true;
  authScreen.hidden = false;
  demoQuickBox.hidden = !demoMode;
  authFeedback.textContent = message;
  authFeedback.hidden = !message;
}

function defaultPageForRole(role) {
  if (role === "instructor") return "instructor-dashboard";
  if (role === "admin") return "admin-portal";
  return "student-dashboard";
}

async function startDemoSession(role = "student") {
  await updateCsrfToken();
  const session = await api("/api/auth/demo-login/", {
    method: "POST",
    body: JSON.stringify({ role }),
  });
  await updateCsrfToken();
  sessionStorage.removeItem(SIGNED_OUT_KEY);
  applyProfileHeader(session);
  authScreen.hidden = true;
  appShell.hidden = false;
  return session;
}

async function navigateTo(page, updateHash = true) {
  clearFeedback();
  if (page === "sign-in") {
    showSignIn();
    if (updateHash) history.replaceState(null, "", "#sign-in");
    return;
  }

  const meta = PAGE_META[page] ? page : defaultPageForRole(currentSession?.role);
  const requiredRole = PAGE_META[meta].role;

  // In demo mode, seamlessly switch the backend session role when exploring another role's screen
  if (currentSession && currentSession.role !== requiredRole) {
    if (demoMode) {
      await startDemoSession(requiredRole);
    } else {
      showFeedback(`This page requires the ${requiredRole} role.`, "error");
      return;
    }
  }

  currentPage = meta;
  authScreen.hidden = true;
  appShell.hidden = false;
  if (updateHash) history.replaceState(null, "", `#${meta}`);

  const [eyebrowLeft, eyebrowRight] = PAGE_META[meta].eyebrow.split(" / ");
  const eyebrowEl = document.querySelector("#page-eyebrow");
  eyebrowEl.replaceChildren(
    document.createTextNode(`${eyebrowLeft} `),
    el("span", "", "/"),
    document.createTextNode(` ${eyebrowRight}`),
  );
  setText("#page-title", PAGE_META[meta].title);

  document.querySelectorAll(".nav-link").forEach((link) => {
    const active = link.dataset.page === meta;
    link.classList.toggle("active", active);
    if (active) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  });
  document.querySelectorAll(".portal-page").forEach((section) => {
    section.hidden = section.dataset.pageView !== meta;
  });

  try {
    if (meta === "student-dashboard") await loadStudentDashboard();
    else if (meta === "course-registration") await loadCourseRegistration();
    else if (meta === "tuition-and-fees") await loadTuition();
    else if (meta === "academic-progress") await loadProgress();
    else if (meta === "instructor-dashboard") await loadInstructorDashboard();
    else if (meta === "admin-portal") await loadAdminPortal();
  } catch (error) {
    showFeedback(error.message, "error");
  }
}

/* ---------- Page 2: Student Dashboard ---------- */
async function loadStudentDashboard() {
  const data = await api("/api/student/dashboard/");
  const firstName = data.student.display_name.split(" ")[0];
  setText("#dash-welcome-title", `Welcome back, ${firstName}.`);
  setText("#dash-gpa", data.student.gpa.toFixed(2));
  setText("#dash-enrolled-count", String(data.summary.enrolled_courses));
  setText("#dash-balance", formatMoney(data.summary.balance_due));
  setText("#dash-completion", `${data.student.completion_pct}%`);
  setText(
    "#dash-progress-label",
    `${data.student.credits_completed} of ${data.student.credits_required} credits completed`,
  );
  document.querySelector("#dash-progress-bar").style.width = `${data.student.completion_pct}%`;
  setText("#dash-advisor", `Advisor: ${data.student.advisor_name} · ${data.student.academic_status}`);

  const schedBox = document.querySelector("#dash-schedule-list");
  schedBox.replaceChildren();
  if (!data.enrolled_courses.length) {
    schedBox.append(el("p", "empty-state", "No classes on your schedule yet."));
  } else {
    for (const c of data.enrolled_courses) {
      const tile = el("article", "info-tile");
      tile.append(
        el("strong", "", `${c.code}-${c.section} · ${c.schedule_slot}`),
        el("span", "", c.title),
        el("small", "", `${c.room} · ${c.instructor}`),
      );
      schedBox.append(tile);
    }
  }

  const tbody = document.querySelector("#dash-courses-body");
  tbody.replaceChildren();
  for (const c of data.enrolled_courses) {
    const tr = document.createElement("tr");
    tr.append(
      el("td", "", `${c.code} — ${c.title}`),
      el("td", "", c.instructor),
      el("td", "", String(c.credits)),
      el("td", "", `${c.attendance_rate}%`),
      el("td", "", c.letter_grade),
    );
    tbody.append(tr);
  }

  const alertsBox = document.querySelector("#dash-alerts-list");
  alertsBox.replaceChildren();
  for (const ann of data.announcements) {
    const tile = el("article", "info-tile");
    tile.append(
      el("strong", "", `${ann.course_code} · ${ann.author_name}`),
      el("span", "", ann.title),
      el("small", "", ann.body),
    );
    alertsBox.append(tile);
  }
}

/* ---------- Page 3: Course Registration ---------- */
function renderRegistrationSummary() {
  const eligible = courses.filter((c) => c.can_enroll).length;
  const credits = schedule.reduce((sum, c) => sum + c.credits, 0);
  setText("#available-count", String(eligible));
  setText("#schedule-count", String(schedule.length));
  setText("#credit-count", `${credits} cr`);
}

function renderSchedule() {
  scheduleList.replaceChildren();
  if (!schedule.length) {
    scheduleList.append(el("p", "empty-state", "No courses are on your schedule yet."));
    renderRegistrationSummary();
    return;
  }
  for (const course of schedule) {
    const item = el("article", "schedule-item");
    item.append(
      el("strong", "", `${course.code} · Section ${course.section}`),
      el("span", "", course.title),
      el("small", "", `${course.credits} credits · ${course.schedule_slot || "Confirmed"}`),
    );
    scheduleList.append(item);
  }
  renderRegistrationSummary();
}

function renderCourses() {
  const query = searchInput.value.trim().toLowerCase();
  const openOnly = openSeatsToggle.checked;
  const filtered = courses.filter((course) => {
    if (activeCategory !== "All" && course.category !== activeCategory) return false;
    if (openOnly && course.seats_remaining === 0) return false;
    return `${course.code} ${course.title} ${course.department} ${course.instructor}`
      .toLowerCase()
      .includes(query);
  });

  courseList.replaceChildren();
  if (!filtered.length) {
    courseList.append(el("p", "empty-state", "No courses match your filters."));
    return;
  }

  for (const course of filtered) {
    const card = el("article", "course-card");
    const main = el("div", "course-main");
    const code = el("div", "course-code");
    code.append(
      el("strong", "", `${course.code}-${course.section}`),
      el("span", "", `${course.credits} credits`),
      el("span", "", course.category || "Major Core"),
    );
    const title = el("h3", "course-title", course.title);
    const meta = el("div", "course-meta");
    meta.append(
      el("span", "", course.department),
      el("span", "", course.instructor),
      el("span", "", course.schedule_slot || ""),
    );
    const seatText =
      course.seats_remaining === 0
        ? "No seats remaining"
        : `${course.seats_remaining} of ${course.seat_capacity} seats remaining`;
    const seats = el(
      "div",
      `seat-indicator${course.seats_remaining > 0 && course.seats_remaining <= 3 ? " low" : ""}`,
      seatText,
    );
    main.append(code, title, meta, seats);

    const action = el("div", "course-action");
    const eligibility = el(
      "span",
      `eligibility ${course.can_enroll ? "success" : course.is_enrolled ? "" : "error"}`,
      course.status_message,
    );
    const button = el(
      "button",
      "enroll-button",
      course.is_enrolled ? "On schedule" : course.can_enroll ? "Enroll" : "Unavailable",
    );
    button.type = "button";
    button.disabled = !course.can_enroll;
    if (course.can_enroll) {
      button.addEventListener("click", () => submitEnrollment(course, button));
    }
    action.append(eligibility, button);
    card.append(main, action);
    courseList.append(card);
  }
}

async function loadCourseRegistration() {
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
    await loadCourseRegistration();
  } catch (error) {
    const missing = error.payload?.missing_prerequisites;
    showFeedback(missing?.length ? `Prerequisites not met: ${missing.join(", ")}.` : error.message, "error");
    await loadCourseRegistration();
  }
}

/* ---------- Page 4: Tuition & Fees ---------- */
function renderTuitionCharges() {
  if (!tuitionData) return;
  const tbody = document.querySelector("#tuition-charges-body");
  tbody.replaceChildren();
  const rows = tuitionData.charges.filter(
    (c) => activeTuitionTerm === "All" || c.term === activeTuitionTerm,
  );
  for (const c of rows) {
    const tr = document.createElement("tr");
    tr.append(
      el("td", "", c.term),
      el("td", "", c.description),
      el("td", "num-col", formatMoney(c.amount)),
    );
    tbody.append(tr);
  }
}

async function loadTuition() {
  tuitionData = await api("/api/student/tuition/");
  setText("#tuition-billed", formatMoney(tuitionData.summary.total_billed));
  setText("#tuition-paid", formatMoney(tuitionData.summary.total_paid));
  setText("#tuition-balance", formatMoney(tuitionData.summary.balance_due));

  const amountInput = document.querySelector("#payment-amount");
  const payBtn = document.querySelector("#tuition-pay-btn");
  amountInput.value = tuitionData.summary.balance_due > 0 ? tuitionData.summary.balance_due.toFixed(2) : "";
  payBtn.disabled = tuitionData.summary.balance_due <= 0;

  renderTuitionCharges();

  const payBody = document.querySelector("#tuition-payments-body");
  payBody.replaceChildren();
  for (const p of tuitionData.payments) {
    const tr = document.createElement("tr");
    tr.append(
      el("td", "", p.reference),
      el("td", "", p.term),
      el("td", "", p.method),
      el("td", "", p.created_at),
      el("td", "num-col", formatMoney(p.amount)),
    );
    payBody.append(tr);
  }

  const instBox = document.querySelector("#tuition-installments-list");
  instBox.replaceChildren();
  for (const inst of tuitionData.installments) {
    const tile = el("article", "info-tile");
    tile.append(
      el("strong", "", `${inst.label} · ${inst.status}`),
      el("span", "", formatMoney(inst.amount)),
      el("small", "", `Due ${inst.due_date}`),
    );
    instBox.append(tile);
  }
}

/* ---------- Page 5: Academic Progress & Graduation Tracker ---------- */
function renderProgressRecords() {
  if (!progressData) return;
  const query = document.querySelector("#progress-search").value.trim().toLowerCase();
  const tbody = document.querySelector("#prog-records-body");
  tbody.replaceChildren();
  const rows = progressData.records.filter((r) => {
    if (activeProgressTerm !== "All" && r.term !== activeProgressTerm) return false;
    return `${r.course_code} ${r.course_title} ${r.category}`.toLowerCase().includes(query);
  });
  for (const r of rows) {
    const tr = document.createElement("tr");
    const gradeCell = document.createElement("td");
    gradeCell.append(el("span", "badge badge-success", r.letter_grade));
    tr.append(
      el("td", "", r.term),
      el("td", "", r.course_code),
      el("td", "", r.course_title),
      el("td", "", r.category),
      el("td", "", String(r.credits)),
      gradeCell,
    );
    tbody.append(tr);
  }
}

async function loadProgress() {
  progressData = await api("/api/student/progress/");
  const s = progressData.student;
  setText("#prog-gpa", s.gpa.toFixed(2));
  setText("#prog-credits", `${s.credits_completed} / ${s.credits_required}`);
  setText("#prog-in-progress", `${s.credits_in_progress} cr`);
  setText("#prog-standing", s.academic_status);
  setText("#prog-pct-pill", `${s.completion_pct}% Complete`);
  setText("#prog-advisor-name", s.advisor_name);
  setText("#prog-program-meta", `${s.program} · ${s.standing}`);

  const catBox = document.querySelector("#prog-categories-list");
  catBox.replaceChildren();
  for (const cat of progressData.categories) {
    const row = el("div", "audit-row");
    const top = el("div", "audit-row-top");
    top.append(el("span", "", cat.name), el("span", "", `${cat.earned} / ${cat.required} cr (${cat.percent}%)`));
    const track = el("div", "progress-track");
    const fill = el("div", "progress-fill");
    fill.style.width = `${cat.percent}%`;
    track.append(fill);
    row.append(top, track);
    catBox.append(row);
  }

  renderProgressRecords();

  const curBox = document.querySelector("#prog-current-list");
  curBox.replaceChildren();
  for (const c of progressData.current_enrollments) {
    const tile = el("article", "info-tile");
    tile.append(
      el("strong", "", `${c.code} · ${c.credits} cr`),
      el("span", "", c.title),
      el("small", "", `${c.category} · ${c.letter_grade}`),
    );
    curBox.append(tile);
  }
}

/* ---------- Page 6: Instructor Dashboard ---------- */
async function loadInstructorDashboard() {
  const data = await api("/api/instructor/dashboard/");
  setText("#inst-courses-count", String(data.summary.assigned_courses));
  setText("#inst-students-count", String(data.summary.total_students));
  setText("#inst-attendance-avg", `${data.summary.avg_attendance}%`);
  setText("#inst-unpublished", String(data.summary.unpublished_grades));

  const courseBox = document.querySelector("#inst-courses-list");
  courseBox.replaceChildren();
  const annSelect = document.querySelector("#ann-course");
  annSelect.replaceChildren(el("option", "", "All Campus / General"));
  annSelect.firstChild.value = "";
  for (const c of data.courses) {
    const tile = el("article", "info-tile");
    tile.append(
      el("strong", "", `${c.code}-${c.section} · ${c.schedule_slot}`),
      el("span", "", c.title),
      el("small", "", `${c.room} · ${c.enrolled_count} / ${c.seat_capacity} enrolled`),
    );
    courseBox.append(tile);
    const opt = el("option", "", `${c.code} — ${c.title}`);
    opt.value = String(c.id);
    annSelect.append(opt);
  }

  const rosterBody = document.querySelector("#inst-roster-body");
  rosterBody.replaceChildren();
  for (const row of data.roster) {
    const tr = document.createElement("tr");

    const attInput = el("input", "inline-input");
    attInput.type = "number";
    attInput.min = "0";
    attInput.max = "100";
    attInput.value = String(row.attendance_rate);

    const scoreInput = el("input", "inline-input");
    scoreInput.type = "number";
    scoreInput.min = "0";
    scoreInput.max = "100";
    scoreInput.step = "0.5";
    scoreInput.value = row.grade_score !== null ? String(row.grade_score) : "";

    const saveBtn = el("button", "primary-btn", "Save");
    saveBtn.type = "button";
    saveBtn.addEventListener("click", async () => {
      try {
        await api("/api/instructor/attendance/", {
          method: "POST",
          body: JSON.stringify({ enrollment_id: row.enrollment_id, attendance_rate: Number(attInput.value) }),
        });
        if (scoreInput.value !== "") {
          await api("/api/instructor/grades/", {
            method: "POST",
            body: JSON.stringify({ enrollment_id: row.enrollment_id, grade_score: Number(scoreInput.value) }),
          });
        }
        showFeedback(`Updated ${row.student_name} (${row.course_code}).`, "success");
        await loadInstructorDashboard();
      } catch (err) {
        showFeedback(err.message, "error");
      }
    });

    const attTd = document.createElement("td");
    attTd.append(attInput);
    const scoreTd = document.createElement("td");
    scoreTd.append(scoreInput);
    const actionTd = document.createElement("td");
    actionTd.append(saveBtn);

    tr.append(
      el("td", "", row.course_code),
      el("td", "", `${row.student_name} (${row.student_number})`),
      attTd,
      scoreTd,
      el("td", "", `${row.letter_grade}${row.grade_published ? " ✓" : ""}`),
      actionTd,
    );
    rosterBody.append(tr);
  }

  const annBox = document.querySelector("#inst-announcements-list");
  annBox.replaceChildren();
  for (const ann of data.announcements) {
    const tile = el("article", "info-tile");
    tile.append(
      el("strong", "", `${ann.course_code} · ${ann.author_name}`),
      el("span", "", ann.title),
      el("small", "", ann.body),
    );
    annBox.append(tile);
  }
}

/* ---------- Page 7: Administrator & Faculty Portal ---------- */
function renderAdminStudents() {
  if (!adminData) return;
  const query = document.querySelector("#admin-student-search").value.trim().toLowerCase();
  const tbody = document.querySelector("#admin-students-body");
  tbody.replaceChildren();
  const rows = adminData.students.filter((s) =>
    `${s.student_number} ${s.display_name} ${s.program} ${s.academic_status}`.toLowerCase().includes(query),
  );
  for (const s of rows) {
    const tr = document.createElement("tr");
    const badgeClass = s.academic_status.includes("Review") ? "badge badge-warn" : "badge badge-success";
    const statusTd = document.createElement("td");
    statusTd.append(el("span", badgeClass, s.academic_status));
    tr.append(
      el("td", "", s.student_number),
      el("td", "", s.display_name),
      el("td", "", s.program),
      el("td", "", s.standing),
      el("td", "", s.gpa.toFixed(2)),
      el("td", "", String(s.credits_completed)),
      statusTd,
    );
    tbody.append(tr);
  }
}

async function loadAdminPortal() {
  adminData = await api("/api/admin-portal/overview/");
  setText("#admin-students-count", String(adminData.summary.total_students));
  setText("#admin-open-sections", `${adminData.summary.open_sections} / ${adminData.summary.total_courses}`);
  setText("#admin-enrollments-count", String(adminData.summary.total_enrollments));
  setText("#admin-fill-rate", `${adminData.summary.seat_fill_rate}%`);

  renderAdminStudents();

  const courseBody = document.querySelector("#admin-courses-body");
  courseBody.replaceChildren();
  for (const c of adminData.courses) {
    const tr = document.createElement("tr");
    const statusTd = document.createElement("td");
    statusTd.append(
      el("span", c.registration_open ? "badge badge-success" : "badge badge-error", c.registration_open ? "Open" : "Closed"),
    );
    const toggleBtn = el("button", "outline-btn", c.registration_open ? "Close Reg" : "Open Reg");
    toggleBtn.type = "button";
    toggleBtn.addEventListener("click", async () => {
      try {
        await api(`/api/admin-portal/courses/${c.id}/`, {
          method: "POST",
          body: JSON.stringify({ registration_open: !c.registration_open }),
        });
        showFeedback(`Registration ${c.registration_open ? "closed" : "opened"} for ${c.code}.`, "success");
        await loadAdminPortal();
      } catch (err) {
        showFeedback(err.message, "error");
      }
    });
    const actTd = document.createElement("td");
    actTd.append(toggleBtn);
    tr.append(
      el("td", "", `${c.code}-${c.section}: ${c.title}`),
      el("td", "", c.department),
      el("td", "", c.instructor),
      el("td", "", `${c.seats_remaining} / ${c.seat_capacity}`),
      statusTd,
      actTd,
    );
    courseBody.append(tr);
  }

  const gradeBody = document.querySelector("#admin-grades-body");
  gradeBody.replaceChildren();
  for (const g of adminData.grade_queue) {
    const tr = document.createElement("tr");
    const statusTd = document.createElement("td");
    statusTd.append(
      el("span", g.grade_published ? "badge badge-success" : "badge badge-warn", g.grade_published ? "Published" : "Pending"),
    );
    const actTd = document.createElement("td");
    const pubBtn = el("button", "primary-btn", g.grade_published ? "Published" : "Sign & Publish");
    pubBtn.type = "button";
    pubBtn.disabled = g.grade_published;
    if (!g.grade_published) {
      pubBtn.addEventListener("click", async () => {
        try {
          await api(`/api/admin-portal/grades/${g.enrollment_id}/publish/`, { method: "POST", body: "{}" });
          showFeedback(`Published grade for ${g.student_name} (${g.course_code}).`, "success");
          await loadAdminPortal();
        } catch (err) {
          showFeedback(err.message, "error");
        }
      });
    }
    actTd.append(pubBtn);
    tr.append(
      el("td", "", g.course_code),
      el("td", "", `${g.student_name} (${g.student_number})`),
      el("td", "", `${g.attendance_rate}%`),
      el("td", "", g.letter_grade),
      statusTd,
      actTd,
    );
    gradeBody.append(tr);
  }
}

/* ---------- Events & Bootstrap ---------- */
document.querySelectorAll(".nav-link").forEach((link) => {
  link.addEventListener("click", (e) => {
    e.preventDefault();
    navigateTo(link.dataset.page);
  });
});
document.querySelectorAll("[data-nav]").forEach((btn) => {
  btn.addEventListener("click", () => navigateTo(btn.dataset.nav));
});
document.querySelectorAll("[data-switch-role]").forEach((btn) => {
  btn.addEventListener("click", async () => {
    const role = btn.dataset.switchRole;
    await startDemoSession(role);
    await navigateTo(defaultPageForRole(role));
  });
});
document.querySelectorAll("[data-login-role]").forEach((tab) => {
  tab.addEventListener("click", () => {
    document.querySelectorAll("[data-login-role]").forEach((t) => t.classList.remove("active"));
    tab.classList.add("active");
    const role = tab.dataset.loginRole;
    document.querySelector("#username").placeholder =
      role === "student" ? "e.g., alex" : role === "instructor" ? "e.g., sarah" : "e.g., admin";
  });
});
document.querySelectorAll("[data-demo-role]").forEach((btn) => {
  btn.addEventListener("click", async () => {
    try {
      const role = btn.dataset.demoRole;
      await startDemoSession(role);
      await navigateTo(defaultPageForRole(role));
    } catch (err) {
      authFeedback.textContent = err.message;
      authFeedback.hidden = false;
    }
  });
});

searchInput.addEventListener("input", renderCourses);
openSeatsToggle.addEventListener("change", renderCourses);
document.querySelector("#course-category-chips").addEventListener("click", (e) => {
  const btn = e.target.closest("[data-category]");
  if (!btn) return;
  activeCategory = btn.dataset.category;
  document.querySelectorAll("[data-category]").forEach((b) => b.classList.toggle("active", b === btn));
  renderCourses();
});
document.querySelector("#tuition-term-chips").addEventListener("click", (e) => {
  const btn = e.target.closest("[data-tuition-term]");
  if (!btn) return;
  activeTuitionTerm = btn.dataset.tuitionTerm;
  document.querySelectorAll("[data-tuition-term]").forEach((b) => b.classList.toggle("active", b === btn));
  renderTuitionCharges();
});
document.querySelector("#tuition-pay-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  try {
    const result = await api("/api/student/tuition/pay/", {
      method: "POST",
      body: JSON.stringify({ amount: form.get("amount"), method: form.get("method") }),
    });
    showFeedback(result.detail, "success");
    await loadTuition();
  } catch (err) {
    showFeedback(err.message, "error");
  }
});
document.querySelector("#progress-search").addEventListener("input", renderProgressRecords);
document.querySelector("#progress-term-chips").addEventListener("click", (e) => {
  const btn = e.target.closest("[data-prog-term]");
  if (!btn) return;
  activeProgressTerm = btn.dataset.progTerm;
  document.querySelectorAll("[data-prog-term]").forEach((b) => b.classList.toggle("active", b === btn));
  renderProgressRecords();
});
document.querySelector("#inst-announcement-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = new FormData(e.target);
  try {
    const result = await api("/api/instructor/announcements/", {
      method: "POST",
      body: JSON.stringify({
        course_id: form.get("course_id") || null,
        title: form.get("title"),
        body: form.get("body"),
      }),
    });
    e.target.reset();
    showFeedback(result.detail, "success");
    await loadInstructorDashboard();
  } catch (err) {
    showFeedback(err.message, "error");
  }
});
document.querySelector("#admin-student-search").addEventListener("input", renderAdminStudents);

signInForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  signInButton.disabled = true;
  authFeedback.hidden = true;
  try {
    await updateCsrfToken();
    const form = new FormData(signInForm);
    const session = await api("/api/auth/login/", {
      method: "POST",
      body: JSON.stringify({ username: form.get("username"), password: form.get("password") }),
    });
    await updateCsrfToken();
    sessionStorage.removeItem(SIGNED_OUT_KEY);
    signInForm.reset();
    applyProfileHeader(session);
    await navigateTo(defaultPageForRole(session.role));
  } catch (error) {
    authFeedback.textContent = error.message;
    authFeedback.hidden = false;
  } finally {
    signInButton.disabled = false;
  }
});

document.querySelector("#sign-out-button").addEventListener("click", async () => {
  try {
    await api("/api/auth/logout/", { method: "POST", body: "{}" });
    sessionStorage.setItem(SIGNED_OUT_KEY, "1");
    currentSession = null;
    showSignIn();
  } catch (error) {
    showFeedback(error.message, "error");
  }
});

async function loadData() {
  try {
    await updateCsrfToken();
    const session = await api("/api/auth/session/");
    demoMode = Boolean(session.demo_mode);
    const hashPage = location.hash.replace(/^#/, "");
    if (!session.authenticated) {
      if (demoMode && !sessionStorage.getItem(SIGNED_OUT_KEY) && hashPage !== "sign-in") {
        const initialRole = PAGE_META[hashPage]?.role || "student";
        await startDemoSession(initialRole);
        await navigateTo(PAGE_META[hashPage] ? hashPage : "student-dashboard", false);
        return;
      }
      showSignIn();
      return;
    }
    applyProfileHeader(session);
    if (hashPage === "sign-in") {
      showSignIn();
      return;
    }
    await navigateTo(PAGE_META[hashPage] ? hashPage : defaultPageForRole(session.role), false);
  } catch (error) {
    showSignIn(error.message);
  }
}

loadData();
