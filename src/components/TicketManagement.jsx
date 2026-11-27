import React, { useState } from "react";
import { Edit, Plus, Search, DollarSign, Users, Clock, AlertTriangle, X, ShieldAlert, CornerDownRight, Sparkles, Filter } from "lucide-react";
import { getEscalationLevel, getDaysAgoText, getSLATimer } from "../utils/delayHelpers";
import { Button } from "./ui/button";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "./ui/card";
import { Badge } from "./ui/badge";
import { Input } from "./ui/input";
import { Textarea } from "./ui/textarea";
import { Table, TableHeader, TableBody, TableHead, TableRow, TableCell } from "./ui/table";

export default function TicketManagement({ tickets = [], onUpdateTicket, preFilterEscalated = false }) {
  const [selectedTicketId, setSelectedTicketId] = useState(null);
  const [searchQuery, setSearchQuery] = useState("");
  const [statusFilter, setStatusFilter] = useState("all");
  const [priorityFilter, setPriorityFilter] = useState("all");
  const [showAllTickets, setShowAllTickets] = useState(false);
  
  // State for editing within drawer
  const [newNoteText, setNewNoteText] = useState("");
  const [showAIBreakdown, setShowAIBreakdown] = useState(false);

  // Find currently selected ticket
  const selectedTicket = tickets.find(t => t.id === selectedTicketId);

  // Filters and search
  const filteredTickets = tickets.filter(ticket => {
    if (preFilterEscalated) {
      const isEscalatedOrCritical = ticket.status === "Escalated" || ticket.priority === "Critical";
      if (!isEscalatedOrCritical) return false;
    }

    const matchesSearch = 
      ticket.id.toLowerCase().includes(searchQuery.toLowerCase()) ||
      ticket.orderId.toLowerCase().includes(searchQuery.toLowerCase()) ||
      (ticket.customer && ticket.customer.toLowerCase().includes(searchQuery.toLowerCase())) ||
      (ticket.issue && ticket.issue.toLowerCase().includes(searchQuery.toLowerCase()));
      
    const matchesStatus = statusFilter === "all" || ticket.status === statusFilter;
    const matchesPriority = priorityFilter === "all" || ticket.priority === priorityFilter;

    return matchesSearch && matchesStatus && matchesPriority;
  });

  const getFormattedDate = () => {
    const now = new Date();
    const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    return `${String(now.getDate()).padStart(2, '0')}-${months[now.getMonth()]}-${String(now.getFullYear()).substring(2)}`;
  };

  // Handle drawer save (status, owner, or note changes)
  const handleUpdateField = (field, value) => {
    if (!selectedTicket) return;
    const updated = {
      ...selectedTicket,
      [field]: value,
      lastUpdated: getFormattedDate()
    };
    onUpdateTicket(updated);
  };

  const handleAddNote = (e) => {
    e.preventDefault();
    if (!newNoteText.trim() || !selectedTicket) return;

    const dateStr = getFormattedDate();
    const shortDate = dateStr.substring(0, 6); // e.g. "10-Jun"

    const newNote = {
      date: shortDate,
      text: newNoteText.trim()
    };

    const updated = {
      ...selectedTicket,
      notes: [...(selectedTicket.notes || []), newNote],
      lastUpdated: dateStr
    };

    // If status changed or escalated note was added, we can update status
    if (newNoteText.toLowerCase().includes("escalated")) {
      updated.status = "Escalated";
    } else if (newNoteText.toLowerCase().includes("resolved")) {
      updated.status = "Resolved";
    } else if (newNoteText.toLowerCase().includes("closed")) {
      updated.status = "Closed";
    }

    onUpdateTicket(updated);
    setNewNoteText("");
  };

  // Helper for status badge variant
  const getStatusBadgeVariant = (status) => {
    switch (status) {
      case "Open": return "blue";
      case "Assigned": return "purple";
      case "In Progress": return "warning";
      case "Escalated": return "destructive";
      case "Resolved": return "success";
      case "Closed": return "secondary";
      default: return "outline";
    }
  };

  // Helper for priority badge variant
  const getPriorityBadgeVariant = (priority) => {
    switch (priority) {
      case "Critical": return "destructive";
      case "High": return "warning";
      case "Medium": return "blue";
      case "Low": return "success";
      default: return "outline";
    }
  };

  // Helper for escalation badge variant
  const getEscalationBadgeVariant = (level) => {
    switch (level) {
      case "Executive Intervention":
      case "Legal Review":
        return "destructive";
      case "Courier Contract Review":
      case "Finance Approval":
        return "purple";
      case "Regional Manager Review":
      case "Operations Escalation":
        return "warning";
      case "Customer Retention":
        return "blue";
      case "Level 1 Support":
      default:
        return "success";
    }
  };

  const activeTickets = tickets.filter(t => ["Open", "In Progress", "Escalated", "Assigned"].includes(t.status));
  const affectedCustomers = new Set(activeTickets.map(t => t.customer).filter(Boolean)).size;
  const revenueAtRisk = activeTickets.reduce((sum, t) => sum + (Number(t.breakdown?.value || 0)), 0);

  const formatLakhs = (val) => {
    if (val >= 100000) return `₹${(val / 100000).toFixed(1)}L`;
    return `₹${val.toLocaleString()}`;
  };

  return (
    <Card className="border-slate-800 bg-slate-900/50 shadow-lg">
      <CardHeader className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-800/80">
        <div>
          <CardTitle className="text-lg font-bold flex items-center gap-2 text-slate-100">
            <span>🎫</span> Ticket Management System
          </CardTitle>
          <CardDescription className="text-xs text-slate-400 mt-1">
            Monitor and resolve automated SLA breaches, courier delays, and custom outreach tickets.
          </CardDescription>
        </div>
        
        {/* Quick count badges */}
        <div className="flex flex-wrap items-center gap-2">
          <Badge variant="blue" className="text-[10px] font-bold">Open: {tickets.filter(t => t.status === "Open").length}</Badge>
          <Badge variant="warning" className="text-[10px] font-bold">In Progress: {tickets.filter(t => t.status === "In Progress").length}</Badge>
          <Badge variant="destructive" className="text-[10px] font-bold">Escalated: {tickets.filter(t => t.status === "Escalated").length}</Badge>
          <Badge variant="success" className="text-[10px] font-bold">Resolved: {tickets.filter(t => t.status === "Resolved").length}</Badge>
          <Badge variant="purple" className="text-[10px] font-bold">
            Avg Resolution: {(() => {
              const resolved = tickets.filter(t => t.status === "Resolved" && t.age);
              if (resolved.length > 0) {
                let totalDays = 0;
                resolved.forEach(t => {
                  if (t.age.includes("Hour")) {
                    const hours = parseFloat(t.age) || 8;
                    totalDays += hours / 24;
                  } else {
                    const days = parseFloat(t.age) || 2;
                    totalDays += days;
                  }
                });
                return `${(totalDays / resolved.length).toFixed(1)} Days`;
              }
              return "2.8 Days";
            })()}
          </Badge>
        </div>
      </CardHeader>

      <CardContent className="p-6 flex flex-col gap-6">
        {/* Financial Focus Banner */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 bg-gradient-to-br from-rose-950/10 to-slate-950 border border-rose-500/10 p-5 rounded-xl">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-rose-500/10 border border-rose-500/20 flex items-center justify-center text-rose-450 shrink-0">
              <DollarSign size={20} />
            </div>
            <div>
              <span className="text-[10px] text-slate-400 uppercase font-bold tracking-wider">Revenue At Risk</span>
              <h3 className="text-xl font-extrabold text-rose-400 leading-tight mt-0.5">
                {formatLakhs(revenueAtRisk)}
              </h3>
            </div>
          </div>
          <div className="flex items-center gap-3 sm:border-l border-slate-800/80 sm:pl-5">
            <div className="w-10 h-10 rounded-lg bg-amber-500/10 border border-amber-500/20 flex items-center justify-center text-amber-400 shrink-0">
              <Users size={20} />
            </div>
            <div>
              <span className="text-[10px] text-slate-400 uppercase font-bold tracking-wider">Affected Customers</span>
              <h3 className="text-xl font-extrabold text-slate-200 leading-tight mt-0.5">
                {affectedCustomers} Accounts
              </h3>
            </div>
          </div>
        </div>

        {/* Filters and search bar */}
        <div className="flex flex-col md:flex-row md:items-center gap-4 bg-slate-950/40 border border-slate-850 p-4 rounded-xl">
          <div className="flex-1 relative">
            <Search className="absolute left-3 top-2.5 w-4 h-4 text-slate-500" />
            <Input
              type="text"
              placeholder="Search Ticket, Order, Customer, Issue..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-9 h-9 text-xs"
            />
          </div>
          
          <div className="flex flex-wrap items-center gap-3">
            <div className="flex items-center gap-2">
              <Filter size={13} className="text-slate-400" />
              <select 
                value={statusFilter} 
                onChange={(e) => setStatusFilter(e.target.value)}
                className="bg-slate-900 border border-slate-800 text-slate-350 text-xs rounded-lg p-2 focus:outline-none focus:ring-1 focus:ring-violet-500"
              >
                <option value="all">All Statuses</option>
                <option value="Open">Open</option>
                <option value="Assigned">Assigned</option>
                <option value="In Progress">In Progress</option>
                <option value="Escalated">Escalated</option>
                <option value="Resolved">Resolved</option>
                <option value="Closed">Closed</option>
              </select>
            </div>

            <div>
              <select 
                value={priorityFilter} 
                onChange={(e) => setPriorityFilter(e.target.value)}
                className="bg-slate-900 border border-slate-800 text-slate-350 text-xs rounded-lg p-2 focus:outline-none focus:ring-1 focus:ring-violet-500"
              >
                <option value="all">All Priorities</option>
                <option value="Critical">Critical</option>
                <option value="High">High</option>
                <option value="Medium">Medium</option>
                <option value="Low">Low</option>
              </select>
            </div>

            <div className="text-[10px] text-slate-500 ml-auto md:ml-2">
              Showing <strong>{Math.min(showAllTickets ? filteredTickets.length : 10, filteredTickets.length)}</strong> of <strong>{filteredTickets.length}</strong>
            </div>
          </div>
        </div>

        {/* Ticket List Table */}
        <div className="overflow-x-auto rounded-xl border border-slate-850 bg-slate-950/20">
          <Table>
            <TableHeader className="bg-slate-950/60">
              <TableRow>
                <TableHead className="py-3 px-4">Ticket ID</TableHead>
                <TableHead className="py-3 px-4">Created</TableHead>
                <TableHead className="py-3 px-4">Last Updated</TableHead>
                <TableHead className="py-3 px-4">Order ID</TableHead>
                <TableHead className="py-3 px-4">Issue</TableHead>
                <TableHead className="py-3 px-4">Priority</TableHead>
                <TableHead className="py-3 px-4">Age</TableHead>
                <TableHead className="py-3 px-4">Owner</TableHead>
                <TableHead className="py-3 px-4">Escalation</TableHead>
                <TableHead className="py-3 px-4">SLA Status</TableHead>
                <TableHead className="py-3 px-4">Impact</TableHead>
                <TableHead className="py-3 px-4">Status</TableHead>
                <TableHead className="py-3 px-4 text-center">Action</TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {filteredTickets.length > 0 ? (
                (showAllTickets ? filteredTickets : filteredTickets.slice(0, 10)).map((ticket) => {
                  const escLevel = ticket.escalation || getEscalationLevel(ticket.orderId, ticket.breakdown?.delayDays || 0, ticket.breakdown?.value || 0, ticket.breakdown?.isVIP);
                  const sla = getSLATimer(ticket);
                  let slaBadgeVariant = "blue";
                  if (sla.status === "met") slaBadgeVariant = "success";
                  else if (sla.status === "breached") slaBadgeVariant = "destructive";
                  else if (sla.status === "warning") slaBadgeVariant = "warning";

                  // Business Impact Score Badge variant
                  let riskVariant = "success";
                  let riskLabel = "Low";
                  const riskScore = ticket.aiScore || 45;
                  if (riskScore >= 85) {
                    riskVariant = "destructive";
                    riskLabel = "Critical";
                  } else if (riskScore >= 65) {
                    riskVariant = "warning";
                    riskLabel = "High";
                  } else if (riskScore >= 40) {
                    riskVariant = "blue";
                    riskLabel = "Medium";
                  }

                  return (
                    <TableRow key={ticket.id} className="hover:bg-slate-900/40 text-xs">
                      <TableCell className="p-4 font-bold text-violet-400">{ticket.id}</TableCell>
                      <TableCell className="p-4 text-slate-400">{ticket.created}</TableCell>
                      <TableCell className="p-4 text-slate-400">{ticket.lastUpdated || ticket.created}</TableCell>
                      <TableCell className="p-4 font-semibold text-slate-200">{ticket.orderId}</TableCell>
                      <TableCell className="p-4 text-slate-300 max-w-[180px] truncate">{ticket.issue}</TableCell>
                      <TableCell className="p-4">
                        <Badge variant={getPriorityBadgeVariant(ticket.priority)} className="text-[9px] px-1.5 py-0 font-semibold uppercase tracking-wider">
                          {ticket.priority}
                        </Badge>
                      </TableCell>
                      <TableCell className="p-4 text-slate-400">{ticket.age || "1 Day"}</TableCell>
                      <TableCell className="p-4 text-slate-300 font-medium">{ticket.owner}</TableCell>
                      <TableCell className="p-4">
                        <Badge variant={getEscalationBadgeVariant(escLevel)} className="text-[9px] px-1.5 py-0 font-medium">
                          {escLevel}
                        </Badge>
                      </TableCell>
                      <TableCell className="p-4">
                        <Badge variant={slaBadgeVariant} className="text-[9px] px-1.5 py-0 font-medium">
                          {sla.text}
                        </Badge>
                      </TableCell>
                      <TableCell className="p-4">
                        <Badge variant={riskVariant} className="text-[9px] px-1.5 py-0 font-bold uppercase tracking-wider">
                          {riskLabel}
                        </Badge>
                      </TableCell>
                      <TableCell className="p-4">
                        <Badge variant={getStatusBadgeVariant(ticket.status)} className="text-[9px] px-1.5 py-0 font-semibold">
                          {ticket.status}
                        </Badge>
                      </TableCell>
                      <TableCell className="p-4 text-center">
                        <Button
                          variant="secondary"
                          size="sm"
                          onClick={() => {
                            setSelectedTicketId(ticket.id);
                            setShowAIBreakdown(false);
                          }}
                          className="h-7 text-[10px] gap-1 px-2.5 font-bold hover:bg-slate-800"
                        >
                          <Edit size={11} />
                          Manage
                        </Button>
                      </TableCell>
                    </TableRow>
                  );
                })
              ) : (
                <TableRow>
                  <TableCell colSpan={13} className="text-center p-10 text-slate-500 text-xs">
                    No tickets found matching the filter criteria.
                  </TableCell>
                </TableRow>
              )}
            </TableBody>
          </Table>
        </div>

        {filteredTickets.length > 10 && (
          <div className="flex justify-center mt-2">
            <Button 
              variant="ghost" 
              size="sm" 
              onClick={() => setShowAllTickets(p => !p)}
              className="text-xs text-slate-400 hover:text-slate-200"
            >
              {showAllTickets ? (
                <>▲ Show Top 10 Only</>
              ) : (
                <>▼ View All {filteredTickets.length} Tickets</>
              )}
            </Button>
          </div>
        )}
      </CardContent>

      {/* SIDE DRAWER FOR TICKET MANAGEMENT */}
      {selectedTicket && (
        <div 
          className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm transition-all flex justify-end"
          onClick={() => setSelectedTicketId(null)}
        >
          <div 
            className="w-full max-w-lg bg-slate-900 border-l border-slate-800 h-full overflow-y-auto shadow-2xl flex flex-col justify-between animate-in slide-in-from-right duration-250"
            onClick={(e) => e.stopPropagation()}
          >
            {/* Header */}
            <div className="p-6 border-b border-slate-800 flex items-center justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <h3 className="text-base font-bold text-slate-100">
                    Ticket {selectedTicket.id}
                  </h3>
                  <Badge variant={getStatusBadgeVariant(selectedTicket.status)} className="text-[10px] px-2 py-0">
                    {selectedTicket.status}
                  </Badge>
                </div>
                <p className="text-xs text-slate-400 mt-1">
                  Associated Order: <strong className="text-slate-200">{selectedTicket.orderId}</strong>
                </p>
              </div>
              <Button 
                variant="ghost" 
                size="icon" 
                onClick={() => setSelectedTicketId(null)}
                className="w-8 h-8 rounded-lg hover:bg-slate-800 text-slate-400 hover:text-slate-200"
              >
                <X size={16} />
              </Button>
            </div>

            {/* Body */}
            <div className="p-6 flex-1 flex flex-col gap-5 overflow-y-auto">
              
              {/* Customer Details Summary */}
              <div className="bg-slate-950/40 border border-slate-850 rounded-xl p-4 grid grid-cols-3 gap-4">
                <div>
                  <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider">Customer</span>
                  <p className="text-xs font-semibold text-slate-200 mt-0.5 truncate">{selectedTicket.customer || "N/A"}</p>
                </div>
                <div>
                  <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider">Created Date</span>
                  <p className="text-xs font-semibold text-slate-200 mt-0.5">{selectedTicket.created || "N/A"}</p>
                </div>
                <div>
                  <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider">Last Updated</span>
                  <p className="text-xs font-semibold text-slate-200 mt-0.5">{selectedTicket.lastUpdated || selectedTicket.created || "N/A"}</p>
                </div>
                <div className="col-span-3 border-t border-slate-900 pt-3 mt-1">
                  <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider">Issue Description</span>
                  <p className="text-xs font-semibold text-slate-350 mt-1 leading-normal">{selectedTicket.issue}</p>
                </div>
              </div>

              {/* SLA Resolution Status Alert */}
              {(() => {
                const sla = getSLATimer(selectedTicket);
                const daysAgo = getDaysAgoText(selectedTicket.created);
                const escLevel = selectedTicket.escalation || getEscalationLevel(selectedTicket.orderId, selectedTicket.breakdown?.delayDays || 0, selectedTicket.breakdown?.value || 0, selectedTicket.breakdown?.isVIP);
                
                let slaBadgeVariant = "blue";
                let containerClass = "bg-blue-500/5 border-blue-500/10 text-blue-400";
                
                if (sla.status === "breached") {
                  slaBadgeVariant = "destructive";
                  containerClass = "bg-rose-500/5 border-rose-500/10 text-rose-450";
                } else if (sla.status === "warning") {
                  slaBadgeVariant = "warning";
                  containerClass = "bg-amber-500/5 border-amber-500/10 text-amber-450";
                } else if (sla.status === "met") {
                  slaBadgeVariant = "success";
                  containerClass = "bg-emerald-500/5 border-emerald-500/10 text-emerald-450";
                }

                return (
                  <div className={`border p-4 rounded-xl flex items-center justify-between gap-4 ${containerClass}`}>
                    <div className="min-w-0">
                      <div className="text-[9px] text-slate-400 uppercase font-bold tracking-wider">SLA Resolution Timer</div>
                      <div className="text-sm font-extrabold mt-1 truncate">
                        {sla.text}
                      </div>
                    </div>
                    <div className="text-right shrink-0">
                      <span className="text-[10px] text-slate-400">Opened: {daysAgo}</span>
                      <div className="text-[10px] text-slate-300 font-bold mt-1.5 flex items-center justify-end gap-1.5">
                        Escalation: 
                        <Badge variant={getEscalationBadgeVariant(escLevel)} className="text-[8px] px-1.5 py-0 font-medium">
                          {escLevel}
                        </Badge>
                      </div>
                    </div>
                  </div>
                );
              })()}

              {/* CUSTOMER LIFETIME VALUE AND BUSINESS IMPACT */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                
                {/* CUSTOMER LIFETIME VALUE */}
                <div className="border border-slate-850 bg-slate-950/40 rounded-xl p-4 flex flex-col justify-between gap-3 shadow-sm">
                  <div>
                    <div className="flex items-center justify-between gap-2 border-b border-slate-900 pb-2 mb-2">
                      <span className="text-[10px] text-slate-400 font-bold flex items-center gap-1">💎 Profile LTV</span>
                      {selectedTicket.breakdown?.isVIP && (
                        <Badge variant="purple" className="text-[8px] px-1 py-0 font-bold uppercase">VIP</Badge>
                      )}
                    </div>
                    <div className="text-xl font-extrabold text-emerald-400 tracking-tight">
                      ₹2,40,000
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-2 text-[10px] text-slate-400">
                    <div className="bg-slate-900/50 p-2 rounded-lg border border-slate-850 text-center">
                      <div className="text-[8px] uppercase tracking-wider text-slate-500 font-bold">Orders</div>
                      <strong className="text-slate-200 text-xs mt-0.5 block">48</strong>
                    </div>
                    <div className="bg-slate-900/50 p-2 rounded-lg border border-slate-850 text-center">
                      <div className="text-[8px] uppercase tracking-wider text-slate-500 font-bold">Since</div>
                      <strong className="text-slate-200 text-xs mt-0.5 block">2023</strong>
                    </div>
                  </div>
                </div>

                {/* BUSINESS IMPACT SCORE BREAKDOWN */}
                <div className="border border-slate-850 bg-slate-950/40 rounded-xl p-4 flex flex-col justify-between gap-3 shadow-sm">
                  <div className="flex items-start justify-between gap-2 border-b border-slate-900 pb-2 mb-1">
                    <div>
                      <span className="text-[10px] text-slate-400 font-bold flex items-center gap-1">⭐ Impact Score</span>
                      <p className="text-[8px] text-slate-500 leading-normal mt-0.5">
                        Formula: Delay + Value + VIP + Complaints
                      </p>
                    </div>
                    <div className="text-right shrink-0 bg-slate-900 border border-slate-850 rounded-lg p-1.5 px-2 text-center min-w-[50px]">
                      <div className="text-[8px] text-slate-500 uppercase tracking-wider">Score</div>
                      <strong className="text-violet-400 text-xs mt-0.5 block">{selectedTicket.aiScore}/100</strong>
                    </div>
                  </div>

                  <div className="flex items-center justify-between text-[10px] text-slate-400 mt-1">
                    <span>
                      Priority: <Badge variant={getPriorityBadgeVariant(selectedTicket.priority)} className="text-[8px] px-1 py-0 font-bold uppercase ml-1">{selectedTicket.priority}</Badge>
                    </span>
                    <Button 
                      variant="ghost" 
                      onClick={() => setShowAIBreakdown(!showAIBreakdown)}
                      className="h-6 text-[9px] text-violet-400 hover:text-violet-300 hover:bg-violet-950/20 px-1.5"
                    >
                      {showAIBreakdown ? "Hide Details" : "Breakdown ▼"}
                    </Button>
                  </div>
                </div>
              </div>

              {/* Mathematical breakdown */}
              {showAIBreakdown && (
                <div className="bg-slate-950/60 border border-slate-850 rounded-xl p-3.5 flex flex-col gap-2 text-[10px] text-slate-450 font-medium">
                  <div className="flex justify-between items-center">
                    <span>Delay Severity ({selectedTicket.breakdown?.delayDays || 0} days):</span>
                    <span className="text-slate-300">+{Math.min(30, (selectedTicket.breakdown?.delayDays || 0) * 3)} pts</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span>Revenue Value (₹{(selectedTicket.breakdown?.value || 0).toLocaleString()}):</span>
                    <span className="text-slate-300">+{Math.min(45, Math.floor((selectedTicket.breakdown?.value || 0) / 2000))} pts</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span>Customer Importance ({selectedTicket.breakdown?.isVIP ? "VIP" : "Regular"}):</span>
                    <span className="text-slate-300">+{selectedTicket.breakdown?.isVIP ? 15 : 5} pts</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span>Escalation Risk ({selectedTicket.breakdown?.prevComplaints || 0} complaints):</span>
                    <span className="text-slate-300">+{Math.min(10, (selectedTicket.breakdown?.prevComplaints || 0) * 5)} pts</span>
                  </div>
                  <div className="flex justify-between items-center border-t border-slate-850 pt-2 mt-1 font-bold text-violet-400 text-xs">
                    <span>Total Business Impact:</span>
                    <span>{selectedTicket.aiScore} / 100</span>
                  </div>
                </div>
              )}

              {/* Assignment & Status Controls */}
              <div className="grid grid-cols-2 gap-4">
                <div className="flex flex-col gap-1.5">
                  <label className="text-[10px] text-slate-400 uppercase font-bold tracking-wider">Assigned Owner</label>
                  <select
                    value={selectedTicket.owner}
                    onChange={(e) => handleUpdateField("owner", e.target.value)}
                    className="bg-slate-950 border border-slate-850 text-slate-200 rounded-lg p-2.5 text-xs focus:outline-none focus:ring-1 focus:ring-violet-500 w-full"
                  >
                    <option value="Operations Team">Operations Team</option>
                    <option value="Ravi">Ravi</option>
                    <option value="Priya">Priya</option>
                    <option value="Rahul">Rahul</option>
                    <option value="Anjali">Anjali</option>
                    <option value="Suresh">Suresh</option>
                    <option value="Karthik">Karthik</option>
                  </select>
                </div>

                <div className="flex flex-col gap-1.5">
                  <label className="text-[10px] text-slate-400 uppercase font-bold tracking-wider">Ticket Status</label>
                  <select
                    value={selectedTicket.status}
                    onChange={(e) => handleUpdateField("status", e.target.value)}
                    className="bg-slate-950 border border-slate-850 text-slate-200 rounded-lg p-2.5 text-xs focus:outline-none focus:ring-1 focus:ring-violet-500 w-full"
                  >
                    <option value="Open">Open</option>
                    <option value="Assigned">Assigned</option>
                    <option value="In Progress">In Progress</option>
                    <option value="Escalated">Escalated</option>
                    <option value="Resolved">Resolved</option>
                    <option value="Closed">Closed</option>
                  </select>
                </div>
              </div>

              {/* Communications Notes History Timeline */}
              <div className="flex flex-col gap-3">
                <h4 className="text-[10px] text-slate-400 uppercase font-bold tracking-wider">
                  📋 Resolution Activity Log
                </h4>
                
                {selectedTicket.notes && selectedTicket.notes.length > 0 ? (
                  <div className="flex flex-col gap-3 border-l border-slate-800 pl-4 ml-1.5 py-1">
                    {selectedTicket.notes.map((note, idx) => {
                      const isEsc = note.text.toLowerCase().includes("escalated");
                      const isRes = note.text.toLowerCase().includes("resolved") || note.text.toLowerCase().includes("coupon");
                      
                      return (
                        <div key={idx} className="relative flex flex-col gap-1">
                          <span className={`absolute -left-[21px] top-1 w-2.5 h-2.5 rounded-full border-2 bg-slate-900 ${
                            isEsc ? "border-rose-500" : isRes ? "border-emerald-500" : "border-slate-700"
                          }`} />
                          <div className="text-[9px] text-slate-500 font-bold">{note.date}</div>
                          <div className="text-xs text-slate-300 leading-normal">{note.text}</div>
                        </div>
                      );
                    })}
                  </div>
                ) : (
                  <p className="text-xs text-slate-500 italic pl-1">
                    No notes recorded yet for this ticket.
                  </p>
                )}
              </div>

              {/* Add Note Form */}
              <form onSubmit={handleAddNote} className="flex flex-col gap-2 border-t border-slate-800/80 pt-4 mt-1">
                <label className="text-[10px] text-slate-450 uppercase font-bold tracking-wider">
                  Add Action Entry / Note
                </label>
                <Textarea
                  placeholder="Record call summary, email updates, coupons sent... (Type 'escalated', 'resolved', or 'closed' to auto-update status)"
                  value={newNoteText}
                  onChange={(e) => setNewNoteText(e.target.value)}
                  className="text-xs min-h-[70px]"
                  required
                />
                <Button type="submit" size="sm" className="align-self-end mt-1 font-bold text-xs gap-1 py-1.5">
                  <Plus size={13} />
                  Add Entry
                </Button>
              </form>

            </div>

            {/* Footer */}
            <div className="p-4 border-t border-slate-800 flex justify-end bg-slate-950/20">
              <Button 
                variant="secondary" 
                size="sm"
                onClick={() => setSelectedTicketId(null)}
                className="text-xs font-semibold px-4 h-8"
              >
                Close Drawer
              </Button>
            </div>

          </div>
        </div>
      )}
    </Card>
  );
}
