import { t as Svc } from "./chunk-D4kFPDdP.js?v=bk3";
import {
  $n as vy, $t as _b, B as Cb, Dn as jb, Dt as Sb, F as $m, Ht as Wm,
  Jn as uf, Mn as mC, O as jo, Z as Fb, cr as y, en as _i,
  ft as MT, in as a_, jn as lf, jt as Tu, lr as y_, n as Pt,
  or as xb, st as Km, t as T, u, yn as ds, yt as Nu, zn as q_
} from "./main-HYJO72LW.js?v=bk3";

const trackId = (_, it) => it.id;

function rowTpl(rf, ctx) {
  if (rf & 1) {
    const view = Fb();
    ds(0, "div", 10);
    ds(1, "div", 11);
    Wm(2, "ng-icon", 12);
    Tu();
    ds(3, "div", 13);
    ds(4, "div", 14);
    ds(5, "a", 15);
    y_(6);
    Tu();
    ds(7, "span", 16);
    y_(8);
    Tu();
    Tu();
    ds(9, "p", 17);
    y_(10);
    Tu();
    Tu();
    ds(11, "button", 18);
    Km("click", function () {
      lf(view);
      const item = ctx.$implicit;
      return uf(jb().svc.toggleRead(item.id));
    });
    y_(12);
    Tu();
    Tu();
  }
  if (rf & 2) {
    const item = ctx.$implicit;
    a_(item.read ? "opacity-75" : "border-primary/30 bg-primary/5");
    MT(1);
    a_(item.tint);
    MT(1);
    $m("svg", item.icon);
    MT(3);
    $m("routerLink", item.href);
    MT(1);
    vy(item.title);
    MT(2);
    vy(item.time);
    MT(2);
    vy(item.description);
    MT(2);
    vy(item.read ? "Unread" : "Mark read");
  }
}

export class NotificationsPage {
  svc = y(Svc);
  filter = _i("all");
  items = q_(() => this.filter() === "unread" ? this.svc.all().filter((x) => !x.read) : this.svc.all());

  static ɵfac = function (t) { return new (t || NotificationsPage)(); };
  static ɵcmp = mC({
    type: NotificationsPage,
    selectors: [["app-notifications-page"]],
    hostAttrs: [1, "block"],
    decls: 16,
    vars: 5,
    consts: [
      [1, "mx-auto", "w-full", "max-w-350", "space-y-6", "p-4", "sm:p-6", "lg:p-8"],
      [1, "flex", "flex-wrap", "items-center", "justify-between", "gap-4"],
      [1, "font-heading", "text-2xl", "font-semibold", "sm:text-3xl"],
      [1, "mt-1", "text-sm", "text-muted-foreground"],
      [1, "flex", "items-center", "gap-2"],
      ["z-button", "", "zType", "outline", "zSize", "sm", 3, "click"],
      ["z-button", "", "zType", "gradient", "zSize", "sm", 3, "click"],
      [1, "space-y-3"],
      [1, "rounded-2xl", "border", "bg-card", "p-8", "text-center", "text-sm", "text-muted-foreground"],
      [1, "flex", "items-start", "gap-4", "rounded-2xl", "border", "bg-card", "p-4", "transition-colors"],
      [1, "flex", "items-start", "gap-4", "rounded-2xl", "border", "bg-card", "p-4", "transition-colors"],
      [1, "flex", "size-10", "shrink-0", "items-center", "justify-center", "rounded-xl", "border"],
      ["aria-hidden", "true", 1, "size-4", 3, "svg"],
      [1, "min-w-0", "flex-1"],
      [1, "flex", "flex-wrap", "items-center", "justify-between", "gap-2"],
      [1, "font-medium", "text-sm", "hover:text-primary", "hover:underline", 3, "routerLink"],
      [1, "font-mono", "text-xs", "text-muted-foreground"],
      [1, "mt-1", "text-sm", "text-muted-foreground"],
      ["z-button", "", "zType", "ghost", "zSize", "sm", 1, "shrink-0", "text-xs", 3, "click"]
    ],
    template: function (rf, ctx) {
      if (rf & 1) {
        ds(0, "div", 0);
        ds(1, "div", 1);
        ds(2, "div");
        ds(3, "h2", 2);
        y_(4, "Notifications");
        Tu();
        ds(5, "p", 3);
        y_(6);
        Tu();
        Tu();
        ds(7, "div", 4);
        ds(8, "button", 5);
        Km("click", () => ctx.filter.set(ctx.filter() === "all" ? "unread" : "all"));
        y_(9);
        Tu();
        ds(10, "button", 6);
        Km("click", () => ctx.svc.markAllRead());
        y_(11, "Mark all read");
        Tu();
        Tu();
        Tu();
        ds(12, "div", 7);
        Sb(13, rowTpl, 13, 8, "div", 9, trackId);
        Tu();
        Tu();
      }
      if (rf & 2) {
        MT(6);
        Nu("BK AI workspace · ", ctx.svc.unreadCount(), " unread");
        MT(3);
        vy(ctx.filter() === "all" ? "Show unread" : "Show all");
        MT(4);
        xb(ctx.items());
      }
    },
    dependencies: [Pt, jo, T, u],
    encapsulation: 2,
  });
}
