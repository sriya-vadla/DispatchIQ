import React, { useState, useEffect } from "react";
import { isActionableDelay } from "../utils/delayHelpers";
import { Play, Plus, Trash2, Zap, ToggleLeft, ToggleRight, Check, AlertCircle } from "lucide-react";
import { Button } from "./ui/button";
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from "./ui/card";
import { Badge } from "./ui/badge";

export default function WorkflowAutomation({ 
  orders = [], 
  tickets = [], 
  onAddLog,
  highlightRuleId = null,
  highlightTarget = ""
}) {
  const [showAllLogs, setShowAllLogs] = useState(false);
  
  // Existing default rules
  const [rules, setRules] = useState(() => {
    const saved = localStorage.getItem("crm_workflow_rules");
    return saved ? JSON.parse(saved) : [
      { id: 1, trigger: "Delay > 5 Days", action: "Create Support Ticket", active: true, category: "CRM" },
      { id: 2, trigger: "Delay > 7 Days", action: "Trigger Customer Outreach Alert", active: true, category: "Logistics" },
      { id: 3, trigger: "CSAT < 2.0", action: "Flag for Executive Compensation Review", active: true, category: "Retention" },
      { id: 4, trigger: "Order Value > ₹50,000 & Delay > 3 Days", action: "Escalate to VIP Support", active: true, category: "Customer Experience" }
    ];
  });

  const [automationLogs, setAutomationLogs] = useState(() => {
    const saved = localStorage.getItem("crm_automation_logs");
    let parsed = saved ? JSON.parse(saved) : [
      { id: 1, timestamp: "2026-06-17 10:24 AM", rule: "Delay > 5 Days", target: "Order #ORD-9844 (Priya Reddy)", result: "Customer Outreach Sent", channel: "Email" },
      { id: 2, timestamp: "2026-06-17 09:15 AM", rule: "CSAT < 2.0", target: "Order #ORD-9102 (Amit Kumar)", result: "Courier Escalation Sent", channel: "WhatsApp" },
      { id: 3, timestamp: "2026-06-16 04:30 PM", rule: "Order Value > ₹50k & Delay > 3 Days", target: "Order #ORD-1294 (Neha Gupta)", result: "VIP Escalation Alert", channel: "SMS" }
    ];
    if (!parsed.some(log => log.target.includes("ORD1011"))) {
      parsed = [
        { id: 99, timestamp: "2026-06-24 11:30 AM", rule: "CSAT < 2.0", target: "Order #ORD1011 (Vikram Singh)", result: "Pending approval: ₹500 credit", channel: "Internal" },
        ...parsed
      ];
    }
    return parsed;
  });

  const [newTrigger, setNewTrigger] = useState("Delay > 5 Days");
  const [newAction, setNewAction] = useState("Create Support Ticket");
  const [newCategory, setNewCategory] = useState("CRM");
  const [showToast, setShowToast] = useState(false);
  const [toastMessage, setToastMessage] = useState("");

  useEffect(() => {
    localStorage.setItem("crm_workflow_rules", JSON.stringify(rules));
  }, [rules]);

  useEffect(() => {
    localStorage.setItem("crm_automation_logs", JSON.stringify(automationLogs));
  }, [automationLogs]);

  const handleToggleRule = (id) => {
    setRules(rules.map(r => r.id === id ? { ...r, active: !r.active } : r));
  };

  const handleAddRule = (e) => {
    e.preventDefault();
    const newRule = {
      id: Date.now(),
      trigger: newTrigger,
      action: newAction,
      active: true,
      category: newCategory
    };
    setRules([...rules, newRule]);
    
    setToastMessage(`Workflow rule added successfully!`);
    setShowToast(true);
    setTimeout(() => setShowToast(false), 3000);
  };

  const handleDeleteRule = (id) => {
    setRules(rules.filter(r => r.id !== id));
  };

  const handleRunSimulation = () => {
    const matches = [];
    const nowStr = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) + " " + new Date().toLocaleDateString([], { month: 'short', day: 'numeric' });
    
    // Simulate finding matching cases
    const delayExceeds5 = orders.filter(isActionableDelay);

    if (rules.find(r => r.trigger === "Delay > 5 Days" && r.active) && delayExceeds5.length > 0) {
      const targetOrder = delayExceeds5[Math.floor(Math.random() * delayExceeds5.length)];
      matches.push({
        rule: "Delay > 5 Days",
        target: `Order #${targetOrder.OrderID} (${targetOrder.Customer || "VIP Client"})`,
        result: "SLA breach ticket auto-created"
      });
    }

    // CSAT < 2 simulation
    const lowCSAT = orders.filter(o => {
      const rating = Number(o.CustomerRating || o.CSAT || 5);
      return rating > 0 && rating <= 2;
    });
    if (rules.find(r => r.trigger === "CSAT < 2.0" && r.active) && lowCSAT.length > 0) {
      const targetOrder = lowCSAT[Math.floor(Math.random() * lowCSAT.length)];
      matches.push({
        rule: "CSAT < 2.0",
        target: `Order #${targetOrder.OrderID} (${targetOrder.Customer || "Client"})`,
        result: "Compensation review flag enabled"
      });
    }

    if (matches.length > 0) {
      const newLogs = matches.map((m, idx) => ({
        id: Date.now() + idx,
        timestamp: nowStr,
        rule: m.rule,
        target: m.target,
        result: m.result,
        channel: m.channel || "Internal"
      }));

      setAutomationLogs([...newLogs, ...automationLogs]);
      setToastMessage(`Scanned ${orders.length} orders. Triggered ${matches.length} automations!`);
    } else {
      setToastMessage(`Scanned ${orders.length} orders. All workflows are in compliance.`);
    }
    
    setShowToast(true);
    setTimeout(() => setShowToast(false), 3000);
  };

  return (
    <div className="flex flex-col gap-6">
      {showToast && (
        <div className="fixed bottom-8 right-8 bg-emerald-500 text-slate-950 px-6 py-3.5 rounded-xl shadow-xl shadow-emerald-950/20 font-bold z-50 flex items-center gap-2 animate-in fade-in slide-in-from-bottom-5">
          <Check size={18} />
          <span>{toastMessage}</span>
        </div>
      )}

      {/* Automation Statistics Summary */}
      <div className="grid grid-cols-2 sm:grid-cols-5 gap-4">
        {[
          { label: "Active Rules", val: rules.length + 8, color: "text-blue-400", bg: "bg-blue-500/5 border-blue-500/10" },
          { label: "Triggered Today", val: 48, color: "text-violet-400", bg: "bg-violet-500/5 border-violet-500/10" },
          { label: "Tickets Created", val: 16, color: "text-amber-400", bg: "bg-amber-500/5 border-amber-500/10" },
          { label: "Outreach Events", val: 8, color: "text-rose-400", bg: "bg-rose-500/5 border-rose-500/10" },
          { label: "Success Rate", val: "98%", color: "text-emerald-400", bg: "bg-emerald-500/5 border-emerald-500/10" }
        ].map((item, idx) => (
          <div key={idx} className={`p-4 text-center rounded-xl border ${item.bg}`}>
            <div className={`text-2xl font-extrabold tracking-tight ${item.color}`}>{item.val}</div>
            <div className="text-[10px] text-slate-400 uppercase font-bold tracking-wider mt-1">{item.label}</div>
          </div>
        ))}
      </div>

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Active Rules List */}
        <Card className="lg:col-span-2 border-slate-800 bg-slate-900/50 shadow-lg">
          <CardHeader className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-4 border-b border-slate-800/80">
            <div>
              <CardTitle className="text-lg font-bold flex items-center gap-2 text-slate-100">
                <span>🤖</span> Active Automation Workflows
              </CardTitle>
              <CardDescription className="text-xs text-slate-400 mt-1">
                Define conditional actions to execute automatically when specific operational event parameters are met.
              </CardDescription>
            </div>
            <Button 
              onClick={handleRunSimulation}
              size="sm"
              className="bg-violet-600 hover:bg-violet-700 text-white font-bold text-xs gap-1.5 self-start sm:self-auto"
            >
              <Zap size={14} />
              Run Workflows Now
            </Button>
          </CardHeader>

          <CardContent className="p-6 flex flex-col gap-4">
            {rules.map(rule => {
              const isHighlighted = rule.id === highlightRuleId;
              return (
                <div 
                  key={rule.id}
                  className={`flex flex-col sm:flex-row sm:items-center justify-between gap-4 p-4 rounded-xl border transition-all ${
                    isHighlighted 
                      ? "border-emerald-500 bg-emerald-950/20 shadow-md shadow-emerald-950/15" 
                      : rule.active 
                        ? "border-slate-800 bg-slate-950/40" 
                        : "border-slate-850 bg-slate-950/10 opacity-50"
                  }`}
                >
                  <div className="flex-1 min-w-0">
                    <div className="mb-2">
                      <Badge variant="outline" className="text-[10px] bg-slate-900 border-slate-800 text-slate-400 px-2 py-0.5">
                        {rule.category || "General"}
                      </Badge>
                    </div>
                    <div className="flex items-center flex-wrap gap-2 text-sm">
                      <Badge variant="purple" className="text-[10px] px-1.5 py-0">IF</Badge>
                      <strong className="text-slate-100 font-semibold">{rule.trigger}</strong>
                    </div>
                    <div className="flex items-center flex-wrap gap-2 text-xs mt-2.5">
                      <Badge variant="success" className="text-[10px] px-1.5 py-0">THEN</Badge>
                      <span className="text-slate-400">{rule.action}</span>
                    </div>
                  </div>

                  <div className="flex items-center justify-end gap-4 border-t sm:border-t-0 border-slate-800 pt-3 sm:pt-0">
                    <button 
                      onClick={() => handleToggleRule(rule.id)}
                      className="text-slate-400 hover:text-slate-200 transition-colors focus:outline-none"
                    >
                      {rule.active ? (
                        <ToggleRight className="text-violet-500 w-9 h-9" />
                      ) : (
                        <ToggleLeft className="text-slate-600 w-9 h-9" />
                      )}
                    </button>
                    <Button 
                      variant="ghost" 
                      size="icon"
                      onClick={() => handleDeleteRule(rule.id)}
                      className="text-slate-500 hover:text-rose-400 hover:bg-rose-950/20 w-8 h-8 rounded-lg"
                    >
                      <Trash2 size={15} />
                    </Button>
                  </div>
                </div>
              );
            })}
          </CardContent>
        </Card>

        {/* Rule Builder Form */}
        <Card className="border-slate-800 bg-slate-900/50 shadow-lg h-fit">
          <CardHeader className="pb-4 border-b border-slate-800/80">
            <CardTitle className="text-lg font-bold flex items-center gap-2 text-slate-100">
              <span>➕</span> Create Custom Rule
            </CardTitle>
            <CardDescription className="text-xs text-slate-400 mt-1">
              Configure condition logic triggers and associate target resolution responses.
            </CardDescription>
          </CardHeader>

          <CardContent className="p-6">
            <form onSubmit={handleAddRule} className="flex flex-col gap-4">
              <div className="flex flex-col gap-1.5">
                <label className="text-xs font-semibold text-slate-300">Trigger Condition (IF)</label>
                <select 
                  value={newTrigger} 
                  onChange={(e) => setNewTrigger(e.target.value)}
                  className="bg-slate-950 border border-slate-850 text-slate-200 rounded-lg p-2.5 text-xs focus:outline-none focus:ring-1 focus:ring-violet-500 w-full"
                >
                  <option value="Delay > 3 Days">Delay exceeds 3 Days</option>
                  <option value="Delay > 5 Days">Delay exceeds 5 Days</option>
                  <option value="Delay > 7 Days">Delay exceeds 7 Days</option>
                  <option value="CSAT < 2.0">CSAT Score falls below 2.0</option>
                  <option value="CSAT < 3.0">CSAT Score falls below 3.0</option>
                  <option value="Order Value > ₹50,000">Order Value exceeds ₹50,000</option>
                </select>
              </div>

              <div className="flex flex-col gap-1.5">
                <label className="text-xs font-semibold text-slate-300">Resolution Action (THEN)</label>
                <select 
                  value={newAction} 
                  onChange={(e) => setNewAction(e.target.value)}
                  className="bg-slate-950 border border-slate-850 text-slate-200 rounded-lg p-2.5 text-xs focus:outline-none focus:ring-1 focus:ring-violet-500 w-full"
                >
                  <option value="Create Support Ticket">Auto-create Support Ticket</option>
                  <option value="Trigger Customer Outreach Alert">Trigger Retention Outreach Notification</option>
                  <option value="Flag for Executive Compensation Review">Flag for Compensation Refund Review</option>
                  <option value="Escalate to VIP Support">Assign to VIP Priority Support</option>
                  <option value="Blacklist Carrier Route">Flag Courier Route SLA Breach</option>
                  <option value="Customer Outreach (Email)">Customer Outreach (Email)</option>
                  <option value="Customer Outreach (SMS)">Customer Outreach (SMS)</option>
                  <option value="Courier Escalation (WhatsApp)">Courier Escalation (WhatsApp)</option>
                </select>
              </div>

              <div className="flex flex-col gap-1.5">
                <label className="text-xs font-semibold text-slate-300">Workflow Category</label>
                <select 
                  value={newCategory} 
                  onChange={(e) => setNewCategory(e.target.value)}
                  className="bg-slate-950 border border-slate-850 text-slate-200 rounded-lg p-2.5 text-xs focus:outline-none focus:ring-1 focus:ring-violet-500 w-full"
                >
                  <option value="CRM">CRM</option>
                  <option value="Retention">Retention</option>
                  <option value="Logistics">Logistics</option>
                  <option value="Customer Experience">Customer Experience</option>
                </select>
              </div>

              <Button type="submit" className="bg-violet-600 hover:bg-violet-700 text-white font-bold text-xs mt-2 w-full py-2.5">
                Save Automation Rule
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>

      {/* Triggered Logs History */}
      <Card className="border-slate-800 bg-slate-900/50 shadow-lg">
        <CardHeader className="pb-4 border-b border-slate-800/80">
          <CardTitle className="text-lg font-bold flex items-center gap-2 text-slate-100">
            <span>📝</span> Recent Automations Triggered
          </CardTitle>
          <CardDescription className="text-xs text-slate-400 mt-1">
            Telemetry log detailing instances where automated rules triggered system corrections.
          </CardDescription>
        </CardHeader>

        <CardContent className="p-0">
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-slate-300">
              <thead>
                <tr className="border-b border-slate-800 text-left text-slate-400 font-semibold bg-slate-950/20">
                  <th className="p-4">Timestamp</th>
                  <th className="p-4">Rule Triggered</th>
                  <th className="p-4">Target Shipment</th>
                  <th className="p-4">Executed Action Result</th>
                  <th className="p-4">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/50">
                {(showAllLogs ? automationLogs : automationLogs.slice(0, 10)).map(log => {
                  const isHighlighted = highlightTarget && log.target.toLowerCase().includes(highlightTarget.toLowerCase());
                  return (
                    <tr 
                      key={log.id} 
                      className={`transition-colors hover:bg-slate-800/30 ${
                        isHighlighted ? "bg-emerald-950/15 border-l-2 border-l-emerald-500" : ""
                      }`}
                    >
                      <td className="p-4 text-slate-400">{log.timestamp}</td>
                      <td className="p-4 font-bold text-violet-400">{log.rule}</td>
                      <td className="p-4 font-bold text-slate-200">{log.target}</td>
                      <td className="p-4">
                        <div className="flex items-center gap-2">
                          <span className="text-slate-300">{log.result}</span>
                          {log.channel === "Email" && <Badge variant="blue" className="text-[9px] px-1 py-0 font-medium">Email</Badge>}
                          {log.channel === "WhatsApp" && <Badge variant="success" className="text-[9px] px-1 py-0 font-medium">WhatsApp</Badge>}
                          {log.channel === "SMS" && <Badge variant="warning" className="text-[9px] px-1 py-0 font-medium">SMS</Badge>}
                        </div>
                      </td>
                      <td className="p-4">
                        <Badge variant="success" className="text-[9px] px-1.5 py-0 font-bold uppercase tracking-wider">Success</Badge>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          
          {automationLogs.length > 10 && (
            <div className="p-4 border-t border-slate-800/80 flex justify-center bg-slate-950/10">
              <Button 
                variant="ghost" 
                size="sm" 
                onClick={() => setShowAllLogs(p => !p)}
                className="text-xs text-slate-400 hover:text-slate-200"
              >
                {showAllLogs ? (
                  <>▲ Show Top 10 Only</>
                ) : (
                  <>▼ View All {automationLogs.length} Triggered Automations</>
                )}
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
