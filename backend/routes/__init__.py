def register_routes(app):
    from backend.routes.invoices import invoices_bp
    from backend.routes.expenses import expenses_bp
    for bp in [invoices_bp, expenses_bp]:
        app.register_blueprint(bp, url_prefix='/api')
