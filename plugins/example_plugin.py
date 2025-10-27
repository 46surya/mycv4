def register(app):
    @app.get("/plugin")
    def plugin_endpoint():
        return {"message": "Plugin active"}
