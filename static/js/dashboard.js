
// ============================================
// COURSEBUDDY ADMIN DASHBOARD
// Fetches and displays live business data.
// ============================================

let dashboardData = null;
let filteredLeads = [];

const $ = (id) => document.getElementById(id);


// ============================================
// SAFE HTML RENDERING
// Prevent customer text from injecting HTML.
// ============================================

function escapeHTML(value) {
    return String(value ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function formatDate(value) {
    if (!value) return "—";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return "—";

    return date.toLocaleString("en-IN", {
        timeZone: "Asia/Kolkata"
    });
}


// ============================================
// LOAD LIVE DASHBOARD DATA
// ============================================

async function loadDashboard() {

    $("dashboardStatus").textContent = "Loading live data...";
    $("refreshDashboard").disabled = true;

    try {

        const response = await fetch("/api/admin/dashboard", {
            credentials: "same-origin",
            cache: "no-store"
        });

        if (response.status === 401) {
            window.location.href = "/admin/login";
            return;
        }

        if (!response.ok) {
            throw new Error("Unable to retrieve dashboard data.");
        }

        const data = await response.json();

        if (!data.success) {
            throw new Error("Dashboard request failed.");
        }

        dashboardData = data;

        renderStatistics(data.statistics);
        renderLeadChart(data.statistics);
        renderCourseChart(data.course_popularity);
        filterLeads();
        renderConversations(data.conversations);
        renderAutomationLogs(data.automation_logs);

        $("dashboardStatus").textContent =
            "Connected to Supabase · Last updated: " +
            formatDate(new Date().toISOString());

    } catch (error) {

        $("dashboardStatus").textContent =
            "Unable to load fresh data. Please try refreshing.";

        console.error(error);

    } finally {

        $("refreshDashboard").disabled = false;

    }
}


// ============================================
// STATISTICS CARDS
// ============================================

function renderStatistics(stats) {

    $("totalLeads").textContent = stats.total_leads;
    $("hotLeads").textContent = stats.hot_leads;
    $("warmLeads").textContent = stats.warm_leads;
    $("coldLeads").textContent = stats.cold_leads;

    $("averageScore").textContent = stats.average_score;

    $("conversionRate").textContent =
        stats.conversion_rate + "%";

    $("generatedFollowups").textContent =
        stats.generated_followups;

    $("automationRate").textContent =
        stats.automation_success_rate + "%";
}


// ============================================
// LEAD DISTRIBUTION CHART
// ============================================

function renderLeadChart(stats) {

    const total = stats.total_leads;

    const hot = total
        ? stats.hot_leads / total * 100 : 0;

    const warm = total
        ? stats.warm_leads / total * 100 : 0;

    $("donutTotal").textContent = total;

    $("leadDonut").style.background = total
        ? `conic-gradient(
            #c24135 0% ${hot}%,
            #e5a33c ${hot}% ${hot + warm}%,
            #3973b9 ${hot + warm}% 100%
        )`
        : "#e6ebe2";

    $("leadLegend").innerHTML = `
        <span>
            <i class="legend-dot" style="background:#c24135"></i>
            Hot (${stats.hot_leads})
        </span>

        <span>
            <i class="legend-dot" style="background:#e5a33c"></i>
            Warm (${stats.warm_leads})
        </span>

        <span>
            <i class="legend-dot" style="background:#3973b9"></i>
            Cold (${stats.cold_leads})
        </span>
    `;
}


// ============================================
// COURSE POPULARITY CHART
// ============================================

function renderCourseChart(courses) {

    const entries = Object.entries(courses)
        .sort((a, b) => b[1] - a[1]);

    if (!entries.length) {
        $("courseChart").textContent = "No enquiries yet.";
        return;
    }

    const maximum = Math.max(...entries.map(item => item[1]));

    $("courseChart").innerHTML = entries.map(([name, count]) => {

        const width = maximum ? count / maximum * 100 : 0;

        return `
            <div class="course-bar-row">

                <div class="course-bar-label">
                    <span>${escapeHTML(name)}</span>
                    <strong>${escapeHTML(count)}</strong>
                </div>

                <div class="course-bar-track">
                    <div class="course-bar-fill"
                         style="width:${width}%"></div>
                </div>

            </div>
        `;

    }).join("");
}


// ============================================
// LEAD SEARCH AND FILTERING
// ============================================

function filterLeads() {

    if (!dashboardData) return;

    const search = $("leadSearch").value.toLowerCase().trim();
    const priority = $("priorityFilter").value;
    const status = $("statusFilter").value;

    filteredLeads = dashboardData.leads.filter(lead => {

        const searchable = [
            lead.full_name,
            lead.email,
            lead.course_interest,
            lead.phone
        ].join(" ").toLowerCase();

        return searchable.includes(search)
            && (!priority || lead.priority === priority)
            && (!status || lead.status === status);

    });

    renderLeads(filteredLeads);
}


// ============================================
// LEAD MANAGEMENT TABLE
// ============================================

function renderLeads(leads) {

    if (!leads.length) {

        $("leadsTable").innerHTML = `
            <tr>
                <td colspan="6">No matching enquiries found.</td>
            </tr>
        `;

        return;
    }

    $("leadsTable").innerHTML = leads.map((lead, index) => {

        const priorityClass = {
            Hot: "priority-hot",
            Warm: "priority-warm",
            Cold: "priority-cold"
        }[lead.priority] || "";

        return `
            <tr>

                <td>
                    <strong>${escapeHTML(lead.full_name)}</strong>
                    <span class="student-email">
                        ${escapeHTML(lead.email)}
                    </span>
                </td>

                <td>${escapeHTML(lead.course_interest)}</td>

                <td><strong>${escapeHTML(lead.lead_score)}/100</strong></td>

                <td>
                    <span class="priority-tag ${priorityClass}">
                        ${escapeHTML(lead.priority)}
                    </span>
                </td>

                <td>${escapeHTML(lead.status)}</td>

                <td>
                    <button class="view-lead-button"
                            data-index="${index}">
                        View details
                    </button>
                </td>

            </tr>
        `;

    }).join("");
}


// ============================================
// STUDENT PROFILE AND AI FOLLOW-UP
// ============================================

function showLead(index) {

    const lead = filteredLeads[index];

    if (!lead) return;

    const fields = [
        ["Student name", lead.full_name],
        ["Email", lead.email],
        ["Phone", lead.phone],
        ["Course interest", lead.course_interest],
        ["Experience", lead.experience_level],
        ["Budget", lead.budget],
        ["Joining timeline", lead.joining_timeline],
        ["Consultation requested",
            lead.consultation_interest ? "Yes" : "No"],
        ["Career goals", lead.requirements],
        ["Lead score", lead.lead_score + "/100"],
        ["Priority", lead.priority],
        ["Status", lead.status],
        ["Created at", formatDate(lead.created_at)],
        ["AI-generated follow-up",
            lead.ai_followup || "Not generated yet."]
    ];

    $("leadDetails").innerHTML = fields.map(([label, value]) => `
        <div class="detail-field">
            <strong>${escapeHTML(label)}</strong>
            ${escapeHTML(value ?? "Not provided")}
        </div>
    `).join("");

    renderSmartActions(lead);

if (!$("leadModal").open) {
    $("leadModal").showModal();
}
}


// ============================================
// AI CONVERSATION HISTORY
// ============================================

function renderConversations(conversations) {

    $("conversationCount").textContent =
        conversations.length + " interactions";

    if (!conversations.length) {
        $("conversationList").textContent = "No conversations yet.";
        return;
    }

    $("conversationList").innerHTML = conversations.map(chat => {

        const lead = dashboardData.leads.find(
            item => item.id === chat.lead_id
        );

        return `
            <article class="conversation-card">

                <strong>
                    ${escapeHTML(lead?.full_name || "Website visitor")}
                </strong>

                <p>${escapeHTML(formatDate(chat.created_at))}</p>

                <strong>Student message</strong>
                <p>${escapeHTML(chat.user_message)}</p>

                <div class="ai-reply">
                    <strong>✳ CourseBuddy AI</strong>
                    <p>${escapeHTML(chat.ai_response)}</p>
                </div>

            </article>
        `;

    }).join("");
}


// ============================================
// AUTOMATION ACTIVITY
// ============================================

function renderAutomationLogs(logs) {

    if (!logs.length) {

        $("automationTable").innerHTML = `
            <tr>
                <td colspan="4">No automation activity yet.</td>
            </tr>
        `;

        return;
    }

    $("automationTable").innerHTML = logs.map(log => `
        <tr>
            <td>${escapeHTML(log.action)}</td>
            <td>${escapeHTML(log.status)}</td>
            <td>${escapeHTML(log.details)}</td>
            <td>${escapeHTML(formatDate(log.created_at))}</td>
        </tr>
    `).join("");
}


// ============================================
// CSV EXPORT
// Protect spreadsheet cells from formula injection.
// Exports the currently filtered leads.
// ============================================

function csvCell(value) {

    let text = String(value ?? "");

    if (/^[\s]*[=+\-@]/.test(text) || /^[\t\r\n]/.test(text)) {
        text = "'" + text;
    }

    return '"' + text.replace(/"/g, '""') + '"';
}

function exportCSV() {

    if (!dashboardData || !filteredLeads.length) {
        alert("No leads available to export.");
        return;
    }

    const columns = [
        "full_name",
        "email",
        "phone",
        "course_interest",
        "experience_level",
        "budget",
        "joining_timeline",
        "consultation_interest",
        "requirements",
        "lead_score",
        "priority",
        "status",
        "ai_followup",
        "created_at"
    ];

    const rows = [
        columns.map(csvCell).join(","),
        ...filteredLeads.map(lead =>
            columns.map(column => csvCell(lead[column])).join(",")
        )
    ];

    const blob = new Blob(
        ["\uFEFF" + rows.join("\r\n")],
        { type: "text/csv;charset=utf-8;" }
    );

    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");

    link.href = url;
    link.download = "CourseBuddy_Leads.csv";

    document.body.appendChild(link);
    link.click();
    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
}


// ============================================
// EVENT LISTENERS AND INITIALISATION
// ============================================

$("refreshDashboard").addEventListener("click", loadDashboard);

$("leadSearch").addEventListener("input", filterLeads);

$("priorityFilter").addEventListener("change", filterLeads);

$("statusFilter").addEventListener("change", filterLeads);

$("exportLeads").addEventListener("click", exportCSV);

$("closeModal").addEventListener("click", () => {
    $("leadModal").close();
});

$("leadsTable").addEventListener("click", event => {

    const button = event.target.closest("[data-index]");

    if (button) {
        showLead(Number(button.dataset.index));
    }

});

// Load live data when the dashboard opens.

loadDashboard();

// ============================================
// COURSEBUDDY SMART ACTION ENGINE
// ============================================

let activeLeadId = null;


// ============================================
// INTELLIGENT NEXT ACTION RECOMMENDATIONS
// Based on lead priority and customer status.
// ============================================

function getRecommendedAction(lead) {

    if (lead.status === "Converted") {
        return "Begin student onboarding and share the next steps.";
    }

    if (lead.status === "Closed") {
        return "No further sales follow-up is required.";
    }

    if (lead.status === "Interested") {
        return "Resolve remaining doubts and confirm enrolment readiness.";
    }

    if (lead.status === "Contacted") {
        return "Follow up on the previous discussion and address concerns.";
    }

    switch (lead.priority) {

        case "Hot":
            return "Prioritise this student and arrange a personalised consultation.";

        case "Warm":
            return "Share relevant course information and schedule a follow-up.";

        case "Cold":
            return "Share helpful learning resources without pressuring the student.";

        default:
            return "Review the enquiry and provide suitable guidance.";
    }
}


// ============================================
// RENDER SMART ACTION CONTROLS
// ============================================

function renderSmartActions(lead) {

    activeLeadId = lead.id;

    const statuses = [
        "New",
        "Contacted",
        "Interested",
        "Converted",
        "Closed"
    ];

    const options = statuses.map(status => `
        <option value="${status}"
            ${lead.status === status ? "selected" : ""}>
            ${status}
        </option>
    `).join("");

    const followupDisabled =
        ["Converted", "Closed"].includes(lead.status);

    $("leadDetails").insertAdjacentHTML("beforeend", `

        <section class="smart-action-panel">

            <span class="smart-action-label">
                ✳ COURSEBUDDY SMART ACTION
            </span>

            <h3>Recommended next step</h3>

            <p>
                ${escapeHTML(getRecommendedAction(lead))}
            </p>

            <div class="smart-status-control">

                <label for="smartLeadStatus">
                    Update customer status
                </label>

                <select id="smartLeadStatus">
                    ${options}
                </select>

                <button id="saveLeadStatus"
                        class="dashboard-button">
                    Save status
                </button>

            </div>

            <div class="smart-followup-actions">

                <button id="copyFollowup"
                        class="dashboard-button"
                        ${lead.ai_followup ? "" : "disabled"}>
                    Copy follow-up
                </button>

                <button id="generateFollowup"
                        class="dashboard-button"
                        ${followupDisabled ? "disabled" : ""}>

                    ${lead.ai_followup
                        ? "Regenerate AI message"
                        : "Generate AI message"}

                </button>

            </div>

            <p id="smartActionFeedback" role="status"></p>

        </section>
    `);

    $("saveLeadStatus").addEventListener(
        "click", saveLeadStatus
    );

    $("generateFollowup").addEventListener(
        "click", regenerateFollowup
    );

    $("copyFollowup").addEventListener(
        "click", async () => {

            try {

                await navigator.clipboard.writeText(
                    lead.ai_followup
                );

                $("smartActionFeedback").textContent =
                    "Follow-up copied successfully.";

            } catch {

                $("smartActionFeedback").textContent =
                    "Unable to copy. Please select the message manually.";
            }
        }
    );
}


// ============================================
// SECURE ADMIN API REQUEST
// ============================================

async function adminRequest(url, method, body) {

    const csrfToken = document.querySelector(
        'meta[name="csrf-token"]'
    ).content;

    const response = await fetch(url, {

        method: method,

        credentials: "same-origin",

        headers: {
            "Content-Type": "application/json",
            "X-CSRF-Token": csrfToken
        },

        body: JSON.stringify(body || {})
    });

    if (response.status === 401) {

        window.location.href = "/admin/login";

        throw new Error("Session expired.");
    }

    const result = await response.json();

    if (!response.ok || !result.success) {

        throw new Error(
            result.message || "Request failed."
        );
    }

    return result;
}


// ============================================
// REFRESH DASHBOARD AND CURRENT LEAD
// ============================================

async function refreshActiveLead(leadId, message) {

    await loadDashboard();

    if (
        !$("leadModal").open
        || activeLeadId !== leadId
    ) {
        return;
    }

    const lead = dashboardData?.leads.find(
        item => item.id === leadId
    );

    if (!lead) {

        $("leadModal").close();
        return;
    }

    // Preserve the current lead even if its new
    // status no longer matches the table filter.

    let index = filteredLeads.findIndex(
        item => item.id === leadId
    );

    if (index === -1) {

        $("leadModal").close();

        $("dashboardStatus").textContent = message;

        return;
    }

    showLead(index);

    $("smartActionFeedback").textContent = message;
}


// ============================================
// SAVE CUSTOMER STATUS
// ============================================

async function saveLeadStatus() {

    const leadId = activeLeadId;
    const button = $("saveLeadStatus");
    const newStatus = $("smartLeadStatus").value;

    button.disabled = true;
    $("generateFollowup").disabled = true;

    $("smartActionFeedback").textContent =
        "Updating customer status...";

    try {

        const result = await adminRequest(

            `/api/admin/leads/${leadId}/status`,

            "PATCH",

            { status: newStatus }
        );

        await refreshActiveLead(
            leadId,
            result.message
        );

    } catch (error) {

        if (
            activeLeadId === leadId
            && $("leadModal").open
        ) {

            $("smartActionFeedback").textContent =
                error.message;
        }

    } finally {

        button.disabled = false;

        if (
            activeLeadId === leadId
            && button.isConnected
        ) {

            const lead = dashboardData.leads.find(
                item => item.id === leadId
            );

            $("generateFollowup").disabled =
                ["Converted", "Closed"].includes(
                    lead?.status
                );
        }
    }
}


// ============================================
// GENERATE PERSONALISED AI FOLLOW-UP
// ============================================

async function regenerateFollowup() {

    const leadId = activeLeadId;

    const button = $("generateFollowup");
    const saveButton = $("saveLeadStatus");

    button.disabled = true;
    saveButton.disabled = true;

    $("smartActionFeedback").textContent =
        "CourseBuddy AI is preparing your message...";

    try {

        const result = await adminRequest(

            `/api/admin/leads/${leadId}/followup`,

            "POST",

            {}
        );

        await refreshActiveLead(
            leadId,
            result.message
        );

    } catch (error) {

        if (
            activeLeadId === leadId
            && $("leadModal").open
        ) {

            $("smartActionFeedback").textContent =
                error.message;
        }

    } finally {

        button.disabled = false;
        saveButton.disabled = false;
    }
}

