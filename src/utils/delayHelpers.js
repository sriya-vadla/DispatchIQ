
/**
 * DispatchIQ - Centralized Delay, SLA and Customer Health Utilities
 *
 * IMPORTANT:
 * - These are frontend-compatible utilities.
 * - The FastAPI backend should eventually become the source of truth
 *   for SLA, delay, escalation and customer-health calculations.
 * - Generated CSAT is simulated data, NOT actual customer feedback.
 */

// --------------------------------------------------
// 1. DATE UTILITIES
// --------------------------------------------------

const MS_PER_DAY = 1000 * 60 * 60 * 24;

const MONTHS = {
  Jan: 0,
  Feb: 1,
  Mar: 2,
  Apr: 3,
  May: 4,
  Jun: 5,
  Jul: 6,
  Aug: 7,
  Sep: 8,
  Oct: 9,
  Nov: 10,
  Dec: 11,
};

/**
 * Returns the current date at midnight.
 * A new date is created each time instead of freezing the date
 * when the module is first loaded.
 */
export const getReferenceDate = () => {
  const now = new Date();

  return new Date(
    now.getFullYear(),
    now.getMonth(),
    now.getDate()
  );
};

/**
 * Backward compatibility for components that import refDate.
 *
 * Prefer getReferenceDate() for new code because refDate is a
 * snapshot created when this module loads.
 */
export const refDate = getReferenceDate();

/**
 * Parse supported date formats:
 * - 6-May-26
 * - 06-May-2026
 * - 2026-05-06
 * - Other date formats recognized by JavaScript Date.
 *
 * Returns null for invalid or missing dates.
 */
export const parseCSVDate = (dateStr) => {
  if (!dateStr || typeof dateStr !== "string") {
    return null;
  }

  const str = dateStr.trim();

  if (!str) {
    return null;
  }

  // Parse d-MMM-yy or d-MMM-yyyy explicitly.
  const csvMatch = str.match(
    /^(\d{1,2})-([A-Za-z]{3})-(\d{2}|\d{4})$/
  );

  if (csvMatch) {
    const day = Number(csvMatch[1]);
    const monthKey =
      csvMatch[2][0].toUpperCase() +
      csvMatch[2].slice(1).toLowerCase();

    let year = Number(csvMatch[3]);
    const month = MONTHS[monthKey];

    if (month === undefined) {
      return null;
    }

    if (year < 100) {
      year += 2000;
    }

    const date = new Date(year, month, day);

    // Reject impossible dates such as 31-Feb-2026.
    if (
      date.getFullYear() !== year ||
      date.getMonth() !== month ||
      date.getDate() !== day
    ) {
      return null;
    }

    return date;
  }

  // Parse ISO date-only values in local calendar time.
  const isoMatch = str.match(/^(\d{4})-(\d{2})-(\d{2})$/);

  if (isoMatch) {
    const year = Number(isoMatch[1]);
    const month = Number(isoMatch[2]) - 1;
    const day = Number(isoMatch[3]);

    const date = new Date(year, month, day);

    if (
      date.getFullYear() !== year ||
      date.getMonth() !== month ||
      date.getDate() !== day
    ) {
      return null;
    }

    return date;
  }

  // Fallback for timestamps and other supported date strings.
  const parsed = new Date(str);

  if (Number.isNaN(parsed.getTime())) {
    return null;
  }

  return parsed;
};

/**
 * Converts a date to local midnight for day-based comparisons.
 */
const startOfDay = (date) => {
  return new Date(
    date.getFullYear(),
    date.getMonth(),
    date.getDate()
  );
};

/**
 * Returns the number of whole calendar days between two dates.
 */
const getCalendarDayDifference = (fromDate, toDate) => {
  const from = startOfDay(fromDate);
  const to = startOfDay(toDate);

  return Math.round((to - from) / MS_PER_DAY);
};

