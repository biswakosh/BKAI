"""
Workshop CMS URL Router (`workshop/urls.py`).
Dispatches public requests through root WordPress-equivalent Workshop modules:
`ws_index`, `ws_blog_header`, `ws_login`, `ws_signup`, `ws_activate`,
`ws_comments_post`, `ws_cron`, `ws_links_opml`, `ws_mail`, `ws_trackback`, `ws_xmlrpc`,
plus REST API (`/ws-json`, `/wp-json`), BK-AI API (`/api/*`) and Admin (`/ws-admin`, `/wp-admin`).
"""

import json
import mimetypes
import xml.etree.ElementTree as ET
from typing import Any
from urllib.parse import quote

import ws_config
from ws_activate import handle_activate
from ws_admin.views import handle_admin_request
from ws_comments_post import handle_comments_post
from ws_cron import handle_cron
from ws_includes.auth import authenticate_rest_header, get_user_by_session
from ws_includes.db import get_option
from ws_includes.formatting import esc_html
from ws_includes.query import WS_Query
from ws_includes.rest_api import handle_rest_request
from ws_index import render_index
from ws_links_opml import handle_links_opml
from ws_login import handle_login
from ws_mail import handle_mail
from ws_signup import handle_signup
from ws_trackback import handle_trackback
from ws_xmlrpc import handle_xmlrpc


def _is_https_request(req_headers: dict[str, str] | None) -> bool:
    if not req_headers:
        return False
    if req_headers.get("x-forwarded-proto", "").lower() == "https":
        return True
    for h in ("origin", "referer"):
        if req_headers.get(h, "").startswith("https://"):
            return True
    return False


def _cookie_flags(is_https: bool) -> str:
    return (
        "Path=/; HttpOnly; Max-Age=1209600; SameSite=None; Secure"
        if is_https
        else "Path=/; HttpOnly; Max-Age=1209600; SameSite=Lax"
    )


def _clear_cookie_flags(is_https: bool) -> str:
    return (
        "Path=/; HttpOnly; Max-Age=0; SameSite=None; Secure"
        if is_https
        else "Path=/; HttpOnly; Max-Age=0; SameSite=Lax"
    )


