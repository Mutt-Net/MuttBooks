def register_routes(app):
    from backend.routes.invoices import invoices_bp
    from backend.routes.expenses import expenses_bp
    from backend.routes.mileage import mileage_bp
    from backend.routes.obligations import obligations_bp
    from backend.routes.summary import summary_bp
    from backend.routes.dashboard import dashboard_bp
    for bp in [invoices_bp, expenses_bp, mileage_bp, obligations_bp, summary_bp, dashboard_bp]:
        app.register_blueprint(bp, url_prefix='/api')