// --------------------------------------------------
// 2. ORDER STATUS AND DELIVERY DELAYS
// --------------------------------------------------

/**
 * Checks whether an order is still in an active delivery state.
 */
export const isActive = (order) => {
  const status = order?.Status?.trim().toLowerCase();

  return [
    "pending",
    "scheduled",
    "in transit",
  ].includes(status);
};

/**
 * Returns the overdue days for an order.
 *
 * This is a live calculation based on today's date.
 * The result is capped at 20 days to preserve existing UI behavior.
 */
export const getDelayDays = (order) => {
  if (!order?.ExpectedDeliveryDate) {
    return 0;
  }

  const expected = parseCSVDate(order.ExpectedDeliveryDate);

  if (!expected) {
    return 0;
  }

  const referenceDate = getReferenceDate();
  const overdueDays = getCalendarDayDifference(
    expected,
    referenceDate
  );

  if (overdueDays <= 0) {
    return 0;
  }

  return Math.min(overdueDays, 20);
};

/**
 * Checks whether an active order is overdue by 1-20 days.
 */
export const isDelayed = (order) => {
  if (!isActive(order) || !order?.ExpectedDeliveryDate) {
    return false;
  }

  const expected = parseCSVDate(order.ExpectedDeliveryDate);

  if (!expected) {
    return false;
  }

  const overdueDays = getCalendarDayDifference(
    expected,
    getReferenceDate()
  );

  return overdueDays >= 1 && overdueDays <= 20;
};

/**
 * Checks whether an active order is overdue by 1-14 days.
 */
export const isActionableDelay = (order) => {
  if (!isDelayed(order)) {
    return false;
  }

  const expected = parseCSVDate(order.ExpectedDeliveryDate);

  if (!expected) {
    return false;
  }

  const overdueDays = getCalendarDayDifference(
    expected,
    getReferenceDate()
  );

  return overdueDays >= 1 && overdueDays <= 14;
};

/**
 * Checks whether an active order is overdue by 15-20 days.
 */
export const isStaleShipment = (order) => {
  if (!isDelayed(order)) {
    return false;
  }

  const expected = parseCSVDate(order.ExpectedDeliveryDate);

  if (!expected) {
    return false;
  }

  const overdueDays = getCalendarDayDifference(
    expected,
    getReferenceDate()
  );

  return overdueDays >= 15 && overdueDays <= 20;
};

// --------------------------------------------------
// 3. CUSTOMER SATISFACTION AND CHURN RISK
// --------------------------------------------------

/**
 * Generates a deterministic SIMULATED customer rating.
 *
 * This is suitable only for demo or synthetic data.
 * It must not be presented as a real customer rating.
 *
 * Use actual customer_feedback records when available.
 */
export const getCustomerCSAT = (order) => {
  if (!order || !order.Customer) {
    return 5.0;
  }

  const str = `${order.OrderID || ""}${order.Customer}`;

  let hash = 0;

  for (let i = 0; i < str.length; i++) {
    hash = (hash << 5) - hash + str.charCodeAt(i);
    hash |= 0;
  }

  const val = 1.5 + (Math.abs(hash) % 36) / 10;

  return Number(val.toFixed(1));
};

/**
 * Calculates churn risk from the available CSAT and delay data.
 *
 * Note: if CSAT is simulated, churn risk is also only an estimate.
 */
export const getChurnRisk = (order) => {
  const csat = getCustomerCSAT(order);
  const delayDays = getDelayDays(order);

  if (csat < 3.0 && delayDays > 5) {
    return "Critical";
  }

  if (csat < 3.0 || delayDays > 7) {
    return "High";
  }

  if (csat < 4.2 && delayDays > 3) {
    return "Medium";
  }

  return "Low";
};

// --------------------------------------------------
// 4. TICKET ISSUE CATEGORIES
// --------------------------------------------------