def dispatch_request(
    method: str,
    path: str,
    query: dict[str, str],
    form: dict[str, Any],
    files: dict[str, dict[str, Any]],
    json_body: dict[str, Any] | None,
    cookies: dict[str, str] | None = None,
    req_headers: dict[str, str] | None = None,
) -> tuple[int, str, bytes | str, dict[str, str]]:
    if cookies is None:
        cookies = {}
    if req_headers is None:
        req_headers = {}

    if ws_config.WS_AUTH_COOKIE not in cookies:
        raw_cookie = req_headers.get("cookie") or cookies.get("cookie") or ""
        if raw_cookie:
            for item in raw_cookie.split(";"):
                if "=" in item:
                    ck, cv = item.strip().split("=", 1)
                    cookies[ck.strip()] = cv.strip()

    is_https = _is_https_request(req_headers)
    session_id = (
        cookies.get(ws_config.WS_AUTH_COOKIE)
        or (query.get("ws_sid") if isinstance(query.get("ws_sid"), str) else None)
        or (form.get("ws_sid") if isinstance(form.get("ws_sid"), str) else None)
    )
    try:
        current_user = get_user_by_session(session_id)
    except Exception:
        current_user = None
    if current_user and session_id:
        current_user["_session_id"] = session_id

    # 0. Enterprise Cybersecurity & WAF Inspection
    from ws_admin.includes.class_ws_security import WorkshopSecurityEngine
    is_admin_user = bool(current_user and current_user.get("user_role") == "administrator")
    waf_status, waf_action = WorkshopSecurityEngine.inspect_request(path, query, form, req_headers, is_admin_user)
    if waf_status >= 400:
        return waf_status, "text/html; charset=utf-8", f"<h1>403 Forbidden</h1><p>Security Firewall Block: {waf_action}</p>", {}

    # 1. Static Assets & Includes
    for prefix in ("/ws-content/uploads/", "/ws-content/"):
        if path.startswith(prefix):
            rel = path[len(prefix):]
            target = (ws_config.BASE_DIR / "ws-content" / rel).resolve()
            if str(target).startswith(str((ws_config.BASE_DIR / "ws-content").resolve())) and target.is_file():
                ctype, _ = mimetypes.guess_type(str(target))
                return 200, ctype or "application/octet-stream", target.read_bytes(), {"Cache-Control": "public, max-age=3600"}
            return 404, "text/plain", b"Asset not found", {}

    # 1b. Admin static assets
    for prefix in ("/ws-admin/", "/wp-admin/"):
        if path.startswith(prefix):
            rel_admin = path[len(prefix):]
            if rel_admin.startswith(("css/", "js/", "images/")):
                admin_root = (ws_config.BASE_DIR / "ws_admin").resolve()
                mapped = rel_admin.replace("wp-admin.css", "ws-admin.css").replace("wp-admin.min.css", "ws-admin.min.css")
                target = (admin_root / mapped).resolve()
                if str(target).startswith(str(admin_root)) and target.is_file():
                    ctype, _ = mimetypes.guess_type(str(target))
                    if str(target).endswith(".svg"):
                        ctype = "image/svg+xml"
                    elif str(target).endswith(".css"):
                        ctype = "text/css; charset=utf-8"
                    elif str(target).endswith(".js"):
                        ctype = "application/javascript; charset=utf-8"
                    return 200, ctype or "application/octet-stream", target.read_bytes(), {"Cache-Control": "public, max-age=3600"}
                return 404, "text/plain", b"Admin asset not found", {}

    # 1c. Core Includes static assets
    for prefix in ("/ws-includes/", "/wp-includes/"):
        if path.startswith(prefix):
            rel_inc = path[len(prefix):]
            if rel_inc.startswith(("css/", "js/", "images/")):
                inc_root = (ws_config.BASE_DIR / "ws_includes").resolve()
                mapped = rel_inc.replace("wp-embed", "ws-embed").replace("wp-api-fetch", "ws-api-fetch")
                target = (inc_root / mapped).resolve()
                if str(target).startswith(str(inc_root)) and target.is_file():
                    ctype, _ = mimetypes.guess_type(str(target))
                    if str(target).endswith(".svg"):
                        ctype = "image/svg+xml"
                    elif str(target).endswith(".css"):
                        ctype = "text/css; charset=utf-8"
                    elif str(target).endswith(".js"):
                        ctype = "application/javascript; charset=utf-8"
                    return 200, ctype or "application/octet-stream", target.read_bytes(), {"Cache-Control": "public, max-age=3600"}
                return 404, "text/plain", b"Includes asset not found", {}

    # 1d. Workspace public/assets
    if path.startswith("/assets/") or path.startswith("/public/"):
        pub_root = (ws_config.BASE_DIR / "public").resolve()
        if path.startswith("/public/"):
            rel_pub = path[len("/public/"):]
            target = (pub_root / rel_pub).resolve()
        else:
            rel_asset = path[len("/assets/"):]
            target = (pub_root / "assets" / rel_asset).resolve()
            if not target.is_file():
                target = (ws_config.BASE_DIR / "assets" / rel_asset).resolve()
        if target.is_file() and (str(target).startswith(str(pub_root)) or str(target).startswith(str(ws_config.BASE_DIR.resolve()))):
            ctype, _ = mimetypes.guess_type(str(target))
            headers = {"Cache-Control": "public, max-age=3600"}
            if str(target).lower().endswith(".pdf"):
                ctype = "application/pdf"
                headers["Content-Disposition"] = f'inline; filename="{target.name}"'
            return 200, ctype or "application/octet-stream", target.read_bytes(), headers
        return 404, "text/plain", b"Asset not found", {}

    if path in ("/favicon.ico", "/favicon.png"):
        fav = (ws_config.BASE_DIR / "public" / path.lstrip("/")).resolve()
        if fav.is_file():
            return 200, "image/png" if path.endswith(".png") else "image/x-icon", fav.read_bytes(), {"Cache-Control": "public, max-age=3600"}

    # Uninstalled State Detection
    from ws_includes.db import is_site_installed
    if not is_site_installed():
        norm_admin = "/ws-admin" + path[len("/wp-admin"):] if path.startswith("/wp-admin") else path
        clean_admin = norm_admin.rstrip("/") or "/ws-admin"
        allowed_installer_routes = (
            "/ws-admin/install", "/ws-admin/install.php", "/wp-admin/install.php",
            "/ws-admin/setup-config", "/ws-admin/setup-config.php",
            "/ws-admin/load-styles", "/ws-admin/load-styles.php",
            "/ws-admin/load-scripts", "/ws-admin/load-scripts.php",
        )
        if clean_admin not in allowed_installer_routes:
            return 302, "text/html", "", {"Location": "/ws-admin/install"}
        if clean_admin in ("/ws-admin/install", "/ws-admin/install.php"):
            from ws_admin.install import handle_install
            return handle_install(method, query, form, files, current_user)
        if clean_admin in ("/ws-admin/setup-config", "/ws-admin/setup-config.php"):
            from ws_admin.setup_config import handle_setup_config
            return handle_setup_config(method, query, form, files, current_user)
        if clean_admin in ("/ws-admin/load-styles", "/ws-admin/load-styles.php"):
            from ws_admin.load_styles import handle_load_styles
            return handle_load_styles(query)
        if clean_admin in ("/ws-admin/load-scripts", "/ws-admin/load-scripts.php"):
            from ws_admin.load_scripts import handle_load_scripts
            return handle_load_scripts(query)

    # 3. REST API & BK-AI REST API
    if path.startswith("/ws-json/app/v1") or path.startswith("/wp-json/app/v1"):
        from ws_compat.framework_bridge import handle_baas_api
        status, payload = handle_baas_api(method, path, query, json_body or form, current_user, req_headers)
        return status, "application/json; charset=utf-8", json.dumps(payload), {}

    if path.startswith("/ws-json") or path.startswith("/wp-json"):
        rest_user = current_user
        if not rest_user and req_headers:
            auth_h = req_headers.get("authorization", "")
            if auth_h:
                rest_user = authenticate_rest_header(auth_h)
        status, payload = handle_rest_request(method, path, query, json_body or form, rest_user)
        return status, "application/json; charset=utf-8", json.dumps(payload), {}

    if path.startswith("/api/"):
        from ws_admin.views_bk_ai import handle_bk_api
        return handle_bk_api(method, path, query, form, json_body, current_user)

    if path == "/apps" or path.startswith("/apps/"):
        if path == "/apps" or path == "/apps/":
            return 302, "text/html", "", {"Location": "/ws-admin/app-studio"}
        from ws_compat.framework_bridge import dispatch_mounted_app
        return dispatch_mounted_app(method, path, query, form, json_body, current_user)

    if path in ("/ws-cron", "/ws-cron.php", "/wp-cron.php"):
        return handle_cron(query)
    if path in ("/ws-links-opml", "/ws-links-opml.php", "/wp-links-opml.php"):
        return handle_links_opml()
    if path in ("/ws-mail", "/ws-mail.php", "/wp-mail.php"):
        return handle_mail()
    if path in ("/ws-trackback", "/ws-trackback.php", "/wp-trackback.php"):
        return handle_trackback(method, query, form)
    if path in ("/ws-rpc", "/xmlrpc.php"):
        return handle_xmlrpc(method, query)
    if path in ("/sitemap.xml", "/ws-sitemap.xml", "/wp-sitemap.xml"):
        return 200, "application/xml; charset=utf-8", _render_sitemap_xml(), {}
    if path == "/robots.txt":
        site_url = str(get_option("siteurl", "http://localhost:3000")).rstrip("/")
        txt = f"User-agent: *\nDisallow: /ws-admin/\nAllow: /ws-content/uploads/\nSitemap: {site_url}/sitemap.xml\n"
        return 200, "text/plain; charset=utf-8", txt, {}

    if path in ("/ws-activate", "/ws-activate.php", "/wp-activate.php"):
        return handle_activate(method, query, form)
    if path in ("/ws-signup", "/ws-signup.php", "/wp-signup.php"):
        return handle_signup(method, query, form)
    if path in ("/ws-login", "/ws-login.php", "/wp-login.php"):
        return handle_login(method, query, form, session_id, _cookie_flags(is_https), _clear_cookie_flags(is_https))

    if path in ("/admin", "/admin/"):
        return 302, "text/html", "", {"Location": "/ws-admin/"}

    if path.startswith("/ws-admin") or path.startswith("/wp-admin"):
        norm_admin = "/ws-admin" + path[len("/wp-admin"):] if path.startswith("/wp-admin") else path
        clean_admin = norm_admin.rstrip("/") or "/ws-admin"

        if clean_admin in ("/ws-admin/load-styles", "/ws-admin/load-styles.php"):
            from ws_admin.load_styles import handle_load_styles
            return handle_load_styles(query)
        if clean_admin in ("/ws-admin/load-scripts", "/ws-admin/load-scripts.php"):
            from ws_admin.load_scripts import handle_load_scripts
            return handle_load_scripts(query)
        if clean_admin in ("/ws-admin/install", "/ws-admin/install.php"):
            from ws_admin.install import handle_install
            return handle_install(method, query, form, files, current_user)
        if clean_admin in ("/ws-admin/setup-config", "/ws-admin/setup-config.php"):
            from ws_admin.setup_config import handle_setup_config
            return handle_setup_config(method, query, form, files, current_user)
        if clean_admin in ("/ws-admin/admin-ajax", "/ws-admin/admin-ajax.php"):
            from ws_admin.admin_ajax import dispatch_admin_ajax
            return dispatch_admin_ajax(query, form, json_body, current_user)
        if clean_admin in ("/ws-admin/admin-post", "/ws-admin/admin-post.php"):
            from ws_admin.admin_post import dispatch_admin_post
            return dispatch_admin_post(query, form, current_user)

        if not current_user:
            return 302, "text/html", "", {"Location": f"/ws-login?redirect_to={quote(path)}"}
        return handle_admin_request(method, path, query, form, files, current_user)

    if path in ("/ws-comments-post", "/ws-comments-post.php", "/wp-comments-post.php"):
        return handle_comments_post(method, form)
    if path in ("/feed", "/feed/"):
        return 200, "application/rss+xml; charset=utf-8", _render_rss_feed(), {}

    # cPanel public_html Document Root Routing
    from ws_admin.views_public_html import (
        match_domain_binding,
        public_html_path_exists,
        serve_public_html_request,
    )

    matched_vhost = match_domain_binding(req_headers)
    if matched_vhost is not None:
        return serve_public_html_request(
            path, method, query, form, req_headers, raw_request_path=path,
            base_subdir=str(matched_vhost.get("project", "")), current_user=current_user,
        )

    from ws_admin.views_public_html import get_public_html_settings
    pub_cfg = get_public_html_settings()
    pub_mode = pub_cfg.get("serving_mode", "hybrid")
    pub_mount = pub_cfg.get("mount_prefix", "/public_html")
    pub_project = pub_cfg.get("default_project", "")

    if path == "/public_html" or path.startswith("/public_html/"):
        sub_p = path[len("/public_html"):] or "/"
        base_sub = pub_project if (pub_mode == "project_root" and pub_mount == "/public_html" and pub_project) else ""
        return serve_public_html_request(sub_p, method, query, form, req_headers, raw_request_path=path, base_subdir=base_sub, current_user=current_user)

    if pub_mount not in ("/", "/public_html") and (path == pub_mount or path.startswith(pub_mount + "/")):
        sub_p = path[len(pub_mount):] or "/"
        base_sub = pub_project if (pub_mode == "project_root" and pub_project) else ""
        return serve_public_html_request(sub_p, method, query, form, req_headers, raw_request_path=path, base_subdir=base_sub, current_user=current_user)

    if pub_mode == "primary_root":
        return serve_public_html_request(path, method, query, form, req_headers, raw_request_path=path, current_user=current_user)

    if pub_mode == "project_root" and pub_mount == "/" and pub_project:
        return serve_public_html_request(path, method, query, form, req_headers, raw_request_path=path, base_subdir=pub_project, current_user=current_user)

    if pub_mode == "hybrid" and pub_cfg.get("direct_root_access", True) and path != "/":
        if public_html_path_exists(path):
            return serve_public_html_request(path, method, query, form, req_headers, raw_request_path=path, current_user=current_user)

    return render_index(path, query, current_user)


