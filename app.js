// -----------------------------------------------------------------------------
// Human Risk Management Platform – Demo Logic
// -----------------------------------------------------------------------------

// Strictly keep all data in memory – no storage APIs used.

// Simulated application data (subset from prompt)
const applicationData = {
  users: [
    {
      id: 1,
      name: "Sarah Johnson",
      email: "sarah.johnson@company.com",
      department: "Finance",
      role: "Employee",
      riskScore: 85,
    },
    {
      id: 2,
      name: "Michael Chen",
      email: "michael.chen@company.com",
      department: "IT",
      role: "Security Analyst",
      riskScore: 25,
    },
    {
      id: 3,
      name: "Emily Rodriguez",
      email: "emily.rodriguez@company.com",
      department: "HR",
      role: "Employee",
      riskScore: 62,
    },
    {
      id: 4,
      name: "David Kumar",
      email: "david.kumar@company.com",
      department: "Sales",
      role: "Employee",
      riskScore: 78,
    },
  ],
  campaigns: [
    {
      id: 1,
      name: "Q4 Security Awareness",
      type: "Email Phishing",
      status: "Active",
      startDate: "2025-10-15",
      clickRate: 28,
      reportRate: 45,
      failureRate: 12,
    },
    {
      id: 2,
      name: "Finance Department BEC Test",
      type: "BEC",
      status: "Completed",
      startDate: "2025-10-01",
      clickRate: 15,
      reportRate: 68,
      failureRate: 8,
    },
    {
      id: 3,
      name: "Holiday Phishing Simulation",
      type: "Email Phishing",
      status: "Scheduled",
      startDate: "2025-11-15",
      clickRate: 0,
      reportRate: 0,
      failureRate: 0,
    },
  ],
  departments: [
    { name: "Finance", riskScore: 68 },
    { name: "IT", riskScore: 42 },
    { name: "HR", riskScore: 55 },
    { name: "Sales", riskScore: 72 },
    { name: "Marketing", riskScore: 61 },
    { name: "Operations", riskScore: 58 },
  ],
  detectedEmails: [
    {
      id: 1,
      sender: "no-reply@micr0s0ft.com",
      subject: "Your Microsoft account requires immediate verification",
      timestamp: "2025-10-26 10:45:23",
      threatScore: 87,
      classification: "Phishing",
    },
    {
      id: 2,
      sender: "support@paypa1.com",
      subject: "Suspicious activity detected on your account",
      timestamp: "2025-10-26 10:42:15",
      threatScore: 92,
      classification: "Phishing",
    },
    {
      id: 3,
      sender: "info@company.com",
      subject: "Q4 Financial Report",
      timestamp: "2025-10-26 10:38:44",
      threatScore: 12,
      classification: "Safe",
    },
  ],
  organizationMetrics: {
    totalUsers: 270,
    phishPronePercentage: 23,
    activeCampaigns: 3,
    reportedEmails: 142,
    avgRiskScore: 58,
  },
};

// -----------------------------------------------------------------------------
// Utility helpers
// -----------------------------------------------------------------------------

function $(selector, scope = document) {
  return scope.querySelector(selector);
}
function createElem(tag, className, text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text) el.textContent = text;
  return el;
}

function randomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

// -----------------------------------------------------------------------------
// Global state
// -----------------------------------------------------------------------------
const state = {
  currentUser: null, // {role: "Super Admin" | ...}
  charts: {},
  feedItems: [],
};

// -----------------------------------------------------------------------------
// Initial render – login page
// -----------------------------------------------------------------------------

document.addEventListener("DOMContentLoaded", initApp);

function initApp() {
  renderLogin();
}