export const issueCategories = [
  "Delivery SLA Breached",
  "Damaged Shipment",
  "Lost Shipment",
  "Wrong Product Delivered",
  "Refund Request",
  "Customer Escalation",
  "Tracking Failure",
  "Address Verification Issue",
  "Courier Misroute",
  "Return Pickup Delay",
];

/**
 * Generates a deterministic issue category for demo tickets.
 *
 * In production, the issue should come from the actual ticket
 * or customer complaint instead of being inferred from an order ID.
 */
export const getIssueCategory = (orderId, delayDays = 0) => {
  if (!orderId) {
    return "Delivery SLA Breached";
  }

  const hash = String(orderId)
    .split("")
    .reduce((acc, char) => acc + char.charCodeAt(0), 0);

  if (delayDays > 14) {
    const highDelayIssues = [
      "Lost Shipment",
      "Courier Misroute",
      "Return Pickup Delay",
    ];

    return highDelayIssues[hash % highDelayIssues.length];
  }

  if (delayDays > 10) {
    const mediumDelayIssues = [
      "Damaged Shipment",
      "Tracking Failure",
      "Delivery SLA Breached",
    ];

    return mediumDelayIssues[hash % mediumDelayIssues.length];
  }

  return issueCategories[hash % issueCategories.length];
};

// --------------------------------------------------
// 5. TICKET ESCALATION
// --------------------------------------------------

/**
 * Calculates the escalation level based on order value,
 * delay days and VIP status.
 *
 * Keep these rules aligned with the backend implementation.
 */
export const getEscalationLevel = (
  orderId,
  delayDays = 0,
  val = 0,
  isVIP = false
) => {
  if (!orderId) {
    return "Level 1 Support";
  }

  const orderValue = Number(val) || 0;
  const delay = Math.max(0, Number(delayDays) || 0);
  const vipFlag = Boolean(isVIP) || orderValue > 100000;

  if (delay > 12 && vipFlag) {
    return "Executive Intervention";
  }

  if (delay > 12 && orderValue > 80000) {
    return "Legal Review";
  }

  if (delay > 10 && orderValue > 50000) {
    return "Courier Contract Review";
  }

  if (orderValue > 80000) {
    return "Finance Approval";
  }

  if (delay > 8 && vipFlag) {
    return "Customer Retention";
  }

  if (delay > 8) {
    return "Regional Manager Review";
  }

  if (delay > 5) {
    return "Operations Escalation";
  }

  return "Level 1 Support";
};

// --------------------------------------------------
// 6. DATE DISPLAY HELPERS
// --------------------------------------------------

/**
 * Returns a human-readable age for a date string.
 */
export const getDaysAgoText = (dateStr) => {
  const date = parseCSVDate(dateStr);

  if (!date) {
    return "unknown";
  }

  const diffDays = getCalendarDayDifference(
    date,
    getReferenceDate()
  );

  if (diffDays <= 0) {
    return "today";
  }

  if (diffDays === 1) {
    return "1 day ago";
  }

  return `${diffDays} days ago`;
};

/**
 * Subtracts a number of days from a date string formatted as:
 * DD-MMM-YYYY, for example 06-Jun-2026.
 *
 * Returns the original input if the date is invalid.
 */
export const subtractDays = (dateStr, days) => {
  const date = parseCSVDate(dateStr);

  if (!date || !Number.isFinite(Number(days))) {
    return dateStr;
  }

  const result = new Date(date);
  result.setDate(result.getDate() - Number(days));

  const monthNames = Object.keys(MONTHS);
  const monthName = monthNames[result.getMonth()];

  return [
    String(result.getDate()).padStart(2, "0"),
    monthName,
    String(result.getFullYear()),
  ].join("-");
};

// --------------------------------------------------
// 7. SLA TIMER
// --------------------------------------------------

