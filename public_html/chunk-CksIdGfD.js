import { Mn as mC, Un as so, cr as y, xt as Pl } from "./main-HYJO72LW.js?v=bk3";

export class DashboardChart {
  el = y(so);
  constructor() {
    Pl(() => {
      const host = this.el?.nativeElement;
      if (!host) return;
      const days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
      const req = [21400, 24800, 23200, 28900, 31600, 26100, 26000];
      const img = [5400, 6100, 6900, 7400, 8200, 6800, 7200];
      const W = 720, H = 220, pL = 42, pR = 14, pT = 14, pB = 26;
      const pW = W - pL - pR, pH = H - pT - pB, maxV = 35000;
      const pts = (arr) => arr.map((v, i) => ({
        x: pL + (i / (arr.length - 1)) * pW,
        y: pT + pH - (v / maxV) * pH,
      }));
      const path = (p) => p.map((pt, i) => {
        if (i === 0) return `M${pt.x.toFixed(1)},${pt.y.toFixed(1)}`;
        const prev = p[i - 1];
        const cx = ((prev.x + pt.x) / 2).toFixed(1);
        return `C${cx},${prev.y.toFixed(1)} ${cx},${pt.y.toFixed(1)} ${pt.x.toFixed(1)},${pt.y.toFixed(1)}`;
      }).join(" ");
      const rPts = pts(req), iPts = pts(img);
      const rLine = path(rPts), iLine = path(iPts);
      const rArea = `${rLine} L${rPts[rPts.length - 1].x},${pT + pH} L${rPts[0].x},${pT + pH} Z`;
      const iArea = `${iLine} L${iPts[iPts.length - 1].x},${pT + pH} L${iPts[0].x},${pT + pH} Z`;
      const grid = [0, 10000, 20000, 30000].map((v) => {
        const yy = (pT + pH - (v / maxV) * pH).toFixed(1);
        return `<line x1="${pL}" y1="${yy}" x2="${pL + pW}" y2="${yy}" stroke="rgba(148,163,184,0.14)" stroke-dasharray="3 4"/><text x="${pL - 8}" y="${Number(yy) + 3.5}" text-anchor="end" fill="rgba(148,163,184,0.75)" font-size="11">${v ? v / 1000 + "k" : "0"}</text>`;
      }).join("");
      const xl = days.map((d, i) => `<text x="${(pL + (i / (days.length - 1)) * pW).toFixed(1)}" y="${H - 5}" text-anchor="middle" fill="rgba(148,163,184,0.75)" font-size="11">${d}</text>`).join("");
      host.innerHTML = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" class="h-full w-full"><defs><linearGradient id="dc_p" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#5B5BF7" stop-opacity="0.4"/><stop offset="100%" stop-color="#5B5BF7" stop-opacity="0.02"/></linearGradient><linearGradient id="dc_a" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#00F5D4" stop-opacity="0.3"/><stop offset="100%" stop-color="#00F5D4" stop-opacity="0.02"/></linearGradient></defs>${grid}${xl}<path d="${rArea}" fill="url(#dc_p)"/><path d="${rLine}" fill="none" stroke="#5B5BF7" stroke-width="2.4" stroke-linecap="round"/><path d="${iArea}" fill="url(#dc_a)"/><path d="${iLine}" fill="none" stroke="#00F5D4" stroke-width="2" stroke-linecap="round"/></svg>`;
    });
  }
  static ɵfac = function (t) { return new (t || DashboardChart)(); };
  static ɵcmp = mC({
    type: DashboardChart,
    selectors: [["app-dashboard-chart"]],
    hostAttrs: [1, "block", "h-full", "w-full"],
    decls: 0,
    vars: 0,
    template: function () {},
    encapsulation: 2,
  });
}
