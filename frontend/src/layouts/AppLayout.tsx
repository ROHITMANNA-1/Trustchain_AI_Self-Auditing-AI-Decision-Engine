import React from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  LayoutDashboard,
  PlusCircle,
  ShieldCheck,
  BarChart3,
  Database,
  LogOut,
  AlertTriangle,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";

const navItems = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/decisions/new", label: "New Decision", icon: PlusCircle },
  { to: "/audit", label: "Audit Explorer", icon: ShieldCheck },
  { to: "/analytics", label: "Analytics & Calibration", icon: BarChart3 },
  { to: "/datasets", label: "Real-World Datasets", icon: Database },
];

export function AppLayout() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/auth");
  };

  return (
    <div className="flex min-h-screen bg-[#070B14] text-slate-100">
      <aside className="hidden w-64 flex-col border-r border-slate-800/80 bg-[#0B1120] md:flex">
        <div className="flex h-16 items-center gap-2.5 border-b border-slate-800/80 px-6">
          <ShieldCheck className="h-6 w-6 text-cyan-400" />
          <Link to="/" className="text-lg font-semibold tracking-tight text-white">
            TrustChain <span className="text-cyan-400">AI</span>
          </Link>
        </div>

        <nav className="flex-1 space-y-1 p-4">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition ${
                    isActive
                      ? "bg-cyan-500/10 text-cyan-300 border border-cyan-500/20"
                      : "text-slate-400 hover:bg-slate-800/60 hover:text-slate-200"
                  }`
                }
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </NavLink>
            );
          })}
        </nav>

        <div className="border-t border-slate-800/80 p-4">
          <div className="mb-3 rounded-lg bg-slate-900/90 p-3 text-xs">
            <div className="font-medium text-slate-200">{user?.full_name}</div>
            <div className="text-slate-400 truncate">{user?.email}</div>
            <div className="mt-1 inline-block rounded bg-cyan-500/15 px-1.5 py-0.5 text-[10px] font-semibold text-cyan-300">
              {user?.role} · {user?.organization_name || "Org"}
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="flex w-full items-center justify-center gap-2 rounded-lg border border-slate-700/80 px-3 py-2 text-xs font-medium text-slate-300 hover:bg-slate-800"
          >
            <LogOut className="h-3.5 w-3.5" />
            Sign Out
          </button>
        </div>
      </aside>

      <div className="flex flex-1 flex-col">
        <header className="flex items-center justify-between border-b border-slate-800/80 bg-[#0B1120]/70 px-6 py-3 backdrop-blur">
          <div className="flex items-center gap-2 text-xs text-amber-300/90">
            <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
            <span>
              Decision-support & research demonstration platform — not a validated autonomous lending or insurance authority.
            </span>
          </div>
          <Link
            to="/decisions/new"
            className="rounded-lg bg-cyan-500 px-3.5 py-1.5 text-xs font-semibold text-slate-950 hover:bg-cyan-400"
          >
            + Evaluate Decision
          </Link>
        </header>

        <main className="flex-1 p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