function renderLogin() {
  const app = document.getElementById("app");
  app.innerHTML = "";

  const wrapper = createElem("div", "login-wrapper card");
  const title = createElem("h1", null, "Human Risk Management Platform");
  const roleLabel = createElem("label", null, "Select Role");
  roleLabel.setAttribute("for", "roleSelect");
  const roleSelect = createElem("select", "form-control");
  roleSelect.id = "roleSelect";
  [
    "Super Admin",
    "Campaign Manager",
    "Security Analyst",
    "Employee",
  ].forEach((role) => {
    const opt = createElem("option");
    opt.value = role;
    opt.textContent = role;
    roleSelect.appendChild(opt);
  });

  const loginBtn = createElem("button", "btn btn--primary", "Login");
  loginBtn.addEventListener("click", () => {
    const selectedRole = roleSelect.value;
    state.currentUser = { role: selectedRole };
    renderLayout();
  });

  wrapper.append(title, roleLabel, roleSelect, loginBtn);
  app.appendChild(wrapper);
}

// -----------------------------------------------------------------------------
// Main application layout
// -----------------------------------------------------------------------------
function renderLayout() {
  const app = document.getElementById("app");
  app.innerHTML = "";

  const layout = createElem("div", "app-layout");

  // Sidebar
  const sidebar = createElem("nav", "sidebar");
  const sbTitle = createElem("h2", null, "HRM");
  sidebar.appendChild(sbTitle);
  const navItems = [
    { label: "Dashboard", icon: "🏠", view: "dashboard" },
    { label: "Campaigns", icon: "📨", view: "campaigns" },
    { label: "Detection", icon: "🛡️", view: "detection" },
    { label: "Training", icon: "🎓", view: "training" },
    { label: "Users", icon: "👥", view: "users" },
    { label: "Settings", icon: "⚙️", view: "settings" },
  ];
  navItems.forEach((item, idx) => {
    const ni = createElem("div", "nav-item" + (idx === 0 ? " active" : ""));
    ni.dataset.view = item.view;
    ni.innerHTML = `<span>${item.icon}</span>${item.label}`;
    ni.addEventListener("click", () => {
      sidebar.querySelectorAll(".nav-item").forEach((el) => el.classList.remove("active"));
      ni.classList.add("active");
      renderView(item.view);
    });
    sidebar.appendChild(ni);
  });

  // Topbar
  const topbar = createElem("header", "topbar");
  const left = createElem("div", "left");
  const hamburger = createElem("button", "hamburger", "☰");
  hamburger.addEventListener("click", () => {
    sidebar.classList.toggle("open");
  });
  left.appendChild(hamburger);
  left.appendChild(createElem("strong", null, state.currentUser.role));

  const right = createElem("div", "right");
  const darkToggle = createElem("button", "icon-btn", "🌗");
  darkToggle.title = "Toggle Dark Mode";
  darkToggle.addEventListener("click", toggleDarkMode);
  const bell = createElem("button", "icon-btn", "🔔");
  bell.title = "Notifications";
  const profile = createElem("button", "icon-btn", "👤");
  profile.title = "Profile";
  right.append(bell, darkToggle, profile);
  topbar.append(left, right);

  // Main content
  const content = createElem("main", "content");
  content.id = "mainContent";

  layout.append(sidebar, createElem("div", "main-wrapper", null));
  layout.lastChild.append(topbar, content);

  app.appendChild(layout);

  // initial view
  renderView("dashboard");
}

// -----------------------------------------------------------------------------
// View router
// -----------------------------------------------------------------------------
function renderView(view) {
  const content = document.getElementById("mainContent");
  content.innerHTML = "";

  switch (view) {
    case "dashboard":
      renderDashboard(content);
      break;
    case "detection":
      renderDetection(content);
      break;
    case "campaigns":
      renderCampaigns(content);
      break;
    default:
      content.textContent = `${view} – coming soon…`;
  }
}

// -----------------------------------------------------------------------------
// Dashboard per role
// -----------------------------------------------------------------------------
function renderDashboard(container) {
  const role = state.currentUser.role;
  if (role === "Super Admin") {
    buildSuperAdminDashboard(container);
  } else if (role === "Campaign Manager") {
    buildCampaignManagerDashboard(container);
  } else if (role === "Security Analyst") {
    buildSecurityAnalystDashboard(container);
  } else if (role === "Employee") {
    buildEmployeeDashboard(container);
  }
}