/**
 * Calculates ticket SLA status.
 *
 * SLA limits:
 * Critical = 24 hours
 * High     = 48 hours
 * Medium   = 72 hours
 * Low      = 96 hours
 *
 * Expected ticket.created formats include:
 * 6-May-26
 * 06-May-2026
 * ISO date strings
 *
 * A date-only ticket creation value has no time-of-day precision.
 * For accurate production SLA tracking, the backend should provide
 * an ISO timestamp with a timezone.
 */
export const getSLATimer = (ticket) => {
  const createdDate = parseCSVDate(ticket?.created);

  if (!createdDate) {
    return {
      text: "N/A",
      status: "unknown",
      remainingHours: 0,
    };
  }

  const priority = ticket?.priority || "High";

  const slaLimits = {
    Critical: 24,
    High: 48,
    Medium: 72,
    Low: 96,
  };

  const slaLimitHours = slaLimits[priority] ?? 48;

  const now = new Date();
  const diffTime = now.getTime() - createdDate.getTime();
  const diffHours = diffTime / (1000 * 60 * 60);

  const remainingHours = slaLimitHours - diffHours;

  // Completed tickets stop accumulating SLA time.
  if (
    ticket?.status === "Resolved" ||
    ticket?.status === "Closed"
  ) {
    return {
      text: "SLA Met",
      status: "met",
      remainingHours: Math.max(0, remainingHours),
    };
  }

  // Preserve the existing UI rule that escalation indicates breach.
  if (ticket?.status === "Escalated") {
    return {
      text: "🚨 SLA Breached",
      status: "breached",
      remainingHours: -1,
    };
  }

  if (remainingHours <= 0) {
    return {
      text: "🚨 SLA Breached",
      status: "breached",
      remainingHours,
    };
  }

  if (remainingHours < 1) {
    return {
      text: `⏱ SLA: ${Math.floor(remainingHours * 60)}m`,
      status: "warning",
      remainingHours,
    };
  }

  return {
    text: `⏱ SLA: ${Math.floor(remainingHours)}h left`,
    status: "active",
    remainingHours,
  };
};

// --------------------------------------------------
// 8. CUSTOMER HEALTH SCORE
// --------------------------------------------------

/**
 * Calculates a customer health score between 10 and 100.
 *
 * Expected stats:
 * {
 *   customer: string,
 *   avgCSAT: number,
 *   delays: number,
 *   refunds: number,
 *   complaints: number,
 *   revenue: number
 * }
 *
 * The original customer-name-specific overrides have been removed.
 * Health scores should depend on actual metrics, not customer names.
 */
export const calculateCustomerHealth = (stats = {}) => {
  // Normalize values to prevent invalid input from breaking calculations.
  const toNonNegativeNumber = (value) => {
    const number = Number(value);

    return Number.isFinite(number) ? Math.max(0, number) : 0;
  };

  const rawCSAT = Number(stats.avgCSAT);
  const csat = Number.isFinite(rawCSAT)
    ? Math.max(0, Math.min(5, rawCSAT))
    : 5.0;

  // Maximum CSAT contribution: 60 points.
  const csatScore = csat * 12;

  // Delay penalty: maximum 20 points.
  const delayPenalty = Math.min(
    20,
    toNonNegativeNumber(stats.delays) * 0.5
  );

  // Refund penalty: maximum 10 points.
  const refundPenalty = Math.min(
    10,
    toNonNegativeNumber(stats.refunds) * 1.5
  );

  // Complaint penalty: maximum 15 points.
  const complaintPenalty = Math.min(
    15,
    toNonNegativeNumber(stats.complaints) * 0.7
  );

  // Revenue bonus: maximum 10 points.
  const revenueBonus = Math.min(
    10,
    toNonNegativeNumber(stats.revenue) / 250000
  );

  const rawScore =
    30 +
    csatScore -
    delayPenalty -
    refundPenalty -
    complaintPenalty +
    revenueBonus;

  return Math.max(
    10,
    Math.min(100, Math.round(rawScore))
  );
};
