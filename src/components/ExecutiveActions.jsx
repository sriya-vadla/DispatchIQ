import React, { useState, useEffect } from "react";
import { PhoneCall, AlertTriangle, UserPlus, Mail, CheckCircle, Check, ChevronLeft, Users } from "lucide-react";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogDescription } from "./ui/dialog";
import { Button } from "./ui/button";
import { Card, CardContent } from "./ui/card";
import { Badge } from "./ui/badge";

export default function ExecutiveActions({ onActionTrigger, loggedInUser }) {
  // Load completed actions from localStorage
  const [completed, setCompleted] = useState(() => {
    const saved = localStorage.getItem("crm_executive_actions_completed");
    return saved ? JSON.parse(saved) : {
      "call-amit": false,
      "escalate-delhivery": false,
      "assign-rahul": false,
      "issue-coupon": false
    };
  });

  // Modal for Rahul West Region assignment
  const [showAssignModal, setShowAssignModal] = useState(false);
  const [toastMessage, setToastMessage] = useState("");

  useEffect(() => {
    localStorage.setItem("crm_executive_actions_completed", JSON.stringify(completed));
  }, [completed]);

  const toggleComplete = (id, e) => {
    e.stopPropagation(); // prevent triggering the action scroll/filters when checking off
    if (loggedInUser?.role === "Business Analyst") {
      setToastMessage("Read-only access: Business Analysts cannot modify action items.");
      setTimeout(() => {
        setToastMessage("");
      }, 3000);
      return;
    }
    setCompleted(prev => ({
      ...prev,
      [id]: !prev[id]
    }));
  };

  const handleActionClick = (id) => {
    if (loggedInUser?.role === "Business Analyst") {
      setToastMessage("Read-only access: Business Analysts cannot trigger executive actions.");
      setTimeout(() => {
        setToastMessage("");
      }, 3000);
      return;
    }
    if (id === "assign-rahul") {
      setShowAssignModal(true);
      return;
    }
    // Trigger scroll and filter changes in parent Dashboard
    if (onActionTrigger) {
      onActionTrigger(id);
    }
  };

  const handleConfirmAssignment = () => {
    setCompleted(prev => ({
      ...prev,
      "assign-rahul": true
    }));
    setShowAssignModal(false);
    
    // Show premium toast notification
    setToastMessage("Rahul has been successfully reassigned to West Region Operations.");
    setTimeout(() => {
      setToastMessage("");
    }, 4000);
  };

  const actionItems = [
    {
      id: "call-amit",
      title: "Call Amit Kumar",
      subtitle: "Revenue at Risk: ₹90,000",
      description: "ORD1270 & ORD1273 delayed. Spoke to cargo? Call client directly.",
      badge: "₹90k Risk",
      badgeVariant: "destructive",
      icon: <PhoneCall size={18} className="text-slate-400" />
    },
    {
      id: "escalate-delhivery",
      title: "Escalate Delhivery SLA",
      subtitle: "7 Active Breaches",
      description: "Delhivery logistics cluster has 7 active delays. Route official warning ticket.",
      badge: "7 Breaches",
      badgeVariant: "warning",
      icon: <AlertTriangle size={18} className="text-slate-400" />
    },
    {
      id: "assign-rahul",
      title: "Assign Rahul to West Region",
      subtitle: "West Dispatcher Overload (34%)",
      description: "West region delay density is critical. Assign Rahul to west region dispatcher team.",
      badge: "Dispatch Load",
      badgeVariant: "purple",
      icon: <UserPlus size={18} className="text-slate-400" />
    },
    {
      id: "issue-coupon",
      title: "Issue Retention Coupon",
      subtitle: "Goodwill Compensation",
      description: "Protect customer relationship by pre-approving goodwill coupons for delayed orders.",
      badge: "SLA Protection",
      badgeVariant: "secondary",
      icon: <Mail size={18} className="text-slate-400" />
    }
  ];

  return (
    <div className="pb-5">
      <div className="flex flex-col gap-3">
        {actionItems.map(action => (
          <Card 
            key={action.id} 
            className={`border-slate-800 bg-slate-900/50 hover:border-violet-500/30 transition-all cursor-pointer ${
              completed[action.id] ? "opacity-60 border-l-2 border-l-emerald-500" : "border-l-2 border-l-transparent"
            }`}
            onClick={() => handleActionClick(action.id)}
          >
            <CardContent className="p-4 flex flex-col gap-3">
              <div className="flex justify-between items-start gap-4">
                <div className="flex items-center gap-2.5">
                  <div className="text-slate-400">
                    {action.icon}
                  </div>
                  <h4 className="text-xs font-bold text-slate-200 flex items-center gap-1.5">
                    {action.title}
                    {completed[action.id] && <CheckCircle size={14} className="text-emerald-500" />}
                  </h4>
                </div>
                <Badge variant={action.badgeVariant} className="text-[9px] font-medium py-0 px-1.5">
                  {action.badge}
                </Badge>
              </div>
              
              <div>
                <p className="text-[10px] font-bold text-slate-400">
                  {action.subtitle}
                </p>
                <p className="text-[10px] text-slate-500 leading-relaxed mt-1">
                  {action.description}
                </p>
              </div>
              
              <div className="flex justify-between items-center mt-1">
                <Button 
                  variant="outline"
                  size="sm"
                  onClick={(e) => toggleComplete(action.id, e)}
                  className={`h-7 text-[10px] px-2.5 flex items-center gap-1.5 font-bold ${
                    completed[action.id] 
                      ? "border-emerald-500/30 text-emerald-500 hover:text-emerald-400 bg-emerald-950/10 hover:bg-emerald-950/20" 
                      : "border-slate-800 text-slate-400 hover:text-slate-200 hover:bg-slate-850"
                  }`}
                >
                  {completed[action.id] ? (
                    <><Check size={12} strokeWidth={3} /> Completed</>
                  ) : (
                    "Mark as Done"
                  )}
                </Button>
                
                <div className="text-violet-400 text-[10px] flex items-center gap-1 font-bold hover:text-violet-300">
                  Take Action <ChevronLeft size={12} className="rotate-180" />
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Workload Balance Dialog */}
      <Dialog open={showAssignModal} onOpenChange={setShowAssignModal}>
        <DialogContent className="max-w-[500px] bg-slate-900 border border-slate-800 text-slate-100 p-0 overflow-hidden">
          <DialogHeader className="p-6 pb-4 border-b border-slate-800 bg-slate-900/55">
            <DialogTitle className="flex items-center gap-2 text-base font-bold text-slate-100">
              <Users size={18} className="text-purple-400" />
              <span>Workload Balance Assignment</span>
            </DialogTitle>
            <DialogDescription className="text-xs text-slate-400">
              Reassign active personnel to load-balance critical logistics zones.
            </DialogDescription>
          </DialogHeader>

          <div className="p-6 flex flex-col gap-4">
            <p className="text-xs text-slate-300 leading-relaxed">
              You are assigning <strong className="text-slate-100 font-semibold">Rahul Sharma (Sales Executive)</strong> to the <strong className="text-slate-100 font-semibold">West Region dispatcher team</strong>.
            </p>
            <div className="bg-purple-950/25 border border-purple-900/30 rounded-xl p-4 text-[10px] text-purple-300 leading-relaxed">
              <strong className="text-purple-200">Density Insight:</strong> West region represents <strong className="text-purple-200">34%</strong> of all active actionable delays. Moving Rahul to dispatch logistics operations will rebalance workload levels by 15%.
            </div>
            <p className="text-[10px] text-slate-500 leading-tight">
              This operation will log a record in operations planning and mark this action as completed.
            </p>
          </div>

          <div className="p-4 border-t border-slate-800 bg-slate-900/50 flex justify-end gap-3">
            <Button variant="secondary" size="sm" onClick={() => setShowAssignModal(false)}>Cancel</Button>
            <Button size="sm" className="bg-purple-600 hover:bg-purple-700 text-white font-semibold" onClick={handleConfirmAssignment}>Confirm Assignment</Button>
          </div>
        </DialogContent>
      </Dialog>

      {/* Premium Toast Notification */}
      {toastMessage && (
        <div className="fixed bottom-8 right-8 bg-slate-950 border border-purple-500/30 text-slate-200 py-3.5 px-5 rounded-xl shadow-2xl z-[9999] flex items-center gap-3 animate-in slide-in-from-bottom duration-350">
          <div className="w-6 h-6 rounded-full bg-purple-500/10 border border-purple-500/20 flex items-center justify-center text-purple-400 shrink-0">
            <Check size={12} strokeWidth={3} />
          </div>
          <span className="text-xs font-semibold">{toastMessage}</span>
        </div>
      )}

    </div>
  );
}
