def register_routes(app):
    from backend.routes.invoices import invoices_bp
    app.register_blueprint(invoices_bp, url_prefix='/api')