def _render_rss_feed() -> str:
    site_title = str(get_option("blogname", "Workshop"))
    site_desc = str(get_option("blogdescription", ""))
    site_url = str(get_option("siteurl", "http://localhost:3000"))
    q = WS_Query(post_type="post", posts_per_page=10)
    rss = ET.Element("rss", {"version": "2.0"})
    ch = ET.SubElement(rss, "channel")
    ET.SubElement(ch, "title").text = site_title
    ET.SubElement(ch, "link").text = site_url
    ET.SubElement(ch, "description").text = site_desc
    ET.SubElement(ch, "generator").text = f"Workshop CMS {ws_config.WS_VERSION}"
    for po in q.posts:
        it = ET.SubElement(ch, "item")
        ET.SubElement(it, "title").text = po["post_title"]
        ET.SubElement(it, "link").text = f"{site_url}{po['permalink']}"
        ET.SubElement(it, "description").text = po["excerpt_rendered"]
        ET.SubElement(it, "pubDate").text = po["post_date"]
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(rss, encoding="unicode")


def _render_sitemap_xml() -> str:
    site_url = str(get_option("siteurl", "http://localhost:3000")).rstrip("/")
    urlset = ET.Element("urlset", {"xmlns": "http://www.sitemaps.org/schemas/sitemap/0.9"})
    u_home = ET.SubElement(urlset, "url")
    ET.SubElement(u_home, "loc").text = f"{site_url}/"
    for ptype in ("post", "page"):
        for po in WS_Query(post_type=ptype, posts_per_page=100).posts:
            u = ET.SubElement(urlset, "url")
            ET.SubElement(u, "loc").text = f"{site_url}{po['permalink']}"
            ET.SubElement(u, "lastmod").text = (po.get("post_modified") or "")[:10]
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(urlset, encoding="unicode")
