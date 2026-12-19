from flask import Flask, jsonify, render_template, request


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )
    app.config["JSON_AS_ASCII"] = False

    from .routes_hub import hub_bp
    from .routes_riset import riset_bp
    from .routes_waktu import waktu_bp
    from .routes_istilah import istilah_bp
    from .routes_keuangan import keuangan_bp

    for bp in (hub_bp, riset_bp, waktu_bp, istilah_bp, keuangan_bp):
        app.register_blueprint(bp)

    @app.after_request
    def add_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        if response.mimetype == "application/json":
            response.headers["Cache-Control"] = "no-store"
        else:
            response.headers["Cache-Control"] = "public, max-age=60"
        return response

    @app.errorhandler(404)
    def not_found(err):
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": "Endpoint tidak ditemukan."}), 404
        from .routes_hub import NAV_ITEMS

        return (
            render_template(
                "hub.html",
                nav_items=NAV_ITEMS,
                active_href="/",
                title="Avelia — Halaman Tidak Ditemukan",
            ),
            404,
        )

    @app.errorhandler(500)
    def server_error(err):
        if request.path.startswith("/api/"):
            return jsonify({"ok": False, "error": "Terjadi kesalahan internal."}), 500
        return "Terjadi kesalahan internal.", 500

    return app