function buildSuperAdminDashboard(container) {
  // Metrics grid
  const grid = createElem("div", "metrics-grid");

  const riskCard = createCard("Organization Risk Score", () => {
    const canvas = createChartContainer("orgRiskGauge");
    return canvas;
  });
  const usersCard = createCard("Total Users", applicationData.organizationMetrics.totalUsers);
  const campaignsCard = createCard("Active Campaigns", applicationData.organizationMetrics.activeCampaigns);
  const pppCard = createCard("Phish-Prone %", applicationData.organizationMetrics.phishPronePercentage + "%");

  grid.append(riskCard, usersCard, campaignsCard, pppCard);
  container.appendChild(grid);

  // Department heatmap
  const heatCard = createCard("Department Risk Heatmap", () => {
    const heat = createElem("div", "heatmap");
    applicationData.departments.forEach((dept) => {
      const cell = createElem("div", "heat-cell", dept.name + "\n" + dept.riskScore);
      const red = Math.min(255, Math.floor((dept.riskScore / 100) * 255));
      const green = 255 - red;
      cell.style.backgroundColor = `rgb(${red}, ${green}, 100)`;
      heat.appendChild(cell);
    });
    return heat;
  });
  container.appendChild(heatCard);

  // High-risk users table
  const hrCard = createCard("Top High-Risk Users", () => {
    const tbl = createElem("table", "table");
    tbl.innerHTML = `
      <thead><tr><th>Name</th><th>Department</th><th>Risk</th></tr></thead>
      <tbody></tbody>`;
    const tbody = $("tbody", tbl);
    const sorted = [...applicationData.users].sort((a, b) => b.riskScore - a.riskScore);
    sorted.slice(0, 10).forEach((u) => {
      const tr = createElem("tr");
      tr.innerHTML = `<td>${u.name}</td><td>${u.department}</td><td>${u.riskScore}</td>`;
      tbody.appendChild(tr);
    });
    return tbl;
  });
  container.appendChild(hrCard);

  // Campaign trend chart
  const trendCard = createCard("Campaign Effectiveness", () => {
    const canvas = createChartContainer("campaignTrend");
    return canvas;
  });
  container.appendChild(trendCard);

  // Render charts
  renderOrgRiskGauge();
  renderCampaignTrend();
}

function buildCampaignManagerDashboard(container) {
  const card = createCard("Active Campaigns", () => {
    const tbl = createElem("table", "table");
    tbl.innerHTML = `<thead><tr><th>Name</th><th>Type</th><th>Status</th><th>Click %</th><th>Report %</th></tr></thead><tbody></tbody>`;
    const tbody = $("tbody", tbl);
    applicationData.campaigns.forEach((c) => {
      const tr = createElem("tr");
      tr.innerHTML = `<td>${c.name}</td><td>${c.type}</td><td>${c.status}</td><td>${c.clickRate}</td><td>${c.reportRate}</td>`;
      tbody.appendChild(tr);
    });
    return tbl;
  });
  container.appendChild(card);
}

function buildSecurityAnalystDashboard(container) {
  const feedCard = createCard("Real-time Threat Feed", () => {
    const feed = createElem("div", "feed");
    state.feedItems = [...applicationData.detectedEmails];
    state.feedItems.forEach((item) => feed.appendChild(buildFeedItem(item)));
    // store element for updates
    state.feedContainer = feed;
    return feed;
  });
  container.appendChild(feedCard);

  // start feed updates if not already
  if (!state.feedInterval) {
    state.feedInterval = setInterval(addRandomFeedItem, 7000);
  }
}

function buildEmployeeDashboard(container) {
  // Currently logged employee – pick first employee for demo
  const emp = applicationData.users.find((u) => u.role === "Employee");
  const grid = createElem("div", "metrics-grid");
  grid.append(
    createCard("My Risk Score", emp.riskScore),
    createCard("Training Progress", "70%"),
    createCard("Achievement Badges", "🏆 🎯"),
    createCard("Leaderboard Position", "12th")
  );
  container.appendChild(grid);
}

