from flask import Blueprint, jsonify, render_template_string

from ..openapi_spec import SPEC

docs_bp = Blueprint("docs", __name__)

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Motion Fighter API</title>
  <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">
</head>
<body>
  <div id="swagger"></div>
  <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
  <script>
    window.ui = SwaggerUIBundle({
      url: "openapi.json",
      dom_id: "#swagger",
      presets: [SwaggerUIBundle.presets.apis]
    });
  </script>
</body>
</html>
"""


@docs_bp.get("/doc/")
def swagger_ui():
    return render_template_string(PAGE)


@docs_bp.get("/doc/openapi.json")
def openapi():
    return jsonify(SPEC)
