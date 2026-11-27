import React from "react";
import { Activity, AlertTriangle, CheckCircle } from "lucide-react";
import { isActionableDelay } from "../utils/delayHelpers";
import { Card, CardContent } from "./ui/card";

export default function KPICards({ orders = [], activeSubTab = "" }) {
  // 1. Total Booked Revenue
  const totalRevenue = orders.reduce((sum, o) => sum + (Number(o.OrderValue) || 0), 0);

  // 2. Delayed Orders (SLA Breaches)
  const delayedOrders = orders.filter(isActionableDelay);
  const slaBreaches = delayedOrders.length;

  // 3. Revenue At Risk
  const revenueAtRisk = delayedOrders.reduce((sum, o) => sum + (Number(o.OrderValue) || 0), 0);
  const affectedCustomers = new Set(delayedOrders.map(o => o.Customer).filter(Boolean)).size;

  // 4. Fulfillment Rate
  const deliveredCount = orders.filter(o => o.Status?.trim().toLowerCase() === "delivered").length;
  const fulfillmentRate = orders.length > 0 ? ((deliveredCount / orders.length) * 100).toFixed(1) : "0.0";

  const formatRevenue = (val) => {
    if (val >= 10000000) return `₹${(val / 10000000).toFixed(2)}Cr`;
    if (val >= 100000) return `₹${(val / 100000).toFixed(2)}L`;
    return `₹${val.toLocaleString()}`;
  };

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      
      {/* CARD 1: REVENUE */}
      <Card 
        id="revenue-card" 
        className={`border-slate-800 bg-slate-900/50 shadow-md cursor-pointer transition-all duration-300 ${
          activeSubTab === "revenue" 
            ? "border-emerald-500 shadow-emerald-500/20 scale-[1.02] bg-emerald-950/5" 
            : "hover:border-slate-700"
        }`}
      >
        <CardContent className="p-5 flex flex-col justify-between h-full gap-3">
          <div className="flex justify-between items-start gap-4">
            <div>
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Revenue</span>
              <p className="text-xl font-extrabold text-emerald-450 tracking-tight mt-1">{formatRevenue(totalRevenue)}</p>
            </div>
            <div className="w-8 h-8 rounded-lg bg-emerald-500/10 border border-emerald-500/20 flex items-center justify-center text-emerald-450 shrink-0">
              <Activity size={16} strokeWidth={2.5} />
            </div>
          </div>
          <span className="text-[9px] text-slate-500">
            <strong className="text-emerald-400 font-semibold">Overall sales</strong> booking value
          </span>
        </CardContent>
      </Card>

      {/* CARD 2: REVENUE AT RISK */}
      <Card 
        id="risk-card" 
        className={`border-slate-800 bg-slate-900/50 shadow-md cursor-pointer transition-all duration-300 ${
          activeSubTab === "risk" 
            ? "border-rose-500 shadow-rose-500/20 scale-[1.02] bg-rose-950/5" 
            : "hover:border-slate-700"
        }`}
      >
        <CardContent className="p-5 flex flex-col justify-between h-full gap-3">
          <div className="flex justify-between items-start gap-4">
            <div>
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Revenue At Risk</span>
              <p className="text-xl font-extrabold text-rose-400 tracking-tight mt-1">{formatRevenue(revenueAtRisk)}</p>
            </div>
            <div className="w-8 h-8 rounded-lg bg-rose-500/10 border border-rose-500/20 flex items-center justify-center text-rose-450 shrink-0">
              <AlertTriangle size={16} strokeWidth={2.5} />
            </div>
          </div>
          <span className="text-[9px] text-slate-500">
            <strong className="text-rose-400 font-bold">{affectedCustomers} Accounts Affected</strong>
          </span>
        </CardContent>
      </Card>

      {/* CARD 3: SLA BREACHES */}
      <Card 
        id="breaches-card" 
        className={`border-slate-800 bg-slate-900/50 shadow-md cursor-pointer transition-all duration-300 ${
          activeSubTab === "breaches" 
            ? "border-amber-500 shadow-amber-500/20 scale-[1.02] bg-amber-950/5" 
            : "hover:border-slate-700"
        }`}
      >
        <CardContent className="p-5 flex flex-col justify-between h-full gap-3">
          <div className="flex justify-between items-start gap-4">
            <div>
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">SLA Breaches</span>
              <p className="text-xl font-extrabold text-amber-400 tracking-tight mt-1">{slaBreaches.toLocaleString()}</p>
            </div>
            <div className="w-8 h-8 rounded-lg bg-amber-500/10 border border-amber-500/20 flex items-center justify-center text-amber-400 shrink-0">
              <CheckCircle size={16} strokeWidth={2.5} />
            </div>
          </div>
          <span className="text-[9px] text-slate-500">
            <strong className="text-amber-300 font-semibold">Active delayed</strong> order count
          </span>
        </CardContent>
      </Card>

      {/* CARD 4: FULFILLMENT RATE */}
      <Card 
        id="fulfillment-card" 
        className={`border-slate-800 bg-slate-900/50 shadow-md cursor-pointer transition-all duration-300 ${
          activeSubTab === "fulfillment" 
            ? "border-purple-500 shadow-purple-500/20 scale-[1.02] bg-purple-950/5" 
            : "hover:border-slate-700"
        }`}
      >
        <CardContent className="p-5 flex flex-col justify-between h-full gap-3">
          <div className="flex justify-between items-start gap-4">
            <div>
              <span className="text-[10px] text-slate-500 uppercase font-bold tracking-wider">Fulfillment Rate</span>
              <p className="text-xl font-extrabold text-violet-400 tracking-tight mt-1">{fulfillmentRate}%</p>
            </div>
            <div className="w-8 h-8 rounded-lg bg-violet-500/10 border border-violet-500/20 flex items-center justify-center text-violet-400 shrink-0">
              <CheckCircle size={16} strokeWidth={2.5} />
            </div>
          </div>
          <span className="text-[9px] text-slate-500">
            <strong className="text-violet-300 font-semibold">Delivered orders</strong> ratio
          </span>
        </CardContent>
      </Card>

    </div>
  );
}