// -----------------------------------------------------------------------------
// Other views
// -----------------------------------------------------------------------------
function renderDetection(container) {
  buildSecurityAnalystDashboard(container);
}

function renderCampaigns(container) {
  buildCampaignManagerDashboard(container);
}

// -----------------------------------------------------------------------------
// Helpers to create card UI
// -----------------------------------------------------------------------------
function createCard(title, bodyContent) {
  const card = createElem("section", "card");
  const h3 = createElem("h3", null, title);
  card.appendChild(h3);
  if (typeof bodyContent === "function") {
    const body = bodyContent();
    card.appendChild(body);
  } else if (typeof bodyContent === "string" || typeof bodyContent === "number") {
    const p = createElem("p", null, bodyContent.toString());
    card.appendChild(p);
  }
  return card;
}

function createChartContainer(id) {
  const div = createElem("div", "chart-container");
  const canvas = createElem("canvas");
  canvas.id = id;
  div.appendChild(canvas);
  return div;
}

// -----------------------------------------------------------------------------
// Chart rendering functions
// -----------------------------------------------------------------------------
function renderOrgRiskGauge() {
  const ctx = document.getElementById("orgRiskGauge").getContext("2d");
  const score = applicationData.organizationMetrics.avgRiskScore;
  state.charts.orgRiskGauge = new Chart(ctx, {
    type: "doughnut",
    data: {
      datasets: [
        {
          data: [score, 100 - score],
          backgroundColor: ["#DB4545", "#ECEBD5"],
          borderWidth: 0,
        },
      ],
    },
    options: {
      plugins: {
        tooltip: { enabled: false },
        legend: { display: false },
      },
      cutout: "80%",
    },
  });

  // Add center text
  const gaugeEl = ctx.canvas.parentElement;
  const label = createElem("div", null, score + "%");
  label.style.position = "absolute";
  label.style.top = "50%";
  label.style.left = "50%";
  label.style.transform = "translate(-50%, -50%)";
  label.style.fontSize = "24px";
  label.style.fontWeight = "600";
  gaugeEl.appendChild(label);
}

function renderCampaignTrend() {
  const ctx = document.getElementById("campaignTrend").getContext("2d");
  const labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct"];
  const data = labels.map(() => randomInt(10, 50));
  state.charts.campaignTrend = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Click Rate %",
          data,
          borderColor: "#1FB8CD",
          backgroundColor: "rgba(33, 128, 141, 0.2)",
          tension: 0.4,
        },
      ],
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false },
      },
    },
  });
}

// -----------------------------------------------------------------------------
// Real-time feed simulation
// -----------------------------------------------------------------------------
function addRandomFeedItem() {
  const newItem = {
    id: Date.now(),
    sender: `unknown${randomInt(100, 999)}@phishy.com`,
    subject: "You won a gift card!",
    timestamp: new Date().toLocaleTimeString(),
    threatScore: randomInt(40, 99),
    classification: "Phishing",
  };
  state.feedItems.unshift(newItem);
  if (state.feedItems.length > 30) state.feedItems.pop();
  if (state.feedContainer) {
    state.feedContainer.prepend(buildFeedItem(newItem));
  }
}

function buildFeedItem(item) {
  const el = createElem("div", "feed-item danger");
  el.innerHTML = `<strong>${item.sender}</strong> – ${item.subject}<br /><small>${item.timestamp} • Threat Score: ${item.threatScore}</small>`;
  return el;
}

// -----------------------------------------------------------------------------
// Dark mode toggle
// -----------------------------------------------------------------------------
function toggleDarkMode() {
  const html = document.documentElement;
  const isDark = html.getAttribute("data-color-scheme") === "dark";
  html.setAttribute("data-color-scheme", isDark ? "light" : "dark");
}
