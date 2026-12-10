import React, { useState } from "react";
import { MessageSquare, Mail } from "lucide-react";
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from "recharts";
import { 
  isDelayed, 
  isActionableDelay, 
  isStaleShipment, 
  getDelayDays 
} from "../utils/delayHelpers";

// Shadcn UI components
import { Button } from "./ui/button";
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from "./ui/card";
import { Input } from "./ui/input";
import { Badge } from "./ui/badge";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from "./ui/dialog";

// Escalation Risk based purely on delay days
const getEscalationRisk = (order) => {
  const delayDays = getDelayDays(order);
  if (delayDays > 10) return "Critical";
  if (delayDays > 7) return "High";
  if (delayDays > 3) return "Medium";
  return "Low";
};

export default function CRMActionCenter({ 
  orders = [], 
  crmLogs = {}, 
  onAddLog,
  search: propsSearch,
  setSearch: propsSetSearch,
  selectedExec: propsSelectedExec,
  setSelectedExec: propsSetSelectedExec,
  selectedCourier: propsSelectedCourier,
  setSelectedCourier: propsSetSelectedCourier,
  severityFilter: propsSeverityFilter,
  setSeverityFilter: propsSetSeverityFilter,
  valueFilter: propsValueFilter,
  setValueFilter: propsSetValueFilter,
  delayCategory: propsDelayCategory,
  setDelayCategory: propsSetDelayCategory,
  activeTab = "outreach", // "outreach" | "delays" | "churn"
  ratingFilter: propsRatingFilter,
  setRatingFilter: propsSetRatingFilter,
  riskFilter: propsRiskFilter,
  setRiskFilter: propsSetRiskFilter,
  sortBy: propsSortBy,
  setSortBy: propsSetSortBy
}) {
  // Local state fallbacks if props are not passed
  const [localSearch, setLocalSearch] = useState("");
  const [localSelectedExec, setLocalSelectedExec] = useState("");
  const [localSelectedCourier, setLocalSelectedCourier] = useState("");
  const [localSeverityFilter, setLocalSeverityFilter] = useState("all");
  const [localValueFilter, setLocalValueFilter] = useState("all");
  const [localDelayCategory, setLocalDelayCategory] = useState("actionable");
  const [localRatingFilter, setLocalRatingFilter] = useState("all");
  const [localRiskFilter, setLocalRiskFilter] = useState("all");
  const [localSortBy, setLocalSortBy] = useState("risk-desc");

  // Local outreach filter for the "Customer Outreach" sub-tab (All, Requires Outreach, Followed Up)
  const [outreachStatusTab, setOutreachStatusTab] = useState("all"); // "all" | "requires" | "followed"

  // Churn Risk sub-tab: Currently selected order for suggestion details
  const [selectedRiskOrderId, setSelectedRiskOrderId] = useState("");

  const search = propsSearch !== undefined ? propsSearch : localSearch;
  const setSearch = propsSetSearch !== undefined ? propsSetSearch : setLocalSearch;

  const selectedExec = propsSelectedExec !== undefined ? propsSelectedExec : localSelectedExec;
  const setSelectedExec = propsSetSelectedExec !== undefined ? propsSetSelectedExec : setLocalSelectedExec;

  const selectedCourier = propsSelectedCourier !== undefined ? propsSelectedCourier : localSelectedCourier;
  const setSelectedCourier = propsSetSelectedCourier !== undefined ? propsSetSelectedCourier : setLocalSelectedCourier;

  const severityFilter = propsSeverityFilter !== undefined ? propsSeverityFilter : localSeverityFilter;
  const setSeverityFilter = propsSetSeverityFilter !== undefined ? propsSetSeverityFilter : setLocalSeverityFilter;

  const valueFilter = propsValueFilter !== undefined ? propsValueFilter : localValueFilter;
  const setValueFilter = propsSetValueFilter !== undefined ? propsSetValueFilter : setLocalValueFilter;

  const delayCategory = propsDelayCategory !== undefined ? propsDelayCategory : localDelayCategory;
  const setDelayCategory = propsSetDelayCategory !== undefined ? propsSetDelayCategory : setLocalDelayCategory;

  const ratingFilter = propsRatingFilter !== undefined ? propsRatingFilter : localRatingFilter;
  const setRatingFilter = propsSetRatingFilter !== undefined ? propsSetRatingFilter : setLocalRatingFilter;

  const riskFilter = propsRiskFilter !== undefined ? propsRiskFilter : localRiskFilter;
  const setRiskFilter = propsSetRiskFilter !== undefined ? propsSetRiskFilter : setLocalRiskFilter;

  const sortBy = propsSortBy !== undefined ? propsSortBy : localSortBy;
  const setSortBy = propsSetSortBy !== undefined ? propsSetSortBy : setLocalSortBy;

  // Modal State
  const [selectedOrder, setSelectedOrder] = useState(null);
  const [noteText, setNoteText] = useState("");
  const [actionType, setActionType] = useState("Customer Outreach");
  const [showEmailTemplate, setShowEmailTemplate] = useState(false);
  const [selectedChannel, setSelectedChannel] = useState("Email");
  const [customerResponse, setCustomerResponse] = useState("No Reply");
  const [showAllOutreach, setShowAllOutreach] = useState(false);
  const [showAllDelays, setShowAllDelays] = useState(false);

  const getLatestCustomerResponse = (orderId) => {
    const logs = crmLogs[orderId] || [];
    const logWithResponse = logs.find(l => l.customerResponse);
    return logWithResponse ? logWithResponse.customerResponse : "Pending Response";
  };

  const getResponseBadgeClass = (response) => {
    switch (response) {
      case "Accepted Coupon": return "badge-green";
      case "Wants Callback": return "badge-blue";
      case "Requested Refund": return "badge-amber";
      case "Escalated Complaint": return "badge-red";
      case "No Reply": return "badge-secondary";
      default: return "badge-secondary";
    }
  };


  // Extract unique Sales Executives and Couriers for filters
  const salesExecutives = Array.from(new Set(orders.map(o => o.SalesExecutive?.trim()).filter(Boolean)));
  const couriers = Array.from(new Set(orders.map(o => o.Courier?.trim()).filter(Boolean)));

  // Filter base orders based on delay category
  const getBaseOrders = () => {
    if (search && search.trim() !== "") {
      const cleanSearch = search.trim().toLowerCase();
      const hasSpecificOrder = orders.some(o => o.OrderID?.toLowerCase() === cleanSearch);
      if (hasSpecificOrder) {
        return orders;
      }
    }

    if (activeTab === "delays") {
      if (delayCategory === "actionable") return orders.filter(isActionableDelay);
      if (delayCategory === "stale") return orders.filter(isStaleShipment);
      if (delayCategory === "predictive") return orders.filter(o => !isDelayed(o) && o.Status !== "Delivered" && (o.SlaBreachProbability || 0) > 70);
      return orders.filter(isDelayed);
    }
    // Churn and Outreach focus primarily on active actionable delays
    return orders.filter(isActionableDelay);
  };

  const baseOrders = getBaseOrders();

  // Apply filters
  const filteredOrders = baseOrders.filter(order => {
    if (search && order.OrderID?.toLowerCase() === search.trim().toLowerCase()) {
      return true;
    }

    const delayDays = getDelayDays(order);
    const orderValue = Number(order.OrderValue || 0);
    const logs = crmLogs[order.OrderID] || [];
    const risk = getEscalationRisk(order);

    const matchesSearch = 
      order.OrderID?.toLowerCase().includes(search.toLowerCase()) ||
      order.Customer?.toLowerCase().includes(search.toLowerCase());

    const matchesExec = selectedExec === "" || order.SalesExecutive === selectedExec;
    const matchesCourier = selectedCourier === "" || order.Courier === selectedCourier;

    const matchesSeverity = 
      severityFilter === "all" ||
      (severityFilter === "critical" && delayDays > 5) ||
      (severityFilter === "warning" && delayDays <= 5);

    const matchesValue =
      valueFilter === "all" ||
      (valueFilter === "high" && orderValue > 50000) ||
      (valueFilter === "regular" && orderValue <= 50000);

    const matchesRisk =
      riskFilter === "all" ||
      riskFilter.toLowerCase() === risk.toLowerCase();

    // Specific filters based on active tab view
    if (activeTab === "outreach") {
      const hasLogs = logs.length > 0;
      if (outreachStatusTab === "requires" && hasLogs) return false;
      if (outreachStatusTab === "followed" && !hasLogs) return false;
      if (outreachStatusTab === "critical" && risk !== "Critical") return false;
    }

    return matchesSearch && matchesExec && matchesCourier && matchesSeverity && matchesValue && matchesRisk;
  });

  const getRiskWeight = (risk) => {
    switch (risk) {
      case "Critical": return 4;
      case "High": return 3;
      case "Medium": return 2;
      case "Low": return 1;
      default: return 0;
    }
  };

  const sortedFilteredOrders = [...filteredOrders].sort((a, b) => {
    if (sortBy === "risk-desc") {
      return getRiskWeight(getEscalationRisk(b)) - getRiskWeight(getEscalationRisk(a));
    }
    if (sortBy === "delay-desc") {
      return getDelayDays(b) - getDelayDays(a);
    }
    if (sortBy === "value-desc") {
      return (Number(b.OrderValue || 0)) - (Number(a.OrderValue || 0));
    }
    return 0;
  });

  const handleOpenOutreach = (order) => {
    setSelectedOrder(order);
    setNoteText("");
    setActionType("Customer Outreach");
    setShowEmailTemplate(false);
    setSelectedChannel("Email");
    setCustomerResponse("No Reply");
  };

  const handleAddNoteSubmit = (e) => {
    e.preventDefault();
    if (!noteText.trim()) return;
    onAddLog(selectedOrder.OrderID, actionType, noteText, "Account Manager", customerResponse);
    setNoteText("");
  };

  const triggerOutreach = (text) => {
    onAddLog(selectedOrder.OrderID, `[${selectedChannel}] Outreach Sent`, text, "Sales Operations (AI)", "No Reply");
    setShowEmailTemplate(false);
  };


  const getInitials = (name) => {
    if (!name) return "?";
    return name
      .split(" ")
      .map(word => word[0])
      .join("")
      .toUpperCase();
  };

  const getOutreachTemplateText = () => {
    if (!selectedOrder) return "";
    
    if (selectedChannel === "WhatsApp") {
      return `Hi ${selectedOrder.Customer}, DispatchIQ here! 🚚 We noticed a slight delay with your order #${selectedOrder.OrderID} (${selectedOrder.Product}). Our team is actively working with ${selectedOrder.Courier} to expedite it. Apologies for the inconvenience! Let us know if you have questions.`;
    }
    
    if (selectedChannel === "SMS") {
      return `DispatchIQ Update: Order #${selectedOrder.OrderID} is delayed. We are coordinating with ${selectedOrder.Courier} to speed up delivery. Sorry for the wait!`;
    }

    return `Subject: SLA Delay Apology - Order #${selectedOrder.OrderID}

Dear ${selectedOrder.Customer},

We sincerely apologize for the delay in delivering your package containing ${selectedOrder.Product}. We understand this is frustrating and are working with our courier ${selectedOrder.Courier} to expedite the transit.

We value your business and would like to extend our sincerest apologies.

Warm regards,
Customer Operations Manager`;
  };

  const renderEscalationRisk = (order) => {
    const risk = getEscalationRisk(order);
    const emoji = risk === "Critical" ? "🔴" : risk === "High" ? "🟠" : risk === "Medium" ? "🟡" : "🟢";
    const color = risk === "Critical" ? "var(--accent-red)" : risk === "High" ? "var(--accent-amber)" : risk === "Medium" ? "#eab308" : "var(--accent-green)";
    return (
      <span style={{ fontSize: "0.82rem", fontWeight: "600", color }}>
        {emoji} {risk}
      </span>
    );
  };

  const renderRiskBadge = (risk) => {
    let badgeClass = "badge-blue";
    if (risk === "Critical") badgeClass = "badge-red";
    else if (risk === "High") badgeClass = "badge-amber";
    else if (risk === "Medium") badgeClass = "badge-purple";
    return (
      <span className={`badge ${badgeClass}`} style={{ fontWeight: "700", textTransform: "uppercase", fontSize: "0.65rem", letterSpacing: "0.05em", padding: "4px 8px" }}>
        {risk}
      </span>
    );
  };

  const getSmartSuggestion = (order) => {
    if (!order) return null;
    const risk = getEscalationRisk(order);

    if (risk === "Critical") {
      return {
        title: "⚠️ CRITICAL ESCALATION ALERT",
        text: "Required Actions:\n• Call customer immediately\n• Escalate courier\n• Issue retention coupon",
        bg: "rgba(239, 68, 68, 0.08)",
        border: "1px solid rgba(239, 68, 68, 0.25)",
        color: "var(--accent-red)",
        badge: "Escalate Immediately"
      };
    } else if (risk === "High") {
      return {
        title: "⚡ HIGH RISK WARNING",
        text: "Required Actions:\n• Call customer\n• Assign executive",
        bg: "rgba(245, 158, 11, 0.08)",
        border: "1px solid rgba(245, 158, 11, 0.25)",
        color: "var(--accent-amber)",
        badge: "Priority Outreach"
      };
    } else if (risk === "Medium") {
      return {
        title: "ℹ️ MODERATE RISK",
        text: "Required Actions:\n• Send update email\n• Monitor tracking",
        bg: "rgba(139, 92, 246, 0.08)",
        border: "1px solid rgba(139, 92, 246, 0.25)",
        color: "var(--accent-purple)",
        badge: "Routine Follow-up"
      };
    } else {
      return {
        title: "✅ LOW RISK",
        text: "Required Actions:\n• No action required",
        bg: "rgba(16, 185, 129, 0.05)",
        border: "1px solid rgba(16, 185, 129, 0.2)",
        color: "var(--accent-green)",
        badge: "Standard Monitor"
      };
    }
  };

  // Determine current suggestion order for Churn Risk tab
  const currentRiskOrder = sortedFilteredOrders.find(o => o.OrderID === selectedRiskOrderId) || sortedFilteredOrders[0];

  return (
    <div id="crm-action-center" className="panel" style={{ marginTop: "0px", padding: "20px" }}>
      
      {/* ==========================================
          CUSTOMER OUTREACH TAB
          ========================================== */}
      {activeTab === "outreach" && (
        <div style={{ display: "flex", flexDirection: "column", gap: "15px", animation: "fadeIn 0.3s ease-out" }}>
          <div>
            <h2 style={{ margin: 0, border: "none", padding: 0 }}>📞 Customer Outreach Logs</h2>
            <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem", margin: "5px 0 15px 0" }}>
              Audit logged follow-ups, standard apologizing procedures, and log customer communication notes.
            </p>
          </div>

          {/* Sub-Filters / Sub-Tabs inside Outreach */}
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "10px", background: "rgba(30,41,59,0.2)", padding: "10px 15px", borderRadius: "10px", border: "1px solid var(--border-color)" }}>
            <div style={{ display: "flex", gap: "6px" }}>
              <button 
                className={`btn btn-small ${outreachStatusTab === "all" ? "" : "btn-secondary"}`}
                onClick={() => setOutreachStatusTab("all")}
                style={{ padding: "5px 10px", fontSize: "0.8rem" }}
              >
                All Actionable ({baseOrders.length})
              </button>
              <button 
                className={`btn btn-small ${outreachStatusTab === "requires" ? "" : "btn-secondary"}`}
                onClick={() => setOutreachStatusTab("requires")}
                style={{ padding: "5px 10px", fontSize: "0.8rem" }}
              >
                Requires Outreach ({baseOrders.filter(o => !(crmLogs[o.OrderID]?.length > 0)).length})
              </button>
              <button 
                className={`btn btn-small ${outreachStatusTab === "followed" ? "" : "btn-secondary"}`}
                onClick={() => setOutreachStatusTab("followed")}
                style={{ padding: "5px 10px", fontSize: "0.8rem" }}
              >
                Followed Up ({baseOrders.filter(o => crmLogs[o.OrderID]?.length > 0).length})
              </button>
              <button 
                className={`btn btn-small ${outreachStatusTab === "critical" ? "" : "btn-secondary"}`}
                onClick={() => setOutreachStatusTab("critical")}
                style={{ padding: "5px 10px", fontSize: "0.8rem" }}
              >
                Critical Risk ({baseOrders.filter(o => getEscalationRisk(o) === "Critical").length})
              </button>
            </div>

            {/* Inline Quick Search */}
            <input 
              type="text"
              placeholder="Quick search Customer or Order ID..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              style={{ padding: "5px 10px", fontSize: "0.8rem", width: "220px", margin: 0, borderRadius: "6px" }}
            />
          </div>

          {/* Filter dropdowns */}
          <div className="form-group" style={{ gap: "10px", marginBottom: "10px", marginTop: "5px" }}>
            <select value={selectedExec} onChange={(e) => setSelectedExec(e.target.value)} style={{ padding: "6px 10px", fontSize: "0.82rem" }}>
              <option value="">All Sales Executives</option>
              {salesExecutives.map(exec => (
                <option key={exec} value={exec}>{exec}</option>
              ))}
            </select>

            <select value={riskFilter} onChange={(e) => setRiskFilter(e.target.value)} style={{ padding: "6px 10px", fontSize: "0.82rem" }}>
              <option value="all">All Risk Levels</option>
              <option value="Critical">Critical Risk</option>
              <option value="High">High Risk</option>
              <option value="Medium">Medium Risk</option>
              <option value="Low">Low Risk</option>
            </select>

            <select value={sortBy} onChange={(e) => setSortBy(e.target.value)} style={{ padding: "6px 10px", fontSize: "0.82rem", border: "1px solid var(--accent-purple)" }}>
              <option value="risk-desc">Sort By: Escalation Risk</option>
              <option value="delay-desc">Sort By: Delay Severity</option>
              <option value="value-desc">Sort By: Order Value (Highest)</option>
            </select>
          </div>

          {/* Table */}
          {sortedFilteredOrders.length === 0 ? (
            <div style={{ textAlign: "center", padding: "40px", backgroundColor: "rgba(255,255,255,0.01)", borderRadius: "12px", border: "1px dashed var(--border-color)" }}>
              <p style={{ color: "var(--text-secondary)", fontSize: "0.9rem" }}>No outreach records match the filters.</p>
            </div>
          ) : (
            <>
            <div className="table-wrapper">
              <table style={{ width: "100%", fontSize: "0.92rem" }}>
                <thead>
                  <tr>
                    <th>Order ID</th>
                    <th>Customer Name</th>
                    <th>Escalation Risk</th>
                    <th>Product</th>
                    <th>Expected Date</th>
                    <th>Delay SLA</th>
                    <th style={{ textAlign: "right" }}>Value</th>
                    <th>Response</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {(showAllOutreach ? sortedFilteredOrders : sortedFilteredOrders.slice(0, 10)).map(order => {
                    const delay = getDelayDays(order);
                    const val = Number(order.OrderValue || 0);
                    const logs = crmLogs[order.OrderID] || [];
                    const latestResponse = getLatestCustomerResponse(order.OrderID);

                    const isHighlighted = search && (
                      order.OrderID.toLowerCase() === search.toLowerCase() ||
                      order.Customer.toLowerCase() === search.toLowerCase()
                    );
                    const highlightClass = isHighlighted ? "highlight-pulse-amber" : "";

                    return (
                      <tr key={order.OrderID} className={highlightClass}>
                        <td style={{ fontWeight: "700", color: "var(--accent-blue)" }}>{order.OrderID}</td>
                        <td style={{ fontWeight: "600" }}>{order.Customer}</td>
                        <td>{renderEscalationRisk(order)}</td>
                        <td>{order.Product}</td>
                        <td>{order.ExpectedDeliveryDate}</td>
                        <td>
                          <span className={`badge ${delay > 5 ? "badge-red" : "badge-amber"}`}>
                            {delay} Days Late
                          </span>
                        </td>
                        <td style={{ textAlign: "right", fontWeight: "600" }}>₹{val.toLocaleString()}</td>
                        <td>
                          <span className={`badge ${getResponseBadgeClass(latestResponse)}`} style={{ fontSize: "0.72rem" }}>
                            {latestResponse}
                          </span>
                        </td>
                        <td>
                          {logs.length > 0 ? (
                            <span className="badge badge-green" style={{ display: "inline-flex", gap: "4px", alignItems: "center" }}>
                              ✓ {logs.length} Logged
                            </span>
                          ) : (
                            <span className="badge badge-blue" style={{ opacity: 0.6 }}>Requires Action</span>
                          )}
                        </td>
                        <td>
                          <button 
                            className="btn btn-small"
                            onClick={() => handleOpenOutreach(order)}
                            style={{ padding: "4px 8px", fontSize: "0.78rem" }}
                          >
                            Manage
                          </button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            {sortedFilteredOrders.length > 10 && (
              <button className="view-all-btn" onClick={() => setShowAllOutreach(p => !p)}>
                {showAllOutreach ? <><span>▲</span> Show Top 10 Only</> : <><span>▼</span> View All {sortedFilteredOrders.length} Records</>}
              </button>
            )}
            </>
          )}
        </div>
      )}

      {/* ==========================================
          DELAY RECORDS TAB
          ========================================== */}
      {activeTab === "delays" && (
        <div style={{ display: "flex", flexDirection: "column", gap: "15px", animation: "fadeIn 0.3s ease-out" }}>
          <div>
            <h2 style={{ margin: 0, border: "none", padding: 0 }}>📦 Transit Delay Audit Records</h2>
            <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem", margin: "5px 0 15px 0" }}>
              Comprehensive log auditing transit times, expected dates, and active SLA breaches.
            </p>
          </div>

          {/* Filters */}
          <div className="form-group" style={{ gap: "10px", marginBottom: "10px" }}>
            <input 
              type="text"
              placeholder="Search Order ID or Customer..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              style={{ flex: "1 1 200px", padding: "6px 10px", fontSize: "0.82rem", margin: 0 }}
            />

            <select value={delayCategory} onChange={(e) => setDelayCategory(e.target.value)} style={{ padding: "6px 10px", fontSize: "0.82rem" }}>
              <option value="actionable">Active Actionable Delays (≤ 14 days)</option>
              <option value="stale">Stale Delayed Shipments (&gt; 14 days)</option>
              <option value="predictive">High Risk Predictions (Not Delayed)</option>
              <option value="all">All Delayed Shipments</option>
            </select>

            <select value={selectedCourier} onChange={(e) => setSelectedCourier(e.target.value)} style={{ padding: "6px 10px", fontSize: "0.82rem" }}>
              <option value="">All Couriers</option>
              {couriers.map(cour => (
                <option key={cour} value={cour}>{cour}</option>
              ))}
            </select>

            <select value={severityFilter} onChange={(e) => setSeverityFilter(e.target.value)} style={{ padding: "6px 10px", fontSize: "0.82rem" }}>
              <option value="all">All Delay Severities</option>
              <option value="critical">Critical (&gt; 5 days)</option>
              <option value="warning">Warning (1-5 days)</option>
            </select>

            <select value={valueFilter} onChange={(e) => setValueFilter(e.target.value)} style={{ padding: "6px 10px", fontSize: "0.82rem" }}>
              <option value="all">All Order Values</option>
              <option value="high">High Value (&gt; ₹50,000)</option>
              <option value="regular">Regular (≤ ₹50,000)</option>
            </select>
          </div>

          {/* Table */}
          {sortedFilteredOrders.length === 0 ? (
            <div style={{ textAlign: "center", padding: "40px", backgroundColor: "rgba(255,255,255,0.01)", borderRadius: "12px", border: "1px dashed var(--border-color)" }}>
              <p style={{ color: "var(--text-secondary)", fontSize: "0.9rem" }}>No delay records match the filters.</p>
            </div>
          ) : (
            <>
            <div className="table-wrapper">
              <table style={{ width: "100%", fontSize: "0.92rem" }}>
                <thead>
                  <tr>
                    <th>Order ID</th>
                    <th>Customer</th>
                    <th>Courier</th>
                    <th>Expected Date</th>
                    <th>Risk Forecast</th>
                    <th style={{ textAlign: "right" }}>Value</th>
                    <th>Status</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {(showAllDelays ? sortedFilteredOrders : sortedFilteredOrders.slice(0, 10)).map(order => {
                    const delay = getDelayDays(order);
                    const val = Number(order.OrderValue || 0);

                    const isHighlighted = search && (
                      order.OrderID.toLowerCase() === search.toLowerCase() ||
                      order.Customer.toLowerCase() === search.toLowerCase()
                    );
                    const highlightClass = isHighlighted ? "highlight-pulse-amber" : "";

                    return (
                      <tr key={order.OrderID} className={highlightClass}>
                        <td style={{ fontWeight: "700", color: "var(--accent-blue)" }}>{order.OrderID}</td>
                        <td style={{ fontWeight: "600" }}>{order.Customer}</td>
                        <td>{order.Courier}</td>
                        <td>{order.ExpectedDeliveryDate}</td>
                        <td>
                          <div style={{ display: "flex", flexDirection: "column", gap: "4px" }}>
                            <span className={`badge ${delay > 5 ? "badge-red" : delay > 0 ? "badge-amber" : "badge-secondary"}`} style={{ alignSelf: "flex-start" }}>
                              {delay > 0 ? `${delay} Days Late` : "On Schedule"}
                            </span>
                            <span style={{ fontSize: "0.75rem", color: "var(--text-secondary)", display: "flex", alignItems: "center", gap: "4px", fontWeight: "600" }}>
                              <span style={{ 
                                display: "inline-block", 
                                width: "6px", height: "6px", 
                                borderRadius: "50%", 
                                backgroundColor: order.SlaBreachProbability > 80 ? "#ef4444" : order.SlaBreachProbability > 50 ? "#f59e0b" : "#3b82f6" 
                              }}></span>
                              {order.SlaBreachProbability || 0}% Breach Risk
                            </span>
                          </div>
                        </td>
                        <td style={{ textAlign: "right", fontWeight: "600" }}>₹{val.toLocaleString()}</td>
                        <td>
                          <span className={`badge badge-${order.Status?.toLowerCase() === "delivered" ? "green" : order.Status?.toLowerCase() === "in transit" ? "blue" : "purple"}`}>
                            {order.Status}
                          </span>
                        </td>
                        <td>
                          <button 
                            className="btn btn-secondary btn-small"
                            onClick={() => handleOpenOutreach(order)}
                            style={{ padding: "4px 8px", fontSize: "0.78rem" }}
                          >
                            Logs
                          </button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
            {sortedFilteredOrders.length > 10 && (
              <button className="view-all-btn" onClick={() => setShowAllDelays(p => !p)}>
                {showAllDelays ? <><span>▲</span> Show Top 10 Only</> : <><span>▼</span> View All {sortedFilteredOrders.length} Delay Records</>}
              </button>
            )}
            </>
          )}
        </div>
      )}

      {/* ==========================================
          CHURN RISK TAB
          ========================================== */}
      {activeTab === "churn" && (
        <div style={{ display: "flex", flexDirection: "column", gap: "15px", animation: "fadeIn 0.3s ease-out" }}>
          <div>
            <h2 style={{ margin: 0, border: "none", padding: 0 }}>⚠️ Escalation Risk & Retention Desk</h2>
            <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem", margin: "5px 0 15px 0" }}>
              Audit accounts at risk of churning due to poor customer ratings or extreme transit SLA breaches.
            </p>
          </div>

          {/* Quick Filters */}
          <div className="form-group" style={{ gap: "10px", marginBottom: "10px" }}>
            <input 
              type="text"
              placeholder="Search Customer or Order..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              style={{ flex: "1 1 200px", padding: "6px 10px", fontSize: "0.82rem", margin: 0 }}
            />

            <select value={riskFilter} onChange={(e) => setRiskFilter(e.target.value)} style={{ padding: "6px 10px", fontSize: "0.82rem" }}>
              <option value="all">All Escalation Risks</option>
              <option value="Critical">Critical Risk</option>
              <option value="High">High Risk</option>
              <option value="Medium">Medium Risk</option>
              <option value="Low">Low Risk</option>
            </select>

            <select value={valueFilter} onChange={(e) => setValueFilter(e.target.value)} style={{ padding: "6px 10px", fontSize: "0.82rem" }}>
              <option value="all">All Values</option>
              <option value="high">High Value (&gt; ₹50,000)</option>
              <option value="regular">Regular (≤ ₹50,000)</option>
            </select>
          </div>

          {/* Split Pane: Risk List on Left, Suggestions on Right */}
          {sortedFilteredOrders.length === 0 ? (
            <div style={{ textAlign: "center", padding: "40px", backgroundColor: "rgba(255,255,255,0.01)", borderRadius: "12px", border: "1px dashed var(--border-color)" }}>
              <p style={{ color: "var(--text-secondary)", fontSize: "0.9rem" }}>No churn risk records match the filters.</p>
            </div>
          ) : (
            <div style={{ display: "grid", gridTemplateColumns: "1.1fr 0.9fr", gap: "20px", alignItems: "start" }}>
              
              {/* Left Column: Risk Table */}
              <div className="table-wrapper">
                <table style={{ width: "100%", fontSize: "0.9rem" }}>
                  <thead>
                    <tr>
                      <th>Order ID</th>
                      <th>Customer Name</th>
                      <th>Risk Level</th>
                      <th>Delay</th>
                      <th style={{ textAlign: "right" }}>Value</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                   {(showAllOutreach ? sortedFilteredOrders : sortedFilteredOrders.slice(0, 10)).map(order => {
                      const delay = getDelayDays(order);
                      const val = Number(order.OrderValue || 0);
                      const risk = getEscalationRisk(order);
                      const isSelected = currentRiskOrder && currentRiskOrder.OrderID === order.OrderID;

                      return (
                        <tr 
                          key={order.OrderID} 
                          onClick={() => setSelectedRiskOrderId(order.OrderID)}
                          style={{ 
                            cursor: "pointer", 
                            backgroundColor: isSelected ? "rgba(139, 92, 246, 0.08)" : "transparent"
                          }}
                        >
                          <td style={{ fontWeight: "700", color: "var(--accent-blue)" }}>{order.OrderID}</td>
                          <td style={{ fontWeight: "600" }}>{order.Customer}</td>

                          <td>{renderRiskBadge(risk)}</td>
                          <td style={{ color: "var(--accent-red)" }}>{delay}d</td>
                          <td style={{ textAlign: "right" }}>₹{val.toLocaleString()}</td>
                          <td>
                            <button 
                              className="btn btn-small btn-secondary"
                              onClick={(e) => {
                                e.stopPropagation();
                                setSelectedRiskOrderId(order.OrderID);
                              }}
                              style={{ padding: "2px 6px", fontSize: "0.72rem" }}
                            >
                              Select
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>

              {/* Right Column: AI Smart Suggestions Detail Panel */}
              {currentRiskOrder ? (
                <div style={{ 
                  background: "var(--bg-secondary)", 
                  border: "1px solid var(--border-color)", 
                  borderRadius: "14px", 
                  padding: "20px",
                  display: "flex",
                  flexDirection: "column",
                  gap: "15px"
                }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span style={{ fontSize: "0.95rem", fontWeight: "700", color: "var(--text-primary)" }}>
                      AI Retention Analysis
                    </span>
                    <span className="badge badge-purple" style={{ padding: "4px 8px", fontSize: "0.7rem" }}>
                      Order #{currentRiskOrder.OrderID}
                    </span>
                  </div>

                  <div style={{ background: "var(--bg-tertiary)", padding: "12px 16px", borderRadius: "10px", border: "1px solid var(--border-color)" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "6px", fontSize: "0.82rem" }}>
                      <span style={{ color: "var(--text-secondary)" }}>Customer Name:</span>
                      <span style={{ fontWeight: "600" }}>{currentRiskOrder.Customer}</span>
                    </div>
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "6px", fontSize: "0.82rem" }}>
                      <span style={{ color: "var(--text-secondary)" }}>Escalation Risk:</span>
                      <span>{renderEscalationRisk(currentRiskOrder)}</span>
                    </div>
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: "6px", fontSize: "0.82rem" }}>
                      <span style={{ color: "var(--text-secondary)" }}>SLA Delay Duration:</span>
                      <span style={{ color: "var(--accent-red)", fontWeight: "600" }}>{getDelayDays(currentRiskOrder)} Days Late</span>
                    </div>
                    <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.82rem" }}>
                      <span style={{ color: "var(--text-secondary)" }}>Order value:</span>
                      <span style={{ fontWeight: "600" }}>₹{Number(currentRiskOrder.OrderValue).toLocaleString()}</span>
                    </div>
                  </div>

                  {(() => {
                    const sugg = getSmartSuggestion(currentRiskOrder);
                    return (
                      <div style={{ 
                        background: sugg.bg, 
                        border: sugg.border, 
                        borderRadius: "12px", 
                        padding: "16px",
                        color: "var(--text-primary)"
                      }}>
                        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "6px" }}>
                          <span style={{ fontSize: "0.82rem", fontWeight: "700", color: sugg.color }}>{sugg.title}</span>
                          <span className="badge" style={{ background: sugg.color, color: "#fff", fontSize: "0.62rem", padding: "2px 6px", textTransform: "uppercase", fontWeight: "700" }}>
                            {sugg.badge}
                          </span>
                        </div>
                        <p style={{ margin: 0, fontSize: "0.8rem", lineHeight: "1.4", color: "var(--text-secondary)" }}>
                          {sugg.text}
                        </p>
                      </div>
                    );
                  })()}

                  <button 
                    className="btn btn-small"
                    onClick={() => handleOpenOutreach(currentRiskOrder)}
                    style={{ alignSelf: "flex-end", display: "inline-flex", gap: "6px", alignItems: "center", padding: "6px 12px", fontSize: "0.82rem" }}
                  >
                    <MessageSquare size={12} strokeWidth={2.5} />
                    Open Outreach Desk
                  </button>
                </div>
              ) : (
                <div style={{ textAlign: "center", color: "var(--text-secondary)", padding: "20px" }}>
                  Select an order to view suggestion details.
                </div>
              )}

            </div>
          )}
        </div>
      )}

      {/* ==========================================
          OUTREACH LOGS MODAL (SHADCN DIALOG)
          ========================================== */}
      <Dialog open={!!selectedOrder} onOpenChange={(open) => { if (!open) setSelectedOrder(null); }}>
        <DialogContent className="max-w-[880px] bg-slate-900 border border-slate-800 text-slate-100 p-0 overflow-hidden">
          <DialogHeader className="p-6 pb-4 border-b border-slate-800 bg-slate-900/55">
            <DialogTitle className="flex items-center gap-2 text-lg font-semibold text-slate-100">
              <Badge variant="blue" className="px-2 py-0.5">{selectedOrder?.OrderID}</Badge>
              <span>Customer Outreach Desk</span>
            </DialogTitle>
            <DialogDescription className="text-sm text-slate-400">
              Audit logged follow-ups, standard apologizing procedures, and log customer communication notes.
            </DialogDescription>
          </DialogHeader>

          <div className="max-h-[65vh] overflow-y-auto p-6 grid grid-cols-1 md:grid-cols-[1fr_1.3fr] gap-6">
            {/* Left Column: Details */}
            <div className="flex flex-col gap-4">
              <div className="bg-slate-950/40 border border-slate-800 p-6 rounded-xl text-center flex flex-col items-center">
                <div className="w-14 h-14 rounded-full bg-gradient-to-tr from-blue-500 to-purple-600 text-white text-xl font-bold flex items-center justify-center mb-3">
                  {selectedOrder ? getInitials(selectedOrder.Customer) : ""}
                </div>
                <h4 className="font-semibold text-base text-slate-100">{selectedOrder?.Customer}</h4>
                <div className="flex justify-center my-2">
                  {selectedOrder && renderEscalationRisk(selectedOrder)}
                </div>
                <div className="mt-1">
                  {selectedOrder && renderRiskBadge(getEscalationRisk(selectedOrder))}
                </div>
              </div>

              <div className="bg-slate-950/20 border border-slate-800/80 p-5 rounded-xl flex flex-col gap-3 text-xs">
                <h5 className="uppercase text-[10px] font-bold text-slate-500 tracking-wider mb-1">Order Details</h5>
                <div className="flex justify-between border-b border-slate-800/40 pb-2">
                  <span className="text-slate-400">SKU Item:</span>
                  <span className="font-semibold text-slate-200">{selectedOrder?.Product} (x{selectedOrder?.Quantity})</span>
                </div>
                <div className="flex justify-between border-b border-slate-800/40 pb-2">
                  <span className="text-slate-400">Order Value:</span>
                  <span className="font-semibold text-slate-200">₹{selectedOrder ? Number(selectedOrder.OrderValue).toLocaleString() : ""}</span>
                </div>
                <div className="flex justify-between border-b border-slate-800/40 pb-2">
                  <span className="text-slate-400">Sales Executive:</span>
                  <span className="font-semibold text-slate-200">{selectedOrder?.SalesExecutive}</span>
                </div>
                <div className="flex justify-between border-b border-slate-800/40 pb-2">
                  <span className="text-slate-400">Courier:</span>
                  <span className="font-semibold text-slate-200">{selectedOrder?.Courier}</span>
                </div>
                <div className="flex justify-between border-b border-slate-800/40 pb-2">
                  <span className="text-slate-400">Expected Date:</span>
                  <span className="font-semibold text-slate-200">{selectedOrder?.ExpectedDeliveryDate}</span>
                </div>
                <div className="flex justify-between border-b border-slate-800/40 pb-2">
                  <span className="text-slate-400">Delay:</span>
                  <span className="font-semibold text-red-400">{selectedOrder ? getDelayDays(selectedOrder) : ""} Days</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-slate-400">Address:</span>
                  <span className="text-right text-slate-200 font-medium max-w-[150px] truncate" title={selectedOrder?.Address}>{selectedOrder?.Address} ({selectedOrder?.Region})</span>
                </div>
              </div>

              {/* Compensation Tracking */}
              <div className="bg-slate-950/20 border border-slate-800/80 p-5 rounded-xl flex flex-col gap-3 text-xs">
                <h5 className="uppercase text-[10px] font-bold text-slate-500 tracking-wider mb-1">Compensation Tracking</h5>
                <table className="w-full text-xs text-left">
                  <thead>
                    <tr className="border-b border-slate-800">
                      <th className="pb-2 text-slate-400 font-semibold">Compensation Type</th>
                      <th className="pb-2 text-slate-400 font-semibold text-right">Value</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/40">
                    <tr>
                      <td className="py-2 text-slate-300">Refund</td>
                      <td className="py-2 text-right font-semibold text-red-400">₹500</td>
                    </tr>
                    <tr>
                      <td className="py-2 text-slate-300">Coupon</td>
                      <td className="py-2 text-right font-semibold text-amber-400">₹1000</td>
                    </tr>
                    <tr>
                      <td className="py-2 text-slate-300">Free Shipping</td>
                      <td className="py-2 text-right font-semibold text-emerald-400">Yes</td>
                    </tr>
                  </tbody>
                </table>
                <div className="mt-2 p-3 bg-red-950/25 border border-red-900/30 rounded-lg flex justify-between items-center">
                  <div className="flex flex-col gap-0.5">
                    <span className="text-[9px] uppercase font-bold text-red-400/80 tracking-wider">Total Recovery Cost</span>
                    <span className="text-[9px] text-slate-500">Recovery Cost This Month</span>
                  </div>
                  <span className="text-base font-extrabold text-red-400">₹1.8L</span>
                </div>
              </div>
            </div>

            {/* Right Column: Logs */}
            <div className="flex flex-col gap-5">
              {selectedOrder && (() => {
                const sugg = getSmartSuggestion(selectedOrder);
                return (
                  <div className="border rounded-xl p-4 flex flex-col gap-2" style={{ backgroundColor: sugg.bg, borderColor: sugg.border }}>
                    <div className="flex justify-between items-center">
                      <span className="text-xs font-bold" style={{ color: sugg.color }}>{sugg.title}</span>
                      <Badge className="text-[9px] uppercase tracking-wide px-2 py-0.5 font-bold" style={{ backgroundColor: sugg.color, color: "#fff" }}>
                        {sugg.badge}
                      </Badge>
                    </div>
                    <p className="text-xs text-slate-400 leading-relaxed">{sugg.text}</p>
                  </div>
                );
              })()}

              {showEmailTemplate && (
                <div className="bg-slate-900/40 border border-slate-800 p-4 rounded-xl flex flex-col gap-3">
                  <div className="flex justify-between items-center flex-wrap gap-2">
                    <h4 className="text-xs font-semibold text-blue-400 flex items-center gap-1.5">
                      <Mail size={14} />
                      Omnichannel Customer Outreach
                    </h4>
                    <div className="flex gap-1.5">
                      {["Email", "SMS", "WhatsApp"].map(channel => (
                        <Button 
                          key={channel}
                          variant={selectedChannel === channel ? "default" : "outline"}
                          size="sm"
                          className="h-6 text-[10px] px-2.5 rounded-full"
                          onClick={() => setSelectedChannel(channel)}
                        >
                          {channel}
                        </Button>
                      ))}
                    </div>
                  </div>
                  <pre className="whitespace-pre-wrap text-[11px] bg-slate-950 p-3 rounded-lg border border-slate-800/80 text-slate-300 font-mono leading-relaxed max-h-[150px] overflow-y-auto">
                    {getOutreachTemplateText()}
                  </pre>
                  <div className="flex gap-2">
                    <Button size="sm" className="h-8 text-xs" onClick={() => triggerOutreach(getOutreachTemplateText())}>Send via {selectedChannel}</Button>
                    <Button size="sm" variant="outline" className="h-8 text-xs text-slate-400" onClick={() => setShowEmailTemplate(false)}>Cancel</Button>
                  </div>
                </div>
              )}

              {/* ========== INTERACTIVE AUDIT TRAIL ========== */}
              {selectedOrder && (() => {
                const delay = getDelayDays(selectedOrder);
                const status = (selectedOrder.Status || "").toLowerCase();
                const hasLogs = (crmLogs[selectedOrder.OrderID] || []).length > 0;
                const isDelivered = status === "delivered";
                const riskProbability = selectedOrder.SlaBreachProbability || 0;

                const steps = [
                  { label: "Transit Exception Detected", detail: riskProbability > 70 ? `High SLA Breach Probability (${riskProbability}%)` : "Package missed transit checkpoint", state: "completed", action: "View Ping" },
                  { label: delay > 0 ? "Order Delayed" : "Risk Monitored", detail: delay > 0 ? `${delay} days past SLA` : "Within SLA", state: delay > 0 ? "danger-step" : "completed", action: "View Carrier" },
                  { label: "Workflow Triggered", detail: "Automated retention & logistics escalation rule applied", state: delay > 0 || riskProbability > 70 ? "completed" : "pending", action: "View Rule" },
                  { label: "Ticket Created", detail: delay > 0 || riskProbability > 70 ? "Assigned to CRM Queue" : "Pending Breach", state: delay > 0 || riskProbability > 70 ? "completed" : "pending", action: "View Ticket" },
                  { label: hasLogs ? "Customer Contacted" : "Awaiting Outreach", detail: hasLogs ? "Retention interaction logged" : "Requires executive action", state: hasLogs ? "completed" : "active-step", action: hasLogs ? "Read Transcript" : "Draft Email" },
                  { label: isDelivered ? "Issue Resolved ✓" : "Resolution Pending", detail: isDelivered ? "Closed & Delivered" : "Awaiting final delivery scan", state: isDelivered ? "completed" : "pending", action: isDelivered ? "View CSAT" : "Expedite" }
                ];

                return (
                  <div className="bg-slate-950/20 border border-slate-800 p-4 rounded-xl flex flex-col gap-2">
                    <div className="flex justify-between items-center mb-1">
                      <h4 className="text-xs font-semibold text-slate-200 flex items-center gap-1.5">
                        <span>🔍</span>
                        Interactive Audit Trail
                      </h4>
                      <Badge variant="blue" className="text-[9px] font-bold px-1.5 py-0.5">Enterprise Compliance</Badge>
                    </div>
                    <p className="text-[10px] text-slate-500 leading-tight">Traceable operational history for issue resolution and SLA accountability.</p>
                    <div className="journey-timeline mt-2">
                      {steps.map((step, idx) => (
                        <div key={idx} className={`journey-step ${step.state}`} style={{ position: "relative" }}>
                          <div className="journey-step-label text-xs font-semibold text-slate-300">{step.label}</div>
                          <div className="journey-step-detail text-[10px] text-slate-500 mt-0.5">{step.detail}</div>
                          {step.action && step.state !== "pending" && (
                            <Button 
                              variant="secondary"
                              size="sm"
                              className="h-5 text-[9px] px-2 mt-2"
                              onClick={(e) => { e.stopPropagation(); alert(`Audit Log Action Triggered: ${step.action}`); }}
                            >
                              {step.action}
                            </Button>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                );
              })()}

              <div className="flex flex-col gap-2">
                <h4 className="text-xs font-semibold text-slate-200 flex items-center gap-1">
                  <span>📜</span> Contact Logs
                </h4>
                {selectedOrder && (crmLogs[selectedOrder.OrderID] || []).length === 0 ? (
                  <div className="p-6 text-center border border-dashed border-slate-800 rounded-xl text-slate-500 text-xs">
                    No prior outreach notes logged for this delay.
                  </div>
                ) : (
                  <div className="crm-logs-list max-h-[160px] overflow-y-auto space-y-2 pr-1">
                    {selectedOrder && (crmLogs[selectedOrder.OrderID] || []).map((log, index) => (
                      <div className="crm-log-item p-3 border-l-2 border-blue-500 bg-slate-950/40 rounded-r-lg text-xs" key={index}>
                        <div className="flex justify-between items-center mb-1">
                          <span className="font-semibold text-blue-400">{log.type}</span>
                          <span className="text-[10px] text-slate-500">{log.timestamp}</span>
                        </div>
                        <div className="text-slate-300 text-[11px] leading-relaxed">{log.text}</div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <form onSubmit={handleAddNoteSubmit} className="border-t border-slate-800 pt-4 flex flex-col gap-3">
                <h4 className="text-xs font-semibold text-slate-200 flex items-center gap-1">
                  <span>✏️</span> Log Phone Call or Internal Note
                </h4>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div className="flex flex-col gap-1">
                    <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Action Type</span>
                    <select 
                      value={actionType} 
                      onChange={(e) => {
                        const val = e.target.value;
                        setActionType(val);
                        if (val === "Omnichannel Outreach") setShowEmailTemplate(true);
                        else setShowEmailTemplate(false);
                      }}
                      className="bg-slate-950 border border-slate-800 text-slate-200 rounded-lg p-2 text-xs focus:outline-none focus:ring-1 focus:ring-blue-500"
                    >
                      <option value="Customer Outreach">📞 Customer Phone Call</option>
                      <option value="Logistics Escalation">🚨 Logistics Escalation</option>
                      <option value="Omnichannel Outreach">✉️ Message / Email Outreach</option>
                      <option value="Refund/Discount Issued">💸 Compensation Logged</option>
                      <option value="Other">📝 Internal Notes</option>
                    </select>
                  </div>
                  <div className="flex flex-col gap-1">
                    <span className="text-[10px] font-bold text-slate-500 uppercase tracking-wider">Customer Response</span>
                    <select 
                      value={customerResponse} 
                      onChange={(e) => setCustomerResponse(e.target.value)}
                      className="bg-slate-950 border border-slate-800 text-slate-200 rounded-lg p-2 text-xs focus:outline-none focus:ring-1 focus:ring-blue-500"
                    >
                      <option value="No Reply">⏳ No Reply</option>
                      <option value="Accepted Coupon">✅ Accepted Coupon</option>
                      <option value="Requested Refund">💸 Requested Refund</option>
                      <option value="Wants Callback">📞 Wants Callback</option>
                      <option value="Escalated Complaint">🚨 Escalated Complaint</option>
                    </select>
                  </div>
                </div>
                <textarea
                  placeholder="Enter phone call log details..."
                  value={noteText}
                  onChange={(e) => setNoteText(e.target.value)}
                  required
                  className="bg-slate-950 border border-slate-800 text-slate-200 rounded-lg p-3 text-xs h-20 focus:outline-none focus:ring-1 focus:ring-blue-500 resize-none"
                />
                <Button type="submit" size="sm" className="w-full h-9 text-xs">Log Communication Note</Button>
              </form>
            </div>
          </div>
          
          <div className="p-4 border-t border-slate-800 bg-slate-900/50 flex justify-end">
            <Button variant="secondary" size="sm" onClick={() => setSelectedOrder(null)}>Close Outreach Desk</Button>
          </div>
        </DialogContent>
      </Dialog>

      {/* ==========================================
          ROOT CAUSE DISTRIBUTION
          ========================================== */}
      <div style={{ marginTop: "30px", background: "var(--bg-secondary)", borderRadius: "14px", border: "1px solid var(--border-color)", padding: "24px", animation: "fadeIn 0.3s ease-out" }}>
        <div style={{ marginBottom: "20px" }}>
          <h3 style={{ margin: "0 0 5px 0", fontSize: "1.1rem", display: "flex", alignItems: "center", gap: "8px" }}>
            📊 Root Cause Distribution
          </h3>
          <p style={{ color: "var(--text-secondary)", fontSize: "0.85rem", margin: 0 }}>
            Identify the primary reasons why customers are complaining.
          </p>
        </div>
        
        <div style={{ height: "300px", width: "100%" }}>
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={[
                  { name: "Courier Delay", value: 40 },
                  { name: "Lost Shipment", value: 25 },
                  { name: "Wrong Product", value: 15 },
                  { name: "Return Pickup Delay", value: 10 },
                  { name: "Address Issues", value: 10 },
                ]}
                cx="50%"
                cy="50%"
                innerRadius={70}
                outerRadius={110}
                paddingAngle={4}
                dataKey="value"
                stroke="none"
              >
                {[
                  { name: "Courier Delay", color: "var(--accent-red)" },
                  { name: "Lost Shipment", color: "var(--accent-amber)" },
                  { name: "Wrong Product", color: "var(--accent-purple)" },
                  { name: "Return Pickup Delay", color: "var(--accent-blue)" },
                  { name: "Address Issues", color: "#64748b" },
                ].map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip 
                contentStyle={{ backgroundColor: "var(--bg-tertiary)", borderColor: "var(--border-color)", borderRadius: "8px", color: "var(--text-primary)" }}
                itemStyle={{ color: "var(--text-primary)", fontWeight: "600" }}
                formatter={(value) => [`${value}%`, "Distribution"]}
              />
              <Legend verticalAlign="bottom" height={36} wrapperStyle={{ fontSize: "0.85rem", paddingTop: "20px" }} />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

    </div>
  );
}
