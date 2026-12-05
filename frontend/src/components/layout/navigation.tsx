export interface NavItem {
  label: string;
  href: string;
}

export const NAV_ITEMS: NavItem[] = [
  { label: "Dashboard", href: "/dashboard" },
  { label: "Market", href: "/market" },
  { label: "Scanner", href: "/scanner" },
  { label: "Stock View", href: "/stock" },
  { label: "AI Research", href: "/ai-research" },
  { label: "Reports", href: "/research" },
  { label: "Agents", href: "/agents" },
  { label: "News", href: "/news" },
  { label: "Fundamentals", href: "/fundamentals" },
  { label: "Derivatives", href: "/derivatives" },
  { label: "Portfolio", href: "/portfolio" },
  { label: "Risk", href: "/risk" },
  { label: "Backtesting", href: "/backtesting" },
  { label: "Strategies", href: "/strategies" },
  { label: "Paper Trading", href: "/paper-trading" },
  { label: "Trade Journal", href: "/journal" },
  { label: "Watchlists", href: "/watchlists" },
  { label: "Alerts", href: "/alerts" },
  { label: "Settings", href: "/settings" },
  { label: "Admin", href: "/admin" },
];
