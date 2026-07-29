"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV_ITEMS = [
  { href: "/avatar", label: "Operator", icon: "◈" },
  { href: "/docs", label: "Documentation", icon: "◉" },
  { href: "/admin", label: "Settings", icon: "◐" },
];

export default function PlatformLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const pathname = usePathname();

  return (
    <div className="flex h-screen bg-[#050508]">
      {/* Sidebar */}
      <aside className="flex w-56 flex-col border-r border-slate-800/60 bg-slate-950">
        <div className="flex items-center gap-2 border-b border-slate-800/60 px-4 py-3">
          <div className="h-2 w-2 rounded-full bg-blue-500" />
          <span className="text-xs font-bold tracking-wider text-slate-300 uppercase">
            salti8
          </span>
        </div>
        <nav className="flex-1 px-2 py-3 space-y-1">
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            return (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-2 rounded-md px-3 py-2 text-xs font-medium transition-colors ${
                  active
                    ? "bg-blue-600/10 text-blue-300 border border-blue-800/30"
                    : "text-slate-400 hover:bg-slate-900 hover:text-slate-200"
                }`}
              >
                <span className="text-slate-600">{item.icon}</span>
                {item.label}
              </Link>
            );
          })}
        </nav>
        <div className="border-t border-slate-800/60 px-4 py-3">
          <div className="flex items-center gap-2">
            <div className="h-6 w-6 rounded-full bg-slate-800 flex items-center justify-center text-[10px] text-slate-400">
              R
            </div>
            <div className="flex flex-col">
              <span className="text-[11px] font-medium text-slate-300">Rob</span>
              <span className="text-[9px] text-slate-600">Founder</span>
            </div>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 min-w-0 overflow-hidden">{children}</main>
    </div>
  );
}
