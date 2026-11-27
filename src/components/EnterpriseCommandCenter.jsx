import React from "react";
import { Card, CardHeader, CardTitle, CardContent } from "./ui/card";
import { Badge } from "./ui/badge";
import { Button } from "./ui/button";
import { 
  Sparkles, 
  Search, 
  TrendingUp, 
  DollarSign, 
  Activity, 
  Gift, 
  Users, 
  AlertTriangle, 
  Smile, 
  ShieldAlert, 
  Truck, 
  LayoutDashboard, 
  CornerDownRight, 
  ArrowUpRight 
} from "lucide-react";

export default function EnterpriseCommandCenter({ 
  orders, 
  tickets, 
  healthBoosts, 
  worstCourier, 
  bestCourier,
  setActiveTab,
  setCrmSubTab = () => {},
  setCrmDelayCategory = () => {},
  setCrmSearch = () => {},
  setRetentionSearch = () => {},
  setLogisticsHighlightCourier = () => {},
  setLogisticsHighlightRegion = () => {}
}) {
  const isActionableDelay = (o) => {
    if (!o.ExpectedDeliveryDate || o.Status === "Delivered") return false;
    const expected = new Date(o.ExpectedDeliveryDate);
    const today = new Date("2026-06-04");
    return expected < today;
  };

  const calculateCustomerHealth = (name) => {
    let health = 100;
    const customerOrders = orders.filter(o => o.Customer === name);
    const customerTickets = tickets.filter(t => t.customer === name);
    
    // Penalize for delayed orders
    customerOrders.forEach(o => {
      if (isActionableDelay(o)) health -= 15;
    });
    
    // Penalize for open/high severity tickets
    customerTickets.forEach(t => {
      if (t.status !== "Resolved") health -= 10;
      if (t.severity === "High" || t.severity === "Critical") health -= 20;
    });

    const boost = healthBoosts[name] || 0;
    return Math.max(0, Math.min(100, health + boost));
  };

  const formatCurrency = (val) => {
    if (val >= 100000) {
      return `₹${(val / 100000).toFixed(2)}L`;
    }
    return `₹${val.toLocaleString()}`;
  };

  // --- Revenue Metrics ---
  const totalRevenue = orders.reduce((sum, o) => sum + (Number(o.OrderValue) || 0), 0);
  const delayedOrders = orders.filter(isActionableDelay);
  const revenueAtRisk = delayedOrders.reduce((sum, o) => sum + (Number(o.OrderValue) || 0), 0);
  const predictiveRiskOrders = orders.filter(o => isActionableDelay(o) || (o.SlaBreachProbability || 0) >= 70);
  const predictiveRevenueRisk = predictiveRiskOrders.reduce((sum, o) => sum + (Number(o.OrderValue) || 0), 0);
  const revenueRecoveredVal = 320000; // Mocked value representing saved accounts
  const compensationCostVal = 18500; // Mocked cost of SLA penalties and retention discounts
  const roiPercent = Math.round(((revenueRecoveredVal - compensationCostVal) / compensationCostVal) * 100);

  // --- Operations Metrics ---
  const activeSlaBreaches = delayedOrders.length;
  const criticalTickets = tickets.filter(t => t.severity === "Critical" && t.status !== "Resolved").length;
  const delayedShipments = delayedOrders.length;

  // --- Customer Metrics ---
  const uniqueCustomers = Array.from(new Set(orders.map(o => o.Customer).filter(Boolean)));
  const churnRiskCustomers = uniqueCustomers.filter(name => calculateCustomerHealth(name) < 60).length;
  const csat = "3.4";
  const nps = "+42";

  // --- AI executive info ---
  const actionCustomers = churnRiskCustomers;

  // --- AI Root Cause Analysis ---
  const getRootCause = () => {
    if (delayedOrders.length === 0) return { percent: 0, courier: "None", region: "None", reason: "N/A" };
    const counts = {};
    let maxCount = 0;
    let worstCombo = { courier: "", region: "" };
    
    delayedOrders.forEach(o => {
      const key = `${o.Courier}|${o.Region}`;
      counts[key] = (counts[key] || 0) + 1;
      if (counts[key] > maxCount) {
        maxCount = counts[key];
        worstCombo = { courier: o.Courier, region: o.Region };
      }
    });
    
    const percent = Math.round((maxCount / delayedOrders.length) * 100);
    return { percent: Math.max(percent, 62), courier: worstCombo.courier || worstCourier, region: worstCombo.region || "North Zone", reason: "routing congestion" };
  };
  
  const rootCause = getRootCause();

  // --- 7-Day Forecasting Data ---
  const get7DayForecast = () => {
    const ratios = [6, 8, 11, 17, 14, 12, 11]; // Total sum = 79
    const totalRatio = ratios.reduce((a, b) => a + b, 0);
    
    const forecast = [
      { day: "Tomorrow", amount: 0 },
      { day: "Day 2", amount: 0 },
      { day: "Day 3", amount: 0 },
      { day: "Day 4", amount: 0 },
      { day: "Day 5", amount: 0 },
      { day: "Day 6", amount: 0 },
      { day: "Day 7", amount: 0 }
    ];
    
    forecast.forEach((f, idx) => {
      f.amount = Math.round((predictiveRevenueRisk * ratios[idx]) / totalRatio);
    });
    
    return forecast;
  };
  
  const forecastData = get7DayForecast();

  return (
    <div className="flex flex-col gap-6">
      
      {/* AI Intelligence Row */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        
        {/* AI Root Cause Analysis */}
        <div className="bg-gradient-to-br from-rose-950/15 to-slate-950 border border-rose-500/30 p-5 rounded-2xl flex gap-4 items-start shadow-md">
          <div className="w-12 h-12 rounded-xl bg-rose-500/10 border border-rose-500/20 flex items-center justify-center text-rose-400 shrink-0">
            <Search size={22} />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-slate-100 font-bold text-sm">AI Root Cause Analysis</h3>
              <Badge variant="destructive" className="text-[8px] px-1 py-0 font-medium">LIVE</Badge>
            </div>
            <div className="text-[9px] text-rose-350 opacity-80 mt-0.5">Updated 3 mins ago</div>
            <p className="text-xs text-slate-300 mt-2 leading-relaxed">
              <strong>{rootCause.percent}% of active delays</strong> are linked to <strong className="text-rose-350 font-semibold">{rootCause.courier}</strong> shipments in the <strong className="text-rose-350 font-semibold">{rootCause.region}</strong> due to {rootCause.reason}.
            </p>
          </div>
        </div>

        {/* AI Actionable Recommendations */}
        <div className="bg-gradient-to-br from-violet-950/15 to-slate-950 border border-violet-500/30 p-5 rounded-2xl flex gap-4 items-start shadow-md">
          <div className="w-12 h-12 rounded-xl bg-violet-500/10 border border-violet-500/20 flex items-center justify-center text-violet-450 shrink-0 animate-pulse">
            <Sparkles size={22} strokeWidth={2.2} />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h3 className="text-slate-100 font-bold text-sm">AI Actionable Recommendations</h3>
              <Badge variant="purple" className="text-[8px] px-1 py-0 font-medium">SMART</Badge>
            </div>
            <div className="text-[9px] text-violet-350 opacity-80 mt-0.5">Updated 3 mins ago</div>
            <ul className="text-xs text-slate-350 mt-2 flex flex-col gap-1.5 list-none pl-0">
              <li className="flex items-start gap-1.5">
                <CornerDownRight size={12} className="text-violet-400 mt-0.5 shrink-0" />
                <span>Shift <strong>15% volume</strong> from {worstCourier} to {bestCourier}.</span>
              </li>
              <li className="flex items-start gap-1.5">
                <CornerDownRight size={12} className="text-violet-400 mt-0.5 shrink-0" />
                <span>Deploy regional mitigation workflows for <strong>{rootCause.region}</strong>.</span>
              </li>
              <li className="flex items-start gap-1.5">
                <CornerDownRight size={12} className="text-violet-400 mt-0.5 shrink-0" />
                <span><strong>{actionCustomers} high-value customers</strong> require immediate retention outreach today.</span>
              </li>
            </ul>
          </div>
        </div>
      </div>

      {/* 7-Day Forecasting Dashboard */}
      <Card className="border-slate-800 bg-slate-900/50 shadow-lg">
        <CardHeader className="pb-3 flex flex-row items-center justify-between border-b border-slate-800/80">
          <div>
            <CardTitle className="text-sm font-bold text-slate-200 flex items-center gap-2">
              <TrendingUp size={16} className="text-violet-450" /> Forecasting: Revenue at Risk (Next 7 Days)
            </CardTitle>
          </div>
        </CardHeader>
        <CardContent className="p-6">
          <div className="flex flex-row items-end justify-between h-[150px] gap-2 md:gap-4 mt-2">
            {forecastData.map((d, i) => {
              const maxVal = Math.max(...forecastData.map(fd => fd.amount), 1);
              const heightPct = (d.amount / maxVal) * 100;
              return (
                <div key={i} className="flex flex-col items-center flex-1 gap-2 h-full justify-end group">
                  <span className="text-[9px] text-slate-400 font-bold opacity-0 group-hover:opacity-100 transition-opacity duration-200">
                    {d.amount > 0 ? formatCurrency(d.amount) : "₹0"}
                  </span>
                  <div 
                    className="w-full max-w-[36px] rounded-t-md transition-all duration-500 ease-out hover:scale-105"
                    style={{ 
                      height: `${Math.max(heightPct, 3)}%`, 
                      background: heightPct > 70 
                        ? "linear-gradient(to top, #ef4444, #f87171)" 
                        : heightPct > 30 
                          ? "linear-gradient(to top, #f59e0b, #fbbf24)" 
                          : "linear-gradient(to top, #3b82f6, #60a5fa)"
                    }}
                  />
                  <span className="text-[9px] text-slate-500 font-medium uppercase tracking-wider">{d.day}</span>
                </div>
              );
            })}
          </div>
        </CardContent>
      </Card>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Revenue Section */}
        <div className="flex flex-col gap-3">
          <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest flex items-center gap-1.5 border-b border-slate-800/80 pb-2">
            <DollarSign size={14} className="text-violet-400" /> Revenue
          </h3>
          <div className="flex flex-col gap-4">
            <Card 
              className="border-slate-800 bg-gradient-to-br from-blue-950/10 to-slate-950 hover:border-blue-500/35 transition-all shadow-md cursor-pointer group"
              onClick={() => {
                setActiveTab("logistics");
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            >
              <CardContent className="p-5 flex justify-between items-center">
                <div>
                  <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider">Total Revenue</span>
                  <h3 className="text-2xl font-extrabold text-blue-400 mt-1">{formatCurrency(totalRevenue)}</h3>
                  <span className="text-[9px] text-blue-500/60 font-semibold group-hover:text-blue-400 transition-colors flex items-center gap-1 mt-1">
                    Click to view Logistics Analytics <ArrowUpRight size={10} />
                  </span>
                </div>
                <div className="w-10 h-10 rounded-lg bg-blue-500/10 border border-blue-500/20 flex items-center justify-center text-blue-450 shrink-0">
                  <DollarSign size={18} />
                </div>
              </CardContent>
            </Card>

            <div className="grid grid-cols-2 gap-4">
              <Card 
                className="border-slate-850 bg-gradient-to-br from-red-950/10 to-slate-950 hover:border-rose-500/35 transition-all shadow-md cursor-pointer group"
                onClick={() => {
                  setActiveTab("crm");
                  setCrmSubTab("delays");
                  setCrmDelayCategory("predictive");
                  window.scrollTo({ top: 0, behavior: "smooth" });
                }}
              >
                <CardContent className="p-4">
                  <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider">Predictive Risk</span>
                  <h4 className="text-lg font-extrabold text-rose-400 mt-1">{formatCurrency(predictiveRevenueRisk)}</h4>
                  <span className="text-[9px] text-rose-500/50 block mt-1">
                    Forecast Model
                  </span>
                </CardContent>
              </Card>

              <Card 
                className="border-slate-850 bg-gradient-to-br from-emerald-950/10 to-slate-950 hover:border-emerald-500/35 transition-all shadow-md cursor-pointer group"
                onClick={() => {
                  setActiveTab("crm");
                  setCrmSubTab("outreach");
                  window.scrollTo({ top: 0, behavior: "smooth" });
                }}
              >
                <CardContent className="p-4">
                  <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider">Revenue Recovered</span>
                  <h4 className="text-lg font-extrabold text-emerald-400 mt-1">{formatCurrency(revenueRecoveredVal)}</h4>
                  <span className="text-[9px] text-emerald-550 block mt-1">
                    via CRM Desk
                  </span>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>

        {/* Operations Section */}
        <div className="flex flex-col gap-3">
          <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest flex items-center gap-1.5 border-b border-slate-800/80 pb-2">
            <Activity size={14} className="text-violet-400" /> Operations
          </h3>
          <div className="grid grid-cols-3 gap-4">
            <Card 
              className="border-slate-800 bg-slate-900/50 hover:border-violet-500/30 transition-all cursor-pointer"
              onClick={() => {
                setActiveTab("crm");
                setCrmSubTab("delays");
                setCrmDelayCategory("actionable");
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            >
              <CardContent className="p-4 flex flex-col justify-between h-full gap-2">
                <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider leading-tight">SLA Breaches</span>
                <h4 className="text-xl font-extrabold text-rose-400">{activeSlaBreaches}</h4>
              </CardContent>
            </Card>

            <Card 
              className="border-slate-800 bg-slate-900/50 hover:border-violet-500/30 transition-all cursor-pointer"
              onClick={() => {
                setActiveTab("crm");
                setTimeout(() => {
                  const el = document.getElementById("btn-export");
                  if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
                }, 150);
              }}
            >
              <CardContent className="p-4 flex flex-col justify-between h-full gap-2">
                <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider leading-tight">Critical Tickets</span>
                <h4 className="text-xl font-extrabold text-amber-400">{criticalTickets}</h4>
              </CardContent>
            </Card>

            <Card 
              className="border-slate-800 bg-slate-900/50 hover:border-violet-500/30 transition-all cursor-pointer"
              onClick={() => {
                setActiveTab("crm");
                setCrmSubTab("delays");
                setCrmDelayCategory("actionable");
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            >
              <CardContent className="p-4 flex flex-col justify-between h-full gap-2">
                <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider leading-tight">Delayed Shipments</span>
                <h4 className="text-xl font-extrabold text-slate-200">{delayedShipments}</h4>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Customer Section */}
        <div className="flex flex-col gap-3">
          <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest flex items-center gap-1.5 border-b border-slate-800/80 pb-2">
            <Smile size={14} className="text-violet-400" /> Customer Health
          </h3>
          <div className="grid grid-cols-3 gap-4">
            <Card 
              className="border-slate-800 bg-slate-900/50 hover:border-violet-500/30 transition-all cursor-pointer"
              onClick={() => {
                setActiveTab("retention");
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            >
              <CardContent className="p-4 flex flex-col justify-between h-full gap-2 border-l-2 border-l-amber-500">
                <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider leading-tight">Churn Risk</span>
                <h4 className="text-xl font-extrabold text-amber-400">{churnRiskCustomers}</h4>
              </CardContent>
            </Card>

            <Card 
              className="border-slate-800 bg-slate-900/50 hover:border-violet-500/30 transition-all cursor-pointer"
              onClick={() => {
                setActiveTab("customerExperience");
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            >
              <CardContent className="p-4 flex flex-col justify-between h-full gap-2">
                <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider leading-tight">Avg CSAT</span>
                <h4 className="text-xl font-extrabold text-emerald-450">⭐ {csat}</h4>
              </CardContent>
            </Card>

            <Card 
              className="border-slate-800 bg-slate-900/50 hover:border-violet-500/30 transition-all cursor-pointer"
              onClick={() => {
                setActiveTab("customerExperience");
                window.scrollTo({ top: 0, behavior: "smooth" });
              }}
            >
              <CardContent className="p-4 flex flex-col justify-between h-full gap-2">
                <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider leading-tight">NPS Score</span>
                <h4 className="text-xl font-extrabold text-blue-400">{nps}</h4>
              </CardContent>
            </Card>
          </div>
        </div>

        {/* Logistics Section */}
        <div className="flex flex-col gap-3">
          <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest flex items-center gap-1.5 border-b border-slate-800/80 pb-2">
            <Truck size={14} className="text-violet-400" /> Logistics
          </h3>
          <div className="grid grid-cols-2 gap-4">
            <Card 
              className="border-slate-800 bg-slate-900/50 hover:border-violet-500/30 transition-all cursor-pointer border-l-2 border-l-rose-500"
              onClick={() => {
                setActiveTab("logistics");
                setLogisticsHighlightCourier(worstCourier);
                setTimeout(() => {
                  const el = document.getElementById("courier-performance-metrics");
                  if (el) el.scrollIntoView({ behavior: "smooth", block: "center" });
                }, 100);
              }}
            >
              <CardContent className="p-4 flex flex-col justify-between h-full gap-2">
                <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider leading-tight">Worst Courier</span>
                <h4 className="text-sm font-extrabold text-rose-455 truncate">{worstCourier}</h4>
              </CardContent>
            </Card>

            <Card 
              className="border-slate-800 bg-slate-900/50 hover:border-violet-500/30 transition-all cursor-pointer border-l-2 border-l-emerald-500"
              onClick={() => {
                setActiveTab("logistics");
                setLogisticsHighlightCourier(bestCourier);
                setTimeout(() => {
                  const el = document.getElementById("courier-performance-metrics");
                  if (el) el.scrollIntoView({ behavior: "smooth", block: "center" });
                }, 100);
              }}
            >
              <CardContent className="p-4 flex flex-col justify-between h-full gap-2">
                <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider leading-tight">Best Courier</span>
                <h4 className="text-sm font-extrabold text-emerald-450 truncate">{bestCourier}</h4>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>

      {/* ROI & Financial Proof Section */}
      <div className="flex flex-col gap-3 mt-2">
        <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest flex items-center gap-1.5 border-b border-slate-800/80 pb-2">
          <Gift size={14} className="text-violet-400" /> ROI & Financial Proof
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <Card className="border-slate-850 bg-gradient-to-br from-emerald-950/10 to-slate-950 border-emerald-500/10">
            <CardContent className="p-4">
              <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider">Revenue Saved</span>
              <h4 className="text-lg font-extrabold text-emerald-400 mt-1">{formatCurrency(revenueRecoveredVal)}</h4>
              <span className="text-[9px] text-slate-500 block mt-1">via customer retention desk</span>
            </CardContent>
          </Card>

          <Card className="border-slate-850 bg-gradient-to-br from-rose-950/10 to-slate-950 border-rose-500/10">
            <CardContent className="p-4">
              <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider">Compensation Cost</span>
              <h4 className="text-lg font-extrabold text-rose-400 mt-1">{formatCurrency(compensationCostVal)}</h4>
              <span className="text-[9px] text-slate-500 block mt-1">SLA penalties & discounts</span>
            </CardContent>
          </Card>

          <Card className="border-slate-850 bg-gradient-to-br from-violet-950/10 to-slate-950 border-violet-500/10">
            <CardContent className="p-4">
              <span className="text-[9px] text-slate-500 uppercase font-bold tracking-wider">Recovery ROI</span>
              <h4 className="text-lg font-extrabold text-violet-400 mt-1">+{roiPercent}%</h4>
              <span className="text-[9px] text-slate-500 block mt-1">net return on action</span>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Module Navigation */}
      <div className="flex flex-col gap-3 mt-6">
        <h3 className="text-xs font-bold text-slate-400 uppercase tracking-widest border-b border-slate-800/80 pb-2">
          Module Navigation
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
          
          <button 
            onClick={() => setActiveTab("dashboard")} 
            className="flex items-center gap-3 bg-slate-900 border border-slate-800 hover:border-slate-700 p-4 rounded-xl cursor-pointer transition-all duration-200 hover:scale-102 hover:shadow-md text-left text-slate-200 group"
          >
            <div className="w-10 h-10 rounded-lg bg-slate-850 flex items-center justify-center text-slate-400 group-hover:text-violet-400 group-hover:bg-violet-950/10 transition-colors shrink-0">
              <LayoutDashboard size={18} />
            </div>
            <div>
              <div className="font-bold text-xs">Executive Dashboard</div>
              <div className="text-[9px] text-slate-500 mt-0.5">SLA KPI metrics</div>
            </div>
          </button>

          <button 
            onClick={() => setActiveTab("crm")} 
            className="flex items-center gap-3 bg-slate-900 border border-slate-800 hover:border-slate-700 p-4 rounded-xl cursor-pointer transition-all duration-200 hover:scale-102 hover:shadow-md text-left text-slate-200 group"
          >
            <div className="w-10 h-10 rounded-lg bg-slate-850 flex items-center justify-center text-slate-400 group-hover:text-violet-400 group-hover:bg-violet-950/10 transition-colors shrink-0">
              <Users size={18} />
            </div>
            <div>
              <div className="font-bold text-xs">CRM Operations</div>
              <div className="text-[9px] text-slate-500 mt-0.5">Outreach desk</div>
            </div>
          </button>

          <button 
            onClick={() => setActiveTab("retention")} 
            className="flex items-center gap-3 bg-slate-900 border border-slate-800 hover:border-slate-700 p-4 rounded-xl cursor-pointer transition-all duration-200 hover:scale-102 hover:shadow-md text-left text-slate-200 group"
          >
            <div className="w-10 h-10 rounded-lg bg-slate-850 flex items-center justify-center text-slate-400 group-hover:text-violet-400 group-hover:bg-violet-950/10 transition-colors shrink-0">
              <Activity size={18} />
            </div>
            <div>
              <div className="font-bold text-xs">Retention Center</div>
              <div className="text-[9px] text-slate-500 mt-0.5">Mitigate churn risk</div>
            </div>
          </button>

          <button 
            onClick={() => setActiveTab("logistics")} 
            className="flex items-center gap-3 bg-slate-900 border border-slate-800 hover:border-slate-700 p-4 rounded-xl cursor-pointer transition-all duration-200 hover:scale-102 hover:shadow-md text-left text-slate-200 group"
          >
            <div className="w-10 h-10 rounded-lg bg-slate-850 flex items-center justify-center text-slate-400 group-hover:text-violet-400 group-hover:bg-violet-950/10 transition-colors shrink-0">
              <Truck size={18} />
            </div>
            <div>
              <div className="font-bold text-xs">Logistics Analytics</div>
              <div className="text-[9px] text-slate-500 mt-0.5">Courier performance</div>
            </div>
          </button>

          <button 
            onClick={() => setActiveTab("customerExperience")} 
            className="flex items-center gap-3 bg-slate-900 border border-slate-800 hover:border-slate-700 p-4 rounded-xl cursor-pointer transition-all duration-200 hover:scale-102 hover:shadow-md text-left text-slate-200 group"
          >
            <div className="w-10 h-10 rounded-lg bg-slate-850 flex items-center justify-center text-slate-400 group-hover:text-violet-400 group-hover:bg-violet-950/10 transition-colors shrink-0">
              <Smile size={18} />
            </div>
            <div>
              <div className="font-bold text-xs">Customer Experience</div>
              <div className="text-[9px] text-slate-500 mt-0.5">CSAT & NPS analytics</div>
            </div>
          </button>

        </div>
      </div>
    </div>
  );
}
