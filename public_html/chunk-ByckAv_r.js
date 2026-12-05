import {
  Ht as Wm, Mn as mC, O as jo, jt as Tu, lr as y_,
  n as Pt, t as T, va as house, yn as ds
} from "./main-HYJO72LW.js?v=bk3";

export class NotFoundPage {
  homeIcon = house;
  static ɵfac = function (t) { return new (t || NotFoundPage)(); };
  static ɵcmp = mC({
    type: NotFoundPage,
    selectors: [["app-not-found-page"]],
    hostAttrs: [1, "flex", "min-h-[75vh]", "items-center", "justify-center", "px-6", "py-20"],
    decls: 12,
    vars: 0,
    consts: [
      [1, "mx-auto", "max-w-md", "text-center"],
      [1, "font-mono", "text-sm", "font-semibold", "text-primary"],
      [1, "mt-3", "font-heading", "text-4xl", "font-semibold", "tracking-tight"],
      [1, "mt-3", "text-sm", "text-muted-foreground"],
      [1, "mt-7", "flex", "flex-wrap", "items-center", "justify-center", "gap-3"],
      ["z-button", "", "zType", "gradient", "routerLink", "/"],
      ["z-button", "", "zType", "outline", "routerLink", "/dashboard"]
    ],
    template: function (rf) {
      if (rf & 1) {
        ds(0, "div", 0);
        ds(1, "p", 1);
        y_(2, "404");
        Tu();
        ds(3, "h1", 2);
        y_(4, "Page not found");
        Tu();
        ds(5, "p", 3);
        y_(6, "The BK AI page you requested could not be found.");
        Tu();
        ds(7, "div", 4);
        ds(8, "a", 5);
        y_(9, "Back to home");
        Tu();
        ds(10, "a", 6);
        y_(11, "Open dashboard");
        Tu();
        Tu();
        Tu();
      }
    },
    dependencies: [Pt, T, jo],
    encapsulation: 2,
  });
}
